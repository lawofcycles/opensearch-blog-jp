---
title: "[翻訳] Open Distro for Elasticsearch 1.2.0 をリリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2019-09-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-2-0-released/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Open Distro for Elasticsearch 1.2.0 をリリースしました。今回から Linux 向けの tarball パッケージも提供します。

## 1.2.0 の内容

リリース 1.2.0 には、アップストリームのオープンソース版 Elasticsearch 7.2.0 と Kibana 7.2.0 に加えて、Open Distro のすべてのプラグインが含まれています。対象は alerting、performance analyzer、security、SQL の各プラグイン、alerting、security、SQL 用の Kibana プラグイン、SQL JDBC ドライバです。Performance Analyzer のクライアントである PerfTop も同梱しています。機能強化やバグ修正などの詳細は、GitHub にある各プラグインのリリースノートを参照してください。以前のリリースを使う必要がある場合は、Open Distro の[バージョン履歴](https://opendistro.github.io/for-elasticsearch-docs/version-history/)の表を参照してください。

## 最新パッケージのダウンロード

このリリースの [Open Distro for Elasticsearch](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Kibana](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) の Docker イメージは Docker Hub からダウンロードできます。Docker を使う場合は、compose ファイルで 1.2.0 を指定するか、`latest` タグを使ってください。[RPM](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/) と [Debian](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/) のパッケージでもインストールできます。PerfTop クライアントは[こちら](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)から、SQL JDBC ドライバは[こちら](https://d3g5vo6xdbdb9a.cloudfront.net/downloads/elasticsearch-clients/opendistro-sql-jdbc/opendistro-sql-jdbc-0.9.0.0.jar)からダウンロードできます。security プラグインのアーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。

バージョン 1.2.0 から新たに提供する Open Distro for Elasticsearch の [Linux 向け tarball](https://opendistro.github.io/for-elasticsearch/downloads.html) と、[Open Distro Kibana 1.2.0 の Linux 向け tarball](https://opendistro.github.io/for-elasticsearch/downloads.html) もあわせて利用してください。

## リリースの詳細

### ALERTING

- ElasticThreadContextElement を整理しました ([#95](https://github.com/opendistro-for-elasticsearch/alerting/pull/95))
- interval に 0 や負の値を設定できないようにしました ([#92](https://github.com/opendistro-for-elasticsearch/alerting/pull/92))
- execute API がスレッドコンテキストを保持するように更新しました。モニターの実行時に ElasticThreadContextElement を使い、必要なコンテキスト変数を保持します ([#90](https://github.com/opendistro-for-elasticsearch/alerting/pull/90))

### ALERTING KIBANA UI

- fstream を 1.0.11 から 1.0.12 に更新しました ([#82](https://github.com/opendistro-for-elasticsearch/alerting-kibana-plugin/pull/82))

### PERFORMANCE ANALYZER

- RCA の RFC を追加しました (#72)
- import の順序を整理し、ユニットテストをリファクタリングしました
- Mac でユニットテストが失敗する問題を修正しました。MasterServiceEventMetrics の収集中に発生する Null Pointer Exception を修正しました
- マスターノードが完全に起動する前に Performance Analyzer がメトリクスの収集を始めたときに発生する NullPointerException を修正しました

### SECURITY

- 保護対象インデックスの権限を security インデックスと同じにしました。Protected Index Kibana Fix 1.1 ([#132](https://github.com/opensearch-project/security/pull/132))
- 特定のロールに対してインデックスやインデックスパターンへのアクセスをブロックできるようにし、これらのインデックスの保護を一段階強化しました ([#126](https://github.com/opensearch-project/security/pull/126))
- injected user が有効な場合に opendistro インデックスを初期化するようにしました ([#125](https://github.com/opensearch-project/security/pull/125))
- security の設定を修正しました
- com.fasterxml.jackson.core をバージョン 2.9.9.2 に更新しました

### SECURITY ADVANCED MODULES

- 保護対象インデックスに対応するための変更を加えました。OpenDistroSecurityFlsDlsIndexSearcherWrapper で PrivilegesEvaluator を使えるように変更しています ([#37](https://github.com/opendistro-for-elasticsearch/security-advanced-modules/pull/37))
- API エンドポイントの命名を修正しました
- security の設定を修正しました
- com.fasterxml.jackson.core をバージョン 2.9.9.2 に更新しました

### SECURITY KIBANA UI

- build.sh を呼び出すときの引数の順序の誤りを修正しました
- パスワードの検証エラーを修正しました
- 1.2 で logout_url を設定できるようにしました ([#82](https://github.com/opensearch-project/security-dashboards-plugin/pull/82))
- API エンドポイントの命名を修正しました

### SQL

- nested ドキュメントに対する通常の LEFT JOIN に対応しました ([#167](https://github.com/opendistro-for-elasticsearch/sql/pull/167))
- AST で SQLExpr に親がない場合に親を追加するようにしました ([#180](https://github.com/opendistro-for-elasticsearch/sql/pull/180))
- join limit hint に関する不安定なテストを無効にしました ([#181](https://github.com/opendistro-for-elasticsearch/sql/pull/181))
- nested クエリの WHERE 条件で属性のエイリアスを使えるようにしました ([#178](https://github.com/opendistro-for-elasticsearch/sql/pull/178))
- フィールド名とロケールを受け取る LOWER 関数と UPPER 関数を追加しました ([#177](https://github.com/opendistro-for-elasticsearch/sql/pull/177))
- 識別子の生成方法を、グローバルな ID から関数名ごとの ID に変更しました ([#128](https://github.com/opendistro-for-elasticsearch/sql/pull/128))
- ORDER BY と GROUP BY の式にエイリアスを付けられるようにしました ([#171](https://github.com/opendistro-for-elasticsearch/sql/pull/171))
- 不安定なテストからタイムアウトを取り除き、モックの時計で不変条件を検証するように置き換えました ([#172](https://github.com/opendistro-for-elasticsearch/sql/pull/172))
- パーサーと AggregationQueryAction で、フィールドと式に対応するインライン化を修正しました ([#162](https://github.com/opendistro-for-elasticsearch/sql/pull/162))
- ORDER BY の式をインライン化するようにしました ([#168](https://github.com/opendistro-for-elasticsearch/sql/pull/168))
- ORDER BY で CASE を使えるように拡張しました ([#158](https://github.com/opendistro-for-elasticsearch/sql/pull/158))
- `*` とフィールド名を両方選択した場合にすべてのフィールドを返すようにしました ([#165](https://github.com/opendistro-for-elasticsearch/sql/pull/165))
- マージ時のコンフリクト解消で抜け落ちた import 文を追加しました ([#164](https://github.com/opendistro-for-elasticsearch/sql/pull/164))
- 条件に True/False を含む WHERE 句のクエリに対応しました ([#157](https://github.com/opendistro-for-elasticsearch/sql/pull/157))
- checkstyle を有効にし、ビルドが通るようにコードの問題を修正しました ([#163](https://github.com/opendistro-for-elasticsearch/sql/pull/163))
- スクリプト関数を使った集計クエリの出力レコード数を増やしました ([#160](https://github.com/opendistro-for-elasticsearch/sql/pull/160), [#156](https://github.com/opendistro-for-elasticsearch/sql/pull/156))
- JDBC ドライバで PERCENTILES に対応しました。#26 の修正です ([#146](https://github.com/opendistro-for-elasticsearch/sql/pull/146))
- nested クエリで text と keyword を持つフィールドに対する単一条件の結果を修正しました ([#135](https://github.com/opendistro-for-elasticsearch/sql/pull/135))
- .gitignore に .vscode と build/ を追加しました ([#139](https://github.com/opendistro-for-elasticsearch/sql/pull/139))
- IN 述語のサブクエリに対応しました ([#126](https://github.com/opendistro-for-elasticsearch/sql/pull/126))
- 統合テストが失敗した場合にも integTestCluster を終了するようにバグを修正しました ([#133](https://github.com/opendistro-for-elasticsearch/sql/pull/133))
- Jenkins で見つかったユニットテストの失敗を修正しました。日付を正しく比較するには日付の形式を UTC にする必要がありました ([#130](https://github.com/opendistro-for-elasticsearch/sql/pull/130))

### SQL JDBC

- 利用者が用意した AWS の認証情報プロバイダーに対応しました ([#22](https://github.com/opendistro-for-elasticsearch/sql-jdbc/pull/22))

### JOB SCHEDULER, PERFTOP, SECURITY PARENT

- 変更はありません。

各コンポーネントの最新のリリースノートは、[Alerting](https://github.com/opendistro-for-elasticsearch/alerting/releases)、[Alerting Kibana UI](https://github.com/opendistro-for-elasticsearch/alerting-kibana-plugin/releases)、[Performance Analyzer](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/opendistro-1.0/release-notes)、[PerfTop](https://github.com/opendistro-for-elasticsearch/perftop/blob/opendistro-1.0/release-notes)、[Security](https://github.com/opensearch-project/security/releases)、[Security Kibana UI](https://github.com/opensearch-project/security-dashboards-plugin/releases)、[SQL](https://github.com/opendistro-for-elasticsearch/sql/releases)、[SQL JDBC](https://github.com/opendistro-for-elasticsearch/sql-jdbc/releases) ドライバ、[Job Scheduler](https://github.com/opendistro-for-elasticsearch/job-scheduler/releases) の各ページを参照してください。

## 開発中の機能

開発中の機能もぜひ試して、開発に参加してください。これらのプラグインの開発版をダウンロードして、テストや実験に使い、フィードバックを送ることもできます。

- [k-NN](https://github.com/opendistro-for-elasticsearch/k-NN) 検索
- [Index Management](https://github.com/opendistro-for-elasticsearch/index-management)
- [Index Management Kibana UI](https://github.com/opendistro-for-elasticsearch/index-management-kibana-plugin)

## RCA の設計 RFC へのコメントを受け付けています

Performance Analyzer の根本原因分析 (Root Cause Analysis、RCA) の設計 RFC について、ぜひフィードバックをお寄せください。RFC は[こちら](https://github.com/opendistro-for-elasticsearch/performance-analyzer/tree/master/rca)で確認でき、コメントは[こちら](https://github.com/opendistro-for-elasticsearch/performance-analyzer/issues/73)で受け付けています。

## 質問

質問は[プロジェクトのコミュニティディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)でお気軽にどうぞ。ほかのコミュニティメンバーの参考になるよう、フォーラムで質問に回答することにもぜひ協力してください。

## バグ報告と機能リクエスト

バグの報告、機能のリクエスト、Open Distro を改善する新しいアイデアの提案は、[GitHub のコミュニティ](https://github.com/opendistro-for-elasticsearch/community/issues)の Issue ページで受け付けています。特定のプラグインのバグを見つけた場合や機能を提案したい場合は、そのプラグインのリポジトリで Issue を作成してください。

## 参加するには

オープンソースへのコントリビュートをこれから始める方は、「Good First Issue」タグが付いた Issue を選んで Open Distro for Elasticsearch へのコントリビュートを始められます。プロジェクトの Web サイトには、始めるときに役立つ[技術ドキュメント](https://opendistro.github.io/for-elasticsearch-docs/docs/install/)が豊富に用意されています。

Open Distro for Elasticsearch でどんどん開発しましょう! 🚀
