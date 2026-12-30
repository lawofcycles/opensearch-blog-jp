---
title: "[翻訳] パートナー紹介: セルフマネージド OpenSearch 向け Amazon Personalize Search Ranking"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "aws", "personalize", "search"]
publication_name: "opensearch"
published: true
published_at: 2023-07-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/personalized-ranking-with-self-managed-opensearch/

OpenSearch のパートナーでありコントリビューターでもある [AWS](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/gsg.html) は、セルフマネージドの OpenSearch 向けの新しいプラグイン Amazon Personalize Search Ranking をリリースしました。このプラグインを使うと、Amazon Personalize が提供する深層学習の機能を活用して、検索結果をユーザーごとにパーソナライズできます。オープンソースの [OpenSearch 2.9.0](https://opensearch.org/blog/introducing-opensearch-2.9.0/) 以降を使っていれば、従来のキーワードマッチングにとどまらず、エンドユーザーの興味、コンテキスト、過去のインタラクションに基づいて、関連性の高いアイテムを検索結果の上位にリアルタイムで引き上げられます。パーソナライズの度合いは検索クエリごとに調整できます。また、パーソナライズした検索結果を OpenSearch のデフォルトのランキングと比較し、どれだけ改善したかを [OpenSearch Dashboards](https://opensearch.org/docs/latest/dashboards/index/) で評価することもできます。詳細は [AWS の What's New の発表](https://aws.amazon.com/about-aws/whats-new/2023/07/personalize-search-results-amazon-personalize-opensearch-integration/)を参照してください。使い始める手順は [AWS のドキュメント](https://docs.aws.amazon.com/personalize/latest/dg/personalize-opensearch.html)を参照してください。
