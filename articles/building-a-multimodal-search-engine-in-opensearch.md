---
title: "[翻訳] OpenSearch でマルチモーダル検索エンジンを構築する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "multimodal", "vectorsearch", "machinelearning", "bedrock"]
publication_name: "opensearch"
published: true
published_at: 2025-07-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/building-a-multimodal-search-engine-in-opensearch/

いまや情報はテキストだけではありません。画像、動画、音声など、さまざまな形をとっています。関連する情報を正しく理解して取り出すには、検索エンジンはキーワードの一致を超え、さらに単一のモダリティ (データの種類) に限ったセマンティックな理解も超えていく必要があります。そこで登場するのがマルチモーダル検索です。

セマンティック検索は、文字どおりのキーワードではなくクエリの意味を理解します。マルチモーダル検索はこの考え方をさらに進め、複数の種類のデータを同時に処理して理解します。たとえば「Wild West (西部開拓時代)」と検索すると、関連するテキストドキュメントだけでなく、カウボーイやロデオの画像や動画も返ってきます。画像や動画のメタデータにそのキーワードが含まれていなくても構いません。

本記事では、マルチモーダル検索で何ができるかを紹介し、機械学習 (ML) 推論の ingest プロセッサと search request プロセッサを使って OpenSearch でマルチモーダル検索を実装する方法を説明します。

## 検索の進化: キーワードからマルチモーダルへ

まず、検索がどのように進化してきたかを簡単に振り返ります。

**キーワード検索**: 従来の検索エンジンは、キーワードの完全一致に頼っていました。厳密なクエリには有効ですが、言い回しの異なる結果や、文脈がテキストとして明示されていない結果は見逃しがちです。

**セマンティック検索**: [以前の記事](https://opensearch.org/blog/semantic-search-solutions/)で説明したように、セマンティック検索はディープニューラルネットワーク (DNN) を使ってクエリの意味と文脈を理解します。キーワードが直接重なっていなくても結果を返せるので、人間の感覚に近い検索ができます。ここで中心になるのがエンベディングという考え方です。テキスト (やその他のデータ) を高次元のベクトルに変換し、似たもの同士がこのエンベディング空間で近くに配置されるようにします。

ただし、テキストだけのセマンティック検索には、画像、音声、動画を含む多様なデータセットを扱うときに限界があります。キャプション付きの公開画像のデータセットを考えてみてください。「historic landmarks (歴史的な名所)」というクエリでは、名所について書かれたテキストドキュメントは返ってくるかもしれません。しかし、キャプションの内容に関係なく、名所の画像そのものを見たい場合はどうでしょうか。こうした場面でマルチモーダル検索が欠かせなくなります。

## マルチモーダルなエンベディング空間での検索

セマンティック検索で DNN がテキストを高次元空間のベクトルとして表現するのと同じように、マルチモーダルモデルはこの考え方を他の種類のデータにも広げます。マルチモーダルな DNN は、テキストや画像など異なるモダリティのデータから、共通のエンベディング空間上に統一されたベクトルを生成するよう学習します。

つまり、「Central Park」というテキストの説明と、実際のセントラルパークの画像をマルチモーダルモデルで処理すると、エンベディング空間上で互いに近いベクトルが返ってきます。これにより、次のような検索ができるようになります。

- **テキストから画像を検索**: テキストをクエリにして、関連する画像を見つけます。
- **画像からテキストを検索**: 画像をクエリにして、関連するテキストドキュメントを見つけます。
- **マルチモーダル検索**: テキストと画像 (やその他のモダリティ) を 1 つのクエリにまとめ、種類の異なるデータの中から最も関連性の高い結果を見つけます。

マルチモーダル検索の品質は、基盤となるモデルが異なるモダリティ間の関係をとらえた表現力の高いエンベディングを学習できるかどうかで決まります。Amazon Titan Multimodal Embeddings モデルは、まさにこの目的のために設計されています。

## OpenSearch でマルチモーダル検索を構築する

OpenSearch には、マルチモーダル検索を実装するための仕組みがそろっています。中心になるのは、ML inference ingest プロセッサと ML inference search request プロセッサです。この 2 つのプロセッサを使うと、マルチモーダルなエンベディングモデルをインデックス作成と検索の処理に直接組み込めます。

以下、OpenSearch でマルチモーダル検索をセットアップする手順を順に説明します。

### 1. マルチモーダルなエンベディングモデルを作成してデプロイする

まず、マルチモーダルなエンベディングモデルを準備します。本チュートリアルでは Titan Multimodal Embeddings モデルを使います。

#### コネクタを作成する

コネクタは、OpenSearch と外部の ML モデルとの間の通信を仲介します。コネクタを作成するには、次のリクエストを送信します。

```json
POST _plugins/_ml/connectors/_create
{
  "name": "Amazon Bedrock Connector: bedrock Titan multimodal embedding model",
  "description": "Test connector for Amazon Bedrockbedrock Titan multimodal embedding model",
  "version": 1,
  "protocol": "aws_sigv4",
  "credential": {
    "access_key": "{{access_key}}",
    "secret_key": "{{secret_key}}",
    "session_token": "{{session_token}}"
  },
  "parameters": {
    "region": "{{region}}", // 例: us-east-1
    "service_name": "bedrock",
    "model": "amazon.titan-embed-image-v1",
    "input_docs_processed_step_size": 2
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "headers": {
        "content-type": "application/json"
      },
      "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/invoke",
      "request_body": "{\"inputText\": \"${parameters.inputText:-null}\", \"inputImage\": \"${parameters.inputImage:-null}\"}"
    }
  ]
}
```

#### モデルを登録してデプロイする

コネクタを作成したら、OpenSearch に Titan モデルを登録してデプロイします。これでモデルを推論に使えるようになります。

```json
POST _plugins/_ml/models/_register?deploy=true
{
  "name": "amazon.titan-embed-image-v1",
  "version": "1.0",
  "function_name": "remote",
  "description": "test amazon.titan-embed-image-v1",
  "connector_id": "P8c_JZUB7judm8f4591w", // 自分の connector_id に置き換える
  "interface": {
    "input": "{\n    \"type\": \"object\",\n    \"properties\": {\n        \"parameters\": {\n            \"type\": \"object\",\n            \"properties\": {\n                \"inputText\": {\n                    \"type\": \"string\"\n                },\n                \"inputImage\": {\n                    \"type\": \"string\"\n                }\n            }\n        }\n    }\n}",
    "output": "{\n    \"inference_results\": [\n        {\n            \"output\": [\n                {\n                    \"name\": {\n                        \"type\": \"string\"\n                    },\n                    \"dataAsMap\": {\n                        \"type\": \"object\",\n                        \"properties\": {\n                            \"embedding\": {\n                                \"type\": \"array\",\n                                \"items\": {\n                                    \"type\": \"number\"\n                                }\n                            },\n                            \"inputTextTokenCount\": {\n                                \"type\": \"number\"\n                            }\n                        }\n                    }\n                }\n            ],\n            \"status_code\": {\n                \"type\": \"integer\"\n            }\n        }\n    ]\n}"
  }
}
```

#### モデルをテストする

モデルをテストして、テキスト、画像、またはその両方からどのようにエンベディングが生成されるかを確認できます。Titan のようなマルチモーダルモデルは、テキストと画像の両方を入力として受け取り、統一されたエンベディングを生成できます。テキストと画像の両方からエンベディングを生成するには、次のリクエストを送信します。

```json
POST /_plugins/_ml/models/ncdJJZUB7judm8f4HN3P/_predict // 自分の model_id に置き換える
{
  "parameters": {
    "inputText": "Say this is a test",
    "inputImage": "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIB..." // Base64 エンコードした画像
  }
}
```

テキストだけからエンベディングを生成する場合は、次のリクエストを送信します。

```json
POST /_plugins/_ml/models/ncdJJZUB7judm8f4HN3P/_predict // 自分の model_id に置き換える
{
  "parameters": {
    "inputText": "Say this is a test"
  }
}
```

画像だけからエンベディングを生成する場合は、次のリクエストを送信します。

```json
POST /_plugins/_ml/models/ncdJJZUB7judm8f4HN3P/_predict // 自分の model_id に置き換える
{
  "parameters": {
    "inputImage": "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw..." // Base64 エンコードした画像
  }
}
```

### 2. マルチモーダルなエンベディング用の ingest パイプラインを作成する

ingest パイプラインは、ドキュメントを OpenSearch にインデックスするときにエンベディングを生成します。このパイプラインの `ml_inference` プロセッサが、デプロイしたモデルを呼び出してマルチモーダルなエンベディングを生成します。

```json
PUT _ingest/pipeline/ml_inference_pipeline_multi_modal
{
  "processors": [
    {
      "ml_inference": {
        "tag": "ml_inference",
        "description": "This processor is going to run ml inference during ingest to create multimodal embeddings",
        "model_id": "ncdJJZUB7judm8f4HN3P", // 自分の model_id に置き換える
        "input_map": [
          {
            "inputText": "name",  // ドキュメントの 'name' フィールドをモデルの 'inputText' に対応付ける
            "inputImage":"image"   // ドキュメントの 'image' フィールドをモデルの 'inputImage' に対応付ける
          }
        ],
        "output_map": [
          {
            "multimodal_embedding": "embedding" // モデルの出力 'embedding' をドキュメントの 'multimodal_embedding' フィールドに対応付ける
          }
        ],
        "ignore_missing":true,
        "ignore_failure": true
      }
    }
  ]
}
```

この ingest パイプラインは、`name` フィールド (テキスト) と `image` フィールド (Base64 エンコードした画像) のどちらか、または両方を持つドキュメントに対して、`multimodal_embedding` ベクトルを自動で生成します。どちらのフィールドもない場合、プロセッサはスキップされます。

### 3. ベクトルインデックスを作成する

次に、ベクトルインデックスを作成し、マルチモーダルなエンベディング用に `knn_vector` フィールドを定義します。ingest パイプラインが生成したベクトルはこのフィールドに格納されます。

```json
PUT test-index-area
{
  "settings": {
    "index": {
      "default_pipeline": "ml_inference_pipeline_multi_modal", // このインデックスに ingest パイプラインを関連付ける
      "knn": true,
      "knn.algo_param.ef_search": 100
    }
  },
  "mappings": {
    "properties": {
      "multimodal_embedding": {
        "type": "knn_vector",
        "dimension": 1024 // モデルの出力に合わせて次元数を設定する
      }
    }
  }
}
```

### 4. マルチモーダルなデータを取り込む

これでインデックスにデータを取り込めます。ingest パイプラインが `name` (テキスト) と `image` (Base64 エンコードした画像) のフィールドを自動で処理し、`multimodal_embedding` を生成します。テキストだけを含むドキュメントを取り込むには、次のリクエストを送信します。

```json
PUT test-index-area/_doc/1
{
  "name": "Central Park",
  "category": "Park"
}
```

テキストと画像を含むドキュメントを取り込むには、次のリクエストを送信します。

```json
PUT test-index-area/_doc/2
{
  "name": "Times Square",
  "category": "Square",
  "image":"iVBORw0KGgoAAAANSUhEUgAAAFcAAAAdCAYAAADfC/BmAAAAAXNSR0IArs4c6QAAAGJlWElmTU0AKgAAAAgAAYdpAAQAAAABAAAAGgAAAAAABJKGAAcAAAASAAAAUKABAAMAAAABAAEAAKACAAQAAAABAAAAV6ADAAQAAAABAAAAHQAAAABBU0NJSQAAAFNjcmVlbnNob3QnedEpAAAB1GlUWHRYTUw6Y29tLmad...[truncated Base64 image]..."
}
```

テキストも画像も含まないドキュメントを取り込んだ場合、プロセッサはスキップされます。

```json
PUT test-index-area/_doc/3
{
  "category": "Bridge"
}
```

`GET test-index-area/_doc/<document-id>` を呼び出すと、ドキュメントに `multimodal_embedding` フィールドが追加されたことを確認できます。

### 5. ML inference search request プロセッサを使って検索する

最後に、`ml_inference` request プロセッサを持つ検索パイプラインを作成します。このプロセッサは、テキストと画像のどちらか、または両方を含むクエリを受け取り、マルチモーダルモデルでエンベディングを生成します。そのうえで、クエリを `multimodal_embedding` フィールドに対するベクトル検索に書き換えます。

```json
PUT _search/pipeline/multimodal_semantic_search_pipeline
{
  "request_processors": [
    {
      "ml_inference": {
        "tag": "ml_inference",
        "description": "This processor runs k-NN query using multimodal embeddings generated from search request input",
        "model_id": "ncdJJZUB7judm8f4HN3P", // 自分の model_id に置き換える
        "query_template": "{\"query\": {\"knn\": {\"multimodal_embedding\": {\"vector\": ${multimodal_embedding},\"k\": 3}}}}",
        "optional_input_map": [
          {
            "inputText": "ext.ml_inference.text",  // クエリの 'ext.ml_inference.text' をモデルの 'inputText' に対応付ける
            "inputImage": "ext.ml_inference.image" // クエリの 'ext.ml_inference.image' をモデルの 'inputImage' に対応付ける
          }
        ],
        "output_map": [
          {
            "multimodal_embedding": "embedding" // モデルの出力 'embedding' を k-NN クエリで使う変数に対応付ける
          }
        ],
        "model_config":{},
        "ignore_missing":false,
        "ignore_failure": false
      }
    }
  ]
}
```

これでマルチモーダル検索を実行できます。

#### テキストで検索する

次のクエリは、「place where recreational activities are done, picnics happen there (レクリエーションが行われ、ピクニックをする場所)」というテキストからエンベディングを生成し、マルチモーダルなエンベディングが似ているドキュメントを探します。

```json
GET test-index-area/_search?search_pipeline=multimodal_semantic_search_pipeline
{
  "query": {
    "match_all": {}
  },
  "ext": {
    "ml_inference": {
      "text": "place where recreational activities are done, picnics happen there"
    }
  }
}
```

このクエリは、`multimodal_embedding` がテキストクエリのエンベディングに最も近いドキュメントを返します。一致するテキストを含むドキュメントだけでなく、見た目の内容が似ているドキュメントも関連する結果として見つかります。

## まとめ

マルチモーダル検索を使うと、特に多様な種類のデータを扱う場合に、より柔軟に情報を取り出せます。OpenSearch を使えば、画像による商品検索から、テキストのクエリによるデジタルアセットの整理まで、幅広い用途に使える高度で柔軟な検索を構築できます。

さまざまなマルチモーダルモデルやデータセットを試して、OpenSearch のマルチモーダル検索を活用してみてください。

## 次のステップ

- [Python のサンプルノートブック](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/ml_inference/ecommerce_demo.ipynb)でマルチモーダル検索を試してみてください。
- [マルチモーダル検索のドキュメント](https://docs.opensearch.org/docs/latest/vector-search/ai-search/multimodal-search/)を参照してください。
- OpenSearch と統合できるマルチモーダルな[モデル](https://docs.opensearch.org/docs/latest/ml-commons-plugin/integrating-ml-models/#choosing-a-model)を確認してください。
- [OpenSearch フォーラム](https://forum.opensearch.org/)でフィードバックをお寄せください。
