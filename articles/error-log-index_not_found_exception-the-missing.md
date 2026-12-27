---
title: "[翻訳] エラーログ: index_not_found_exception (見つからないインデックス)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

@[card](https://opensearch.org/blog/error-logs/error-log-index_not_found_exception-the-missing-index/)

**エラーログ:** このエラーは原因がわかりやすく、よく見かけるエラーです。クライアントのログにも API のレスポンスにも現れます。

```
org.opensearch.index.IndexNotFoundException: no such index [my-missing-index]
```

JSON レスポンスでは次のように返ります。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "index_not_found_exception",
        "reason" : "no such index [my-missing-index]",
        "resource.type" : "index_or_alias",
        "resource.id" : "my-missing-index",
        "index_uuid" : "_na_",
        "index" : "my-missing-index"
      }
    ],
    ...
  },
  "status" : 404
}
```

## なぜ発生するのか

このエラーの意味は単純で、指定した名前のインデックスまたはエイリアスを OpenSearch が見つけられなかったということです。

よくある原因は次のとおりです。

1. **単純なタイプミス:** クエリ内のインデックス名を打ち間違えている (例: `my_index` のつもりで `my-index` と書いている)。
2. **日付の誤り:** 時系列インデックス (例: `logs-2025-11-04`) を検索しているが、その日のデータがまだ 1 件もインデックスされていないため、インデックス自体が存在しない。
3. **エイリアスの問題:** エイリアスに対してクエリを実行しているが、そのエイリアスが存在しないか、どのインデックスにも紐付いていない (いわゆる「空の」エイリアスになっている)。
4. **インデックスが削除された:** クリーンアップ用のスクリプトや、ISM (Index State Management) ポリシーによる自動処理が、クエリ対象のインデックスを削除している。

## ベストプラクティス

1. **名前を確認する:** 最初に必ずスペルを再確認してください。`GET /_cat/indices?v` や `GET /_cat/aliases?v` で既存のインデックスとエイリアスを一覧表示し、名前が正しいかを確かめます。
2. **インデックスの自動作成を有効にする:** 日付ごとのインデックスにデータを送る場合は、インデックスの自動作成を有効にできます。`opensearch.yml` で `action.auto_create_index: "logstash-*,my-pattern-*,..."` を設定します。(注意: この設定は慎重に扱ってください。タイプミスがあると、不要なインデックスが大量に自動作成されることがあります。)
3. **インデックステンプレートを使う:** 時系列データでは、インデックステンプレートとインデックスエイリアスを組み合わせる方が望ましい方法です。すべてのクライアントは 1 つのエイリアス (例: `my-logs-write`) に書き込むようにします。そのうえで ISM ポリシーを設定すれば、必要なタイミングで新しいインデックス (`my-logs-000001`, `my-logs-000002`) を自動作成し、エイリアスをロールオーバーできます。
4. **エラーにならないようにクエリする:** インデックスが存在しない場合があっても問題ない検索 (例: 直近 3 日分の検索) では、検索リクエストの URL パラメータに `ignore_unavailable=true` を追加します。このパラメータを付けると、OpenSearch は指定されたインデックスのうち存在しないものをエラーにせず、無視して検索します。

## ほかにできること

エイリアス、インデックステンプレート、ISM ポリシーのどれを使うべきか迷っている場合は、OpenSearch の運用の中心となるテーマなので、コミュニティに相談してください。自分のデータに合わせた例を教えてもらえます。データアーキテクチャをより深く検討したい場合も、[OpenSearch Slack](http://opensearch.slack.com) で活発な OpenSearch コミュニティに助けを求めることができます。
