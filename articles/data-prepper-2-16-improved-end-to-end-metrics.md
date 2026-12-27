---
title: "[翻訳] Data Prepper 2.16: エンドツーエンドのメトリクス処理を改善"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "prometheus", "opentelemetry", "observability"]
publication_name: "opensearch"
published: true
published_at: 2026-07-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-prepper-2-16-improved-end-to-end-metrics/

OpenSearch Data Prepper のメンテナーは、Data Prepper 2.16 のリリースを発表しました。多くの機能を含むこのリリースでは、プル型の Prometheus ソースと OpenSearch の時系列データベース (TSDB) への直接取り込みにより、メトリクスを収集から保存まで一貫して扱えるようになりました。また、OpenSearch のプル型取り込み (pull-based ingestion) を実験的機能として導入しています。このほかにも、OpenSearch シンクの新機能、OTLP シンクでの OpenTelemetry Protocol (OTLP) ログのサポート、CloudWatch Logs シンクの改善、大幅に改良されたファイルソースが含まれています。

## プル型の Prometheus ソース

Data Prepper 2.15 では、Prometheus サーバーから送られてくる Remote Write リクエストを受け付ける Prometheus ソースが導入されました。しかし環境によっては Remote Write を有効にできず、代わりに `/metrics` エンドポイントを公開して、定期的にスクレイプしてもらう構成になっています。

Data Prepper 2.16 では、この Prometheus ソースにプル型のスクレイパーが加わりました。1 つ以上のターゲット URL を設定すると、ソースは各 URL を定期的にスクレイプし、Prometheus のテキスト形式 (text exposition format) をパースして、各サンプルを Remote Write の経路と同じメトリクスイベントに変換します。スクレイパーは、スクレイプ間隔とタイムアウトの設定、HTTP basic 認証と bearer token 認証、Transport Layer Security (TLS) に対応しています。`insecure: true` を明示的に設定しない限り、ターゲットには HTTPS を使う必要があります。

以下のパイプラインは、node exporter とサービスを 15 秒ごとにスクレイプし、メトリクスを OpenSearch に書き込む例です。

```yaml
prometheus-pipeline:
  source:
    prometheus:
      scrape:
        targets:
          - url: "https://node-exporter.example.com:9100/metrics"
          - url: "https://my-service.example.com:8080/metrics"
        scrape_interval: 15s
        scrape_timeout: 10s
        authentication:
          http_basic:
            username: "scraper"
            password: "..."
  sink:
    - opensearch:
        hosts: ["https://localhost:9200"]
        index: "metrics-prometheus"
```

## OpenSearch TSDB への取り込み

OpenSearch の [Time-Series Database プラグイン](https://github.com/opensearch-project/time-series-db)は、メトリクス専用のストレージエンジンを提供します。サンプルを 1 件ずつ個別の Lucene ドキュメントとして保存するのではなく、複数のサンプルをチャンクに圧縮して保存するため、ストレージ使用量が小さくなり、系列に対するクエリも速くなります。

Data Prepper 2.16 では、OpenSearch シンクに新しい `index_type: tsdb` オプションが追加され、TSDB エンジンに直接取り込めるようになりました。このオプションを設定すると、シンクは各メトリクスイベントを TSDB エンジンが想定するドキュメント形式に変換します。各ドキュメントには、ラベルの keyword、エポックミリ秒のタイムスタンプ、double 型の値、タイムスタンプの範囲が含まれます。ゲージとカウンターはサンプルごとに 1 ドキュメントになります。ヒストグラムとサマリーは、バケットまたは分位点ごとに 1 ドキュメントへ展開し直され、対応する `_count` と `_sum` の系列も合わせて生成されます。シンクはデフォルトのインデックステンプレートもインストールするので、新しい TSDB インデックスには最初の書き込み時に正しいマッピングが適用されます。

以下のパイプラインは、新しいプル型ソースで取得した Prometheus メトリクスを OpenSearch の TSDB インデックスに書き込む例です。

```yaml
metrics-tsdb-pipeline:
  source:
    prometheus:
      scrape:
        targets:
          - url: "https://node-exporter.example.com:9100/metrics"
        scrape_interval: 15s
  sink:
    - opensearch:
        hosts: ["https://localhost:9200"]
        index: "metrics-tsdb"
        index_type: tsdb
```

## OpenSearch のプル型取り込み (実験的機能)

従来、Data Prepper は Bulk API を使ってドキュメントを OpenSearch にプッシュしており、取り込みのスループットはインデックス作成の処理に左右されていました。Data Prepper 2.16 では、このモデルを逆転させる OpenSearch の[プル型取り込み](https://docs.opensearch.org/latest/api-reference/document-apis/pull-based-ingestion/)を実験的にサポートします。Data Prepper はドキュメントをプッシュする代わりに Apache Kafka トピックなどのストリーミングソースに書き込み、`ingestion_source` を設定した OpenSearch インデックスがそのドキュメントを取得します。これにより取り込みとインデックス作成が切り離され、OpenSearch は自身のペースでデータを取り込めます。

今回はプル型取り込みサポートの第 1 段階であり、実験的機能という位置づけです。対象は、OpenSearch 側でプル型取り込みを設定済みの既存インデックス 1 つです。プル型取り込みを設定するには、OpenSearch シンクに `pull_indexing` ブロックを追加します。このブロックの `engine` フィールドで、ストリーミングの転送方式を指定します。Data Prepper には `kafka` エンジンが同梱されており、Kafka クラスターを指す `bootstrap_servers` のリストを指定する必要があります。ドキュメントは、ドキュメント ID の Murmur3 ハッシュに基づいて Kafka のパーティションに振り分けられます。これは OpenSearch 自身のシャードルーティングと同じ方式です。

この機能は実験的機能なので、明示的に有効にする必要があります。実験的機能を有効にするには、`data-prepper-config.yaml` ファイルに以下を追加します。

```yaml
experimental:
  enable_all: true
```

第 1 段階では、以下の制約があります。

- `document_id` と `document_version` の両方が必須です。ドキュメント ID またはバージョンを解決できないイベントは失敗します。
- 対象のインデックスは、`ingestion_source` を設定した状態で事前に作成しておく必要があります。Data Prepper はインデックスを作成しません。
- サポートするアクションは `index`、`create`、`delete` のみです。

以下のパイプラインは、任意のソースから読み取ったドキュメントを Kafka 経由でプル型の OpenSearch インデックスに書き込む例です。

```yaml
pull-ingestion-pipeline:
  source:
    # ... any source, such as http, otel, or s3 ...
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        index: "my-index"
        document_id: "${/doc_id}"          # required for pull-based ingestion
        document_version: "${/timestamp}"  # required for pull-based ingestion
        action: "index"                    # index, create, or delete
        pull_indexing:
          engine:
            kafka:
              bootstrap_servers:
                - "kafka:9092"
```

## OpenSearch シンクの機能強化

Data Prepper 2.16 では、OpenSearch シンクに以下の機能が追加されました。

- **条件付きのスクリプト更新** ([#3563](https://github.com/opensearch-project/data-prepper/issues/3563)): シンクがスクリプトによる update と upsert を実行できるようになりました。OpenSearch は既存のドキュメントを上書きせず、update スクリプトを使って既存のドキュメントと受信したドキュメントを比較評価します。これにより、フィールド単位の last-write-wins (後勝ち)、カウンター、部分的なマージといったパターンを実現できます。受信するドキュメントには、スクリプトが参照するフィールドが含まれている必要があります。
- **クライアント証明書認証** ([#633](https://github.com/opensearch-project/data-prepper/issues/633)): Data Prepper がクライアント証明書 (相互 TLS) で OpenSearch に認証できるようになりました。単独でも、HTTP basic 認証と組み合わせても使えます。
- **リバースプロキシのサポート** ([#6654](https://github.com/opensearch-project/data-prepper/issues/6654)): `https://host/os` のようにパスプレフィックス配下で提供される OpenSearch にシンクが対応しました。リバースプロキシの背後にあるクラスターに対して Data Prepper を使えます。

以下のシンクは、受信したフィールドを既存のドキュメントにマージするスクリプトベースの upsert を実行する例です。

```yaml
sink:
  - opensearch:
      hosts: ["https://opensearch:9200"]
      index: "my-index"
      action: "upsert"
      document_id: "${/id}"
      script:
        source: "ctx._source.putAll(params.doc)"
        params:
          doc: "${/doc}"
```

## OTLP シンクでの OpenTelemetry ログ

これまで OTLP シンクはトレースのみに対応しており、リクエストには常に AWS Signature Version 4 の署名名としてハードコードされた `xray` を使っていました。Data Prepper 2.16 ではシンクを汎用化し、トレースに加えて OpenTelemetry のログも送信できるようにしました。また、Signature Version 4 の署名サービス名を設定できるようになり、すべてのリクエストに独自の HTTP ヘッダーを追加することもできます。これらの変更により、AWS X-Ray に限らず、OTLP 互換のあらゆるバックエンドでシンクを使えます。シンクはパイプラインを流れるイベントに応じて OTLP のシグナルを自動的に選択するため、ログイベントはログとして、スパンイベントはトレースとしてエクスポートされます。これらの変更には後方互換性があり、既存のトレース用の設定は変更なしでそのまま動作します。

以下のパイプラインは、署名サービス名を上書きし、独自ヘッダーを追加して、ログを OTLP エンドポイントに送信する例です。

```yaml
otlp-logs-pipeline:
  source:
    # ... any log source ...
  sink:
    - otlp:
        endpoint: "https://my-otlp-endpoint.example.com:443"
        service_name: "my-service"   # overrides the SigV4 signing service name
        additional_headers:
          x-custom-header: "my-value"
        max_retries: 3
        threshold:
          max_events: 512
          max_batch_size: "1mb"
          flush_timeout: "200ms"
        aws:
          region: "us-east-1"
          sts_role_arn: "arn:aws:iam::123456789012:role/MyRole"
```

## CloudWatch Logs シンクの機能強化

Data Prepper 2.16 では、CloudWatch Logs シンクに以下の機能が追加され、運用しやすくなりました。

- **ロググループとログストリームの自動作成** ([#6861](https://github.com/opensearch-project/data-prepper/issues/6861)): 新しい `create_log_group` オプションと `create_log_stream` オプション (どちらもデフォルトは `false`) を有効にすると、設定したロググループとログストリームが存在しない場合に、シンクが起動時にそれらを作成します。これにより、パイプラインは失敗せずに必要なリソースを自分で用意できます。これらのオプションを有効にするには、`logs:CreateLogGroup` 権限と `logs:CreateLogStream` 権限が必要です。
- **エンティティ属性** ([#6860](https://github.com/opensearch-project/data-prepper/issues/6860)): 新しい `entity` ブロックは、すべての `PutLogEvents` リクエストに CloudWatch の[エンティティ](https://docs.aws.amazon.com/AmazonCloudWatchLogs/latest/APIReference/API_Entity.html)のメタデータを付与します。エンティティの識別には `key_attributes` を使い、説明にはオプションの `attributes` を使います。このメタデータは、CloudWatch の[エンティティベースの関連付け](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/how-does-related-telemetry-work.html)に使われます。

以下のシンクは、必要に応じてロググループとログストリームを作成し、各リクエストにエンティティのメタデータを付与する例です。

```yaml
sink:
  - cloudwatch_logs:
      aws:
        region: "us-east-1"
        sts_role_arn: "arn:aws:iam::123456789012:role/Data-Prepper"
      log_group: "/my/service/logs"
      log_stream: "my-stream"
      create_log_group: true
      create_log_stream: true
      entity:
        key_attributes:
          Type: "RemoteService"
          Name: "okta_auth0"
        attributes:
          AWS.ServiceNameSource: "UserConfiguration"
```

## ファイルソースの tail サポート

これまでのファイルソースは、1 回読んだら終わりのリーダーでした。ファイルを開き、先頭から末尾までパースして終了します。バッチ形式の取り込みならこれで問題ありませんが、継続的に追記されたりローテーションされたりするログファイルには使えません。稼働中のログを監視するには、別のツールを使う必要がありました。

Data Prepper 2.16 では、ファイルソースに tail モードが追加されました。`tail: true` を設定すると、ソースは設定したパスの変更を監視し、書き込まれた新しい行を順次読み取り、ローテーションをまたいで読み続けます。ファイルは先頭 1 KB のバイト列から求めたフィンガープリントで識別するため、名前の変更や移動があってもデータが重複しません。glob パターンによる複数パスの指定や除外パスの指定ができます。新しいパイプラインが既存ファイルの先頭から読むか末尾以降だけを読むかも選べます。さらにチェックポイントをディスクに保存しておけば、再起動後は最後に記録した位置から読み取りを再開します。tail モードは、ほかのソースと同じコーデック、圧縮、エンドツーエンドの確認応答 (acknowledgment) のオプションに対応しています。

ファイルソースはローカルのファイルシステムから読み取るため、Data Prepper は tail 対象のファイルに直接アクセスできる必要があります。本番環境では、中央のクラスターから共有ボリュームを介して読む、サイドカーとして動かす、ホストごとのワークロードとして動かす、といった形でログの近くで Data Prepper を実行することになります。どの構成でも実行時の動作は同じです。ソースはファイルごとのバイトオフセットをディスク上のチェックポイントに保存し、再起動やローリングデプロイの後はチェックポイントを読み直して、最後に記録した位置から正確に再開します。そのため、再デプロイしてもデータの重複や欠落は発生しません。

以下のパイプラインは、ディレクトリ内の Nginx アクセスログを tail し、各行を JSON コーデックでパースして、イベントを OpenSearch に書き込む例です。

```yaml
nginx-pipeline:
  source:
    file:
      tail: true
      paths:
        - "/var/log/nginx/*.log"
      exclude_paths:
        - "/var/log/nginx/error.log"
      start_position: END
      codec:
        json:
      checkpoint_file: "/var/lib/data-prepper/nginx-checkpoint.json"
      acknowledgments: true
  sink:
    - opensearch:
        hosts: ["https://localhost:9200"]
        index: "nginx-access"
```

## 新しい `filter_list` プロセッサー

既存の mutate-event プロセッサーはイベントのキーを操作対象とするため、配列の中で条件に一致する *要素* だけを残す方法はこれまでありませんでした。新しい `filter_list` プロセッサーは、`iterate_on` で指定した配列を走査し、`keep_element_when` の式が `true` になる要素を残します。デフォルトでは元の配列をその場で書き換えます。結果を別のキーに書き込むには `target` を設定します。

以下のパイプラインでは、`items` 配列のうち `status` が `active` の要素だけを残します。

```yaml
processor:
  - filter_list:
      iterate_on: "items"
      keep_element_when: '/status == "active"'
```

## その他の主な変更点

このリリースには、以下の改善も含まれています。

- 新しい `otel_traces` 入力コーデックは、JSON 形式または Protobuf 形式の OpenTelemetry トレースをスパンイベントにデコードします。入力コーデックなので、Amazon S3 などコーデックを受け付けるすべてのソースで使えます。これにより、プル型のトレースパイプラインを構築できます。
- Iceberg ソースが `identifier_columns` のハッシュでレコードをシャッフルするようになり、`DELETE` と `INSERT` の組が同じ場所に集まるようになりました。これにより、変更データキャプチャ (CDC) パイプラインで `UPDATE` と `DELETE` を含むスナップショットを処理する際の正確性とスケーラビリティの問題が修正されました。
- OpenSearch ソースが、Amazon OpenSearch Serverless ではデフォルトで Point-in-Time (PIT) 検索を使うようになりました ([#6335](https://github.com/opensearch-project/data-prepper/issues/6335))。これは、Serverless で以前のデフォルト動作に依存しているパイプラインにとっては破壊的変更です。
- CloudWatch Logs シンクがアップロード処理で予期しないエラーを捕捉するようになりました。エラー発生時は `cloudWatchLogsUnhandledError` メトリクスを記録し、そのバッチの確認応答を解放します。これにより、確認応答を使うソースが停止せずに処理を続けられます ([#6887](https://github.com/opensearch-project/data-prepper/issues/6887))。

Data Prepper 2.16 には、合計で 7 件の新機能と 14 件の機能強化が含まれています。全体の一覧は[リリースノート](https://github.com/opensearch-project/data-prepper/releases/tag/2.16.0)を参照してください。

## はじめに

Data Prepper 2.16 を使い始めるには、以下のリソースを参照してください。

- すべての変更点は [2.16.0 のリリースノート](https://github.com/opensearch-project/data-prepper/releases/tag/2.16.0)を参照してください。
- Data Prepper は [Download & Get Started](https://opensearch.org/downloads.html) ページからダウンロードできます。
- Data Prepper の使い方は、[Getting started with OpenSearch Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper で今後予定されている作業は、[Data Prepper Project Roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下のコミュニティメンバーに感謝します。

- [bagmarnikhil](https://github.com/bagmarnikhil) — Nikhil Bagmar
- [Davidding4718](https://github.com/Davidding4718) — Siqi Ding
- [DayneD89](https://github.com/DayneD89)
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [divbok](https://github.com/divbok) — Divyansh Bokadia
- [Divyaasm](https://github.com/Divyaasm) — Divya Madala
- [dlvenable](https://github.com/dlvenable) — David Venable
- [engechas](https://github.com/engechas) — Chase
- [gaiksaya](https://github.com/gaiksaya) — Sayali Gaikawad
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [JannikBrand](https://github.com/JannikBrand) — Jannik Brand
- [Keyur-S-Patel](https://github.com/Keyur-S-Patel) — Keyur Patel
- [kiran536](https://github.com/kiran536)
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [LaszloKovacs9001](https://github.com/LaszloKovacs9001) — Laszlo Kovacs
- [lawofcycles](https://github.com/lawofcycles) — Sotaro Hikita
- [LeilaMoussa](https://github.com/LeilaMoussa) — Leila Moussa
- [nishantKadivar](https://github.com/nishantKadivar)
- [oeyh](https://github.com/oeyh) — Hai Yan
- [Pigueiras](https://github.com/Pigueiras) — Luis Pigueiras
- [ps48](https://github.com/ps48) — Shenoy Pratik
- [SAY-5](https://github.com/SAY-5) — Sai Asish Y
- [sb2k16](https://github.com/sb2k16) — Souvik Bose
- [shreyah963](https://github.com/shreyah963) — Shreya Bhatta
- [simonelbaz](https://github.com/simonelbaz) — Simon Elbaz
- [srikanthpadakanti](https://github.com/srikanthpadakanti) — Srikanth Padakanti
- [Utkarsh-Aga](https://github.com/Utkarsh-Aga) — Utkarsh Agarwal
- [vamsimanohar](https://github.com/vamsimanohar) — Vamsi Manohar
- [yavmanis](https://github.com/yavmanis)
- [Zhangxunmt](https://github.com/Zhangxunmt) — Xun Zhang
