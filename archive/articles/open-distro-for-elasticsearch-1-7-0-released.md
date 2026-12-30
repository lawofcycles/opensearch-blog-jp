---
title: "[翻訳] Open Distro for Elasticsearch 1.7.0 をリリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-05-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-7-0-released/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

Open Distro for Elasticsearch 1.7.0 を[ダウンロード](https://opendistro.github.io/for-elasticsearch/downloads.html)できるようになりました。最新の機能とバグ修正を利用するには、[1.7.0 にアップグレード](https://opendistro.github.io/for-elasticsearch/downloads.html)してください。

このリリースには、Apache 2.0 ライセンスの Elasticsearch 7.6.1 と Kibana 7.6.1、新しい anomaly detection プラグインと SQL Workbench プラグイン、新しい SQL ODBC ドライバと SQL CLI クライアントが含まれています。ディストリビューションには alerting、index management、performance analyzer、security、SQL、k-NN による機械学習の各プラグインも同梱しています。このほか、SQL JDBC ドライバと、Performance Analyzer のクライアントである PerfTop も個別にダウンロードできます。

## 最新パッケージのダウンロード

Docker Hub では [Open Distro for Elasticsearch 1.7.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.7.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを公開しています。compose ファイルでバージョン 1.7.0 を指定するか、`latest` タグを使ってください。

RPM や DEB を使う場合は、ドキュメントの [RPM での Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)と [Debian パッケージでの Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)を参照してください。テストなどの用途向けに [tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) も用意しています。

バージョン 1.7.0 に対応した [Windows 用パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/)を使えば、Windows にも Elasticsearch と Kibana を簡単にインストールできます。

Kubernetes を使っている場合は、[Helm chart](https://opendistro.github.io/for-elasticsearch-docs/docs/install/helm/) で Open Distro for Elasticsearch をインストールできます。

Open Distro for Elasticsearch の security、alerting notification、job scheduler のアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。

Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)の最新版は npm から、[SQL CLI クライアント](https://pypi.org/project/odfe-sql-cli/)の最新版は PyPI からダウンロードできます。ODBC と [JDBC](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-1.7.0.0.jar) に対応した SQL ドライバも提供しています。

## リリースのハイライト

- [Anomaly Detection](https://github.com/opendistro-for-elasticsearch/anomaly-detection) プラグインがプレビューを終え、一般提供 (GA) になりました。使いやすい [Kibana](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin) の UI を備え、[リアルタイムの異常検知](https://opendistro.github.io/for-elasticsearch/blog/odfe-updates/2020/05/Real-time-Anomaly-Detection-is-now-available-in-Open-Distro-for-Elasticsearch-1.7.0/)に対応しています。
- SQL プラグインで使える操作の種類が大幅に増えました。新しい [Kibana](https://github.com/opendistro-for-elasticsearch/sql-kibana-plugin) の UI が加わり、自動補完付きの対話型 [CLI](https://github.com/opendistro-for-elasticsearch/sql-cli) も使えるようになりました。
- 新しい [SQL ODBC ドライバ](https://github.com/opendistro-for-elasticsearch/sql-odbc)も提供を始めました。
- Amazon EC2 で使える新しいパッケージとして、[Open Distro for Elasticsearch 1.7.0 AMI](https://opendistro.github.io/for-elasticsearch-docs/docs/install/ami/) を公開しました。新しいインスタンスを起動するときに「open distro」で検索してください。

新機能、機能強化、インフラとドキュメントの更新、バグ修正の一覧は [1.7.0 の詳しいリリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.7.0.md)を参照してください。

最新の機能とバグ修正を利用するには、[1.7.0 にアップグレード](https://opendistro.github.io/for-elasticsearch/downloads.html)してください。

## コミュニティに参加しませんか

Open Distro コミュニティには気軽に参加できる方法がたくさんあります。

Open Distro の[ディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)では、質問を投稿したり、ほかのコミュニティメンバーと知見を共有したりできます。

隔週のオンライン[コミュニティミートアップ](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)では、Elasticsearch、セキュリティ、パフォーマンス、機械学習などについて学べます。

issue の報告、必要な機能強化や機能の要望、欲しいプラグインの提案は [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。

コード、テスト、ドキュメント、さらにはリリースパッケージのコントリビュートも [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。Open Distro の活用事例を紹介したい方は、[opensearch.org/blog](https://opensearch.org/blog) にブログ記事を書いてみてください。興味のある方は Twitter で連絡してください。Alolita は @alolita、Jon は @jon_handler で見つかります。

[Performance Analyzer RCA Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) など、開発中のコンポーネントもぜひのぞいてみて、参加してください。

Open Distro for Elasticsearch の新しいプラグイン、クライアント、ドライバの開発にもぜひ参加してください。[Performance Analyzer RCA Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) に対するコード、ドキュメント、テストのコントリビュートも歓迎します。

Open Distro for Elasticsearch で今後予定している機能は、コードリポジトリを watch するか、[プロジェクトの Web サイト](https://opendistro.github.io/)で確認できます。

Open Distro for Elasticsearch を使い、コントリビュートし、成長を続けるコミュニティの一員でいてくださる皆さんに、あらためて感謝します。
