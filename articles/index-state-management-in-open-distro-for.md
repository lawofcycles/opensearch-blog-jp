---
title: "[翻訳] Open Distro for Elasticsearch の Index State Management"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "ism"]
publication_name: "opensearch"
published: true
published_at: 2020-05-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/index-state-management-in-open-distro-for-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

Elasticsearch は、[Apache Lucene](https://lucene.apache.org/) をベースにしたオープンソースの分散検索・分析エンジンです。Elasticsearch にデータを投入すると、フィールド単位の検索、複数インデックスの横断検索、フィールドのブースト、スコアによるランキング、フィールドによるソート、集計といった、全文検索に期待される機能をひととおり使えます。また、[Kibana](https://opendistro.github.io/for-elasticsearch-docs/docs/kibana/) を使って Elasticsearch のデータを可視化することもできます。

本記事では、Apache 2 ライセンスで提供される完全なオープンソースの Elasticsearch ディストリビューションである [Open Distro for Elasticsearch の Index State Management (ISM) プラグイン](https://opendistro.github.io/for-elasticsearch/features/indexmanagement.html)を使い、定型作業を自動化するカスタムの管理ポリシーを定義して、インデックスやインデックスパターンに適用します。ISM プラグインを使うと、インデックス操作のために外部のカスタムプロセスを用意して管理するといった、繰り返し発生するインデックス管理作業を自動化できます。

私が Open Distro for Elasticsearch の ISM プラグインを評価した目的は、時系列データの管理という顧客の課題を解決する方法を見つけることでした。多様なデータワークロードのために複数のインデックスを維持しつつ、インデックス管理のための定期的なメンテナンス作業を自動で実行する仕組みを作りたいと考えていました。優先するのは既存のデータよりも新しいデータです。メンテナンス作業の内容は、インデックスを read-only に設定する、インデックスのセグメント数を減らす、パフォーマンス向上のためにインデックスをクローズする、そして不要になったインデックスを削除する、というものです。

## 実装したソリューション

Elasticsearch には任意の数のインデックスを作成でき、データはインデックスごとに独立しています。私は ISM プラグインを使い、read-only、force_merge、close、delete の 4 つの状態 (state) を持つライフサイクル管理ポリシーを定義しました。なお、ベストプラクティスとして、force_merge を呼び出す前にインデックスを read_only に設定しておく必要があります。

Open Distro for Elasticsearch は、[こちらのブログ記事](https://aws.amazon.com/blogs/opensource/running-open-distro-for-elasticsearch/)の手順に従って Docker イメージでインストールしました。Open Distro はほかにもいくつかの方法でダウンロードできます。詳しくは[こちら](https://opendistro.github.io/for-elasticsearch-docs/docs/install/)を参照してください。

Open Distro for Elasticsearch をインストールしたら、まず Kibana の UI にログインします (図 1)。

![](/images/index-state-management-in-open-distro-for/c4713ee3c274.png)
*図 1: Open Distro for Elasticsearch のログイン画面*

Kibana のスプラッシュページで *Try our sample data* を選択し、*Add data* をクリックして、画面に表示されているサンプルデータをすべて追加します (図 2)。

![](/images/index-state-management-in-open-distro-for/8ca0b37b5ee1.png)
*図 2: Kibana の画面からデータを追加する*

データを追加したら *Index Management* タブに切り替えます。図 3 のように *Index Policies* ページが開きます。

![](/images/index-state-management-in-open-distro-for/dc2390a1951d.png)
*図 3: インデックスポリシーの一覧ページ*

*Create Policy* をクリックし、ポリシー名を入力して、デフォルトのポリシーを後述のポリシーに置き換えます。ポリシーの内容はこの時点では気にしなくて構いません。各セクションについては後で説明します (図 4)。

![](/images/index-state-management-in-open-distro-for/6419d4dfdddc.png)
*図 4: ポリシーの作成ページ*

以下が、本記事のために作成したポリシーです。

```json
{
    "policy": {
      "description": "Lifecycle Management Policy",
      "default_state": "force_merge",
      "states": [
        {
            "name": "read_only",
            "actions": [
                {
                    "read_only": {}
                  }
            ],
            "transitions": [
              {
                "state_name": "force_merge",
                "conditions": {
                  "min_index_age": "1d"
                }
              }
            ]
        },
        {
          "name": "force_merge",
          "actions": [
            {
                "force_merge": {
                  "max_num_segments": 1
                }
              }
          ],
          "transitions": [
            {
              "state_name": "close",
              "conditions": {
                "min_index_age": "2d"
              }
            }
          ]
        },
        {
            "name": "close",
            "actions": [
                {
                    "close": {}
                  }
            ],
            "transitions": [
              {
                "state_name": "delete",
                "conditions": {
                  "min_index_age": "3d"
                }
              }
            ]
        },
        {
          "name": "delete",
          "actions": [
            {
              "notification": {
                "destination": {
                  "chime": {
                    "url": "<CHIME_WEBHOOK_URL>"
                  }
                },
                "message_template": {
                  "source": "The index  is being deleted because of actioned policy "
                }
              }
            },
            {
              "delete": {}
            }
          ]
        }
      ]
    }
  }
```

*Create* をクリックしてポリシーを保存します。図 5 のように、ポリシー名は「ism-policy-sample」にしました。

![](/images/index-state-management-in-open-distro-for/3a3d62df0a12.png)
*図 5: インデックスポリシーの一覧ページ*

次に *Indices* タブに移動し、*kibana-sample* というキーワードでインデックスを検索します。先ほど追加したサンプルデータのインデックスがすべて表示されます (図 6)。

![](/images/index-state-management-in-open-distro-for/c37e72907f47.png)
*図 6: インデックスの一覧ページ*

すべてのインデックスを選択し、*Apply Policy* を選択します。

図 7 のように、*Policy ID* のドロップダウンから前の手順で作成したポリシーを選択し、*Apply* をクリックします。

![](/images/index-state-management-in-open-distro-for/8b0d7453c5c9.png)
*図 7: ポリシー適用の確認画面*

これでポリシーが割り当てられ、インデックスの管理が始まります。*Managed Indices* タブに移動すると、図 8 のようにステータスが *Initializing* になっていることを確認できます。

![](/images/index-state-management-in-open-distro-for/402aa02e8524.png)
*図 8: 管理対象インデックスの一覧ページ*

図 9 のように、このペインでは管理対象インデックスのステータス情報を更新する頻度も設定できます。

![](/images/index-state-management-in-open-distro-for/7a15d55271a4.png)
*図 9: 更新頻度の設定*

## ポリシーを読み解く

ここからは、インデックスポリシーを構成する要素と、その構造を説明します。

ポリシーは、以下の内容を定義する JSON ドキュメントです。

- インデックスが取りうる状態
- インデックスがその状態に入ったときにプラグインに実行させるアクション
- インデックスが新しい状態に遷移するために満たすべき条件

ポリシードキュメントは、*description* や、インデックスが最初に入る *default_state* といった基本的なメタデータから始まり、その後に一連の状態の定義が続きます。

最初の状態である *read_only* から定義していきます。この状態では、管理対象のインデックスが read_only に設定され、1 日後に *force_merge* 状態に遷移します。

```json
{
  "name": "read_only",
  "actions": [
      {
          "read_only": {}
        }
  ],
  "transitions": [
    {
      "state_name": "force_merge",
      "conditions": {
        "min_index_age": "1d"
      }
    }
  ]
}
```

コンソールで簡単に確認してみましょう。現在の状態は *read_only* で、1 日後に *force_merge* へ遷移します (図 10)。

![](/images/index-state-management-in-open-distro-for/4b0947443814.png)
*図 10: 最初の状態における管理対象インデックスの一覧*

ここで定義している force_merge アクションは、インデックスのセグメントを圧縮します。transitions には状態が変わるために満たすべき条件を定義します。今回の例では、インデックスが 24 時間を超えると close 状態に遷移します。

```json
{
  "name": "force_merge",
  "actions": [
    {
        "force_merge": {
          "max_num_segments": 1
        }
      }
  ],
  "transitions": [
    {
      "state_name": "close",
      "conditions": {
        "min_index_age": "2d"
      }
    }
  ]
}
```

この段階で、管理対象インデックスのステータスをもう一度確認します (図 11)。

![](/images/index-state-management-in-open-distro-for/1ac0b75b00a4.png)
*図 11: この状態における管理対象インデックスの一覧*

クローズしたインデックスはディスク上に残りますが、CPU やメモリは消費しません。クローズしたインデックスに対しては、読み取り、書き込み、検索のいずれもできません。クローズしたインデックスを再び使う必要が出た場合は、スナップショットからリストアするよりも、インデックスを再オープンする方が簡単です。

このアクションでは、インデックスを 1 日間クローズした状態にしておき、インデックスの経過日数が 3 日になった時点で最後の delete 状態に遷移させます。

```json
{
  "name": "close",
  "actions": [
      {
          "close": {}
        }
  ],
  "transitions": [
    {
      "state_name": "delete",
      "conditions": {
        "min_index_age": "3d"
      }
    }
  ]
}
```

この状態でも、インデックスのステータスを確認できます (図 12)。

![](/images/index-state-management-in-open-distro-for/aa191185cb29.png)
*図 12: この状態における管理対象インデックスの一覧*

delete 状態には 2 つのアクションが定義されている点に注目してください。1 つ目のアクションは名前のとおりで、message_template に定義したメッセージを destination に通知します。

```json
{
  "name": "delete",
  "actions": [
    {
      "notification": {
        "destination": {
          "chime": {
            "url": "<CHIME_WEBHOOK_URL>"
          }
        },
        "message_template": {
          "source": "The index  is being deleted because of actioned policy "
        }
      }
    },
    {
      "delete": {}
    }
  ]
}
```

通知先のエンドポイントには [Amazon Chime](https://aws.amazon.com/chime) の **CHIME_WEBHOOK_URL** を設定しました。Amazon Chime の Webhook の使い方について詳しくは[こちら](https://docs.aws.amazon.com/chime/latest/dg/webhooks.html)を参照してください。

この状態になると、以下の図のように Chime の Webhook で通知を受け取りました。

![](/images/index-state-management-in-open-distro-for/d7fb08d0bab5.png)
*図 13: Chime の Webhook による通知*

コンソール上のステータスは以下のとおりです (図 14)。

![](/images/index-state-management-in-open-distro-for/a6bece4e1474.png)
*図 14: 管理対象インデックスの最終ステータス*

通知の送信に成功すると、ポリシーはこの状態の次のアクション、つまりインデックスの削除を実行します。この最後の状態を終えると、インデックスは *Managed Indices* セクションに表示されなくなります。

## まとめ

本記事では、Open Distro for Elasticsearch の Index State Management プラグインの使い方として、サンプルのライフサイクルポリシーでインデックスを管理する手順を紹介しました。

Index State Management プラグインの完全なドキュメントは[こちら](https://opendistro.github.io/for-elasticsearch-docs/docs/ism/)を参照してください。機能改善や新機能の要望があれば、[こちら](https://github.com/opendistro-for-elasticsearch/index-management-kibana-plugin/issues)から気軽に issue を作成してください。プロジェクトにより深く関わりたい方は、[コントリビューションガイドライン](https://github.com/opendistro-for-elasticsearch/index-management-kibana-plugin/blob/master/CONTRIBUTING.md)も参照してください。

Open Distro の ISM プラグインを評価して私が得た大きな収穫は、Index State Management プラグインが [Amazon Elasticsearch Service](https://aws.amazon.com/elasticsearch-service/) と完全に互換性があり、そのまま動作するという点です。これにより、オンプレミスや社内向けには Open Distro for Elasticsearch を使い、本番ワークロードにはマネージドサービスを使うという使い分けができます。ハイブリッド環境を利用している場合は、マネージドサービスでの Index State Management 機能の動作について[こちら](https://docs.aws.amazon.com/elasticsearch-service/latest/developerguide/ism.html)を参照してください。

本記事の執筆にあたり協力してくれた ISM 検索エンジニアリングチームの Alolita Sharma、Sriram Kosuri、Drew Baugher に感謝します。
