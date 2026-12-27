---
title: "[翻訳] リリースハイライト: Point in Time によるページネーション"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "pagination", "search"]
publication_name: "opensearch"
published: true
published_at: 2022-12-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/point-in-time/

[バージョン 2.4](https://opensearch.org/blog/releases/2022/11/opensearch-2-4-is-available-today/) で追加された Point in Time (PIT) は、OpenSearch で推奨するページネーション方法です。OpenSearch では他のページネーション方法も引き続き使えますが、PIT 検索はクエリに縛られず、前後どちらの方向にも一貫したページ送りができるため、機能面でも性能面でも他の方法より優れています。

## OpenSearch のページネーション方法

OpenSearch で[検索結果をページ分割する方法](https://opensearch.org/docs/latest/opensearch/search/paginate/)は次の 4 つです。

- `from` パラメータと `size` パラメータ
- スクロール検索
- `search_after` パラメータ
- PIT と `search_after` の組み合わせ

### 良いページネーション方法の条件

では、良いページネーション方法にはどのような性質が求められるのでしょうか。もちろんアプリケーション次第です。ページを飛ばして移動する必要がなければ、最も基本的なスクロール検索で十分な場合もあります。ただし一般には、良いページネーション方法は次の性質を備えています。

- **前後への移動**: 検索結果を先に進めるだけでなく、現在のページより前のページに戻れること。
- **ページの読み飛ばし**: 順番に関係なく任意のページに移動できること。
- **一貫性**: インデックスがリアルタイムに更新されていても、検索結果が変わらないこと。たとえばユーザーが結果の 1 ページ目から 2 ページ目に移動し、また 1 ページ目に戻った場合、その間にドキュメントの追加や削除があっても 1 ページ目の内容は同じままであること。
- **深いページネーション**: ユーザーが 1,000 ページ目以降の結果を見たい場合でも、検索の効率が落ちないこと。

### ページネーション方法の比較

OpenSearch の各ページネーション方法を比較すると次のようになります。

| ページネーション方法 | 前後に移動できるか | 一貫したページネーションか | 深いページネーションで効率的か | 結果が特定のクエリに縛られないか |
|---|---|---|---|---|
| **`from` パラメータと `size` パラメータ** | ✔ | – | – | – |
| **スクロール検索** | – | ✔ | – | – |
| **`search_after` パラメータ** | ✔ | – | – | – |
| **PIT と `search_after`** | ✔ | ✔ | ✔ | ✔ |

### 結論

表のとおり、すべての項目を満たす PIT と `search_after` の組み合わせが最も優れています。検索結果を前後に移動でき、ドキュメントの追加や削除が続いている間も一貫したページネーションができ、深いページネーションでも効率が落ちません。さらに、結果はある時点の状態に固定されていて特定のクエリに縛られないため、同じ結果データセットに対して異なるクエリを実行できます。

## PIT の仕組み

インデックスの集合に対して PIT を作成すると、OpenSearch はそれらのインデックスのシャードが持つセグメントをその時点の状態で固定し、コンテキスト (データへのポインタ) を作成します。このコンテキストを使って、そのシャードにアクセスしてクエリを実行できます。

![](/images/point-in-time/86b462c2491f.png)

PIT ID を指定したクエリは、固定されたセグメントを検索します。PIT はクエリに依存しないので、PIT 内のデータはどのようなクエリでも検索できます。インデックス側でドキュメントの追加や削除が続いていても PIT にはその変更が反映されず、データセットが変わらないため、PIT 検索では一貫したページネーションができます。一方、PIT ID を指定しない通常のクエリは、最新のセグメントを検索します。

### 注意点

ここまで見てきたように、PIT 検索は他のページネーション方法より優れています。では欠点は何でしょうか。1 つ目は、PIT のために OpenSearch がセグメントを保持し続ける必要があることです。それらのセグメントがすでにマージされていて、最新のデータセットでは不要になっていても保持するため、ヒープ使用量が増えます。2 つ目は、現時点では PIT に耐障害性の仕組みが組み込まれていないことです。ノードがダウンすると、PIT のセグメントはすべて失われます。

## PIT 検索の使い方

このセクションの例では `shakespeare` インデックスを使います。

### サンプルインデックスの準備

Security プラグインを使っていない場合、`shakespeare` インデックスは次の手順で準備できます。

1. マッピングファイルをダウンロードします。

```
 wget http://media.sundog-soft.com/es7/shakes-mapping.json
```

2. マッピングファイルを登録します。

```
 curl -H "Content-Type: application/json" -XPUT http://localhost:9200/shakespeare (https://localhost:9200/shakespeare) --data-binary "@shakes-mapping.json"
```

3. `shakespeare` データセットをダウンロードします。

```
wget http://media.sundog-soft.com/es7/shakespeare_7.0.json
```

4. データを OpenSearch にインデックスします。

```
 curl -H "Content-Type: application/json" -XPUT http://localhost:9200/shakespeare/_bulk (https://localhost:9200/shakespeare/_bulk) --data-binary "@shakespeare_7.0.json"
```

### PIT 機能を使う

PIT 機能は以下の手順で使います。

**ステップ 1: PIT を作成する**

次のリクエストは、1 時間保持される PIT を作成します。

```
POST shakespeare/_search/point_in_time?keep_alive=1h
```

レスポンスには PIT ID が含まれます。

```json
{
  "pit_id" : "o8L8QAELc2hha2VzcGVhcmUWck5NRDE3SFNUZ3lRZmJEMW1COWRidwAWd21kTFZRWlZSQ2k2YmRDeWh4U2w3ZwAAAAAAAAAACBZ0aFdURzJZbVJIYVlxczBsbkZ4emVnARZyTk1EMTdIU1RneVFmYkQxbUI5ZGJ3AAA=",
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "creation_time" : 1669082665118
}
```

**ステップ 2: PIT ID を使って検索する**

次のリクエストは、戯曲「Hamlet」のドキュメントをすべて検索し、台詞番号 (`speech_number`)、次に ID の順で並べ替えて、先頭の 20 件を返します。

```json
GET /_search
{
  "size": 20,
  "query": {
    "match" : {
      "play_name" : "Hamlet"
    }
  },
  "pit": {
    "id":  "o8L8QAELc2hha2VzcGVhcmUWck5NRDE3SFNUZ3lRZmJEMW1COWRidwAWd21kTFZRWlZSQ2k2YmRDeWh4U2w3ZwAAAAAAAAAACBZ0aFdURzJZbVJIYVlxczBsbkZ4emVnARZyTk1EMTdIU1RneVFmYkQxbUI5ZGJ3AAA=", 
    "keep_alive": "100m"
  },
  "sort": [ 
    { "speech_number": "asc" },
    { "_id": "asc" }
  ]
}
```

PIT はすでに `shakespeare` インデックスに対して作成されているので、インデックスを指定する必要はありません。検索時に渡しているオプションの `keep_alive` パラメータは、PIT の保持期間を 100 分延長します。

レスポンスには先頭の 20 件が含まれます。以下はその最後の 1 件です。次の 20 件を取得するには、この結果のソート値 (`sort`) を控えておく必要があります。

```json
{
    "_index" : "shakespeare",
    "_id" : "32652",
    "_score" : null,
    "_source" : {
        "type" : "line",
        "line_id" : 32653,
        "play_name" : "Hamlet",
        "speech_number" : 1,
        "line_number" : "1.2.19",
        "speaker" : "KING CLAUDIUS",
        "text_entry" : "Or thinking by our late dear brothers death"
    },
    "sort" : [
        1,
        "32652"
    ]

}
```

次の 20 件を取得するには、`search_after` パラメータに、最初の 20 件の最後の結果が持つソート値を指定します。

```json
GET /_search
{
  "size": 20,
  "query": {
    "match" : {
      "play_name" : "Hamlet"
    }
  },
  "pit": {
    "id":  "o8L8QAELc2hha2VzcGVhcmUWck5NRDE3SFNUZ3lRZmJEMW1COWRidwAWd21kTFZRWlZSQ2k2YmRDeWh4U2w3ZwAAAAAAAAAACBZ0aFdURzJZbVJIYVlxczBsbkZ4emVnARZyTk1EMTdIU1RneVFmYkQxbUI5ZGJ3AAA="
  },
  "sort": [ 
    { "speech_number": "asc" },
    { "_id": "asc" }
  ],
  "search_after": [  
    1,
    "32652"
  ]
}
```

すべての PIT を一覧表示するには、次のリクエストを使います。

```
GET /_search/point_in_time/_all
```

使い終わったら PIT を削除できます。

```json
DELETE /_search/point_in_time
{
  "pit_id": "o8L8QAELc2hha2VzcGVhcmUWck5NRDE3SFNUZ3lRZmJEMW1COWRidwAWd21kTFZRWlZSQ2k2YmRDeWh4U2w3ZwAAAAAAAAAACBZ0aFdURzJZbVJIYVlxczBsbkZ4emVnARZyTk1EMTdIU1RneVFmYkQxbUI5ZGJ3AAA="
}
```

CAT PIT Segments API を使うと、PIT のセグメントに関する情報も取得できます。

PIT のすべての API については [Point in Time API](https://opensearch.org/docs/latest/opensearch/point-in-time-api/) を参照してください。

## 今後の予定

PIT 検索の詳細は [PIT のドキュメント](https://opensearch.org/docs/latest/opensearch/point-in-time/)を参照してください。

次は、OpenSearch Dashboards で使える PIT のフロントエンドをリリースする予定です。フロントエンドの進捗は [PIT のメタ issue](https://github.com/opensearch-project/OpenSearch/issues/3959) で確認できます。
