---
title: "[翻訳] エラーログ: too_many_clauses: max_clause_count is set to 1024"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "lucene", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-too_many_clauses-max_clause_count-is-set-to-1024/)

**エラーログ:** このエラーは、検索クエリのエラーレスポンスに `root_cause` として含まれます。多くの場合、非常に大きな配列を渡した `terms` クエリで発生します。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_state_exception",
        "reason": "Failed to execute phase [query]",
        "caused_by": {
          "type": "too_many_clauses",
          "reason": "max_clause_count is set to 1024"
        }
      }
    ],
    "type": "search_phase_execution_exception",
    // ...
  },
  "status": 500
}
```

## なぜ発生するのか

これは Lucene (OpenSearch の内部で動いている検索エンジン) が持つ安全のための上限です。`terms` クエリなどの特定のクエリ (たとえば「`user_id` が [1, 2, 3, ... 5000] のいずれかであるドキュメントをすべて探す」) を実行すると、Lucene はこれを「Boolean クエリ」(`user_id=1 OR user_id=2 OR ...` のような形) に展開します。

数百万個の `OR` 句を持つクエリ 1 つで CPU とメモリを使い尽くさないように、Lucene は 1 つの Boolean クエリに含められる句の数に固定の上限を設けています。デフォルトの上限は **1024** です。

このエラーが出たクエリは、この上限を超えています。おそらく 1024 個を超える値を渡した `terms` クエリです。

## ベストプラクティス

1. **term の数を減らす:** 最善の対処は、アプリケーション側のロジックを変えることです。クエリを複数の小さなリクエストに分割できないか検討してください (たとえば 1000 個ずつ 5 回のリクエストに分ける)。
2. **`terms_lookup` 機能を使う:** term のリストが*別のインデックス*にあるなら、`terms_lookup` を使えます。これを使うと、すべての term をクライアントから送る代わりに、OpenSearch がドキュメントから term を取得します。
3. **上限を引き上げる (非推奨):** この上限は引き上げることも*できます*が、**細心の注意**を払って行ってください。上限を上げると、クエリが遅くなったりクラスタが不安定になったりしやすくなります。どうしても必要な場合は、*インデックス単位*で変更できます。

```json
PUT /my-index/_settings
{
  "index.query.bool.max_clause_count": 2048
}
```

4. クラスタ全体の設定をこの目的で動的に変更する方法は非推奨であり、勧められません。

## ほかにできること

大量の ID のリストに対してクエリする最適な方法を探していませんか。これはよくある設計上の課題です。`terms_lookup` や `_msearch` といったパターンについて OpenSearch コミュニティに相談してください。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
