---
title: "[翻訳] OpenSearch Alerting 入門"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "alerting", "monitoring", "loganalytics"]
publication_name: "opensearch"
published: true
published_at: 2021-10-20
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/alerting-intro/

OpenSearch ではログデータの取り込み、保護、検索、可視化、分析を簡単に行えるため、ログ分析は OpenSearch の代表的なユースケースの 1 つになりました。自動化された [アラート機能](https://opensearch.org/docs/latest/monitoring-plugins/alerting/index/) を使うと、取り込んだデータから問題を自動で検出できます。問題を検出したら、Slack やメールなどの外部システムにアラートを送れます。たとえば、アプリケーションログで HTTP 503 エラーが 1 時間に 5 件を超えたらアラートを作成して Slack チャンネルに通知する、といった使い方ができます。本記事では、アラートポリシーを設定する手順を追いながら、[Alerting プラグイン](https://opensearch.org/docs/monitoring-plugins/alerting/index/) の動作の仕組みを説明します。

## アラート用の monitor を設定する

OpenSearch クラスタをまだ用意していない場合は、始める前に [OpenSearch with Docker Compose](https://opensearch.org/downloads.html) でクラスタを構築することをおすすめします。

OpenSearch クラスタが起動したら、monitor を設定します。最初に、監視対象のインデックスを選びます。既存のインデックスを使っても、新しく作成してもかまいません。サンプルのインデックスを作成するには、ターミナルで以下の curl コマンドを実行します。

```bash
curl -X PUT -u admin:admin --insecure 'https://localhost:9200/sample-logs' -H 'Content-Type:application/json' -d '{
  "mappings": {
    "properties": {
      "@timestamp": {
        "type": "date"
      },
      "host_address": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      },
      "http_code": {
        "type": "integer"
      },
      "message": {
        "type": "text"
      }
    }
  }
}'
```

次に、このインデックスに取り込まれたデータに対して自動でアラートを受け取るための [monitor](https://opensearch.org/docs/latest/monitoring-plugins/alerting/monitors/) を作成します。monitor は OpenSearch Dashboards の Alerting UI からも REST API からも作成できます。UI では対話的に monitor を作成でき、monitor のクエリが正しいか、性能に問題がないかを確認する検証機能もあります。一方、API はプログラムから設定するときに使います。たとえば、複数のクラスタで設定を共有する自動化スクリプトを作るときに API が役立ちます。`sample-logs` インデックスに対する monitor を [作成](https://opensearch.org/docs/monitoring-plugins/alerting/api/#create-monitor) するには、以下の curl コマンドを実行します。

```bash
curl -XPOST -u admin:admin --insecure  'https://localhost:9200/_plugins/_alerting/monitors?pretty' -H 'Content-Type:application/json' -d'{
  "name": "sample-monitor",
  "enabled": true,
  "inputs": [
    {
      "search": {
        "indices": [
          "sample-logs"
        ],
        "query": {
          "size": 0,
          "aggregations": {},
          "query": {
            "bool": {
              "filter": {
                "range": {
                  "@timestamp": {
                    "from": "||-1h",
                    "to": ""
                  }
                }
              },
              "must": {
                "term": {
                  "http_code": 403
                }
              }
            }
          }
        }
      }
    }
  ],
  "schedule": {
    "period": {
      "interval": 10,
      "unit": "MINUTES"
    }
  },
  "triggers": [
    {
      "name": "count-trigger",
      "severity": "1",
      "condition": {
        "script": {
          "source": "ctx.results[0].hits.total.value > 5",
          "lang": "painless"
        }
      },
      "actions": []
    }
  ]
}'
```

### monitor の定義で押さえておくべき項目

1. **Schedule (スケジュール):** monitor を実行する間隔を定義します。値は、インデックスされたデータに対してどのくらいの頻度でアラートを出したいか、インデックスの取り込みレート、ドキュメントが生成されてから OpenSearch に届くまでに想定される最大遅延をもとに決めます。
2. **Indices (インデックス):** monitor のクエリを実行する対象として、1 つ以上の OpenSearch インデックスを指定する必要があります。複数のインデックスのデータを監視したい場合は、インデックス名にワイルドカード (*) を使えます。監視対象のインデックスは、日付フィールドを 1 つ以上持つ時系列データである必要があります。
3. **Extraction query (抽出クエリ):** 抽出クエリは、monitor が定義したスケジュールで実行する OpenSearch の [DSL クエリ](https://opensearch.org/docs/opensearch/query-dsl/full-text) です。DSL クエリの書き方には多くの選択肢があります。今回のサンプルでは、時刻フィールドに対する `range filter` 句と `http_code` に対する `must` 句を組み合わせた `bool` クエリを使っています。
4. **Trigger (トリガー):** トリガーは、満たされたときにアラートを生成する条件です。アラートを生成するには、monitor ごとに少なくとも 1 つのトリガーを定義する必要があります。トリガーを作成するには、トリガー条件とアラートの重大度を定義します。アラートの重大度は、そのアラートがどれだけ重要かを示すために使います。トリガー条件にはインラインの [Painless スクリプト](https://opensearch.org/docs/latest/monitoring-plugins/alerting/monitors/#create-triggers) を使い、このスクリプトは **true** か **false** を返します。true を返したときに条件を満たしたことになります。抽出クエリの結果は、トリガーの中で `ctx.results[0]` 変数から参照できる点も覚えておいてください。今回の例では、抽出クエリのヒット件数が 5 を超えたときにトリガーが `true` を返します。
5. **Actions (アクション):** トリガー条件を満たすと、一連のアクション (Slack チャンネルへの通知送信など) が実行されます。アクションの設定は任意です。

monitor を作成するコマンドを実行したら、以下のコマンドで monitor が作成されたことを確認できます。

```bash
curl -X GET -u admin:admin --insecure  'https://localhost:9200/_plugins/_alerting/monitors/_search?pretty' -H 'Content-Type:application/json' -d'{
  "query": {
    "match" : {
      "monitor.name": "sample-monitor"
    }
  }
}'
```

## monitor はいつ、どのように実行されるか

サンプルの monitor を設定したので、その動作の仕組みを説明します。monitor は OpenSearch のデータノード上で定期ジョブとして実行されます。以下の図に、サンプルの monitor の 4 回分の実行を示します。monitor を午前 8:00 に作成したとすると、1 回目の実行 (`run-1`) は午前 8:00 に始まり、タイムスタンプが午前 7:00 から 8:00 の間にあるドキュメントを検索結果として返します。同じように、`run-2` は午前 8:10 に実行され、午前 7:10 から 8:10 の間の検索結果を返します。`run-1` では条件に一致するドキュメントが 5 件しかないため、トリガー条件を満たしません。一方、午前 8:10 の `run-2` ではクエリが 6 件のドキュメントを返してトリガー条件を満たすため、アラートが作成されます。`run-3` でもトリガー条件を満たしたままなので、アラートはアクティブのままです。最後に `run-4` でトリガー条件を満たさなくなり、アラートの状態が「Active」から「Completed」に変わります。ドキュメントのインデックス作成が大きく遅れると、アラートを取りこぼす可能性がある点に注意してください。たとえば以下の図で、タイムスタンプが午前 7:00 から 7:10 の間にある新しいドキュメントが午前 8:00 以降に届いた場合、そのドキュメントは `run-2`、`run-3`、`run-4` の抽出クエリの結果に含まれません。

![](/images/alerting-intro/02374f7fae69.png)

monitor が動くようになったので、アラートを発生させてみます。以下のコマンドで `sample-logs` インデックスにデータを取り込みます。**アラートを発生させるには、タイムスタンプを直近 1 時間以内の時刻に変更してください。**

```bash
curl -X POST -u admin:admin --insecure 'https://localhost:9200/sample-logs/_doc?pretty' -H 'Content-Type:application/json' -d '{
"@timestamp": "2021-10-11T10:30:12",
"host_address": "10.12.120.228",
"http_code": 403,
"message": "Hello! This is a sample response."
}‘
```

:::message
訳注: 原文のコマンドは最後の閉じ引用符が `‘` (いわゆるスマートクォート) になっています。実行するときは ASCII の `'` に置き換えてください。
:::

次に、Alerting UI か以下の API コマンドでアラートを確認します。

```bash
curl -X GET -u admin:admin --insecure  'https://localhost:9200/_plugins/_alerting/monitors/alerts`?pretty`'
```

アラートが発生している場合は、Alerting UI か以下のコマンドでアラートを確認済み (acknowledge) にすると、通知が送られ続けるのを止められます。

```bash
curl -X POST -u admin:admin --insecure  'https://localhost:9200/_plugins/_alerting/monitors/<monitor_id>/_acknowledge/alerts?pretty' -H 'Content-Type:application/json' -d'{
    "alerts": ["`<alert_id>`"]
}'
```

:::message
訳注: 原文の 2 つのコマンドにはバッククォート (`` ` ``) が混入しています。実行するときは、アラート取得の URL を `https://localhost:9200/_plugins/_alerting/monitors/alerts?pretty` に、acknowledge のリクエストボディを `"alerts": ["<alert_id>"]` (`<alert_id>` は実際のアラート ID に置き換える) にしてください。
:::

## アラートのライフサイクル

アラートを発生させたところで、アラートのライフサイクルをもう少し詳しく見ていきます。以下の図では、アラートの状態を頂点、状態の遷移を辺で示します。アラートの状態は、対応する monitor が実行されるたびに評価されます。

![](/images/alerting-intro/0cee0aa5cbdf.png)

1. まず、トリガーに設定したアクションが正常に実行されると、アラートは ACTIVE 状態で作成され、`.opendistro-alertings-alerts` インデックスに保存されます。
2. アクションの実行に失敗した場合、アラートは ERROR 状態で作成されます。
3. ACTIVE になったアラートは、ユーザーが確認済みにする操作を行うと ACKNOWLEDGE 状態に変わります。この操作は、アラートの原因に対処している間や、ERROR 状態のアラートを修正している間に通知を止めるために使います。
4. 対応する monitor またはトリガーが削除されると、アラートは DELETE 状態になり、`.opendistro-alertings-alert-history-*` インデックスに移されます。
5. 次の monitor の実行で対応するトリガー条件が false と評価されると、アラートの状態は COMPLETED に移ります。COMPLETED になったアラートは `.opendistro-alertings-alert-history-*` インデックスに保存されます。

:::message
訳注: 原文の index 名は綴りが誤っています。正しくは `.opendistro-alerting-alerts` と `.opendistro-alerting-alert-history-*` です。
:::

デフォルトでは、アラートはクラスタに 60 日間保存されます。この期間は `plugins.alerting.alert_history_retention_period` 設定で変更できます。設定の一覧は [アラート設定のドキュメント](https://opensearch.org/docs/monitoring-plugins/alerting/settings/) を参照してください。

## まとめ

OpenSearch のアラート機能を使うと、大量のデータを継続的に監視できます。本記事でその使い方を紹介しました。ご自身のユースケースでぜひ試してみてください。[フィードバック](https://github.com/opensearch-project/alerting/issues) もお待ちしています。次回の記事では、アラート機能のセキュリティを取り上げ、OpenSearch の監査ログに対してアラートを設定する方法を詳しく説明する予定です。
