---
title: "[翻訳] エラーログ: no search context found / SearchContextMissingException"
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

https://opensearch.org/blog/error-logs/error-log-no-search-context-found-searchcontextmissingexception/

**エラーログ:** `scroll` クエリで大量の検索結果をページングしていると、何回かリクエストを送ったところで次のエラーが返り、スクロールが失敗します。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "search_context_missing_exception",
        "reason": "No search context found for id [scroll-id-string...]"
      }
    ],
    "type": "search_context_missing_exception",
    "reason": "No search context found for id [scroll-id-string...]"
  },
  "status": 404
}
```

## なぜ発生するのか

このエラーは、ページングに使っていた「search context」(検索結果を一時的に保持する軽量なスナップショット) が**期限切れになり、OpenSearch によって削除された**ことを意味します。

`scroll` クエリを開始する (例: `POST /my-index/_search?scroll=1m`) ことは、OpenSearch に「この検索結果を 1 分間保持してほしい」と依頼することにあたります。OpenSearch は検索結果を保持し、`_scroll_id` を返します。その `_scroll_id` を付けて*次の*リクエストを送るたびに、1 分のタイマーはリセットされます。

このエラーの主な原因は 2 つあります。

1. **次のリクエストまでの間隔が長すぎた:** アプリケーションが*次の*リクエストを送るまでに、スクロールのタイムアウト (例: `1m`) より長い時間がかかっています。リクエストが届いた時点で、OpenSearch は期限切れの search context をすでに破棄しています。
2. **スクロールを開きすぎた:** OpenSearch には、同時に開いておけるスクロールコンテキストの総数に上限があります (デフォルトは 500)。閉じないまま多数のスクロールを開くと、個々のタイマーが切れていなくても、クラスタは古いものから順に積極的に期限切れにし始めます。

## ベストプラクティス

1. **`search_after` を使う (現在推奨される解決策):** `scroll` API は古い仕組みです。深いページングが必要なほとんどのケースでは、ステートレスな **`search_after`** が現在推奨される代替手段です。`search_after` は search context を作らないため、はるかに効率的です。
2. **Point-in-time (PIT) を使う:** ページングのために安定したデータのスナップショットが必要な場合は、scroll の後継である **Point-in-time (PIT)** API を使います。PIT を作成すると ID が返るので、その ID を `search_after` と組み合わせてページングします。PIT は scroll よりも信頼性が高くなるように設計されています。
3. **どうしても scroll を使う必要がある場合:**
    - アプリケーションが 1 回分のバッチを処理して次のバッチをリクエストするまでの時間に対して、`scroll` のタイムアウト (例: `1m`、`5m`) が十分に長いことを確認します。
    - 処理が終わったら、リソースを解放するために `DELETE /_search/scroll` で**必ず**スクロールコンテキストを明示的に削除します。
    - `GET /_nodes/stats/indices/search` で `open_contexts` の数を監視します。

## ほかにできること

`scroll`、`search_after`、PIT のどれを使うべきか迷う場合もあるでしょう。これはアーキテクチャ上よくある疑問です。ユースケースを OpenSearch コミュニティフォーラムに投稿してアドバイスを求めるか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
