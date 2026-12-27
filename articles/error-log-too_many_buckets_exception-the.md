---
title: "[翻訳] エラーログ: too_many_buckets_exception (集計の爆発)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "aggregation", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-too_many_buckets_exception-the-aggregation-explosion/)

**エラーログ:** 集計 (`terms` 集計や `histogram` 集計など) を含む検索を実行すると、クエリが次のエラーで失敗します。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_argument_exception",
        "reason": "Trying to create too many buckets.
                   Must be less than or equal to: [10000]...
                   This limit can be set by the cluster setting
                   [search.max_buckets]."
      }
    ],
    "type": "search_phase_execution_exception",
    // ...
  },
  "status": 503
}
```

## なぜ発生するのか

このエラーは、クラスタのメモリと安定性を守るための**重要な安全装置**です。集計、特に `user_id` や `ip_address` のようなカーディナリティ (値の種類数) の高いフィールドに対する `terms` 集計は、ユニークなバケットを数百万、場合によっては数十億も生成しようとして「爆発」することがあります。

バケットは 1 つごとにコーディネーティングノードのメモリ (JVM ヒープ) を消費します。上限がなければ、たった 1 つの不適切な集計クエリで即座に `OutOfMemoryError` (シリーズ第 26 回) が発生し、ノードがクラッシュしかねません。

これを防ぐため、OpenSearch には **`search.max_buckets`** というクラスタ全体の設定があり、デフォルト値は **10,000** です。このエラーは、集計クエリ (またはネストした集計の組み合わせ) が 10,000 を超えるバケットを生成しようとしたため、OpenSearch がクエリを中断したことを意味します。

## ベストプラクティス

1. **(可能なら) 上限を引き上げない:** 対処法は、単に `max_buckets` の上限を引き上げることでは*ありません*。それは警告灯を隠すようなものです。本当の対処は**クエリを見直すこと**です。
2. **先に絞り込む:** 検索に `query` フィルターを追加し、集計の*前に*対象ドキュメント数を大幅に減らします (例: 時間範囲や特定の顧客で絞り込む)。
3. **`.keyword` を使う:** 解析 (analyze) される text フィールドではなく、`keyword` フィールドで集計していることを確認します。
4. **`cardinality` を使う:** ユニークユーザーが*何人*いるかを知りたいだけなら、`cardinality` 集計を使います。近似値ですが、メモリ使用量ははるかに少なく済みます。
5. **上限を引き上げる (最終手段):** クエリが安全だと*わかって*いて、15,000 バケットが*どうしても*必要な場合は、(慎重に) 上限を引き上げることもできます。**これは危険な操作です。**

```json
PUT /_cluster/settings
{
  "transient": {
    "search.max_buckets": 15000
  }
}
```

## ほかにできること

カーディナリティの高いフィールドから「上位 N 件」を取り出そうとしていませんか。これはよくある課題です。クエリ設計やパフォーマンスについては OpenSearch コミュニティに相談してください。クラスタの安定性について直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
