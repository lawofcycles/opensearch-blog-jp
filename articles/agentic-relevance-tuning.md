---
title: "[翻訳] Agentic Relevance Tuning: 検索エンジニアの仕事を LLM エージェントに任せる"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "ai", "llm", "agent"]
publication_name: "opensearch"
published: true
published_at: 2026-07-31
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/agentic-relevance-tuning/

:::message
**TL;DR:** OpenSearchCon Europe 2026 で、Bobby Mohammed 氏 (AWS) と Daniel Wrigley 氏 (OpenSource Connections) が Agentic Relevance Tuning (ART) を紹介しました。ART は、役割ごとに特化した LLM エージェントを使って、OpenSearch の検索の関連性 (relevance) を改善するサイクル全体を自動化するフレームワークです。ART はユーザー行動データを継続的に監視し、チューニングの仮説を立て、オフライン評価で修正案を検証します。これにより、検索の問題点を見つける段階から、ランキングの改善を安全にデプロイする段階までを 1 つの仕組みでつなぎます。人が管理するガードレールの範囲内で動作するので、関連性の最適化は、専門人材を確保して手作業で進める難しい課題から、インフラとして自動化できる機能に変わります。
:::

https://www.youtube.com/watch?v=HLOD_lHmn-4

*AWS の Bobby Mohammed 氏と OpenSource Connections の Daniel Wrigley 氏による OpenSearchCon Europe 2026 の講演をもとにした記事です。| [セッションの全編を見る →](https://www.youtube.com/watch?v=HLOD_lHmn-4&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)*

検索の関連性チューニングには終わりがありません。あるクエリの種類で結果を直すと、別のところで品質が下がります。ランキングの改善をリリースしても、3 週間後にはスコアリングのロジックが想定していなかった種類のコンテンツが入ってきます。問題を検出し、分析し、仮説を立て、テストし、デプロイするというサイクルは延々と続きます。このサイクルを回すには、Lucene のスコアリングの内部動作と [OpenSearch のクエリ DSL (domain-specific language)](https://docs.opensearch.org/latest/query-dsl/) を理解し、オンラインでの挙動を実際に予測できるオフライン評価を設計できる人材が必要です。

本番環境で検索を運用している組織の多くには、そうした人材がいません。いたとしても、もっと面白い仕事に充てられるはずの時間を、この作業を手で進めることに使っています。OpenSearchCon Europe 2026 で、AWS の Bobby Mohammed 氏と OpenSource Connections の Daniel Wrigley 氏は、別のアプローチとして Agentic Relevance Tuning (ART) を紹介しました。

## ART とは何か

ART は、LLM を使ったエージェントで OpenSearch の関連性改善のサイクル全体を自動化する、エンドツーエンドのフレームワークです。ここで重要なのは「自動化」という言葉です。ART は人を補助するツールでも、人が判断するための知見を提示するツールでもありません。問題の検出から修正のデプロイまでのループ全体を、途中に評価のゲートを挟みながら ART 自身が進めます。

このフレームワークは、役割ごとに特化したエージェントで構成されています。各エージェントは、関連性改善のサイクルの中で別々のフェーズを受け持ちます。あるエージェントは、[OpenSearch の User Behavior Insights (UBI)](https://docs.opensearch.org/latest/search-plugins/ubi/index/) のデータを使って関連性のシグナルを継続的に監視します。UBI のデータは、クリック、コンバージョン、セッションの記録であり、ユーザーが検索結果に実際にどう反応しているかを表します。このエージェントが品質の低下や改善の余地を見つけると、別のエージェントに処理を引き継ぎます。引き継いだエージェントは、どのような変更で結果が良くなりそうかという仮説を立てます。続いて [Search Relevance Workbench](https://docs.opensearch.org/latest/search-plugins/search-relevance/using-search-relevance-workbench/) を使ってオフライン評価を設計・実行し、改善が確認できればデプロイまでを取り仕切ります。

## データから改善までのループをつなぐ

関連性改善のツールには、シグナルは出すものの次に何をすべきかは示さない、という不満が以前からあります。OpenSearch UBI を使えば、特定の種類のクエリでユーザーが検索を途中でやめていることがわかります。Search Relevance Workbench を使えば、ランキング設定どうしを A/B 比較できます。しかし、「このデータがある」状態から「何を変えるべきかがわかり、自信を持ってデプロイできる」状態に進むには、これまでは深い専門知識を持つ人が間に入る必要がありました。

ART はこの隔たりを埋めるために設計されています。LLM を使ったエージェントは、関連性のシグナルをもとに推論し、そのシグナルが示す問題に対処できそうな変更の仮説を立てます。さらに、その仮説を OpenSearch のクエリ設定やランキング設定に落とし込み、提案した変更がユーザーに届く前に期待どおりの結果を出すかどうかを評価します。Mohammed 氏と Wrigley 氏は、これは人を置き換えるものではなく人の作業を拡張するものだと慎重に説明していました。エージェントはガードレールの範囲内で動作し、人が監督できる状態は保たれます。それでも目指しているのは、検索エンジニアが介入しなくても、関連性の問題の大半を見つけて修正できるシステムです。

## なぜ今なのか

ART が今登場したのには理由があります。OpenSearch コミュニティは、この数年をかけて、UBI、Search Relevance Workbench、ニューラルランキングやハイブリッドランキングの機能といった基盤となるコンポーネントを作ってきました。ART は、熟練した担当者が手作業でつなぎ合わせなければならない個別のツールの集まりではなく、これらのコンポーネントを組み合わせてループ全体を提供しようとする試みです。

検索品質は重要なのに検索エンジニアリングの専門知識が不足しているチームにとって、このフレームワークは実現できることの範囲を大きく変えます。「OpenSearch が動いている」状態と「OpenSearch が動いていて、関連性が継続的に改善されている」状態の差は、これまで主に人員と専門知識の問題でした。ART は、この問題を少なくとも部分的にはインフラの問題に置き換えられることを、説得力を持って示しています。インフラの問題であれば、ずっと取り組みやすくなります。

エージェントのループが実際に動くライブデモと、現時点でのフレームワークの限界についての議論があるので、セッションは全編を見る価値があります。関連性チューニングは難しく、それを自動化するのはさらに難しい作業です。Mohammed 氏と Wrigley 氏は ART の現在の能力を誇張していません。そのため、できることとできないことを率直に説明したこの講演は、実際に役立つ内容になっています。

[YouTube でセッションの全編を見る →](https://www.youtube.com/watch?v=HLOD_lHmn-4&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)
