---
title: "[翻訳] エラーログ: failed to parse query parsing_exception (構文エラー)"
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

https://opensearch.org/blog/error-logs/error-log-failed-to-parse-query-parsing-exception-the-syntax-error/

**エラーログ:** このエラーは通常、`SearchPhaseExecutionException` の `root_cause` の中に出力されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "parsing_exception",
        "reason": "[match] query malformed, no start_object after query name",
        "line": 1, // <-- 手がかりその 1
        "col": 23  // <-- 手がかりその 2
      }
    ],
    "type": "search_phase_execution_exception",
    // ...
  },
  "status": 400
}
```

## なぜ発生するのか

これは純粋な構文エラーです。Query DSL の JSON の形式が正しくないため、OpenSearch のパーサーが解釈できていません。

修正に必要な情報は、すべてエラーメッセージに書かれています。

- **`reason`:** 何が間違っているかを示します。上の例の `no start_object after query name` は、正しくは `"match": { "my_field": "my_value" }` と書くべきところを、`"match": "my_field": "my_value"` のように書いている可能性が高いことを意味します。
- **`line` と `col`:** JSON のどの位置でパーサーが解析をあきらめたかを正確に示します。

よくある原因は次のとおりです。

- クエリタイプのタイプミス (例: `"match"` ではなく `"macth"` と書いている)。
- `{ }` や `[ ]` が抜けている。
- 配列やオブジェクトの最後の要素の後ろに、余分なカンマ (末尾カンマ) が付いている。
- フィールド名をダブルクォートで囲み忘れている。

## ベストプラクティス

1. **OpenSearch Dashboards の Dev Tools を使う:** このエラーを防ぐ最善の方法です。クエリの作成、テスト、整形は Dev Tools コンソールで行います。Dev Tools にはクエリ句の自動補完と JSON の検証機能が組み込まれているため、リクエストを送信する前の時点でこの種のエラーを見つけられます。
2. **エラーメッセージを読む:** `reason`、`line`、`col` の各フィールドを見れば、バグの場所にたどり着けます。これらの情報を信頼してください。
3. **JSON リンターを使う:** アプリケーションのコードでクエリを組み立てている場合は、最終的な JSON をコピーして、オンラインの「JSON Validator」や「JSON Linter」に貼り付けます。括弧の対応の誤りや不正なカンマといった構文エラーをすぐに見つけられます。
4. **API のバージョンを確認する:** 使っているクエリ構文 (例: `knn` 検索) が、実行中の OpenSearch のバージョンでサポートされているかを確認します。

## ほかにできること

行と列を確認しても構文エラーが見つからない場合もあります。これは誰にでも起こることです。クエリとエラーメッセージを OpenSearch のコミュニティフォーラムに投稿すれば、別の人の目で数秒で見つけてもらえることも少なくありません。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
