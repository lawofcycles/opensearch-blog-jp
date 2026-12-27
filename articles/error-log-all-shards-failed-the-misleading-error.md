---
title: "[翻訳] エラーログ: all shards failed (誤解を招くエラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-all-shards-failed-the-misleading-error/

**エラーログ:** 検索クエリを実行すると、次のような JSON レスポンスが返ることがあります。アプリケーションのログに同様の例外が出力される場合もあります。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "query_shard_exception",
        "reason" : "No mapping found for [field_name] in order to sort on",
        "index_uuid" : "...",
        "index" : "my-index-001"
      }
    ],
    "type" : "search_phase_execution_exception",
    "reason" : "all shards failed", // <-- 上位レベルのエラー
    "phase" : "query",
    "grouped" : true,
    "failed_shards" : [
      // ... 本当のエラーの詳細
    ]
  },
  "status" : 400
}
```

## なぜ発生するのか

`"all shards failed"` というメッセージは、別のエラーを包んで返す**ラッパー例外**です。本当の問題は教えてくれません。わかるのは、送信したクエリが、送信先のどのシャードでも正常に実行できなかったということだけです。

実際のエラーは、必ず JSON レスポンスの `"root_cause"` セクションに書かれています。上の例では、本当の問題は `No mapping found for [field_name] in order to sort on` です。

よくある根本原因は次のとおりです。

- **クエリの構文エラー:** Query DSL にタイプミスがあります。
- **マッピングの不一致:** `.keyword` フィールドではなく `text` フィールドでソートや集計をしようとしています。
- **スクリプトのエラー:** クエリで使っている Painless スクリプトにエラーがあります。
- **fielddata のエラー:** `fielddata=true` を有効にしていない text フィールドでソートしようとしています (なお、`fielddata=true` の有効化は推奨されていません)。

## ベストプラクティス

1. **必ず `root_cause` を読む:** 「all shards failed」というメッセージは気にせず、JSON のエラーレスポンスにある root_cause 配列をすぐに確認します。失敗した本当の理由がここに書かれています。
2. **サーバーのログを確認する:** root_cause を見ても原因がはっきりしない場合は、クエリを実行した時刻の OpenSearch データノードのログ (`logs/opensearch.log` ファイル) を確認します。完全で詳細なスタックトレースが記録されています。
3. **クエリを検証する:** 複雑なクエリをアプリケーションで実行する前に、OpenSearch Dashboards の Dev Tools で試します。構文エラーがあれば、その場でわかりやすいフィードバックが返ります。

## ほかにできること

root cause を確認してもクエリが失敗し続けて行き詰まった場合は、OpenSearch コミュニティフォーラムにクエリとマッピングを投稿して相談するとよいでしょう。**help@opensearchsoftwarefoundation.org** に直接問い合わせてサポートを受けることもできます。
