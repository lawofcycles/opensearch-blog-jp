---
title: "[翻訳] OpenSearch Beta 1 をリリースしました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "release", "oss"]
publication_name: "opensearch"
published: true
published_at: 2021-05-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-beta-announcement/

OpenSearch Beta 1.0 (Elasticsearch 7.10.2 から派生) と OpenSearch Dashboards Beta 1.0 (Kibana 7.10.2 から派生) をリリースしました。今回のベータ版では、Open Distro for Elasticsearch のすべてのプラグインを OpenSearch で動作するように作り直しました。あわせて、これらのプラグインをインストール済みの状態で OpenSearch と OpenSearch Dashboards を実行できる [ダウンロード用の成果物 (Linux 向けの tar と Docker イメージ)](https://opensearch.org/downloads.html) をコミュニティに提供しています。このベータ版でリリースした主な機能は以下のとおりです。

- 高度なセキュリティ機能 (Advanced Security)
- SQL クエリ構文
- 異常検知 (Anomaly Detection)
- アラート (Alerting)
- Piped Processing Language

このほかの機能については [OpenSearch](https://github.com/opensearch-project/OpenSearch) と [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards) のリポジトリを参照してください。

今回のベータ版について、ぜひフィードバックをお寄せください。欲しい機能や見つけたバグがあれば教えてください。プルリクエストの送信、ドキュメントの執筆、Issue の作成 ([OpenSearch](https://github.com/opensearch-project/OpenSearch/issues) または [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues)) のほか、[ニュース](https://opensearch.org/blog/) を読むだけでもかまいません。このプロジェクトをインストールして実行してみたい場合は、Developer Guide ([OpenSearch](https://github.com/opensearch-project/OpenSearch/blob/main/DEVELOPER_GUIDE.md) と [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/DEVELOPER_GUIDE.md)) を参照してください。

## ベータ版で利用できるプラグインとコンポーネント

- [Anomaly Detection](https://github.com/opensearch-project/anomaly-detection)
- [Anomaly Detection Dashboards](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin)
- [Security Dashboards (FE)](https://github.com/opensearch-project/security-dashboards-plugin)
- [Security (BE)](https://github.com/opensearch-project/security)
- [Performance Analyzer](https://github.com/opensearch-project/performance-analyzer)
- [PerfTop](https://github.com/opensearch-project/perftop)
- [K-NN](https://github.com/opensearch-project/k-NN)
- [Job Scheduler](https://github.com/opensearch-project/job-scheduler)
- [Index Management](https://github.com/opensearch-project/index-management)
- [Index Management Dashboards](https://github.com/opensearch-project/index-management-dashboards-plugin)
- [Alerting](https://github.com/opensearch-project/alerting)
- [Alerting Dashboard](https://github.com/opensearch-project/alerting-dashboards-plugin)
- [SQL/PPL OpenSearch Plugin](https://github.com/opensearch-project/sql)
- [Query Workbench Dashboards Plugin](https://github.com/opensearch-project/sql)
- [SQL JDBC Driver](https://github.com/opensearch-project/sql)
- [SQL CLI Client](https://github.com/opensearch-project/sql)
- [SQL ODBC Driver](https://github.com/opensearch-project/sql)
- [Notebooks OpenSearch Plugin](https://github.com/opensearch-project/dashboards-notebooks)
- [Notebooks Dashboards Plugin](https://github.com/opensearch-project/dashboards-notebooks)
- [Reporting Dashboards Plugin](https://github.com/opensearch-project/dashboards-reports)
- [Reporting Opensearch Plugin](https://github.com/opensearch-project/dashboards-reports)
- [Trace Analytics Dashboards Plugin](https://github.com/opensearch-project/trace-analytics)
- [Gantt Charts - Dashboards Visualization plugin](https://github.com/opensearch-project/dashboards-visualizations)
- [Asynchronous Search](https://github.com/opensearch-project/asynchronous-search)
- [OpenSearch CLI](https://github.com/opensearch-project/opensearch-cli)
- [Common Utils](https://github.com/opensearch-project/common-utils)
- [Data Prepper](https://github.com/opensearch-project/data-prepper)

## 謝辞

すでにこのプロジェクトに貢献してくださっている皆さんに、特に感謝します。以下の方々から、このプロジェクトへのご支援をいただきました。

- [AmiStrn](https://github.com/AmiStrn)
- [Conan-Kudo](https://github.com/Conan-Kudo)
- [rmuir](https://github.com/rmuir)
- [sharp-pixel](https://github.com/sharp-pixel)
- [Hakky54](https://github.com/Hakky54)
- [kyleconroy](https://github.com/kyleconroy)
- [geekygirldawn](https://github.com/geekygirldawn)
- [jkowall](https://github.com/jkowall)
- [ace03uec](https://github.com/ace03uec)
- [denysvitali](https://github.com/denysvitali)
- [jkowall](https://github.com/jkowall)
- [galangel](https://github.com/galangel)
- [FreCap](https://github.com/FreCap)
- [anthonylouisbsb](https://github.com/anthonylouisbsb)
- [aadrien](https://discuss.opendistrocommunity.dev/u/aadrien)
- [accat](https://discuss.opendistrocommunity.dev/u/accat)
- [adkalavadia](https://discuss.opendistrocommunity.dev/u/adkalavadia)
- [alexz00](https://discuss.opendistrocommunity.dev/u/alexz00)
- [amitai](https://discuss.opendistrocommunity.dev/u/amitai)
- [aparo](https://discuss.opendistrocommunity.dev/u/aparo)
- [asfoorial](https://discuss.opendistrocommunity.dev/u/asfoorial)
- [BlackMetalz](https://discuss.opendistrocommunity.dev/u/BlackMetalz)
- [Bobpartb](https://discuss.opendistrocommunity.dev/u/Bobpartb)
- [bradlee](https://discuss.opendistrocommunity.dev/u/bradlee)
- [dawnfoster](https://discuss.opendistrocommunity.dev/u/dawnfoster)
- [dirkhh](https://discuss.opendistrocommunity.dev/u/dirkhh)
- [erhan](https://discuss.opendistrocommunity.dev/u/erhan)
- [fabide](https://discuss.opendistrocommunity.dev/u/fabide)
- [frotsch](https://discuss.opendistrocommunity.dev/u/frotsch)
- [GezimSejdiu](https://discuss.opendistrocommunity.dev/u/GezimSejdiu)
- [GoodMirek](https://discuss.opendistrocommunity.dev/u/GoodMirek)
- [hagayg](https://discuss.opendistrocommunity.dev/u/hagayg)
- [horizondave](https://discuss.opendistrocommunity.dev/u/horizondave)
- [horovits](https://discuss.opendistrocommunity.dev/u/horovits)
- [igorid70](https://discuss.opendistrocommunity.dev/u/igorid70)
- [janhoy](https://discuss.opendistrocommunity.dev/u/janhoy)
- [jkeirstead](https://discuss.opendistrocommunity.dev/u/jkeirstead)
- [jkowall](https://discuss.opendistrocommunity.dev/u/jkowall)
- [Katulus](https://discuss.opendistrocommunity.dev/u/Katulus)
- [lornajane](https://discuss.opendistrocommunity.dev/u/lornajane)
- [Malini](https://discuss.opendistrocommunity.dev/u/Malini)
- [mattwelke](https://discuss.opendistrocommunity.dev/u/mattwelke)
- [mosajjal](https://discuss.opendistrocommunity.dev/u/mosajjal)
- [nickytd](https://discuss.opendistrocommunity.dev/u/nickytd)
- [nknize](https://discuss.opendistrocommunity.dev/u/nknize)
- [Northern](https://discuss.opendistrocommunity.dev/u/Northern)
- [opensorcerer89](https://discuss.opendistrocommunity.dev/u/opensorcerer89)
- [otisg](https://discuss.opendistrocommunity.dev/u/otisg)
- [ralph](https://discuss.opendistrocommunity.dev/u/ralph)
- [retzkek](https://discuss.opendistrocommunity.dev/u/retzkek)
- [robcowart](https://discuss.opendistrocommunity.dev/u/robcowart)
- [santiagobassett](https://discuss.opendistrocommunity.dev/u/santiagobassett)
- [SergioFG](https://discuss.opendistrocommunity.dev/u/SergioFG)
- [shamil](https://discuss.opendistrocommunity.dev/u/shamil)
- [sksamuel](https://discuss.opendistrocommunity.dev/u/sksamuel)
- [spapadop](https://discuss.opendistrocommunity.dev/u/spapadop)
- [sunilchadha](https://discuss.opendistrocommunity.dev/u/sunilchadha)
- [tardyp](https://discuss.opendistrocommunity.dev/u/tardyp)
- [Tom1](https://discuss.opendistrocommunity.dev/u/Tom1)
- [ttx](https://discuss.opendistrocommunity.dev/u/ttx)
- [tvc_apisani](https://discuss.opendistrocommunity.dev/u/tvc_apisani)
- [willyb](https://discuss.opendistrocommunity.dev/u/willyb)

## 参加するには

一番の助けになるのは、プロジェクトに参加していただくことです。まずは OpenSearch と OpenSearch Dashboards をインストールして ([OpenSearch](https://github.com/opensearch-project/OpenSearch/blob/main/DEVELOPER_GUIDE.md)、[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/DEVELOPER_GUIDE.md))、実際に触ってみてください。これまでの取り組みをひととおり眺めてから、未解決の Issue を見てみるのもよいですし、すぐに Issue を作成したりコントリビュートを始めたりしてもかまいません。詳しくは [こちら](https://github.com/opensearch-project/OpenSearch/blob/main/CONTRIBUTING.md) を参照してください。

**迷ったら Issue を作成する**

ほとんどの種類のコントリビューションでは、最初に Issue を作成します ([OpenSearch](https://github.com/opensearch-project/OpenSearch/issues)、[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues))。解決策がすでにわかっていると思う場合でも、解決しようとしている問題を説明として書き出しておくと、プルリクエストをレビューする人全員が背景を把握できます。スペルミスの修正のような本当にささいな変更であれば、この手順は省略してかまいません。ただし、見出しのとおり、迷ったら Issue を作成してください。

**「help wanted」タグの付いた Issue を探す**

すぐにでも参加したい方のために、取り組んでもらえると特に助かる Issue にいくつか [「Help Wanted」](https://github.com/opensearch-project/OpenSearch/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) タグを付けています。

**質問やフィードバックがある場合**

[Issue](https://github.com/opensearch-project/OpenSearch/issues) を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/) に投稿してお知らせください。また、隔週で [コミュニティミーティング](https://www.meetup.com/OpenSearch/) を開催しています。コミュニティミーティングでは、毎回進捗を報告し、質疑応答の時間も設けています。次回のコミュニティミーティングは [2021 年 5 月 18 日 9:00 AM (PDT)](https://opensearch.org/events/2021-may-late/) に開催します。
