---
title: "[翻訳] Fluentd と OpenSearch を使い始める"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "fluentd", "logging"]
publication_name: "opensearch"
published: true
published_at: 2022-02-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/getting-started-with-fluentd-and-opensearch/

OpenSearch プロジェクトは、Apache 2.0 ライセンスの Elasticsearch 7.10.2 と Kibana 7.10.2 から派生した、コミュニティ主導のオープンソースの検索・分析スイートです。OpenSearch を使い始めるには、まず OpenSearch にデータを入れる必要があります。そのための新しい手段として、Calyptia と OpenSearch プロジェクトの協力により、Fluentd のネイティブプラグインができました。Fluentd は Cloud Native Computing Foundation (CNCF) のプロジェクトで、オープンソースのログ・メトリクス処理ツールです。

この入門ガイドでは、新しい Fluentd プラグインを使って、インフラストラクチャ、コンテナ、ネットワーク機器からデータを収集し、OpenSearch に取り込む方法を説明します。

## ユースケース

Fluentd をご存じない方向けに説明すると、Fluentd の強みの 1 つは、プラグインを通じて複数のソースからデータを収集し、整形、加工、情報の付加を行ってから複数の出力先に送れることです。Fluentd には 500 以上のコミュニティプラグインがあり、Kafka のような企業で定番のツールや、Hadoop や MongoDB のような大量のデータを扱うバックエンドからもデータを読み込めます。

OpenSearch をバックエンドとして使えるようになった Fluentd のよくあるユースケースには、次のようなものがあります。

1. Kafka からの読み込みと Kafka への書き込み
2. 長期保存用のデータストア (Hadoop、Google Cloud Storage、Amazon S3 など) へのデータの取り込み
3. データを複数の送信先に振り分けることによる、プロプライエタリなバックエンドからの移行
4. ファイアウォールやネットワーク機器からの syslog の受信と、GeoIP などによる情報の付加
5. Kubernetes 上で動くアプリケーションのログの転送

## 新しいプラグインの入手方法

本ガイドでは、新しい OpenSearch プラグインを入手する方法として次の 2 つを紹介します。

1. Calyptia Fluentd パッケージを使う
2. Ruby gem としてダウンロードする

新しい Fluentd OpenSearch プラグインは Apache 2.0 ライセンスのオープンソースで、以下で公開しています。

https://github.com/fluent/fluent-plugin-opensearch

## Calyptia Fluentd パッケージ

私たち Calyptia は、Calyptia Fluentd という Fluentd のディストリビューションを保守しています。このパッケージには Ruby や SSL など下位の依存関係がすべて含まれているので、利用者が自分でそれらを保守する必要はありません。

Calyptia Fluentd の最新リリース 1.3.4 から、OpenSearch プラグインがデフォルトで含まれるようになりました。

### パッケージのダウンロードとインストール

1. [Red Hat Enterprise Linux / CentOS / Amazon Linux](https://docs.fluentd.org/installation/install-by-rpm)
2. [Debian / Ubuntu](https://docs.fluentd.org/installation/install-by-deb)
3. [Windows](https://docs.fluentd.org/installation/install-by-msi)
4. [MacOSX](https://docs.fluentd.org/installation/install-by-dmg)

### 設定の追加

OpenSearch に「dummy」というメッセージを送るだけの最小限の設定を作成します。この設定は `/etc/calyptia-fluentd/calyptia-fluentd.conf` に保存します。

```text:/etc/calyptia-fluentd/calyptia-fluentd.conf
<source>
@type dummy
tag dummy
dummy {"hello":"world"}
</source>

<match dummy>
@type opensearch
host localhost
port 9200
index_name fluentd
</match>
```

### Calyptia Fluentd の実行

Calyptia Fluentd を実行して OpenSearch へのデータ送信を始めるには、コマンドラインから実行するか、インストール時に設定されたサービスを再起動します。たとえば Mac では次のコマンドを実行します。

```shell
sudo launchctl load /Library/LaunchDaemons/calyptia-fluentd.plist
```

## Ruby gem としてダウンロードする

すでに Fluentd や別のディストリビューションを使っている場合は、Ruby gem をダウンロードして OpenSearch プラグインを入手することもできます。Ruby gem は次のコマンドでダウンロードできます。

### gem install コマンドの実行

```shell
gem install fluent-plugin-opensearch
```

### 設定の追加

OpenSearch に「dummy」というメッセージを送るだけの最小限の設定を作成します。この設定は `/etc/fluent.conf` に保存します。

```text:/etc/fluent.conf
<source>
@type dummy
tag dummy
dummy {"hello":"world"}
</source>

<match dummy>
@type opensearch
host localhost
port 9200
index_name fluentd
</match>
```

### Fluentd の実行

準備ができたら、次のコマンドを実行すると、上で作成した設定で Fluentd が動きます。

```shell
fluentd -c /etc/fluent.conf
```

## コミュニティへの参加

この入門ガイドでは、Fluentd のパッケージを入手し、OpenSearch 用の Fluentd プラグインを使い始める方法を紹介しました。Fluentd にはほかにも多くのプラグインがあり、さまざまなソースやバックエンドに接続できます。

議論に参加するには、Fluent の Slack チャンネルに登録してください。OpenSearch フォーラムへのフィードバックもお待ちしています。
