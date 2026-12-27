---
title: "[翻訳] クエリを書かせず埋めさせる: OpenSearch 検索テンプレートを使った LLM のクエリ生成"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "llm", "ai", "agent"]
publication_name: "opensearch"
published: true
published_at: 2026-12-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/fill-dont-write-llm-query-generation-with-opensearch-search-templates/

:::message
**TL;DR:** OpenSearch 3.10 では、エージェント検索 (agentic search) が登録済みの検索テンプレートのパラメータを埋められるようになりました。LLM がクエリ全体を書く必要はありません。テストでは平均 3.4 倍高速になり、トークン消費は大幅に減り、必須のフィルタもより一貫して適用されました。良い結果を得るには、データに合ったパラメータの説明を書くことが重要です。テンプレートで表現できない質問に対しては、モデルがクエリを直接書きます。
:::

これまでの OpenSearch でも、エージェント検索に[検索テンプレートを例として渡す](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/search-templates/)ことができ、大規模言語モデル (LLM) はそれを参考にしてクエリを書いていました。OpenSearch 3.10 では、テンプレートを登録しておくと、LLM はそのパラメータだけを埋めればよくなります。OpenSearch は保存されたテンプレートからクエリをレンダリングします。本記事では、テンプレートを埋める方法とクエリ全体を書く方法を比較します。あわせて、テンプレートからパラメータスキーマを導出する仕組み、テンプレートを OpenSearch で埋めるかエージェントサーバーで埋めるかの選び方、モデルが生成する値を改善するためのパラメータ説明の書き直し方を説明します。

## 前提条件

エージェント検索のテンプレート機能には OpenSearch 3.10 以降が必要で、デフォルトでは無効になっています。マルチテナンシーは無効にしておく必要があります。エージェントサーバーを使う方法では、モデルプロバイダーとして Amazon Bedrock が必要です。それぞれの方法で必要なクラスタ設定や Security プラグインの権限を含む要件の一覧は、[Filling search templates](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/agentic-search-templates/) を参照してください。

エージェント検索を初めて使う場合は、[Agentic search](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/) を参照してください。

## テンプレートを埋める処理の 2 つの段階

検索テンプレートは、Mustache テンプレート言語で書かれた保存済みのクエリです。テンプレートには、リクエストごとに変わる部分のプレースホルダーがあり、値を代入する位置を示します。たとえば商品検索は、タイトルに対する `match` クエリに任意のカテゴリフィルタを組み合わせることが多く、検索テキストとカテゴリがリクエストごとに変わる部分になります。

テンプレートを埋める処理は、次の 2 つの段階に分かれます。

- 登録時に、OpenSearch はテンプレート本体を読んで「パラメータスキーマ」を導出します。パラメータスキーマには、各パラメータの名前と型、必須かどうか、役割の説明、そして値が固定の集合に限られる場合は取りうる値が含まれます。テンプレートを登録するのは 1 回だけで、スキーマの導出と保存は OpenSearch が行います。
- クエリ時には、エージェントはパラメータスキーマと質問だけをモデルに渡します。モデルはそれらのパラメータの値を返し、OpenSearch はその値をテンプレートに代入してクエリを作成し、実行します。

以下のアニメーションで、同じ質問に対する 2 つの方法を比較します。

![](/images/fill-dont-write-llm-query-generation-with/c97a51500295.gif)
*同じ質問に対して、テンプレートを埋める方法 (左) ではモデルが書くのは 4 つの値だけですが、クエリを直接書く方法 (右) ではリクエスト本文全体を書きます。*

生成リクエストのコストとレイテンシは、モデルが出力するトークン数に応じて増えます。クエリ全体を書く場合、モデルは `_search` の本文全体を出力するため、クエリが複雑になるほど出力も長くなります。テンプレートを埋める場合、モデルが出力するのは少数の値だけで、その数はテンプレートの大きさに関係なく小さいままです。テンプレートからクエリへのレンダリングは OpenSearch 内で行われ、テンプレートが大きくても小さくても所要時間はほぼ変わりません。

5 つのインデックスと 2 つのモデルでテストしたところ、クエリ構造の大部分を定義したテンプレートを埋める方法は、同等のクエリを直接書く方法より平均 3.4 倍高速で、出力トークンも大幅に少なくなりました。テンプレートが定義するクエリ構造が多いほどモデルが書くトークンは少なくなり、レイテンシとコストの改善幅も大きくなります。一方、そのようなテンプレートを高速なモデルと組み合わせた場合は、どちらの方法でもモデルが出力するトークン数が同程度だったため、レイテンシはほぼ同じでした。また、必須のフィルタをテンプレートに含めておけば、モデルがそのフィルタを追加するかどうかに左右されないため、テンプレートを埋めたクエリの方が必須ルールをより一貫して適用できました。

## テンプレートのエンドポイントを有効にする

テンプレートのエンドポイントは実験的な機能で、デフォルトでは無効です。有効にするには、次のクラスタ設定を更新します。

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.agentic_search_template_enabled": true
  }
}
```

この設定を有効にすると、実行時に `SearchTemplateFillTool` も使えるようになります。

ローカル環境で手順を試す場合は、次の設定を有効にします。

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.trusted_connector_endpoints_regex": [
      "^http://127\\.0\\.0\\.1:8001/.*$",
      "^https://bedrock-runtime\\..*[a-z0-9-]\\.amazonaws\\.com/.*$"
    ],
    "plugins.ml_commons.connector.private_ip_enabled": true
  }
}
```

`127.0.0.1:8001` のパターンは、実際のエージェントサーバーのホストに合わせて範囲を絞ってください。正規表現のリストを置き換えるとデフォルトの値は消えるため、上のリストにはデフォルトの Amazon Bedrock ランタイムのパターンを残しています。このパターンは、本記事の `SearchTemplateFillTool` の例で使います。クラスタで使っている他のモデルプロバイダーのエンドポイントがあれば、それも戻してください。これらの設定の詳細は、[ML Commons cluster settings](https://docs.opensearch.org/latest/ml-commons-plugin/cluster-settings/) を参照してください。

## 検索テンプレートを登録する

検索対象のインデックスを作成します。この例では小さな商品カタログを使います。

```json
PUT products
{
  "mappings": {
    "properties": {
      "title":    { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
      "category": { "type": "keyword" },
      "price":    { "type": "float" }
    }
  }
}
```

サンプルの商品を 4 件インデックスに取り込みます。

```json
POST /_bulk?refresh=true
{ "index": { "_index": "products", "_id": "1" } }
{ "title": "leather dress shoes", "category": "footwear", "price": 210.0 }
{ "index": { "_index": "products", "_id": "2" } }
{ "title": "trail running shoes", "category": "footwear", "price": 120.0 }
{ "index": { "_index": "products", "_id": "3" } }
{ "title": "canvas shoes", "category": "footwear", "price": 45.0 }
{ "index": { "_index": "products", "_id": "4" } }
{ "title": "wool hiking socks", "category": "apparel", "price": 18.0 }
```

次に、検索テンプレートを Mustache スクリプトとして保存します。本文は JSON オブジェクトではなく文字列として保存してください。`{{#category}}` のような条件付きセクションを使う本文は、レンダリングされるまで有効な JSON にならないためです。

```json
PUT _scripts/product_search
{
  "script": {
    "lang": "mustache",
    "source": "{\"query\":{\"bool\":{\"must\":[{\"match\":{\"title\":\"{{query_text}}\"}}],\"filter\":[{{#category}}{\"term\":{\"category\":\"{{category}}\"}}{{/category}}]}},{{#sort_by}}\"sort\":[{\"{{sort_by}}\":\"desc\"}],{{/sort_by}}\"size\":{{size}}}"
  }
}
```

以下は、上のテンプレートをエスケープせずに書いたものです。プレースホルダーがモデルの埋める部分です。`query_text` は検索テキスト、`category` は任意のフィルタ、`sort_by` はソートに使うフィールド、`size` は返す結果の件数です。

```json
{
  "query": {
    "bool": {
      "must": [ { "match": { "title": "{{query_text}}" } } ],
      "filter": [
        {{#category}}{ "term": { "category": "{{category}}" } }{{/category}}
      ]
    }
  },
  {{#sort_by}}"sort": [ { "{{sort_by}}": "desc" } ],{{/sort_by}}
  "size": {{size}}
}
```

`category` と `sort_by` を Mustache のセクションで囲むと、それらは任意のパラメータになります。モデルがどちらかを省略すると、レンダリングされたクエリにはその句が含まれません。

次に、エージェントが使えるように、このテンプレートをエージェント検索テンプレートとして登録します。テンプレート ID と対象のインデックスを指定します。説明 (description) は任意で、省略すると OpenSearch がテンプレート本体から導出します。

```json
POST /_plugins/_ml/agentic_search_templates
{
  "template_id": "product_search",
  "index": "products",
  "description": "Product catalog search"
}
```

レスポンスで、テンプレートが作成されたことを確認できます。

```json
{ "template_id": "product_search", "status": "created" }
```

OpenSearch は登録時にテンプレートを検証するため、無効なテンプレートは登録の段階で拒否されます。

登録時に、OpenSearch はテンプレート本体とインデックスのマッピングからパラメータスキーマを自動的に導出します。各パラメータの型、必須かどうか、選択できるフィールドを、モデルを呼び出さずに特定します。導出されたスキーマを確認するには、次のリクエストを送信します。

```json
GET /_plugins/_ml/agentic_search_templates/product_search
```

レスポンスには `param_schema` が含まれます。

- `query_text` は Mustache のセクションで囲まれていないため、必須です。検索対象が `title` フィールドなので、説明には `title` フィールドの名前が入ります。
- `category` は専用の Mustache セクション (`{{#category}}...{{/category}}`) で囲まれているため、任意です。モデルがこのパラメータを省略しても、クエリは有効なままです。
- `sort_by` には、インデックスのマッピングから導出された `enum` が含まれます。`title` は `text` フィールドでソートできないため、サブフィールドの `title.keyword` だけがリストに入ります。
- `size` はテンプレート内で引用符で囲まれていないため、OpenSearch は数値と推論します。

スキーマ全体は次のとおりです。

```json
{
  "query_text": {
    "type": "string",
    "required": true,
    "description": "Full-text query matched against the title field."
  },
  "category": {
    "type": "string",
    "required": false,
    "description": "Filter by exact category value."
  },
  "sort_by": {
    "type": "string",
    "required": false,
    "description": "Field to sort results by.",
    "enum": [ "category", "price", "title.keyword" ],
    "source": "mapping"
  },
  "size": {
    "type": "number",
    "required": true,
    "description": "Number of results to return."
  }
}
```

モデルが各パラメータの値を生成するときに受け取る情報は、これらの説明と許可された値です。そのため、ここを調整すると生成される値が最も大きく変わります。詳細は、後述の「パラメータの説明で結果を改善する」を参照してください。導出を完全に省きたい場合は、登録リクエストで独自の `param_schema` を渡します。OpenSearch はそれを検証し、送られたとおりに保存します。

OpenSearch はテンプレート全体を表す 1 行の説明も導出し、説明を自分で指定しなかった場合はそれを保存します。上の登録リクエストから `description` を省略した場合、保存される説明は次のようになります。

```text
Full-text search over title; filters by category; sortable.
```

エージェントは複数のテンプレートから 1 つを選ぶとき、テンプレートの説明を比較します。

## テンプレートを検索パイプラインに接続する

テンプレートを登録すると使える状態にはなりますが、検索リクエストとは結び付いていません。テンプレートを埋めるのは flow agent で、OpenSearch がどのエージェントを実行するかは検索パイプラインで指定します。flow agent は OpenSearch に直接登録することも、エージェントサーバーを呼び出すように構成することもできます。どちらの方法でも、検索パイプラインの設定は同じです。

すべての処理をクラスタ内で完結させたい場合、Amazon Bedrock 以外のモデルプロバイダーを使う場合、またはテンプレートを埋める処理の失敗をエラーとして返したい場合は、OpenSearch でテンプレートを埋める方法を選んでください。

すでに Amazon Bedrock でエージェントサーバーを運用していて、テンプレートを埋める処理が失敗したときにはクエリの直接生成に切り替えたい場合は、エージェントサーバーを選んでください。

### OpenSearch でテンプレートを埋める

OpenSearch では、`SearchTemplateFillTool` がモデルを呼び出し、クラスタ内でテンプレートをレンダリングします。使うには、まずモデルプロバイダーへのコネクタを作成します。

このツールは、モデルがツール呼び出し (tool call) の形でテンプレートのパラメータを返すことを前提にしています。そのため、コネクタの `request_body` には `${parameters.tool_configs:-}` と `${parameters.system_prompt}`、そして `${parameters.user_prompt}` か `${parameters.prompt}` のどちらかを含める必要があります。

[Model configuration](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/agent-customization/#model-configuration) に記載されているコネクタは、すでにこれらの要件を満たしています。

次に、コネクタを使う外部ホストのモデルを登録してデプロイします。コネクタ作成時のレスポンスに含まれる `connector_id` を指定します。

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Bedrock Claude Sonnet 4.5",
  "function_name": "remote",
  "connector_id": "PASTE_CONNECTOR_ID"
}
```

次に、`SearchTemplateFillTool` を含む flow agent を登録します。ツールの `parameters` にモデルとその `_llm_interface` を指定し、エージェントが埋めてよいテンプレートを、ツールの `config` の `template_ids` フィールドに JSON 文字列として列挙します。

```json
POST /_plugins/_ml/agents/_register
{
  "name": "Agentic Search Template-Fill Agent",
  "type": "flow",
  "tools": [
    {
      "type": "SearchTemplateFillTool",
      "parameters": {
        "model_id": "PASTE_MODEL_ID",
        "_llm_interface": "bedrock/converse/claude",
        "response_filter": "$.output.message.content[0].text"
      },
      "config": {
        "template_ids": "[\"product_search\"]"
      }
    }
  ]
}
```

`response_filter` パラメータは、ツールがクエリの直接生成に切り替えた場合にだけ使われます。レスポンスに含まれる `agent_id` は、後述の「検索パイプラインを作成する」で使います。

### エージェントサーバーでテンプレートを埋める

エージェントサーバーを使う場合は、コネクタがエージェントサーバーの呼び出し方を定義し、flow agent がそのコネクタを使います。まずコネクタを作成します。テンプレートを埋める処理と、エージェントサーバーへの質問の送信は、次のコネクタのフィールドで制御します。

- `parameters` には、埋めるテンプレートの `template_id` を含む固定値を指定します。`endpoint` にはエージェントサーバーのホストを設定します。
- `request_body` は JSON ペイロードのテンプレートです。OpenSearch は送信前に各 `${parameters.<name>}` プレースホルダーに値を代入します。`question` と `index_name` はクエリ時に検索リクエストから読み取り、`template_id` は前述の固定パラメータから読み取ります。

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Agentic Search Template-Fill Connector",
  "description": "Calls the agent server in template-fill mode.",
  "version": "1",
  "protocol": "http",
  "parameters": {
    "endpoint": "127.0.0.1:8001",
    "template_id": "product_search"
  },
  "credential": {
    "token": "replace-with-agent-server-token"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "http://${parameters.endpoint}/invoke",
      "headers": {
        "Content-Type": "application/json",
        "Authorization": "Bearer ${credential.token}"
      },
      "request_body": "{\"query\":\"${parameters.question}\",\"agent\":\"agentic_search\",\"context\":{\"index_name\":\"${parameters.index_name}\",\"template_id\":\"${parameters.template_id}\"},\"response_format\":\"inference_results\"}",
      "post_process_function": "connector.post_process.mlcommons.passthrough"
    }
  ]
}
```

以下は、読みやすいように整形した `request_body` です。

```json
{
  "query": "${parameters.question}",
  "agent": "agentic_search",
  "context": {
    "index_name": "${parameters.index_name}",
    "template_id": "${parameters.template_id}"
  },
  "response_format": "inference_results"
}
```

`context.template_id` キーで、埋めるテンプレートを選びます。このキーがない場合、同じコネクタはクエリを直接書きます。`response_format: inference_results` フィールドを指定すると、エージェントサーバーは生成したクエリを `inference_results` の JSON 構造で包んで返します。上のコネクタの `post_process_function` はこの構造を前提にしています。

`template_id` をコネクタに定義するため、使うテンプレートはコネクタの登録時に決まります。複数のクエリの形に対応するには、形ごとにコネクタとエージェントを登録するか、後述の「複数のテンプレートから選ぶ」で説明する候補のセットを使います。

次に、コネクタを呼び出す flow agent を登録します。前のレスポンスで返された `connector_id` を指定します。

```json
POST /_plugins/_ml/agents/_register
{
  "name": "Agentic Search Template-Fill Agent",
  "type": "flow",
  "description": "Generates OpenSearch DSL by filling a registered search template.",
  "tools": [
    {
      "type": "ConnectorTool",
      "name": "template_fill_generator",
      "description": "Fills a registered search template from a natural-language question.",
      "parameters": {
        "connector_id": "PASTE_CONNECTOR_ID",
        "connector_action": "predict"
      }
    }
  ]
}
```

### 検索パイプラインを作成する

最後に、検索パイプラインを作成します。`agentic_query_translator` リクエストプロセッサは、`agentic` 句をエージェントの呼び出しに変換します。`agent_id` はプロセッサ自身の設定から読み取ります。前のどちらかの節で登録した flow agent の `agent_id` を指定してください。

```json
PUT /_search/pipeline/product_agentic_pipeline
{
  "request_processors": [
    {
      "agentic_query_translator": {
        "agent_id": "PASTE_AGENT_ID"
      }
    }
  ],
  "response_processors": [
    {
      "agentic_context": {
        "dsl_query": true
      }
    }
  ]
}
```

レスポンスプロセッサは任意です。生成されたクエリが検索結果と一緒に返されるため、設定作業中は `dsl_query` を有効にしておくことをお勧めします。

## 質問する

パイプラインを設定したら、検索リクエストでパイプラインを指定し、`agentic` クエリ句に質問を入れて実行します。

```json
POST /products/_search?search_pipeline=product_agentic_pipeline
{
  "query": {
    "agentic": {
      "query_text": "the 2 most expensive footwear shoes"
    }
  }
}
```

OpenSearch がこのリクエストを処理すると、エージェントは質問と `product_search` のスキーマをモデルに送り、モデルはパラメータの値を返します。LLM の出力は実行ごとに変わることがあります。私たちのテストでは、`SearchTemplateFillTool` は次の値を返しました。

```json
{ "query_text": "footwear shoes", "sort_by": "price", "size": 2 }
```

OpenSearch はこれらの値をテンプレートに代入し、できあがったクエリを実行します。

```json
{
  "query": {
    "bool": {
      "must":   [ { "match": { "title": "footwear shoes" } } ],
      "filter": [ ]
    }
  },
  "sort": [ { "price": "desc" } ],
  "size": 2
}
```

レスポンスには、インデックス内の一致したドキュメントが含まれます。`dsl_query` を有効にしていれば、レスポンスの `ext.dsl_query` フィールドに上のクエリが入ります。このクエリを作るためにモデルが指定した値は、`query_text`、`sort_by`、`size` の 3 つです。sort 句があるのは、モデルが任意の `sort_by` パラメータを埋めたからです。モデルは任意の `category` パラメータを省略し、`footwear` を `query_text` に残しました。そのためクエリにはカテゴリフィルタがなく、タイトルが `shoes` に一致する他のカテゴリの商品も結果に含まれる可能性があります。サンプルデータでは、タイトルが一致する商品はすべて `footwear` カテゴリなので、結果はフィルタがある場合と同じです。ただし、`ext.dsl_query` を見るとフィルタが抜けていることがわかります。フィルタの語を `query_text` に入れさせない方法は、次の「パラメータの説明で結果を改善する」で説明します。

この質問に対してエージェントサーバーがテンプレートを埋めた場合も、同じクエリになります。ただし、エージェントサーバーはテンプレートを使わず、クエリを直接書くこともあります。私たちのテストでは、5 回中 3 回でエージェントがテンプレートを使いませんでした。

## パラメータの説明で結果を改善する

クエリの構造はテンプレートが決めるため、残る誤りの原因はたいていパラメータの値の誤りです。モデルが各パラメータについて受け取る情報はスキーマだけです。自動生成された説明でもよくあるケースには対応できますが、その説明はパラメータがクエリの中でどう使われるかを述べたもので、その値がデータの中で何を表すかは述べていません。

良い結果を得るには、パラメータの説明をデータに合わせて書き換えてください。私たちのテストでは、モデルの変更やプロンプトの変更よりも、説明の書き換えの方が結果に大きく影響しました。

わかりやすい例が単位です。重量フィールドの上限値を指定するパラメータを含むテンプレートがあるとします。OpenSearch はこのパラメータが範囲の上限を表すことはわかりますが、テンプレートから単位を推論することはできません。ユーザーが「重さ 1.5 キログラム未満のテント」を求めた場合、モデルは実際には価格に適用されるパラメータに `1.5` を返すかもしれません。どちらも数値なので、自動生成された説明だけでは判断材料が足りません。説明に単位を書いておけば、このあいまいさはなくなります。

前述の `product_search` の例にも同じ考え方が当てはまります。

- `query_text`: このパラメータは `match` 句で使われるため、全文検索の語を入れるべきです。前の例の `footwear` のようなフィルタの値は入れません。
- `sort_by`: 自動導出された選択肢には、インデックスのマッピングにあるソート可能なフィールドがすべて含まれます。その中には、このテンプレートでフィルタにすでに使っている `category` も入っています。ソートに使って意味のあるフィールドだけに絞ってください。
- `category`: 有効なカテゴリの値を指定して、モデルが使える値を明示します。

説明と許可された値は、次のように更新することをお勧めします。

```json
PUT /_plugins/_ml/agentic_search_templates/product_search
{
  "param_schema": {
    "query_text": {
      "description": "Product words only, such as a type or material. Do not include filters such as price, category, or availability."
    },
    "category": {
      "description": "Exact product category, one of: footwear, apparel. When the question names a category, set it here and leave it out of query_text."
    },
    "sort_by": {
      "description": "Field to sort results by.",
      "enum": [ "price", "title.keyword" ]
    }
  }
}
```

更新操作は、新しい説明を保存済みのスキーマにマージします。そのため、変更したいフィールドだけを指定すれば十分です。テンプレート本体で参照されていないパラメータを指定すると拒否されます。

エージェントサーバーは各テンプレートのスキーマを最大 1 分間キャッシュするため、スキーマの更新が反映されるまでに最大 1 分かかることがあります。`SearchTemplateFillTool` には更新がすぐに反映されます。

パラメータの説明に対する以下の変更が、結果に最も大きく影響します。

- 数値パラメータには単位とスケールを書く。この情報がないと、モデルは別々のフィールドの金額、期間、距離を簡単に取り違えます。
- 受け付ける値と、それを使う場面を書く。フィルタのパラメータには、許可される値を列挙し、いつ設定するかを説明します。そうしないと、モデルがフィルタの語を全文検索のパラメータに入れることがあります。
- パラメータに入れてはいけないものを書く。パラメータに入れるべきものだけでなく、入れるべきでないものも説明します。私たちのテストでは、全文検索のパラメータに除外の指示を加えただけでは不十分でした。フィルタのパラメータにも受け付ける値を書いたことで、結果が改善しました。
- 許可される値を、データに関係するものに絞る。デフォルトでは、スキーマの導出は、フィールドを選ぶパラメータに対してマッピングされたすべてのフィールドを列挙します。ただし、ソートに使うフィールドを指定するパラメータでは、選択肢をソート可能なフィールドに限定します。それでも、これらのリストは必要以上に広いことがよくあります。
- スキーマの導出でデフォルト値が見つからない任意パラメータには、デフォルト値を書く。こうすると、モデルは適当な値を生成せず、パラメータを省略しやすくなります。

これらの変更は必須ではありません。自動導出された説明のままでも、テンプレートは動作します。誤った結果を返す質問が見つかったら、そのつど説明を改善していけば十分です。

## テンプレートで表現できない質問

テンプレートが扱えるのは、決まった範囲の質問です。たとえば、ユーザーが「カテゴリごとの平均価格は?」と尋ねたとします。これには集計 (aggregation) が必要ですが、`product_search` テンプレートは集計に対応していません。それでもモデルがテンプレートを埋めようとすると、できあがったクエリは正常に実行されても、別の質問に対する答えを返すおそれがあります。

このような場合、モデルはテンプレートを埋めずに断ることができます。テンプレートを埋めるリクエストには必ず、そのテンプレートでは質問を表現できないとモデルが伝える手段が用意されています。モデルが断った場合、エージェント検索はテンプレートを使わない場合と同じ動作でクエリを直接生成します。その結果、テンプレートが対応する質問にはテンプレートを埋めたクエリが、テンプレートで表現できない質問には直接生成したクエリが使われます。

それ以外の失敗の扱いは、テンプレートをどこで埋めるかによって異なります。

- エージェントサーバー: テンプレートを読めない、LLM の呼び出しが失敗した、パラメータの値が無効、テンプレートのレンダリングに失敗したなど、テンプレートを埋める処理がどのような理由で失敗しても、クエリの直接生成に切り替えます。これらの失敗は呼び出し元には返されません。クエリの生成も失敗した場合、エージェントサーバーは `match_all` クエリを返します。
- `SearchTemplateFillTool`: 次の場合にクエリの直接生成に切り替えます。モデルが断った場合、検索対象のインデックスに使えるテンプレートがない場合、モデルがツールを呼び出さなかった場合、パラメータの値がスキーマに合わない場合、モデルが候補にないテンプレートを選んだ場合、テンプレートが単一の JSON オブジェクトとしてレンダリングできなかった場合です。一方、登録済みのテンプレートを読めない場合や、スロットリングなどで LLM の呼び出し自体が失敗した場合はエラーを返します。直接生成に切り替えずにエラーを返すようにするには、ツールの `config` に `"fallback_enabled": "false"` を設定します。

テンプレートのレンダリングは成功したものの、できあがったクエリがユーザーの意図に合っていない場合は、どちらの方法でもエラーになりません。モデルが断れることで、要求されたクエリを表現できないテンプレートを埋めてしまうことは起こりにくくなります。ただし、断られたリクエストには生成の呼び出しが 1 回ではなく 2 回必要です。そのため、レイテンシの改善が最も大きいのは、テンプレートが実際に対応できる質問です。

## 複数のテンプレートから選ぶ

1 つのインデックスに複数のテンプレートを登録し、エージェントが使えるようにできます。たとえば、キーワード検索のテンプレートとセマンティック検索のテンプレートの両方を用意できます。エージェントはユーザーの質問に基づいて、最も適したテンプレートを選びます。

`SearchTemplateFillTool` では、ツールの `config` の `template_ids` フィールドに候補のテンプレート ID を指定します。

```json
{
  "config": {
    "template_ids": "[\"product_search\", \"semantic_product_search\"]"
  }
}
```

ここで `semantic_product_search` は、`product_search` と同じ方法で登録した 2 つ目のテンプレートです。どちらの方法でも、登録されていないテンプレート ID はエラーにならずにスキップされます。エージェントサーバーは、ID をスキップしたときに警告をログに出力します。

エージェントサーバーでは、コネクタの設定で 2 つのフィールドを更新する必要があります。

まず、固定パラメータに候補のテンプレート ID を指定し、`template_id` のエントリを削除します。`template_id` と `template_ids` の両方を指定した場合、個別の ID も候補の 1 つとして追加されます。

```json
{
  "parameters": {
    "endpoint": "127.0.0.1:8001",
    "template_ids": "[\"product_search\", \"semantic_product_search\"]"
  }
}
```

次に、ペイロードを更新し、context に `template_id` ではなく `template_ids` を渡します。`${parameters.template_ids}` プレースホルダーは引用符で囲まないでください。パラメータの値はすでに JSON 配列なので、引用符を付けると無効なペイロードになります。

```text
{
  "query": "${parameters.question}",
  "agent": "agentic_search",
  "context": {
    "index_name": "${parameters.index_name}",
    "template_ids": ${parameters.template_ids}
  },
  "response_format": "inference_results"
}
```

このペイロードをエスケープし、コネクタの `request_body` フィールドの値として使います。

```text
{\"query\":\"${parameters.question}\",\"agent\":\"agentic_search\",\"context\":{\"index_name\":\"${parameters.index_name}\",\"template_ids\":${parameters.template_ids}},\"response_format\":\"inference_results\"}
```

複数のテンプレートが使える場合、エージェントは最も合うテンプレートを選び、1 回のステップで埋めます。テンプレートを選ぶための別のリクエストを、埋める前に送ることはありません。どちらの方法でも、候補のテンプレートは最大 8 個まで指定できます。

テンプレートは説明に基づいて選ばれるため、各テンプレートの登録時に説明を指定するか、OpenSearch が自動導出した説明を確認してください。

2 つの方法は、各テンプレートに関連付けられたインデックスの検証方法も異なります。

- `SearchTemplateFillTool`: 別のインデックスに対して登録されたテンプレートを常にスキップします。
- エージェントサーバー: リクエストに 2 つ以上の異なるテンプレート ID が含まれる場合にだけ、インデックスを確認します。この場合、登録されたインデックス名が `index_name` と完全に一致する必要があります。

質問に合うテンプレートがない場合、エージェントはテンプレートを埋めずに断り、クエリを直接生成できます。

## テンプレートに向いている検索

エージェント検索のテンプレートが最も役立つのは、検索語やフィルタの値は変わっても、クエリの構造が予測できる場合です。以下のような検索では、テンプレートの利用を検討してください。

- 商品・カタログ検索: 商品検索アプリケーションでは、通常一貫したクエリ構造を使います。ユーザーの語をタイトルと説明のフィールドに照合し、カテゴリ、ブランド、価格、在庫状況でフィルタし、関連度か価格でソートします。テンプレートはチューニング済みの関連度の設定をそのまま保ち、モデルは検索語とフィルタの値だけを指定します。たとえば「在庫ありで 150 ドル未満の防水ジャケット」や「いちばん安いウールの靴下」のような質問は、同じテンプレートで扱えます。
- 必須のフィルタがある検索: アプリケーションによっては、すべてのクエリにテナント ID、`is_active` フラグ、公開範囲やリージョンのフィールドなど特定のフィルタを含める必要があります。これらのフィルタをテンプレートに含めておけば、レンダリングされるすべてのクエリにフィルタが入ります。ただし、テンプレートが制約するのはエージェントが生成するクエリだけです。ドキュメントレベルのセキュリティの代わりにはなりません。
- 関連度の設定を手作業でチューニングしている検索: フィールドのブースト、`function_score`、減衰関数 (decay function) など、慎重なチューニングが必要な設定をクエリに含めている場合に、テンプレートは役立ちます。テンプレートはこの設定を保ったまま、スコアリングのロジックに手を加えずに、モデルが検索語とフィルタを変えられるようにします。モデルがクエリ本文全体を生成する必要がなくなるため、レイテンシも大きく改善できます。

クエリの構造を事前に予測できない自由度の高い検索や、集計が必要な分析的な質問には、引き続きクエリの直接生成が適しています。

モデルはテンプレートで表現できない質問を断れるため、2 つの方法を組み合わせることもできます。アプリケーションで最も頻繁に処理する検索にはテンプレートを登録し、それ以外はモデルにクエリを直接生成させます。

## 次のステップ

エージェント検索のテンプレートを試すには、まずアプリケーションですでに使っている検索のテンプレートを作成してください。テンプレートが扱える質問をしてみて、`ext.dsl_query` フィールドに入った生成クエリと、アプリケーションが現在送っているクエリを比較します。

テンプレートが動作したら、自動導出されたパラメータの説明をデータに合わせて改善します。モデルが生成するパラメータの値を改善するうえで、最も見込みがあるのはこの変更です。

本記事で使ったコンポーネントの詳細は、以下のリソースを参照してください。

- [Filling search templates in agentic search](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/agentic-search-templates/): OpenSearch の `SearchTemplateFillTool` とエージェントサーバーの両方のセットアップ手順
- [Agentic search](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/): 対応しているエージェントの種類を含む、エージェント検索の設定リファレンス
- [Search templates](https://docs.opensearch.org/latest/search-plugins/search-template/): Mustache の構文、条件付きセクション、`_render/template` エンドポイントのリファレンス
- [Agentic query translator processor](https://docs.opensearch.org/latest/search-plugins/search-pipelines/agentic-query-translator-processor/): エージェントを呼び出す検索パイプラインプロセッサの設定リファレンス

テンプレート化したクエリの例や、テンプレートで表現できない質問の例は、[OpenSearch フォーラム](https://forum.opensearch.org/) で共有してください。
