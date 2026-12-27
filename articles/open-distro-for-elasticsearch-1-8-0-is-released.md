---
title: "[翻訳] Open Distro for Elasticsearch 1.8.0 をリリース、k-NN でコサイン類似度に対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "knn", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-06-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-8-0-is-released-supports-cosine-similarity-in-k-nn/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

Open Distro for Elasticsearch 1.8.0 をリリースしました。このリリースから、k-NN で距離の指標としてコサイン類似度を使えるようになりました。k-NN の類似検索機能は Open Distro for Elasticsearch 1.4.0 でリリースしており、そのときはベクトル間の類似度をユークリッド距離で計算する方式だけに対応していました。ユークリッド距離が 2 つのベクトルの大きさの差を測るのに対し、コサイン類似度では 2 つのベクトルの向きの違いを測れます。また、Index Management のスナップショット対応をコントリビュートしてくれたコミュニティの皆さんに感謝します。この機能を使うと、Index State Management でスナップショットアクションを定義して、データの保持やクラスタ間のインデックス移行に使えます。Open Distro for Elasticsearch 1.8.0 は[こちら](https://opendistro.github.io/for-elasticsearch/downloads.html)からダウンロードできます。

このリリースには、Apache 2.0 ライセンスの Elasticsearch 7.7.0 と Kibana 7.7.0 が含まれています。ディストリビューションには alerting、anomaly detection、index management、performance analyzer、security、SQL、k-NN の各プラグインも同梱しています。このほか、SQL Workbench、SQL の ODBC ドライバと JDBC ドライバ、SQL CLI クライアント、Performance Analyzer のクライアントである PerfTop も個別にダウンロードできます。

## 最新パッケージのダウンロード

Docker Hub では [Open Distro for Elasticsearch 1.8.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.8.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを公開しています。compose ファイルでバージョン 1.8.0 を指定するか、`latest` タグを使ってください。

RPM や DEB を使う場合は、ドキュメントの [RPM での Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)と [Debian パッケージでの Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)を参照してください。テストなどの用途向けに [tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) も用意しています。

バージョン 1.8.0 に対応した [Windows 用パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/)を使えば、Windows にも Elasticsearch と Kibana を簡単にインストールできます。Kubernetes を使っている場合は、[Helm chart](https://opendistro.github.io/for-elasticsearch-docs/docs/install/helm/) で Open Distro for Elasticsearch をインストールできます。

Open Distro for Elasticsearch の security、alerting notification、job scheduler のアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。

Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)の最新版は npm から、[SQL CLI クライアント](https://pypi.org/project/odfe-sql-cli/)の最新版は PyPI からダウンロードできます。ODBC と [JDBC](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-1.7.0.0.jar) に対応した SQL ドライバも提供しています。

## リリースのハイライト

- k-NN プラグインで新機能の[コサイン類似度](https://github.com/opendistro-for-elasticsearch/k-NN/pull/90)を使えるようになりました。
- Index Management プラグインで[スナップショット](https://github.com/opendistro-for-elasticsearch/index-management/pull/135)機能を使えるようになりました。
- Anomaly Detection プラグインに、異常検知に使える [count 集計](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/169)機能が加わりました。
- Performance Analyzer を操作するクライアントである [PerfTop CLI](https://opendistro.github.io/for-elasticsearch/downloads.html#PerfTop) から、Basic 認証を使うクラスタに接続できるようになりました。

新機能、機能強化、インフラとドキュメントの更新、バグ修正の一覧は [1.8.0 のリリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.8.0.md)を参照してください。最新の機能とバグ修正を利用するには、[1.8.0 にアップグレード](https://opendistro.github.io/for-elasticsearch/downloads.html)してください。

## コミュニティに参加しませんか

Open Distro コミュニティに参加する方法はたくさんあります。

Open Distro の[ディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)では、質問を投稿したり、ほかのコミュニティメンバーと知見を共有したりできます。

隔週のオンライン[コミュニティミートアップ](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)では、Elasticsearch、セキュリティ、パフォーマンス、機械学習などについて学べます。

issue の報告、必要な機能強化の要望、欲しいプラグインの提案は [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。

コード、テスト、ドキュメント、さらにはリリースパッケージのコントリビュートも [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。Open Distro の活用事例を紹介したい方は、[opensearch.org/blog](https://opensearch.org/blog) にブログ記事を書いてみてください。興味のある方は Twitter で連絡してください。Viraj は @vrphanse、Alolita は @alolita、Jon は @jon_handler で見つかります。

Open Distro for Elasticsearch の新しいプラグイン、クライアント、ドライバの開発にもぜひ参加してください。[Performance Analyzer RCA Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) に対するコード、ドキュメント、テストのコントリビュートも歓迎します。

Open Distro for Elasticsearch で今後予定している機能は、コードリポジトリを watch するか、プロジェクトの Web サイトで確認できます。

Open Distro for Elasticsearch を使い、コントリビュートし、成長を続けるコミュニティの一員でいてくださる皆さんに、あらためて感謝します。
