---
title: "[翻訳] 最新の v2 neural sparse モデルで検索の効率と精度を向上する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "neuralsparse", "machinelearning", "search"]
publication_name: "opensearch"
published: true
published_at: 2024-08-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/neural-sparse-v2-models/

Neural sparse 検索は、[OpenSearch 2.11 で導入された](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)、効率のよい新しいセマンティック検索の手法です。スパースエンコーディングモデルはテキストを (トークン, 重み) のエントリに変換するので、OpenSearch は Lucene の転置インデックスを使ってインデックスを構築し、検索を実行できます。Neural sparse 検索は効率がよく、学習データと異なるドメイン (out-of-domain、OOD) にもよく汎化します。このたび、v2 シリーズの neural sparse モデルをリリースしました。

- **v2-distill モデル**: モデルのパラメータ数を **50% 削減**し、必要なメモリとコストを抑えます。取り込みのスループットは **GPU で 1.39 倍、CPU で 1.74 倍に向上**します。v2-distill のアーキテクチャは doc-only モードと bi-encoder モードの両方に対応しています。
- **v2-mini モデル**: モデルのパラメータ数を **75% 削減**し、こちらも必要なメモリとコストを抑えます。取り込みのスループットは **GPU で 1.74 倍、CPU で 4.18 倍に向上**します。v2-mini のアーキテクチャは doc-only モードに対応しています。

:::message
訳注: 原文では v2-distill の CPU での取り込みスループットを 1.74 倍としていますが、後述のベンチマーク結果と図では 1.58 倍です。
:::

さらに、v2 モデルはすべて**検索の関連性も向上**しています。以下の表で v1 モデルと v2 モデルの検索関連性を比較します。v2 モデルはすべて [OpenSearch](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#sparse-encoding-models) と [Hugging Face](https://huggingface.co/opensearch-project) の両方で利用できます。

| モデル | 検索時に推論が不要 | パラメータ数 | 平均 NDCG@10 |
|---|---|---|---|
| [opensearch-neural-sparse-encoding-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v1) | | 133M | 0.524 |
| [opensearch-neural-sparse-encoding-v2-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill) | | 67M | 0.528 |
| [opensearch-neural-sparse-encoding-doc-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v1) | ✔️ | 133M | 0.490 |
| [opensearch-neural-sparse-encoding-doc-v2-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill) | ✔️ | 67M | 0.504 |
| [opensearch-neural-sparse-encoding-doc-v2-mini](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-mini) | ✔️ | 23M | 0.497 |

## v1 シリーズから v2 シリーズへ

OpenSearch の v1 モデルから v2 モデルへの移行は、neural sparse 検索の機能にとって大きな前進です。

### v1 モデルの課題

Neural sparse 検索では、スパースエンコーディングモデルが重要な役割を担います。モデルはドキュメントのスコアリングとランキングに影響し、検索の関連性を直接左右するためです。また、モデルの推論速度は取り込みのスループットに影響し、bi-encoder モードではクライアント側の検索レイテンシにも影響します。OpenSearch で neural sparse 検索をリリースした際、doc-only モード用と bi-encoder モード用の 2 つの neural sparse モデルも公開しました。

v1 モデルの最大の課題はサイズの大きさです。v1 シリーズのモデルは BERT base モデルをベースにしており、これは 1 億 3,300 万パラメータを持つ 12 層の Transformer です。[`tas-b`](https://huggingface.co/sentence-transformers/msmarco-distilbert-base-tas-b) や [`all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) といった広く使われている密ベクトルのエンベディングモデルと比べると、v1 モデルの推論コストは 2〜4 倍になります。そのため v2 シリーズでは、検索精度を落とさずにモデルのパラメータ数を減らすことが必須でした。

### 異種の教師モデルのアンサンブルからの知識蒸留

ニューラルモデルの性能はパラメータ数と密接に関係しています。小さなアーキテクチャを使う場合、性能の低下を補うように学習アルゴリズムを改善しなければなりません。検索タスクでよく使われる手法として、**事前学習**と**知識蒸留**があります。

- **事前学習**: 特定のルールで構築されることが多い大規模なデータセットでモデルを学習させます。データセットの要素の例としては、ニュース記事の `(title, body)` のペアや、Q&A サイトの `(question, answer)` のペアがあります。事前学習によって、モデルの検索関連性と汎化性能が向上します。
- **知識蒸留**: 性能は高いものの、サイズの大きさや構造の複雑さのために効率の悪いモデルがあります。cross-encoder のリランカーがその例です。蒸留は、こうした教師モデルの知識をより小さなモデルに移すことで、高い性能を保ちながらこれらの欠点を取り除きます。

密ベクトルの検索モデル (dense retriever) は通常、Information Noise-Contrastive Estimation (InfoNCE) 損失を使って事前学習します。InfoNCE 損失は、密な表現の一貫性 (consistency) と一様性 (uniformity) を改善します。しかし、doc-only モードのスパースエンベディングでは、InfoNCE 損失を使っても密なモデルのような改善は得られないことが分かりました。スパースエンコーディングモデルの最適化には、知識蒸留の損失を使う方が有効です。ただし、大規模な事前学習に適した教師モデルを見つけるのは簡単ではありません。Siamese エンコーダーは一般に強力なモデルではなく、cross-encoder は大規模な事前学習データセットを処理するのに向いていません。そこで、密ベクトル検索とテキスト (スパース) 検索を組み合わせた[ハイブリッド検索](https://opensearch.org/blog/hybrid-search/)で性能が向上した結果を参考に、bi-encoder のスパース検索モデルと Siamese の密ベクトルモデルを組み合わせて強力な教師モデルを作ることにしました。このモデルは異なる種類の検索モデルの長所を併せ持ち、事前学習に使えるだけの効率もあります。学習手順の詳細は論文として公開する予定です。

知識蒸留を使った事前学習により、性能を落とさずにモデルのパラメータ数を減らせます。大規模なコーパス[^1]で事前学習を行った結果、**v2 シリーズのモデル**は**モデルのパラメータ数を大きく削減**しながら、**検索の関連性も向上**しました。doc-only モードと bi-encoder モードの両方に向けて distill-BERT ベースのモデル ([tas-b](https://huggingface.co/sentence-transformers/msmarco-distilbert-base-tas-b) と同程度のサイズ) を、doc-only モードに向けて miniLM ベースのモデル ([all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) と同程度のサイズ) をリリースしました。

## モデル推論の高速化

v2 モデルも引き続き Transformer アーキテクチャを採用しており、層の数と隠れ層の次元数を減らすことでパラメータ数を削減しています。その結果、小さくなった v2 モデルでは取り込みのスループットが上がり、検索のレイテンシが下がります。v2 モデルの取り込みと検索のベンチマークは、MS MARCO のパッセージ検索データセットを使い、r7a.8xlarge の Amazon Elastic Compute Cloud (Amazon EC2) インスタンス 3 ノードで構成した OpenSearch 2.16 クラスターで実施しました。

**GPU でのデプロイ**: Amazon SageMaker の GPU エンドポイントで neural sparse モデルをホストし、リモートコネクターで接続しました。デプロイのコード全体は[こちらの例](https://github.com/zhichao-aws/neural-search/blob/neural_sparse_sagemaker/neural_sparse_sagemaker_example/run.ipynb)を参照してください。モデルは **g5.xlarge** の GPU インスタンスでホストしました。

**CPU でのデプロイ**: モデルをクラスターの **3 ノードすべて**にデプロイしました。

これらの実験では、`sparse_encoding` 取り込みプロセッサーの `batch_size` を `2` に設定しました。取り込みには 20 クライアントを使い、Bulk API の平均取り込みスループットとクライアント側の p99 レイテンシを記録しました。

#### GPU でのリモートデプロイ

バルクサイズは 24 に設定しました。以下の図に実験結果を示します。v1 モデルと比べて、**v2-distill** モデルは**平均スループットが 1.39 倍**、**v2-mini** モデルは**平均スループットが 1.74 倍**になりました。

![](/images/neural-sparse-v2-models/663c7c8ec27c.png)

#### CPU でのローカルデプロイ

バルクサイズは 8 に設定しました。以下の図に示すとおり、v1 モデルと比べて、**v2-distill** モデルは**平均スループットが 1.58 倍**、**v2-mini** モデルは**平均スループットが 4.18 倍**になりました。

![](/images/neural-sparse-v2-models/efde3f5f8e98.png)

### 検索

これらの実験では、100 万件のドキュメントをインデックスに取り込み、20 クライアントで同時に検索を実行しました。クライアント側の検索とモデル推論の両方について p99 レイテンシを記録しました。検索性能は **bi-encoder** モードで測定しました。

#### GPU でのリモートデプロイ

以下の図に示すとおり、v1 モデルと比べて、**v2-distill** モデルは**クライアント側の検索レイテンシが 11.7%、モデル推論のレイテンシが 23% 減少**しました。

![](/images/neural-sparse-v2-models/89c47372ea6f.png)

#### CPU でのローカルデプロイ

以下の図に示すとおり、v1 モデルと比べて、**v2-distill** モデルは**クライアント側の検索レイテンシが 30.2%、モデル推論のレイテンシが 33.3% 減少**しました。

![](/images/neural-sparse-v2-models/faaf417f1a57.png)

## 検索関連性のベンチマーク

以前の[記事](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)で説明したテストと同様に、BEIR ベンチマークのサブセットでモデルの検索関連性を評価しました。検索関連性の結果を以下の表に示します。**v2 シリーズのモデルは、同じアーキテクチャの v1 モデルをすべて上回りました**。この結果から、異種の教師モデルからの蒸留は、InfoNCE 損失を使った事前学習よりも有効な手法だと言えます。

| モデル | 平均 | Trec-Covid | NFCorpus | NQ | HotpotQA | FiQA | ArguAna | Touche | DBPedia | SciDocs | FEVER | Climate FEVER | SciFact | Quora |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [opensearch-neural-sparse-encoding-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v1) | 0.524 | 0.771 | 0.360 | 0.553 | 0.697 | 0.376 | 0.508 | 0.278 | 0.447 | 0.164 | 0.821 | 0.263 | 0.723 | 0.856 |
| [opensearch-neural-sparse-encoding-v2-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill) | 0.528 | 0.775 | 0.347 | 0.561 | 0.685 | 0.374 | 0.551 | 0.278 | 0.435 | 0.173 | 0.849 | 0.249 | 0.722 | 0.863 |
| [opensearch-neural-sparse-encoding-doc-v1](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v1) | 0.490 | 0.707 | 0.352 | 0.521 | 0.677 | 0.344 | 0.461 | 0.294 | 0.412 | 0.154 | 0.743 | 0.202 | 0.716 | 0.788 |
| [opensearch-neural-sparse-encoding-doc-v2-distill](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill) | 0.504 | 0.690 | 0.343 | 0.528 | 0.675 | 0.357 | 0.496 | 0.287 | 0.418 | 0.166 | 0.818 | 0.224 | 0.715 | 0.841 |
| [opensearch-neural-sparse-encoding-doc-v2-mini](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-mini) | 0.497 | 0.709 | 0.336 | 0.510 | 0.666 | 0.338 | 0.480 | 0.285 | 0.407 | 0.164 | 0.812 | 0.216 | 0.699 | 0.837 |

## v2 モデルの登録とデプロイ

OpenSearch では[事前学習済みの v2 スパースエンコーディングモデル](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#sparse-encoding-models)を提供しています。検索モードによって、登録するモデルが異なります。

- **doc-only モード**では、取り込み用のスパースエンコーディングモデルと、検索用のトークナイザーを登録します。
- **bi-encoder モード**では、取り込みと検索の両方で使うスパースエンコーディングモデルを登録します。

セットアップ手順とチュートリアルの詳細は、[Neural sparse search](https://opensearch.org/docs/latest/search-plugins/neural-sparse-search/) を参照してください。

### doc-only モードでのモデルの登録とデプロイ

doc-only モードでモデルを登録してデプロイする手順は以下のとおりです。

1. 取り込み用のスパースエンコーディングモデルを登録してデプロイします。

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-distill",
  "version": "1.0.0",
  "model_format": "TORCH_SCRIPT"
}
```

2. 検索用のトークナイザーを登録してデプロイします。

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1",
  "version": "1.0.1",
  "model_format": "TORCH_SCRIPT"
}
```

3. Tasks API を呼び出して、モデルとトークナイザーのモデル ID を取得します。

```json
GET /_plugins/_ml/tasks/{task_id}
```

### bi-encoder モードでのモデルの登録とデプロイ

bi-encoder モードでモデルを登録してデプロイする手順は以下のとおりです。

1. 取り込みと検索に使うスパースエンコーディングモデルを登録してデプロイします。

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill",
  "version": "1.0.0",
  "model_format": "TORCH_SCRIPT"
}
```

2. Tasks API を呼び出して、スパースエンコーディングモデルのモデル ID を取得します。

```json
GET /_plugins/_ml/tasks/{task_id}
```

## 関連記事

Neural sparse 検索の詳細は、以下の過去の記事を参照してください。

- [Improving document retrieval with sparse semantic encoders](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders)
- [A deep dive into faster semantic sparse retrieval in OpenSearch 2.12](https://opensearch.org/blog/A-deep-dive-into-faster-semantic-sparse-retrieval-in-OS-2.12)
- [Introducing the neural sparse two-phase algorithm](https://opensearch.org/blog/Introducing-a-neural-sparse-two-phase-algorithm)

[^1]: 事前学習には、sentence transformer の[学習データ](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2#training-data)の一部を選んで使いました。ゼロショットの評価環境を保つため、BEIR にも含まれるデータは取り除いています。
