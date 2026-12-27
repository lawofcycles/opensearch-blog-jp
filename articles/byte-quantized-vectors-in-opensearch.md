---
title: "[翻訳] OpenSearch のバイト量子化ベクトル"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "knn", "vectorsearch", "quantization", "lucene"]
publication_name: "opensearch"
published: true
published_at: 2023-10-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/byte-quantized-vectors-in-opensearch/

これまで OpenSearch k-NN プラグインがインデックス作成と検索に対応していたのは float 型のベクトルだけで、ベクトルの各要素が 4 バイトを占めていました。大規模なユースケースでは、これがメモリとストレージのコストを押し上げます。[OpenSearch 2.9](https://opensearch.org/blog/introducing-opensearch-2.9.0/) で追加されたバイトベクトルを使うと、品質 (recall) をほとんど下げずに、必要なメモリを 4 分の 1 に減らし、検索レイテンシも大きく短縮できます。

本記事では、バイトベクトルの使い方と、32 ビットの float を 8 ビットの符号付き整数に変換 (量子化) する方法を紹介します。あわせて、性能と品質のベンチマーク結果も示します。

## バイトベクトルを使う

バイトベクトルでは、ベクトルの各要素が 1 バイト (8 ビット) を占め、-128 から 127 の範囲の符号付き整数として扱われます。この機能は、内部で使っている `Lucene` エンジンのバイトベクトル対応を利用しています。

`byte` ベクトルを使うには、インデックスのマッピングを作成するときに、省略可能な `data_type` パラメータに `byte` を指定します (`data_type` パラメータのデフォルト値は `float` です)。

```json
PUT test-index
{
  "settings": {
    "index": {
      "knn": true,
      "knn.algo_param.ef_search": 100
    }
  },
  "mappings": {
    "properties": {
      "my_vector1": {
        "type": "knn_vector",
        "dimension": 3,
        "data_type": "byte",
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "lucene",
          "parameters": {
            "ef_construction": 128,
            "m": 24
          }
        }
      }
    }
  }
}
```

データの取り込み方法は変わりません。ただし、ベクトルの各値はバイトの範囲 [-128, 127] に収まっている必要があり、範囲外の値があると OpenSearch はエラーを返します。

```json
PUT test-index/_doc/1
{
  "my_vector1": [-126, 28, 127]
}
```

k-NN 検索の方法も変わりません。こちらも、クエリベクトルの各要素はバイトの範囲に収まっている必要があります。

```json
GET test-index/_search
{
  "size": 2,
  "query": {
    "knn": {
      "my_vector1": {
        "vector": [26, -120, 99],
        "k": 2
      }
    }
  }
}
```

## float の値をバイトに量子化する

多くのアプリケーションでは、既存の float ベクトルのデータを量子化しても品質はあまり下がりません。

量子化の手法には、スカラー量子化や、Faiss エンジンで使われている直積量子化 (product quantization) など、さまざまなものがあります。どの手法を選ぶべきかは、データの種類と k-NN の距離指標によって決まります。手法の選び方は recall の精度に影響するので、自分のデータで実験することを推奨します。量子化手法について参考になる資料を以下に挙げます。

- Babak Rokh et al., "A Comprehensive Survey on Model Quantization for Deep Neural Networks in Image Classification", *ACM Transactions on Intelligent Systems Technology, 2023* (in press)
- B. Jacob et al., "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference," 2018 IEEE/CVF Conference on Computer Vision and Pattern Recognition, Salt Lake City, UT, USA, 2018, pp. 2704-2713, doi: 10.1109/CVPR.2018.00286.

以下の節では、ユークリッド距離を使うデータに適したスカラー量子化の手法を Python の疑似コードで示します。ユークリッド距離は平行移動に対して不変です。つまり、x と y を同じだけずらしても距離は変わりません。数式で書くと次のとおりです。

$$
\lVert x-y\rVert =\lVert (x-z)-(y-z)\rVert
$$

### L2 スペースタイプ向けのスカラー量子化

```python
import numpy as np
# Random dataset (Example to create a random dataset)
dataset = np.random.uniform(-300, 300, (100, 10))
# Random query set (Example to create a random queryset)
queryset = np.random.uniform(-350, 350, (100, 10))
# Number of values
B = 256
# INDEXING:
# Get min and max
dataset_min = np.min(dataset)
dataset_max = np.max(dataset)
# Shift coordinates to be non-negative
dataset -= dataset_min
# Normalize into [0,1]
dataset *= 1. / (dataset_max - dataset_min)
# Bucket into 256 values
dataset = np.floor(dataset * (B-1)) - int(B / 2)
# QUERYING:
# Clip (if queryset range is out of datset range)
queryset = queryset.clip(dataset_min, dataset_max)
# Shift coordinates to be non-negative
queryset -= dataset_min
# Normalize
queryset *= 1. / (dataset_max - dataset_min)
# Bucket into 256 values
queryset = np.floor(queryset * (B - 1)) - int(B / 2)
```

### コサイン類似度のスペースタイプ向けのスカラー量子化

コサイン類似度は平行移動に対して不変ではないため、コサイン類似度を使う角度ベースのデータセットには別の方法が必要です。

```python
# For Positive Numbers

# INDEXING and QUERYING:

# Get Max of train dataset
max = np.max(dataset)
min = 0
B = 127
# Normalize into [0,1]
val = (val - min) / (max - min)
val = (val * B)
# Get int and fraction values
int_part = floor(val)
frac_part = val - int_part
if 0.5 < frac_part:
 bval = int_part + 1
else:
 bval = int_part
return Byte(bval)
```

```python
# For Negative Numbers

# INDEXING and QUERYING:

# Get Min of train dataset
min = 0
max = -np.min(dataset)
B = 128
# Normalize into [0,1]
val = (val - min) / (max - min)
val = (val * B)
# Get int and fraction values
int_part = floor(var)
frac_part = val - int_part
if 0.5 < frac_part:
 bval = int_part + 1
else:
 bval = int_part
return Byte(bval)
```

ここで示したのは単純な 2 つの例にすぎません。自分のデータでいくつかの手法を試し、recall を評価してください。

## ベンチマーク結果

バイトベクトルと float ベクトルの品質と性能を比較するため、よく使われる[データセット](https://github.com/erikbern/ann-benchmarks#data-sets)をいくつか選び、[k-NN のベンチマークツール perf-tool](https://github.com/opensearch-project/k-NN/tree/main/benchmarks/perf-tool) でベンチマークテストを実行しました。すべてのテストは、CPU コア 2 個、メモリ 16 GB の r5.large インスタンスタイプで実行しました。

*SIFT* は画像の特徴を抽出する手法で、画像の内容を点の集合に変換し、その点を使って他の画像から似たパターンを検出します。このアルゴリズムは、画像マッチングや物体検出などのコンピュータビジョンのアプリケーションでよく使われます。*GIST* 記述子は画像をコンパクトに表現したものです。次元を削減でき、機械学習の手法とも組み合わせやすいため、コンピュータビジョンの近似最近傍 (ANN) 探索のタスクでよく選ばれます。

*MNIST* データセットは、機械学習とコンピュータビジョンの分野で広く使われています。0 から 9 までの手書き数字を 28×28 ピクセルのグレースケール画像で表したもので、NIST が収集したより大きなデータセットの一部です。*GloVe* データセットは、GloVe アルゴリズムで生成した学習済みの単語ベクトルで構成されています。GloVe は教師なし学習のアルゴリズムで、大規模なテキストコーパスから単語の密ベクトル表現 (埋め込み) を学習します。

### recall とストレージの結果

- **Recall@100**: 上位 100 件の結果のうち、正解の最近傍 (ground truth) が占める割合です。この指標を見ると、そのデータセットに適した量子化手法を使えているかどうかを判断できます。

| データセット | ベクトルの次元数 | データ件数 | クエリ数 | 学習データの値の範囲 | クエリデータの値の範囲 | スペースタイプ | Recall@100 (float) | Recall@100 (byte) | インデックスサイズ (GB, float) | インデックスサイズ (GB, byte) | ストレージの削減率 |
|:--|--:|--:|--:|:--|:--|:--|--:|--:|--:|--:|--:|
| **gist-960-euclidean** | 960 | 1,000,000 | 1,000 | [ 0.0, 1.48 ] | [ 0.0, 0.729 ] | L2 | 0.99 | 0.96 | 16.5 | 4.2 | 75% |
| **sift-128-euclidean** | 128 | 1,000,000 | 10,000 | [ 0.0, 218.0 ] | [ 0.0, 184.0 ] | L2 | 0.99 | 0.99 | 1.3 | 0.63 | 52% |
| **mnist-784-euclidean** | 784 | 60,000 | 10,000 | [ 0.0, 255.0 ] | [ 0.0, 255.0 ] | L2 | 0.99 | 0.99 | 0.38 | 0.12 | 68% |
| **glove-50-angular** | 50 | 1,183,514 | 10,000 | [ -6.97, 6.51 ] | [ -6.25, 5.85 ] | cosine | 0.99 | 0.94 | 1.3 | 0.35 | 73% |
| **glove-100-angular** | 100 | 1,183,514 | 10,000 | [ -6.53, 5.96 ] | [ -6.15, 4.22 ] | cosine | 0.99 | 0.92 | 2.6 | 0.62 | 76% |
| **glove-200-angular** | 200 | 1,183,514 | 10,000 | [ -6.80, 4.61 ] | [ -6.64, 2.72 ] | cosine | 0.99 | 0.77 | 5.1 | 1.1 | 78% |

### インデックス作成と検索の結果

- **インデックス作成のスループット (docs/s)**: 1 秒あたりに取り込めるドキュメント数です。

```
Document_Cnt / (total_index_time_s + total_refresh_time_s)
Document_Cnt/ (( ingest_took_total)_s + (refresh_index_took_total)_s)
```

- **クエリ時間 (ms)**: 1 クエリあたりの時間です。平均、p50、p90、p99 で集計します。

| データセット | ベクトルの次元数 | スペースタイプ | インデックス作成のスループット (docs/sec, float) | インデックス作成のスループット (docs/sec, byte) | クエリ時間 p50 (ms, float) | クエリ時間 p50 (ms, byte) | p50 レイテンシの削減率 | クエリ時間 p90 (ms, float) | クエリ時間 p90 (ms, byte) | p90 レイテンシの削減率 | クエリ時間 p99 (ms, float) | クエリ時間 p99 (ms, byte) | p99 レイテンシの削減率 |
|:--|--:|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **gist-960-euclidean** | 960 | L2 | 269 | 639 | 711 | 571 | 20% | 1483 | 625 | 58% | 2047 | 697 | 66% |
| **sift-128-euclidean** | 128 | L2 | 2422 | 2164 | 112 | 67 | 40% | 125 | 75 | 40% | 150 | 96 | 36% |
| **mnist-784-euclidean** | 784 | L2 | 845 | 935 | 97 | 64 | 34% | 105 | 69 | 34% | 116 | 78 | 32% |
| **glove-50-angular** | 50 | cosine | 1391 | 1566 | 158 | 89 | 44% | 173 | 96 | 44% | 205 | 119 | 42% |
| **glove-100-angular** | 100 | cosine | 1014 | 1074 | 252 | 143 | 43% | 291 | 154 | 47% | 324 | 179 | 45% |
| **glove-200-angular** | 200 | cosine | 640 | 684 | 597 | 260 | 56% | 644 | 279 | 57% | 726 | 316 | 57% |

### RSS の結果

- **ピーク RSS**: 常駐セットサイズ (RSS) のピーク値です。RSSAnon (常駐している匿名メモリのサイズ) と RSSFile (常駐しているファイルマッピングのサイズ) の合計で求めます。

| データセット | ベクトルの次元数 | スペースタイプ | ピーク RSS (GB, float) | ピーク RSS (GB, byte) | メモリの削減率 |
|:--|--:|:--|--:|--:|--:|
| **gist-960-euclidean** | 960 | L2 | 6.71 | 4.47 | 33% |
| **sift-128-euclidean** | 128 | L2 | 2.19 | 1.86 | 15% |
| **mnist-784-euclidean** | 784 | L2 | 1.55 | 1.42 | 8% |
| **glove-50-angular** | 50 | cosine | 2.44 | 1.65 | 33% |
| **glove-100-angular** | 100 | cosine | 3.47 | 1.86 | 47% |
| **glove-200-angular** | 200 | cosine | 5.6 | 2.27 | 59% |

### RSS の比較グラフ (単位は KB)

![gist-960-euclidean データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/a2f908696977.png)

![sift-128-euclidean データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/04af58cddf04.png)

![mnist-784-euclidean データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/51005e74abf6.png)

![glove-50-angular データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/20be5cdc197e.png)

![glove-100-angular データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/9a362db8ff50.png)

![glove-200-angular データセットの RSS 比較](/images/byte-quantized-vectors-in-opensearch/83638dec71a1.png)

### 分析

ベンチマーク結果を比較すると、次のことがわかります。

- 32 ビットの float の代わりにバイトベクトルを使うと、ストレージとメモリの使用量が大きく減り、インデックス作成のスループットも向上し、クエリのレイテンシも短くなりました。precision と recall はあまり下がりませんでしたが、これは量子化手法とデータの特性によって変わります。
- ストレージ使用量は最大 **78%**、RAM 使用量は最大 **59%** 減りました (いずれも glove-200-angular データセット)。
- 角度ベースのデータセットの recall は、ユークリッド距離のデータセットより低くなりました。より優れた量子化手法を使えば recall は改善すると考えています。

## 参考文献

- Hervé Jégou, Matthijs Douze, Cordelia Schmid. Product Quantization for Nearest Neighbor Search. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2011, 33 (1), pp.117-128. 10.1109/TPAMI.2010.57 . inria-00514462v2
- Y. LeCun, L. Bottou, Y. Bengio, and P. Haffner. "Gradient-based learning applied to document recognition." Proceedings of the IEEE, 86(11):2278-2324, November 1998
- Jeffrey Pennington, Richard Socher, and Christopher D. Manning. 2014. [GloVe: Global Vectors for Word Representation](https://nlp.stanford.edu/pubs/glove.pdf)
