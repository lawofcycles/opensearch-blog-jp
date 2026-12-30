---
title: "[翻訳] OpenSearch Reporting 入門"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "reporting", "dashboards"]
publication_name: "opensearch"
published: true
published_at: 2021-06-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/feature-highlight-reporting/

OpenSearch の [Reporting](https://github.com/opensearch-project/dashboards-reports) 機能を使うと、ダッシュボード、ビジュアライゼーション、Discover パネルからレポートを生成し、PDF、PNG、CSV の各形式で書き出して手軽に共有できます。本記事では、Reporting 機能の使い方と実装の仕組みを紹介し、オープンソースコミュニティからの多くのコントリビューションによってこの機能がどう作られてきたかを説明します。最後に、今後の改善予定を紹介します。

**OpenSearch の Reporting とは何か** Reporting は、データを整理して体裁の整ったサマリーにまとめる機能です。レポートを見やすくするために、チャートやグラフにも対応しています。レポートは大きく 2 種類に分かれます。1 つは PDF や PNG のビジュアルレポート、もう 1 つは CSV のデータレポートです。

**レポートの生成方法** レポートは OpenSearch Dashboards から手動で生成できるほか、スケジュールによるトリガーや、アラートや API 呼び出しといったシステムからのトリガーでも生成できます。

**OpenSearch の Reporting 機能の構成** Reporting 機能は 2 つのプラグインで構成されています。1 つは [OpenSearch Dashboards プラグイン](https://github.com/opensearch-project/dashboards-reports/tree/1.x/dashboards-reports) で、[ユーザーが操作する画面](https://github.com/opensearch-project/dashboards-reports/blob/main/docs/dashboards-reports/ux/OpenSearch-Dashboards-Reporting-UX-documentation.md) の大部分を担います。もう 1 つは [OpenSearch プラグイン](https://github.com/opensearch-project/dashboards-reports/tree/1.x/reports-scheduler) で、スケジュール機能を提供し、OpenSearch Security のポリシーによってユーザーデータへのアクセスを保護します。Reporting の最初の RFC (Request for Comments) は [こちら](https://github.com/opensearch-project/dashboards-reports/blob/main/docs/dashboards-reports/dev/OpenSearch-Dashboards-Reporting-Design-Proposal.md) で参照できます。

![](/images/feature-highlight-reporting/6c9cd3b4f644.png)

## クイックスタートガイド

### インストール

Reporting は OpenSearch と OpenSearch Dashboards のダウンロードパッケージに同梱されています。インストール手順は [opensearch.org/downloads](https://opensearch.org/downloads.html) を参照してください。

### レポートの作成方法

**ビジュアルレポート** は、ビジュアライゼーションまたはダッシュボードの画面から作成します。

![](https://opensearch.org/wp-content/uploads/2024/12/visual-reports-1.gif)

**CSV レポート** は Discover タブから作成します。

![](https://opensearch.org/wp-content/uploads/2024/12/csv-reports-1.gif)

**スケジュールレポート** は、OpenSearch Plugins の下にある Reporting の画面で設定します。

![](https://opensearch.org/wp-content/uploads/2024/12/create-report-definition-1.gif)

## 内部の仕組み

Reporting 機能は、headless-chromium を必要最小限の構成でビルドした [カスタムビルド](https://github.com/opensearch-project/dashboards-reports/tree/1.x/dashboards-reports/rendering-engine/headless-chrome) を使っています。Chromium はビジュアルレポートを生成するレンダリングエンジンとして動作します。以下に、Reporting の各操作の処理の流れを示します。

**レポート定義の作成**: ユーザーが OpenSearch Dashboards でレポートを定義すると、Reporting の Dashboards プラグインがその定義を OpenSearch のインデックスに保存します。

**レポートのダウンロード**: ユーザーがレポートをダウンロードすると、OpenSearch Dashboards の Reporting プラグインが OpenSearch からデータを取得します。データを取得した後にレポートが生成され、ユーザーのブラウザにダウンロードされます。

**レポートジョブの実行**: スケジュールレポートの実行が始まると、まず OpenSearch からデータを取得し、次に OpenSearch Dashboards の Reporting プラグインがレポートを生成します。生成したレポートは、レポートのポリシーで設定した送信先に送られます。その後、ジョブのステータスが更新され、OpenSearch に保存されます。

![](/images/feature-highlight-reporting/7513f9ea612e.png)

## コミュニティからのコントリビューション

Reporting は、コミュニティの多くのコントリビューターによって作られました (主な PR を以下に挙げます)。私たちのチームは、コミュニティミーティングで [Reports RFC](https://github.com/opendistro-for-elasticsearch/kibana-reports/blob/dev/kibana-reports/docs/dev/Kibana-Reporting-Design-Proposal.md) を使って Reporting の最初のコントリビューションを紹介し、初期の設計と要件、機能開発の大まかな計画を説明しました。ミーティングの後、参加者の何人かがコントリビュートしたいと申し出てくれて、CSV 機能の構築を手伝ってくれました。最初のリリース以降も、プロジェクトの改善やカスタマイズのためのコントリビューションが数多く寄せられています (以下を参照してください)。Reporting 機能の構築に協力してくれたすべてのコントリビューターに感謝します。

- [CSV APIs endpoints for data reports. #50](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/50)
- [Improve quality of rendered PDFs #354](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/354)
- [passing default proxy-authentication headers #329](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/329)
- [Ignore custom commented areas. #314](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/314)
- [Add dynamic wait to allow page content to render #331](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/331)
- [Use commonlyUsedRanges from Settings instead of a constant value #352](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/352)
- [Add i18n translation support #362](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/362)
- [Improve sanity tests #361](https://github.com/opendistro-for-elasticsearch/kibana-reports/pull/361)

ほかにも多数あります。

コントリビュートに興味がある方は、[GitHub issues](https://github.com/opensearch-project/dashboards-reports/issues) または [コミュニティフォーラム](https://discuss.opendistrocommunity.dev/) で連絡してください。正式なコントリビューションガイドラインは [こちら](https://github.com/opensearch-project/dashboards-reports/blob/main/CONTRIBUTING.md) にまとめています。

## 今後の予定

- Alerting、Notebooks などのプラグインと連携できるようにする
- [Notifications プラグイン](https://github.com/opensearch-project/notifications) を通じて、Slack、Chime、Webhook、PagerDuty などの送信先に対応する
- Java ベースのレンダリングエンジンに対応し、headless-chromium への必須の依存をなくす
- プログラムからレポートを生成するための API を提供する
