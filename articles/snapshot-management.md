---
title: "[翻訳] Snapshot Management (SM): スナップショットを自動化する新しい方法"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "snapshot", "backup", "indexmanagement"]
publication_name: "opensearch"
published: true
published_at: 2022-10-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/snapshot-management/

OpenSearch プロジェクトは [バージョン 2.1](https://opensearch.org/blog/releases/2022/07/opensearch-2-1-is-available-now/) で、クラスタのスナップショットを自動で取得する Snapshot Management (SM) を導入しました。これまでは Curator のような外部の管理ツールに頼る必要がありましたが、今後は OpenSearch だけでインデックスデータと cluster state を自動でバックアップできます。1 時間ごとや毎週日曜日の午前 0 時といったスケジュールを設定すれば、あとは待つだけでスナップショットが作成されます。

スナップショットの処理状況について通知を受け取ることもできます。大量のデータが流れ込んでくる環境では、保存するスナップショットのライフサイクルも管理できます。保持ポリシーを指定して、直近 30 日分のスナップショットを残したり、最新の 100 件だけを残したりできます。SM を使えば単純作業から解放され、ほかの作業に時間を使えるようになります。

## スナップショットの基本

スナップショットの取得は、クラスタの写真を撮るようなものです。

### スナップショットとは

スナップショットは、ある時点のクラスタのバックアップです。障害からの復旧、新しいクラスタへのデータ移行、特定の時点のデータを保存しておくといった用途に使えます。

### スナップショットに保存されるもの

スナップショットには、クラスタデータと cluster state の 2 つが保存されます。クラスタデータには、設定やマッピングを含む OpenSearch のインデックスデータが含まれます。cluster state には、永続的なクラスタ設定とインデックステンプレートが含まれます。cluster state をスナップショットに含めるかどうかは任意で、`include_global_state` パラメータで制御できます。

### スナップショットが必要な理由

スナップショットが必要になる代表的なシナリオを見ていきましょう。

**シナリオ 1: レッドアラート!** ノードがダウンしてクラスタのステータスが red になり、データが失われた場合です。このときは、red になったインデックスを最新のスナップショットから復元できます。

**シナリオ 2: 移行** あるクラスタから別のクラスタへ移行する必要がある場合です。このときは、新しいクラスタ上にスナップショットからインデックスを復元できます。

**シナリオ 3: ある時点の状態への復元** ある時点の状態に戻す必要がある場合です。スナップショットからクラスタを復元すれば、以前の状態に戻せます。

**シナリオ 4: コスト削減** コンプライアンスのために過去のデータを保存しておく必要があるものの、実際に使うのは主に直近 7 日分のデータだけという場合です。それより前のデータをすべてスナップショットに保存してクラスタから削除すれば、コストを削減できます。

### スナップショットは増分で保存される

スナップショットには、前回成功したスナップショット以降の変更だけが保存されます。最初のスナップショットにはインデックス内の全データが含まれるため、この処理は多くのリソースを消費します。それ以降に取得するスナップショットにはデータの増分だけが含まれるので、処理は軽くなります。

スナップショットについて詳しくは、[スナップショットのドキュメント](https://opensearch.org/docs/latest/opensearch/snapshots/) を参照してください。ここからは SM について詳しく見ていきます。

## SM の使い方

SM は、インデックスに定期的に自撮りをさせるようなものです。

### SM のセットアップ方法

SM は [REST API](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api/) と [OpenSearch Dashboards](https://opensearch.org/docs/latest/opensearch/snapshots/sm-dashboards/) のどちらでもセットアップできます。以下の手順で行います。

まず、スナップショットを格納するリポジトリを作成します。

次に、[SM ポリシーを作成](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api#create-or-update-a-policy) します。SM ポリシーには以下を記述します。

- スナップショットを取得するインデックス
- スナップショットを取得する頻度とタイミング (例: 1 時間ごと、毎週日曜日の午前 0 時)
- 保持するスナップショット (例: 直近 30 日以内に取得したスナップショットを保持する、最新の 100 件を保持する)。この項目は任意です。保持スケジュールを指定しない場合、OpenSearch はすべてのスナップショットを保持します。
- スナップショットのイベントの通知方法と、通知を受け取りたいイベントの種類 (作成、削除、失敗)。この項目は任意です。

自動スナップショットのスケジュールは [cron 式](https://opensearch.org/docs/latest/monitoring-plugins/alerting/cron/) で設定します。以下の例で使う `0 8 * * *` という式を分解してみましょう。

| 0 | 8 | * | * | * |
|---|---|---|---|---|
| 分 | 時 | 日 | 月 | 曜日 |

:::message
訳注: 原文では 5 番目のフィールドを day of year (年内の通算日) と記載していますが、cron 式の 5 番目のフィールドは曜日です。
:::

この cron 式は、毎日午前 8 時にスナップショットを取得することを意味します。

これらの情報をすべてまとめた SM ポリシーの例を以下に示します。

```json
POST _plugins/_sm/policies/daily-policy
{
  "description": "Daily snapshot policy",
  "creation": {
    "schedule": {
      "cron": {
        "expression": "0 8 * * *",
        "timezone": "UTC"
      }
    },
    "time_limit": "1h"
  },
  "deletion": {
    "schedule": {
      "cron": {
        "expression": "0 1 * * *",
        "timezone": "America/Los_Angeles"
      }
    },
    "condition": {
      "max_age": "7d",
      "max_count": 21,
      "min_count": 7
    },
    "time_limit": "1h"
  },
  "snapshot_config": {
    "date_format": "yyyy-MM-dd-HH:mm",
    "timezone": "America/Los_Angeles",
    "indices": "*",
    "repository": "s3-repo",
    "ignore_unavailable": "true",
    "include_global_state": "false",
    "partial": "true",
    "metadata": {
      "any_key": "any_value"
    }
  },
  "notification": {
    "channel": {
      "id": "NC3OpoEBzEoHMX183R3f"
    },
    "conditions": {
      "creation": true,
      "deletion": false,
      "failure": false,
      "time_limit_exceeded": false
    }
  }
}
```

以下のように、OpenSearch Dashboards から SM ポリシーをセットアップすることもできます。

![SM ポリシーの作成手順](https://opensearch.org/wp-content/uploads/2024/12/Snapshot-management-demo.gif)

SM ポリシーを作成したら、[SM Start API](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api/#start-a-policy) でポリシーを開始し、[SM Stop API](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api/#stop-a-policy) で停止できます。スナップショット処理のステータスは [SM Explain API](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api/#explain) で確認できます。

### 問題が起きた場合

スナップショットの取得は 3 回までリトライされます。SM ポリシーで失敗時の通知を設定していなくても、[SM Explain API](https://opensearch.org/docs/latest/opensearch/snapshots/sm-api/#explain) か [OpenSearch Dashboards のポリシー詳細ページ](https://opensearch.org/docs/latest/opensearch/snapshots/sm-dashboards#view-edit-or-delete-an-sm-policy) で失敗メッセージを確認できます。

### SM の内部の仕組み

SM は、作成と削除の 2 つのワークフローを持つステートマシンを使います。これらのワークフローは順番に実行されるので、SM は前の処理が終わるまで次の処理を開始しません。

以下の図に、SM のステートマシンの作成ワークフローを示します。

![SM のステートマシンの作成ワークフロー](/images/snapshot-management/de8856af2fdf.png)

- 作成ワークフローは `CREATION_START` ステートから始まり、作成スケジュールの条件を満たしたかどうかを継続的に確認します。
- 条件を満たすと、作成ワークフローは `CREATION_CONDITION_MET` ステートに移り、続いて `CREATING` ステートに進みます。
- `CREATING` ステートでは Create Snapshot API を非同期で呼び出し、`CREATION_FINISHED` ステートでスナップショットの作成が終わるのを待ちます。
- スナップショットの作成が終わると、作成ワークフローは `CREATION_START` ステートに戻り、このサイクルを繰り返します。

削除ワークフローも同じ流れで、`DELETION_START`、`DELETION_CONDITION_MET`、`DELETING`、`DELETION_FINISHED` の各ステートを順にたどります。

SM は Job Scheduler プラグインを使って、SM ポリシーごとにジョブをスケジュールし、定期的に実行します。ジョブ自体は軽量なので、SM による負荷は、スナップショットを取得する頻度とスナップショット取得そのもののオーバーヘッドで決まります。

## まとめ

SM はクラスタのスナップショット取得を自動化し、通知などの便利な機能も備えています。SM について詳しくは [SM のドキュメント](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-management/) を参照してください。技術的な詳細は [SM のメタ issue](https://github.com/opensearch-project/index-management/issues/280) にまとめられています。

スナップショットに関心がある方は、現在取り組んでいる次の改善である [searchable snapshots](https://github.com/opensearch-project/OpenSearch/issues/3895) へのコントリビュートもぜひ検討してください。
