---
title: "[翻訳] パートナー紹介: Pureinsights が Discovery Platform に OpenSearch を追加"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "nlp", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2022-04-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/partner-highlight-pureinsights-adds-opensearch-to-its-discovery-platform/

[Pureinsights](https://pureinsights.com/) は、オープンソースの検索プロジェクトの設計、実装、運用に豊富な経験を持つ会社です。私たちのチームは Solr と Elasticsearch を使ったプロジェクトを数百件手がけてきました。また、これらの検索エンジンを拡張する技術資産も開発してきました。代表的なものは、ドキュメントの内容を細かく解析するパイプラインと、機械学習モデルでドキュメントをベクトル化するコンポーネントです。クエリ側では、Google BERT ベースの FAQ と強調スニペット (抽出型の回答)、NEO4J を使ったナレッジグラフによる回答を OpenSearch アプリケーションで利用できるようにしています。今回、私たちが扱う検索エンジンのラインナップに OpenSearch を正式に加えました。

Kubernetes ベースでクラウド上で動作する私たちの [Discovery Platform](https://pureinsights.com/technology/) は、オープンソースの検索アプリケーションを拡張するコンポーネントを複数提供しています。具体的には、データコネクタ、コンテンツ処理、ナレッジグラフ、そして Google のようなカスタマイズ可能なユーザーインターフェースです。さらに、自然言語処理 (NLP) や Google BERT ベースの機械学習 (ML) モデルといった AI 技術をアドオンとして組み合わせることで、OpenSearch アプリケーションのユーザー体験を大きく向上させます。

![](/images/partner-highlight-pureinsights-adds-opensearch-to/ba219d4a8372.png)

このたび、OpenSearch を [Pureinsights Discovery Platform](https://pureinsights.com/technology/) のデフォルトの検索エンジンにすることをお知らせします。

Pureinsights は OpenSearch の取り組みを強く支持しており、コミュニティの一員として積極的に活動していきたいと考えています。OpenSearch のローンチには好意的な反応が多く寄せられており、私たちもその将来に期待しています。OpenSearch にはすでに数多くの新機能が追加されており、[最近の 1.3 リリース](https://www.opensearch.org/blog/releases/2022/03/launch-announcement-1-3-0/)によって、社内で使っているリアルタイムのテレメトリ監視を強化できるようになりました。オープンソースを強く支持する立場から、今後もプロジェクトへの協力と貢献を続けていきます。

詳しくは[こちら](https://pureinsights.com/contact-us/)からお問い合わせください。
