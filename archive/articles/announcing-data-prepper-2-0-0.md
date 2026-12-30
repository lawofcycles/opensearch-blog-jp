---
title: "[翻訳] Data Prepper 2.0.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-10-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-0-0/

Data Prepper のメンテナーは、Data Prepper 2.0 のリリースをお知らせします。このリリースでは、ユーザーから寄せられたフィードバックをもとに、[Data Prepper](https://github.com/orgs/opensearch-project/projects/221) を使いやすくし、オブザーバビリティの基盤を改善しやすくしました。Data Prepper 2.0 は、現行のすべてのバージョンの OpenSearch との互換性を維持しています。

[Data Prepper 2.0](https://opensearch.org/downloads.html#data-prepper) の主な変更点と機能強化を紹介します。

## 条件付きルーティング

Data Prepper 2.0 は条件付きルーティングに対応しました。パイプラインの作成者は、種類の異なる[ログ](https://opensearch.org/blog/technical-post/2021/12/Introducing-Data-Prepper-1.2.0-with-Log-Pipelines/)をそれぞれ特定の OpenSearch クラスターに送れるようになります。

条件付きルーティングのよくある使い方の 1 つは、一部のクラスターに送るデータ量を減らすことです。大量のデータを生む INFO ログを特定のクラスターに送りたい場合や、ロールオーバーの頻度を上げてインデックスしたい場合、大量のデータを削除で整理したい場合に、選んだ方法でデータをルーティングするようパイプラインを設定できます。

設定は簡単です。用途に合った名前と Data Prepper の式を決めて、一部のデータだけを受け取らせたい sink には、適用するルートを 1 つ以上定義します。Data Prepper はイベントごとにこれらの式を評価し、そのイベントをどの sink にルーティングするかを決めます。ルートを定義していない sink はすべてのイベントを受け取ります。

例として、ログデータを含むアプリケーションログを考えます。一般的な Java アプリケーションのログは次のような形式です。

```
2022-10-10T10:10:10,421 [main] INFO org.example.Application - Saving 10 records to SQL table "orders"
```

`INFO` という文字列は、これが INFO レベルのログであることを示しています。Data Prepper のパイプライン作成者は、このレベルのログを特定の OpenSearch クラスターだけにルーティングできるようになりました。

次のパイプラインの例では、`http` source からアプリケーションログを受け取ります。この source は、[Fluent Bit](https://fluentbit.io/) などの外部ソースからログデータを受け付けます。

続いてパイプラインは `grok` プロセッサーを使い、ログの行を複数のフィールドに分割します。`grok` プロセッサーはイベントに `loglevel` という名前のフィールドを追加するので、パイプライン作成者はこのフィールドをルートで使えます。

このパイプラインには OpenSearch の sink が 2 つあります。1 つ目の sink は、ログレベルが `WARN` または `ERROR` のログだけを受け取ります。2 つ目の sink には、Data Prepper がすべてのイベントをルーティングします。

```yaml
application-log-pipeline:
  workers: 4
  delay: "50"
  source:
    http:
  processor:
    - grok:
        match:
          log: [ "%{NOTSPACE:time} %{NOTSPACE:thread} %{NOTSPACE:loglevel}  %{NOTSPACE:class} - %{GREEDYDATA:message}" ]

  route:
    - warn_and_above: '/loglevel == "WARN" or /loglevel == "ERROR"'
  sink:
    - opensearch:
        routes:
          - warn_and_above
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: "admin"
        password: "admin"
        index: warn-and-above-logs
    - opensearch:
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: "admin"
        password: "admin"
        index: all-logs
```

条件付きルーティングは、ほかにも多くのユースケースに使えます。対応してほしい条件式があれば、GitHub で Issue を作成してください。

## Peer forwarder

Data Prepper 2.0 では、peer forwarding をコア機能として導入しました。

Data Prepper 2.0 より前は、ステートフルなトレース集計を行うには peer forwarder プロセッサープラグインを使う必要がありました。しかし、このプラグインはトレースにしか使えず、データを source に送り返す仕組みでした。また、[ログの集計](https://opensearch.org/blog/technical-post/2022/03/Introducing-Data-Prepper-1.3.0-with-New-Aggregation-Processor/)は単一ノードでしか動作しませんでした。

peer forwarding がコア機能になったことで、パイプライン作成者は複数の Data Prepper ノードにまたがってステートフルな集計を行えるようになりました。ステートフルな集計では、Data Prepper はハッシュリングを使い、特定のフィールドの値に基づいて、どのノードがどのイベントを処理するかを決めます。peer forwarder は、イベントをその処理を担当するノードにルーティングします。担当ノードは、集計に必要な状態を保持します。

peer forwarding を使うには、`data-prepper-config.yaml` ファイルで、Data Prepper がほかのノードを検出する方法と、接続のセキュリティを設定します。

次の例では、Data Prepper は `my-data-prepper-cluster.production` ドメインに対する DNS クエリでほかのピアを検出します。peer forwarder で DNS を使う場合、DNS レコードはピアの IP アドレスのリストを持つ A レコードにします。この例ではカスタムの証明書と秘密鍵も使っており、ホストの検証には証明書のフィンガープリントを確認します。最後に、データの改ざんを防ぐため、各サーバーが Mutual TLS (mTLS) でリクエストを認証するよう設定しています。

```yaml
peer_forwarder:
    discovery_mode: dns
    domain_name: "my-data-prepper-cluster.production"
    ssl_certificate_file: /usr/share/data-prepper/config/my-certificate.crt
    ssl_key_file: /usr/share/data-prepper/config/my-certificate.key
    ssl_fingerprint_verification_only: true
    authentication:
        mutual_tls:
```

## ディレクトリ構成

Data Prepper 2.0 のリリースまでは、Data Prepper を単一の実行可能 JAR ファイルとして配布していました。手軽な反面、この形式ではカスタムプラグインを組み込むのが難しいという問題がありました。

Data Prepper 2.0 からは、ディレクトリ構成をまとめたバンドルとして配布します。この構成には、Data Prepper を起動するシェルスクリプトと、JAR ファイル、設定、パイプライン、ログなどの専用サブディレクトリが含まれます。

```
data-prepper-2.0.0/
  bin/
    data-prepper                    # Data Prepper を起動するシェルスクリプト
  config/
    data-prepper-config.yaml        # Data Prepper の設定ファイル
    log4j.properties                # ログ出力の設定
  pipelines/                             # パイプライン用の新しいディレクトリ
    trace-analytics.yaml
    log-ingest.yaml
  lib/
    data-prepper-core.jar
    ... その他の jar ファイル
  logs/
```

Data Prepper は `bin/data-prepper` を実行するだけで起動できるようになりました。追加のコマンドライン引数や Java システムプロパティの定義は不要で、アプリケーションは `config/` サブディレクトリから設定を読み込みます。

Data Prepper 2.0 は、パイプラインの設定を `pipelines/` サブディレクトリから読み込みます。このサブディレクトリ内の複数の YAML ファイルにパイプラインを分けて定義でき、各ファイルには 1 つ以上のパイプラインの定義を書けます。パイプラインの定義をファイルごとに分けられるので、1 つ 1 つの定義を小さく、目的のはっきりしたものに保てます。

## JSON と CSV のパース

多くのユーザーは、JSON や CSV のフィールドが埋め込まれたデータを取り込んでいます。こうしたユースケースに対応するため、Data Prepper 2.0 は JSON と CSV のパースをサポートしました。

たとえば、大きなオブジェクトの中にシリアライズされた JSON 文字列が含まれている場合、`parse_json` プロセッサーを使うと、その JSON 文字列からフィールドを取り出してイベントに追加できます。

Data Prepper は、Amazon Simple Storage Service (Amazon S3) の [source](https://opensearch.org/blog/technical-post/2022/06/S3-Log-Ingestion-Using-Data-Prepper-1.5.0/) から CSV 形式や TSV 形式のファイルをインポートできるようになりました。これは、アクセスログを TSV ファイルとして書き出す Amazon CloudFront のようなシステムで役立ちます。こうしたログを Data Prepper でパースできるようになりました。

さらに、イベントに CSV や TSV のフィールドが含まれる場合のために、Data Prepper 2.0 には受信した CSV データからフィールドを作成する `csv` プロセッサーが追加されました。

## その他の改善

Data Prepper 2.0 には、ほかにも多くの改善が含まれています。そのうちいくつかを紹介します。

- OpenSearch sink が、ドキュメントの書き込み時に OpenSearch の `create` アクションをサポートしました。パイプライン作成者は、新しいドキュメントの作成だけを行い、既存のドキュメントは更新しないようにパイプラインを設定できます。
- HTTP source が、Amazon S3 または AWS Certificate Manager (ACM) から TLS/SSL の認証情報を読み込めるようになりました。パイプライン作成者は、ログ取り込みのユースケースでもこれらを設定できます。Data Prepper 2.0 より前は、これらのオプションに対応していたのは OTel Trace Source だけでした。
- Data Prepper の動作には Java 11 以上が必要になりました。Docker イメージは JDK 17 でデプロイされます。

変更の一覧は[リリースノート](https://github.com/opensearch-project/data-prepper/releases/tag/2.0.0)を参照してください。

## Data Prepper 2.0 を試す

Data Prepper 2.0 は現在[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できます。メンテナー一同、[最新のドキュメント](https://opensearch.org/docs/latest/clients/data-prepper/index/)を読んで新機能を試していただくことをおすすめします。
