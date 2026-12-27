---
title: "[翻訳] k-NN 検索に対応した Open Distro for Elasticsearch 1.4.0 をリリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "knn", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-02-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-4-0-with-k-nearest-neighbor-k-nn-search-support-is-now-available/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

Open Distro for Elasticsearch 1.4.0 をリリースしました。バージョン 1.4.0 には、アップストリームのオープンソース版 Elasticsearch 7.4.2 と Kibana 7.4.2 に加えて、alerting、SQL、security、performance analyzer、Kibana の各プラグインの最新の更新が含まれています。あわせて、Open Distro for Elasticsearch の k-NN プラグインと Windows 用インストーラーが一般提供 (GA) になりました。新機能のテストに協力し、コントリビュートしてくださったコミュニティの皆さんに感謝します。変更点の一覧は[リリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.4.0.md)を参照してください。

## 最新パッケージのダウンロード

Docker Hub では [Open Distro for Elasticsearch 1.4.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.4.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを公開しています。compose ファイルでバージョン 1.4.0 を指定するか、`latest` タグを使ってください。

RPM や DEB を使う場合は、ドキュメントの [RPM での Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)と [Debian パッケージでの Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)を参照してください。

[Windows 用の exe](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/) がバージョン 1.4.0 に対応したので、Windows にも Elasticsearch と Kibana を簡単にインストールし、サービスとして実行できるようになりました。

Open Distro for Elasticsearch の security プラグインのアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)と [SQL JDBC ドライバ](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-0.9.0.0.jar)も最新版をダウンロードできます。

:::message
今回のリリースでは、k-NN プラグインは Docker イメージにだけ含まれています。
:::

## 新機能

### k-NN プラグイン

新しい k-NN 検索プラグインを使うと、数千次元のベクトルを持つ数十億件のドキュメントに対して、大規模かつ低レイテンシの近傍検索を実行できます。操作は通常の Elasticsearch クエリと同じくらい簡単です。このプラグインは [Non-Metric Space Library](https://github.com/nmslib/nmslib) (NMSLIB) をもとに作られており、商品のレコメンデーション、不正検知、画像や動画の検索、関連ドキュメントの検索といった用途に使えます。

ベクトルデータを保存するために、Apache Lucene の codec を拡張して新しいファイル形式を追加しました。k-NN 検索では、Elasticsearch 標準のマッピングとクエリ構文をそのまま使います。あるフィールドを k-NN 用のベクトルとして扱うには、k-NN プラグインが提供する新しい k-NN フィールド型にマッピングするだけです。

k-NN の機能は Elasticsearch のほかの機能と組み合わせて使えます。そのため、集計やフィルタリングといった Elasticsearch の豊富な検索機能を k-NN と併用して、検索結果をさらに改善できます。詳しくは [k-NN](https://github.com/opendistro-for-elasticsearch/k-NN) を参照してください。

## 開発中のパッケージと機能

### Anomaly Detection

機械学習による異常検知 (anomaly detection) をアルファ版のプラグインとして公開しました。現在も活発に開発を進めています。この機能は高次元のデータを大量に扱え、外れ値をリアルタイムに検出できます。内部では、ストリーミング用途で実績のあるアルゴリズムを実装した [Random Cut Forest](https://github.com/aws/random-cut-forest-by-aws) (RCF) ライブラリを使っています。RCF もオープンソースになったので、異常検知がどのような仕組みで判定しているかを確認しやすくなりました。

### Performance Analyzer の Root Cause Analysis (RCA) フレームワーク

Performance Analyzer RCA は、Performance Analyzer エンジンの上に構築したフレームワークです。Elasticsearch クラスタで起きる性能や信頼性の問題について、根本原因の分析 (Root Cause Analysis、RCA) を支援します。このフレームワークは Performance Analyzer のメトリクスを使って、根本原因の分析をリアルタイムに実行します。先日公開した[設計提案](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/master/rca/rfc-rca.pdf)へのフィードバックを受け付けています。

## 質問がある場合

質問は Open Distro for Elasticsearch の[コミュニティディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)に気軽に投稿してください。

## バグの報告と機能のリクエスト

バグや issue の報告、機能のリクエスト、[Open Distro for Elasticsearch](https://github.com/opendistro-for-elasticsearch/community/issues) を改善する新しいアイデアの提案を歓迎します。特定のプラグインについてバグを報告したり、PR を出したり、機能を提案したりする場合は、そのプラグインのリポジトリで issue を作成してください。そうしていただくと、私たちが内容を管理しやすくなります。

## はじめに

Open Distro for Elasticsearch へのコントリビュートを始めるには、各プラグインのリポジトリで「Good First Issue」のタグが付いた issue を選んでみてください。使い始めるにあたっては、プロジェクトの Web サイトにある Open Distro の[技術ドキュメント](https://opendistro.github.io/for-elasticsearch-docs/docs/install/)を参照してください。新しいアイデアを共有し、フィードバックをいただきながら、皆さんと一緒に Open Distro を開発していけることを楽しみにしています。
