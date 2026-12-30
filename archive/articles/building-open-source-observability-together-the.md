---
title: "[翻訳] オープンソースのオブザーバビリティをともに築く: OpenSearch Observability TAG が 1 周年"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "opentelemetry", "prometheus", "community"]
publication_name: "opensearch"
published: true
published_at: 2026-08-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/building-open-source-observability-together-the-opensearch-observability-tag-turns-one/

**TL;DR:** OpenSearch Observability TAG は発足からの 1 年間で、10 を超える組織のコントリビューターを集めました。コミュニティでレビューした RFC と毎月の公開ミーティングをもとに、OTLP ネイティブの取り込み、Prometheus メトリクスのサポート (OpenSearch 3.5 で提供)、OpenSearch Observability Stack、AI エージェントのオブザーバビリティ、Dashboards-as-Code を進めてきました。

1 年前、OpenSearch は [OpenSearch Observability Technical Advisory Group (TAG)](https://opensearch.org/blog/announcing-opensearch-observability-tag-shaping-open-source-observability-together/) を立ち上げました。TAG はコミュニティ主導のグループで、OpenSearch エコシステムにおけるオブザーバビリティの戦略的な方向性と技術的な指針を示します。2025 年 9 月 2 日の初回ミーティングには AWS、SAP、Apple、Hilti の参加者が集まり、オープンソースのオブザーバビリティの将来をともに形づくる取り組みが始まりました。

TAG の 1 周年にあたり、本記事ではこの 1 年でグループが成し遂げたこと、それをコミュニティがどう実現したか、そして 2 年目にどうすれば参加できるかを紹介します。

## Observability TAG とは

Observability TAG は [Technical Steering Committee](https://github.com/opensearch-project/technical-steering) のもとに設立されました。オブザーバビリティのさまざまな分野の専門家が集まり、以下に取り組んでいます。

- OpenSearch を使ったオブザーバビリティアプリケーションに技術的な指針を示します。対象はログ、メトリクス、トレース、プロファイル、取り込みパイプライン、可視化、アラート、異常検知です
- OpenSearch を業界標準や、OpenTelemetry、Prometheus、Perses などの外部プロジェクトと整合させます
- ベストプラクティスを確立し、コミュニティの成長を後押しします

TAG は毎月ミーティングを開いており、どのミーティングも一般に公開しています。ミーティングでは RFC のレビュー、コミュニティからの提案の議論、OpenSearch Technical Steering Committee (TSC) への提言を行います。

## この 1 年の主な成果

TAG はこれまでに 10 回のミーティングで RFC をレビューし、アーキテクチャの意思決定を導いてきました。参加組織は AWS、Uber、SAP、Apple、CERN、Hilti、NetApp、Red Hat、Logz.io、Paessler、IIFON と幅広く、それぞれの視点を持ち寄っています。以下に主なテーマと成果を紹介します。

### コミュニティをまたいだ連携

TAG は外部のコミュニティとの橋渡し役を担ってきました。

- **Perses (CNCF)**: 2025 年 11 月に Perses プロジェクトの創設者が発表を行い、これをきっかけに [OpenSearch プラグイン](https://github.com/perses/plugins/pull/641)による連携とダッシュボードコンポーネントの再利用の検討が始まりました。その後は SAP が Perses との連携を推進しています。
- **Kubernetes Event-Driven Autoscaling (KEDA)**: SAP が [KEDA 向けの OpenSearch scaler](https://keda.sh/docs/2.20/scalers/opensearch/) をコントリビュートし、2026 年 6 月の TAG ミーティングでレビューしました。
- **CNCF Observability TAG**: TAG は CNCF のより広いオブザーバビリティのガイドラインに足並みをそろえ、コミュニティ間で知見を共有しました。
- **OpenTelemetry Demo SIG**: TAG メンバーは、OpenTelemetry Collector Contrib の OpenSearch exporter と、OpenSearch をログの保存先として使う OpenTelemetry Demo に積極的にコントリビュートしています。[OpenSearch Observability Stack](https://opensearch.org/platform/observability-stack/) はこの Demo をもとに、オブザーバビリティの一連の体験を最初から最後まで示しています。

### OpenTelemetry と標準への準拠

OpenTelemetry はすべての TAG ミーティングで一貫したテーマでした。最初のミーティングではネイティブの OTLP 取り込み経路と [OpenTelemetry Collector OpenSearch Exporter](https://github.com/open-telemetry/opentelemetry-collector-contrib/issues/48585) を議論し、その後も OTel のセマンティック規約への準拠に取り組んでいます。TAG は一貫して標準を優先するアプローチを支持してきました。

SAP の Karsten Schnitter は OpenSearchCon Europe 2026 で [OpenSearch に直接取り込むための OTLP プラグインを発表しました](https://www.youtube.com/watch?v=be9j3dLNZZM)。TAG メンバーはメンターを買って出て、RFC にアーキテクチャ面のフィードバックを返しました。Karsten の概念実証である [OpenSearch OTLP receiver プラグイン](https://github.com/SAP/opensearch-otlp-receiver)は、現在フィードバックを受け付けています。

### ネイティブのメトリクスと Prometheus 連携

特に大きな影響を与えた議論の 1 つが 2025 年 10 月にありました。Uber が、OpenSearch にネイティブの時系列機能を組み込むための [メトリクス時系列分析バックエンドの RFC](https://github.com/opensearch-project/OpenSearch/issues/19461) を発表したのです。TAG はアーキテクチャ、クエリ性能、Prometheus との互換性についてフィードバックを返しました。

並行して、TAG は新しい Discover Metrics の機能をレビューし、方向性を示しました。OpenSearch Dashboards における [探索機能](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/11683)、[時系列分析とモニタリング](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/11439)、複数クエリのサポート、ラベルによるフィルタリング、PromQL 連携にフィードバックを返しています。この取り組みの結果、[OpenSearch 3.5](https://opensearch.org/blog/opensearch-3-5-is-live/) で Prometheus メトリクスのサポートが提供され、その後まもなく Prometheus のアラートと AlertManager 連携も続きました。

### OpenSearch Observability Stack

中心となる成果が [OpenSearch Observability Stack](https://opensearch.org/platform/observability-stack/) です。これはオープンソースで、そのまま本番環境で使えるオブザーバビリティプラットフォーム一式です。導入のハードルを下げるためのコミュニティの取り組みとして始まり、OpenTelemetry、OpenSearch、Prometheus を基盤とする統合されたスタックに発展しました。専用サイト [observability.opensearch.org](http://observability.opensearch.org) もあります。当初は「ATLAS」(Agents, Tracking, Logging, Analytics Stack) という名前でインキュベートされ、2026 年 1 月の TAG ミーティングでレビューしました。

[Observability Stack](https://github.com/opensearch-project/observability-stack) は、1 コマンドでのデプロイ、サービスマップ付きの APM、分散トレーシング、PPL によるログ分析、メトリクスダッシュボード、アラート、AI エージェントのオブザーバビリティを提供します。特定ベンダーへのロックインはありません。

### AI とエージェントのオブザーバビリティ

AI エージェントが重要なワークロードになりつつあったため、TAG は早い段階からこの分野を優先しました。2025 年 11 月から、TAG は [OpenSearch Dashboards 向けの AI Assistant Framework](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/10585) をレビューし、エージェントのトレーシングのアーキテクチャを議論し、[OpenTelemetry GenAI のセマンティック規約](https://github.com/open-telemetry/community/blob/main/projects/gen-ai.md)に準拠するための指針を示しました。

その後のミーティングでは、エージェント型オブザーバビリティの RFC をレビューし、Observability Stack への MCP サーバー連携を議論し、ログ分析とトレース調査のためのエージェントスキルの設計に関わりました。現在 OpenSearch は [Agent Health](https://github.com/opensearch-project/agent-health) により、AI エージェントのオブザーバビリティを標準機能として提供しています。実行グラフの可視化、トークン使用量の追跡、ツール呼び出しのトレース、LLM の評価フレームワークを利用できます。

### Dashboards-as-Code と可視化

TAG は [Dashboards-as-Code の RFC](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/11566) をレビューしました。これにより、ダッシュボードの設定を YAML で記述し、GitOps で管理できるようになります。また [Dashboard Variables](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/11550) の提案にも関わり、シグナルをまたいだフィルタリング、PromQL と PPL のサポート、変数とフィルターの関係についてフィードバックを返しました。

### 運営面の改善

2026 年 2 月、TAG は Issue とアクションアイテムを管理する GitHub のプロジェクトボードを作成し、毎回のミーティングでトリアージを行う運用を始めました。また [2026 年の OpenSearch ロードマップ](https://opensearch.org/blog/the-2026-opensearch-roadmap-four-pillars-for-ai-native-innovation/)にオブザーバビリティの優先事項を提出しました。

## コミュニティ

TAG が成果を上げられるのは、さまざまな視点を持つ人が集まっているからです。この 1 年で、多様な組織や経歴の参加者が加わりました。

**TAG メンバー:**

- Orcun Berkem, Principal Engineer Observability, AWS Open Source Observability
- Michael Froh, Software Engineer, Apple
- Yupeng Fu, Senior Principal Engineer, AI Search, Apple
- Shenoy Pratik Gurudatt, Software Dev Engineer, AWS OpenSearch
- Dotan Horovits, Senior Developer Advocate, AWS Open Source and OpenSearch Observability TAG Lead
- Jonah Kowall, Senior Vice President of Software and Design, Spacelift
- Karsten Schnitter, Senior Software Engineer and Development Expert, SAP BEI
- Mikhail Stepura, Senior Software Engineering Manager for OpenSearch, Apple
- Dr. Jürgen Walter, Engineering Manager, SAP
- Shuyi Zhang, Software Engineering Manager, Uber
- Anirudha (Ani) Jadhav, Senior Manager Software Development, AWS OpenSearch

このほか、Apple、SAP、CERN、Hilti、NetApp Instaclustr、Red Hat、Logz.io、IIFON、Perses プロジェクトから **定期的な参加者とコントリビューター** が加わっています。ミーティングに出席して質問し、議論を形づくっている個人のコントリビューターも大勢います。

今年、TAG は初めて、活動中のコントリビューターを TAG メンバーに迎えました。Anirudha (Ani) Jadhav です。誰でもコミュニティとともに成長し、影響力を広げていくことができます。

ミーティングに参加し、RFC をレビューし、Issue を作成し、コードをコントリビュートしてくださったすべての方に感謝します。この TAG はコミュニティ全体のものです。

## 参加するには

Observability TAG には誰でも参加できます。参加やコントリビュートに正式なメンバーシップは必要ありません。始め方は以下のとおりです。

- **Slack で会話に参加する**: [OpenSearch Slack](https://opensearch.org/slack.html) の #observability チャンネルに参加してください
- **ミーティングに出席する**: TAG ミーティングは公開で、毎月開催しています。スケジュールとミーティングのリンクは [TAG のページ](https://github.com/opensearch-project/technical-steering/tree/main/technical-advisory-groups/observability-tag) を参照してください
- **憲章を読む**: TAG の範囲と目標は [ガバナンス憲章](https://github.com/opensearch-project/technical-steering/blob/main/technical-advisory-groups/observability-tag/charter.md) にまとめています
- **RFC に参加する**: GitHub で未解決の Issue を見て、提案にフィードバックを残してください

## 今後の予定

オブザーバビリティの分野は今も速いペースで変化しています。2 年目に TAG が注力する分野は以下のとおりです。

- AI とエージェントのオブザーバビリティの発展
- Prometheus とメトリクスのエコシステムとのより深い連携
- クラウドネイティブのプロジェクトや、より広いエコシステムとの連携
- OpenTelemetry のセマンティック規約へのさらなる準拠
- オブザーバビリティ環境の構築における使いやすさとドキュメントの改善
- データ変換と取り込みパイプラインの強化

オープンソースのオブザーバビリティは、コミュニティが集まってオープンに開発することで発展します。OpenSearch Observability TAG は 1 年目に多くを成し遂げましたが、これはまだ始まりにすぎません。

[TAG に参加して](https://github.com/opensearch-project/technical-steering/tree/main/technical-advisory-groups/observability-tag)、オープンソースのオブザーバビリティの将来をともに形づくりましょう。
