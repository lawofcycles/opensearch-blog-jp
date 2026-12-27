---
title: "[翻訳] エラーログ: mapper_parsing_exception (データ型の不一致によるエラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "mapping", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-mapper_parsing_exception-the-wrong-data-type-error/)

**エラーログ:** このエラーはインデックス作成 (ドキュメントの書き込み) の際に発生し、bulk リクエストが失敗する原因としてもよく見られます。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "mapper_parsing_exception",
        "reason" : "failed to parse field [http_response_code] of type [long] in document with id '...'. 
                    Preview of field's value: 'N/A'"
      }
    ],
    "type" : "mapper_parsing_exception",
    "reason" : "failed to parse field [http_response_code]...",
    "caused_by" : {
      "type" : "number_format_exception",
      "reason" : "For input string: \"N/A\""
    }
  },
  "status" : 400
}
```

## なぜ発生するのか

`MapperParsingException` は、インデックスのスキーマ (「マッピング」と呼びます) と一致しないデータを送信したことを意味します。

上の例では次のことが起きています。

1. インデックスのマッピングでは、`http_response_code` フィールドが `long` (数値) として定義されています。
2. アプリケーションが、`http_response_code` の値が `"N/A"` (文字列) のドキュメントを送信しました。
3. 数値専用のフィールドに文字列 `"N/A"` は格納できないため、OpenSearch はドキュメントを拒否してこのエラーを返します。

OpenSearch を使い始めたユーザーが最もよく直面するデータ品質の問題です。

## ベストプラクティス

1. **マッピングを確認する:** まず、OpenSearch がどのようなデータを想定しているかを把握します。`GET /my-index-name/_mapping` を実行して、該当フィールドのデータ型 (`long`、`keyword`、`text`、`boolean` など) を確認してください。
2. **データをクレンジングする (最善の方法):** 最も望ましいのは、送信元でデータを「クレンジング」することです。アプリケーション (Logstash、Filebeat、独自のコードなど) 側で、OpenSearch に送信する前にデータの形式をそろえてください。たとえば、`"N/A"` を `null` や `0` などの特定の数値に置き換えます。
3. **マッピングを修正する (必要な場合):** 同じフィールドに数値と文字列の両方を格納する必要がある場合は、再インデックスが必要です。そのフィールドを `keyword` (文字列の完全一致用) または `text` (全文検索用) としてマッピングした新しいインデックスを作成してください。既存のフィールドのマッピングは変更できません。

## ほかにできること

データのクレンジング方法や、新しいマッピングで再インデックスする方法がわからない場合は、OpenSearch コミュニティに質問してください。データのサンプルとマッピングを示せば、最適な進め方を提案してもらえます。詳しいサポートが必要な場合は、[OpenSearch Slack](http://opensearch.slack.com) で活発な OpenSearch コミュニティに問い合わせてください。
