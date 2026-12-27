---
title: "[翻訳] OpenSearch による類似文書検索"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "knn", "neuralsearch", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2023-01-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/similar-document-search/

*本記事の内容は、著者による日本語版 [OpenSearch を使用した類似文書検索](https://qiita.com/gteu/items/aea38912b273919558ba) でも読めます。*

ニュースサイトで似た記事を薦めたり、EC サイトで関連商品を薦めたりするように、検索対象のデータから複数の結果を探したい場面では、OpenSearch の *類似文書検索* を使えます。類似文書検索では、ある文書をクエリとして OpenSearch に渡すと、その文書に似た内容の文書が返ってきます。

類似文書を取得する方法は、大きく分けて次の 2 つです。

1. クエリとして渡した文書と内容が似ているかどうかで取得する
2. ユーザーのクエリ履歴をもとに取得する

本記事では 1 つ目の方法を取り上げ、OpenSearch での実装方法を説明します。

## OpenSearch での類似文書検索

### 1. More Like This クエリ

類似文書検索を実現する従来からの方法は、More Like This (MLT) クエリです。MLT は単語の出現頻度に基づく検索で、似ている文書には同じ単語が含まれるという前提に立っています。仕組みは直感的に理解しやすい一方で、文脈や、表記が異なるが意味の近い単語を考慮できません。

MLT は、文書の特徴を抽出するために tf-idf (term frequency-inverse document frequency) を使います。

- tf (term frequency、単語の出現頻度) は、ある単語が 1 つの文書内に出現する回数です。
- idf (inverse document frequency、逆文書頻度) は、その単語が文書全体の中でどれだけ珍しいかを表す指標です。

tf-idf は tf と idf の積で、文書の集合の中で、ある単語がその文書にとってどれだけ重要かを表します。MLT は入力された文書を解析し、tf-idf の値が大きい上位 k 個の単語を選んでクエリを組み立てます。ユーザーがクエリを入力すると、MLT はそのクエリを使って類似度の高い文書を上位から返します。

### 2. k-NN

類似文書検索には k 近傍法 (k-NN) アルゴリズムも使えます。k-NN では文書をベクトルで表現し、クエリベクトルが与えられると、類似度が最も高い k 件の文書を返します。文書からベクトルを作るときは、機械学習 (ML) モデルを使い、意味の近い文書同士がベクトル空間上で近くに配置されるようにします。ベクトルには同じ単語が含まれるかどうかだけでなく文脈も反映できるので、k-NN による類似文書検索では MLT より高度な検索ができます。ただし、検索結果はモデルに大きく左右されますし、ある結果が返ってきて別の結果が返ってこない理由を理解するのはかなり難しくなります。

OpenSearch は [k-NN 検索](https://opensearch.org/docs/latest/search-plugins/knn/index/) をサポートしています。厳密な k-NN 検索 (exact k-NN) と、効率よく検索するための近似 k-NN 検索 (approximate k-NN) のどちらも使えます。k-NN を使うには、OpenSearch にインデックスして検索する前に、検索対象フィールドのテキストを ML モデルでベクトルに変換しておく必要があります。[OpenSearch 2.4](https://opensearch.org/blog/opensearch-2-4-is-available-today/) では [Neural Search プラグイン](https://opensearch.org/docs/latest/neural-search-plugin/index/) (experimental) を使えます。このプラグインを使うと、ML モデルをアップロードし、文書とクエリをベクトル化し、k-NN で文書を検索するところまでを OpenSearch の中で行えます。インデックス時や検索時に、文書を自分でベクトル化する必要はありません。以下の図に Neural Search プラグインの概要を示します。

![](/images/similar-document-search/afdbb7db6d45.png)

なお、AWS のマネージド OpenSearch サービスである [Amazon OpenSearch Service](https://aws.amazon.com/opensearch-service/) が現時点でサポートしているのはバージョン 2.3 までです。2.3 以前のバージョンでは、モデルサービングフレームワーク (model-serving framework) と Neural Search プラグインは使えません。

## OpenSearch での MLT と k-NN の例

以下の例では OpenSearch 2.4 を使い、MLT クエリによる類似文書検索と、Neural Search プラグインを通した k-NN による類似文書検索の両方を実演し、検索結果を比較します。

### OpenSearch 環境の構築

OpenSearch のインストール方法には Docker、Tarball、RPM などがあります。今回の実演では Docker を使います。

実演用なので、シングルノード構成でセキュリティプラグインを無効にした `docker-compose.yml` を用意します。

```yaml
version: "3"
services:
  opensearch-node:
    image: opensearchproject/opensearch:latest
    container_name: opensearch-node
    environment:
      - discovery.type=single-node
      - "DISABLE_INSTALL_DEMO_CONFIG=true"
      - "DISABLE_SECURITY_PLUGIN=true"
    ulimits:
      memlock:
        soft: -1
        hard: -1
    ports:
      - 9200:9200

  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:latest
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    expose:
      - "5601"
    environment:
      - "DISABLE_SECURITY_DASHBOARDS_PLUGIN=true"
      - "OPENSEARCH_HOSTS=http://opensearch-node:9200"
```

次に、`docker-compose.yml` を置いたディレクトリに移動し、以下のコマンドで OpenSearch と OpenSearch Dashboards を起動します。

```bash
docker compose up -d
```

`http://localhost:5601` を開くと、以下の図のように OpenSearch Dashboards にアクセスできます。

![](/images/similar-document-search/beb4486eab53.png)

### データセット

この例では、Amazon のレビューデータをまとめたオープンソースのデータセット [The Multilingual Amazon Reviews Corpus](https://aws.amazon.com/marketplace/pp/prodview-g4kaluqti5m2i#resources) を使います。以下はコーパスのサンプルです。今回は "review_body" フィールドを対象に類似文書を検索します。

```json
{
  "review_id": "en_0802237",
  "product_id": "product_en_0417539",
  "reviewer_id": "reviewer_en_0649304",
  "stars": "3",
  "review_body": "I love this product so much i bought it twice! But their customer service is TERRIBLE. I received the second glassware broken and did not receive a response for one week and STILL have not heard from anyone to receive my refund. I received it on time, but am not happy at the moment.",
  "review_title": "Would recommend this product, but not the seller if something goes wrong.",
  "language": "en",
  "product_category": "kitchen"
}
```

### MLT による検索

MLT クエリを使った検索は、OpenSearch Dashboards の Dev Tools からでも、任意の OpenSearch クライアントからでも実行できます。

まず、`amazon-review-index` という名前のインデックスを作成します。MLT は解析済みテキストの統計情報を使うので、インデックス時に単語の統計情報を保存しておくと検索を高速化できます。そこで、`review_body` フィールドに `"term_vector": "yes"` を設定します。

```
PUT /amazon-review-index
{
  "mappings": {
    "properties": {
      "review_id": { "type": "keyword" },
      "product_id": { "type": "keyword" },
      "reviewer_id": { "type": "keyword" },
      "stars": { "type": "integer" },
      "review_body": { "type": "text", "term_vector": "yes" },
      "review_title": { "type": "text" },
      "language": { "type": "keyword" },
      "product_category": { "type": "keyword" }
    }
  }
}
```

インデックスを作成したら、レビューデータを OpenSearch に投入します。OpenSearch へのデータ投入には、curl、OpenSearch の各言語向けクライアント、Data Prepper のようなログ収集ツールなど、さまざまな方法があります。この例では、OpenSearch の Python クライアントである [opensearch-py](https://github.com/opensearch-project/opensearch-py) を使ってデータをアップロードするコードを示します。

```python
import json
from opensearchpy import OpenSearch


def payload_constructor(data):
    payload_string = ''
    for datum in data:
        action = {'index': {'_id': datum['review_id']}}
        action_string = json.dumps(action) + '\n'
        payload_string += action_string
        this_line = json.dumps(datum) + '\n'
        payload_string += this_line
    return payload_string


index_name = 'amazon-review-index'
batch_size = 1000

client = OpenSearch(
    hosts=[{'host': 'localhost', 'port': 9200}],
    http_compress=True,
)

with open('../json/train/dataset_en_train.json') as f:
    lines = f.readlines()

for start in range(0, len(lines), batch_size):
    data = []
    for line in lines[start:start+batch_size]:
        data.append(json.loads(line))
    response = client.bulk(body=payload_constructor(data), index=index_name)
```

データを投入したら、MLT クエリで検索できます。

クエリとなるテキストの渡し方は 2 通りあります。

1. MLT クエリの中にテキストを直接指定する。ただし、検索時にテキストを解析する必要があるため、レイテンシーが大きくなることがあります。
2. インデックスに既に存在する文書の ID を指定する。インデックス済みの文書に似た文書を探したい場合は、こちらの方が高速です。

以下のクエリでは、データセットの節で示したレビューデータを使います。このデータセットの文は長くないので、`min_term_freq` のデフォルト値 `2` のままだと重要な単語が除外される可能性があります。そこで、`min_term_freq` を `1` に設定します。`min_term_freq` は、入力文書内での出現回数がこの値未満の単語を無視するための最小出現頻度です。

```
GET amazon-review-index/_search?size=5
{
  "query" : {
    "more_like_this" : {
      "fields" : ["review_body"],
      "like": {
        "_id": "en_0802237"
      },
      "min_term_freq": 1
    }
  },
  "fields": ["review_body", "stars"],
  "_source": false
}
```

クエリを実行すると、以下の結果が返ってきます。クエリのテキストは "I love this product so much i bought it twice! But their customer service is TERRIBLE. I received the second glassware broken and did not receive a response for one week and STILL have not heard from anyone to receive my refund. I received it on time, but am not happy at the moment." です (訳: この商品がとても気に入って 2 回も買いました。でもカスタマーサービスは最悪です。2 個目のガラス食器は割れた状態で届き、1 週間返事がなく、返金についてはいまだに誰からも連絡がありません。配送は予定どおりでしたが、今のところ満足していません)。テキストから分かるとおり、このレビューを書いたのは不満を持った顧客です。類似文書検索は、"response"、"customer"、"service"、"terrible" といった単語を含む、クエリのテキストに似た結果を返しています。

```json
{
  "took": 53,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 779,
      "relation": "eq"
    },
    "max_score": 35.644646,
    "hits": [
      {
        "_index": "amazon-review-index",
        "_id": "en_0398542",
        "_score": 35.644646,
        "fields": {
          "stars": [1],
          "review_body": [
            "Used it twice and the plastic clip that holds the strap snapped off. Useless now. Haven’t received a response from customer service. 5 months later, still no response. Terrible."
          ]
        }
      },
      {
        "_index": "amazon-review-index",
        "_id": "en_0157395",
        "_score": 27.64468,
        "fields": {
          "stars": [1],
          "review_body": [
            "Lost pressure in first month. Never received any response from their customer service . Total waste of money and time. Bought a different brand that works great, Do not buy this product."
          ]
        }
      },
      {
        "_index": "amazon-review-index",
        "_id": "en_0439049",
        "_score": 26.461647,
        "fields": {
          "stars": [1],
          "review_body": [
            "The product arrived damage, opened with a damaged soaking box. The seller was contacted and there was no response and no refund offered. The customer service is terrible. I do not recommend this seller."
          ]
        }
      },
      {
        "_index": "amazon-review-index",
        "_id": "en_0021763",
        "_score": 26.441845,
        "fields": {
          "stars": [1],
          "review_body": [
            "DO NOT ORDER FROM THEM!! I placed my order on February 12th and STILL have not received my item. To make matters worse I emailed the seller with my issue on March 10th and haven't so much as even gotten a response back. Terrible customer service and they just TOOK my money."
          ]
        }
      },
      {
        "_index": "amazon-review-index",
        "_id": "en_0582638",
        "_score": 26.065836,
        "fields": {
          "stars": [1],
          "review_body": [
            "Never received it! Was supposed to receive March 6. Now it’s the end of March. I’ve tried to contact the company twice with no response. Poor customer service! Don’t buy! Never received item and never got my money back! If I could give zero stars I would!!!! Amazon please intervene!"
          ]
        }
      }
    ]
  }
}
```

### k-NN による検索

この例では、[モデルサービングフレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/model-serving-framework/) と [Neural Search プラグイン](https://opensearch.org/docs/latest/neural-search-plugin/index/) のドキュメントの手順に沿って、Neural Search プラグインを使った k-NN による類似文書検索を実演します。特徴抽出用の ML モデルには、Hugging Face で公開されている [sentence-transformer](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) モデルを使います。

まず、ML モデルをアップロードします。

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

アップロードすると、OpenSearch から以下のレスポンスが返ってきます。

```json
{
  "task_id": "NHBlGYUBej1j0hjelDel",
  "status": "CREATED"
}
```

モデルのアップロード状況を確認するには、以下の API を実行します。前のレスポンスに含まれる `task_id` を `/_plugins/_ml/tasks/` の後ろに指定します。

```
GET /_plugins/_ml/tasks/<task_id>
```

以下のレスポンスのように `state` が `COMPLETED` になっていれば、モデルのアップロードは完了しています。

```json
{
  "model_id": "NXBlGYUBej1j0hjelTc0",
  "task_type": "UPLOAD_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": "hGSG_GzpSGePCkmCmY3cvg",
  "create_time": 1671168365569,
  "last_update_time": 1671168376567,
  "is_async": true
}
```

次に、アップロードしたモデルをメモリにロードします。前のレスポンスに含まれる `model_id` を指定します。

```
POST /_plugins/_ml/models/<model_id>/_load
```

`load` API のレスポンスに含まれる `task_id` を使って `_ml/tasks` API を実行します。`state` が `COMPLETED` になっていれば、モデルのロードは成功しています。

```json
{
  "model_id": "NXBlGYUBej1j0hjelTc0",
  "task_type": "LOAD_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": "hGSG_GzpSGePCkmCmY3cvg",
  "create_time": 1671238820338,
  "last_update_time": 1671238820447,
  "is_async": true
}
```

次に、アップロードしたモデルを使うデータ取り込みパイプライン (ingest pipeline) を作成します。

- `model_id` には、前のレスポンスに含まれるモデル ID を指定します。
- `field_map` には、埋め込みベクトルに変換したいテキストフィールドと、変換結果を格納するベクトルフィールドを指定します。この例では、`review_body` というテキストフィールドを `review_embedding` というベクトルフィールドに対応付けます。

```
PUT _ingest/pipeline/nlp-pipeline
{
  "description": "An example neural search pipeline",
  "processors" : [
    {
      "text_embedding": {
        "model_id": "<model_id>",
        "field_map": {
           "review_body": "review_embedding"
        }
      }
    }
  ]
}
```

パイプラインを作成したら、`amazon-review-index-nlp` という名前のインデックスを作成します。`default_pipeline` には先ほど作成したパイプラインの名前を指定し、`review_embedding` というフィールドを作成して、以下のように k-NN の設定を記述します。

```
PUT /amazon-review-index-nlp
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nlp-pipeline"
  },
  "mappings": {
    "properties": {
      "review_embedding": {
        "type": "knn_vector",
        "dimension": 384,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "nmslib",
          "parameters": {
            "ef_construction": 128,
            "m": 24
          }
        }
      },
      "review_id": { "type": "keyword" },
      "product_id": { "type": "keyword" },
      "reviewer_id": { "type": "keyword" },
      "stars": { "type": "integer" },
      "review_body": { "type": "text" },
      "review_title": { "type": "text" },
      "language": { "type": "keyword" },
      "product_category": { "type": "keyword" }
    }
  }
}
```

インデックスを作成したら、データを投入します。データは MLT による検索のときと同じ方法で投入できます。k-NN 検索用のインデックスには `review_embedding` という新しいフィールドがありますが、ML パイプラインが値を自動で生成して格納するので、このフィールドにデータを渡す必要はありません。

データをアップロードしたら、k-NN で検索できます。MLT の例と同じテキストを使います。

```
GET amazon-review-index-nlp/_search?size=5
{
  "query": {
    "neural": {
      "review_embedding": {
        "query_text": "I love this product so much i bought it twice! But their customer service is TERRIBLE. I received the second glassware broken and did not receive a response for one week and STILL have not heard from anyone to receive my refund. I received it on time, but am not happy at the moment., review_title: Would recommend this product, but not the seller if something goes wrong.",
        "model_id": <model_id>,
        "k": 10
      }
    }
  },
  "fields": ["review_body", "stars"],
  "_source": false
}
```

検索結果は以下のとおりです。今回も、上位にはカスタマーサービスや配送への不満を述べたレビューが並びます。ただし MLT による検索とは異なり、結果にはクエリと共通する単語が含まれているとは限りません。たとえば、クエリには "glassware" (ガラス食器) という単語が含まれていますが、MLT による検索では "glassware" に関連する単語を含む結果は返ってきませんでした。一方、k-NN 検索の結果には "glass" という単語が含まれています。また、クエリにはなかった "ship" (発送する) のような単語も結果に含まれています。

これは 1 つの例にすぎませんが、k-NN 検索が入力テキストの意味をより正しく捉えた結果を返すことが分かります。

```json
{
  "took" : 76,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 40,
      "relation" : "eq"
    },
    "max_score" : 0.61881816,
    "hits" : [
      {
        "_index" : "amazon-review-index-nlp",
        "_id" : "n3B3GYUBej1j0hjek1ug",
        "_score" : 0.61881816,
        "fields" : {
          "stars" : [
            1
          ],
          "review_body" : [
            """I guess I should have trusted the other reviews, as my arrived and was broken in its box. So now I need to return it for a refund? And ship broken glass..which I'm not really comfortable with 😫"""
          ]
        }
      },
      {
        "_index" : "amazon-review-index-nlp",
        "_id" : "aXB3GYUBej1j0hjeV1N0",
        "_score" : 0.60459375,
        "fields" : {
          "stars" : [
            1
          ],
          "review_body" : [
            "Bought this almost a week ago and it broke on me. Definitely don’t recommend getting this product. We also contacted the buyer and heard nothing back."
          ]
        }
      },
      {
        "_index" : "amazon-review-index-nlp",
        "_id" : "e3B3GYUBej1j0hjeGE7v",
        "_score" : 0.5942412,
        "fields" : {
          "stars" : [
            1
          ],
          "review_body" : [
            "Very very very horrible customer service and product was never seen. Ordered for a christmas gift, then found out they had 8 week shipping, no sooner. When I emailed them, they responded with a very unapologetic response or solution. So yeah I never recieved this product and I would advise no one to order from them!"
          ]
        }
      },
      {
        "_index" : "amazon-review-index-nlp",
        "_id" : "u3B2GYUBej1j0hjetkCU",
        "_score" : 0.5831761,
        "fields" : {
          "stars" : [
            1
          ],
          "review_body" : [
            "Items arrived completely smashed in the box. It was full of broken glass and amazon would not give me a refund without sending the broken pieces back. I did not feel comfortable mailing a broken box full of glass and said no, so will receive no refund."
          ]
        }
      },
      {
        "_index" : "amazon-review-index-nlp",
        "_id" : "SHB3GYUBej1j0hje22Xg",
        "_score" : 0.58303237,
        "fields" : {
          "stars" : [
            1
          ],
          "review_body" : [
            "I bought this for a gift and when opened, the glass was broken and no usable. Very disappointed and embarrassed when my friend opened it up. this was not cheap either, so it should have been packaged better."
          ]
        }
      }
    ]
  }
}
```

## まとめ

本記事では、類似文書検索の 2 つの方法である MLT と k-NN を紹介し、比較しました。検索結果は、パラメータのチューニング、同義語、カスタム辞書の設定などによって変わることに注意してください。より適切な検索結果を得るために、Neural Search の [リクエスト例](https://opensearch.org/docs/latest/neural-search-plugin/index/#example-request-2) のように、match クエリと k-NN 検索を組み合わせたり、MLT と k-NN 検索を組み合わせたりすることもできます。

フィードバックがあれば、[[Feedback] Neural Search plugin](https://forum.opensearch.org/t/feedback-neural-search-plugin-experimental-release/11501/1) または [[Feedback] Machine Learning Model Serving Framework](https://forum.opensearch.org/t/feedback-machine-learning-model-serving-framework-experimental-release/11439) にお気軽にコメントしてください。
