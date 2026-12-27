---
title: "[翻訳] OpenSearch Release Candidate (RC1) を公開しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "release", "oss"]
publication_name: "opensearch"
published: true
published_at: 2021-06-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-release-candidate-announcement/

本日、OpenSearch (Elasticsearch 7.10.2 から派生) と OpenSearch Dashboards (Kibana 7.10.2 から派生) のバージョン 1.0.0 の Release Candidate (RC1) を発表します。Release Candidate には、ダウンロード可能な[アーティファクト](https://opensearch.org/downloads.html) (Linux の tar と Docker イメージ) と、後述する多数の OpenSearch プラグインが含まれています。

## Release Candidate とは何か

この Release Candidate は、機能がすべてそろい、自動テストを通過した段階のバージョンです。General Availability (GA) としてリリースする前に、期待どおりに機能するかを検証するために出しています。今回の Release Candidate の目的は、現時点のリリースをコミュニティに共有し、GA リリース前の最終的なテストとフィードバックをお願いすることです。今後 OpenSearch と OpenSearch Dashboards の 1.0.0 をリリースするまでの間に入る変更は、重大なバグの修正と、追加のアーティファクト (後述) の公開だけの予定です。

## この Release Candidate に含まれるもの

今回のリリースには多数の機能強化と修正が入っています。たとえば、Trace Analytics での span のフィルタリング、Notebooks でのテナントのサポート、K-NN のフィールド単位でのアルゴリズム選択、Index Management での transform のサポート、レポート機能でのスケジュール設定とテナントのサポートなどです。各コンポーネントのハイライトは以下のリリースノートを参照してください。

- [OpenSearch](https://github.com/opensearch-project/OpenSearch/blob/main/release-notes/opensearch.release-notes-1.0.0-rc1.md)
- [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.x/release-notes/opensearch-dashboards.release-notes-1.0.0-rc1.md)
- [Anomaly Detection](https://github.com/opensearch-project/anomaly-detection/blob/1.x/release-notes/opensearch-anomaly-detection.release-notes-1.0.0.0-rc1.md)
- [Anomaly Detection Dashboards](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin/blob/1.x/release-notes/opensearch-anomaly-detection-dashboards.release-notes-1.0.0.0-rc1.md)
- [Security](https://github.com/opensearch-project/security-dashboards-plugin/blob/1.x/release-notes/opensearch-security-dashboards-plugin.release-notes-1.0.0.0-rc1.md)
- [Security Dashboards](https://github.com/opensearch-project/security/blob/1.x/release-notes/opensearch-security.release-notes-1.0.0.0-rc1.md)
- [Performance Analyzer](https://github.com/opensearch-project/performance-analyzer/blob/1.x/release-notes/opensearch-performance-analyzer.release-notes-1.0.0.0-rc1.md)
- [PerfTop](https://github.com/opensearch-project/perftop/blob/1.x/release-notes/opensearch-perftop.release-notes-1.0.0.0-rc1.md)
- [K-NN](https://github.com/opensearch-project/k-NN/blob/1.x/release-notes/opensearch-knn.release-notes-1.0.0.0-rc1.md)
- [Job Scheduler](https://github.com/opensearch-project/job-scheduler/blob/1.x/release-notes/opensearch.job-scheduler.release-notes-1.0.0.0-rc1.md)
- [Index Management](https://github.com/opensearch-project/index-management/blob/1.x/release-notes/opensearch-index-management.release-notes-1.0.0.0-rc1.md)
- [Index Management Dashboards](https://github.com/opensearch-project/index-management-dashboards-plugin/blob/1.x/release-notes/opensearch-index-management-dashboards-plugin.release-notes-1.0.0.0-rc1.md)
- [Alerting](https://github.com/opensearch-project/alerting/blob/1.x/release-notes/opensearch-alerting.release-notes-1.0.0.0-rc1.md)
- [Alerting Dashboards](https://github.com/opensearch-project/alerting-dashboards-plugin/blob/1.x/release-notes/opensearch-alerting-dashboards-plugin.release-notes-1.0.0.0-rc1.md)
- [SQL/PPL OpenSearch Plugin](https://github.com/opensearch-project/sql/blob/1.x/release-notes/opensearch-sql.release-notes-1.0.0.0-rc1.md)
- [Query Workbench Dashboards Plugin](https://github.com/opensearch-project/sql/blob/1.x/release-notes/opensearch-sql.release-notes-1.0.0.0-rc1.md)
- [SQL JDBC Driver](https://github.com/opensearch-project/sql/blob/1.x/release-notes/opensearch-sql.release-notes-1.0.0.0-rc1.md)
- [SQL CLI Client](https://github.com/opensearch-project/sql/blob/1.x/release-notes/opensearch-sql.release-notes-1.0.0.0-rc1.md)
- [SQL ODBC Driver](https://github.com/opensearch-project/sql/blob/1.x/release-notes/opensearch-sql.release-notes-1.0.0.0-rc1.md)
- [Notebooks OpenSearch Plugin](https://github.com/opensearch-project/dashboards-notebooks/blob/1.x/release-notes/opensearch-dashboards-notebooks.release-notes-1.0.0.0-rc1.md)
- [Notebooks Dashboards Plugin](https://github.com/opensearch-project/dashboards-notebooks/blob/1.x/release-notes/opensearch-dashboards-notebooks.release-notes-1.0.0.0-rc1.md)
- [Reporting Opensearch Plugin](https://github.com/opensearch-project/dashboards-reports/blob/1.x/release-notes/opensearch-dashboards-reports.release-notes-1.0.0.0-rc1.md)
- [Reporting Dashboards Plugin](https://github.com/opensearch-project/dashboards-reports/blob/1.x/release-notes/opensearch-dashboards-reports.release-notes-1.0.0.0-rc1.md)
- [Trace Analytics Dashboards Plugin](https://github.com/opensearch-project/trace-analytics/blob/1.x/release-notes/opensearch-trace-analytics.release-notes-1.0.0.0-rc1.md)
- [Gantt Charts Dashboards Visualization Plugin](https://github.com/opensearch-project/dashboards-visualizations/blob/1.x/release-notes/opensearch-dashboards-visualizations.release-notes-1.0.0.0-rc1.md)
- [Async-Search](https://github.com/opensearch-project/asynchronous-search/blob/1.x/release-notes/opensearch-asynchronous-search.release-notes-1.0.0.0-rc1.md)
- [Common-Utils](https://github.com/opensearch-project/common-utils/blob/1.x/release-notes/opensearch-common-utils.release-notes-1.0.0.0-rc1.md)

プロジェクト全体の変更点は[統合リリースノート](https://github.com/opensearch-project/opensearch-build/blob/opensearch-1.0.0-rc1/release-notes/opensearch-release-notes-1.0.0-rc1.md)にまとめています。

## この Release Candidate に含まれないもの

- *最小構成のアーティファクト*: コミュニティからの[フィードバック](https://github.com/opensearch-project/opensearch-build/issues/31)を受けて、GA では OpenSearch プラグイン (Alerting、Anomaly Detection、Security など) を含まない、単体で動く最小構成のアーティファクトもダウンロードできるようにします。
- *追加のアーティファクト*: この Release Candidate で提供するのは、現在のアーティファクト (Linux の tar と Docker イメージ) だけです。GA では RPM (X64)、Windows (X64)、DEB (X64) を追加します。OpenSearch 1.1 では Tar (ARM64)、DEB (ARM64)、RPM (ARM64)、MacOS (M1 ARM)、MacOS (X64) を追加する予定です。
- *ライセンスチェックを行うクライアント*: ライセンスチェックが原因で互換性が失われる既知の問題があります (Beats 7.13 など)。OpenSearch コミュニティ向けの解決策は GA までに用意する予定です。

## 協力のお願い

いちばん助かるのは、Release Candidate をさまざまな形で実際に動かしてみてもらうことです。コミュニティからのテストやフィードバックは、どんなに小さなものでも、この Release Candidate が期待どおりに動作しているかの確認と、GA リリースの品質向上につながります。手始めに、以下のような協力をお願いします。

- Release Candidate をインストールし、見つけたバグを [issue](https://github.com/opensearch-project/OpenSearch/issues) で報告する。
- 検証用のクラスタで、既存の Elasticsearch や ODFE (Open Distro for Elasticsearch) のバージョンから OpenSearch RC1 へのローリングアップグレードを試す。
- クライアントを試す。何が動いて何が動かないかがわかれば、issue を作成して優先順位を付けられます。
- [ドキュメント](https://opensearch.org/docs/)を使ってみて、追加してほしい内容を教えてください。役立つと思う内容があれば、[PR](https://github.com/opensearch-project/documentation-website/pulls) を送るか [issue](https://github.com/opensearch-project/documentation-website/issues) を作成してください。

OpenSearch 1.0.0 や OpenSearch Dashboards 1.0.0 をインストールまたはアップグレードする前に、リリースノート ([OpenSearch](https://github.com/opensearch-project/OpenSearch/blob/main/release-notes/opensearch.release-notes-1.0.0-rc1.md) と [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.x/release-notes/opensearch-dashboards.release-notes-1.0.0-rc1.md)) を読んでください。この 1.0.0 の Release Candidate はコミュニティでのテストには使えますが、本番環境では使わないでください。この Release Candidate は、テストと検証の目的でのみ提供しています。

## 協力といえば

現在 OpenSearch にコントリビュートしてくださっている皆さんに感謝します。

[aadrien](https://discuss.opendistrocommunity.dev/u/aadrien), [accat](https://discuss.opendistrocommunity.dev/u/accat), [ace03uec](https://github.com/ace03uec), [adkalavadia](https://discuss.opendistrocommunity.dev/u/adkalavadia), [alexz00](https://discuss.opendistrocommunity.dev/u/alexz00), [AmiStrn](https://github.com/AmiStrn), [amitai](https://discuss.opendistrocommunity.dev/u/amitai), [anthonylouisbsb](https://github.com/anthonylouisbsb), [aparo](https://discuss.opendistrocommunity.dev/u/aparo), [asfoorial](https://discuss.opendistrocommunity.dev/u/asfoorial), [astateofmind](https://discuss.opendistrocommunity.dev/u/astateofmind), [Bhupendra](https://discuss.opendistrocommunity.dev/u/Bhupendra), [BlackMetalz](https://discuss.opendistrocommunity.dev/u/BlackMetalz), [Bobpartb](https://discuss.opendistrocommunity.dev/u/Bobpartb), [bradlee](https://discuss.opendistrocommunity.dev/u/bradlee), [brandtj](https://discuss.opendistrocommunity.dev/u/brandtj), [Conan-Kudo](https://github.com/Conan-Kudo), [dawnfoster](https://discuss.opendistrocommunity.dev/u/dawnfoster), [denysvitali](https://github.com/denysvitali), [dirkhh](https://discuss.opendistrocommunity.dev/u/dirkhh), [erhan](https://discuss.opendistrocommunity.dev/u/erhan), [erickg](https://discuss.opendistrocommunity.dev/u/erickg), [fabide](https://discuss.opendistrocommunity.dev/u/fabide), [FreCap](https://github.com/FreCap), [frotsch](https://discuss.opendistrocommunity.dev/u/frotsch), [galangel](https://github.com/galangel), [geekygirldawn](https://github.com/geekygirldawn), [GezimSejdiu](https://discuss.opendistrocommunity.dev/u/GezimSejdiu), [ginger](https://discuss.opendistrocommunity.dev/u/ginger), [GoodMirek](https://discuss.opendistrocommunity.dev/u/GoodMirek), [hagayg](https://discuss.opendistrocommunity.dev/u/hagayg), [Hakky54](https://github.com/Hakky54), [horizondave](https://discuss.opendistrocommunity.dev/u/horizondave), [horovits](https://discuss.opendistrocommunity.dev/u/horovits), [igorid70](https://discuss.opendistrocommunity.dev/u/igorid70), [janhoy](https://discuss.opendistrocommunity.dev/u/janhoy), [jkeirstead](https://discuss.opendistrocommunity.dev/u/jkeirstead), [jkowall](https://discuss.opendistrocommunity.dev/u/jkowall), [jkowall](https://github.com/jkowall), [justme](https://discuss.opendistrocommunity.dev/u/justme), [Katulus](https://discuss.opendistrocommunity.dev/u/Katulus), [kyleconroy](https://github.com/kyleconroy), [lornajane](https://discuss.opendistrocommunity.dev/u/lornajane), [Malini](https://discuss.opendistrocommunity.dev/u/Malini), [mattwelke](https://discuss.opendistrocommunity.dev/u/mattwelke), [mosajjal](https://discuss.opendistrocommunity.dev/u/mosajjal), [nickytd](https://discuss.opendistrocommunity.dev/u/nickytd), [Northern](https://discuss.opendistrocommunity.dev/u/Northern), [opensorcerer89](https://discuss.opendistrocommunity.dev/u/opensorcerer89), [oscark](https://discuss.opendistrocommunity.dev/u/oscark), [otisg](https://discuss.opendistrocommunity.dev/u/otisg), [ralph](https://discuss.opendistrocommunity.dev/u/ralph), [retzkek](https://discuss.opendistrocommunity.dev/u/retzkek), [rmuir](https://github.com/rmuir), [robcowart](https://discuss.opendistrocommunity.dev/u/robcowart), [santiagobassett](https://discuss.opendistrocommunity.dev/u/santiagobassett), [SergioFG](https://discuss.opendistrocommunity.dev/u/SergioFG), [shamil](https://discuss.opendistrocommunity.dev/u/shamil), [sharp-pixel](https://github.com/sharp-pixel), [sksamuel](https://discuss.opendistrocommunity.dev/u/sksamuel), [spapadop](https://discuss.opendistrocommunity.dev/u/spapadop), [sunilchadha](https://discuss.opendistrocommunity.dev/u/sunilchadha), [tardyp](https://discuss.opendistrocommunity.dev/u/tardyp), [Tom1](https://discuss.opendistrocommunity.dev/u/Tom1), [ttx](https://discuss.opendistrocommunity.dev/u/ttx), [tvc_apisani](https://discuss.opendistrocommunity.dev/u/tvc_apisani), [willyb](https://discuss.opendistrocommunity.dev/u/willyb)

この一覧に漏れている方がいたら、ご連絡ください。喜んで追加します。

## 今後の予定

GA リリースに向けて、バグのテストと不足している機能の洗い出しを一緒に進めましょう。1.0.0 の GA 版は 2021 年 7 月 12 日のリリースを目標にしています (公開している[ロードマップ](https://github.com/orgs/opensearch-project/projects/206)を参照してください)。最新の情報やお知らせは、[フォーラム](https://discuss.opendistrocommunity.dev/)、[GitHub](https://github.com/opensearch-project)、コミュニティの[ミーティング](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)、そして[ブログ](https://opensearch.org/blog/)で発信していきます。

それまでの間も、まだ参加していない方はぜひ OpenSearch の開発に加わってください。コミュニティがこれまでに取り組んできた内容を眺めたり、公開している[ロードマップ](https://github.com/orgs/opensearch-project/projects/206)を確認したりしたうえで、オープンな issue を見てみてください。すぐに issue を作成したりコントリビュートを始めたりしてもかまいません。詳細は[こちら](https://github.com/opensearch-project/OpenSearch/blob/1.x/CONTRIBUTING.md)を参照してください。
