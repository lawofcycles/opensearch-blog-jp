---
title: "[翻訳] エラーログ: DocumentMissingException (対象が見つからない更新)"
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

https://opensearch.org/blog/error-logs/error-log-documentmissingexception-the-update-that-found-nothing/

**エラーログ:** 存在しないドキュメントに対して `_update` API を使おうとすると、このエラーが返ります。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "document_missing_exception",
        "reason": "[_doc][doc-id-123]: document missing",
        "index_uuid": "...",
        "shard": "0",
        "index": "my-index"
      }
    ],
    "type": "document_missing_exception",
    "reason": "[_doc][doc-id-123]: document missing",
    "index_uuid": "...",
    "shard": "0",
    "index": "my-index"
  },
  "status": 404
}
```

## なぜ発生するのか

このエラーの原因ははっきりしています。ドキュメントに対して `_update` リクエスト (例: `POST /my-index/_update/doc-id-123`) を送ったものの、**そのドキュメント ID がインデックスに存在しない**ということです。

`_update` API は*既存の*ドキュメントを*変更する*ための API で、新しいドキュメントを作成するようには作られていません。対象のドキュメントが見つからなければ、この 404 (Not Found) エラーで失敗します。

この点は `INDEX` コマンド (例: `PUT /my-index/_doc/doc-id-123`) とは異なります。`INDEX` コマンドは、ドキュメントがなければ作成し、*あれば*上書きします。このエラーが出るのは、あえて `_update` 操作を選んだのに、更新対象のドキュメントが存在しなかったからです。

## ベストプラクティス

1. **upsert を使う (最善の対処法):** `_update` API には `upsert` ("update" と "insert" を組み合わせた語) という機能が組み込まれています。upsert を指定すると、OpenSearch は「このドキュメントの更新を試み、見つからなければ代わりにこの*別の*ドキュメントで新規作成する」という動作をします。

   ```json
   POST /my-index/_update/doc-id-123
   {
     "doc": { "counter": 1 }, // ドキュメントが存在する場合に適用される
     "upsert": {
       "counter": 1,          // ドキュメントが存在しない場合に使われる
       "created_at": "2025-11-03T20:00:00Z"
     }
   }
   ```

   この 1 つのコマンドでどちらのケースも処理でき、`DocumentMissingException` は発生しません。

2. **アプリケーションのロジックを確認する:** この呼び出しで新しいドキュメントを作成することが*一切*想定されていないなら、このエラーはアプリケーションの正真正銘のバグです。アプリケーションのロジックに欠陥があり、更新すべきでないドキュメント ID を更新しようとしています。

## ほかにできること

upsert のロジックは、データ取り込みの基本的な要素です。障害に強いデータパイプラインの構築に苦労している場合は、OpenSearch コミュニティでベストプラクティスを共有してもらえます。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
