---
title: "[翻訳] Data Prepper 2.10.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "kinesis", "opentelemetry"]
publication_name: "opensearch"
published: true
published_at: 2024-10-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-10-0/

## はじめに

Data Prepper 2.10 がリリースされました。主な新機能は 2 つあります。1 つは OpenSearch の `_bulk` API を模した API でデータを Data Prepper に送れるソース、もう 1 つは Amazon Kinesis Data Streams からの読み込みです。

## OpenSearch API ソース

これまで OpenSearch に直接データを取り込んでいた既存の OpenSearch クライアントの多くが、データをまず Data Prepper に送れるようになりました。OpenSearch の `_bulk` API を使うクライアントを変更しなくても、OpenSearch に送る前に Data Prepper のバッファリングと豊富なプロセッサーを利用できます。

新しく追加された Data Prepper のソース `opensearch_api` は、クライアントから REST で送られた [OpenSearch Document API の bulk 操作](https://opensearch.org/docs/latest/api-reference/document-apis/bulk/)のリクエストを受け付け、データを OpenSearch に取り込みます。このソースの動作は既存の `http` ソースとよく似ています。業界標準の暗号化方式である TLS/HTTPS と、HTTP basic 認証をサポートしています。受信したリクエストを解析して Data Prepper のイベントと関連するイベントメタデータを作成するので、`opensearch` シンクとそのまま組み合わせられます。リクエストボディは OpenSearch Document API の bulk 操作と互換性があり、index、create、delete、update のすべてのアクションをサポートします。

サポートする HTTP メソッドは以下の 2 つです。

```
POST _bulk
POST <index>/_bulk
```

2 つ目の API はパスでインデックスを指定するので、リクエストボディにインデックスを含める必要はありません。

また、OpenSearch Document API の bulk 操作のクエリパラメータのうち、以下をサポートしています。

- `pipeline`
- `routing`

このソースの使い方の例を以下に示します。

```yaml
version: "2"
opensearch-api-pipeline:
  source:
    opensearch_api:
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: "admin"
        password: "admin"
        index: "${getMetadata(\"opensearch_index\")}"
        action: "${getMetadata(\"opensearch_action\")}"
        document_id: "${getMetadata(\"opensearch_id\")}"
        routing: "${getMetadata(\"opensearch_routing\")}"
        pipeline: "${getMetadata(\"opensearch_pipeline\")}"
```

次のリクエストを例に考えます。

```
POST _bulk
{ "index": { "_index": "movies", "_id": "tt1979320" } }
{ "title": "Rush", "year": 2013 }
```

このリクエストは OpenSearch に取り込まれ、インデックス `movies` に、ドキュメント ID `tt1979320`、ドキュメントソース `{ "title": "Rush", "year": 2013 }` の新しいドキュメントが作成されます。

Data Prepper のメンテナーは、このソースを拡張して他のインデックス作成 API もサポートし、取り込み処理において OpenSearch クラスターの代わりを務められるようにしたいと考えています。詳細の確認やフィードバックは [Provide an OpenSearch API source #4180](https://github.com/opensearch-project/data-prepper/issues/4180) で行えます。

## Kinesis ソース

[Amazon Kinesis Data Streams](https://docs.aws.amazon.com/streams/latest/dev/introduction.html) は高速なストリーミングデータサービスです。Data Prepper には新たに `kinesis` ソースも追加されました。このソースを使うと、複数の Kinesis データストリームのストリームレコードを OpenSearch クラスターに取り込めます。レコードの読み込み開始位置は、トリミングされていない最も古いレコードと最新のレコードのどちらかを設定できます。さらに、エンドツーエンドの確認応答 (acknowledgement) を有効にすると、Kinesis データストリームの読み取り位置がチェックポイントとして記録されるので、レコードを重複して処理せずに済みます。

パイプラインの例を以下に示します。

```yaml
version: "2"
kinesis-pipeline:
  source:
    kinesis:
      codec:
        newline:
      streams:
        - stream_name: "MyStream1"
          initial_position: LATEST
          checkpoint_interval: "PT5M"
        - stream_name: "MyStream2"
          # Enable this if ingestion should start from the start of the stream.
          initial_position: EARLIEST
          consumer_strategy: "polling"
          polling:
            max_polling_records: 100
            idle_time_between_reads: "250ms"
```

## その他の機能と改善

Data Prepper 2.10 には、ほかにも以下の改善が含まれています。

- `kafka` ソースが、従来の SASL/PLAIN 認証に加えて、SASL/SCRAM による Apache Kafka クラスターへの認証をサポートしました。
- Amazon Simple Storage Service (Amazon S3) などのソースから OpenTelemetry のログを解析できるようになりました。新しい `otel_logs` コーデックは、OpenTelemetry Protocol (OTLP) の JSON 形式のファイルからデータを解析します。これにより、[AWS S3 Exporter for OpenTelemetry Collector](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/awss3exporter/README.md) で書き出した OpenTelemetry のログを Data Prepper で読み込めます。
- メンテナーはイベントキー用の内部キャッシュを追加して性能を改善しました。Data Prepper の管理者は、必要に応じてこのキャッシュを設定できます。

## 次のステップ

- Data Prepper をダウンロードするには、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページにアクセスしてください。
- Data Prepper の使い始め方については、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.11 などのリリースに向けて進行中の作業については、[Data Prepper Project Roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下のコミュニティメンバーに感謝します。

- [chenqi0805](https://github.com/chenqi0805) — Qi Chen
- [danhli](https://github.com/danhli) — Daniel Li
- [dependabot[bot]](https://github.com/apps/dependabot)
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [dlvenable](https://github.com/dlvenable) — David Venable
- [franky-m](https://github.com/franky-m)
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [jayeshjeh](https://github.com/jayeshjeh) — Jayesh Parmar
- [KarstenSchnitter](https://github.com/KarstenSchnitter) — Karsten Schnitter
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [LeeroyHannigan](https://github.com/LeeroyHannigan) — Lee
- [linghengqian](https://github.com/linghengqian) — Ling Hengqian
- [oeyh](https://github.com/oeyh) — Hai Yan
- [quanghungb](https://github.com/quanghungb) — qhung
- [san81](https://github.com/san81) — Santhosh Gandhe
- [sb2k16](https://github.com/sb2k16) — Souvik Bose
- [shenkw1](https://github.com/shenkw1) — Katherine Shen
- [srikanthjg](https://github.com/srikanthjg) — Srikanth Govindarajan
