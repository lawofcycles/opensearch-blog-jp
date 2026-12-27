---
title: "[翻訳] パートナー紹介: AWS による k-NN アルゴリズムの比較とワークロード最適化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "knn", "vectorsearch", "aws"]
publication_name: "opensearch"
published: true
published_at: 2022-10-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/aws-knn-algorithms-workload-optimizations/

OpenSearch のパートナーでありコントリビューターでもある [AWS](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/gsg.html) が、OpenSearch で 10 億件を超える規模の近似 k-NN 検索を行うためのアルゴリズムと手法を解説した[ブログ記事](https://aws.amazon.com/blogs/big-data/choose-the-k-nn-algorithm-for-your-billion-scale-use-case-with-opensearch/)を公開しました。この記事では、AWS の AI/ML スペシャリストソリューションアーキテクトである Othmane Hamzaoui と、ソフトウェア開発エンジニアで OpenSearch のコミッターでもある Jack Mazanec が、Hierarchical Navigable Small Worlds (HNSW)、Inverted File System (IVF)、Product Quantization (PQ) といったアルゴリズムを取り上げています。それぞれのアルゴリズムで使う手法と必要なメモリ量を、例を交えて説明しています。recall と性能のトレードオフを示す指標も載っているので、大規模な k-NN ワークロードに合ったアルゴリズムを選ぶ際の参考になります。[AWS のブログ記事](https://aws.amazon.com/blogs/big-data/choose-the-k-nn-algorithm-for-your-billion-scale-use-case-with-opensearch/)を読んだうえで、[GitHub](https://github.com/opensearch-project/k-NN/tree/1.3.1.0/benchmarks/perf-tool) にあるベンチマーク用のコードもぜひ試してみてください。
