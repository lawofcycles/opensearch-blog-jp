---
title: "[翻訳] OpenSearch へのデータ投入にどのツールを使う予定ですか?"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "community"]
publication_name: "opensearch"
published: true
published_at: 2021-06-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-into-opensearch/

OpenSearch と OpenSearch Dashboards *だけ* を使う人はほとんどいないはずです。OpenSearch Dashboards のサンプルデータで少し試すことはあっても、実際にはクラスタにデータを投入するために何らかのツールを使うことになります。そのためのソフトウェアは、エージェント、各プログラミング言語のクライアントライブラリ、データパイプラインツールなど、互換性のあるものがすでに数多く存在します。

OpenSearch が成功するには、データ投入から可視化までを通して使いやすいことが重要です。そこでチームは、エージェントからダッシュボードまでを問題なく使えるように、こうしたツールのテストやドキュメント整備に時間と人手を割き、場合によってはツール側にコントリビュートすることも検討しています。ただし、テストやドキュメント整備に使えるリソースには限りがあるため、よく使われているツールから優先して取り組む予定です。

各ツールの利用状況を把握するために、プロダクトチームの [Eli](https://opensearch.org/authors/elifish/) がフォーラムにアンケートを用意しました。既知のツールが一覧になっており、ツールごとに次のいずれかを選べます。

- 現在使っている
- 使っていないが関心がある
- 使っておらず関心もない

[フォーラム](https://discuss.opendistrocommunity.dev/t/what-clients-agents-and-ingestion-tools-do-you-use/6269) にアクセスして、利用状況と関心を回答してください。アンケートはこの先 7 日間受け付けます。
