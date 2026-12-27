---
title: "[翻訳] OpenSearch 2.0 対応クライアントのリリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "release"]
publication_name: "opensearch"
published: true
published_at: 2022-06-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-0-clients-released/

OpenSearch 2.0 のリリースに続いて、すべての OpenSearch クライアントがバージョン 2.0 に対応したことをお知らせします。今回はクライアントを更新しただけではありません。Vacha Shah が期待以上の働きをしてくれ、各クライアントのリポジトリで複数バージョンに対するテストカバレッジを広げ、未リリースのバージョンに対してもテストできるようにし、バックポートの仕組みも追加しました。Vacha のおかげで作業がとても簡単になり、PHP リポジトリの共同メンテナーからは次のような言葉をもらいました。

> 「GitHub 上でのやり取りが円滑で、Vacha Shah のコントリビューションもあったので、PHP クライアントのリリースにかかった手間はわずかでした。」 – Soner Sayakci

それぞれのクライアントリポジトリで共同メンテナーを務めてくれた外部コントリビューターの Soner Sayakci (PHP) と Thomas Farr (Rust)、そして内部コントリビューターの Anan Zhuang (Node.js) に感謝します。また、コードレビューを手伝ってくれた Sarat Vemulapalli、Vijayan Balasubramanian、dB にも感謝します。更新したクライアントの一覧は以下のとおりです。

- [Java](https://github.com/opensearch-project/opensearch-java)
- [High Level Python](https://github.com/opensearch-project/opensearch-dsl-py)
- [Rust](https://github.com/opensearch-project/opensearch-rs)
- [Node.js](https://github.com/opensearch-project/opensearch-js)
- [Low Level Python](https://github.com/opensearch-project/opensearch-py)
- [Ruby](https://github.com/opensearch-project/opensearch-ruby)
- [Golang](https://github.com/opensearch-project/opensearch-go)
- [PHP](https://github.com/opensearch-project/opensearch-php)

OpenSearch 3.0 では、本体のリリースと同じ日にクライアントもリリースすることを目標にしています。

## 参加するには

上に挙げたクライアントに強い関心がありますか。一覧にあるべきなのに載っていないクライアントはありますか。プロジェクトへのコントリビューションに興味はありますか。[GitHub](https://github.com/opensearch-project/opensearch-clients) で Issue を作成してください。OpenSearch コミュニティにどのように貢献できるか、一緒に話し合いましょう。
