---
title: "[翻訳] エラーログ: BulkIndexError (バッチの一部失敗)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-bulkindexerror-the-batch-failure/

**エラーログ:** このエラーは OpenSearch のログには出力されません。bulk リクエストに含まれるドキュメントのうち 1 件以上が失敗したときに、クライアントアプリケーションが受け取る**例外**です。

アプリケーション側のログ (Logstash や独自のコードなど) には次のように出力されます。

```
org.opensearch.action.bulk.BulkIndexError: 
  [1] document(s) failed to index. 
  [0] document(s) had conflicts. 
  [index-name/document-id] [index] failed 
  - failure: "mapper_parsing_exception: failed to parse field [some_field]..."
```

`_bulk` API を呼び出した場合は、JSON レスポンスに次のように現れます。

```json
{
  "took" : 30,
  "errors" : true, // <-- 何かが失敗したことを示す
  "items" : [
    {
      "index" : { // この項目は成功
        "_index" : "my-index", "_id" : "1", "status" : 201, ... 
      }
    },
    {
      "index" : { // <-- この項目は失敗
        "_index" : "my-index", "_id" : "2", "status" : 400,
        "error" : {
          "type" : "mapper_parsing_exception", // <-- 本当のエラー
          "reason" : "failed to parse field [age] of type [integer]..."
        }
      }
    }
  ]
}
```

## なぜ発生するのか

`BulkIndexError` は結果をまとめた要約にすぎません。「1000 件のドキュメントをまとめて処理しようとしたところ、その一部が失敗した」という意味しかなく、問題の根本原因では**ありません**。

JSON レスポンスに `errors: true` が含まれていたら、**`items` 配列の中身を確認**してください。失敗したドキュメントを特定するには、レスポンスの項目を 1 つずつ順に調べる必要があります。

失敗した各項目のエラーは、このシリーズで取り上げている別のエラーのいずれかです。たとえば次のようなものがあります。

- `mapper_parsing_exception`: (最も多い) 送信したドキュメントのデータがインデックスのマッピングと一致していません。
- `version_conflict_engine_exception`: 更新しようとしたドキュメントが、別のプロセスによって変更されていました。
- `cluster_block_exception`: クラスタが read-only になっています (ディスクの空き容量不足など)。

## ベストプラクティス

1. **レスポンスを解析する:** アプリケーションのコードでは、bulk レスポンスの `errors` フィールドを**必ず**確認してください。値が `true` であれば、`items` 配列をループして各項目の `status` フィールドまたは `error` フィールドを確認します。
2. **個々のエラーをログに残す:** 失敗した項目ごとに、具体的な `reason` をログに出力します。「BulkIndexError」だけをログに残しても、デバッグには役に立ちません。
3. **リトライ戦略を実装する:** 一時的な `429` による拒否のようにリトライで解消するエラーであれば、失敗したドキュメントを新しい bulk リクエストで送り直します (指数バックオフを入れてください)。`mapper_parsing_exception` のようにリトライしても解消しないエラーであれば、失敗したドキュメントを dead-letter queue に送るか、ログに記録して手動で確認します。

## ほかにできること

エラー処理を備えた堅牢な bulk インデックス処理を作るのは簡単ではありません。`BulkIndexError` が繰り返し発生していて、レスポンスの解析方法がわからない場合は、OpenSearch コミュニティに相談してください。help@opensearchsoftwarefoundation.org に問い合わせることもできます。
