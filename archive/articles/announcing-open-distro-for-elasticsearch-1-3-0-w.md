---
title: "[翻訳] Open Distro for Elasticsearch 1.3.0 リリース、Helm chart と Windows に対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "kubernetes", "windows"]
publication_name: "opensearch"
published: true
published_at: 2019-12-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-open-distro-for-elasticsearch-1-3-0-w-helm-chart-for-kubernetes-and-windows-support/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Open Distro for Elasticsearch 1.3.0 をリリースしました。バージョン 1.3.0 には、アップストリームのオープンソース版 Elasticsearch 7.3.2 と Kibana 7.3.2 に加えて、アラート、SQL、セキュリティ、Performance Analyzer、Kibana の各プラグインの最新の更新が含まれています。また、Open Distro for Elasticsearch Index Management の一般提供 (GA) を開始し、Windows 向けのインストーラー、Kubernetes 用の Helm chart、Elasticsearch をデプロイするための CloudFormation テンプレートも提供します。これらの新機能の一部はコミュニティの皆さんの貢献と支援があってリリースできました。ありがとうございます。リリースノートの全文は[こちら](https://discuss.opendistrocommunity.dev/t/open-distro-for-elasticsearch-1-3-0-released-with-helm-chart-for-kubernetes-and-windows-support/2028)です。

## 最新パッケージのダウンロード

Docker Hub で [Open Distro for Elasticsearch 1.3.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.3.0](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) のイメージを入手できます。compose ファイルで 1.3.0 を指定するか、latest タグを使ってください。[RPM](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/) と [Debian パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)によるインストール方法はドキュメントを参照してください。Open Distro for Elasticsearch のセキュリティプラグインのアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) にあります。Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)と [SQL JDBC ドライバ](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-0.9.0.0.jar)も最新版をダウンロードできます。

## 新機能

### Index Management

Open Distro for Elasticsearch の Index Management プラグインは、インデックスの状態管理のように定期的に繰り返す作業を自動化します。外部のシステムから定期実行する必要はなくなります。Index Management の Kibana プラグインには管理画面があり、ユーザーはインデックスを監視したり、インデックスの経過時間、サイズ、ドキュメント数などユーザーが定義した条件に基づいて、ライフサイクルの各段階でポリシーを適用したりできます。Index State Management では、インデックスパターンに適用するカスタムポリシーを数の制限なく定義でき、インデックスをある状態から別の状態へ移せます。状態ごとに、実行するアクションの一覧と、次の状態へ遷移する条件を定義できます。

### Kubernetes 向けの Open Distro for Elasticsearch のデプロイ

新しい Open Distro for Elasticsearch の Helm chart を使うと、Kubernetes や Amazon EKS 上で Elasticsearch のデプロイをスケールアウトできます。この Helm chart は Elasticsearch と Kibana のインストールと更新に対応しています。マスターノード、クライアントノード、データノードを構成でき、TLS、カスタム証明書、RBAC、マルチテナンシーといったクラスタのセキュリティ設定のオプションも用意しています。

### CloudFormation テンプレート

CloudFormation テンプレートを使って、Open Distro for Elasticsearch のクラスタ一式を作成できるようになりました。作成されるクラスタには、VPC による安全なネットワーク構成、構成を変更できるデータノード、マスターノード、クライアントノードが含まれます。クライアントノードはパブリック IP アドレスを持ち、Kibana へのアクセスを提供します。

## 開発中のパッケージと機能

Windows インストーラーのアルファ版と、開発中の新しいプラグインもお知らせします。必要な機能、バグ、テストについて Issue や PR を送ったり、自分で開発したりして、ぜひ参加してください。

### Windows への Open Distro for Elasticsearch のデプロイ

バージョン 1.3.0 に対応した Windows 用の exe を使うと、Windows に Elasticsearch と Kibana を簡単にインストールし、サービスとして実行できます。Windows 10 と Windows Server 2019 で動作を確認しています。

### Anomaly Detection

機械学習を使った異常検知 (Anomaly Detection) をアルファ版のプラグインとして公開しました。現在も開発を進めています。この機能は高次元のデータを大量に扱え、外れ値をリアルタイムに検出します。内部では [Random Cut Forest](https://github.com/aws/random-cut-forest-by-aws) (RCF) ライブラリを使っています。RCF はストリーミング処理の用途で実績のあるアルゴリズムです。RCF もオープンソースになったので、異常検知がどのように判定しているかを確認しやすくなりました。

### Performance Analyzer の根本原因分析 (RCA) フレームワーク

Performance Analyzer RCA は、Performance Analyzer のエンジンの上に構築したフレームワークで、Elasticsearch クラスタで起きる性能と信頼性の問題の根本原因分析 (Root Cause Analysis、RCA) を行います。このフレームワークは Performance Analyzer のメトリクスを使って、根本原因分析をリアルタイムに実行します。先日公開した[設計提案](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/master/rca/rfc-rca.pdf)へのフィードバックを受け付けています。

## 質問

質問は Open Distro for Elasticsearch の[コミュニティフォーラム](https://discuss.opendistrocommunity.dev/)でお気軽にどうぞ。

## バグ報告と機能リクエスト

[Open Distro for Elasticsearch](https://github.com/opendistro-for-elasticsearch/community/issues) を改善するためのバグ報告、Issue の登録、機能リクエスト、新しいアイデアの提案を歓迎します。特定のプラグインについてバグ報告、PR の作成、機能の提案をする場合は、そのプラグインのリポジトリで Issue を登録してください。そうしてもらえると、私たちが内容を整理しやすくなります。

## はじめに

Open Distro for Elasticsearch への貢献を始めるには、各プラグインのリポジトリで「Good First Issue」タグの付いた Issue を選んでください。導入にあたっては、プロジェクトの Web サイトにある Open Distro の[技術ドキュメント](https://opendistro.github.io/for-elasticsearch-docs/docs/install/)を参照してください。新しいアイデアを共有し、フィードバックをいただきながら、皆さんと一緒に Open Distro を開発していけることを楽しみにしています。
