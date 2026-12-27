---
title: "[翻訳] OpenSearch 版 Logstash ディストリビューションの提供終了"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "logstash"]
publication_name: "opensearch"
published: true
published_at: 2023-05-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/discontinuing-custom-logstash-distribution/

[OpenSearch Project の基本方針](https://opensearch.org/about.html)の 1 つに、OpenSearch を企業、ソフトウェア、プロジェクトなどあらゆる場所で使えるようにすることがあります。すでに OpenSearch を使っている人の多くは、データ処理パイプラインとして [Logstash](https://www.elastic.co/logstash/) も使っています。より多くの人に OpenSearch を使ってもらうため、OpenSearch Project は Logstash 用のプラグインを 2 つ提供しており、OpenSearch ユーザーは Logstash を使って OpenSearch へのデータ投入と OpenSearch からのデータ取り出しができます。この 2 つのプラグインは [logstash-output-opensearch](https://github.com/opensearch-project/logstash-output-opensearch) と [logstash-input-opensearch](https://github.com/opensearch-project/logstash-input-opensearch) です。

これまで、これらのプラグインを組み込んだ独自の Logstash ディストリビューションも提供してきました。しかし、Elastic が提供する Apache ライセンス版の Logstash ディストリビューションにこの 2 つのプラグインを入れて使っても、OpenSearch ユーザーが得られるメリットは変わらないと考えています。そこで、独自の Logstash ディストリビューションの提供を 2023 年 10 月までに終了する予定です。

## 提供を終了する理由

OpenSearch 版 Logstash ディストリビューションは多くのユーザーにダウンロードされており、OpenSearch ユーザーにとって便利で価値のあるものだったことは認識しています。それでも、提供を終了すべき明確な理由がいくつかあります。

1 つ目の理由は、プラグインのユーザーが更新をすぐに受け取れるようにするためです。独自ディストリビューションは Elastic が提供する Apache ライセンス版のディストリビューションをもとに作っているため、Elastic が更新をリリースしても、ユーザーはすぐにはその更新を受け取れません。OpenSearch Project が更新を再パッケージするのを待つ必要があります。この待ち時間は、できるだけ早く適用したいセキュリティパッチでは特に問題になります。

2 つ目の理由は、ディストリビューションの提供をやめることで、ユーザーが使っているツールのサポートを誰が担当しているのかがはっきりするためです。

Logstash の機能や Logstash に同梱されたプラグインについてサポートが必要な場合、ユーザーは通常 [Logstash のディスカッションフォーラム](https://discuss.elastic.co/c/elastic-stack/logstash/14)に相談します。一方、OpenSearch プラグインに問題がある場合は、OpenSearch Project にサポートを求めればよいことが分かります。

3 つ目の理由として、本家の Logstash ディストリビューションはすでにさまざまなプラットフォーム向けのダウンロードを提供しています。たとえば Linux 版、macOS 版、RPM によるインストールに対応しています。これに対して、OpenSearch 版のディストリビューションにはこうした形式の多くがありません。

本家の Logstash ディストリビューションに OpenSearch プラグインをインストールする手順は簡単です。インストールの手軽さと上に挙げた理由を考えると、ディストリビューションの提供を終了するメリットは、独自ディストリビューションの便利さを上回ると判断しました。

また、このディストリビューションの提供をやめることで時間とリソースが空くので、コア製品と Logstash プラグインの機能開発により注力できます。

## 今後について

OpenSearch Project は、OpenSearch 用の既存の Logstash プラグインのメンテナンスを続けます。プラグインをインストールするには、まず Elastic から [Logstash をダウンロード](https://www.elastic.co/downloads/logstash)し、次のコマンドを実行します。

logstash-output-opensearch プラグインをインストールする場合は、次のコマンドを実行します。

```bash
bin/logstash-plugin install logstash-output-opensearch
```

logstash-input-opensearch プラグインをインストールする場合は、次のコマンドを実行します。

```bash
bin/logstash-plugin install logstash-input-opensearch
```

今後数週間のうちに、本家の Logstash ディストリビューションでこれらのプラグインを使う方法についてドキュメントを充実させ、既存ディストリビューションのダウンロードリンクの削除を始めます。ディストリビューションの最後の更新である Logstash 8.9.0 は 2023 年 8 月にリリースしました。今後、このディストリビューションの更新はありません。ただし、お使いの自動化の仕組みを更新する時間を確保できるよう、既存のダウンロード URL は 2023 年 10 月まで残します。Logstash ユーザーの皆さんには、Elastic が提供する Apache ライセンス版の Logstash へ今すぐ移行することをおすすめします。
