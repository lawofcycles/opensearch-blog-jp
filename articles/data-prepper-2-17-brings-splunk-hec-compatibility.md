---
title: "[翻訳] Data Prepper 2.17 で Splunk HEC 互換と JDBC の source coordination に対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "splunk", "opentelemetry", "observability"]
publication_name: "opensearch"
published: true
published_at: 2026-11-12
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-prepper-2-17-brings-splunk-hec-compatibility-and-jdbc-source-coordination/

**TL;DR:** Data Prepper 2.17 では、Splunk HEC 互換のソースが追加されました。既存の Splunk フォワーダーや HEC クライアントは、クライアント側を変更せずに OpenSearch へデータを送信できます。このほか、複数フィードへの対応と障害の分離を実現するために書き直した RSS ソース、PostgreSQL や MySQL を使ってマルチノードクラスターをスケールさせる JDBC の source coordination ストア、水平スケールした OpenTelemetry 環境での負荷分散を改善する gRPC の接続寿命の設定が加わりました。

OpenSearch Data Prepper のメンテナーは、Data Prepper 2.17 のリリースを発表しました。Data Prepper は、既存の Splunk フォワーダーや HTTP Event Collector (HEC) クライアントからのデータを、クライアント側の変更なしで受け付けるようになりました。これにより、Splunk 向けに出力しているデータを OpenSearch へ送りやすくなります。また、このリリースでは RSS ソースを書き直し、複数の RSS フィードや Atom フィードを安定して取り込めるようにしました。さらに、Java Database Connectivity (JDBC) の source coordination ストアを追加し、すでに運用しているリレーショナルデータベースを使って Data Prepper を複数ノードにスケールできるようにしました。水平スケールした環境での OpenTelemetry ソースの負荷分散も改善しています。

## Splunk HEC ソース

Splunk の universal forwarder や heavy forwarder、あるいは [Splunk HTTP Event Collector (HEC)](https://docs.splunk.com/Documentation/Splunk/latest/Data/UsetheHTTPEventCollector) プロトコルでログを送信するアプリケーションをすでに運用している場合、これまではそのデータを OpenSearch に送るために、クライアントごとに設定を変更するか、間に別のツールを挟む必要がありました。

Data Prepper 2.17 では、HEC 互換のサーバーを実装した新しい `splunk_hec` ソースが追加されました。既存のフォワーダーや任意の HEC クライアントは、変更なしで Data Prepper にデータを送信できます。クライアント側で行うのは、送信先を Splunk から Data Prepper に変えることだけです。このソースは Splunk と同じリクエストとトークンを受け付け、クライアントが想定する HEC のレスポンスコードを返します。

このソースは、`/services/collector` パスを起点として、以下の標準 HEC エンドポイントを提供します。

- `POST /event` は、連結された JSON オブジェクトとして 1 つ以上の HEC イベントを受け付けます。
- `POST /raw` はプレーンテキストを受け付け、1 行ごとに 1 つのイベントを作成します。`sourcetype` や `index` などのメタデータはクエリパラメーターから読み取ります。
- `POST /ack` は、インデクサーの acknowledgment (確認応答) の状態を返します。acknowledgment を有効にしたクライアントは、このエンドポイントをポーリングします。
- `GET /health` はコレクターのヘルスステータスを返します。認証は不要です。

このソースは、標準の `Authorization: Splunk <token>` ヘッダーで各リクエストを認証します。トークンは複数設定でき、削除せずに無効化することもできます。また、トークンごとに `index`、`sourcetype`、`source`、`host` と追加の `fields` のデフォルト値を設定できます。トークンごとのデフォルト値を使えば、Splunk と同じように、チームやアプリケーションごとにトークンを分けてトラフィックを区別できます。デフォルトでは、このソースは JSON オブジェクトのイベントをトップレベルのフィールドに展開し、HEC の `time` の値をイベントの `@timestamp` に変換します。HEC の `index` の値は `splunk_index` メタデータ属性に格納するので、ルーティングに利用できます。

このソースは本番環境のフォワーダーから使うことを前提に作られています。バッファがいっぱいになると、HEC コード 9 (server is busy) とともに `503` を返します。Splunk フォワーダーはこの応答を受けると、データを破棄せずにバックオフしながら再試行します。`acknowledgements: true` を設定すると、このソースは Data Prepper の end-to-end acknowledgment の仕組みの上に HEC のインデクサー acknowledgment プロトコルを実装します。そのため、シンクがデータを書き込んだ後に初めてリクエストへの acknowledgment を返します。トークンが平文で送信されないよう、TLS はデフォルトで有効です。

以下のパイプラインは、標準ポートの 8088 で HEC トラフィックを受け付け、トークンごとのデフォルト値を割り当てたうえで、各イベントを HEC の `index` の値と同じ名前の OpenSearch インデックスに書き込みます。

```yaml
hec-pipeline:
  source:
    splunk_hec:
      port: 8088
      ssl_certificate_file: "/path/to/server.crt"
      ssl_key_file: "/path/to/server.key"
      acknowledgements: true
      tokens:
        - token: "${{aws_secrets:hec-secrets:infra-token}}"
          defaults:
            index: "infrastructure"
            sourcetype: "syslog"
        - token: "${{aws_secrets:hec-secrets:app-token}}"
          defaults:
            index: "application"
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        index: '${getMetadata("splunk_index")}'
```

あとは、以下の例のように、任意の HEC クライアントから Data Prepper にイベントを送信できます。

```bash
curl https://data-prepper:8088/services/collector/event \
  -H "Authorization: Splunk <token>" \
  -d '{"event": {"message": "user login", "user": "alice"}, "sourcetype": "auth", "host": "web-01"}'
```

## 複数フィードに対応した RSS ソースの書き直し

`rss` ソースは、ニュース、リリース告知、セキュリティアドバイザリ、ブログ記事など、あらゆる種類の RSS フィードや Atom フィードを OpenSearch に取り込みます。以前のバージョンでは 1 つのソースで 1 つのフィードしか読めず、深刻なバグも 2 つありました。1 つは、ポーリングのたびにフィード全体を再送し、メモリ使用量が際限なく増え続けるバグです。もう 1 つは、一時的なネットワークエラーが 1 回発生しただけでポーリングが止まったままになるバグです。

Data Prepper 2.17 では `rss` ソースを書き直してこの 2 つのバグを修正し、複数フィードにも対応しました。各フィードは最近取得したアイテムを上限付きのキャッシュに保持するので、ソースは新しいアイテムだけをバッファに書き込みます。フィードの障害は互いに独立しています。あるフィードの取得に失敗すると、ソースはエラーをログに出力し、フィードごとの失敗メトリクスをインクリメントしたうえで、他のフィードに影響を与えずに指数バックオフでそのフィードを再試行します。新しい `request_timeout` 設定 (デフォルトは 30 秒) で、応答が遅いフィードや応答しないフィードがワーカースレッドを占有し続けるのを防ぎます。

フィードは、フィード名をキーとする `feeds` マップで設定します。各フィードでは、デフォルトの `polling_frequency` を上書きでき、HTTP Basic 認証の認証情報も個別に設定できます。`workers` 設定で、同時にポーリングするフィードの数を指定します。

このソースは、各アイテムを `title`、`link`、`description`、`publication_date`、`item_id` フィールドを持つ `rss-item` イベントに変換します。どのイベントにも `feed_name` と `feed_url` フィールドが含まれます。`item_id` フィールドにはアイテムのグローバル一意識別子 (GUID) が入ります。GUID がないアイテムではアイテムのリンクを使い、リンクもなければコンテンツのハッシュを使います。`item_id` には必ず値が入るので、`opensearch` シンクの `document_id` として使えます。クエリパラメーターで渡した API キーが漏れないように、ソースは `feed_url` とログメッセージのクエリ文字列を伏せ字にします。フィードがタイトル、リンク、言語、カテゴリなどのチャンネル情報を提供している場合、ソースはそれらをイベントのメタデータとして付与します。

以下のパイプラインは 2 つのフィードをポーリングし (うち 1 つは Basic 認証を使用)、フィードごとに日次のインデックスへ書き込みます。

```yaml
rss-pipeline:
  source:
    rss:
      workers: 2
      polling_frequency: PT5M
      feeds:
        opensearch-forum:
          url: "https://forum.opensearch.org/latest.rss"
        internal-advisories:
          url: "https://private.example.com/feed.xml"
          polling_frequency: PT1M
          authentication:
            basic:
              username: "${{aws_secrets:rss-credentials:username}}"
              password: "${{aws_secrets:rss-credentials:password}}"
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        index: "rss-${/feed_name}-%{yyyy.MM.dd}"
        document_id: "${/item_id}"
```

このソースはフィードごとに `itemsIngested.<feed-name>` と `feedPollsFailed.<feed-name>` のメトリクスを出力するので、フィード単位で取り込み状況を追跡し、失敗しているフィードに対してアラートを設定できます。取得済みアイテムのキャッシュは、フィードごとに直近 10,000 件のアイテムをメモリに保持し、Data Prepper の再起動時にクリアされます。再起動後に同じアイテムを再度取り込んでもドキュメントが重複しないよう、前述の例のように `item_id` を `document_id` として使ってください。設定可能なオプションの一覧は [RSS ソースのドキュメント](https://docs.opensearch.org/latest/data-prepper/pipelines/configuration/sources/rss/)を参照してください。

## JDBC の source coordination ストア

Data Prepper のソースのうち、OpenSearch ソース、Amazon S3 スキャン、Apache Iceberg ソースなどは、source coordination ストアを共有できる場合に限り、単一ノードを超えてスケールできます。source coordination ストアは各ノードに作業を割り当て、同じデータが重複して処理されるのを防ぎます。これまで、このストアには Amazon DynamoDB しか使えませんでした。

Data Prepper 2.17 では、リレーショナルデータベースを使う新しい `jdbc` の source coordination ストアが追加されました。PostgreSQL や MySQL をすでに運用していれば、そのデータベースを使って Data Prepper をマルチノードクラスターにスケールできます。バックアップ、モニタリング、アクセス制御も、そのデータベースにすでに設定してあるものをそのまま使えます。新しいストアは source coordination を使うすべてのソースに対応しているので、既存のパイプラインを DynamoDB から JDBC に切り替えるときに必要なのは設定の変更だけです。

以下の `data-prepper-config.yaml` の設定では、PostgreSQL データベースを source coordination ストアとして使います。

```yaml
source_coordination:
  store:
    jdbc:
      url: "jdbc:postgresql://db:5432/dataprepper"
      username: "dp_user"
      password: "${{aws_secrets:db-secrets:password}}"
```

## OpenTelemetry ソースでの gRPC の接続寿命の設定

gRPC クライアントは DNS を 1 回だけ解決し、その後は同じ接続を長時間使い続けます。そのため、水平スケールした Data Prepper の環境では、ロードバランサーの背後に新しいレプリカを追加しても、既存のクライアントが再接続するまで新しいレプリカには OpenTelemetry のトラフィックが届きません。結果として、負荷は元からあるノードに集中したままになります。

Data Prepper 2.17 では、gRPC サーバーを起動するソース (`otlp`、`otel_trace_source`、`otel_logs_source`、`otel_metrics_source`) に 2 つのオプション設定が追加されました。`max_connection_age` 設定を使うと、接続が指定した時間を超えたときに接続を正常にクローズします。クライアントは再接続し、その際に新しいエンドポイントを解決します。`connection_drain_duration` 設定では、接続をクローズする前に処理中のリクエストが完了するまでの猶予時間を指定します。これらの設定は、gRPC サーバーの `MAX_CONNECTION_AGE` オプションと `MAX_CONNECTION_AGE_GRACE` オプションに対応しています。設定を省略した場合、サーバーの動作は以前のバージョンとまったく同じです。

以下の設定では、30 分経過した接続をクローズし、処理中のリクエストに 15 秒の猶予を与えます。

```yaml
otel-pipeline:
  source:
    otlp:
      port: 21893
      max_connection_age: PT30M
      connection_drain_duration: 15s
```

## その他の主な変更点

このリリースには、以下の改善も含まれています。

- `opensearch` シンクに新しいインデックスタイプ `trace-analytics-plain-raw-v2` が追加され、オブザーバビリティ向けに最適化された Amazon OpenSearch Service ドメインをサポートしました。
- `parse_json` プロセッサーと `parse_ion` プロセッサーが、トップレベルの JSON 配列をパースし、パースした配列をターゲットキーに書き込めるようになりました ([#5705](https://github.com/opensearch-project/data-prepper/issues/5705))。
- イベントで扱える文字列値の上限が、これまでの 20 MB から 64 MB に引き上げられました。個々のフィールドが非常に大きいドキュメントも取り込めます ([#7145](https://github.com/opensearch-project/data-prepper/issues/7145))。
- Kafka ソースが、Azure Event Hubs 向けの `azure_federated` OAuth 認証に対応しました ([#7011](https://github.com/opensearch-project/data-prepper/pull/7011))。
- `length()` 式関数が、文字列に加えてマップ、リスト、配列にも対応しました ([#7030](https://github.com/opensearch-project/data-prepper/issues/7030))。
- Prometheus シンクが、送信するサンプルにインスタンスごとの `instance_label` を付与できるようになりました。これにより、複数の Data Prepper ノードが同じ時系列に安全に書き込めます ([#7023](https://github.com/opensearch-project/data-prepper/issues/7023))。
- 組み込みの Apache Felix Open Services Gateway initiative (OSGi) ランタイムを使う、新しいプラグインフレームワークが追加されました。このフレームワークはオプトインで、有効にするには `-Ddata-prepper.plugin.framework=osgi` を設定します。デフォルトのクラスパスローダーは変わりません ([#6760](https://github.com/opensearch-project/data-prepper/issues/6760))。

## はじめに

Data Prepper 2.17 を使い始めるには、以下のリソースを参照してください。

- すべての変更点は [2.17.0 のリリースノート](https://github.com/opensearch-project/data-prepper/releases/tag/2.17.0)を参照してください。
- Data Prepper は [Download & Get Started](https://opensearch.org/downloads.html) ページからダウンロードできます。
- Data Prepper の使い方は、更新された [Getting started with OpenSearch Data Prepper](https://docs.opensearch.org/latest/data-prepper/getting-started/) ガイドを参照してください。
- Data Prepper で今後予定されている作業は、[Data Prepper Project Roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下のコミュニティメンバーに感謝します。

- [architkshk](https://github.com/architkshk) — Archit Kaushik
- [bagmarnikhil](https://github.com/bagmarnikhil) — Nikhil Bagmar
- [bhavsshr](https://github.com/bhavsshr)
- [Davidding4718](https://github.com/Davidding4718) — Siqi Ding
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [divbok](https://github.com/divbok) — Divyansh Bokadia
- [dlvenable](https://github.com/dlvenable) — David Venable
- [fifthist](https://github.com/fifthist) — Sergey Kojoian
- [gg-mskm](https://github.com/gg-mskm)
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [harshasannapaneni](https://github.com/harshasannapaneni) — Harsha Siva Sai Sannapaneni
- [harshwadhawe](https://github.com/harshwadhawe) — Harsh Wadhawe
- [hozkaya2000](https://github.com/hozkaya2000)
- [indrajababu](https://github.com/indrajababu) — Indraja Babu
- [Jiaaming](https://github.com/Jiaaming) — James Liu
- [KarstenSchnitter](https://github.com/KarstenSchnitter) — Karsten Schnitter
- [kiran536](https://github.com/kiran536)
- [KirtanKakadiya](https://github.com/KirtanKakadiya) — Kirtan Kakadiya
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [lawofcycles](https://github.com/lawofcycles) — Sotaro Hikita
- [lfpantin](https://github.com/lfpantin)
- [lksfrnz](https://github.com/lksfrnz)
- [LuisNorman](https://github.com/LuisNorman) — Luis Norman
- [nsa-softpay](https://github.com/nsa-softpay)
- [nssuresh2007](https://github.com/nssuresh2007) — Suresh N S
- [oeyh](https://github.com/oeyh) — Hai Yan
- [peterzhuamazon](https://github.com/peterzhuamazon) — Peter Zhu
- [photoruction-gb](https://github.com/photoruction-gb)
- [ps48](https://github.com/ps48) — Shenoy Pratik
- [revijay](https://github.com/revijay) — Reshmi Vijayan
- [shik-25](https://github.com/shik-25) — Shikhar Dhawale
- [srikanthpadakanti](https://github.com/srikanthpadakanti) — Srikanth Padakanti
- [TackAdam](https://github.com/TackAdam) — Adam Tackett
- [tejareddybvsk](https://github.com/tejareddybvsk) — Teja Reddy
- [tonypiazza](https://github.com/tonypiazza) — Tony Piazza
- [vinaykpud](https://github.com/vinaykpud) — Vinay Krishna Pudyodu
- [yavmanis](https://github.com/yavmanis)
