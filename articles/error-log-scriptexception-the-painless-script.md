---
title: "[翻訳] エラーログ: ScriptException (Painless スクリプトのエラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting", "painless"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-scriptexception-the-painless-script-error/

**エラーログ:** スクリプト (`script_score`、`script_field`、update クエリなど) を使っているときに、クエリが失敗した原因 (`root_cause`) としてこのエラーが表示されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "script_exception",
        "reason": "runtime error",
        "script_stack": [
          "if (doc['my_field'].value > 10) { ...", // <-- 実行したスクリプト
          "    ^---- HERE"                          // <-- 失敗した箇所
        ],
        "script": "if (doc['my_field'].value > 10) { ... }",
        "lang": "painless",
        "caused_by": {
          "type": "null_pointer_exception",       // <-- 本当の原因
          "reason": "Cannot invoke \">\" on null"
        }
      }
    ],
    ...
  },
  "status": 400
}
```

## なぜ発生するのか

Painless スクリプトにバグがあります。Painless は OpenSearch で使われるスクリプト言語です。ほかのコードと同じく、構文エラーや実行時エラーが起こることがあります。

エラーレスポンスには、原因を突き止めるための手がかりがすべてそろっています。

- **`type: "script_exception"`:** 問題がスクリプトにあることを示します。
- **`script_stack`:** スクリプトのどの行の何文字目で失敗したかを指し示します。
- **`caused_by`:** *最も重要な部分*です。Java レベルの例外が示されます。この例では `NullPointerException` (NPE) です。

この NPE は、スクリプトが (フィールドの値を取得するために) `doc['my_field'].value` を実行したとき、クエリ対象のドキュメントのうち少なくとも 1 件で `my_field` フィールドが `null` だった (フィールドが存在しないか、値を持っていなかった) ために発生しました。その結果、スクリプトは `null > 10` を評価しようとしてエラーになりました。

## ベストプラクティス

1. **防御的にコードを書く (null をチェックする):** フィールドが存在しない可能性を*常に*想定してください。フィールドの値にアクセスする前に、フィールドが存在するかを確認します。
   - **悪い例:** `if (doc['my_field'].value > 10) ...`
   - **良い例:** `if (doc['my_field'].size() > 0 && doc['my_field'].value > 10) ...`
   - `.value` を取得する前にフィールドが存在し null でないことを確かめるには、`doc['field_name'].size() > 0` でチェックするのが標準的な方法です。

2. **`?.` (安全参照演算子) を使う:** Painless は「安全参照 (safe navigation)」演算子をサポートしています。
   - **良い例:** `if (doc['my_field']?.value > 10) ...`
   - `?.` を使うと、`doc['my_field']` が null の場合はそこで評価を止めて `.value` にアクセスしないため、NPE を防げます。

3. **Dev Tools でテストする:** 実際のクエリで使う前に、`POST _scripts/painless/_execute` API を使ってサンプルドキュメントでスクリプトをテストしてください。デバッグのサイクルをずっと短くできます。

## ほかにできること

Painless スクリプトの扱いに困ったときは、Painless 言語のドキュメントが一番の情報源です。OpenSearch コミュニティフォーラムにスクリプトとエラーを投稿して助けを求めることもできます。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
