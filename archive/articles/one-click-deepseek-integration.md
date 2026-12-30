---
title: "[翻訳] Instant DeepSeek: OpenSearch で DeepSeek をワンクリックで使えるようにする"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "deepseek", "llm", "rag"]
publication_name: "opensearch"
published: true
published_at: 2025-01-31
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/one-click-deepseek-integration/

[以前の記事](https://opensearch.org/blog/OpenSearch-Now-Supports-DeepSeek-Chat-Models/)では、OpenSearch が DeepSeek の大規模言語モデル (LLM) をサポートしたことを紹介しました。本記事では、OpenSearch Flow Framework プラグインを使って DeepSeek LLM との連携を簡単にする方法を説明します。API を 1 回呼び出すだけで、コネクタの作成、モデルの登録とデプロイ、エージェントとツールの設定まで、連携に必要なものをまとめてプロビジョニングできます。セットアップはテンプレートが自動で行うので、複数の API を呼び出したり、手順の順序を自分で管理したりする必要はありません。

## 手動でのセットアップ

[以前の記事](https://opensearch.org/blog/OpenSearch-Now-Supports-DeepSeek-Chat-Models/)の手順では、DeepSeek モデル (他の LLM でも同じです) をセットアップするのに、次の 4 つの API 呼び出しが必要でした。

1. DeepSeek モデル用のコネクタを作成する
2. モデルグループを作成する
3. コネクタ ID を指定してモデルを登録する
4. 検索拡張生成 (RAG) 用の検索パイプラインを作成する

OpenSearch Flow Framework プラグインを使うと、この手順を 1 回の API 呼び出しにまとめられます。以下では、以前の記事で取り上げた会話型検索の例を、より簡単な手順でセットアップします。

## ワンクリックでのデプロイ

以下の例では、`conversational_search_with_llm_deploy` ワークフローテンプレートを設定し、OpenSearch で DeepSeek を使った RAG を実装します。このテンプレートから作成したワークフローは、次の設定を順に行います。

- 外部でホストされている DeepSeek モデルをデプロイする
- モデルを登録してデプロイする
- RAG プロセッサを含む検索パイプラインを作成する

### ステップ 1: ワークフローを作成してプロビジョニングする

`conversational_search_with_llm_deploy` ワークフローテンプレートでは、必須フィールドを指定するだけでワークフローをプロビジョニングできます。DeepSeek モデルの API キーは `create_connector.credential.key` に指定します。

```json
POST _plugins/_flow_framework/workflow?use_case=conversational_search_with_llm_deploy&provision=true
{
    "create_connector.credential.key" : "<PLEASE ADD YOUR DEEPSEEK API KEY HERE>",
    "create_connector.endpoint": "api.deepseek.com",
    "create_connector.model": "deepseek-chat",
    "create_connector.actions.url": "https://${parameters.endpoint}/v1/chat/completions",
    "create_connector.actions.request_body": "{ \"model\": \"${parameters.model}\", \"messages\": ${parameters.messages} }",
    "register_remote_model.name": "DeepSeek Chat model",
    "register_remote_model.description": "DeepSeek Chat",
    "create_search_pipeline.pipeline_id": "rag_pipeline",
    "create_search_pipeline.retrieval_augmented_generation.tag": "deepseek_pipeline_demo",
    "create_search_pipeline.retrieval_augmented_generation.description": "Demo pipeline Using DeepSeek Connector"
}
```

上記のリクエストボディの[デフォルト値](https://github.com/opensearch-project/flow-framework/blob/6d6116d1bb688787f06a58fc0f6c2d9b09854007/src/main/resources/defaults/conversational-search-defaults.json)は、要件に合わせて変更できます。

OpenSearch は一意のワークフロー ID を返します。この ID を使って、セットアップの進み具合を追跡、管理できます。

```json
{
    "workflow_id": "204SuZQB3ZvYMDlU9PQh"
}
```

GET Status API を使って、すべてのリソースが正しく作成されたことを確認します。

```json
GET _plugins/_flow_framework/workflow/204SuZQB3ZvYMDlU9PQh/_status
{
    "workflow_id": "204SuZQB3ZvYMDlU9PQh",
    "state": "COMPLETED",
    "resources_created": [
        {
            "resource_id": "3E4SuZQB3ZvYMDlU9PRz",
            "workflow_step_name": "create_connector",
            "workflow_step_id": "create_connector",
            "resource_type": "connector_id"
        },
        {
            "resource_id": "3k4SuZQB3ZvYMDlU9PTJ",
            "workflow_step_name": "register_remote_model",
            "workflow_step_id": "register_model",
            "resource_type": "model_id"
        },
        {
            "resource_id": "3k4SuZQB3ZvYMDlU9PTJ",
            "workflow_step_name": "deploy_model",
            "workflow_step_id": "register_model",
            "resource_type": "model_id"
        },
        {
            "resource_id": "rag_pipeline",
            "workflow_step_name": "create_search_pipeline",
            "workflow_step_id": "create_search_pipeline",
            "resource_type": "pipeline_id"
        }
    ]
}
```

### ステップ 2 (省略可): 会話メモリを作成する

:::message
このステップを省略して会話メモリを作成しなかった場合、新しい会話が自動的に作成されます。
:::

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

### ステップ 3: パイプラインを使って RAG を実行する

ここでは、k-NN インデックスを作成し、ベクトル検索に使うデータを取り込み済みであることを前提とします。k-NN インデックスの作成方法は [k-NN index](https://opensearch.org/docs/latest/search-plugins/knn/knn-index/) を、ベクトル検索については [Vector search](https://opensearch.org/docs/latest/search-plugins/vector-search/) を、データの取り込み方法は [Ingest RAG data into an index](https://opensearch.org/docs/latest/search-plugins/conversational-search/#step-4-ingest-rag-data-into-an-index) を参照してください。

OpenSearch にクエリを送信し、追加のパラメータを `ext.generative_qa_parameters` オブジェクトで指定します。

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
      "memory_id": "znCqcI0BfUsSoeNTntd7", <can skip memory_id if skipped step2>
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

## その他のユースケース

上記の例は、構築できるワークフローのごく一部です。Flow Framework プラグインには、さまざまなシナリオ向けに作られたテンプレートがあらかじめ用意されています。各種ワークフロー用の[置換テンプレート](https://github.com/opensearch-project/flow-framework/tree/2.13/src/main/resources/substitutionTemplates)と、それぞれの[デフォルト設定](https://github.com/opensearch-project/flow-framework/tree/2.13/src/main/resources/defaults)を参照してください。

これらを参考にすれば、要件に合った他の自動化ワークフローを見つけて実装できます。

## まとめ

Flow Framework プラグインを使うことで、複数のステップからなる複雑なセットアップを、1 回のシンプルな API 呼び出しに置き換えました。この方法は DeepSeek に限らず、Cohere や OpenAI など他の主要 LLM プロバイダーのモデルをデプロイするときにも使えます。さまざまなモデルを試す場合でも、本番環境を構築する場合でも、Flow Framework プラグインを使えば LLM との連携をより速く、確実にセットアップできます。
