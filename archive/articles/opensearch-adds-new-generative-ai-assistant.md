---
title: "[翻訳] OpenSearch に生成 AI アシスタントのツールキットが加わりました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "generativeai", "llm", "machinelearning", "ppl"]
publication_name: "opensearch"
published: true
published_at: 2023-11-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-adds-new-generative-ai-assistant-toolkit/

OpenSearch は、検索や分析のソリューションを構築する開発者に広く使われています。コミュニティで特に関心が高いテーマの 1 つが、人工知能 (AI) や機械学習 (ML) のような大きな変化をもたらす技術を使って、検索・分析アプリケーションをどう改善するかです。OpenSearch は当初から、k-NN のようなベクトルデータベースの機能をサポートしてきました。この 1 年間も、会話型検索やニューラル検索、[ML Commons](https://opensearch.org/docs/latest/ml-commons-plugin/index/) による ML モデルの拡張など、AI/ML の新機能を OpenSearch に追加してきました。こうした機能がそろったことで、生成 AI を OpenSearch に取り込むという次の段階に進めるようになりました。

生成 AI は、ユーザーがデータを扱い、そこから知見を得る方法を変えつつあります。このたび OpenSearch は、OpenSearch Assistant をリリースしました。OpenSearch Assistant は、OpenSearch の開発者が生成 AI を使った機能を構築するためのツールキットで、柔軟にカスタマイズできるツール群を提供します。自然言語処理と文脈を理解する機能を組み込んでいるので、開発者は大規模言語モデル (LLM) を使って、賢く対話的で独自性のあるユーザー体験を作れます。ユーザーはその体験を通じて、複雑なデータセットから実際の行動につながる知見を得られます。これは OpenSearch Project にとって、生成 AI への取り組みの始まりです。私たちは今後も OpenSearch で AI と ML の機能を開発し続け、コミュニティが生成 AI の機能を活用できるよう支援していきます。

OpenSearch Assistant で何ができるかを試し、検索や分析の課題を解決するためにどう使えるかを考えてみてください。以下の動画では、OpenSearch Assistant を使って構築した機能の例を紹介しています。

https://www.youtube.com/watch?v=9r0RyB_oHKk

## どのように動作するのか

OpenSearch Assistant ツールキットは、開発者が OpenSearch Dashboards の中に AI アシスタントを作るための、いくつかの主要な構成要素からなります。1 つ目は、アシスタントが実行するさまざまなタスクを定義して自動化する *スキル* です。2 つ目は、OpenSearch がアシスタントを LLM やファインチューニング済みのモデルに接続するための *ML フレームワーク* です。3 つ目は、会話形式の対話機能を構築するための *UI コンポーネント* です。

スキルは、アシスタントがユーザーのために実行する小さなタスクです。たとえばユーザーが「すべてのインデックスを表示して」と入力した場合、クラスタ内のインデックスを一覧表示するスキルが 1 つ使われます。「最も大きいインデックスで発生中のアラートを表示して」のような複雑な質問には、複数のスキルを組み合わせて答えます。この場合、まず 1 つ目のスキルがインデックスを一覧表示して、最も大きいインデックスを特定します。次に別のスキルが、そのインデックスのアラートモニターを一覧表示して、該当するアラートを見つけます。このように、2 つのスキルを組み合わせて 1 つの質問に答えます。

ツールキットには、基本的なスキルが多数含まれています。たとえば、すべてのインデックスを一覧表示する *CAT indices* や、ユーザーが自然言語で入力したプロンプトを PPL クエリに変換する *Piped Processing Language (PPL) クエリ生成* などです。PPL は、パイプ (`|`) 構文を使って OpenSearch のデータを探索、検索、クエリできるクエリ言語です。これらのスキルは、[LangChain](https://github.com/opensearch-project/dashboards-assistant/tree/feature/langchain)、[Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/tree/feature/2.11/os-assistant)、[クエリアシスタント](https://github.com/opensearch-project/dashboards-observability/tree/feature/explorer-query-assistant) の各コードリポジトリで公開しています。現在のスキルは LangChain を使っていますが、OpenSearch のどの機能からも手軽に呼び出せるコア ML スキルを取り込む作業も進めています。今後の計画を詳しく知りたい方や、OpenSearch Assistant のスキルの開発に参加したい方は、[こちらの RFC](https://github.com/opensearch-project/dashboards-assistant/issues/18) を確認してコメントしてください。

アシスタントの土台となる ML フレームワークは、コードを書かずに設定できるコネクタを使って、AI モデルを OpenSearch Assistant に統合します。これにより AI 技術とのやり取りが単純になり、誰でも扱いやすくなります。

開発者が価値のあるユーザー体験を作れるよう、ツールキットには OpenSearch Dashboards 用の UI コンポーネントもいくつか含まれています。チャットでの対話パターン、機能との連携、会話型の検索バーなどです。

## クエリアシスタントのデモで実際の動作を確認する

自然言語で会話しながら、データから答えを得られる場面を想像してみてください。新しいクエリアシスタントのデモを使うと、OpenSearch のログを手軽にクエリできます。このデモは、自然言語のプロンプトを使ってユーザーの操作を自動化し、簡単にすることを目的としています。アシスタントは、ユーザーのプロンプトを指定したデータに対する PPL クエリに自動で変換し、その結果を簡潔な回答に要約します。このアシスタントは、先ほど説明した 3 つの構成要素 (スキル、ML フレームワーク、UI コンポーネント) を組み合わせて作っています。高度な技術的知識がなくても使えるので、どのスキルレベルのユーザーでもオブザーバビリティデータから知見を得られます。ここからは、ツールキットから選んだスキルを使って、このデモをどのように構築したかを説明します。

まず、いくつかの基本的なスキルを使ってワークフローを組み立てました。その 1 つが「PPL Query Generation」スキルで、自然言語の質問を PPL クエリに変換します。たとえば「ログにエラーはある?」と尋ねると、このスキルはそれを `source=opensearch_dashboards_sample_data_logs | where QUERY_STRING(['response'], '4* OR 5*')` という PPL クエリに変換します。このクエリは、ログの中から 4xx と 5xx の HTTP レスポンスコードを探します。さらに「Summarization」スキルを使って、クエリ結果をすぐに把握できる簡潔な要約にしました。エラーが発生した場合は「Suggestion」スキルが自動で呼び出され、問題を説明するだけでなく、代わりに試せる質問も提案します。

次に、クエリ結果から要約を生成するために、これらのスキルを LLM に接続しました。ツールキットには、[Anthropic Claude Instant モデル](https://www.anthropic.com/index/releasing-claude-instant-1-2) 向けに調整したプロンプトとコネクタが付属しています。この例では Anthropic Claude Instant モデルと統合していますが、[ML フレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/extensibility/index/) を使えば、ほかの多くの LLM や、ユースケースに合わせてファインチューニングしたモデルとも統合できます。

最後に、直感的に操作できる対話型のユーザー体験を OpenSearch Dashboards 上に用意する必要がありました。これは、提供されている検索バーの UI コンポーネントをログエクスプローラーの画面に組み込むだけで済みました。以下の図に、これらの構成要素をどう組み合わせて使っているかをアーキテクチャの観点から示します。

:::message
訳注: 原文にはこの図が掲載されていません。
:::

この例は、OpenSearch Assistant ツールキットで構築できるさまざまなソリューションの 1 つにすぎません。[OpenSearch Playground](https://playground.opensearch.org/) にログインして質問するだけで試せます。コードはすべて GitHub の [LangChain](https://github.com/opensearch-project/dashboards-assistant/tree/feature/langchain)、[Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/tree/feature/2.11/os-assistant)、[クエリアシスタント](https://github.com/opensearch-project/dashboards-observability/tree/feature/explorer-query-assistant) の各リポジトリで公開しています。Docker イメージも用意しているので、[こちらの手順](https://github.com/opensearch-project/dashboards-assistant/blob/main/GETTING_STARTED_GUIDE.md) で自分のデータを使ってこのデモを立ち上げられます。また、OpenSearch Assistant ツールキットで開発者がどのような AI 機能を構築できるかを示すデモ動画も作成しました。

https://www.youtube.com/watch?v=VTiJtGI2Sr4

## OpenSearch Assistant の今後の予定

OpenSearch Assistant の取り組みはまだ始まったばかりです。生成 AI を使ったアプリケーションを構築するうえで OpenSearch を使いやすいソリューションにするために、コミュニティの皆さんと一緒に取り組んでいきたいと考えています。次のステップとして、このツールキットをより柔軟にカスタマイズできるようにし、用途に合わせてブランドを変更できるようにする予定です。開発への参加に興味がある方や詳しい情報が必要な方は、[こちらの RFC](https://github.com/opensearch-project/dashboards-assistant/issues/18) を参照してください。フィードバックは、[OpenSearch フォーラムのこちらのスレッド](https://forum.opensearch.org/t/feedback-opensearch-assistant/16741) か、OpenSearch Slack の [#assistant-feedback](https://opensearch.slack.com/channels/assistant-feedback) チャンネルにお寄せください。
