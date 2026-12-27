---
title: "[翻訳] OpenSearch 2.10 で一般提供開始となったハイブリッド検索で検索の関連性を高める"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "hybridsearch", "semanticsearch", "neuralsearch", "search"]
publication_name: "opensearch"
published: true
published_at: 2023-10-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/hybrid-search/

以前の [ブログ記事](https://opensearch.org/blog/semantic-science-benchmarks) では、Amazon の科学者とエンジニアのグループが、キーワードベースの検索と密ベクトル検索を組み合わせて検索の関連性を高める方法を紹介しました。OpenSearch 2.10 では、クエリの関連性スコアを正規化して組み合わせるハイブリッド検索を使って、検索の関連性を調整できるようになりました。本記事では、ハイブリッド検索とは何か、どのように使うのかを説明します。あわせて、ハイブリッド検索によって検索の関連性が向上することを示す [ベンチマーク結果](#スコアの精度と性能のベンチマーク) も紹介します。

## テキスト検索とセマンティック検索の組み合わせ

OpenSearch の検索エンジンは、テキスト検索 (lexical search) とセマンティック検索の両方をサポートしています。どちらの手法にも長所と短所があるため、両者を組み合わせて互いの弱点を補おうと考えるのは自然なことです。

ただし、それぞれの検索が返すスコアを単純に算術的に組み合わせる素朴なやり方はうまくいきません。理由は以下のとおりです。

- クエリの種類によってスコアのスケールが異なります。たとえば、全文検索の `match` クエリのスコアは任意の正の値を取りますが、`knn` クエリや `neural-search` クエリのスコアは通常 0.0 から 1.0 の範囲に収まります。
- OpenSearch は通常、シャード単位でスコアを計算します。しかし、すべてのシャードから集まったスコアをグローバルに正規化する処理は別途必要です。

## 素朴なアプローチ

OpenSearch 2.10 より前は、[複合クエリ](https://opensearch.org/docs/latest/query-dsl/compound/index/) のいずれかを使ってテキスト検索とニューラル検索の結果を組み合わせることはできました。しかし、この方法はうまく機能しません。

その理由を説明するために、シカゴの鉄道システム「L」の駅である [Washington/Wells 駅](https://en.wikipedia.org/wiki/Washington/Wells_station) の画像を、画像データベースから検索する場面を考えます。まずはテキスト「Washington Wells station」で検索することにして、`neural` クエリと `match` クエリを Boolean クエリの句として組み合わせるとします。

```json
"query": {
    "bool": {
      "should": [
        {
          "match": {
            "text": {
              "query": "Washington Wells station"
            }
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "Washington Wells station",
              "model_id": "3JjYbIoBkdmQ3A_J4qB6",
              "k": 100
            }
          }
        }
      ]
    }
  }
```

この例では、`match` クエリのスコアは [8.002, 11.999] の範囲、`neural` クエリのスコアは [0.014, 0.016] の範囲にあります。そのため、`match` クエリのスコアが `neural` クエリのスコアを圧倒します。その結果、`neural` クエリは最終スコア ([8.019, 11.999] の範囲) にほとんど影響を与えません。以下の図を見ると、Boolean クエリの結果 (右) は BM25 の `match` クエリの結果 (中央) と同じで、`neural` クエリ (左) でヒットした結果が 1 件も含まれていないことがわかります。

![](/images/hybrid-search/a33a3ffe1aae.png)

ニューラルクエリを他の複合クエリと組み合わせた場合も、スケールの違いが原因で同じ問題が起こります。

理想的な検索結果では、BM25 クエリで最初にヒットした結果 (Washington/Wells 駅) が先頭に来て、その後に他の駅が続くはずです。

## ハイブリッド検索によるクエリ句の組み合わせ

素朴なアプローチの問題点を振り返ると、スコアのスケールがクエリごとに異なることと、あるシャードが他のシャードの結果を知らないことの 2 つでした。1 つ目の問題はスコアの正規化で、2 つ目の問題はすべてのシャードのスコアを組み合わせることで解決できます。そのためには、複数のクエリ (この例ではテキスト検索とニューラルクエリ) を個別に実行し、シャード単位のクエリ結果を収集するクエリタイプが必要です。すべてのシャードのクエリ結果を 1 か所に集め、クエリごとに正規化してから、最終的な 1 つのリストに統合します。これがまさに [ハイブリッドクエリ検索の RFC](https://github.com/opensearch-project/neural-search/issues/126) で提案した内容です。

大まかに言うと、ハイブリッド検索は以下の 2 つの主要な要素で構成されます。

- **ハイブリッドクエリ** は、複数の個別クエリを定義して実行し、各シャードから結果を収集する手段を提供します。
- **正規化プロセッサ** は検索パイプラインの一部で、コーディネーターノードですべてのシャードの結果を収集し、クエリごとにスコアを正規化したうえで、最終結果に統合します。

以下の図に、ハイブリッド検索の動作の概要を示します。クエリフェーズでは、コーディネーターノードが複数のデータノードにクエリを送り、各データノードで結果が収集されます。クエリフェーズが終わると、正規化プロセッサがすべてのクエリとすべてのノードの結果を正規化して組み合わせます。統合した結果はフェッチフェーズに渡され、そこでドキュメントの内容が取得されます。

![](/images/hybrid-search/bf1cad5e4315.png)

ハイブリッド検索の動作は、Washington/Wells 駅の画像検索で確認できます。

```json
"query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "text": {
              "query": "Washington Wells station"
            }
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "Washington Wells station",
              "model_id": "3JjYbIoBkdmQ3A_J4qB6",
              "k": 5
            }
          }
        }
      ]
    }
  }
```

以下の図に、ハイブリッドクエリの結果を示します。BM25 クエリで最も関連性の高い結果 (Washington/Wells 駅の画像) と、ニューラルクエリで最も関連性の高い結果 (他の駅の画像) の両方が含まれています。

![](/images/hybrid-search/38de7ea8a806.png)

## ハイブリッドクエリの使い方

ハイブリッド検索は OpenSearch 2.10 で一般提供 (GA) となっており、追加の設定は必要ありません。

ハイブリッド検索を使う前に、正規化プロセッサを含む検索パイプラインを作成する必要があります。

```json
PUT /_search/pipeline/norm-pipeline
{
  "description": "Post-processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "l2"
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      }
    }
  ]
}
```

正規化プロセッサは以下の手法をサポートしています。

- スコアの正規化: `min-max` と `l2`
- スコアの組み合わせ: `arithmetic mean` (算術平均)、`geometric mean` (幾何平均)、`harmonic mean` (調和平均)

スコアの組み合わせには追加のパラメータを指定でき、クエリ句ごとの重みを定義できます。また、要件に応じて正規化プロセッサの設定が異なる検索パイプラインを複数作成することもできます。サポートされている手法とその定義の詳細については、[Normalization processor](https://opensearch.org/docs/latest/search-plugins/search-pipelines/normalization-processor/) を参照してください。

ハイブリッドクエリを実行するには、以下の構文を使います。

```json
POST my_index/_search?search_pipeline=<search_pipeline>
{
   "query": {
     "hybrid": [
         {}, // First Query
         {}, // Second Query
         ... // Other Queries
     ] 
   }
}
```

たとえば、以下のハイブリッドクエリは、同じテキストを検索する `match` クエリと `neural` クエリを組み合わせています。

```json
POST my_index/_search?search_pipeline=norm-pipeline
{
  "_source": {
    "exclude": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "title_key": {
              "query": "Do Cholesterol Statin Drugs Cause Breast Cancer"
            }
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "Do Cholesterol Statin Drugs Cause Breast Cancer",
              "model_id": "1234567890",
              "k": 100
            }
          }
        }
      ]
    }
  },
  "size": 10
}
```

ハイブリッド検索の詳細と使用例については、[Hybrid query](https://opensearch.org/docs/latest/query-dsl/compound/hybrid/) を参照してください。

## スコアの精度と性能のベンチマーク

ハイブリッド検索のスコアの精度と性能を測定するために、さまざまなドメインにまたがり、クエリ数やドキュメント長などの主要なパラメータが異なる 7 つのデータセットを選びました。[以前のブログ記事](https://opensearch.org/blog/semantic-science-benchmarks) と同じデータセットでベンチマークを実施したので、以前の結果をベースラインとして使えました。

ハイブリッドクエリは、ニューラル検索クエリとテキスト検索の `match` クエリの 2 つを組み合わせて構成しました。

ニューラルクエリについては、[ニューラル検索のデータ取り込み](https://opensearch.org/docs/latest/search-plugins/neural-search/#ingest-data-with-neural-search) の機能を使ってテキスト埋め込みを生成しました。埋め込みの生成と検索クエリの実行には、事前学習済みの Transformer とファインチューニングした Transformer を使いました。k-NN 検索の HNSW アルゴリズムでは k = 100 を使いました。

テキスト検索には、アナライザーを 1 つ (`english`) 設定したテキストフィールドを使いました。

クラスタは、`r5.8xlarge` のデータノード 3 台と `c4.2xlarge` のリーダーノード 1 台で構成しました。

ベンチマークに使ったスクリプトはすべて [こちらのリポジトリ](https://github.com/martin-gaievski/info-retrieval-test/tree/score-normalization-combination-testing) にあります。

### スコアの精度の結果

スコアの精度の測定には、検索の関連性の指標として広く使われている [nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain) を選びました。以下の表にベンチマーク結果を示します。

| | BM25 | **TAS-B** | 理論上のベースライン | ハイブリッドクエリ | ファインチューニングした Transformer | 理論上のベースライン (ファインチューニング) | ハイブリッドクエリ (ファインチューニング) |
|---|---|---|---|---|---|---|---|
| NFCorpus | 0.3208 | 0.3155 | 0.357 | 0.3293 | 0.301 | 0.37 | 0.3433 |
| Trec-Covid | 0.6789 | 0.4986 | 0.731 | 0.7376 | 0.577 | 0.79 | 0.765 |
| Scidocs | 0.165 | 0.149 | 0.17 | 0.173 | 0.154 | 0.184 | 0.1808 |
| Quora | 0.789 | 0.835 | 0.847 | 0.8649 | 0.855 | 0.874 | 0.8742 |
| Amazon ESCI | 0.081 | 0.071 | 0.088 | 0.088 | 0.074 | 0.091 | 0.0913 |
| DBPedia | 0.313 | 0.384 | 0.395 | 0.391 | 0.342 | 0.392 | 0.3742 |
| FiQA | 0.254 | 0.3 | 0.289 | 0.3054 | 0.314 | 0.364 | 0.3383 |
| **BM25 に対する平均変化率** | | **-6.97%** | **7.85%** | **8.12%** | **-2.34%** | **14.77%** | **12.08%** |

### 性能の結果

性能のベンチマークでは、サーバー上でクエリの処理にかかった時間をミリ秒単位で測定しました。以下の表にベンチマーク結果を示します。

| | p50 Boolean クエリ (ベースライン) | p50 ハイブリッドクエリ | p50 差 (ms) | p90 Boolean クエリ (ベースライン) | p90 ハイブリッドクエリ | p90 差 (ms) | p99 Boolean クエリ (ベースライン) | p99 ハイブリッドクエリ | p99 差 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| NFCorpus | 35.1 | 37 | 1.9 | 53 | 54 | 1 | 60.8 | 62.3 | 1.5 |
| Trec-Covid | 58.1 | 61.6 | 3.5 | 66.4 | 70 | 3.6 | 70.5 | 74.6 | 4.1 |
| Scidocs | 54.9 | 57 | 2.1 | 66.4 | 68.6 | 2.2 | 81.3 | 83.2 | 1.9 |
| Quora | 61 | 69 | 8 | 69 | 78 | 9 | 73.4 | 84 | 10.6 |
| Amazon ESCI | 49 | 50 | 1 | 58 | 59.4 | 1.4 | 67 | 70 | 3 |
| DBPedia | 100.8 | 107.7 | 6.9 | 117 | 130.9 | 13.9 | 129.8 | 150.2 | 20.4 |
| FiQA | 53.9 | 56.9 | 3 | 61.9 | 65 | 3.1 | 64 | 67.7 | 3.7 |
| **Boolean クエリに対する変化率** | | | **6.40%** | | | **6.96%** | | | **8.27%** |

上の表のとおり、ハイブリッド検索は、キーワード検索と比べて結果の品質を 8〜12% 向上させ、自然言語検索と比べて 15% 向上させます。一方で、同じ内部クエリを実行する場合、ハイブリッドクエリのレイテンシは Boolean クエリより 6〜8% 増加します。

実験の結果から、スコアの関連性がどの程度向上するかは、サンプリングするデータのサイズに左右されることがわかりました。たとえば、`size` が [100 .. 200] の範囲のときに最も良い結果が得られ、それより大きな `size` では関連性は向上せず、レイテンシが悪化するだけでした。

## まとめ

本記事では一連の実験を通じて、ハイブリッド検索が理論上の期待値に非常に近い結果を出し、ほとんどの場合で個別のクエリ単体よりも良い結果になることを示しました。ハイブリッド検索ではレイテンシがある程度増加しますが、この点は今後のバージョンで改善する予定です (改善の進捗は [こちらの GitHub issue](https://github.com/opensearch-project/neural-search/issues/279) で確認できます)。

データセットごとにパラメータは異なり、データセットによってはハイブリッド検索で必ずしも結果が改善するとは限らない点に注意してください。逆に、ニューラル検索で `k` の値を大きくしたり、別の `space_type` を選んだりするなど、パラメータを変えて試すことで結果が良くなる場合もあります。

ほとんどのデータセットに当てはまる結論として、以下が得られました。

- セマンティック検索では、正規化を使ったハイブリッドクエリのほうが、ニューラル検索やテキスト検索を単体で使うよりも良い結果になります。
- スコアの正規化に `min-max`、スコアの組み合わせに `arithmetic_mean` を使う組み合わせが、他の手法と比べて最も良い結果になります。
- ほとんどの場合、k-NN データ型の `k` の値を大きくすると、ある値までは結果が良くなりますが、それを超えると関連性は向上しなくなります。また、`k` の値が大きいほど検索のレイテンシが増加します。私たちの観察では、`k` は 100 から 200 の間で選ぶのが良いと考えています。
- k-NN ベクトルフィールドのスペースタイプに `innerproduct` を指定したときに最も良い結果が得られました。これは、使用したモデルが内積の類似度関数で学習されていたためと考えられます。
- 検索の関連性の向上に伴ってレイテンシは 6〜8% 増加しますが、ほとんどの場合は許容範囲内です。

全体として、実験の結果、ハイブリッド検索は [以前のブログ記事](https://opensearch.org/blog/semantic-science-benchmarks) でサイエンスチームが示した結果に非常に近い結果を出しました。したがって、その記事の [結論](https://opensearch.org/blog/semantic-science-benchmarks/#section-5-strengths-and-limitations) はすべてハイブリッド検索にも当てはまります。

## 今後の予定

ハイブリッド検索にはいくつかの改善点が見つかっており、今後の OpenSearch のバージョンで対応する予定です。短期的には、ハイブリッドクエリを構成する個別のクエリを、順番にではなく並列に実行して性能を改善するところから始めるのが良いと考えています。特に、すべての内部クエリの実行時間が同程度の場合、これによりレイテンシは大きく改善するはずです。

今後のバージョンでは、以下の改善を検討しています。

- 個別クエリの並列実行 ([issue #279](https://github.com/opensearch-project/neural-search/issues/279) と [issue #281](https://github.com/opensearch-project/neural-search/issues/281) を参照)。
- 正規化プロセッサに設定オプションとパラメータを追加し、統合結果をより細かく制御できるようにすること。たとえば、結果として返すドキュメントに必要な最小スコアを指定できるようにすれば、スコアの低いヒットを返さずに済みます ([issue #299](https://github.com/opensearch-project/neural-search/issues/299) を参照)。
- 結果のページネーションのサポート ([issue #280](https://github.com/opensearch-project/neural-search/issues/280) を参照)。
- ハイブリッドクエリ句でのフィルタのサポート ([issue #282](https://github.com/opensearch-project/neural-search/issues/281) を参照)。現在も内部クエリごとに個別にフィルタを定義できますが、すべての内部クエリに同じフィルタ条件を指定するのは最適な方法ではありません。
- より大規模なデータセットでのベンチマーク結果を追加し、さまざまな構成でハイブリッド検索を使うときの推奨事項を提示できるようにすること。

## データセットの統計情報

以下の表に、ベンチマークに使ったテストデータセットの詳細を示します。

| データセット | 平均クエリ長 | クエリ長の中央値 | 平均パッセージ長 | パッセージ長の中央値 | パッセージ数 | テストクエリ数 |
|---|---|---|---|---|---|---|
| NFCorpus | 3.29 | 2 | 22.098 | 224 | 3633 | 323 |
| Trec-Covid | 10.6 | 10 | 148.64 | 155 | 171332 | 50 |
| Scidocs | 9.44 | 9 | 167.24 | 151 | 25657 | 1000 |
| Quora | 9.531 | 9 | 11.46 | 10 | 522931 | 10000 |
| Amazon ESCI | 3.89 | 4 | 179.87 | 137 | 482105 | 8956 |
| DBPedia | 5.54 | 5 | 46.89 | 47 | 4635922 | 400 |
| FiQA | 10.94 | 10 | 132.9 | 90 | 57638 | 648 |

## 参考文献

1. *The ABCs of semantic search in OpenSearch: Architectures, benchmarks, and combination strategies*. https://opensearch.org/blog/semantic-science-benchmarks
2. *[RFC] High Level Approach and Design For Normalization and Score Combination*. https://github.com/opensearch-project/neural-search/issues/126
3. *Building a semantic search engine in OpenSearch*. https://opensearch.org/blog/semantic-search-solutions/
4. *An Analysis of Fusion Functions for Hybrid Retrieval*. https://arxiv.org/abs/2210.11934
5. *Beir benchmarking for Information Retrieval*. https://github.com/beir-cellar/beir
