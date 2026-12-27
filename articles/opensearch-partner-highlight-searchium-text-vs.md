---
title: "[翻訳] パートナー紹介: OpenSearch でテキスト検索とベクトル検索のハイブリッド構成を作る"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "hybridsearch", "searchium"]
publication_name: "opensearch"
published: true
published_at: 2023-02-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-partner-highlight-searchium-text-vs-vector/

テキストデータベースとベクトル検索ツールは、それぞれ単体でも商用ワークロードに大きな価値をもたらします。OpenSearch Project のパートナーである [Searchium.ai](https://www.searchium.ai/) の Noam Schwartz 氏は、[最近のブログ記事](https://towardsdatascience.com/text-search-vs-vector-search-better-together-3bd48eb6132a)で、この 2 つをハイブリッドに組み合わせると大きな効果を得られることを解説しています。記事「[Text search vs. Vector search: Better together?](https://towardsdatascience.com/text-search-vs-vector-search-better-together-3bd48eb6132a)」では、OpenSearch と Sentence Transformers を使ってテキスト検索とベクトル検索を組み合わせ、検索結果を改善する方法を紹介しています。あわせて、OpenSearch に Associative Processing Unit (APU) を適用してレイテンシーと運用コストを下げる方法も示しています。
