---
title: "[翻訳] OpenSearch が DeepSeek のチャットモデルに対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "deepseek", "llm", "rag", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2025-01-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-now-supports-deepseek-chat-models/

OpenSearch が DeepSeek との連携に対応しました。高性能な AI 機能を低いコストで利用できます。DeepSeek-R1 は最近公開されたオープンソースの大規模言語モデル (LLM) で、OpenAI o1 などの主要な LLM と**同等のベンチマーク性能** ([レポート](https://github.com/deepseek-ai/DeepSeek-R1/blob/main/DeepSeek_R1.pdf)) を、はるかに**低いコスト** ([DeepSeek API の料金](https://api-docs.deepseek.com/quick_start/pricing)) で実現しています。DeepSeek-R1 はオープンソースなので、ダウンロードして任意のインフラストラクチャにデプロイできます。これにより、OpenSearch のベクトルデータベース上で、よりコストを抑えて継続的に運用できる検索拡張生成 (RAG) のソリューションを構築できます。

OpenSearch では、機械学習 (ML) コネクタを使って DeepSeek や OpenAI などの任意のリモート推論サービスに接続できます。[用意済みのコネクタ blueprint](https://github.com/opensearch-project/ml-commons/tree/main/docs/remote_inference_blueprints) を使うことも、要件に合わせてコネクタをカスタマイズすることもできます。コネクタ blueprint の詳細は [Blueprints](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/blueprints/) を参照してください。

今回、DeepSeek-R1 モデル用の[コネクタ blueprint](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/deepseek_connector_chat_blueprint.md) を新たに追加しました。この連携と OpenSearch に組み込まれたベクトルデータベース機能を組み合わせることで、OpenSearch 上の [RAG アプリケーション](https://opensearch.org/docs/latest/search-plugins/conversational-search)をより簡単に、より低いコストで構築できます。

以下では、OpenSearch のベクトルデータベースで DeepSeek を使った RAG を実装する例を紹介します。[DeepSeek のチャットモデル](https://api-docs.deepseek.com/api/create-chat-completion)用のコネクタを作成し、OpenSearch で [RAG パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/rag-processor/)を設定するまでの手順を順に説明します。

## 1. DeepSeek 用のコネクタを作成する

まず、DeepSeek のチャットモデル用のコネクタを作成します。DeepSeek の API キーは各自のものを指定してください。

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "DeepSeek Chat",
  "description": "Test connector for DeepSeek Chat",
  "version": "1",
  "protocol": "http",
  "parameters": {
    "endpoint": "api.deepseek.com",
    "model": "deepseek-chat"
  },
  "credential": {
    "deepSeek_key": "<PLEASE ADD YOUR DEEPSEEK API KEY HERE>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://${parameters.endpoint}/v1/chat/completions",
      "headers": {
        "Content-Type": "application/json",
        "Authorization": "Bearer ${credential.deepSeek_key}"
      },
      "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": ${parameters.messages} }"
    }
  ]
}
```

レスポンスには、作成したコネクタのコネクタ ID が含まれます。

```json
{
  "connector_id": "n0dOqZQBQwAL8-GO1pYI"
}
```

詳細は [Connecting to externally hosted models](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/index/) を参照してください。

**注意**: DeepSeek-R1 はオープンソースなので、AWS 上でホストすることもできます ([DeepSeek-R1 models now available on AWS](http://aws.amazon.com/blogs/aws/deepseek-r1-models-now-available-on-aws) を参照してください)。自分でホストしたモデルに接続する場合は、設定の `endpoint` パラメータと `credential` パラメータを書き換えてください。

## 2. モデルグループを作成する

DeepSeek のチャットモデル用のモデルグループを作成します。

```json
POST /_plugins/_ml/model_groups/_register
{
    "name": "remote_model_group_chat",
    "description": "This is an example description"
}
```

レスポンスにはモデルグループ ID が含まれます。

```json
{
  "model_group_id": "b0cjqZQBQwAL8-GOVJZ4",
  "status": "CREATED"
}
```

モデルグループの詳細は [Model access control](https://opensearch.org/docs/latest/ml-commons-plugin/model-access-control/) を参照してください。

## 3. モデルを登録してデプロイする

前の手順で作成したモデルグループ ID とコネクタ ID を指定して、モデルをモデルグループに登録し、デプロイします。

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "DeepSeek Chat model",
  "function_name": "remote",
  "model_group_id": "b0cjqZQBQwAL8-GOVJZ4",
  "description": "DeepSeek Chat",
  "connector_id": "n0dOqZQBQwAL8-GO1pYI"
}
```

レスポンスにはモデル ID が含まれます。

```json
{
  "task_id": "oEdPqZQBQwAL8-GOCJbw",
  "status": "CREATED",
  "model_id": "oUdPqZQBQwAL8-GOCZYL"
}
```

コネクタが想定どおりに動作するかを確かめるため、モデルをテストします。

```json
POST /_plugins/_ml/models/oUdPqZQBQwAL8-GOCZYL/_predict
{
  "parameters": {
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Hello!"
      }
    ]
  }
}
```

以下のレスポンスから、コネクタが想定どおりに動作していることを確認できます。

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "dataAsMap": {
            "id": "9d9bd689-88a5-44b0-b73f-2daa92518761",
            "object": "chat.completion",
            "created": 1.738011126E9,
            "model": "deepseek-chat",
            "choices": [
              {
                "index": 0.0,
                "message": {
                  "role": "assistant",
                  "content": "Hello! How can I assist you today? 😊"
                },
                "finish_reason": "stop"
              }
            ],
            "usage": {
              "prompt_tokens": 11.0,
              "completion_tokens": 11.0,
              "total_tokens": 22.0,
              "prompt_tokens_details": {
                "cached_tokens": 0.0
              },
              "prompt_cache_hit_tokens": 0.0,
              "prompt_cache_miss_tokens": 11.0
            },
            "system_fingerprint": "fp_3a5770e1b4"
          }
        }
      ],
      "status_code": 200
    }
  ]
}
```

## 4. 検索パイプラインを作成する

`retrieval_augmented_generation` プロセッサを含む検索パイプラインを作成します。

```json
PUT /_search/pipeline/rag_pipeline
{
  "response_processors": [
    {
      "retrieval_augmented_generation": {
        "tag": "deepseek_pipeline_demo",
        "description": "Demo pipeline Using DeepSeek Connector",
        "model_id": "oUdPqZQBQwAL8-GOCZYL",
        "context_field_list": ["text"],
        "system_prompt": "You are a helpful assistant",
        "user_instructions": "Generate a concise and informative answer in less than 100 words for the given question"
      }
    }
  ]
}
```

詳細は [Conversational search](https://opensearch.org/docs/latest/search-plugins/conversational-search) を参照してください。

## 5. 会話メモリを作成する

ベクトル検索用の k-NN インデックスを作成し、データを取り込み済みであれば、会話メモリを作成できます。k-NN インデックスの作成方法は [k-NN index](https://opensearch.org/docs/latest/search-plugins/knn/knn-index/)、ベクトル検索については [Vector search](https://opensearch.org/docs/latest/search-plugins/vector-search/)、データの取り込み方法は [Ingest RAG data into an index](https://opensearch.org/docs/latest/search-plugins/conversational-search/#step-4-ingest-rag-data-into-an-index) を参照してください。

会話のすべてのメッセージを保存する会話メモリを作成します。

```json
POST /_plugins/_ml/memory/
{
  "name": "Conversation about NYC population"
}
```

レスポンスには、作成したメモリのメモリ ID が含まれます。

```json
{
  "memory_id": "znCqcI0BfUsSoeNTntd7"
}
```

## 6. パイプラインを使って RAG を実行する

OpenSearch にクエリを送信します。追加のパラメータは `ext.generative_qa_parameters` オブジェクトで指定します。

```json
GET /my_rag_test_data/_search
{
  "query": {
    "match": {
      "text": "What's the population of NYC metro area in 2023"
    }
  },
  "ext": {
    "generative_qa_parameters": {
      "llm_model": "deepseek-chat",
      "llm_question": "What's the population of NYC metro area in 2023",
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "context_size": 5,
      "message_size": 5,
      "timeout": 15
    }
  }
}
```

レスポンスにはモデルの出力が含まれます。

```json
{
  ...
  "ext": {
    "retrieval_augmented_generation": {
      "answer": "The population of the New York City metro area in 2023 was 18,867,000.",
      "message_id": "p3CvcI0BfUsSoeNTj9iH"
    }
  }
}
```

## チュートリアル

以下のチュートリアルでは、[DeepSeek のチャットモデル](https://api-docs.deepseek.com/api/create-chat-completion)と [DeepSeek-R1 モデル](https://huggingface.co/deepseek-ai/DeepSeek-R1)を使って OpenSearch に RAG を組み込む手順を説明しています。

- [OpenSearch + DeepSeek demo notebook](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/aws/DeepSeek_demo_notebook_for_RAG.ipynb)
- [OpenSearch + DeepSeek Chat Service API](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/aws/RAG_with_DeepSeek_Chat_model.md)
- [OpenSearch + DeepSeek-R1 on Amazon Bedrock](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/aws/RAG_with_DeepSeek_R1_model_on_Bedrock.md)
- [OpenSearch + DeepSeek-R1 on Amazon SageMaker](https://github.com/opensearch-project/ml-commons/blob/main/docs/tutorials/aws/RAG_with_DeepSeek_R1_model_on_Sagemaker.md)

## まとめ

DeepSeek-R1 との連携により、OpenSearch は AI を活用した検索と分析を誰もが使えるものにするという取り組みを続けています。開発者は**より多くの選択肢の中から、より柔軟に、より低いコストで**機能を取り入れられるようになります。

**ぜひ DeepSeek-R1 を試してみてください。**

フィードバックはいつでも歓迎しています。[OpenSearch フォーラム](https://forum.opensearch.org/)でぜひご意見をお寄せください。
