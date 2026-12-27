---
title: "[翻訳] Data Prepper 2.4.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "kafka"]
publication_name: "opensearch"
published: true
published_at: 2023-08-28
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-4-0/

Data Prepper 2.4.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは多くの新機能が加わりました。主なものは、新しい Apache Kafka ソース、Amazon S3 のバッチ処理、シンク内でのフィルタリング、S3 シンクの新しいコーデック、高カーディナリティのデータに対するストリーミング異常検知です。

## Kafka ソース

[Apache Kafka](https://kafka.apache.org/) はオープンソースの分散イベントストリーミングプラットフォームです。数千の企業が、高性能なデータパイプライン、ストリーミング分析、データ統合、ミッションクリティカルなアプリケーションに Kafka を使っています。

データをストレージに格納する前段に Data Prepper のパイプラインを置くと、性能を大きく改善でき、必要なストレージ容量も減らせます。そこで Data Prepper 2.4 では、Kafka と Amazon Managed Streaming for Apache Kafka (Amazon MSK) をソースとして使えるようにしました。これにより、取り込みパイプラインは Kafka クラスターの 1 つ以上のトピックからデータを読み込めます。Kafka ソースを持つパイプラインは、読み込んだデータを変換し、OpenSearch や Amazon Simple Storage Service (Amazon S3) など任意のストレージに送ります。

また、複数の Data Prepper パイプラインが同じ Kafka トピックからデータを読み込めます。そのため、トピックごとのコンシューマー数などの Kafka パラメーターをパイプラインごとに設定したり、優先度の高いデータと低いデータで fetch 関連のパラメーターを変えたりできます。

Kafka をソースとして使うには、パイプラインに以下の基本設定を追加します。

```yaml
source:
  kafka:
    topics:
    - name: topic1
    group_id: "group_id1"
    - name: topic2
    group_id: "group_id1"
```

スキーマレジストリやデータの耐久性に関するガイダンスなど、Data Prepper で Kafka と Amazon MSK を使う方法の詳細は、[`kafka` ソースのドキュメント](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sources/kafka/)を参照してください。

## S3 のバッチ処理

Data Prepper 2.4.0 では、S3 スキャン機能に対応しました。この機能は Amazon S3 バケットをスキャンし、Amazon S3 のイベント通知を設定しなくても既存のオブジェクトを処理します。大量の過去データを移行する必要がある場合や、S3 バケットにアップロードされたデータに対して夜間のスキャンジョブを実行したい場合に適しています。

S3 スキャンを使うには、以下のソース設定から始めます。

```yaml
source:
  s3:
    acknowledgments: true
    scan:
      start_time: 2023-01-01T00:00:00
      end_time: 2023-12-31T23:59:59
      buckets:
      - bucket:
          # start_time: 2023-01-01T00:00:00
          # end_time: 2023-12-31T23:59:59
          name: "s3-scan-bucket"
          filter:
            exclude_suffix:
            - "*.log"
            include_prefix:
            - "prefix1/"
    delete_s3_objects_on_read: true
    codec:
      newline:
    aws:
      region: "us-east-1"
       sts_role_arn: "arn:aws:iam::1234567890:role/scan-role"
```

S3 スキャンのオプション設定の詳細は、[s3 ソースのドキュメント](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sources/s3/)にある設定可能なオプションの一覧を参照してください。

## シンク内でのフィルタリング

Data Prepper 2.4.0 では、シンクに `include_keys` オプションと `exclude_keys` オプションを追加しました。これにより、任意のソースからデータを取り込み、プロセッサーチェーンで共通のエンリッチメントを適用したうえで、シンクごとに送るデータを選べるようになりました。たとえば、アーカイブ用に OpenSearch や S3 など特定のシンクへ一部のデータだけを送れます。

以下の例は、シンク内でフィルターを設定する方法を示しています。

```yaml
sink:
 - opensearch:
    include_keys:
     - srcport
     - dstport
     - srcaddr
     - dstaddr
     - start
     - end
 - s3:
   exclude_keys:
    - version
    - interfaceId
```

## S3 シンクのコーデック

Data Prepper 2.4.0 では、[S3 シンク](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sinks/s3/)に以下の新しいコーデックを追加しました。

- JSON コーデック: S3 オブジェクトを有効な JSON オブジェクトとして書き込み、S3 に送られたすべてのイベントを JSON 配列に格納します。JSON オブジェクトを受け取る前提のシステムと連携するときに便利です。
- Avro コーデック: Apache Avro コーデックでは、Avro スキーマを定義し、イベントを [Avro 形式](https://avro.apache.org/docs/)で書き込めます。
- Parquet コーデック: [Apache Parquet](https://parquet.apache.org/) コーデックでは、列指向の Parquet 形式を使えます。データを Parquet 形式で保存しておくと、後で分析するときに効率よく取り出せます。Parquet コーデックの中で Avro 形式のスキーマを定義することもできます。

以下は、ネットワークトラフィック用のスキーマを持つ Avro コーデックの設定例です。

```yaml
s3:
  codec:
    avro:
      schema: >
        {
          "type" : "record",
          "namespace" : "org.opensearch.dataprepper.examples",
          "name" : "NetworkTraffic",
          "fields" : [
            { "name" : "sourcePort", "type": "int"},
            { "name" : "destinationPort", "type": "int"},
            { "name" : "sourceAddress", "type" : "string"},
            { "name" : "destinationAddress", "type" : "string"},
            { "name" : "bytes", "type": "int"},
          ]
        }
```

さらに、S3 シンクは gzip または Snappy で圧縮したファイルを書き込めるようになりました。圧縮すると、ネットワーク帯域やストレージの使用量を減らせます。この設定を使うには、パイプラインに以下を追加します。

```yaml
s3:
  compression: gzip
```

## 高カーディナリティのデータに対するストリーミング異常検知

ストリーミング処理の `anomaly_detector` に `identification_keys` オプションが加わりました。このオプションを指定すると、時系列データ内の値ごとに Random Cut Forest (RCF) モデルを作成します。そのため、キーの値の組み合わせごとに異常を検知できます。

以下の例は、IP アドレスごとに異常を検知する `anomaly_detector` プロセッサーの作成方法を示しています。

```yaml
processor:
- anomaly_detector:
   identification_keys: ["ip"]
   keys: ["latency"]
   mode:
    random_cut_forest:
```

プロセッサーが検知した異常は別のインデックスに書き込み、[ドキュメントレベルモニター](https://opensearch.org/docs/latest/observing-your-data/alerting/api/#document-level-monitors)を使ってアラートを作成できます。

また、異常検知プロセッサーの `verbose` 設定で、プロセッサーが出力するアラートと異常の数を変えられます。`false` にすると少なく、`true` にすると多くなります。

## Elasticsearch 6.8 に対応した OpenSearch シンク

`opensearch` シンクは、`distribution_version` 設定を `es6` に変更すると Elasticsearch 6.8 に書き込めるようになりました。

## 今後の予定

今後のバージョンの Data Prepper では、以下の機能を追加する予定です。

- IP アドレスから位置情報を抽出する [`geoip` プロセッサー](https://github.com/opensearch-project/data-prepper/issues/253)
- 古いバージョンの OpenSearch からの[移行](https://github.com/opensearch-project/data-prepper/issues/1985)
- [SNS シンク](https://github.com/opensearch-project/data-prepper/issues/2938)による Amazon Simple Notification Service (Amazon SNS) への書き込み

今後のリリースで追加を予定しているその他の機能は、[プロジェクトのロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。

## 使ってみる

- Data Prepper のダウンロードは、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページを参照してください。
- Data Prepper の使い方は、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。

## コントリビューターへの感謝

- [JonahCalvo](https://github.com/JonahCalvo) – Jonah Calvo
- [MaGonzalMayedo](https://github.com/MaGonzalMayedo) – Marcos Gonzalez Mayedo
- [ajeeshakd](https://github.com/ajeeshakd) – Ajeesh Gopalakrishnakurup
- [asifsmohammed](https://github.com/asifsmohammed) – Asif Sohail Mohammed
- [asuresh8](https://github.com/asuresh8) – Adi Suresh
- [chenqi0805](https://github.com/chenqi0805) – Qi Chen
- [daixba](https://github.com/daixba) – Aiden Dai
- [deepaksahu562](https://github.com/deepaksahu562) – Deepak Sahu
- [dlvenable](https://github.com/dlvenable) – David Venable
- [engechas](https://github.com/engechas) – Chase
- [gaiksaya](https://github.com/gaiksaya) – Sayali Gaikawad
- [graytaylor0](https://github.com/graytaylor0) – Taylor Gray
- [hshardeesi](https://github.com/hshardeesi) – Hardeep Singh
- [kkondaka](https://github.com/kkondaka)
- [mallikagogoi7](https://github.com/mallikagogoi7)
- [markkuhn](https://github.com/markkuhn) – Mark Kuhn
- [oeyh](https://github.com/oeyh) – Hai Yan
- [omkarmmore95](https://github.com/omkarmmore95) – Omkar
- [rajeshLovesToCode](https://github.com/rajeshLovesToCode)
- [shenkw1](https://github.com/shenkw1) – Katherine Shen
- [travisbenedict](https://github.com/travisbenedict) – Travis Benedict
- [udaych20](https://github.com/udaych20) – Uday Chintala
- [umairofficial](https://github.com/umairofficial)
- [umayr-codes](https://github.com/umayr-codes)
- [venkataraopasyavula](https://github.com/venkataraopasyavula) – venkataraopasyavula
- [vishalboin](https://github.com/vishalboin) – Vishal Boinapalli
- [wanghd89](https://github.com/wanghd89)
