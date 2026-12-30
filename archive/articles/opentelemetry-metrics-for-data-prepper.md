---
title: "[翻訳] OpenTelemetry を使った Data Prepper によるメトリクスの取り込み"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "opentelemetry", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-05-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opentelemetry-metrics-for-data-prepper/

Data Prepper は、トレースとログを OpenSearch に取り込む機能を豊富に備えています。しかしこれまでは、オブザーバビリティの 3 本目の柱であるメトリクスには対応していませんでした。Data Prepper 1.4.0 では、OpenTelemetry で受信したメトリクスに対応しました。この機能は、Data Prepper がすでに備えている OpenTelemetry トレースのサポートと同じ仕組みで扱えます。

## なぜメトリクスを OpenSearch に取り込むのか

OpenSearch は、構造化されたオブザーバビリティデータであれば種類を問わず保存・分析できます。強力な検索機能と集計機能を備えており、優れた可視化機能によってユーザーはデータから知見を得られます。OpenSearch Dashboards に [Vega による可視化](https://vega.github.io/vega/) が統合されたことで、メトリクスの用途は大きく広がりました。取り込んだメトリクスを、さらに表現力が高くインタラクティブな形で可視化できます。また OpenSearch にはアラートや異常検知のための監視プラグインがすでにあり、これらはメトリクスにもそのまま使えます。

一方で、OpenSearch は時系列データベースとして作られたわけではありません。メトリクスを保存する場合、専用の製品と比べるとリソース消費の面でかなり効率が劣ります。メトリクスを長期間保存したい場合は、[インデックスロールアップ](https://opensearch.org/docs/latest/im-plugin/index-rollups/index/) を設定するか、[インデックスポリシー](https://opensearch.org/docs/latest/im-plugin/ism/policies) で保持期間を設定する必要があります。

OpenSearch が力を発揮する用途もあります。それはカーディナリティの高いデータセットです。メトリクスは少なくとも名前、タイムスタンプ、値で構成されます。これに加えて、メトリクスの性質や発生元を詳しく表す属性を付けることもできます。時系列データベースでは、こうした属性が取りうる値の種類の数をカーディナリティと呼びます。専用の製品の多くは、カーディナリティの高い属性を扱うと効率が大きく下がり、ストレージ容量の増加や応答時間の悪化につながります。OpenSearch はカーディナリティの影響をあまり受けません。

例として、顧客に発行したサービスキーごとにサービスへのリクエスト数を数える場合を考えます。サービスキーの数によっては、このメトリクスのカーディナリティは高くなります。顧客が増えるにつれて、時系列データベースの性能はどんどん悪化するかもしれません。OpenSearch では、この影響はほとんど無視できる程度です。

まとめると、メトリクスを OpenSearch に保存すると、表現力の高い可視化を作成でき、異常検知とアラートも利用できます。メトリクスを慎重に選んでログやトレースと組み合わせれば、オブザーバビリティ全体を強化できます。ただし、全体のイベントレートには注意が必要です。一方で、カーディナリティについて事前に計画しておく必要はありません。

## ソリューションのアーキテクチャ

Data Prepper は、[OpenTelemetry プロトコル](https://opentelemetry.io/docs/reference/specification/metrics/) を使ったメトリクスの OpenSearch への取り込みに対応しました。このプロトコルでメトリクスを送信できる実装は数多くあります。以下の図では、メトリクスを収集するエージェントとして OpenTelemetry Collector を使っています。OpenTelemetry Collector は、複数のメトリクスエンドポイントからメトリクスを取得 (pull) することも、他のコンポーネントから送られてくるメトリクスを受信することもできます。メトリクスは、gRPC ベースの OpenTelemetry プロトコルで Data Prepper に送信されます。Data Prepper はメトリクスを受信してデータポイントに分解・マッピングし、データポイントを 1 つずつ個別の OpenSearch ドキュメントとして保存します。以下の図に、OpenTelemetry Collector、Data Prepper、OpenSearch を使ったメトリクス取り込みの基本的なアーキテクチャを示します。

![](/images/opentelemetry-metrics-for-data-prepper/40a3eabf2426.png)

OpenTelemetry のメトリクスのデータモデルは、[仕様](https://opentelemetry.io/docs/reference/specification/metrics/datamodel/) で詳しく定義されています。簡単に言うと、メトリクスは以下の 5 種類に分かれます。

- Sum
- Gauge
- Histogram
- ExponentialHistogram
- Summary

メトリクスの種類ごとに、データポイントの形式が決まっています。たとえば Sum と Gauge は単一の値を持つデータポイントを使い、Histogram と Summary はデータのバケットを表すためにネストした配列を使います。

異なるメトリクス同士や、メトリクスとトレース・ログとの関連付けには、属性とトレース ID・スパン ID を使います。OpenTelemetry では、トレースやスパンとの関連付けに exemplar を使います。exemplar は、集計されたメトリクスの計算に使われたデータサンプルの集まりです。たとえば、アプリケーションの平均応答時間を 30 秒ごとに報告しているとします。OpenTelemetry では、その期間に平均の計算に使われたリクエストのうちいくつかについて、応答時間を付け加えられます。このエントリ 1 件を exemplar と呼び、exemplar にはそのリクエストのトレース ID とスパン ID が含まれます。

ExponentialHistogram と、データポイントに付く exemplar は、Data Prepper 1.4 ではまだサポートされていません。今後のバージョンで対応する予定です。

Data Prepper の OpenTelemetry メトリクスのサポートは、以下の 2 つのプラグインで構成されます。

- OTel Metrics source: gRPC で受信したデータをデシリアライズします。
- OTel Metrics processor: メトリクスの種類に応じてデータポイントを前処理します。

以下の図に、典型的なパイプラインを示します。

![](/images/opentelemetry-metrics-for-data-prepper/8d3267e5390d.png)

## 設定

OpenTelemetry メトリクスのサポートは簡単にセットアップできます。source プラグインと processor プラグインを設定するだけです。

```yaml
metrics-pipeline:
  source:
    otel_metrics_source:
  processor:
    - otel_metrics_raw_processor:
  sink:
    - opensearch:
      hosts: [ "https://opensearch.local:9200" ]
      username: username
      password: password
      index: metrics-otel-v1-%{yyyy.MM.dd}
```

メトリクスの source は、OpenTelemetry トレースの source と同じ設定項目に対応しています。

## 今後の予定

上記のシンプルな設定で、OpenSearch でメトリクスデータの分析を始められます。Data Prepper は、ExponentialHistogram と exemplar を除く OpenTelemetry メトリクスの全機能に対応しています。ExponentialHistogram と exemplar も近いうちに追加される予定です。生成されたドキュメントは簡単に可視化でき、OpenSearch での高度な用途にも使えます。独自のメトリクスをもとにした異常検知とアラートで、オブザーバビリティを強化してください。
