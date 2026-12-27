---
title: "[翻訳] ML まわりはいったいどうなっているのか?"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "neuralsearch", "vectorsearch", "knn"]
publication_name: "opensearch"
published: true
published_at: 2023-11-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/what-in-the-ml-is-going-on-around-here/

素の状態でインストールした OpenSearch から、テキストをベクトル化して k-NN を有効にしたインデックスに格納するところまで進めるのは、ちょっとした学習課題くらいのつもりでした。手順だけ見れば簡単そうに思えます。ML ノードとして指定したノードにモデルをアップロードし、ロードして、テキストを取り込みながらベクトルとして保存するだけです。ところが、調べたり、人に聞いたり、試したり、コピー＆ペーストしたりを何度も繰り返すことになり、見込みが甘かったことを思い知りました。私の苦労を皆さんの教訓にしてください。本記事では、Dev Tools のコンソールと大量のコピペだけを使って、事前学習済みモデルを手作業で OpenSearch にロードするまでの道のりを記録します。私が調べものに費やした時間を、皆さんが節約できればと思います。

本記事のゴールは、テキストを取り込んでベクトルとして保存できるようになるところまでです。私がやりたかったのはそれだけでした。

## 機械学習? その前に人間の学習が必要でした

話があちこちに寄り道することをお許しください。この作業ですっかり息が上がってしまいましたが (興奮のせいです、本当に!)、ゼロから何かを動かすまでの道のりを少しでも楽にする手助けをしたいと思っています。どんな手順が必要なのか、どこから始めればよいのか。私は ml-framework のドキュメントページ ([こちら](https://opensearch.org/docs/latest/ml-commons-plugin/ml-framework/)) から始めました。どうやらモデルを登録する必要があるようです。サンプルのリクエストを実行してみると、「ML ノード」として指定したノードが必要だとわかりました。私のクラスタにはノードが 1 つしかないので、ひとまずこの要件を無効にすることにしました。

### 寄り道: Settings API

まずクラスタ設定のドキュメント ([こちら](https://opensearch.org/docs/latest/api-reference/cluster-api/cluster-settings/)) を読み、リクエストの基本的な書き方はわかりました。あとは設定名がわかれば済みます。お恥ずかしい話ですが、実際の設定名を見つけるには「opensearch ml cluster settings」でググる必要がありました (設定名は OpenSearch のクラスタ設定ドキュメントの[こちら](https://opensearch.org/docs/latest/ml-commons-plugin/cluster-settings/)にあります)。最終的に、次のリクエストを組み立てられました。

```
# I want to be able to register a model via url as well as perform ML tasks
# on any node in the cluster regardless of its role. 

PUT _cluster/settings
{
  "persistent": {
      "plugins.ml_commons.allow_registering_model_via_url": true,
      "plugins.ml_commons.only_run_on_ml_node": false
  }
}
```

うまくいきました。これでようやく始められそうです。モデルをアップロードしてみましょう。

```
POST /_plugins/_ml/models/_upload
{
  "name": "all-MiniLM-L6-v2",
  "version": "1.0.0",
  "description": "test model",
  "model_format": "TORCH_SCRIPT",
  "model_config": {
    "model_type": "bert",
    "embedding_dimension": 384,
    "framework_type": "sentence_transformers"
  },
  "url": "https://github.com/opensearch-project/ml-commons/raw/2.x/ml-algorithms/src/test/resources/org/opensearch/ml/engine/algorithms/text_embedding/all-MiniLM-L6-v2_torchscript_sentence-transformer.zip?raw=true"
}
```

レスポンスは予想どおりで、新しいタスク ID が返ってきました。

```json
{
  "task_id": "GeLGTIoBKue4OlrZmck7",
  "status": "CREATED"
}
```

タスクの進み具合を確認してみます。

```
GET /_plugins/_ml/tasks/GeLGTIoBKue4OlrZmck7
```

レスポンスは期待したものとは違いました。失敗したと書いてあります。

```json
{
  "task_type": "REGISTER_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "FAILED",
  "worker_node": [
    "_QJb--HRS2-7lfq5DCWMiQ"
  ],
  "create_time": 1693505198395,
  "last_update_time": 1693505199947,
  "error": "model content changed",
  "is_async": true
}
```

### 教訓 1: モデルのハッシュ値フィールド

失敗したことは明らかですが、`model content changed` というエラーメッセージからは何もわかりません。何かが足りていないようです。

…*ここから `MLModel.java` を読み込み、[公開 Slack チャンネル](https://opensearch.org/blog/what-in-the-ml-is-going-on-around-here/...)で助けを求め続けた数時間を早送りでお届けします*…

結局、サンプルが間違っていました。`model_content_hash_value` というフィールドが抜けていたのです。この値は zip ファイルの `sha256` チェックサムです。ドキュメントのサンプルに載っていないモデルを使う場合は、zip ファイルの `sha256` チェックサムを計算し、`model_content_hash_value` フィールドに指定する必要があります。残念ながら、このフィールドについてのドキュメントはありませんでした。そこで **[Issue 4966](https://github.com/opensearch-project/documentation-website/issues/4966)** を起票しました。

モデルの zip ファイルをダウンロードしたあと、次のように自分でチェックサムを計算できました。

```bash
$ shasum -a 256 all-MiniLM-L6-v2_torchscript_sentence-transformer.zip
9376c2ebd7c83f99ec2526323786c348d2382e6d86576f750c89ea544d6bbb14  all-MiniLM-L6-v2_torchscript_sentence-transformer.zip
```

ここでの教訓は、URL を指定してモデルを登録する API リクエストは、自分で組み立てる部分があるということです。なお、[「事前学習済み」モデル](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#supported-pretrained-models)を登録する場合は、このフィールドは必須ではないようです。

### 教訓 2: モデルグループ

私はモデルグループ ID を渡さずにモデルをアップロードしようとしていました。この場合、OpenSearch はリクエストで指定した名前と同じ名前のモデルグループを自動で作成します。私の場合は `all-MiniLM-L6-v2` です。そのため、次に同じモデルをアップロードしようとすると、その名前は特定のモデル ID ですでに使われていると何度も言われました。API で利用可能なモデルをすべて検索してみましたが、該当するモデルは見つかりません。代わりに*見つかった*のはモデルグループで、こちらは削除できました。まっさらな状態からやり直すため、作成したばかりのタスク、モデル、モデルグループを API ですべて削除しました。後述の寄り道「タスク、モデル、モデルグループ」を参考に、自分が納得できる形で整理してください。

エラーメッセージがわかりにくかったので、[Issue 1289](https://github.com/opensearch-project/ml-commons/issues/1289) を起票しました。

### 寄り道: タスク、モデル、モデルグループ

これから使う API の多くは、タスク ID、モデル ID、モデルグループ ID のいずれかを返します。返ってきた ID は、あとで自分で調べる必要があります。ここでは標準のツールだけを使っているので、Dev Tools のコンソールで特に役立ちそうなリクエスト例を挙げておきます。

```
# To see what models exist.
GET /_plugins/_ml/models/_search
{ "query": { "match_all": {} } }

# To delete a model
DELETE /_plugins/_ml/models/`model_id`

# To see the model groups that exist. 
GET /_plugins/_ml/model_groups/_search
{ "query": { "match_all": {} } }

# To delete a model group
DELETE /_plugins/_ml/model_groups/`model_group_id`

# To see the tasks that exist.
GET /_plugins/_ml/tasks/_search
{ "query": { "match_all": {} } }

# To delete a task
DELETE /_plugins/_ml/tasks/`task_id`
```

---

タスク、モデル、モデルグループの寄り道で ml-commons の API を独学していたところ、思わぬ発見がありました。ml-commons の API リファレンスページ ([こちら](https://opensearch.org/docs/latest/ml-commons-plugin/api/)) に、API リクエストの例が載っていたのです。この例はきちんとした形になっていて、私に足りなかった項目がすべて含まれていました。それがこちらです。

```
POST /_plugins/_ml/models/_register
{
    "name": "all-MiniLM-L6-v2",
    "version": "1.0.0",
    "description": "test model",
    "model_format": "TORCH_SCRIPT",
    "model_group_id": "FTNlQ4gBYW0Qyy5ZoxfR",
    "model_content_hash_value": "c15f0d2e62d872be5b5bc6c84d2e0f4921541e29fefbef51d59cc10a8ae30e0f",
    "model_config": {
        "model_type": "bert",
        "embedding_dimension": 384,
        "framework_type": "sentence_transformers",
       "all_config": "{\"_name_or_path\":\"nreimers/MiniLM-L6-H384-uncased\",\"architectures\":[\"BertModel\"],\"attention_probs_dropout_prob\":0.1,\"gradient_checkpointing\":false,\"hidden_act\":\"gelu\",\"hidden_dropout_prob\":0.1,\"hidden_size\":384,\"initializer_range\":0.02,\"intermediate_size\":1536,\"layer_norm_eps\":1e-12,\"max_position_embeddings\":512,\"model_type\":\"bert\",\"num_attention_heads\":12,\"num_hidden_layers\":6,\"pad_token_id\":0,\"position_embedding_type\":\"absolute\",\"transformers_version\":\"4.8.2\",\"type_vocab_size\":2,\"use_cache\":true,\"vocab_size\":30522}"
    },
    "url": "https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.1/torch_script/sentence-transformers_all-MiniLM-L6-v2-1.0.1-torch_script.zip"
}
```

それでも、「別のモデルを使う場合、model_config に何を指定すればよいのか」という疑問は残ります。そんなとき、「事前学習済みモデル (pretrained model)」と呼ばれるものを使う、*また別の*リクエスト例を見つけました。次のリクエストを見てください。

```
POST /_plugins/_ml/models/_upload
{
  "name": "huggingface/sentence-transformers/all-MiniLM-L12-v2",
  "version": "1.0.1",
  "model_format": "TORCH_SCRIPT"
}
```

なぜこのリクエストはこれほど短く、ほかのリクエストはあれほど長いのでしょうか。私たちはこれらを「事前学習済みモデル」と呼んでいますが、事前学習済みモデルは世の中に大量にあり、OpenSearch 専用のものではありません。そのうち一部のモデルを、OpenSearch が標準でサポートしています。要件に合うモデルがその中にあれば、それを使うことで時間を節約できます。[サポートされている事前学習済みモデル](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#supported-pretrained-models)の一覧を参照してください。

ここから先は、事前学習済みモデルを使うことにします。いくつか教訓を得たので、タスク、モデル、モデルグループをすべて削除して、もう一度やり直します。

---

## 第 1 場 第 2 幕: モデルグループを作成してモデルを登録する

もう一度挑戦します。今回は、アップロードするモデルをすべてまとめて置くためのモデルグループを作成します。こちらです。

```
POST /_plugins/_ml/model_groups/_register
{
    "name": "i_eat_pieces_of_ml_model_groups_like_you_for_breakfast",
    "description": "This is Nate trying to make sense of the world."
}

# Response
{
  "model_group_id": "HeO3j4oBKue4OlrZrAL4",
  "status": "CREATED"
}
```

では、`model_group_id` を渡して、このモデルグループに事前学習済みモデルを登録してみましょう。

```
POST /_plugins/_ml/models/_register
{
    "name": "huggingface/sentence-transformers/all-MiniLM-L12-v2",
    "model_group_id":"HeO3j4oBKue4OlrZrAL4",
    "version": "1.0.1",
    "model_format": "TORCH_SCRIPT"
}

# Response
{
  "task_id": "Q-PAj4oBKue4OlrZ-gLf",
  "status": "CREATED"
}

# Task Status
{
    "model_id": "R-PAj4oBKue4OlrZ_QJ_",
    "task_type": "REGISTER_MODEL",
    "function_name": "TEXT_EMBEDDING",
    "state": "COMPLETED",
    "worker_node": [
    "_QJb--HRS2-7lfq5DCWMiQ"
    ],
    "create_time": 1694628903647,
    "last_update_time": 1694628916260,
    "is_async": true
}
```

これは大成功と言ってよいでしょう。モデルを OpenSearch に登録できました (つまり、OpenSearch のモデル用インデックスにモデルが存在する状態です)。ただし [ml-framework](https://opensearch.org/docs/latest/ml-commons-plugin/ml-framework/) のドキュメントによると、まだモデルをロードする必要があります。ロードとは、モデルをメモリに読み込む処理です。モデル ID は手元にあるので、試してみましょう。

```
POST /_plugins/_ml/models/R-PAj4oBKue4OlrZ_QJ_/_load

# Response
{
    "task_id": "yeOukIoBKue4OlrZ6gMO",
    "status": "CREATED"
}

# Task Details
{
    "model_id": "R-PAj4oBKue4OlrZ_QJ_",
    "task_type": "DEPLOY_MODEL",
    "function_name": "TEXT_EMBEDDING",
    "state": "COMPLETED",
    "worker_node": [
    "_QJb--HRS2-7lfq5DCWMiQ"
    ],
    "create_time": 1694644496910,
    "last_update_time": 1694644503323,
    "is_async": true
}
```

これも成功です。さて、いよいよ肝心の問題です。自分のテキストやドキュメントを取り込むときに、どうすればベクトル化できるのでしょうか。

## Neural Search プラグイン

答えは [Neural Search プラグイン](https://opensearch.org/docs/latest/search-plugins/neural-search/)です。このプラグインは、取り込み時と検索時にテキストとベクトルの間を変換します。今回のゴールは自分で用意したテキストを取り込むことだけなので、ゴールはかなり近づいてきたようです。

```
PUT _ingest/pipeline/i-eat-pieces-of-nlp-pipelines-for-breakfast
{
  "description": "An example neural search pipeline",
  "processors" : [
    {
      "text_embedding": {
        "model_id": "R-PAj4oBKue4OlrZ_QJ_",
        "field_map": {
          "passage_text": "passage_embedding"
        }
      }
    }
  ]
}

# Response
{
"acknowledged": true
}
```

ここからは、私がそれなりに慣れている作業です。取り込んだドキュメントは実際のインデックスに入れる必要があるので、ドキュメントのサンプルにならってインデックスを作成します。

```
PUT /super-awesome-nlp-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "i-eat-pieces-of-nlp-pipelines-for-breakfast"
  },
  "mappings": {
    "properties": {
      "passage_embedding": {
        "type": "knn_vector",
        "dimension": int,
        "method": {
          "name": "string",
          "space_type": "string",
          "engine": "string",
          "parameters": json_object
        }
      },
      "passage_text": {
        "type": "text"
      },
    }
  }
}
```

レスポンスはどうでしょうか。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "parse_exception",
        "reason": "Failed to parse content to map"
      }
    ],
    "type": "parse_exception",
    "reason": "Failed to parse content to map",
    "caused_by": {
      "type": "json_parse_exception",
      "reason": "Unrecognized token 'int': was expecting (JSON String, Number, Array, Object or token 'null', 'true' or 'false')\n at [Source: (byte[])\"{\n    \"settings\": {\n        \"index.knn\": true,\n        \"default_pipeline\": \"i-eat-pieces-of-nlp-pipelines-for-breakfast\"\n    },\n    \"mappings\": {\n        \"properties\": {\n            \"passage_embedding\": {\n                \"type\": \"knn_vector\",\n                \"dimension\": int,\n                \"method\": {\n                    \"name\": \"string\",\n                    \"space_type\": \"string\",\n                    \"engine\": \"string\",\n                    \"parameters\": json_object\n                }\n         \"[truncated 113 bytes]; line: 10, column: 34]"
    }
  },
  "status": 400
}
```

またしてもダメでした。幸い、このリクエストについては Slack ですぐに回答をもらえました。今回も、自分で組み立てる部分があったのです。

## 寄り道 3: k-NN インデックスを正しく作成する

このサンプルのリクエストは、一部を自分で埋めて使う前提のものでした。具体的には、`dimension` の値と、`method` オブジェクト内の値です。これらを埋めていきます。

```
        "dimension": int,
        "method": {
          "name": "string",
          "space_type": "string",
          "engine": "string",
          "parameters": json_object
        }
```

[事前学習済みモデル](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/)のページによると、私のモデルの次元数は 384 です。`int` を `384` に置き換えます。

次は k-NN の `method` ですが、ここに何を指定すればよいのか理解するのにとても苦労しました。**必須**のフィールドは name だけです。例を単純にするため、ここではデフォルト値を使います。ドキュメントの内容を、ざっと読める程度にまとめておきます。

- エンジンは `nmslib`、`faiss`、`lucene` の 3 種類のいずれかです。
- `nmslib` エンジンは `hnsw` をサポートします。name を指定してエンジンを指定しない場合は、`nmslib` がデフォルトになります。
- `faiss` エンジンは `hnsw` と `ivf` の 2 つのメソッドをサポートします。
- `lucene` エンジンは `hnsw` メソッドをサポートします。

ここではメソッド名に `hnsw` だけを指定します。この場合、エンジンはデフォルトの `nmslib` になります。k-NN インデックスを作成するリクエストは次のとおりです。

```
PUT /super-awesome-nlp-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "i-eat-pieces-of-nlp-pipelines-for-breakfast"
  },
  "mappings": {
    "properties": {
      "passage_embedding": {
        "type": "knn_vector",
        "dimension": 384,
        "method": {
          "name": "hnsw"
        }
      },
      "passage_text": {
        "type": "text"
      }
    }
  }
}

# The Response
{
    "acknowledged": true,
    "shards_acknowledged": true,
    "index": "super-awesome-nlp-index"
}
```

やりました! Neural Search パイプラインに関連付けた k-NN インデックスを作成できました。さて、何をしようとしていたのでしたっけ。そうでした、テキストを取り込んでベクトル化したいだけでした。もうすぐゴールのはずです。

```
POST /super-awesome-nlp-index/_doc
{
   "passage_text": "Why did the chicken cross the road? To get to the other side."
}

# The Response
{
    "_index": "super-awesome-nlp-index",
    "_id": "SOPsmYoBKue4OlrZShCY",
    "_version": 1,
    "result": "created",
    "_shards": {
        "total": 2,
        "successful": 1,
        "failed": 0
    },
    "_seq_no": 0,
    "_primary_term": 1
}
```

私のジョークは取り込まれたようです。自分の目で確かめるため、簡単な検索をしてベクトルが返ってくるか見てみます。繰り返しになりますが、このベクトルの「次元数」は 384 なので、値が 384 個並びます。一部は省略しています。

```json
{
  "took": 0,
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
    "max_score": 1,
    "hits": [
      {
        "_index": "super-awesome-nlp-index",
        "_id": "SOPsmYoBKue4OlrZShCY",
        "_score": 1,
        "_source": {
          "passage_embedding": [
            0.09026472,
            0.022673616,
            -0.027812438,
            0.09684542,
            0.083259515,
            0.04510128,
            0.05745254,
            # SNIP!
          ],
          "passage_text": "Why did the chicken cross the road? To get to the other side."
        }
      }
    ]
  }
}
```

ここで終わりにします。ML モデルと Neural Search パイプラインに関連付けた k-NN インデックスを作るというゴールは達成できました。今のところ大きな予定はありませんが、親父ギャグに関しては可能性は無限大です。次回もお楽しみに。
