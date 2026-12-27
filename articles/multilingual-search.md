---
title: "[翻訳] OpenSearch による多言語検索"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "semanticsearch", "multilingual", "embedding", "search"]
publication_name: "opensearch"
published: true
published_at: 2024-04-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/multilingual-search/

従来のテキスト検索 (lexical search) では、検索結果を改善するためにテキスト解析をよく使います。OpenSearch は [analyzer](https://opensearch.org/docs/latest/analyzers/) を使い、テキストフィールドをインデックスに格納する前に整形、トークン化、変換します。たとえば `<p><b>Actions</b> speak louder than <em>words</em></p>` をインデックスすると、[`action`, `speak`, `loud`, `word`] というトークンがインデックスされます。どのトークンができるかは、テキストフィールドに定義した analyzer によって変わります。

近年は、これとは別のアプローチも登場しています。セマンティック検索は、検索クエリの文脈と意図を考慮します。そのために、`embeddings` (埋め込み) によってテキストをベクトルに変換します。これにより、単語が一致していなくても意味的に近いドキュメントを見つけられます。

セマンティック検索は、検索クエリの意図を理解するだけでなく、多言語検索にも役立つでしょうか。EC サイトを運営していて、商品カタログを持っている場合を考えてみます。従来のテキスト検索では、次のような課題があります。

- カタログが 1 つの言語で書かれていて、ユーザーが別の言語で検索したらどうなるか
- カタログの商品がそれぞれ異なる言語で定義されていたらどうするか
- [OpenSearch の言語 analyzer](https://opensearch.org/docs/latest/analyzers/language-analyzers/) が標準でサポートしていない言語 (ヘブライ語など) で書かれた検索リクエストや商品をどう扱うか

これらの課題の一部は、スキーマの変更、独自コード、ETL (extract, transform, and load) パイプラインで解決できます。しかし、こうした方法はコードベースを大幅に複雑にし、開発と保守の手間もかかります。本記事では、多言語の埋め込みモデルを使ったセマンティック検索でこれらの課題を解決する方法を説明します。

## 多言語モデル

テキストをベクトルに変換する処理は、セマンティック検索の中核です。埋め込みモデルは大量のデータで学習されており、実世界のデータが持つ性質や関係性を捉えた形でテキストをベクトルに変換できます。埋め込みモデルの中には複数の言語で学習されたものがあり、これを使うと複数の言語をまたいで検索できます。例として、[Cohere の多言語埋め込みモデル](https://docs.cohere.com/docs/multilingual-language-models)や [Amazon Titan Embeddings G1 - Text G1](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html) があります。

OpenSearch では、次の方法で多言語埋め込みモデルを検索ワークフローに組み込めます。

- `huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` のように、クラスターにアップロードして使うローカルモデル
- [Cohere](https://cohere.com/) や [Amazon Bedrock](https://aws.amazon.com/bedrock/) などのサードパーティプラットフォームでホストされている外部モデル

それぞれの方法のトレードオフについては、[Choosing a model](https://opensearch.org/docs/latest/ml-commons-plugin/integrating-ml-models/#choosing-a-model) を参照してください。

## OpenSearch で多言語埋め込みモデルを使う

ここからは、Cohere でホストされている外部モデルを使って多言語検索を実現する手順を説明します。ローカルモデルを使う方法は[こちらのガイド](https://repost.aws/articles/ARwaKLdzGDShq-O2OMU2Nnhg/multilingual-search-with-amazon-opensearch)を参照してください。

外部でホストされているモデルには、[コネクター](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/)を通じて接続します。OpenSearch は、さまざまなサードパーティプラットフォーム向けに[コネクターのブループリント](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/#supported-connectors)を用意しています。

### Cohere コネクターを作成する

まず [Cohere Embedding Connector Blueprint](https://github.com/opensearch-project/ml-commons/blob/2.x/docs/remote_inference_blueprints/cohere_connector_embedding_blueprint.md#cohere-embedding-connector-blueprint) の手順に従います。コネクターを作成するときは、`embed-multilingual-v3.0` のような Cohere の[多言語埋め込みモデル](https://docs.cohere.com/reference/embed)を指定してください。

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Cohere Embed Model",
  "description": "The connector to Cohere's public embed API",
  "version": "1",
  "protocol": "http",
  "credential": {
    "cohere_key": "<ENTER_COHERE_API_KEY_HERE>"
  },
  "parameters": {
    "model": "<ENTER_MODEL_NAME_HERE>", // Choose a multilingual Model
    "input_type":"search_document",
    "truncate": "END"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.cohere.ai/v1/embed",
      "headers": {
        "Authorization": "Bearer ${credential.cohere_key}",
        "Request-Source": "unspecified:opensearch"
      },
      "request_body": "{ \"texts\": ${parameters.texts}, \"truncate\": \"${parameters.truncate}\", \"model\": \"${parameters.model}\", \"input_type\": \"${parameters.input_type}\" }",
      "pre_process_function": "connector.pre_process.cohere.embedding",
      "post_process_function": "connector.post_process.cohere.embedding"
    }
  ]
}
```

### インジェストパイプラインを作成する

コネクターとモデルを作成したら、[インジェストパイプライン](https://opensearch.org/docs/latest/api-reference/ingest-apis/index/)を作成します。このパイプラインは、ドキュメントのフィールドに含まれるテキストを埋め込みに変換します。次の例では `cohere_multilingual_pipeline` という名前のパイプラインを作成します。`description` のテキストを埋め込みに変換し、その埋め込みを `description_vector` に格納するよう指定しています。

```json
PUT _ingest/pipeline/cohere_multilingual_pipeline
{
  "description": "Cohere multilingual embedding pipeline",
  "processors" : [
    {
      "text_embedding": {
        "model_id": "<MODEL_ID>",
        "field_map": {
          "description": "description_vector"
        }
      }
    }
  ]
}
```

### インデックスを作成する

前の手順で作成したパイプラインを使って、k-NN インデックスを作成します。`description_vector` の `dimension` はモデルの次元数と一致させる必要があります。

```json
PUT /cohere_multilingual_english_catalog
{
  "settings": {
      "index": {
        "number_of_shards": 1,
        "number_of_replicas": 1
      },
      "index.knn": true,
      "index.knn.space_type": "cosinesimil",
      "default_pipeline": "cohere_multilingual_pipeline"
  },
  "mappings": {
      "properties": {
          "description_vector": {
              "type": "knn_vector",
              "dimension": 1024,
              "method": {
                  "name": "hnsw",
                  "space_type": "l2",
                  "engine": "faiss"
              },
              "store": true
          },
          "description": {
              "type": "text",
              "store": true
          }
      }
  }
}
```

k-NN インデックスの作成について詳しくは、[k-NN index](https://opensearch.org/docs/latest/search-plugins/knn/knn-index/) を参照してください。

### データを取り込む

これでカタログを取り込む準備ができました。次の例では `_bulk` API を使っており、データの一部だけを示しています。データセット全体は 2,000 件のドキュメントです。

```json
POST cohere_multilingual_english_catalog/_bulk/
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 0}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Topwear", "articleType": "Shirts", "baseColour": "Navy Blue", "season": "Fall", "year": "2011", "usage": "Casual", "productDisplayName": "Turtle Check Men Navy Blue Shirt", "description": "Men Apparel Topwear Shirts Navy Blue Fall 2011 Casual Turtle Check Men Navy Blue Shirt"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 1}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Bottomwear", "articleType": "Jeans", "baseColour": "Blue", "season": "Summer", "year": "2012", "usage": "Casual", "productDisplayName": "Peter England Men Party Blue Jeans", "description": "Men Apparel Bottomwear Jeans Blue Summer 2012 Casual Peter England Men Party Blue Jeans"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 2}}
{"gender": "Women", "masterCategory": "Accessories", "subCategory": "Watches", "articleType": "Watches", "baseColour": "Silver", "season": "Winter", "year": "2016", "usage": "Casual", "productDisplayName": "Titan Women Silver Watch", "description": "Women Accessories Watches Watches Silver Winter 2016 Casual Titan Women Silver Watch"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 3}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Bottomwear", "articleType": "Track Pants", "baseColour": "Black", "season": "Fall", "year": "2011", "usage": "Casual", "productDisplayName": "Manchester United Men Solid Black Track Pants", "description": "Men Apparel Bottomwear Track Pants Black Fall 2011 Casual Manchester United Men Solid Black Track Pants"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 4}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Topwear", "articleType": "Tshirts", "baseColour": "Grey", "season": "Summer", "year": "2012", "usage": "Casual", "productDisplayName": "Puma Men Grey T-shirt", "description": "Men Apparel Topwear Tshirts Grey Summer 2012 Casual Puma Men Grey T-shirt"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 5}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Topwear", "articleType": "Tshirts", "baseColour": "Grey", "season": "Summer", "year": "2011", "usage": "Casual", "productDisplayName": "Inkfruit Mens Chain Reaction T-shirt", "description": "Men Apparel Topwear Tshirts Grey Summer 2011 Casual Inkfruit Mens Chain Reaction T-shirt"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 6}}
{"gender": "Men", "masterCategory": "Apparel", "subCategory": "Topwear", "articleType": "Shirts", "baseColour": "Green", "season": "Summer", "year": "2012", "usage": "Ethnic", "productDisplayName": "Fabindia Men Striped Green Shirt", "description": "Men Apparel Topwear Shirts Green Summer 2012 Ethnic Fabindia Men Striped Green Shirt"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 7}}
{"gender": "Women", "masterCategory": "Apparel", "subCategory": "Topwear", "articleType": "Shirts", "baseColour": "Purple", "season": "Summer", "year": "2012", "usage": "Casual", "productDisplayName": "Jealous 21 Women Purple Shirt", "description": "Women Apparel Topwear Shirts Purple Summer 2012 Casual Jealous 21 Women Purple Shirt"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 8}}
{"gender": "Men", "masterCategory": "Accessories", "subCategory": "Socks", "articleType": "Socks", "baseColour": "Navy Blue", "season": "Summer", "year": "2012", "usage": "Casual", "productDisplayName": "Puma Men Pack of 3 Socks", "description": "Men Accessories Socks Socks Navy Blue Summer 2012 Casual Puma Men Pack of 3 Socks"}
{"index": {"_index": "cohere_multilingual_english_catalog", "_id": 9}}
{"gender": "Men", "masterCategory": "Accessories", "subCategory": "Watches", "articleType": "Watches", "baseColour": "Black", "season": "Winter", "year": "2016", "usage": "Casual", "productDisplayName": "Skagen Men Black Watch", "description": "Men Accessories Watches Watches Black Winter 2016 Casual Skagen Men Black Watch"}
...
```

データを取り込むと、前の手順で作成したインジェストパイプラインとコネクターによって `description` フィールドが埋め込みに変換され、その埋め込みが `description_vector` に格納されます。

### 多言語で検索する

これでカタログを検索できます。セマンティック検索は、英語でもモデルが[サポートしている言語](https://docs.cohere.com/docs/supported-languages)のどれでも実行できます。

#### 英語で検索する

次の例は、英語でのセマンティック検索です。

```json
GET /cohere_multilingual_english_catalog/_search
{
  "_source": [ "description", "subCategory"],
  "size": 5,
  "query": {
    "neural": {
      "description_vector": {
        "query_text": "man birthday gift",
        "model_id": "<MODEL_ID>",
        "k": 5
      }
    }
  }
}
```

検索クエリは `man birthday gift` (男性への誕生日プレゼント) ですが、結果には `birthday` や `gift` という単語を含まないドキュメントも返っています。

```json
{
  ...
    "hits": [
      {
        ...
        "_score": 0.5146248,
        "_source": {
          "subCategory": "Fragrance",
          "description": "Men Personal Care Fragrance Deodorant Blue Spring 2017 Casual Rasasi Men Deserve Deo"
        }
      },
      {
        ...
        "_score": 0.5110825,
        "_source": {
          "subCategory": "Jewellery",
          "description": "Men Accessories Jewellery Ring Steel Summer 2013 Casual Revv Men Steel Ring"
        }
      },
      {
        ...
        "_score": 0.5016889,
        "_source": {
          "subCategory": "Sandal",
          "description": "Men Footwear Sandal Sandals Olive Summer 2012 Casual Bata Men Hummer Grey Sandals"
        }
      },
      {
        ...
        "_score": 0.50156057,
        "_source": {
          "subCategory": "Fragrance",
          "description": "Men Personal Care Fragrance Fragrance Gift Set Red Spring 2017 Casual Reebok Men Reeplay Perfume & Deodorant Set"
        }
      },
      {
        ...
        "_score": 0.50010604,
        "_source": {
          "subCategory": "Sandal",
          "description": "Men Footwear Sandal Sandals Brown Summer 2013 Casual Gas Men Aventura Sandal"
        }
      }
    ]
}
```

#### 他の言語で検索する

多言語埋め込みモデルで埋め込みを生成しているので、モデルがサポートしている言語であればどの言語でも検索できます。たとえば、OpenSearch が標準ではサポートしていないヘブライ語でも検索できます。

```json
GET /cohere_multilingual_english_catalog/_search
{
  "_source": [ "description", "subCategory"],
  "size": 5,
  "query": {
    "neural": {
      "description_vector": {
        "query_text": "נעלי גבר לקיץ",
        "model_id": "<MODEL_ID>",
        "k": 5
      }
    }
  }
}
```

検索クエリ `נעלי גבר לקיץ` は、英語の `man summer shoes` (男性用の夏の靴) にあたります。結果には「Shoes」カテゴリに加えて「Sandal」カテゴリの商品も含まれています。

```json
{
  ...
    "hits": [
      {
        ...
        "_score": 0.62954986,
        "_source": {
          "subCategory": "Sandal",
          "description": "Men Footwear Sandal Sandals Black Summer 2012 Casual Coolers Men Black Sandals"
        }
      },
      {
       ...
        "_score": 0.62954986,
        "_source": {
          "subCategory": "Sandal",
          "description": "Men Footwear Sandal Sandals Black Summer 2012 Casual Coolers Men Black Sandals"
        }
      },
      {
        ...
        "_score": 0.62518847,
        "_source": {
          "subCategory": "Shoes",
          "description": "Men Footwear Shoes Sports Shoes Black Summer 2012 Casual Nike Men Air Twilight Black Shoes"
        }
      },
      {
        ...
        "_score": 0.62431824,
        "_source": {
          "subCategory": "Shoes",
          "description": "Men Footwear Shoes Sports Shoes Black Summer 2011 Sports Nike Men's Elite Black Shoe"
        }
      },
      {
        ...
        "_score": 0.6242107,
        "_source": {
          "subCategory": "Sandal",
          "description": "Men Footwear Sandal Sandals Olive Summer 2012 Casual Bata Men Hummer Grey Sandals"
        }
      }
    ]
}
```

カタログ自体がヘブライ語で書かれている場合や、カタログの商品がそれぞれ異なる言語で記述されている場合も、同じ方法を使えます。なお、このインデックスに対しては引き続きテキスト検索も実行できます。また OpenSearch では、[ハイブリッド検索](https://opensearch.org/docs/latest/search-plugins/hybrid-search/)を使ってテキスト検索とセマンティック検索を組み合わせることもできます。

## まとめ

多言語埋め込みモデルによって、多言語検索で新しいことができるようになりました。OpenSearch では、コネクター、コネクターのブループリント、インジェストパイプラインを使うと、データの取り込みとクエリの処理を簡単に実装できます。本記事では扱わなかった検討事項として、埋め込みモデルの品質とファインチューニングの可否、使用する k-NN エンジン、ハイブリッド検索の構成方法があります。これらについては、次の節で紹介する資料を参照してください。

## 参考資料

- [k-NN search](https://opensearch.org/docs/latest/search-plugins/knn/index/)
- [Building a semantic search engine in OpenSearch](https://opensearch.org/blog/semantic-search-solutions/)
- [The ABCs of semantic search in OpenSearch: Architectures, benchmarks, and combination strategies](https://opensearch.org/blog/semantic-science-benchmarks/)
- [Natural Language and Search: Large Language Models (LLMs) for Semantic Search and Generative AI](https://d1.awsstatic.com/aws-analytics-content/OReilly_book_Natural-Language-and-Search_web.pdf)
