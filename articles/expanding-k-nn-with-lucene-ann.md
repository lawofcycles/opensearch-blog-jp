---
title: "[翻訳] Lucene の近似最近傍探索で広がる OpenSearch の k-NN"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "knn", "lucene", "vectorsearch", "hnsw"]
publication_name: "opensearch"
published: true
published_at: 2023-03-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/expanding-k-nn-with-lucene-ann/

OpenSearch は 2019 年、検索エンジンにいち早く k 近傍法 (k-NN) を組み込みました。以来、開発者は数百万から数十億件のベクトルを扱う用途で k-NN を積極的に採用しています。OpenSearch はその後も k-NN の機能を拡充しており、[OpenSearch 2.2](https://opensearch.org/blog/opensearch-2-2-is-now-available/) では Lucene 9.0 の k-NN 実装を、OpenSearch 2.4 では適応型フィルタリングを追加しました。

OpenSearch は厳密 k-NN と近似 k-NN (ANN) の両方に対応しています。近似 k-NN は [HNSW アルゴリズム](https://arxiv.org/abs/1603.09320)に基づいており、OpenSearch では faiss、nmslib、Lucene の 3 つのエンジンで実装されています。近似 k-NN は、[数億件のベクトルを持つコレクションであっても](https://aws.amazon.com/blogs/big-data/choose-the-k-nn-algorithm-for-your-billion-scale-use-case-with-opensearch/)数十ミリ秒で結果を返せます。これは厳密 k-NN より桁違いに高速です。

## Lucene 9.0 の k-NN の利点

2021 年末にリリースされた Lucene 9.0 で、密ベクトルのインデックスと近似 k-NN 検索がサポートされました。このインデックスには新しいコーデック形式を使い、探索には HNSW アルゴリズムを使います。

HNSW は、複数の層に分かれた近接グラフを階層的に組み合わせることで、大規模なデータセットの検索を高速にします。これにより、高次元のデータセットを検索するときに起こりがちなスケーリングの問題を回避しやすくなります。

Lucene のコーデックは、数値ベクトルのフィールドをエンコード・デコードします。コーデックはセグメントファイルを 2 つ作成します。1 つはベクトル用、もう 1 つは一種のインデックスとして使う HNSW グラフ構造用です。この構成により、ベクトルを Java のヒープメモリの外に置けるため、メモリの負荷が下がります。

Lucene ライブラリは OpenSearch の他の部分と同じく Java で書かれています。そのため、プラットフォームに依存せず、ビルドも容易です。

## Lucene ライブラリを使うべき場面

3 つの近似 k-NN エンジンには、それぞれ利点があります。Lucene は faiss や nmslib を置き換えるものではありません。選択肢が増えることで、結果をより細かく制御できるようになります。

ベクトル数が数百万件程度までのデータセットでは、Lucene エンジンは他の 2 つよりレイテンシと recall のどちらも優れています。インデックスのサイズも最も小さくなります。ベンチマークでは、Lucene 9.2 の実装は nmslib ベースの HNSW 実装と同程度の性能を示しましたが、いくつかのトレードオフがあります。特に、Lucene 9.2 は非常に高い recall には対応していません。一方で、recall が同程度の条件では、Lucene 9.2 の実装の方が消費リソースが少なく、クエリのレイテンシも短くなります。

Lucene ライブラリでは、k-NN の結果を効率的にフィルタリングすることもできます。OpenSearch 2.4 より前はポストフィルタリングしか使えず、非効率で精度も低くなることがありました。バージョン 2.4 以降の OpenSearch は、Lucene の改良によって[適応型フィルタリングをサポートしています](https://opensearch.org/docs/latest/search-plugins/knn/filter-search-knn/)。適応型フィルタリングでは、速度と精度が最も良くなるように、プレフィルタリングとポストフィルタリングのどちらかを選びます。

## まとめ

OpenSearch では、厳密 k-NN 検索と近似 k-NN 検索を実装する手段を複数用意しています。複数の手段を試し、各種パラメータを調整して、アプリケーションに合わせて結果の品質、リソース使用量、性能を最適化することをお勧めします。

OpenSearch の近似 k-NN 機能の詳細については、OpenSearch の技術ドキュメントの [Approximate k-NN search](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/) を参照してください。
