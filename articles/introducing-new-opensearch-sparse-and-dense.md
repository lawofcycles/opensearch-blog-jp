---
title: "[翻訳] OpenSearch の新しいスパース検索モデルと密ベクトル検索モデル"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "neuralsparse", "vectorsearch", "embedding", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2026-11-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-new-opensearch-sparse-and-dense-retrieval-models/

:::message
**TL;DR:** **`opensearch-neural-sparse-encoding-asym-v1`** は、パラメータ数 41M の小さなクエリエンコーダーと 137M の大きなドキュメントエンコーダーを組み合わせたモデルです。BEIR-13 で NDCG@10 が 0.555 に達し、GPU なしで CPU の 1 スレッドを使ってクエリを 26.9 ms でエンコードします。クエリエンコーダーを実行するスパースモデルの中では、検索時の FLOPS が最も小さいモデルです。
:::

OpenSearch は、セマンティック検索の機能を広げるために、オープンウェイトのモデルを 2 つ新たに公開しました。1 つは推論の負荷が小さいニューラルスパースモデルの `opensearch-neural-sparse-encoding-asym-v1`、もう 1 つは OpenSearch Project が初めて自ら学習させた密ベクトル埋め込みモデルの `opensearch-neural-embed-v1` です。どちらのモデルも [Hugging Face](https://huggingface.co/opensearch-project) で公開しています。

この 2 つのモデルは、互いを補い合う 2 つのセマンティック検索の方式をそれぞれ前進させます。

- **密ベクトル検索 (dense vector search)** は、テキストを固定長の埋め込みベクトルにエンコードし、[k-NN インデックス](https://docs.opensearch.org/latest/vector-search/)を使ってドキュメントを検索します。
- **ニューラルスパース検索 (neural sparse search)** は、テキストをトークンと重みの組にエンコードします。OpenSearch はこれを Lucene の転置インデックスで効率よくインデックス化し、検索できます。

[OpenSearch 2.11](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/) でニューラルスパース検索を導入して以来、私たちは [v2 シリーズ](https://opensearch.org/blog/neural-sparse-v2-models/)から [v3 シリーズ](https://opensearch.org/blog/advancing-search-with-opensearch-v3-neural-sparse-models-and-a-multilingual-retrieval-model/)まで、何世代ものスパースモデルを開発・公開してきました。世代を重ねるごとに、モデルの効率と検索の関連性は向上しています。一方で密ベクトル検索については、これまで OpenSearch のユーザーはオープンソースコミュニティが公開している[事前学習済み埋め込みモデル](https://docs.opensearch.org/latest/ml-commons-plugin/pretrained-models/)に頼ってきました。

今回の 2 つのモデルによって、OpenSearch Project の取り組みは両方の検索方式に広がります。

- [`opensearch-neural-sparse-encoding-asym-v1`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-asym-v1): 小さなクエリエンコーダーと大きなドキュメントエンコーダーを組み合わせた、推論の負荷が小さい非対称型のニューラルスパースモデルです。MTEB BEIR ベンチマークで、パラメータ数 256M 未満のスパースモデルの中で 2 位です。クエリエンコーダーを実行するスパースモデルの中では、検索時の FLOPS が最も小さくなります。CPU の 1 スレッドでクエリを 26.9 ms でエンコードします。
- [`opensearch-neural-embed-v1`](https://huggingface.co/opensearch-project/opensearch-neural-embed-v1): OpenSearch Project が初めて学習させたオープンウェイトの密ベクトル埋め込みモデルです。ラベル付きデータを使わずに学習しています。MTEB BEIR ベンチマークではパラメータ数 10 億未満のシングルベクトル密モデルの中で 1 位、MTEB(eng, v2) ではパラメータ数 10 億未満のモデルの中で 2 位です。

以下の表に 2 つのモデルの概要を示します。

| モデル | 種類 | パラメータ数 | BEIR-13 NDCG@10 |
|---|---|---|---|
| [`opensearch-neural-sparse-encoding-asym-v1`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-asym-v1) | スパース (非対称) | 41M (クエリ) + 137M (ドキュメント) | 0.555 |
| [`opensearch-neural-embed-v1`](https://huggingface.co/opensearch-project/opensearch-neural-embed-v1) | 密ベクトル (2,048 次元) | 598M | 0.608 |

## opensearch-neural-sparse-encoding-asym-v1

`opensearch-neural-sparse-encoding-asym-v1` (以下 `asym-v1`) モデルは、検索のレイテンシを抑えるための小さなクエリエンコーダーと、インデックス作成に使う大きなドキュメントエンコーダーを持ちます。

### doc-only モードと bi-encoder モードから非対称エンコーディングへ

これまで OpenSearch のニューラルスパースモデルは、2 つのエンコーディングモードをサポートしてきました。

- **bi-encoder モード**: 同じモデルでドキュメントとクエリの両方をエンコードします。検索の関連性は高いものの、検索時にフルサイズのモデルを実行する必要があります。
- **doc-only モード**: モデルでエンコードするのはドキュメントだけで、クエリはトークン化するだけです。検索時にモデルの推論が不要なので、検索レイテンシは BM25 と同程度です。ただし、検索の関連性は一般に bi-encoder モードより低くなります。

新しい `asym-v1` モデルは、3 つ目の方式として**非対称エンコーディング (asymmetric encoding)** を導入します。この方式では、検索時の推論の負荷を小さく抑えられます。

`asym-v1` モデルは、**小さなクエリエンコーダー**と**大きなドキュメントエンコーダー**を組み合わせた 2 タワー構成 (two-tower architecture) を採用しています。

- クエリエンコーダーは `bert-medium` をベースにしており、パラメータ数は 41M です。
- ドキュメントエンコーダーは `GTE` をベースにしており、パラメータ数は 137M です。

ドキュメントエンコーダーはインデックス作成時にオフラインで実行するので、そのサイズは検索レイテンシに影響しません。検索時に実行するのは小さい方のクエリエンコーダーだけです。このクエリエンコーダーはクエリの意味を落とさずに推論コストを低く抑えており、GPU を使わずに CPU の 1 スレッドでクエリを **26.9 ms (p50)** でエンコードします。

どちらのエンコーダーも、テキストを 30,522 語からなる BERT WordPiece 語彙上のスパースベクトルに変換します。OpenSearch はほかのニューラルスパースモデルと同じく、スパースベクトルの内積で関連性を計算し、転置インデックスを使って検索します。

### `asym-v1` とほかの OpenSearch ニューラルスパースモデルの比較

以下の表で、`asym-v1` をこれまでの OpenSearch ニューラルスパースモデルと比較します。

| モデル | 検索時の推論が不要 | パラメータ数 | 平均 NDCG@10 |
|---|---|---|---|
| [`opensearch-neural-sparse-encoding-v1`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v1) | | 137M | 0.524 |
| [`opensearch-neural-sparse-encoding-v2-distill`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill) | | 67M | 0.528 |
| [`opensearch-neural-sparse-encoding-asym-v1`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-asym-v1) | | 41M (クエリ) + 137M (ドキュメント) | **0.555** |
| [`opensearch-neural-sparse-encoding-doc-v1`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v1) | ✔️ | 137M | 0.490 |
| [`opensearch-neural-sparse-encoding-doc-v2-distill`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill) | ✔️ | 67M | 0.504 |
| [`opensearch-neural-sparse-encoding-doc-v2-mini`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-mini) | ✔️ | 23M | 0.497 |
| [`opensearch-neural-sparse-encoding-doc-v3-distill`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill) | ✔️ | 67M | 0.517 |
| [`opensearch-neural-sparse-encoding-doc-v3-gte`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte) | ✔️ | 137M | 0.546 |

### 検索の関連性とクエリのコスト

以下の表で、`asym-v1` をほかのスパース検索モデルと比較します。「クエリエンコーダー」列は検索時に使うモデルを示します。推論不要のモデルは、クエリをトークン化するだけです。

| モデル | クエリエンコーダー | BEIR-13 NDCG@10 ↑ | 検索時の FLOPS ↓ | クエリのエンコード時間 (p50) ↓ |
|---|---|---|---|---|
| [`granite-embedding-30m-sparse`](https://huggingface.co/ibm-granite/granite-embedding-30m-sparse) | 30M | 0.506 | 10.06 | 26.1 ms |
| [`opensearch-neural-sparse-encoding-v2-distill`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill) | 67M | 0.528 | 5.73 | 38.9 ms |
| [`opensearch-neural-sparse-encoding-doc-v3-gte`](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte) | トークナイザーのみ | 0.546 | 0.92 | 2.0 ms |
| [`linkup-sparseup-embed-v1`](https://huggingface.co/Linkup-Platform/linkup-sparseup-embed-v1) | 149M | 0.564 | 7.02 | 78.8 ms |
| `opensearch-neural-sparse-encoding-asym-v1` | **41M** | **0.555** | **4.42** | **26.9 ms** |

`asym-v1` モデルは、クエリエンコーダーを実行するモデルの中で検索時の FLOPS が最も小さくなります。これより FLOPS が小さいのは推論不要のモデルだけです。

クエリのエンコード時間は、Intel Xeon 8275CL の 1 スレッドで `encode_query` を使ってクエリを 1 件ずつエンコードしたときの p50 レイテンシです。測定には BEIR のテストクエリ 200 件を使っています。

データセットごとの BEIR の詳しい結果は、[asym-v1 のモデルカード](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-asym-v1)を参照してください。

## opensearch-neural-embed-v1

`opensearch-neural-embed-v1` (以下 `embed-v1`) モデルは、OpenSearch Project が初めて学習させたオープンウェイトの密ベクトル埋め込みモデルです。

パラメータ数は 598M で、クエリとドキュメントをそれぞれ独立に、L2 正規化された 2,048 次元のベクトルにエンコードします。OpenSearch はコサイン類似度で関連性を計算します。正規化済みのベクトルなので、コサイン類似度は内積と同じ値になります。

[MTEB リーダーボード](https://huggingface.co/spaces/mteb/leaderboard)での `embed-v1` の順位は以下のとおりです。

- **BEIR ベンチマークで、パラメータ数 10 億未満のシングルベクトル密モデルの中で 1 位**です。15 タスクの NDCG@10 の平均は 58.37 で、`stella_en_400M_v5` (57.86)、`jina-embeddings-v5-text-small` (56.67)、ベースモデルの `Qwen3-Embedding-0.6B` (55.52) を上回っています。
- **MTEB(eng, v2) で、パラメータ数 10 億未満のモデルの中で 2 位**です。Mean (Task) スコアは 73.76 で、サイズが約 13 倍の `Qwen3-Embedding-8B` との差は 1.5 ポイント以内です。

### ラベル付きデータを使わない学習

`embed-v1` は [`Qwen3-Embedding-0.6B`](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) で初期化し、検索とテキスト類似度をそれぞれ得意とする 2 つの高性能な埋め込みモデルから知識蒸留しました。

生徒モデルは、2 つの教師モデルの埋め込みからそれぞれ先頭 1,024 次元を取り出して連結した 2,048 次元の教師空間を学習します。学習では以下の目的関数を使い、それぞれ教師モデルの知識の異なる側面を生徒モデルに移します。

- **ベクトル表現そのものの一致 (absolute representation alignment)**: コサイン損失を使って、同じテキストに対する生徒モデルのベクトルを教師モデルのベクトルに近づけます。
- **ペア間の類似度の一致 (pairwise similarity alignment)**: 類似度行列の損失を使って、教師モデルが示すバッチ内のテキスト同士の類似度の構造を再現するように生徒モデルを学習させます。両者の出力が完全に一致する必要はありません。これにより、教師モデルのテキスト類似度の能力を生徒モデルに移します。
- **相対的な順位の一致 (relative ranking alignment)**: 教師モデルの類似度スコアをソフトラベルとするランキング損失を使います。これにより、生徒モデルはテキストペア間の相対的な関連度を保ち、教師モデルの検索能力を引き継ぎます。

学習パイプライン全体で、ラベル付きデータは一切使いません。使うのは、ラベルのない英語テキスト約 17M 件と教師モデルの埋め込みだけです。関連度ラベルは使わず、ハードネガティブのマイニングや、検索向けの対照学習によるファインチューニングも行っていません。

MTEB(eng, v2) と BEIR (15 タスク) の詳しい結果は、[embed-v1 のモデルカード](https://huggingface.co/opensearch-project/opensearch-neural-embed-v1)を参照してください。

## 関連記事

ニューラルスパース検索については、以下の過去の記事を参照してください。

- [Advancing search with OpenSearch v3 neural sparse models and a multilingual retrieval model](https://opensearch.org/blog/advancing-search-with-opensearch-v3-neural-sparse-models-and-a-multilingual-retrieval-model/)
- [Improving search efficiency and accuracy with the newest v2 neural sparse models](https://opensearch.org/blog/neural-sparse-v2-models/)
- [Improving document retrieval with sparse semantic encoders](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)
- [Neural sparse models are now available in Hugging Face Sentence Transformers](https://opensearch.org/blog/neural-sparse-models-are-now-available-in-hugging-face-sentence-transformers/)

## 次のステップ

[Hugging Face](https://huggingface.co/opensearch-project) で新しいモデルを試し、使ってみた感想を [OpenSearch フォーラム](https://forum.opensearch.org/)で共有してください。皆さんのフィードバックは今後のバージョンの改善に役立てます。
