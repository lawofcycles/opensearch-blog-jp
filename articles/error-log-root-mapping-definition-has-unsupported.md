---
title: "[翻訳] エラーログ: root mapping definition has unsupported parameters"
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

https://opensearch.org/blog/error-logs/error-log-root-mapping-definition-has-unsupported-parameters/

**エラーログ:** インデックスやインデックステンプレートを作成するときに、`_mappings` の構造が最上位の階層で間違っていると、このエラーが発生します。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "mapper_parsing_exception",
        "reason": "Root mapping definition has unsupported parameters:
                   [my_index_type] [properties] [...]"
      }
    ],
    "type": "mapper_parsing_exception",
    "reason": "Root mapping definition has unsupported parameters:
               [my_index_type] [properties] [...]"
  },
  "status": 400
}
```

よく見かける別の形は次のとおりです。

```json
"reason": "Mapping definition for [_doc] has unsupported parameters: [enabled]"
```

## なぜ発生するのか

これはマッピング定義の構文エラーの一種で、マッピングの最上位に、そこに置くべきでないキーを書いていることを意味します。

**歴史的な経緯:** かなり古いバージョン (Elasticsearch 6.x 以前) では、インデックスに「マッピングタイプ」(`_doc` や、`my_index_type` のような独自の名前) がありました。当時のマッピングの構造は `{"mappings": {"my_index_type": {"properties": {...}}}}` のような形でした。

**この書き方は現在サポートされていません。** マッピングタイプは廃止されました。

現在の正しいマッピング構造では、`properties` を `mappings` の直下に置きます。

- **旧形式 (エラーになる):** `{"mappings": {"my_index_type": {"properties": {...}}}}`
- **新形式 (正しい):** `{"mappings": {"properties": {...}}}`

このエラーが出るのは、マッピング定義が*旧形式*の構造で書かれているためです。`enabled` のような不正なキーを最上位に追加した場合にも、同じエラーが発生します (`enabled` はルートではなく、個々のフィールドの下に書くキーです)。

## ベストプラクティス

1. **マッピングタイプを取り除く:** これが最も多い対処法です。古いバージョンから移行している場合や、古いサンプルをコピーした場合は、JSON から**マッピングタイプの階層を削除**します。

   修正前 (エラーになる):

   ```json
   {
     "mappings": {
       "_doc": {
         "properties": { "my_field": { "type": "keyword" } }
       }
     }
   }
   ```

   修正後:

   ```json
   {
     "mappings": {
       "properties": { "my_field": { "type": "keyword" } }
     }
   }
   ```

2. **ほかに不正なキーがないか確認する:** エラーメッセージには不正なキーがすべて列挙されます。`mappings` の最上位に置けるキーは、`properties`、`_meta`、`dynamic`、`runtime` などごく一部です。それ以外のキー (`enabled` や `dynamic_templates` など) は、本来の位置に移動してください。

## ほかにできること

移行後にマッピングの扱いで迷っている方は少なくありません。「マッピングタイプの廃止」は大きな変更です。正しい `_mappings` の構造は OpenSearch のドキュメントで確認できます。古いマッピングをコミュニティフォーラムに投稿して、変換の手助けを求めることもできます。[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせることもできます。
