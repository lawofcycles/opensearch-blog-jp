---
title: "[翻訳] Neural sparse モデルが Hugging Face Sentence Transformers で利用可能に"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "neuralsparse", "huggingface", "sentencetransformers", "python"]
publication_name: "opensearch"
published: true
published_at: 2025-07-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/neural-sparse-models-are-now-available-in-hugging-face-sentence-transformers/

OpenSearch の neural sparse 検索は、Transformer モデルを使ってテキストを疎なトークンと重みのペアに変換します。セマンティック検索の能力と、効率のよい転置インデックスを組み合わせた方式です。高い検索精度を低いレイテンシと少ないリソース消費で実現できるため、密ベクトル検索に代わるスケーラブルな選択肢になります。inference-free モードではクエリのエンコードにかかる処理が不要になり、検索を非常に高速に実行できます。この効率的な検索のために、OpenSearch はスパース検索向けの最先端の事前学習済みモデルを提供しています。これらのモデルは [BEIR](https://github.com/beir-cellar/beir) ベンチマークで常に上位に入っており、Hugging Face での累計ダウンロード数は **1,000 万回**を超えています。

[Sentence Transformers](https://github.com/UKPLab/sentence-transformers) (SBERT とも呼ばれます) は、[UKPLab](https://www.tu-darmstadt.de/) が開発し [Hugging Face](https://huggingface.co/) がメンテナンスしている Python フレームワークです。文、段落、画像から意味を反映したエンベディングを生成するために作られました。現在はセマンティック検索、クラスタリング、言い換え文の抽出 (paraphrase mining)、検索拡張生成 (RAG) といった自然言語処理 (NLP) のタスクで広く使われています。

OpenSearch と Hugging Face の共同作業により、neural sparse モデルが Sentence Transformers ライブラリで利用できるようになりました。同じフレームワークの中で、文を疎ベクトルにエンコードできます。この取り組みによって、OpenSearch は密ベクトルと疎ベクトルの両方の操作に対応した、公式サポートのベクトル検索エンジンになりました。

![OpenSearch と Hugging Face の Sparse Encoding を告知する画像](/images/neural-sparse-models-are-now-available-in-hugging/fe71beae4e43.png)

## Sentence Transformers で neural sparse モデルを使う方法

密なエンベディングモデルと比べて、スパースモデルは構造が複雑です。ベクトルを疎にするための後処理レイヤーが必要で、OpenSearch で扱える形にするにはテンソルからマップへの複雑な変換も必要です。こうした要因が重なり、Python で neural sparse モデルを使ったりデプロイしたりするハードルが上がっていました。

Sentence Transformers を使うと、この作業を簡単に進められます。Sentence Transformers は、bi-encoder モードや doc-only (inference-free) モードといった設定や活性化関数など、OpenSearch の neural sparse モデルのエンコードの詳細を内部で処理します。そのため、1〜2 行のコードでモデルを初期化してテキストをエンコードできます。

Sentence Transformers ライブラリで neural sparse モデルを使い始めるには、以下の手順で行います。

### ステップ 1: Python の依存ライブラリをインストールする

まず、必要な Python ライブラリをインストールします。

```bash
pip install sentence-transformers==5.0.0
```

### ステップ 2: neural sparse モデルを初期化する

`SparseEncoder` クラスをインポートし、事前学習済みモデルを読み込みます。そのほかのモデルは OpenSearch の [Hugging Face リポジトリ](https://huggingface.co/opensearch-project)にあります。

```python
# Here we initialize a model directly from model_id.
# All settings like inference-free and l0 activation are bind with model_id and handled silently.
from sentence_transformers.sparse_encoder import SparseEncoder
sparse_model = SparseEncoder("opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte", trust_remote_code=True)
```

### ステップ 3: モデルでエンコードする

モデルを使ってクエリとドキュメントをエンコードします。エンコードによって、テキストはトークンと重みからなる疎な形式に変換されます。

#### クエリをエンコードする

クエリをエンコードするには、以下のコードを使います。

```python
# First, use the encode method to convert text to torch.sparse_coo tensor (it's inference-free here)
# Then, use the decode method to convert torch.sparse_coo tensor to (token, weight) pairs
query_tensor = sparse_model.encode_query("What's the weather in ny now?")
query_embedding = sparse_model.decode(query_tensor)
print(dict(query_embedding))
```

**出力例:**

```python
# this format is compatible with OpenSearch index and search
{
    "ny": 5.772862434387207,
    "weather": 4.568415641784668,
    "now": 3.5895495414733887,
    "?": 3.331254720687866,
    "what": 2.7698843479156494,
    "'": 1.5750715732574463,
    "s": 1.4272583723068237,
    "in": 0.49892646074295044,
    "the": 0.1353016495704651,
}
```

#### ドキュメントをエンコードする

ドキュメントも同じ方法でエンコードできます。必要に応じて、出力を重みの大きいトークンだけに絞ることもできます。

```python
# First, use the encode method to convert text to torch.sparse_coo tensor
# Then, use the decode method to convert torch.sparse_coo tensor to (token, weight) pairs and obtain tokens with top-10 weights
doc_tensor = sparse_model.encode_document("Currently New York is rainy.")
doc_embedding = sparse_model.decode(doc_tensor, top_k=10)
print(dict(doc_embedding))
```

**出力例:**

```python
# this format is compatible with OpenSearch index and search
{
    'weather': 1.0386661291122437,
    'york': 1.0295677185058594,
    'ny': 0.9702811241149902,
    'rain': 0.9549840092658997,
    'rainy': 0.9479081630706787,
    'nyc': 0.8448441624641418,
    'new': 0.687921404838562,
    'raining': 0.6790128350257874,
    'current': 0.6762210130691528,
    'wet': 0.6448971629142761
}
```

### ステップ 5: OpenSearch と連携する

Sentence Transformers で得たスパースエンベディングは、そのまま OpenSearch でインデックスして検索できます。出力形式は OpenSearch の neural sparse 検索と完全に互換性があります。

詳しい手順は [OpenSearch のドキュメント](https://docs.opensearch.org/docs/latest/vector-search/ai-search/neural-sparse-with-raw-vectors/)を参照してください。

以下のエンベディングの種類ごとに、サンプルスクリプトも用意されています。

- [スパースエンベディング](https://github.com/UKPLab/sentence-transformers/blob/master/examples/sparse_encoder/applications/semantic_search/semantic_search_opensearch.py)
- [密なエンベディング](https://github.com/UKPLab/sentence-transformers/blob/master/examples/sentence_transformer/applications/semantic-search/semantic_search_nq_opensearch.py)

## Sentence Transformers の inference-free モデルへの OpenSearch の貢献

OpenSearch は学習型スパース検索 (learned sparse retrieval) の技術開発を進めています。OpenSearch による inference-free スパースエンコーダーの研究[^1][^2]は、業界の標準的な手法として採用が広がっています。以下の手法が Sentence Transformers ライブラリに統合され、より多くの人が使えるようになりました。

### IDF-aware penalty: 関連性と効率の向上

従来のスパース検索モデルは、学習時にすべてのトークンへ一律のペナルティを課しており、単語ごとに重要度が異なることを考慮していませんでした。この制約に対処するため、OpenSearch の研究者は IDF-aware penalty[^1] を考案しました。これはトークンの出現頻度に反比例してペナルティの強さを調整する手法です。

この改良により、inference-free のスパース検索モデルはゼロショット検索でベースラインを大きく上回ります。IDF-aware penalty は転置インデックス上の平均 FLOPs を減らし、検索効率も向上させます。さらに重要な点として、この改良は [2 フェーズ検索](https://opensearch.org/blog/Introducing-a-neural-sparse-two-phase-algorithm)の手法を実装するための前提条件になっています。OpenSearch が公開しているすべての inference-free モデル[^3]に、この改良が組み込まれています。

#### Sentence Transformers で IDF-aware penalty を適用する方法

IDF-aware の改良は、Sentence Transformers の[モジュール](https://github.com/UKPLab/sentence-transformers/blob/v5.0-release/sentence_transformers/sparse_encoder/models/SparseStaticEmbedding.py)として実装されています。このモジュールをモデルの構成に組み込むと、IDF-aware の改良を取り入れた inference-free スパースモデルを作成できます。以下のコード例のように、ドキュメントエンコーダーとルーターを設定する必要があります。

```python
from sentence_transformers import SparseEncoder, models
from sentence_transformers.sparse_encoder.models import SparseStaticEmbedding, MLMTransformer, SpladePooling
doc_encoder = MLMTransformer(model_id)
router = models.Router(
    {
        "query": [
            SparseStaticEmbedding.from_json(
                model_id,
                tokenizer=doc_encoder.tokenizer,
                frozen=True,
            ),
        ],
        "document": [
            doc_encoder,
            SpladePooling(),
        ],
    }
)
sparse_model = SparseEncoder(
    modules=[router],
    similarity_fn_name="dot",
)
```

### ℓ0 に着想を得たスパース化: スパース検索の前進

inference-free の検索モデルでは、スパース性と関連性のバランスを最適に保つことが長年の課題でした。OpenSearch はこの課題に対して、ℓ0 に着想を得た 2 つの新しいスパース化の手法[^2] (SIGIR 2025 採択) を開発しました。1 つ目の ℓ0 mask loss は、すでに十分に疎なドキュメントをそれ以上の正則化の対象から外します。2 つ目の ℓ0 Approximation Activation は、対数変換を使って活性値の低いトークンへのペナルティを変えます。

これらの ℓ0 に着想を得た手法を使ったモデルは、高い性能を示しつつ、効率とスパース性も大きく向上させています。ℓ0 mask loss を使うと、FLOPS の lambda ハイパーパラメータを何度も試行錯誤して調整する必要がなくなり、学習の手順も簡単になります。OpenSearch の [doc-v3-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill) モデルと [doc-v3-gte](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte) モデルにはこれらの改良が組み込まれており、最先端の性能を達成しています。

#### Sentence Transformers で ℓ0 に着想を得たスパース化を適用する方法

[ℓ0 mask loss](https://github.com/UKPLab/sentence-transformers/blob/14afc4b6681f0b83bded05fe91a8fd3320d453f9/sentence_transformers/sparse_encoder/losses/FlopsLoss.py#L24) と [ℓ0 Approximation Activation](https://github.com/UKPLab/sentence-transformers/blob/14afc4b6681f0b83bded05fe91a8fd3320d453f9/sentence_transformers/sparse_encoder/models/SpladePooling.py#L34) は、どちらも Sentence Transformers のモデルと学習パイプラインに統合されています。以下のパラメータを設定するだけで、これらの手法を導入できます。

```python
# ℓ0 Mask Loss use threshold 150
from sentence_transformers.sparse_encoder.losses import FlopsLoss
loss = FlopsLoss(model, threshold=150)
# ℓ0 Approximation Activation
from sentence_transformers.sparse_encoder.models import SpladePooling
pooling = SpladePooling(activation_function="log1p_relu")
```

## 関連情報

neural sparse 検索の詳細は、以下の過去の記事を参照してください。

- [Improving document retrieval with sparse semantic encoders](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders)
- [A deep dive into faster semantic sparse retrieval in OpenSearch 2.12](https://opensearch.org/blog/A-deep-dive-into-faster-semantic-sparse-retrieval-in-OS-2.12/)
- [Introducing the neural sparse two-phase algorithm](https://opensearch.org/blog/Introducing-a-neural-sparse-two-phase-algorithm)
- [Advancing search quality and inference speed with v2 series neural sparse models](https://opensearch.org/blog/neural-sparse-v2-models)

## 参考文献

[^1]: Geng, Z., Ru, D., & Yang, Y. (2024). Towards Competitive Search Relevance For Inference-Free Learned Sparse Retrievers. https://arxiv.org/pdf/2411.04403

[^2]: Shen, X., Geng, Z., & Yang, Y. (2025). Exploring ℓ0 Sparsification for Inference-free Sparse Retrievers. SIGIR 2025. https://arxiv.org/pdf/2504.14839

[^3]: 利用可能なモデル: [doc-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v1), [doc-v2-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill), [doc-v2-mini](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-mini), [doc-v3-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill), [doc-v3-gte](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte), [multilingual-doc-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-multilingual-v1)
