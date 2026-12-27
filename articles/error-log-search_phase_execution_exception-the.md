---
title: "[翻訳] エラーログ: search_phase_execution_exception (原因が見えない検索失敗)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-search_phase_execution_exception-the-vague-search-failure/)

**エラーログ:** これは上位レベルのラッパーエラーです。エラーレスポンスでは主要な `type` として表示されますが、本当の詳細は `root_cause` の中にあります。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_argument_exception", // <-- 本当の問題
        "reason": "Text fields are not optimised for operations that require..." 
      }
    ],
    "type": "search_phase_execution_exception", // <-- ラッパー
    "reason": "all shards failed", // 含まれることが多いが、常にではない
    "phase": "query", // または "fetch"
    "grouped": true,
    "failed_shards": [
      // ...
    ]
  },
  "status": 503 // または 400, 500
}
```

## なぜ発生するのか

`SearchPhaseExecutionException` は、検索クエリの処理を構成する 2 つのフェーズのどちらかで、クエリが失敗したことを意味します。汎用的なエラーなので、実際の問題を把握するには `root_cause` を確認する必要があります。

2 つのフェーズは次のとおりです。

1. **Query フェーズ:** 最も失敗しやすいのがこのフェーズです。リクエストを受け取ったノードは、データを保持するすべてのシャードにクエリを送ります。いずれかのシャードがクエリを実行できなかった場合 (構文エラーやサーキットブレーカーなどが原因)、この例外が発生することがあります。
2. **Fetch フェーズ:** Query フェーズが成功すると、ノードは上位のドキュメント ID を集めます。続いて、該当するシャードからそれらのドキュメントの実際の `_source` の内容を取得 (fetch) します。Query フェーズの完了後にシャードが利用できなくなった場合や、シャードがドキュメントデータを取得する際に問題が起きた場合、このフェーズが失敗することがあります。

「all shards failed」と同じく、このエラーは症状であって原因ではありません。

## ベストプラクティス

1. **`root_cause` を確認する:** これが最も重要なルールです。JSON レスポンスの `root_cause` 配列には、次のような具体的なエラーが入っています。
    - `failed_to_parse_query`
    - `illegal_argument_exception`
    - `circuit_breaking_exception`
2. **`phase` を確認する:** `query` と `fetch` のどちらのフェーズで失敗したかがわかれば、問題の範囲を絞り込めます。`query` フェーズの失敗は、たいていクエリの構文か、クエリ対象のデータに関係しています。`fetch` フェーズの失敗はまれで、シャードやノードレベルの問題を示していることが多いです。
3. **ノードのログを確認する:** root cause が汎用的な `null_pointer_exception` など、手がかりにならないものだった場合は、失敗したシャードを処理したデータノードの `opensearch.log` ファイルを確認します。完全で詳細なスタックトレースが記録されています。

## ほかにできること

`SearchPhaseExecutionException` で行き詰まり、root cause を見ても原因がはっきりしない場合は、OpenSearch コミュニティフォーラムにクエリとエラーレスポンス全体を投稿して相談するとよいでしょう。[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせることもできます。
