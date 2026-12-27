---
title: "[翻訳] Fluent Bit と OpenSearch を使い始める"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "fluentbit", "kubernetes", "logging"]
publication_name: "opensearch"
published: true
published_at: 2022-03-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/getting-started-with-fluent-bit-and-opensearch/

先日 Fluent Bit 1.9 をリリースしました。このリリースでは、もともと定評のある速度、スケール、効率がさらに改善され、多くの新機能も加わりました。その中で私たちが特に期待しているのが、Fluent Bit の OpenSearch プラグインです。Fluent Bit は Apache 2.0 ライセンスのオープンソースで、多くのソースからデータを収集できる軽量なログ・メトリクス処理ツールです。OpenSearch プロジェクトは、Elasticsearch 7.10.2 と Kibana 7.10.2 から派生した、コミュニティ主導のオープンソースの検索・分析スイートです。

この入門ガイドでは、以下の内容を扱います。

1. OpenSearch と連携する新しいプラグイン
2. Kubernetes 上へのデプロイ例
3. おまけとして、Fluent Bit 1.9 の新機能の一部の使い方

## Fluent Bit のユースケース

Fluent Bit は、Cloud Native Computing Foundation (CNCF) の Fluentd プロジェクト傘下にある graduated (卒業済み) のサブプロジェクトです。親プロジェクトの Fluentd と同様に、Fluent Bit は Kafka、Syslog、Loki のような一般的なツールや、Datadog、Splunk、New Relic のようなサービスとの連携を数百種類備えています。Fluent Bit 1.9 からは、OpenSearch との連携もバイナリパッケージに含まれるようになりました。

Fluent Bit と Fluentd の主な違いは、Fluent Bit が C で書かれた軽量なツールであり、特にコンテナベースの環境では一般に高い性能を出せる点です。とはいえ、アーキテクチャやオブザーバビリティパイプラインの要件に応じて、2 つのプロジェクトを組み合わせて使うこともできます。

Fluent Bit でよく使われるユースケースには、次のようなものがあります。

1. 特定ベンダー向けのエージェント (Splunk forwarder、Datadog agent、Elastic Beats) によるベンダーロックインを避ける。Fluent Bit は特定のベンダーに依存しません。
2. Kubernetes 上のアプリケーションからコンテナのログを収集し、複数の送信先に送る。Fluent Bit は主要なバックエンドすべてと連携でき、データを複数の送信先に振り分けられます。
3. syslog やネットワーク機器からデータを取得し、侵害の痕跡 (indicator of compromise) を調べるためのルックアップを行う。

## OpenSearch にデータを送る

最新の OpenSearch 出力プラグインを使うには、まず最新の Fluent Bit であるバージョン 1.9 を入手する必要があります。Fluent Bit の実行方法は Fluent Bit の [Getting Started Guide] でいくつか紹介されていますが、このチュートリアルでは次の 2 つの方法を取り上げます。

1. Linux にパッケージとしてインストールする
2. Kubernetes にデプロイする

## Linux にパッケージとしてインストールする

Linux 上で以下の 1 行のインストールスクリプトを実行すると、最新版の Fluent Bit を入手できます。筆者の環境は Ubuntu 20.04 LTS です。

```shell
curl https://raw.githubusercontent.com/fluent/fluent-bit/master/install.sh | sh
```

インストールが終わったら、`/etc/td-agent-bit/conf/td-agent-bit.conf` の設定を次のように変更します。

```ini
[INPUT]
   Name cpu
   Tag cpu

[OUTPUT]
   Name opensearch
   Match *
   Host 192.168.2.3
   Port 9200
   Index my_index
   Type my_type
```

この例では、CPU メトリクスの入力プラグインで CPU メトリクスを取得し、OpenSearch に送ります。

数分もすれば、OpenSearch の `my_index` インデックスに CPU メトリクスが入っていることを確認できるはずです。

## Kubernetes へのデプロイ

Fluent Bit のデプロイ先としてもう 1 つ非常によく使われているのが Kubernetes です。多くのクラウドプロバイダーは、Kubernetes サービスに Fluent Bit をすでに同梱しています。自分で Fluent Bit を DaemonSet として動かし、アプリケーションのログやイベントを収集して、OpenSearch など任意のバックエンドに転送することもできます。Kubernetes の DaemonSet を使うと、各 Kubernetes ノードに Fluent Bit のインスタンスが 1 つずつ配置されるので、すべてのコンテナアプリケーションのログを収集できます。また、一般には Kubernetes フィルターも併せてデプロイします。Kubernetes フィルターは、すべてのコンテナアプリケーションのログに Kubernetes のメタデータ (namespace、pod、container_id など) を付加します。このメタデータはデバッグやトラブルシューティングに役立ちます。

DaemonSet をデプロイする最も簡単な方法は、[Fluent の Helm チャート](https://docs.fluentbit.io/manual/installation/kubernetes#installing-with-helm-chart) を使うことです。Helm は Kubernetes 用のパッケージマネージャーで、デプロイを柔軟かつ再現可能にし、保守もしやすくします。

まず、チャートのソースコードを取得します。

```shell
git clone
```

次に、values.yaml ファイルを編集して output セクションを変更します。

```ini
[OUTPUT]
   Name opensearch
   Match *
   Host 192.168.2.3
   Port 9200
   Index my_index
   Type my_type
```

編集が終わったら、fluent-bit の Helm チャートのディレクトリで次の helm コマンドを実行します。

```shell
helm deploy fluent-bit
```

デプロイ後に OpenSearch を確認すると、送られてきたすべてのログと、Kubernetes フィルターが付加したメタデータを確認できます。

## まとめとコミュニティへの参加

この入門ガイドでは、Fluent Bit 1.9 を使って、Windows、Linux、コンテナ、Mac、Kubernetes の各環境からすぐに OpenSearch へログを送り始める方法を紹介しました。ほかにも試せるシナリオはたくさんあります。[Fluent の Slack チャンネル](https://fluent-all.slack.com/) や [OpenSearch フォーラム](https://discuss.opendistrocommunity.dev/) での議論にぜひ参加してください。
