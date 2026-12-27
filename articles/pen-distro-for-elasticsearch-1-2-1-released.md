---
title: "[翻訳] Open Distro for Elasticsearch 1.2.1 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2019-11-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/pen-distro-for-elasticsearch-1-2-1-released/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Open Distro for Elasticsearch バージョン 1.2.1 をダウンロードできるようになりました。

## バージョン 1.2.1 の内容

バージョン 1.2.1 には、アップストリームのオープンソース版 Elasticsearch 7.2.1 と Kibana 7.2.1 に加えて、Alerting、Performance Analyzer、Security、SQL をはじめとする Open Distro の全プラグインと、対応する Kibana プラグインが含まれています。SQL JDBC ドライバと、Performance Analyzer のクライアントである PerfTop も同梱しています。機能強化、バグ修正、新機能の詳細は、GitHub にある各プラグインのリリースノートを参照してください。以前のリリースを使う必要がある場合は、Open Distro の[バージョン履歴](https://opendistro.github.io/for-elasticsearch-docs/version-history/)の表を参照してください。

## 最新パッケージのダウンロード

今回のリリースの [Open Distro for Elasticsearch](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Kibana](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) の Docker イメージは Docker Hub からダウンロードできます。Docker を使っている場合は、compose ファイルで 1.2.1 を指定するか、latest タグを使ってください。[RPM](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/)、[Debian](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)、[Linux の tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) のパッケージでもインストールできます。PerfTop クライアントは[こちら](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)から、SQL JDBC ドライバは[こちら](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-0.9.0.0.jar)からダウンロードできます。Security プラグインのアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) にあります。すでにお気づきの方も多いと思いますが、1.2.1 のアーティファクトとパッケージは 11 月初めからダウンロードできる状態になっていました。

## リリースの詳細

### Alerting

- v1.2.0.1 向けに build.gradle とリリースノートを更新 [(#105)](https://github.com/opendistro-for-elasticsearch/alerting/pull/105)
- ES 7.2.1 にアップグレード [(#110)](https://github.com/opendistro-for-elasticsearch/alerting/pull/110)
- Alerting と Anomaly Detection を連携 [(コミット)](https://github.com/opendistro-for-elasticsearch/alerting/commit/ae1cfc6f829de1d445a0ee5257cbaacc4f87eaf3)
- プラグインのバージョンを更新 [(コミット)](https://github.com/opendistro-for-elasticsearch/alerting/commit/37287521a5231bd7446555586233198c8d4d9676)
- Anomaly Detection の結果レスポンスをパースするときの例外を修正 [(#132)](https://github.com/opendistro-for-elasticsearch/alerting/pull/132)

### Alerting Kibana UI

- package.json とリリースノートを更新 [(#99)](https://github.com/opendistro-for-elasticsearch/alerting-kibana-plugin/pull/99)
- Alerting と Anomaly Detection を連携 [(コミット)](https://github.com/opendistro-for-elasticsearch/alerting-kibana-plugin/commit/987c22cb57633e1615b809bdf017ca017bf2a598)

### Performance Analyzer

- Elasticsearch v7.2.1 に対応するよう Performance Analyzer を更新 [(コミット)](https://github.com/opendistro-for-elasticsearch/performance-analyzer/commit/0f513119f2a61293b2429eca3d162196d1833963)
- プルリクエストをマージ [(#76)](https://github.com/opendistro-for-elasticsearch/performance-analyzer/pull/76)

### Security

- ES 7.2.1 に対応 [(#153)](https://github.com/opensearch-project/security/pull/153)
- proxy authenticator を拡張し、ヘッダー経由で追加の属性を渡せるようにした [(#174)](https://github.com/opensearch-project/security/pull/174)

### Security Advanced Modules

- ES 7.2.1 に対応 [(#49)](https://github.com/opendistro-for-elasticsearch/security-advanced-modules/pull/49)

### Security Parent

- ES 7.2.1 に対応 [(#26)](https://github.com/opendistro-for-elasticsearch/security-parent/pull/26)

### Security Kibana UI

- ES 7.2.1 に対応 [(#106)](https://github.com/opensearch-project/security-dashboards-plugin/pull/106)
- opendistro_security のバージョンを 7.2.1 に更新 [(コミット)](https://github.com/opensearch-project/security-dashboards-plugin/commit/e3432d7e29df19a519d1b8a02aa1dd164a934eaf)
- Security Kibana プラグインの Open Distro バージョンを 1.2.1.0 に更新 [(#107)](https://github.com/opensearch-project/security-dashboards-plugin/pull/107)

### SQL

- Open Distro 1.2.1 に対応 [(#219)](https://github.com/opendistro-for-elasticsearch/sql/pull/219)

### SQL JDBC

- バージョンを 1.2.1 に変更し、リリースノートを更新 [(#27)](https://github.com/opendistro-for-elasticsearch/sql-jdbc/pull/27)
- version.java のバージョンを更新

### Job Scheduler

- Elasticsearch 7.2.1 に対応 [(#27)](https://github.com/opendistro-for-elasticsearch/job-scheduler/pull/27)

### PerfTop

- Open Distro 1.2.1 リリースに対応するよう PerfTop を更新 [(コミット)](https://github.com/opendistro-for-elasticsearch/perftop/commit/73aff7068b330100e47ccf1bb89f8b009a60018a)
- package.json のバージョンを 1.2.1 に更新 [(コミット)](https://github.com/opendistro-for-elasticsearch/perftop/commit/3747dc265d2c6c59520de5e64172d3841ead7095)
- 脆弱性を修正 [(コミット)](https://github.com/opendistro-for-elasticsearch/perftop/commit/5c400aecf0e5702e683936e2a4a114d49aa3f7d7)
- プルリクエストをマージ [(#31)](https://github.com/opendistro-for-elasticsearch/perftop/pull/31)

各コンポーネントの最新のリリースノートは、[Alerting](https://github.com/opendistro-for-elasticsearch/alerting/releases)、[Alerting Kibana UI](https://github.com/opendistro-for-elasticsearch/alerting-kibana-plugin/releases)、[Performance Analyzer](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/opendistro-1.0/release-notes)、[PerfTop](https://github.com/opendistro-for-elasticsearch/perftop/blob/opendistro-1.0/release-notes)、[Security](https://github.com/opensearch-project/security/releases)、[Security Kibana UI](https://github.com/opensearch-project/security-dashboards-plugin/releases)、[SQL](https://github.com/opendistro-for-elasticsearch/sql/releases)、[SQL JDBC](https://github.com/opendistro-for-elasticsearch/sql-jdbc/releases) ドライバ、[Job Scheduler](https://github.com/opendistro-for-elasticsearch/job-scheduler/releases) の各ページにあります。

## 開発中の機能

以下は開発中の機能です。ぜひ内容を確認して、開発に参加してください。これらのプラグインの開発版をダウンロードして、テストや試用に使い、フィードバックを送ることもできます。

- [k-NN](https://github.com/opendistro-for-elasticsearch/k-NN)
- [Index Management](https://github.com/opendistro-for-elasticsearch/index-management)
- [Index Management Kibana UI](https://github.com/opendistro-for-elasticsearch/index-management-kibana-plugin)
- [Anomaly Detection](https://github.com/opendistro-for-elasticsearch/anomaly-detection/)
- [Anomaly Detection Kibana UI](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin)

## RCA の設計 RFC へのフィードバックのお願い

Performance Analyzer の根本原因分析 (Root Cause Analysis、RCA) の設計 RFC について、皆さんのフィードバックをお待ちしています。RFC は[こちら](https://github.com/opendistro-for-elasticsearch/performance-analyzer/tree/master/rca)で読めます。コメントは[こちら](https://github.com/opendistro-for-elasticsearch/performance-analyzer/issues/73)に書き込んでください。

### 質問

質問はプロジェクトの[コミュニティフォーラム](https://discuss.opendistrocommunity.dev/)でお気軽にどうぞ。フォーラムでほかのコミュニティメンバーの質問に答えるのも歓迎します。2 週間ごとに 30 分のオンラインコミュニティミーティングも開いているので、[参加](https://www.meetup.com/OpenSearch/)して質問することもできます。

### バグ報告と機能リクエスト

Open Distro を改善するためのバグ報告、機能リクエスト、新しいアイデアの提案は、[GitHub のコミュニティ](https://github.com/opendistro-for-elasticsearch/community/issues)の Issue ページで受け付けています。特定のプラグインについてバグを見つけた場合や機能を提案したい場合は、そのプラグインのリポジトリで Issue を登録してください。

### これから始める方へ

これからオープンソースへの貢献を始める方は、「Good First Issue」タグの付いた Issue を選んで Open Distro for Elasticsearch への貢献を始めてみてください。プロジェクトの Web サイトには充実した[技術ドキュメント](https://opendistro.github.io/for-elasticsearch-docs/docs/install/)があるので、導入時に参照してください。

質問があれば、私 (alolitas) まで気軽に連絡してください。Open Distro for Elasticsearch を使っていただきありがとうございます。ぜひ Open Distro で開発を進めてください。
