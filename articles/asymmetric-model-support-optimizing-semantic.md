---
title: "[翻訳] 非対称モデルのサポート: クエリとドキュメントに合わせてセマンティック検索を最適化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "semanticsearch", "vectorsearch", "embedding", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2026-05-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/asymmetric-model-support-optimizing-semantic-search-for-queries-and-documents/

OpenSearch のセマンティック検索では、これまで対称型のエンベディングモデルを使ってきました。対称型のモデルは、クエリとドキュメントを同じ方法でエンコードします。この方式でも十分な成果は出ますが、実際の検索の性質とは合っていません。クエリは短く質問の形をとることが多いのに対し、ドキュメントは長く、多くの情報を含んでいるからです。非対称型のエンベディングモデルは、クエリとドキュメントでエンベディングの最適化の仕方を変えることでこの違いに対処し、検索の関連性を大きく向上させます。

[OpenSearch 3.5](https://opensearch.org/blog/opensearch-3-5-is-live/) から、セマンティック検索は [semantic フィールドタイプ](https://docs.opensearch.org/latest/mappings/supported-field-types/semantic/)と [text embedding プロセッサ](https://docs.opensearch.org/latest/ingest-pipelines/processors/text-embedding/)を通じて非対称型のエンベディングモデルをサポートしています。対象には、[MTEB リーダーボード](https://huggingface.co/spaces/mteb/leaderboard)で上位にランクされている E5 などの最新のモデルも含まれます。本記事では、非対称モデルの仕組みを説明し、ベンチマークの結果を紹介したうえで、OpenSearch クラスタで非対称モデルを使ったセマンティック検索を実装する手順を順に説明します。

**要約**

OpenSearch 3.5 は非対称エンベディングをサポートしています。クエリが短くドキュメントが長い場合、検索の関連性は最大で 125% 向上します。

- `query:` と `passage:` のプレフィックスを使い、クエリ側とドキュメント側をそれぞれ最適化します
- クエリとドキュメントの長さの差が大きいデータセットでは、NDCG が最大で 125% 向上します
- 既存の `semantic` フィールドタイプで動作するので、ワークフローを変更する必要はありません

## 非対称エンベディングとは

非対称エンベディングモデルは、クエリとドキュメントで異なるエンコード方法を使います。主な違いはテキストの処理方法にあります。

- **パッセージのエンベディング**は、ドキュメントのインデックス作成時に生成します。`passage:` プレフィックスを使い、検索で見つけられ取り出されやすいように最適化されています。
- **クエリのエンベディング**は、検索時に生成します。`query:` プレフィックスを使い、関連するコンテンツを見つけやすいように最適化されています。

この区別によって、モデルはクエリとドキュメントそれぞれに特化した表現を学習できます。たとえばユーザーが *「What are some parks in NYC?」* と検索すると、E5 モデルは先頭に `query:` を付けて `query: What are some parks in NYC?` にします。インデックス作成時には、ドキュメントのテキストの先頭に `passage:` を付けて `passage: Central Park is a large public park...` にします。このように扱いを非対称にすることで、短いクエリと長いドキュメントのマッチング精度が上がります。

## 非対称モデルが対称モデルより優れるケース

非対称モデルが特に力を発揮するのは、クエリとドキュメントの特徴がはっきり異なる場合、とりわけクエリが短くパッセージが長い場合です。この性能面の利点を評価するため、BEIR のデータセットからいくつかを選び、互いを補う 3 つの指標で検索の関連性を測定しました。指標は Normalized Discounted Cumulative Gain (NDCG)、Mean Average Precision (MAP)、再現率 (recall) で、いずれもカットオフは `10` です。

以下の表に、データセットの特徴によって非対称モデルで期待できる性能の利点がどう変わるかを示します。クエリ長とパッセージ長が大きく異なる場合、非対称モデルは大きな利点を示します。長さが近い場合、性能の差はかなり小さくなります。

| データセット | 平均クエリ長 | クエリ長の中央値 | 平均パッセージ長 | パッセージ長の中央値 | パッセージ数 | テストクエリ数 | 期待できる利点 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `NFCorpus` | 3.29 | 2 | 232.10 | 224 | 3,633 | 323 | GOOD |
| `TREC-COVID` | 10.60 | 10 | 148.64 | 155 | 171,332 | 50 | EXCELLENT |
| `SciFact` | 12.51 | 12 | 201.81 | 192 | 5,183 | 300 | GOOD |
| `ArguAna` | 193.55 | 174 | 164.19 | 147 | 8,674 | 1,406 | POOR |

## ベンチマーク結果

クエリ長とパッセージ長の比率が異なる 4 つの BEIR データセットで、対称モデルと非対称モデルを評価しました。結果から、以下の 3 つの傾向が読み取れます。

- クエリがパッセージよりずっと短い場合、非対称モデルは大幅な改善を示します (テストクエリ 50 件の `TREC-COVID` データセットで最大 125%)。
- 期待できる利点が中程度のデータセット (前の表で `GOOD` としたもの) でも、NDCG は対称モデルより 15〜37% 向上します。
- クエリ長とパッセージ長が近い場合、非対称モデルに利点はありません。この場合は、スパース検索のほうが両方のモデルを上回ることさえあります。

以下の表に、4 つのデータセットとすべての指標での比較結果を示します。

| データセット | 期待できる利点 | 指標 | 対称 | 非対称 | 非対称の対称に対する差 |
|---|---|---|---|---|---|
| `TREC-COVID` | EXCELLENT | NDCG@10 | 0.342 | 0.771 | +125.2% |
| `TREC-COVID` | EXCELLENT | MAP@10 | 0.005 | 0.015 | +213.8% |
| `TREC-COVID` | EXCELLENT | Recall@10 | 0.008 | 0.018 | +131.0% |
| `SciFact` | GOOD | NDCG@10 | 0.458 | 0.629 | +37.4% |
| `SciFact` | GOOD | MAP@10 | 0.451 | 0.625 | +38.5% |
| `SciFact` | GOOD | Recall@10 | 0.650 | 0.777 | +19.5% |
| `NFCorpus` | GOOD | NDCG@10 | 0.278 | 0.322 | +15.5% |
| `NFCorpus` | GOOD | MAP@10 | 0.086 | 0.106 | +23.5% |
| `NFCorpus` | GOOD | Recall@10 | 0.120 | 0.139 | +16.0% |
| `ArguAna` | POOR | NDCG@10 | 0.224 | 0.220 | -1.9% |
| `ArguAna` | POOR | MAP@10 | 0.224 | 0.220 | -1.9% |
| `ArguAna` | POOR | Recall@10 | 0.699 | 0.666 | -4.7% |

## 非対称モデルを使ってセマンティック検索を実行する

非対称モデルは `semantic` フィールドタイプで設定でき、既存の検索ワークフローを変更する必要はありません。OpenSearch クラスタで非対称モデルを使ったセマンティック検索を実行する手順は以下のとおりです。

この例では、リモートの Amazon SageMaker エンドポイントを使います。AWS に依存せずにモデルをローカルで実行したい場合は、[Semantic search using asymmetric models](https://docs.opensearch.org/latest/tutorials/vector-search/semantic-search/semantic-search-asymmetric/) を参照してください。

### 前提条件: SageMaker エンドポイントをデプロイする

SageMaker エンドポイントは以下の手順でデプロイします。

1. [`opensearch-py-ml`](https://github.com/opensearch-project/opensearch-py-ml) リポジトリをクローンし、必要なパッケージをインストールします。

```bash
git clone https://github.com/opensearch-project/opensearch-py-ml.git
cd opensearch-py-ml
pip install -r docs/source/examples/common/requirements.txt
```

2. SageMaker にアクセスするための AWS 認証情報とリージョンを設定します。

```bash
export AWS_ACCESS_KEY_ID=<YOUR_AWS_ACCESS_KEY>
export AWS_SECRET_ACCESS_KEY=<YOUR_AWS_SECRET_KEY>
export AWS_SESSION_TOKEN=<YOUR_AWS_SESSION_TOKEN>
export AWS_REGION=<YOUR_AWS_REGION>
```

3. 非対称型の E5 モデルを SageMaker エンドポイントにデプロイします。

```bash
python3 docs/source/examples/common/deploy.py --model asymmetric_e5 --instance-type ml.m5.large
```

4. 前の手順で返されたエンドポイント名を使って、デプロイを検証します。

```bash
bash docs/source/examples/embedding_models/validate.sh <YOUR_SAGEMAKER_ENDPOINT>
```

### ステップ 1: リモートコネクタを作成する

SageMaker エンドポイントを使うリモートコネクタを作成します。コネクタの `content_type` パラメータは、モデルが `query:` と `passage:` のどちらのプレフィックスを付けるかを制御します。OpenSearch は、検索時にはこのパラメータを自動で `query` に、インデックス作成時には `passage` に設定します。

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "sagemaker-e5-asymmetric-connector",
  "description": "Connector for multilingual-e5-small asymmetric model",
  "version": "1",
  "protocol": "aws_sigv4",
  "parameters": {
    "region": "<YOUR_AWS_REGION>",
    "service_name": "sagemaker"
  },
  "credential": {
    "access_key": "<YOUR_AWS_ACCESS_KEY>",
    "secret_key": "<YOUR_AWS_SECRET_KEY>",
    "session_token": "<YOUR_AWS_SESSION_TOKEN>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://runtime.sagemaker.<YOUR_AWS_REGION>.amazonaws.com/endpoints/<YOUR_SAGEMAKER_ENDPOINT>/invocations",
      "headers": {
        "content-type": "application/json"
      },
      "request_body": "{ \"texts\": ${parameters.texts}, \"content_type\": \"${parameters.content_type}\" }"
    }
  ]
}
```

### ステップ 2: 非対称モデルを登録する

モデルを登録し、`query_prefix` フィールドと `passage_prefix` フィールドを設定します。

```json
POST /_plugins/_ml/models/_register
{
  "name": "e5-asymmetric-remote",
  "function_name": "remote",
  "description": "Asymmetric E5 embedding model for semantic search",
  "connector_id": "<YOUR_CONNECTOR_ID>",
  "model_config": {
    "model_type": "text_embedding",
    "embedding_dimension": 384,
    "framework_type": "SENTENCE_TRANSFORMERS",
    "additional_config": {
      "space_type": "cosinesimil",
      "is_asymmetric": true,
      "model_family": "e5",
      "query_prefix": "query: ",
      "passage_prefix": "passage: "
    }
  }
}
```

### ステップ 3: モデルをデプロイする

登録したモデルをデプロイし、推論に使える状態にします。

```json
POST /_plugins/_ml/models/<YOUR_MODEL_ID>/_deploy
```

### ステップ 4: 非対称モデルを使うインデックスを作成する

`semantic` フィールドタイプを使うと、設定したモデルに基づくセマンティックなインデックス作成とクエリが自動で有効になります。`passage_text` を、モデルに紐づけた `semantic` フィールドとしてマッピングするインデックスを作成します。

```json
PUT /my-nlp-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_text": {
        "type": "semantic",
        "model_id": "<YOUR_MODEL_ID>"
      }
    }
  }
}
```

詳細は [Semantic field type](https://docs.opensearch.org/latest/mappings/supported-field-types/semantic/) を参照してください。

### ステップ 5: インデックスにドキュメントを取り込む

サンプルのドキュメントをインデックスに追加します。

```json
PUT /my-nlp-index/_doc/1
{
  "passage_text": "OpenSearch is a community-driven, open-source search and analytics suite. It provides a distributed, multitenant-capable full-text search engine with an HTTP web interface and schema-free JSON documents.",
  "id": "s1"
}
```

### ステップ 6: インデックスを検索する

非対称モデルを使って `neural` クエリを実行します。

```json
GET /my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_text_semantic_info"
    ]
  },
  "query": {
    "neural": {
      "passage_text": {
        "query_text": "What is OpenSearch?"
      }
    }
  }
}
```

OpenSearch は以下のレスポンスを返します。短い質問形式のクエリが、より長い説明的なパッセージにマッチしていることがわかります。

```json
{
  "took": 317,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.95654845,
    "hits": [
      {
        "_index": "my-nlp-index",
        "_id": "1",
        "_score": 0.95654845,
        "_source": {
          "passage_text": "OpenSearch is a community-driven, open-source search and analytics suite. It provides a distributed, multitenant-capable full-text search engine with an HTTP web interface and schema-free JSON documents.",
          "id": "s1"
        }
      }
    ]
  }
}
```

## まとめ

非対称モデルは、クエリがドキュメントより短い場合に検索の関連性を向上させます。ほとんどの検索アプリケーションはこの条件に当てはまります。ベンチマークが示すとおり、長さの差が大きいデータセットでは、NDCG の向上は対称モデル比で 125% に達することがあります。

## 次のステップ

非対称モデルの詳細については、以下のリソースを参照してください。

- [Semantic search using asymmetric models](https://docs.opensearch.org/latest/tutorials/vector-search/semantic-search/semantic-search-asymmetric/): AWS に依存せずに非対称モデルをローカルで実行するためのチュートリアルです。
- Hugging Face の[事前学習済み multilingual-e5-small モデル](https://huggingface.co/intfloat/multilingual-e5-small)
- [`opensearch-py-ml` リポジトリ](https://github.com/opensearch-project/opensearch-py-ml): カスタムの非対称モデルを SageMaker にデプロイするためのスクリプトがあります。
- [Hybrid search](https://docs.opensearch.org/latest/search-plugins/hybrid-search/): 非対称モデルによるセマンティック検索とキーワードマッチングを組み合わせて、再現率を高めます。

非対称モデルを使った経験を [OpenSearch フォーラム](https://forum.opensearch.org/)で共有し、検索アプリケーションでどのような改善が見られたかをお知らせください。

---

## 付録

### クエリとパッセージのサンプル

以下の表に、各データセットのクエリとパッセージのサンプルを示します。短いクエリと長いドキュメントのパッセージの間にある長さの差がわかります。

| データセット | クエリのサンプル | パッセージのサンプル |
|:---|:---|:---|
| `NFCorpus` | How Doctors Responded to Being Named a Leading Killer | By the end of graduate medical training, novice internists (collectively known as the housestaff) were initiated into the experience of either having done something to a patient which had a deleterious consequence or else having witnessed colleagues do the same. When these events occurred … |
| `TREC-COVID` | what is the origin of COVID-19 | Although primary genomic analysis has revealed that severe acute respiratory syndrome coronavirus (SARS CoV) is a new type of coronavirus, the different protein trees published in previous reports have provided … |
| `SciFact` | β-sheet opening occurs during pleurotolysin pore formation. | Membrane attack complex/perforin-like (MACPF) proteins comprise the largest superfamily of pore-forming proteins, playing crucial roles in immunity and pathogenesis. Soluble monomers assemble into large transmembrane … |
| `ArguAna` | Poaching is becoming more advanced A stronger, militarised approach is needed as poaching is becoming … | Tougher protection of Africa's nature reserves will only result in more bloodshed. Every time the military upgrade their weaponry, tactics and logistic, the poachers improve their own methods to counter … |
