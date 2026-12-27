---
title: "[翻訳] エラーログ: illegal_argument_exception: Text fields are not optimised"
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

https://opensearch.org/blog/error-logs/error-log-illegal-argument-exception-text-fields-are-not-optimised/

**エラーログ:** クエリが失敗したときに `root_cause` としてよく返されるエラーの 1 つです。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_argument_exception",
        "reason": "Text fields are not optimised for operations that require per-document field data like aggregations and sorting, therefore these operations are disabled by default. Please use a keyword field instead."
      }
    ],
    // ...
  },
  "status": 400
}
```

## なぜ発生するのか

このエラーの背景には、OpenSearch の基本的な概念があります。`text` 型としてマッピングされたフィールドに対して、**ソート**、**集計 (group by)**、または**スクリプト**を実行しようとすると、このエラーになります。

- **`text` フィールド**は全文検索のためのフィールドです。`text` フィールドの値は*解析 (analyze)* されます。たとえば `"OpenSearch-Log-1"` という文字列は `["opensearch", "log", "1"]` というトークンに分割されます。この仕組みのおかげで「log」で検索できますが、元の文字列でソートすることはできなくなります。
- **`keyword` フィールド**は値の完全一致を前提とした操作のためのフィールドです。`keyword` フィールドの値は解析されず、`"OpenSearch-Log-1"` はその文字列のまま 1 つの値として保存されます。ソート、集計、完全一致のフィルタには `keyword` フィールドを使う必要があります。

解析済みの `text` フィールドでソートや集計を行おうとすると、大量のデータ (fielddata と呼ばれます) がメモリに読み込まれ、ノードがクラッシュするおそれがあります。そのため、OpenSearch はこの操作をデフォルトで無効にしています。

## ベストプラクティス

**1. `.keyword` フィールドを使う:** 99% のケースはこれで解決します。標準のテンプレートを使っている場合、OpenSearch は `text` フィールドに `.keyword` サブフィールドをデフォルトで作成します。フィールド名が `my_field` であれば、ソートや集計の対象を `my_field.keyword` に変更してください。

**2. マッピングを確認する:** Dev Tools で `GET /my-index/_mapping` を実行し、対象のフィールドを探します。多くの場合、次のように表示されます。

```json
"my_field": {
  "type": "text",
  "fields": {
    "keyword": { "type": "keyword" } // <-- これを使います
  }
}
```

**3. マッピングを修正する (`.keyword` がない場合):** `fields` ブロックがない場合は、正しいマッピングで新しいインデックスを作成し (インデックステンプレートを使うのが最適です)、古いデータを再インデックスする必要があります。既存のデータにこのマッピングを後から追加することはできません。

**4. `fielddata=true` は絶対に有効にしない:** `text` フィールドに `fielddata=true` を設定すればこのエラーを「解決」できる、という助言を見かけることがあります。この設定は行わないでください。いわば「メモリ爆弾」で、`CircuitBreakingException` の発生やノードの不安定化につながります。常に `keyword` フィールドを使ってください。

## ほかにできること

text と keyword の違い、マッピング、データの再インデックス方法で迷っていませんか。これらは OpenSearch の中核となる部分なので、コミュニティに気軽に相談してください。データモデリングについて詳しく話を聞きたい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
