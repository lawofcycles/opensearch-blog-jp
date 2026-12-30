---
title: "[翻訳] インデックスにも上質な食事を"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "mapping", "index"]
publication_name: "opensearch"
published: true
published_at: 2022-03-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/fine-dining-for-indices/

## クラスタは健康的な食事をしていますか?

OpenSearch クラスタのインデックスを細かく調整したくなる理由はたくさんあります。ワークフローごとに要件は異なり、OpenSearch のデフォルトの挙動がユースケースに合わないこともあります。何も考えずにデータを取り込んでインデックスを埋めてしまう前に、インデックスのチューニングについて少し知っておきましょう。少し先を見越しておくだけで、特定のワークフローに合わせて、クラスタを速度重視にも容量効率重視にも調整できます。

## それ、全部食べるんですか?

デフォルトでは、取り込んだドキュメントのフィールドはすべてインデックスに含まれます。インデックスのフィールドマッピングにないフィールドであれば、マッピングが追加されます。逆に言えば、ドキュメントを取り込んだ後に検索クエリの対象にでき、検索結果として返せるのは、インデックスに含まれるフィールドだけです。データを取り込む前に *index mapping* API を呼び出しておけば、どのフィールドをインデックスに含め、どのフィールドを含めないかを自分で決められます。カロリー制限の一例として、次の Dev Tools のスニペットを見てください。

```
PUT dynamic_mapping_index
{
    "mappings": {
        "properties": {
            "eat_me": {
                "type": "text"
            },
            "dont_index_me": {
                "type": "text",
                "index": false
            },
            "drink_me": {
                "type": "text"                
            }
        }
    }
}
```

`dynamic_mapping_index` は、取り込まれたドキュメントに `dont_index_me` というフィールドがあっても、そのフィールドをインデックスに登録しません。ただし、後でドキュメントを取得すれば、そのフィールドと値は `_source` オブジェクトに保存されたまま残っています。**これは効率を優先するためのトレードオフです。** インデックスのサイズは、格納するデータ量にある程度比例します。一部のフィールドをインデックスに登録しないと決めればインデックスは小さくなり、その分クラスタも小さくできます。

## 論より証拠

実際にどう動くか見てみましょう。`dont_index_me` フィールドは、マッピングで `index: false` を指定しているので、明示的にインデックスの対象外になっています。そのため、このフィールドを持つドキュメントを追加すると、フィールドはインデックスには追加されず、保存だけされます。

```
POST dynamic_mapping_index/_doc
{
	"eat_me": "iron ration",
	"drink_me": "potion of index familiarity",
	"dont_index_me": "I'm expecting this field to be ingested, but because I'm familiar with my data I know beforehand I don't need it. It will not be indexed and won't be returned in search queries. It will be retrievable in the `_source` object of this document is ever retrieved.",
	"some_other_field": "This field is not in the mapping to exemplify Dynamic Mapping."
}
```

`dont_index_me` フィールドを使って検索クエリを試してみます。

```
GET dynamic_mapping_index/_search
{
	"query": {
		"match": {
		    "dont_index_me": "what?!"
		}
	}
}
```

エラーメッセージが返ってきます。

```
{
  "error" : {
    "root_cause" : [
      {
        "type" : "query_shard_exception",
        "reason" : "failed to create query: Cannot search on field [dont_index_me] since it is not indexed.",
	...
      }
    ],
  ...
  "status" : 400
}
```

一方で、保存したドキュメントを取得すると、`_source` オブジェクトに `dont_index_me` が含まれています。

```
GET dynamic_mapping_index/_doc/xxxxxxxxxxx
{
  ...
  "found" : true,
  "_source" : {
    "eat_me" : "iron ration",
    "drink_me" : "potion of index familiarity",
    "dont_index_me" : "I'm expecting this field to be ingested, but I know beforehand I don't need it. It will not be indexed and won't be returned in search queries. It will be retrievable in the `_source` object if this document's id is retrieved",
    "some_other_field" : "This should exemplify dynamic mapping when we check the mapping later."
  }
}
```

`dynamic_mapping_index` のマッピングを確認してみると、次のようになっています。

```
GET dynamic_mapping_index/_mapping
{
  "dynamic_mapping_index" : {
    "mappings" : {
      "properties" : {
        "dont_index_me" : {
          "type" : "text",
          "index" : false
        },
        "drink_me" : {
          "type" : "text"
        },
        "eat_me" : {
          "type" : "text"
        },
        "some_other_field" : {
          "type" : "text",
          "fields" : {
            "keyword" : {
              "type" : "keyword",
              "ignore_above" : 256
            }
          }
        }
      }
    }
  }
}
```

ちょっと待ってください。明示的にマッピングしていないフィールドを取り込んだら、新しいマッピングが追加されています。`some_other_field` は、このフィールドを含むドキュメントを追加するまでマッピングにありませんでした。ここから、食事の大事な心得が 1 つ得られます。

## 取り込みはほどほどに!

OpenSearch は、取り込んだドキュメントに含まれるフィールドを 1 つ残らずインデックスに登録します。新しいフィールドが取り込まれると、OpenSearch はできる限りデータ型を推定し、それに合わせてインデックスのマッピングを更新します。これは「Dynamic Mapping (動的マッピング)」と呼ばれ、デフォルトの挙動です。ここで、自分のデータセットをよく知っていることが役に立ちます。フィールドを細かく分けすぎると、**マッピング爆発 (mapping explosion)** と呼ばれる状態を引き起こすことがあります。インデックス内のフィールド数が多すぎて、保存と取得の処理が制約を受け、遅くなる状態です。

食事制限が特に厳しいなら、明示的なマッピングに含まれないフィールドを無視させることもできます。先ほどの例にオプションを 1 つ追加してみます。

```
PUT explicit_mapping_index
{
    "mappings": {
    "dynamic" : false,
        "properties": {
            "eat_me": {
                "type": "text"
            },
            "drink_me": {
                "type": "text"                
            },
            "dont_index_me": {
                "type": "text",
                "index": false
            }
        }
    }
}
```

`dynamic: false` を追加している点に注目してください。このオプションを指定すると、これまでになかったフィールドを取り込んでも、マッピングが自動的に更新されることはありません。この新しい**明示的にマッピングした**インデックスで、先ほどの実験を繰り返してみましょう。

```
POST explicit_mapping_index/_doc
{
	"eat_me": "iron ration",
	"drink_me": "potion of index familiarity",
	"dont_index_me": "I'm expecting this field to be ingested, but because I'm familiar with my data I know beforehand I don't need it. It will not be indexed and won't be returned in search queries. It will be retrievable in the `_source` object if this document is ever retrieved.",
        "some_other_field": "This field is not in the mapping to exemplify Dynamic Mapping."
}
```

**動的にマッピングした**インデックスでは、新しいフィールドを取り込むとマッピングに新しいエントリが追加されました。今回マッピングを確認すると、`some_other_field` は自動的に追加されていません。

```
GET explicit_mapping_index/_mapping
{
  "explicit_mapping_index" : {
    "mappings" : {
      "dynamic" : "false",
      "properties" : {
        "dont_index_me" : {
          "type" : "text",
          "index" : false
        },
        "drink_me" : {
          "type" : "text"
        },
        "eat_me" : {
          "type" : "text"
        }
      }
    }
  }
}
```

## レシピは持ち帰れますか?

デフォルトでは、ドキュメント全体が `_source` オブジェクトに取り込まれます。`_source` はデフォルトで有効ですが、インデックス作成時に無効にできます。無効にするのは、たいていストレージ容量を節約したいときです。この場合、取り込んだドキュメントはインデックスに登録されますが、送信された元のドキュメントは保存されません。この状態で一部のフィールドをインデックスに登録しない設定にしていると、そのフィールドのデータはインデックスに含まれず、`_source` オブジェクトからも取得できなくなります。

`_source` オブジェクトを保存しないようにするインデックス作成 API の呼び出しは次のとおりです。

```
PUT no_source_index
{
    "mappings": {
    "_source": { "enabled": false}, 
    "dynamic" : false,
        "properties": {
            "eat_me": {
                "type": "text"
            },
            "drink_me": {
                "type": "text"
            },
            "dont_index_me": {
                "type": "text",
                "index": false
            }
        }
    }
}
```

もう一度、同じ実験をします。

```
POST no_source_index/_doc
{
  "eat_me": "iron ration",
  "drink_me": "potion of index familiarity",
  "dont_index_me": "I'm expecting this field to be ingested, but because I'm familiar with my data I know beforehand I don't need it. It will not be indexed and won't be returned in search queries. It will be retrievable in the `_source` object if this document is ever retrieved.",
  "some_other_field": "This field is not in the mapping to exemplify Dynamic Mapping."
}
```

`_source` フィールドがありません。

```
GET no_source_index/_doc/xxxxxxxxxxx
{
  "_index" : "no_source_index",
  "_type" : "_doc",
  "_id" : "u7jIZn8BGDFfrMtSqjOH",
  "_version" : 1,
  "_seq_no" : 0,
  "_primary_term" : 1,
  "found" : true
}
```

## 残り物は取っておく?

インデックス登録後に `_source` の内容の一部だけを残すオプションもあります。この方法では `_source` ドキュメントは残りますが、全体ではなく一部だけになります。`_source` オブジェクトのサイズは小さくなるかもしれませんが、除外したデータは再インデックス (reindex) をしたときに失われます。再インデックスとは、インデックス内の全ドキュメントの `_source` オブジェクトを読み出し、新しいインデックスに改めて登録する操作です。

もう 1 つインデックスを作ります。

```
PUT exclude_index
{
    "mappings": {
    "_source": { 
      "includes": ["eat_me.*","drink_me.*"],
      "excludes": ["*.msg", "*.salt"]
    }, 
    "dynamic" : false,
        "properties": {
            "eat_me": {
                "type": "text"
            },
            "drink_me": {
                "type": "text"
            },
            "dont_index_me": {
                "type": "text",
                "index": false
            }
        }
    }
}
```

データをひとさじ加えます。

```
POST exclude_index/_doc
{
	"eat_me": "iron ration",
	"secret_ingredient": {
		"msg": "yes I'm MSG, the flavor enhancer.", 
		"salt": "I'm salt. Also a flavor enhancer."
	},
	"drink_me": "potion of index familiarity",
	"dont_index_me": "I'm expecting this field to be ingested, but because I'm familiar with my data I know beforehand I don't need it. It will not be indexed and won't be returned in search queries. It will be retrievable in the `_source` object if this document is ever retrieved.",
	"some_other_field": "This field is not in the mapping to exemplify Dynamic Mapping."
}
```

`_source` には何が残っているでしょうか。

```
GET exclude_index/_doc/xxxXxXXxXxXx
{
	...
	"found" : true,
	"_source" : {
		"drink_me" : "potion of index familiarity",
		"eat_me" : "iron ration"
	}
}
```

`_source` は、インデックスマッピングの `include` と `exclude` の節で指定した要素だけに絞り込まれています。

## 栄養成分表示

インデックスのサイズが気になるなら、API を呼び出せばいつでもディスク使用量を確認できることを覚えておいてください。家で試せる楽しい実験はいかがでしょうか。`_source` の有無だけが違う 2 つのインデックスを定義してみてください。リソース使用量はどう違うでしょうか。

ここまでの例の結果は次のとおりです。

```
GET /_cat/indices/dynamic_mapping_index?format=json
[
  {
    "health" : "green",
    "status" : "open",
    "index" : "dynamic_mapping_index",
    "uuid" : "9g7x9PRoSyGcQp-3UMrP6g",
    "pri" : "1",
    "rep" : "1",
    "docs.count" : "1",
    "docs.deleted" : "0",
    "store.size" : "10.1kb",
    "pri.store.size" : "5kb"
  }
]
GET _cat/indices/explicit_mapping_index?format=json
[
  {
    "health" : "green",
    "status" : "open",
    "index" : "explicit_mapping_index",
    "uuid" : "D66KzvYJSme5WZQU28YQDw",
    "pri" : "1",
    "rep" : "1",
    "docs.count" : "1",
    "docs.deleted" : "0",
    "store.size" : "8.3kb",
    "pri.store.size" : "4.1kb"
  }
]
GET _cat/indices/exclude_index?format=json
[
  {
    "health" : "green",
    "status" : "open",
    "index" : "exclude_index",
    "uuid" : "3T4shiqERUS5qJTDm6qTWQ",
    "pri" : "1",
    "rep" : "1",
    "docs.count" : "1",
    "docs.deleted" : "0",
    "store.size" : "13.8kb",
    "pri.store.size" : "6.9kb"
  }
]
```

## お好みで味を調えて、どうぞ召し上がれ!

インデックスの機能の多くは、こうした小さく見落とされがちな設定項目で決まります。元のドキュメントを保存するかどうか、フィールドをインデックスに登録するかどうか、新しいフィールドをその場で追加するかどうかは、どれもインデックスの挙動に長く影響します。OpenSearch のデフォルト設定は多くの用途に適していますが、自分のデータをよく理解し、前もって考えておくことの代わりにはなりません。インデックスの設定オプションに慣れておけば、クラスタが適切にデータを取り込めるようになります。

## 本日のサービスはいかがでしたか?

コミュニティとして、チームがすべてのユーザーの立場に立って活動していることを知ってもらうことは大切です。OpenSearch をもっと活用するのに役立つことがあれば、ぜひ参加して声を上げてください。[GitHub プロジェクト](https://github.com/opensearch-project)、[コミュニティフォーラム](https://discuss.opendistrocommunity.dev/)、その他の[コミュニティとつながる方法](https://opensearch.org/connect.html)のどれを使ってもかまいません。
