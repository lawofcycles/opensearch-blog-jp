---
title: "[翻訳] エラーログ: ConcurrentSnapshotExecutionException (スナップショットの衝突)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting", "snapshot"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-blog-concurrentsnapshotexecutionexception-the-snapshot-collision/

**エラーログ:** 新しいスナップショットを開始しようとすると、リクエストがすぐにこのエラーで拒否されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "concurrent_snapshot_execution_exception",
        "reason": "[my_s3_repo:my_snapshot_02] cannot execute snapshot while another snapshot is in progress [my_snapshot_01]"
      }
    ],
    "type": "concurrent_snapshot_execution_exception",
    "reason": "[my_s3_repo:my_snapshot_02] cannot execute snapshot while another snapshot is in progress [my_snapshot_01]"
  },
  "status": 503
}
```

## なぜ発生するのか

これは単純なスケジュールの競合です。OpenSearch には、**スナップショット操作は 1 つのリポジトリにつき同時に 1 つしか実行できない**という厳格なルールがあります。

このエラーは、`my_snapshot_02` を開始するリクエストを送ったものの、同じ `my_s3_repo` リポジトリで `my_snapshot_01` がすでに実行中だったことを表しています。OpenSearch はリポジトリとスナップショットの整合性を守るため、新しいリクエストを拒否します。

自動のスナップショットポリシー (例: 1 時間ごとに実行する cron ジョブ) を設定していて、前回のスナップショットの完了に 1 時間*以上*かかっている場合 (例: テラバイト単位のデータをバックアップしている場合) に、このエラーはよく発生します。前のジョブが終わる前に、新しいスナップショットのジョブが開始しようとするためです。

## ベストプラクティス

1. **実行中のスナップショットを確認する:** 新しいスナップショットを開始する前に、実行中のスナップショットがないかを*必ず*確認します。

   ```bash
   GET /_snapshot/my_s3_repo/_current
   ```

   このリクエストは、空のリスト `[]` か、実行中のスナップショットの詳細を返します。

2. **スナップショットの進行状況を監視する:** 以下のリクエストで、すべてのスナップショット (実行中、失敗、成功) の状態を確認できます。

   ```bash
   GET /_snapshot/my_s3_repo/_all
   ```

3. **`cron` やスケジュールを見直す:** このエラーが定期的に発生する場合は、スナップショットのスケジュールを確認します。スナップショットに 2 時間かかるなら、1 時間ごとに実行するスケジュールは組めません。間隔を空けてください。

4. **スナップショットライフサイクル管理 (SLM) を使う:** 壊れやすい cron ジョブの代わりに、OpenSearch に組み込まれている SLM 機能を使います。SLM はクラスタの状態を把握したうえでスケジュールと保持期間を自動で管理するポリシーエンジンで、まさにこのような衝突を防ぐように設計されています。設定は OpenSearch Dashboards から直接行えます。

## ほかにできること

スナップショットが何日も `IN_PROGRESS` 状態のまま止まっていませんか。この状態もこのエラーの原因になります。止まったスナップショットを手動で削除する必要があるかもしれませんが、この操作にはリスクがあります。削除する前に、OpenSearch コミュニティに相談するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
