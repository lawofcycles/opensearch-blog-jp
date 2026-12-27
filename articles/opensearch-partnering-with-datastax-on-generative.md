---
title: "[翻訳] OpenSearch と DataStax が生成 AI 分野での提携を発表"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "datastax", "genai", "rag", "vectorsearch"]
publication_name: "opensearch"
published: true
published_at: 2024-06-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-partnering-with-datastax-on-generative-ai/

DataStax と OpenSearch Project は、生成 AI の開発者を支援するための一連の連携の取り組みを発表します。検索拡張生成 (Retrieval-Augmented Generation、RAG) は、生成 AI の主要な設計パターンの 1 つです。RAG アプリケーションはさまざまなソースからコンテキストを集め、それを大規模言語モデル (LLM) に渡して処理させることで、的確で関連性の高い応答を返します。こうしたアプリケーションを提供するには、データの取得機能と保存機能を組み合わせる必要があります。私たち OpenSearch と DataStax は、生成 AI 開発者の幅広いニーズに応えるため、協力して取り組んでいきます。

生成 AI 分野の急速な成長を支えるには、開発者が使えるツールを改良し続ける必要があります。こうしたツールはさまざまな企業データにアクセスする必要があり、私たちは必要とされる一般的な形式であればどの形式でもそのアクセスを提供したいと考えています。RAG や生成 AI を使ったナレッジアプリケーションを本番環境に持っていくには、できる限り柔軟な方法でデータを取得できることが欠かせません。

Amazon は、ユーザーが自由に使用、変更、拡張できるオープンソースの検索エンジンが今後も存続するよう、OpenSearch Project を支援しています。OpenSearch コミュニティには AWS 以外にも多くのコントリビューター、メンテナー、パートナーが活発に参加しています。生成 AI に関して言えば、OpenSearch には次のような利点があります。

- **使いやすさ**: OpenSearch はインデックス作成と検索の機能を簡単に使えるように提供しており、テキスト分析、トークン化、関連性スコアリングの機能を標準で備えています。
- **テキスト検索への最適化**: OpenSearch では、キーワードクエリに基づいてドキュメントを検索し、ランク付けすることが簡単にできます。
- **汎用性**: OpenSearch は多種多様なデータ型と形式を扱えます。
- **AI/ML との統合**: OpenSearch は、ベクトル埋め込みを使ったセマンティック検索、マルチモーダル検索、スコア正規化を伴うハイブリッド検索、スパースベクトル検索をサポートしています。

DataStax は、[Langflow](https://langflow.org/)、[Apache Cassandra](https://cassandra.apache.org/_/index.html)、[JVector](https://github.com/jbellis/jvector) をはじめとするさまざまなオープンソースプロジェクトの主要なコントリビューターです。JVector は DiskANN によるベクトル検索と、ColBERT のような高度な生成 AI 向け手法を提供します。生成 AI 開発者がこのデータベースとベクトル検索の組み合わせを求めるのは、次の機能が得られるためです。

- **コンテキストの組み立て**: Langflow は、エコシステムのコンポーネントを探し、生成 AI アプリケーションの裏側で動くワークフローを組み立てるための UI を提供します。
- **類似度検索**: JVector は高性能なベクトル類似度検索を提供し、低レイテンシーと高い関連性が求められる埋め込みベースのクエリを処理できます。
- **スケーラビリティ**: Cassandra は、構造化データと半構造化データをスケーラブルに永続化します。

これらの技術を組み合わせると、セマンティック検索とキーワード検索に加えて、ハイブリッドクエリの処理も行えるようになります。コンテキストは次のクエリで組み立てます。

- キーワードクエリは OpenSearch に送られ、関連するドキュメントを取得します。
- セマンティッククエリは JVector と Cassandra を使い、ベクトルの類似度に基づいて最も関連性の高いデータを見つけます。
- データベースクエリは、既に把握しているパーソナライズ情報、プロファイル情報、トランザクションデータを提供します。

## 今後の予定

DataStax は OpenSearch 向けの JVector 連携を保守します。また、セルフマネージド型のプラットフォームである HCDP (Hyper Converged Data Platform) の一部として OpenSearch を提供し、クラウドサービスである Astra でも OpenSearch との連携を提供します。

企業は長年にわたって検索基盤に投資してきました。OpenSearch を取り込むことで、DataStax は多くの企業が既に使い慣れたアプリケーションを使って、できる限り柔軟な情報検索を開発者に提供できます。OpenSearch のキーワード検索と、Astra や HCDP 上の JVector による密ベクトル検索を組み合わせると、複数の多様なドキュメントやテキストをまたいで推論できるようになります。これにより、OpenSearch は単一ドキュメントを対象にした質問応答と、オープンドメインの質問応答の間にある隔たりを埋めます。

生成 AI では関連性が非常に重要です。今回の提携を通じて、企業が保有するデータ資産を RAG や生成 AI のワークフローのコンテキストとして使えるようにし、できる限り多くのデータをコンテキストに提供できるようにしていきます。詳細については、[HCDP の発表](https://www.datastax.com/fr/blog/introducing-vector-search-for-self-managed-modern-architecture)を参照してください。
