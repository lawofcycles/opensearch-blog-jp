---
title: "[翻訳] Data Prepper 1.5.0 による S3 からのログ取り込み"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "s3", "sqs", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-06-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/s3-log-ingestion-using-data-prepper-1-5-0/

Data Prepper は、OpenSearch にデータを取り込むためのオープンソースのデータコレクターです。現在はトレース分析とログ分析のユースケースに対応しています。今年の初めには、[Fluent Bit](https://fluentbit.io/) などのツールから HTTP 経由でログを取り込む機能が加わりました。また、Data Prepper 1.4.0 ではコミュニティからのコントリビューションにより OpenTelemetry メトリクスの取り込みにも対応しました。

本日、Data Prepper のメンテナーは、[Amazon Simple Storage Service](https://aws.amazon.com/s3/) (Amazon S3) を source として使えるようになった Data Prepper 1.5.0 のリリースをお知らせします。

## 現状の課題

多くのチームが、ログの保存先として Amazon S3 などのクラウドオブジェクトストレージを使っています。AWS のサービスも、顧客が分析したい有用なログを Amazon S3 に書き込むことがよくあります。たとえば Application Load Balancer はアクセスログを S3 に書き込みます。ログ基盤を整備するうえで、こうしたログデータもアプリケーションログと一緒に扱いたいというニーズがあります。

S3 にログを書き込むのは AWS のサービスだけではありません。S3 は可用性の高いサービスで、大量のデータを受け入れる用途に非常に適しています。そのため、ログを S3 に送っているアプリケーション開発者もいます。

現状では、S3 からログデータを取り出すのは手間がかかり、開発者は S3 から読み込むコードを自分で書いています。そのコードの多くは、S3 イベント通知を受け取って S3 オブジェクトを解析するという、どこでも同じような処理の繰り返しです。さらに、ファイルのサイズや規模によっては問題が起きることもあります。

## ログのある場所から取り込む

こうした多くのチームが繰り返し抱える課題を解決するため、Data Prepper 1.5.0 では Amazon S3 をログデータの source として使えるようにしました。Data Prepper は、S3 の S3 イベント通知という機能を使ってログデータを取得します。この機能を使うと、S3 バケット内のオブジェクトが変更されるたびに、Amazon S3 が設定済みの送信先に通知を送ります。たとえば新しいオブジェクトが作成されると、S3 がその通知を送ります。S3 バケットは、新しいオブジェクトが書き込まれるたびに [Amazon Simple Queue Service](https://aws.amazon.com/sqs/) (Amazon SQS) のキューへイベント通知を送るよう設定できます。そのうえで、Data Prepper がその SQS キューからイベント通知を受け取るよう設定します。

Data Prepper は SQS キューをポーリングしてイベント通知を受け取ります。新しく作成されたオブジェクトがあれば、Data Prepper はそのオブジェクトを S3 から取得し、解析してイベントに変換します。最初のバージョンでは、次の 2 種類の形式を読み込めます。

1. 1 行形式のログ: 1 行のログが 1 つのイベントを表すログです。
2. JSON オブジェクト: Data Prepper は、大きな JSON 配列 1 つの中に小さなオブジェクトが並ぶ、よくある JSON 構造を想定しています。Data Prepper は小さなオブジェクトごとに 1 つのイベントを作成します。

また、Data Prepper は非圧縮のデータと Gzip で圧縮されたデータのどちらにも対応しています。

### 例

先ほど、Application Load Balancer のアクセスログに対応すると述べました。このログは従来型のログとして保存されます。ネットワークリクエスト 1 件がログファイルの 1 行になり、その行は決まった形式に従っています。また、Application Load Balancer のログは gzip で圧縮された状態で S3 に保存されます。

このログには多くの情報が含まれています。リクエストが HTTP、HTTPS、gRPC のどれかを判別できますし、リクエスト全体の処理にかかった時間と、アプリケーションが処理にかかった時間の両方を取得できます。ほかにも、最終的なステータスコード、User-Agent ヘッダー、AWS X-Ray のトレース情報も得られます。これらの情報の多くはアプリケーションログにも含まれていますが、Application Load Balancer のログからは、アプリケーションにリクエストを送る前に Application Load Balancer がリクエストを失敗させた理由もわかります。

Application Load Balancer のログの例を次に示します。

```text
http 2022-06-22T20:18:15.398914Z app/awseb-AWSEB-1HEOQDG4Y6178/7714ad4a617cc2b1 72.29.185.16:4131 172.31.10.112:80 0.000 0.001 0.000 403 403 236 119 "GET http://myexample.com:80/orders/ad2f0b17-c32e-450c-b702-58037795939a HTTP/1.1" "python-requests/2.23.0" - - arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/awseb-AWSEB-7GYGTFHE3TC80/285a7d99a833502a "Root=1-62b32917-528df45625f90fd94b858e78" "-" "-" 0 2022-06-22T20:18:15.397000Z "forward" "-" "-" "172.31.10.104:80" "403" "-" "-"
```

Data Prepper は S3 source でこれらのオブジェクトを読み込み、データに grok 処理を施して、1 行のログよりもはるかに情報の多いドキュメントを OpenSearch に作成できます。その方法を次のパイプラインで示します。

最初の部分は `s3` source です。これは Data Prepper 1.5.0 で新たに追加されました。

その後にプロセッサーのチェーンが続きます。チェーンには `grok` プロセッサーが 3 つあります。1 つ目はログの行を複数の部分に分割します。残りの 2 つは、一部の部分をさらに分割して、より細かい情報を取り出します。続いて date プロセッサーが、S3 からデータを受け取った時刻を表すタイムスタンプを追加します。

これらの処理を終えたデータは、`opensearch` sink を通じて設定済みの OpenSearch クラスターに送られます。

```yaml
log-pipeline:
  source:
    s3:
      notification_type: "sqs"
      compression: "gzip"
      codec:
        newline:
      sqs:
        queue_url: "https://sqs.us-east-1.amazonaws.com/12345678910/ApplicationLoadBalancer"
      aws:
        region: "us-east-1"
        sts_role_arn: "arn:aws:iam::12345678910:role/Data-Prepper"

  processor:
    - grok:
        match:
          message: ["%{DATA:type} %{TIMESTAMP_ISO8601:time} %{DATA:elb} %{DATA:client} %{DATA:target} %{BASE10NUM:request_processing_time} %{DATA:target_processing_time} %{BASE10NUM:response_processing_time} %{BASE10NUM:elb_status_code} %{DATA:target_status_code} %{BASE10NUM:received_bytes} %{BASE10NUM:sent_bytes} \"%{DATA:request}\" \"%{DATA:user_agent}\" %{DATA:ssl_cipher} %{DATA:ssl_protocol} %{DATA:target_group_arn} \"%{DATA:trace_id}\" \"%{DATA:domain_name}\" \"%{DATA:chosen_cert_arn}\" %{DATA:matched_rule_priority} %{TIMESTAMP_ISO8601:request_creation_time} \"%{DATA:actions_executed}\" \"%{DATA:redirect_url}\" \"%{DATA:error_reason}\" \"%{DATA:target_list}\" \"%{DATA:target_status_code_list}\" \"%{DATA:classification}\" \"%{DATA:classification_reason}"]
    - grok:
        match:
          request: ["(%{NOTSPACE:http_method})? (%{NOTSPACE:http_uri})? (%{NOTSPACE:http_version})?"]
    - grok:
        match:
          http_uri: ["(%{WORD:protocol})?(://)?(%{IPORHOST:domain})?(:)?(%{INT:http_port})?(%{GREEDYDATA:request_uri})?"]
    - date:
        from_time_received: true
        destination: "@timestamp"

  sink:
    - opensearch:
        hosts: [ "https://localhost:9200" ]
        username: "admin"
        password: "admin"
        index: alb_logs
```

Data Prepper の `grok` プロセッサーや `mutate` プロセッサーなどを使えば、ほかのログソースからも取り込めます。

## 今後の拡張の可能性

最初のバージョンが対応する codec は、1 行形式のログと JSON の 2 つだけです。今後は、複数行のログや Apache Parquet などの codec を追加する余地があります。また、異なる source や sink の間で共有できる codec を Data Prepper の中核の概念として持つことも有益かもしれません。Data Prepper に codec の概念を追加することについては、[こちらの GitHub の機能リクエスト](https://github.com/opensearch-project/data-prepper/issues/1532) にコメントをお寄せください。

## その他の変更点

- **インデックス管理の無効化**: Data Prepper は OpenSearch のインデックスを管理できます。これにより、Data Prepper と OpenSearch でトレース分析を始めやすくなります。一方で、セキュリティ要件により、Index State Management (ISM) のポリシー、テンプレート、インデックスを作成するのに必要な権限を Data Prepper に付与できないチームもあります。こうしたチームは、インデックスを OpenSearch で直接管理したい場合があります。Data Prepper では、あらゆる種類のインデックス管理を無効にできるようになりました。これにより、Data Prepper が OpenSearch クラスターに対して必要とする権限を減らせます。
- **メトリクスのカスタムタグ**: Data Prepper は、自身の稼働状況を示すメトリクスを出力します。Data Prepper の管理者は、このメトリクスで Data Prepper とそのパイプラインの健全性を監視できます。今回から、管理者はこれらのメトリクスにカスタムタグを追加できるようになりました。タグを使うと Data Prepper のメトリクスを整理しやすくなります。

## 今後の予定

今後の予定を確認するには [Data Prepper のロードマップ](https://github.com/orgs/opensearch-project/projects/221) を参照してください。メンテナーは Data Prepper 2.0 に向けて作業を進めています。Data Prepper 2.0 には、イベントの [条件付きルーティング](https://github.com/opensearch-project/data-prepper/issues/1007) と、ログ集約のための [コア機能としてのピア転送](https://github.com/opensearch-project/data-prepper/issues/700) が含まれる予定です。
