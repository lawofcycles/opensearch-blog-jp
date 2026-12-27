---
title: "[翻訳] OpenSearch で複数の term による集計を行う"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "aggregation", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-07-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/aggregate-by-multiple-terms/

Multi-terms aggregation を使うと、クエリの結果を複数のフィールドでグループ化して並べ替えることができます。OpenSearch には以前から terms aggregation がありましたが、multi-terms aggregation ではより深い階層で並べ替えができます。これはオブザーバビリティの分野で特に役立ちます。たとえば、CPU の競合が最も激しいサーバーを特定し、負荷を分散させるかサーバーをスケールアップするかを判断したい場合です。

以下のデモのように、multi-terms aggregation でこれを実現できます。デモは OpenSearch Dashboards の *Dev Tools* から実行できます。テスト環境が必要な場合は、[Docker Compose](https://opensearch.org/docs/latest/opensearch/install/docker/#sample-docker-compose-file-for-development) で単一ノードの開発環境を立ち上げられます (*Preferences* → *Resources* で 4 GB 以上のメモリを割り当ててください)。

## 環境のセットアップ

まず、サンプルデータを格納するテスト用インデックスを作成します。作成したいインデックス名 (ここでは `test_0001`) を指定して `PUT` リクエストを送ります。以下の例のリクエストボディには、各フィールドに使う `settings` と `mappings` を指定しています。

```json
PUT test_0001
{
  "settings": {
    "index": {
      "number_of_replicas": 0
    }
  },
  "mappings": {
    "properties": {
      "region": {
        "type": "keyword"
      },
      "host": {
        "type": "keyword"
      }, 
      "container": {
        "type": "keyword"
      },       
      "cpu": {
        "type": "integer"
      }       
    }
  }
}
```

次に、以下のように `_mapping` エンドポイントに `GET` リクエストを送り、テスト用インデックスのマッピングが正しく作成されたことを確認します。

`GET /test_0001/_mapping`

最後に、試すためのテストデータを追加します。このデータには region、host、container、CPU の 4 つのフィールドがあります。

```json
PUT /test_0001/_bulk
{ "index" : { "_index" : "test_0001", "_id" : "1" } }
{ "region" : "iad", "host" : "h1", "container": "c1", "cpu": 10}
{ "index" : { "_index" : "test_0001", "_id" : "2" } }
{ "region" : "iad", "host" : "h1", "container": "c2", "cpu": 15}
{ "index" : { "_index" : "test_0001", "_id" : "3" } }
{ "region" : "iad", "host" : "h2", "container": "c1", "cpu": 20}
{ "index" : { "_index" : "test_0001", "_id" : "4" } }
{ "region" : "iad", "host" : "h2", "container": "c2", "cpu": 50}
{ "index" : { "_index" : "test_0001", "_id" : "5" } }
{ "region" : "dub", "host" : "h1", "container": "c1", "cpu": 50}
{ "index" : { "_index" : "test_0001", "_id" : "6" } }
{ "region" : "dub", "host" : "h1", "container": "c2", "cpu": 90}
{ "index" : { "_index" : "test_0001", "_id" : "7" } }
{ "region" : "dub", "host" : "h2", "container": "c1", "cpu": 50}
{ "index" : { "_index" : "test_0001", "_id" : "8" } }
{ "region" : "dub", "host" : "h2", "container": "c2", "cpu": 70}
```

## multi-terms aggregation を使う

ここからが本題です。集計 (aggregation) を使ったことがない方向けに補足すると、"hot" はこの集計に付けた任意の名前です。また、`"size": 0` は、クエリの対象になったドキュメント自体は返さないことを指定しています。`multi_terms` フィールドには keyword フィールドを指定し、それらのフィールドの値の組み合わせが集計のバケットになります。これは SQL の `GROUP BY` 文と似ており、term を指定した順序が結果のグループ化の順序になります。

`order` セクションでは、バケットの並べ替えに使う集計を指定します。`max-cpu` 集計は、各バケットの CPU メトリクスの最大値を求めます。このようにグループ化と並べ替えを重ねられる点が、multi-terms aggregation の強みです。

```json
GET /test_0001/_search
{
  "size": 0, 
  "aggs": {
    "hot": {
      "multi_terms": {
        "terms": [{
          "field": "region" 
        },{
          "field": "host" 
        }],
        "order": {"max-cpu": "desc"}
      },
      "aggs": {
        "max-cpu": { "max": { "field": "cpu" } }
      }      
    }
  }
}
```

以下がクエリの結果です。先ほど `"size": 0` を指定して集計対象のドキュメントを返さないようにしたため、"hits" は空になっています。結果から、CPU の競合が最も激しいサーバーがあるのは region dub で、特に host h1 であることがわかります。

```json
{
  "took" : 3,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 8,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [ ]
  },
  "aggregations" : {
    "hot" : {
      "doc_count_error_upper_bound" : 0,
      "sum_other_doc_count" : 0,
      "buckets" : [
        {
          "key" : [
            "dub",
            "h1"
          ],
          "key_as_string" : "dub|h1",
          "doc_count" : 2,
          "max-cpu" : {
            "value" : 90.0
          }
        },
        {
          "key" : [
            "dub",
            "h2"
          ],
          "key_as_string" : "dub|h2",
          "doc_count" : 2,
          "max-cpu" : {
            "value" : 70.0
          }
        },
        {
          "key" : [
            "iad",
            "h2"
          ],
          "key_as_string" : "iad|h2",
          "doc_count" : 2,
          "max-cpu" : {
            "value" : 50.0
          }
        },
        {
          "key" : [
            "iad",
            "h1"
          ],
          "key_as_string" : "iad|h1",
          "doc_count" : 2,
          "max-cpu" : {
            "value" : 15.0
          }
        }
      ]
    }
  }
}
```

## まとめ

この結果から、CPU リソースの競合が最も激しい region と host がわかりました。これは multi-terms aggregation の活用例の 1 つにすぎません。詳しくは[ドキュメント](https://opensearch.org/docs/latest/opensearch/bucket-agg/#multi-terms)や[元のプルリクエスト](https://github.com/opensearch-project/OpenSearch/pull/2687)を参照してください。問題を見つけた場合や質問がある場合は、[GitHub で Issue を作成する](https://github.com/opensearch-project/OpenSearch/issues/new/choose)か、[フォーラム](https://forum.opensearch.org/c/opensearch/56)で質問してください。
