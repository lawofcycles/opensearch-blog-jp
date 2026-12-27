---
title: "[翻訳] エラーログ: InvalidIndexNameException (使えないインデックス名)"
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

https://opensearch.org/blog/error-logs/error-log-invalidindexnameexception-the-illegal-name/

**エラーログ:** このエラーは、命名規則に従っていない名前で新しいインデックスを作成しようとしたときに表示されます。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "invalid_index_name_exception",
        "reason" : "Invalid index name [My-Index-Name], must be lowercase",
        "index_uuid" : "_na_",
        "index" : "My-Index-Name"
      }
    ],
    "type" : "invalid_index_name_exception",
    "reason" : "Invalid index name [My-Index-Name], must be lowercase"
  },
  "status" : 400
}
```

## なぜ発生するのか

OpenSearch のインデックス名には厳格な命名規則があります。このエラーは、指定した名前が規則のどれかに違反していることを示します。

よくある違反は次のとおりです。

1. **大文字を使っている:** 最も多い原因です。インデックス名はすべて小文字にする必要があります。
2. **使えない文字を含んでいる:** `\`、`/`、`*`、`?`、`"`、`<`、`>`、`|`、空白、`,`、`#` は使えません。
3. **使えない文字で始まっている:** インデックス名の先頭に `_` (アンダースコア)、`-` (ハイフン)、`+` (プラス) は使えません。また、`.` で始まる名前は OpenSearch の内部インデックス用に予約されています。
4. **その他の規則:** `.` や `..` だけの名前は使えません。また、名前の長さは 255 バイト以下にする必要があります。

## ベストプラクティス

1. **常に小文字を使う:** すべてのアプリケーションとスクリプトで守る決まりにしてください。
2. **`kebab-case` を使う:** 推奨される命名規則は、単語をハイフンでつなぐ形式です (例: `my-application-logs-2025.11.03`)。アンダースコア (`_`) も使えますが、一般にはハイフンの方が好まれます。
3. **命名を標準化する:** インデックス名について、わかりやすく一貫したパターンを決めてください。たとえば `[team]-[application]-[datatype]-[date]` というパターンがおすすめです。このパターンに従うと、`web-nginx-access-2025-11-03` や `billing-api-errors-prod` のような名前になります。
4. **クライアントの設定を確認する:** インデックス名を自分で指定していない場合は、クライアント (Logstash や Filebeat など) の設定を確認してください。インデックス名はクライアントの出力設定で指定されていることが多く、そこで無効な名前が生成されている可能性があります。

## ほかにできること

組織に合った命名規則がなかなか決まらない場合は、OpenSearch コミュニティフォーラムで相談してみてください。このテーマはフォーラムでの議論に向いています。[OpenSearch Slack](http://opensearch.slack.com) でも、活発な OpenSearch コミュニティに助けを求めることができます。
