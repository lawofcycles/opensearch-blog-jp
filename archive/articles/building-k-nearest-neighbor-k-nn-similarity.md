---
title: "[翻訳] Elasticsearch で k-NN (k 近傍法) による類似検索エンジンを構築する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "knn", "vectorsearch", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2020-04-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/building-k-nearest-neighbor-k-nn-similarity-search-engine-with-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

*技術的な正確さを保つため、2023 年 1 月 6 日に内容を更新しました。*

OpenSearch Project は 2019 年に [k-NN (k 近傍法) プラグイン](https://opensearch.org/docs/latest/search-plugins/knn/index/)を導入して以来、[厳密な k-NN 検索](https://opensearch.org/docs/latest/search-plugins/knn/knn-score-script/)と[近似 k-NN 検索](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/)の両方をサポートしてきました。近似 k-NN (ANN) 検索は、検索対象となるベクトルの数を絞り込むため、高次元の大規模データセットに対して効率よく検索できます。精度はわずかに下がりますが、速度の面で優れています。現在、OpenSearch は ANN アルゴリズムを実装した類似検索ライブラリとして、[**Non-Metric Space Library** (NMSLIB)](https://github.com/nmslib/nmslib)、[**Facebook AI Similarity Search** (Faiss)](https://github.com/facebookresearch/faiss)、[**Lucene**](https://lucene.apache.org/) の 3 つをサポートしています。本記事では、k-NN 検索とその基盤となる [**Hierarchical Navigable Small World**](https://arxiv.org/pdf/1603.09320.pdf) (HNSW) アルゴリズムを説明したうえで、NMSLIB と OpenSearch の統合と、この機能を OpenSearch でサポートするために加えたカスタマイズを中心に紹介します。

## k-NN とは

k-NN アルゴリズムは類似検索を行う手法です。クエリとなるデータ点が与えられたとき、インデックス内のデータ点のうちクエリに最も類似した k 個はどれかを求めます。k-NN は、コンテンツベースのレコメンデーションシステムでよく使われています。たとえば音楽ストリーミングサービスでユーザーがオンデマンドでプレイリストを作成すると、レコメンデーションシステムは k-NN を使って、そのプレイリストの特徴に合う曲を追加します。k-NN 検索アルゴリズムでは、データセットの各要素をベクトルで表します。各曲は、アーティスト、アルバム、ジャンル、リリース年などの複数の次元 (属性) を持つベクトルになります。この検索は、データ要素 (ベクトル) 間の距離関数が定義されていることを前提とし、入力として与えた要素に最も類似した要素を返します。距離が近いほど類似度が高いとみなします。類似検索はほかにも、不正検知、画像認識、意味に基づく文書検索などに使われています。

ANN 検索に使う k-NN アルゴリズムを選ぶにあたり、私たちはアルゴリズムの有効性を測る主な観点として以下の 4 つを評価しました。

1. **速度**: アルゴリズムが近似的な k 近傍をどれだけ速く返すか。単一クエリまたはバッチクエリのレイテンシで測定します。
2. **再現率 (Recall)**: 結果がどれだけ正確か。返された k 近傍のうち実際の k 近傍に含まれるものの数を、k で割った比率で測定します。
3. **スケーラビリティ**: 数百万から数十億のベクトルや、数千の次元を持つデータセットを扱えるか。
4. **更新**: 数時間以上かかることもあるインデックスの再構築をせずに、データ点の追加、削除、更新ができるか。

私たちは、アーキテクチャ上の要件に合い、評価基準の大半を満たしていたことから HNSW グラフを選びました。HNSW は、データセットが与えられると、貪欲探索アルゴリズムがクエリの近似最近傍を対数時間で見つけられるようなグラフをデータ上に構築します。[ANN ベンチマーク](https://github.com/erikbern/ann-benchmarks)の指標では、HNSW はこの分野の他のライブラリを一貫して上回っています。HNSW は速度、再現率、コストに優れていますが、スケーラビリティと更新には制約があります。HNSW アルゴリズムはデータ点を逐次追加できますが、インデックス済みのデータ点の削除や変更はできません。私たちは、スケーラビリティと更新の課題を OpenSearch の分散アーキテクチャで補いました。このアーキテクチャは大規模なデータセットに合わせてスケールし、データセットの逐次更新を標準でサポートしています。更新内容はほぼリアルタイムで検索結果に反映されます。

## Hierarchical Navigable Small World アルゴリズム

Hierarchical Navigable Small World (HNSW) グラフアルゴリズムは、近似 k 近傍 (k-NN) 検索問題を高速かつ高精度に解く手法です。

k-NN 問題の素朴な解き方は、与えられたクエリ点からインデックス内のすべてのデータ点までの距離を計算し、距離が小さい k 個のデータ点を選ぶというものです。この方法はインデックスのデータ点が 10,000 件以下であれば有効ですが、お客様が扱うデータセットの規模には対応できません。近似 k-NN (ANN) アルゴリズムを使えば、精度と引き換えに検索レイテンシを大きく短縮できます。ANN アルゴリズムを設計する際に、レイテンシを改善するための一般的なアプローチは次の 2 つです。

1. 距離の計算回数を減らす
2. 距離の計算コストを下げる

HNSW アルゴリズムは 1 つ目のアプローチを採用しており、データセットを構成するデータ点の上にグラフデータ構造を構築します。

データセット上にグラフデータ構造があれば、グラフ探索の手法で近似最近傍を見つけられます。クエリ点が与えられると、グラフ内のランダムな点から開始し、その点とクエリ点の距離を計算します。この開始点 (エントリポイント) からグラフをたどり、新たに訪れたデータ点ごとにクエリまでの距離を計算します。これ以上近いデータ点が見つからなくなったところで探索を終えます。HNSW アルゴリズムは、高い精度を保ちながら距離の計算回数を減らすために、Navigable Small World (NSW) グラフに関する先行研究を土台にしています。NSW アルゴリズムが構築するグラフには 2 つの重要な性質があります。「small world」の性質は、任意の 2 点間の最短経路のエッジ数が、グラフ内の点の数に対して多重対数的にしか増えないことを意味します。「navigable」の性質は、貪欲アルゴリズムがこの最短経路から外れにくいことを示します。この 2 つの性質を組み合わせると、貪欲アルゴリズムがクエリに最も近いデータ点を対数時間で見つけられるグラフ構造になります。

![](/images/building-k-nearest-neighbor-k-nn-similarity/4d17370fd2ba.png)

*図 1: 青いデータ点の上に構築した NSW グラフの図。濃い青のエッジは、small world の性質を保つための長距離の接続を表しています。貪欲アルゴリズムはエントリポイントから開始し、各反復でクエリ点に最も近い隣接点へ移動します。エントリポイントからクエリの最近傍までに選ばれた経路をマゼンタで示しています。「navigable」の性質により、この経路はエントリポイントからクエリの最近傍までの最短経路である可能性が高くなります。*

HNSW は、相互に接続された NSW のようなグラフを複数の層に重ねることで NSW アルゴリズムを拡張しています。最上位の層は、インデックス内のデータ点のごく一部だけで構築した粗いグラフです。下の層に行くほどグラフに含まれるデータ点が増え、最下位の層はすべてのデータ点で構築した NSW のようなグラフになります。クエリの近似最近傍を見つけるとき、検索処理はまず最上位の層のグラフで最近傍を見つけ、その点を次の層のエントリポイントとして使います。この方法により、最近傍探索の計算量はインデックス内のデータ点の数に対して対数オーダーになります。

### Non-Metric Space Library

**NMSLIB** は Apache 2 ライセンスのライブラリで、HNSW のオープンソース実装です。軽量で、OpenSearch アプリケーションのワークロードへの影響を最小限に抑える必要がある私たちのユースケースに特に適しています。k-NN プラグインは、ベクトルのインデックス作成と、与えられたクエリベクトルの最近傍の検索に、NMSLIB の HNSW 実装を呼び出します。Java で書かれた OpenSearch と C++ で書かれた NMSLIB ライブラリの間は、Java Native Interface (JNI) でつないでいます。現在の OpenSearch は、類似度スコアの計算に使う距離関数として、ユークリッド距離、コサイン類似度、内積などをサポートしています。サポートしている距離関数の一覧は [Spaces](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/#spaces) を参照してください。

## OpenSearch と ANN の統合

OpenSearch の分散エンジンを使うと、数百万のベクトルを、クラスタ内の複数のノードにまたがる複数のシャードに分散して配置でき、データの増加に合わせて水平方向にスケールできます。また、OpenSearch のインデックス更新機能を使えば、データセットに変更を加えて、その変更をほぼリアルタイムで検索結果に反映できます。OpenSearch はプラグインベースのアーキテクチャなので拡張機能を簡単に追加できますが、ANN 検索をサポートするにはいくつかのカスタマイズが必要でした。

まず、Mapper プラグインを使って新しいフィールドタイプ **knn_vector** を追加し、ドキュメント内でベクトルを浮動小数点数の配列として表現できるようにしました。ANN では次元数の大きいベクトルを格納できる必要があります。**knn_vector** フィールドは最大 16,000 次元のベクトルをサポートしています。また、新しい Apache Lucene コーデック **KNNCodec** を導入し、ベクトルを格納・取得するための新しいインデックスファイル形式を追加するとともに、NMSLIB が構築したグラフを Apache Lucene が扱えるようにしました。これらのファイル形式は Apache Lucene の他のファイル形式と共存し、他の Apache Lucene のファイルと同じくイミュータブルです。そのため、ファイルシステムキャッシュとの相性がよく、スレッドセーフです。

k-NN インデックス **myindex** を作成し、フィールド my_vector に knn_vector 型のデータを追加してみましょう。

```json
PUT /myindex
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 4,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "nmslib",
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

より高度な設定については、[knn_vector データ型](https://opensearch.org/docs/latest/search-plugins/knn/knn-index/#knn_vector-data-type)のドキュメントを参照してください。

あとは、通常どおり OpenSearch のいずれかのインデックス API を使ってドキュメントをインデックスできます。

```json
PUT /myindex/_doc/1
{
  "my_vector": [1.5, 2.5]
}
PUT/myindex/_doc/2
{
  "my_vector": [2.5, 3.5]
}
```

新しい `knn` クエリ句も追加しました。クエリでこの句を使い、対象のフィールドとして `my_vector` (`knn_vector`) を、取得する最近傍の数として `k` を指定します。以下のレスポンスは、入力点 `[3, 4]` に最も近い 2 つのドキュメントを示しています。スコアは 2 つのベクトル間の距離を表しており、近傍を選ぶ決め手になります。

```json
POST /myindex/_search
{
  "size": 2,
  "query": {
    "knn": {
      "my_vector": {
        "vector": [3, 4],
        "k": 2
      }
    }
  }
}
```

レスポンスには一致したドキュメントが含まれます。

```json
{
  "took": 7,
  "timed_out": false,
  "_shards": {
    "total": 5,
    "successful": 5,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.5857864,
    "hits": [{
        "_index": "myindex",
        "_type": "_doc",
        "_id": "2",
        "_score": 0.5857864,
        "_source": {
          "my_vector": [
            2.5,
            3.5
          ]
        }
      },
      {
        "_index": "myindex",
        "_type": "_doc",
        "_id": "1",
        "_score": 0.32037726,
        "_source": {
          "my_vector": [
            1.5,
            2.5
          ]
        }
      }
    ]
  }
}
```

通常の複合クエリと同じように、`knn` クエリ句を他のクエリ句と組み合わせることもできます。以下の例では、まず `knn` クエリでベクトル `[3,4]` に最も近い 5 つの近傍 (`k`=5) を見つけ、その結果に bool クエリでポストフィルタを適用して、価格が 15 未満のアイテムに絞り込んでいます。

```json
POST /myindex/_search
{
  "size": 5,
  "query": {
    "bool": {
      "must": {
        "knn": {
          "my_vector": {
            "vector": [3, 4],
            "k": 5
          }
        }
      },
      "filter": {
        "range": {
          "price": {
            "lt": 15
          }
        }
      }
    }
  }
}
```

### メモリの監視

基盤となる NMSLIB の C++ ライブラリが作成する NSW グラフは OpenSearch の JVM の外にロードされるため、グラフが使うメモリはガベージコレクションで回収されません。そこで私たちは Guava キャッシュを使った監視の仕組みを開発しました。この仕組みは、OOM (メモリ不足) を防ぐためにグラフのメモリ消費量を制限するとともに、インデックスが削除されたときや、セグメントマージで既存のセグメントが新しいセグメントにマージされたときに、グラフのメモリを解放します。また、メモリを効率よく管理できるよう、`totalLoadTime`、`evictionCount`、`hitCount`、`graphMemoryUsage` などのキャッシュのメトリクスを監視するための `stats` API も追加しました。メトリクスの一覧は [k-NN の設定](https://opensearch.org/docs/latest/search-plugins/knn/settings/)を参照してください。

## まとめ

k-NN の機能を使うと、スケーラブルで、分散構成を取れる、信頼性の高い類似検索の仕組みを構築できます。さらに、OpenSearch の充実した分析機能とクエリ機能を使って結果を改善することもできます。k-NN 検索の詳細は [k-NN](https://opensearch.org/docs/latest/search-plugins/knn/index/) のドキュメントを参照してください。開発への貢献に関心がある方は、[k-NN プラグインのリポジトリ](https://github.com/opensearch-project/k-NN)にアクセスしてください。
