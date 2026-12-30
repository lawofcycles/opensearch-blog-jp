---
title: "[翻訳] Open Distro for Elasticsearch 1.6.0 をリリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-04-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-6-0-released/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

Open Distro for Elasticsearch 1.6.0 を[ダウンロード](https://opendistro.github.io/for-elasticsearch/downloads.html)できるようになりました。

このリリースには、Apache 2.0 ライセンスの Elasticsearch 7.6.1 と Kibana 7.6.1、alerting、index management、performance analyzer、security、SQL、k-NN による機械学習の各プラグインが含まれています。SQL JDBC ドライバと、Performance Analyzer のクライアントである PerfTop も同梱しています。

## 最新パッケージのダウンロード

Docker Hub では [Open Distro for Elasticsearch 1.6.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.6.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを公開しています。compose ファイルでバージョン 1.6.0 を指定するか、`latest` タグを使ってください。

RPM や DEB を使う場合は、ドキュメントの [RPM での Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)と [Debian パッケージでの Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)を参照してください。テストなどの用途向けに [tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) も用意しています。

バージョン 1.6.0 に対応した [Windows 用の exe](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/) を使えば、Windows にも Elasticsearch と Kibana を簡単にインストールできます。

Kubernetes を使っている場合は、[Helm chart](https://opendistro.github.io/for-elasticsearch-docs/docs/install/helm/) で Open Distro for Elasticsearch をインストールできます。

Open Distro for Elasticsearch の security プラグインのアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)と [SQL JDBC ドライバ](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-1.6.0.0.jar)の最新版もダウンロードできます。

## リリースのハイライト

security プラグインでは、implied permission type の処理を高速化し、バッチリクエストの結果をメモ化するようにしました。k-NN プラグインでは efSearch パラメータを遅延ロードするようにしました。SQL プラグインでは例外処理を改善し、レポートの日付を標準的な形式で扱うようにしました。

新機能、機能強化、インフラと設定の更新、バグ修正の一覧は [1.6.0 のリリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.6.0.md)を参照してください。最新の機能とバグ修正を利用するには、[1.6.0 にアップグレード](https://opendistro.github.io/for-elasticsearch/downloads.html)してください。

Open Distro for Elasticsearch では新しいプラグインの開発を進めており、その開発への参加を歓迎しています。[Performance Analyzer RCA Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca)、機械学習コンポーネントである [Anomaly Detection](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin) とその [Kibana UI](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin)、[SQL ODBC ドライバ](https://github.com/opendistro-for-elasticsearch/sql-odbc)に、コード、ドキュメント、テストをコントリビュートしてみてください。

## コミュニティに参加しませんか

Open Distro コミュニティには気軽に参加できる方法がたくさんあります。Open Distro の[ディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)では、質問を投稿したり、ほかのコミュニティメンバーと知見を共有したりできます。隔週のオンライン[コミュニティミートアップ](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)では、Elasticsearch、セキュリティ、パフォーマンス、機械学習などについて学べます。

issue の報告、必要な機能強化の要望、欲しいプラグインの提案は [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。コード、テスト、ドキュメント、さらにはリリースパッケージのコントリビュートも [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。Open Distro の活用事例を紹介したい方は、[opensearch.org/blog](https://opensearch.org/blog) にブログ記事を書いてみてください。Twitter でもお気軽に連絡してください。私（Alolita）は @alolita、Jon は @jon_handler で見つかります。

どうぞ安全に、健康にお過ごしください。
