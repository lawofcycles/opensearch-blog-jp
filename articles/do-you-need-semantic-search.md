---
title: "[翻訳] セマンティック検索は必要か"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "semanticsearch", "vectorsearch", "search"]
publication_name: "opensearch"
published: true
published_at: 2024-06-05
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/do-you-need-semantic-search/

「セマンティック検索は必要ですか」という質問をよく受けます。良い質問ですが、最初に考えるべき問いではありません。まずセマンティック検索で何ができるのかを理解する必要があります。そのうえで、自分のユースケースに合うかどうかを検討します。

この 2 つの問いには、私の[最新のブログ記事](https://tippybits.com/should-you-be-doing-vector-search/)と、下に埋め込んだその動画版で答えています。具体的には以下の疑問を扱っています。

1. OpenSearch は標準の状態でどのようにドキュメントを見つけているのか
2. 従来の検索手法でうまくいかない場合があるのはなぜか
3. OpenSearch でセマンティック検索をいつ、どのように使うべきか

始めるにあたって役立つ資料もいくつか用意しました。[こちらの GitHub Gist](https://gist.github.com/dtaivpp/c587d99a2cab441eba0314534ae87c86) を使うと、OpenSearch の Docker Compose 環境を構築できます。[もう 1 つの Gist](https://gist.github.com/dtaivpp/d7e8d8a3ee5debaf896ed2f45b915ad3) には、OpenSearch Dashboards 上から独自のセマンティック検索パイプラインを作るのに必要なコードをすべて載せています。ぜひ活用してください。組織でセマンティック検索の導入に支援が必要な場合は、[私のウェブサイト](https://tippybits.com/services)から連絡してください。

https://www.youtube.com/watch?v=lpQiJGpeeWU
