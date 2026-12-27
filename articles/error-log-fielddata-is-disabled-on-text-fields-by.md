---
title: "[翻訳] エラーログ: Fielddata is disabled on text fields by default"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "mapping", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-fielddata-is-disabled-on-text-fields-by-default/

**エラーログ:** クエリが text フィールドの元の値に対してソート、集計、またはアクセスしようとすると、このエラーが `root_cause` として返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_argument_exception",
        "reason": "Fielddata is disabled on text fields by default.
                   Set fielddata=true on [your_field_name] in order
                   to load fielddata in memory..."
      }
    ], ...
  },
  "status": 400
}
```

## なぜ発生するのか

このエラーは、OpenSearch が**クラスタのクラッシュを防ぐために意図的に返している**ものです。

- `text` フィールドは*解析 (analyze)* されます (例: `"Quick Brown Fox"` は [`"quick", "brown", "fox"`] に分割されます)。
- このフィールドでソートや集計を行うには、OpenSearch は*全*ドキュメントの*全*ユニークトークンを JVM ヒープに読み込む必要があります。これを **fielddata** と呼びます。
- `text` フィールドに対するこの処理は大量のメモリを消費します。しかも、得られる結果が期待どおりになることはほとんどありません (ソートの対象は「Quick Brown Fox」ではなく「brown」「fox」「quick」になります)。さらに、`OutOfMemoryError` を引き起こしやすくなります。

そのため、OpenSearch はデフォルトでこの処理を無効にしています。エラーメッセージは有効にする方法 (`Set fielddata=true`) を*示して*いますが、これは罠です。

## ベストプラクティス

1. **`fielddata=true` を設定しない:** 99.9% のケースでこれは誤った対処です。いわば「メモリ爆弾」で、`CircuitBreakingException` の発生やノードの不安定化につながります。
2. **本当の対処は `.keyword` フィールドを使うこと:** ほとんどの場合、求めているのはこちらです。keyword フィールドは解析されず、元の文字列を*そのまま*保存します (例: `"Quick Brown Fox"`)。ソートや集計向けに最適化されています。
3. **マッピングを確認する:** デフォルトでは、ほとんどの text フィールドに `.keyword` サブフィールドがあります。
   - **エラーになるクエリ:** `{"sort": "my_field"}`
   - **修正後のクエリ:** `{"sort": "my_field.keyword"}`
4. **マッピングを修正する:** インデックスのマッピングに `.keyword` サブフィールドが*ない*場合は、サブフィールドを定義したインデックステンプレートでインデックスを作り直し、データを再インデックスする必要があります。

## ほかにできること

`text` と `keyword` の違いで迷っていませんか。これは OpenSearch のマッピングで最も重要な概念です。マッピングについて OpenSearch コミュニティに相談するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
