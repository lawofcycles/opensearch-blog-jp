---
title: "[翻訳] エラーログ: unknown key [X] for create index / unknown parameter [Y]"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-unknown-key-x-for-create-index-unknown-parameter-y/

**エラーログ:** このエラーは、インデックスの作成、マッピングの定義、クエリの実行で、無効なパラメータやスペルを誤ったパラメータを指定したときに表示されます。

インデックスを作成したときのエラーは次のとおりです。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "illegal_argument_exception",
        "reason": "unknown key [propertis] for create index" // <-- タイプミス
      }
    ],
    "type": "illegal_argument_exception",
    "reason": "unknown key [propertis] for create index"
  },
  "status": 400
}
```

クエリを実行したときのエラーは次のとおりです。

```json
"root_cause": [
  {
    "type": "parsing_exception",
    "reason": "unknown parameter [fromm]
               did you mean [from]?", // <-- 正しい候補を示してくれる
    "line": 1, "col": 20
  }
]
```

## なぜ発生するのか

原因は単純な**タイプミスか構文の誤り**です。API リクエストで指定した JSON のキーやパラメータが、その文脈では OpenSearch に認識されません。

- 1 つ目の例では、`_mappings` ブロックの中に `"propertis"` と書いています。正しいキーは `"properties"` です。
- 2 つ目の例では、検索クエリに `"fromm": 10` と書いています。正しいパラメータは `"from": 10` です。

OpenSearch のパーサーは厳格です。認識できないキーがあると、想定外の動作を防ぐためにリクエスト全体を拒否します。ただし、エラーメッセージはたいてい具体的で、正しいスペルを示してくれることもよくあります。

## ベストプラクティス

1. **エラーメッセージを読む:** このエラーは最も簡単に直せるエラーです。エラーメッセージに、認識できなかったキーが*そのまま*表示されます。
2. **「did you mean...」の候補を確認する:** OpenSearch は、ユーザーが本来何を書こうとしたかを推測できることがよくあります。候補が表示されていれば、ほぼ間違いなくそれが正解です。
3. **OpenSearch Dashboards の Dev Tools を使う:** Dev Tools のコンソールには優れた自動補完があります。`"prop..."` と入力し始めると `"properties"` が候補に出るので、そもそもタイプミスをしにくくなります。
4. **ドキュメントを確認する:** 迷ったときは、使っている API (`_search` API や `_mappings` API など) の OpenSearch 公式ドキュメントを開き、有効なパラメータとキーの一覧を確認してください。

## ほかにできること

JSON オブジェクトをにらんでもタイプミスが見つからないことは誰にでもあります。行き詰まったら、JSON とエラーを OpenSearch コミュニティフォーラムに貼ってみてください。別の人が見れば、たいてい数秒で間違いを見つけてくれます。直接サポートを受けたい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
