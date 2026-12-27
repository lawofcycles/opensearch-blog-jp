---
title: "[翻訳] エラーログ: XContentParseException (不正な形式の JSON)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "json", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-xcontentparseexception-the-malformed-json/

**エラーログ:** リクエストボディとして送った JSON が壊れていることを示す、低レベルのエラーです。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "x_content_parse_exception",
        "reason": "[1:30] [my_index]
                   Unexpected character ('\"' (code 34)):
                   was expecting a colon to separate field name and value",
        "line": 1,
        "col": 30
      }
    ],
    "type": "x_content_parse_exception",
    // ...
  },
  "status": 400
}
```

## なぜ発生するのか

これは OpenSearch のロジックのエラーではなく、**JSON の構文エラー**です。OpenSearch のパーサー (`XContent` と呼ばれます) がリクエストボディを読み込もうとしましたが、JSON そのものが不正なため失敗しました。

`ParsingException` (シリーズ第 14 回) とは別のエラーです。`ParsingException` は JSON としては*正しい*ものの、*クエリの組み立てが正しくない*場合に発生します。今回のエラーは、JSON そのものの形式が壊れていることを意味します。

エラーメッセージには、問題の箇所を特定するための情報がそろっています。

- `[1:30]`: エラーは `line: 1` (1 行目)、`column: 30` (30 列目) にあります。
- `Unexpected character ('"')`: パーサーが `"` という文字を検出しました。
- `was expecting a colon`: パーサーはその位置に `:` が来ることを*期待していました*。

つまり、`{"my_field": "my_value"}` と書くべきところを `{"my_field" "my_value"}` のように書いている可能性が高いということです。

ほかによくある原因は次のとおりです。

- 配列やオブジェクトの最後の要素の後ろに、余分なカンマ (末尾カンマ) が付いている。
- 要素と要素の間のカンマが抜けている。
- 必須のダブルクォート (`"`) ではなく、シングルクォート (`'`) を使っている。

## ベストプラクティス

1. **JSON リンターを使う:** 最も手早い対処法です。JSON のリクエストボディを*丸ごと*コピーし、「JSON Linter」や「JSON Validator」といった Web サイトに貼り付けます。構文エラーの箇所がすぐにハイライトされます。
2. **エラーメッセージを読む:** `line`、`col`、`reason` を見れば、どこを確認すればよいか、何が間違っているかが正確にわかります。
3. **OpenSearch Dashboards の Dev Tools を使う:** クエリを組み立てるときは Dev Tools コンソールを使います。Dev Tools には JSON の検証機能が組み込まれており、リクエストを送信する*前*の時点で、構文エラーのある行の横に赤い `X` を表示します。
4. **JSON ライブラリを使う:** アプリケーションで JSON を組み立てる場合は、文字列の連結で組み立てては*いけません*。`gson`、`jackson`、`json.dumps` などの適切なライブラリでオブジェクトをシリアライズしてください。そうすれば、常に正しい JSON が生成されます。

## ほかにできること

それでもタイプミスが見つからない場合もあります。これは誰にでも起こることです。JSON リクエストを OpenSearch のコミュニティフォーラムに貼り付ければ、別の人の目ですぐに見つけてもらえることが多いでしょう。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
