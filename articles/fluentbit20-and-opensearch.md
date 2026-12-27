---
title: "[翻訳] Fluent Bit 2.0 と OpenSearch"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "fluentbit", "observability", "logging"]
publication_name: "opensearch"
published: true
published_at: 2022-12-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/fluentbit20-and-opensearch/

今年の KubeCon North America で、Fluent チームは [Fluent Bit v2.0](https://fluentbit.io/announcements/v2.0.0/) を発表しました。Fluent Bit は Apache 2.0 ライセンスのオープンソースプロジェクトです。さまざまなソースからオブザーバビリティデータ (ログ、メトリクス、トレース) を収集し、加工や情報の付加を行ったうえで、OpenSearch などの後段の分析エンジンに送信できます。

![](/images/fluentbit20-and-opensearch/50e73cac7ee2.png)

本記事では、Fluent Bit v2.0 の機能のいくつかと、それらを使って OpenSearch を使い始める方法を紹介します。

## Fluent Bit v2.0 の概要

Fluent Bit の最新バージョンには、Fluent コミュニティのユーザーから要望の多かった以下の機能が含まれています。

- OpenTelemetry 標準 (ログ、メトリクス、トレース) を入力と出力の両方で完全にサポートしました。
- Prometheus メトリクスのサポートを強化しました (Node Exporter、Prometheus Scraper、Prometheus Remote Write)。
- Golang の入力プラグインと新しい WebAssembly プラグインに対応し、拡張の自由度が上がりました。
- デバッグ機能 (tap) と監視機能 (ストレージメトリクス) が充実しました。
- syslog などのネットワーク経由のデータを取り込む際に、TLS を完全にサポートしました。
- YAML 形式の設定ファイルに対応しました。
- 2.0.6 から OpenSearch 向けの動的インデックスに対応しました (筆者が特に気に入っている機能の 1 つです)。

## OpenSearch 向けの動的インデックスのサポート

特に要望が多かったのは、受信したデータストリームに含まれる値に応じて OpenSearch へデータを送る機能です。たとえば Kubernetes のログを読み込む場合、Kubernetes の namespace ごとにインデックスを分け、namespace 名をインデックス名にする運用が考えられます。Record Accessor による動的インデックスのサポートにより、受信メッセージストリームの値をインデックス名に使えるようになりました。Record Accessor は、ネストしたフィールドから値を取り出してインデックス名の一部に使うための構文です。この機能の詳細は[ドキュメント](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/classic-mode/record-accessor)を参照してください。

例として、シンプルな設定から始めます。この設定では CPU メトリクスを収集し、Linux システムのホスト名をログに付加したうえで、そのホスト名をインデックス名に設定します。

```
[INPUT]
    Name cpu


[FILTER]
    Name modify
    Match *
    Record host $hostname

[OUTPUT]
    Name opensearch
    Type

{INSERT REMAINING CONFIGURATION}
```

この設定で実行すると、OpenSearch に create リクエストが送られ、ホスト名に基づいたインデックスが使われていることを確認できます。

![](/images/fluentbit20-and-opensearch/88cd21c09193.png)

## 次のステップ

本記事では、Fluent Bit v2.0 の新機能と、動的インデックスのサポートを使って OpenSearch にデータを送る方法を紹介しました。Fluent Bit v2 には、OpenSearch と組み合わせて使える連携機能がほかにも多くあります。たとえば OpenTelemetry データを OpenSearch Data Prepper に送ったり、ネットワーク経由のソースからより安全にデータを取り込んだりできます。また、強化された Fluent Bit 自身のメトリクス監視を使えば、すべてのデータが OpenSearch に届いているかを確認できます。

質問がある方や [Fluent コミュニティ](https://fluentbit.io/community/)への参加に興味がある方は、[Fluent の Slack チャンネル](https://fluent-all.slack.com/)または [GitHub リポジトリ](https://github.com/fluent/fluent-bit)にお越しください。
