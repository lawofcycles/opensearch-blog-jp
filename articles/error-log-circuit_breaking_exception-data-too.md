---
title: "[翻訳] エラーログ: circuit_breaking_exception: Data too large"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "jvm", "aggregation", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-circuit_breaking_exception-data-too-large/)

**エラーログ:** ある操作 (多くの場合は集計を含む検索クエリ) がメモリを消費しすぎて `OutOfMemoryError` を起こし、ノードをクラッシュさせるおそれがあると OpenSearch が判断したときに、このエラーが発生します。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "circuit_breaking_exception",
        "reason" : "[parent] Data too large, data for [] would be [123456789b] which is larger than the limit of [67108864b]",
        "bytes_wanted" : 123456789,
        "bytes_limit" : 67108864
      }
    ],
    "type" : "circuit_breaking_exception",
    "reason" : "[parent] Data too large, data for [] would be [123456789b] which is larger than the limit of [67108864b]"
  },
  "status" : 429
}
```

## なぜ発生するのか

OpenSearch は、操作がメモリを使いすぎて Java Virtual Machine (JVM) がクラッシュするのを防ぐために、サーキットブレーカーを使っています。クエリのメモリ使用量の見積もりが設定された上限を超えると、サーキットブレーカーが作動して操作を中止し、この例外を返します。

主な原因は次のとおりです。

1. **`[parent]` サーキットブレーカー:** 最もよく見かけるケースです。クエリ (複雑な集計、深くネストしたドキュメント、大きな `terms` 集計を含むものが多い) が、JVM ヒープに多すぎるデータを読み込もうとしています。
2. **`[fielddata]` サーキットブレーカー:** 多くの場合、`fielddata` を有効にした `text` フィールドでソートや集計をしようとしています。`fielddata` はフィールドのユニークな語をすべてメモリに読み込みます。カーディナリティの高い text フィールドでは、このメモリ消費が非常に大きくなります。
3. **`[request]` サーキットブレーカー:** 1 件のリクエスト (bulk リクエストや非常に大きな検索リクエストなど) が大きすぎます。

## ベストプラクティス

1. **クエリと集計を最適化する:**
   - `size` を減らす: `terms` 集計では、すべての結果が必要でなければ `size` パラメータを小さくします。
   - 集計の前に絞り込む: 集計を実行する前にフィルタを適用し、対象のデータを減らします。
   - text フィールドでカーディナリティの高い `terms` 集計をしない: テキスト系のフィールドで集計したい場合は、そのフィールドに `keyword` サブフィールドを用意し、サブフィールドで集計します。
   - ページネーション: 非常に大きな結果セットを深くたどる場合は、`from`/`size` ではなく `search_after` か scroll API を使います。
2. **`text` フィールドで `fielddata` を有効にしない:** これはほぼ例外なく誤った解決策です。集計やソートには `.keyword` サブフィールドを使います。
3. **JVM ヒープを増やす (慎重に):** `jvm.options` で JVM のヒープサイズ (`ES_JAVA_OPTS="-Xms..." "-Xmx..."`) を増やすこともできます。ただし、ヒープを大きくするとガベージコレクションの停止時間が長くなることがあります。目安として、ヒープに割り当てるのは総 RAM の 50% までとし、上限は約 30〜32 GB とします。
4. **スケールアウトする:** クラスタにデータノードを追加します。メモリの負荷が複数の JVM に分散されます。

## ほかにできること

`CircuitBreakingException` が繰り返し発生していませんか。問題のクエリとマッピングを OpenSearch コミュニティで共有すれば、具体的な最適化のアドバイスを得られます。クラスタのサイジングやクエリの最適化について専門的な支援が必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
