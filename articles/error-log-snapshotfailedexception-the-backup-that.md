---
title: "[翻訳] エラーログ: SnapshotFailedException (失敗したバックアップ)"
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

https://opensearch.org/blog/error-logs/error-log-snapshotfailedexception-the-backup-that-broke/

**エラーログ:** スナップショットを取得しようとしたところ失敗しました。ステータスを確認すると、次のエラーが返されるか、OpenSearch のログに同様のエラーが出力されています。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "snapshot_failed_exception",
        "reason": "[my_s3_repo:my_snapshot_01] snapshot failed"
      }
    ],
    "type": "snapshot_failed_exception",
    "reason": "[my_s3_repo:my_snapshot_01] snapshot failed",
    "caused_by": {
      "type": "repository_exception",
      "reason": "[my_s3_repo] could not write file [snapshot-my_snapshot_01.dat]"
      // "caused_by" will have the specific reason, e.g., "Access Denied"
    }
  },
  "status": 500
}
```

## なぜ発生するのか

スナップショットの処理が*開始*されたものの、*完了*できなかったことを示す汎用的なエラーです。リポジトリの場所がそもそも見つからない `RepositoryMissingException` とは異なります。このエラーが出ている場合、OpenSearch はリポジトリと*通信*できていますが、データの転送中に何らかの問題が起きています。

*本当の*原因は、必ず `caused_by` または `reason` の文字列に書かれています。主な原因は次のとおりです。

1. **権限がない (最も多い原因):** OpenSearch のノードはリポジトリを*登録*する権限 (例: S3 の `ListBucket`) は持っているものの、データを*書き込む*権限 (例: S3 の `PutObject`) を持っていません。IAM ロールでよくある問題です。
2. **ノードがオフラインになった:** スナップショット対象のインデックスのプライマリシャードを持つデータノードが、スナップショットの*処理中*にオフラインになりました。クラスタマネージャーノードは存在しないノードからデータをコピーできないため、スナップショットを失敗させます。
3. **シャードの読み取りに失敗した:** スナップショット対象のシャードが破損しているか、読み取れない状態です。
4. **リポジトリが read-only になっている:** リポジトリ自体 (例: 共有ファイルシステム) が read-only でマウントされています。
5. **ディスク容量が不足している (`fs` タイプの場合):** 共有ファイルシステムのリポジトリの空き容量がなくなっています。

## ベストプラクティス

1. **`caused_by` を確認する:** 最も重要な手順です。「Access Denied」「403 Forbidden」などと書かれていれば、原因はクラウド側の権限 (例: S3 の IAM ロール、Azure の権限) で間違いありません。
2. **リポジトリの権限を確認する:** S3 の場合は、バケットとその中のすべてのオブジェクトに対して、ロールに `s3:GetObject`、`s3:PutObject`、`s3:DeleteObject`、`s3:ListBucket` が付与されていることを確認します。
3. **ノードのログを確認する:** 失敗時の完全なスタックトレースは `opensearch.log` に出力されます。多くの場合、スナップショットを調整している**クラスタマネージャーノード**か、シャードを送信できなかったデータノードのログにあります。
4. **クラスタのヘルスを確認する:** クラスタが `red` または `yellow` の状態でスナップショットを実行してはいけません。スナップショットでバックアップできるのは*アクティブな*シャードだけです。先に `GET /_cluster/health` を実行してください。
5. **`POST /_snapshot/my_repo/_verify` を試す:** このコマンドは、すべてのノードがリポジトリに書き込めるかを簡易的に確認します。これが失敗する場合は、権限かネットワークの問題です。

## ほかにできること

スナップショットの失敗は、多くの場合、わかりにくいクラウドの権限設定に関係しています。IAM ポリシーやファイルシステムのマウントで行き詰まった場合は、OpenSearch コミュニティがデバッグを手伝います。サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
