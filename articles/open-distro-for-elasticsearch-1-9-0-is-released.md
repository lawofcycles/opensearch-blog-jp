---
title: "[翻訳] Open Distro for Elasticsearch 1.9.0 をリリースしました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-07-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-9-0-is-released/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移行したものです。記載されている情報は最新ではない、または正確ではない可能性があります。

[Open Distro for Elasticsearch 1.9.0](https://opendistro.github.io/for-elasticsearch/downloads.html) をリリースしました。このリリースでは、Performance Analyzer に [Root Cause Analysis Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) が加わりました。Anomaly Detection では、異常検知器 (anomaly detector) の[開始・停止](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/195)と[削除](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/204)をまとめて実行できるようになり、[リモートクラスタのインデックスにも対応](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/244)しました。Index State Management には、[インデックスの優先度を設定するアクション](https://github.com/opendistro-for-elasticsearch/index-management/pull/241)が追加されています。Open Distro for Elasticsearch 1.9.0 は[こちら](https://opendistro.github.io/for-elasticsearch/downloads.html)からダウンロードできます。

このリリースには、Apache 2.0 ライセンスの Elasticsearch 7.8.0 と Kibana 7.8.0 が含まれています。ディストリビューションには alerting、anomaly detection、index management、performance analyzer、security、SQL、k-NN の各プラグインも同梱しています。このほか、SQL Workbench、SQL の ODBC ドライバと JDBC ドライバ、SQL CLI クライアント、Performance Analyzer のクライアントである PerfTop も個別にダウンロードできます。

## 最新パッケージのダウンロード

Docker Hub では [Open Distro for Elasticsearch 1.9.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.9.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを公開しています。compose ファイルでバージョン 1.9.0 を指定するか、`latest` タグを使ってください。RPM や DEB を使う場合は、ドキュメントの [RPM での Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)と [Debian パッケージでの Open Distro for Elasticsearch のインストール](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)を参照してください。テストなどの用途向けに [tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) も用意しています。バージョン 1.9.0 に対応した [Windows 用パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/)を使えば、Windows にも Elasticsearch と Kibana を簡単にインストールできます。Kubernetes を使っている場合は、[Helm chart](https://opendistro.github.io/for-elasticsearch-docs/docs/install/helm/) で Open Distro for Elasticsearch をインストールできます。security、alerting notification、job scheduler のアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。[PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)の最新版は npm から、[SQL CLI クライアント](https://pypi.org/project/odfe-sql-cli/)の最新版は PyPI からダウンロードできます。[ODBC と JDBC](https://opendistro.github.io/for-elasticsearch/downloads.html#SQL) に対応した SQL ドライバも提供しています。

## リリースのハイライト

- Performance Analyzer に [Root Cause Analysis Engine](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) を追加しました。Elasticsearch クラスタで起きた性能や信頼性の問題について、根本原因分析 (RCA) を行いやすくなります。
- Anomaly Detection で、複数の異常検知器に対して[開始・停止](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/195)や[削除](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/204)をまとめて実行できるようになりました。
- Anomaly Detection が[リモートクラスタのインデックスに対応](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/244)しました。
- Index State Management に[インデックスの優先度を設定するアクション](https://github.com/opendistro-for-elasticsearch/index-management/pull/241)を追加しました。このアクションで、インデックスをリカバリする順序をユーザーが指定できます。

新機能、機能強化、インフラとドキュメントの更新、バグ修正の一覧は [1.9.0 のリリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.9.0.md)を参照してください。最新の機能とバグ修正を利用するには、[1.9.0](https://opendistro.github.io/for-elasticsearch/downloads.html) にアップグレードしてください。

## コミュニティに参加しませんか

Open Distro コミュニティに参加する方法はたくさんあります。

[Open Distro のディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)では、質問を投稿したり、ほかのコミュニティメンバーと知見を共有したりできます。[隔週のオンラインコミュニティミートアップ](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)では、Elasticsearch、セキュリティ、パフォーマンス、機械学習などについて学べます。

issue の報告、必要な機能強化の要望、欲しいプラグインの提案は [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。

コード、テスト、ドキュメント、さらにはリリースパッケージのコントリビュートも [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。Open Distro の活用事例を紹介したい方は、[opensearch.org/blog](https://opensearch.org/blog) にブログ記事を書いてみてください。興味のある方は Twitter で私 (@vrphanse) に連絡してください。

Open Distro for Elasticsearch の新しいプラグイン、クライアント、ドライバの開発にもぜひ参加してください。[Kibana Reports](https://github.com/opendistro-for-elasticsearch/kibana-reports) や [Anomaly Detection の Historical Workbench](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/issues/214) など、開発中の機能に対するコードやドキュメントのコントリビュートも歓迎します。

Open Distro for Elasticsearch で今後予定している機能は、コードリポジトリを watch するか、[ロードマップ](https://github.com/orgs/opendistro-for-elasticsearch/projects/3)で確認できます。

Open Distro for Elasticsearch を使い、コントリビュートし、成長を続けるコミュニティの一員でいてくださる皆さんに、あらためて感謝します。
