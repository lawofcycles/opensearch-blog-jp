---
title: "[翻訳] エラーログ: Unable to find saved object (消えたダッシュボード)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-logunable-to-find-saved-object-the-missing-dashboard/

**エラーログ:** このエラーは、すでに存在しないダッシュボード、ビジュアライゼーション、インデックスパターンへのリンクをクリックしたときに、OpenSearch Dashboards の UI に表示されます。

```
Saved object not found

Error: Unable to find saved object

Could not locate that saved object (id: a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8)
```

Dashboards がそのオブジェクトを読み込もうとしたときに、ブラウザの開発者コンソールや Dashboards のサーバーログに 404 エラーが出ることもあります。

## なぜ発生するのか

これは単純な「Not Found」エラーで、その対象が Dashboards のオブジェクトだというだけです。ダッシュボード、ビジュアライゼーション、インデックスパターン、保存済みクエリはすべて、OpenSearch の内部インデックス (通常は **`.opensearch_dashboards`** という名前) にドキュメントとして保存されています。

このエラーは、Dashboards が指定された ID のドキュメントをこのインデックスから探したものの、見つからなかったことを表しています。

主な原因は次のとおりです。

1. **削除された:** 誰か (または API を呼ぶスクリプト) がダッシュボードやビジュアライゼーションを手動で削除しました。
2. **インデックスが壊れている:** `.opensearch_dashboards` インデックス自体が正常な状態ではなく (例: ステータスが `red` や `yellow`)、OpenSearch がこのインデックスを読み取れません。
3. **マルチテナンシーの問題:** オブジェクトを作成したテナントとは別の Dashboards テナント (例: 「Private」やカスタムテナント) にいます。オブジェクトはテナントごとに分離されています。
4. **URL が古い:** 古いブックマークや URL を使っています。その URL が指すオブジェクトは削除された後に作り直されており、作り直したオブジェクトには新しい ID が割り当てられています。
5. **マイグレーションの失敗:** OpenSearch のバージョンアップグレード後に、`.opensearch_dashboards` インデックス内の保存済みオブジェクトのマイグレーションが失敗した可能性があります。

## ベストプラクティス

1. **テナントを確認する:** まず、Dashboards 右上の「Tenant」メニューを確認します。正しいテナントにいるでしょうか。「Global」や「Private」に切り替えて、オブジェクトが表示されるか確認します。
2. **インデックスの状態を確認する:** **Dev Tools** で `GET /_cluster/health/.opensearch_dashboards?v` を実行し、ステータスが `green` であることを確認します。`red` や `yellow` であれば、まずこのインデックスの未割り当てシャードを解消する必要があります。
3. **スナップショットから復元する:** オブジェクトを誤って削除した場合、復元するには `.opensearch_dashboards` インデックスの最近のスナップショットから戻すしかありません。
4. **Dashboards のサーバーログを確認する:** `opensearch_dashboards.log` ファイルには、起動時やエラー発生時の詳しい情報が出力されていることがあります。マイグレーションの失敗が原因の場合は特に役立ちます。

## ほかにできること

重要なダッシュボードを失い、スナップショットもないという状況は厳しいですが、コミュニティには高度な復旧用スクリプトがあるかもしれません。スナップショットからの復元やテナンシーについてサポートが必要な場合は、フォーラムか [OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
