---
title: "[翻訳] エラーログ: Courier fetch: XXX of YYY shards failed (ダッシュボードの検索失敗)"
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

https://opensearch.org/blog/error-logs/error-log-courier-fetch-xxx-of-yyy-shards-failed-the-dashboard-search-failure/

**エラーログ:** このエラーは、ダッシュボードを読み込んだとき、Discover でクエリを実行したとき、またはビジュアライゼーションを使ったときに、**OpenSearch Dashboards の UI 上** (ブラウザ内) に表示されます。

```
Courier fetch: 10 of 20 shards failed.

The following shards had errors:

- index: my-logs-2025.11.03, shard: 0, reason: search_phase_execution_exception
- …
```

## なぜ発生するのか

「Courier」は、OpenSearch Dashboards がデータ取得に使うモジュールの名前です。このエラーは、バックエンドの OpenSearch で発生したクエリの失敗を、**ユーザー向けにわかりやすく包んで表示したもの**です。

つまり、Dashboards が OpenSearch に検索クエリを送り、1 つ以上のシャードでそのクエリの実行に失敗したことを意味します。これまでの記事で取り上げた `"all shards failed"` や `"search_phase_execution_exception"` エラーを UI 側で表示したものにあたります。

本当のエラーは、各シャードに付いている `reason` に書かれています。ここでよく見かける reason には次のものがあります。

- **`illegal_argument_exception`:** 最もよくある原因です。ビジュアライゼーションが `.keyword` フィールドではなく `text` フィールドで集計しようとしています。
- **`circuit_breaking_exception`:** クエリ (多くの場合は複雑な集計) が大きすぎて、メモリを使いすぎる見込みになったため、サーキットブレーカーが実行を止めました。
- **`search_phase_execution_exception`:** 汎用的なエラーです。本当の根本原因を知るには OpenSearch のログを確認する必要があります。
- **`parsing_exception`:** Dashboards が生成したクエリが不正です。保存したクエリやフィルターが壊れていると発生することがあります。

## ベストプラクティス

1. **シャードのエラーを確認する:** ポップアップを閉じて済ませず、失敗したシャードの reason を読みます。
2. **マッピングを修正する (`illegal_argument_exception` の場合):** エラーが `text` フィールドでの集計に言及している場合は、ビジュアライゼーション (「Visualize」ライブラリ内) または保存済み検索 (「Discover」内) を編集し、そのフィールドの `.keyword` 版を使うように変更する必要があります。
3. **ビジュアライゼーションを最適化する (`circuit_breaking_exception` の場合):** ダッシュボードの処理量が多すぎます。
    - ダッシュボードにフィルターをさらに追加して、クエリ対象のデータ量を減らします。
    - ビジュアライゼーション内の `terms` 集計の `size` を小さくします。
    - クエリの時間範囲を短くします。
4. **Dev Tools を使う:** 失敗したクエリをコピーし (多くの場合、ビジュアライゼーションの「Inspect」メニューから取得できます)、**Dev Tools** で直接実行します。詳細な JSON エラーレスポンスの全体が返るので、「Courier fetch」の要約よりもはるかに原因を追いやすくなります。

## ほかにできること

特定のビジュアライゼーションが失敗する理由がわからない場合は、OpenSearch コミュニティに相談できます。ビジュアライゼーションの設定画面のスクリーンショットとエラーメッセージを投稿してください。直接サポートを受けたい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせることもできます。
