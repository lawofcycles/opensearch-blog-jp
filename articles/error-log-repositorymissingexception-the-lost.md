---
title: "[翻訳] エラーログ: RepositoryMissingException (見つからないスナップショットの保存先)"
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

https://opensearch.org/blog/error-logs/error-log-repositorymissingexception-the-lost-snapshot-location/

**エラーログ:** スナップショットの取得、スナップショットからのリストア、スナップショットの一覧表示を行う際に、OpenSearch が認識していないリポジトリを指定すると、次のエラーが返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "repository_missing_exception",
        "reason": "[my_s3_backup_repo] missing" // <-- リポジトリ名
      }
    ],
    "type": "repository_missing_exception",
    "reason": "[my_s3_backup_repo] missing"
  },
  "status": 404
}
```

## なぜ発生するのか

スナップショットリポジトリが見つからないことを示す、単純な「Not Found」エラーです。データを保存 (スナップショット) したり読み込み (リストア) したりする前に、**リポジトリを登録**しておく必要があります。リポジトリの登録は最初に 1 回だけ行う設定で、スナップショットのデータを*どこに*保存するか (例: S3 バケット、Azure Blob Storage のコンテナ、共有ファイルシステムのパス) を OpenSearch に伝えます。

このエラーは、リポジトリを*使おう*としたものの (例: `PUT /_snapshot/my_s3_backup_repo/snapshot_1`)、その名前のリポジトリが OpenSearch に登録されていないことを示しています。

主な原因は次のとおりです。

1. **単純なタイプミス:** リポジトリ名のスペルを間違えています。
2. **リポジトリを登録していない:** 先にリポジトリを作成する手順を飛ばして、スナップショットを取得しようとしています。
3. **クラスタの再起動 (一部のリポジトリタイプ):** 共有ファイルシステム (`type: fs`) のリポジトリを使う場合は、*すべての*クラスタマネージャーノードとデータノードの `opensearch.yml` に登録する必要があります。API 経由 (「transient」な設定) でしか登録していない場合、クラスタ全体を再起動するとリポジトリの登録が消えることがあります (注: S3 や Azure のリポジトリは「persistent」で、再起動後も残ります)。

## ベストプラクティス

1. **リポジトリの一覧を確認する:** まず、OpenSearch が実際に認識しているリポジトリを確認します。

   ```
   GET /_snapshot/_all?v
   ```

2. 特定のリポジトリだけを取得することもできます (存在しなければ 404 が返ります)。

   ```
   GET /_snapshot/my_s3_backup_repo
   ```

3. **リポジトリを登録する:** 登録はリポジトリごとに 1 回だけ行います。以下は S3 バケットの例です。

   - **ステップ 1:** プラグインをインストールします。`sudo bin/opensearch-plugin install repository-s3` を実行し、ノードを再起動します。
   - **ステップ 2:** S3 の認証情報を keystore に追加します。

     ```bash
     bin/opensearch-keystore add s3.client.default.access_key
     bin/opensearch-keystore add s3.client.default.secret_key
     ```

   - **ステップ 3:** API でリポジトリを登録します。

     ```
     PUT /_snapshot/my_s3_backup_repo
     {
       "type": "s3",
       "settings": {
         "bucket": "my-opensearch-snapshot-bucket-name",
         "region": "us-east-1"
       }
     }
     ```

4. **登録を検証する:** 登録後に `POST /_snapshot/my_s3_backup_repo/_verify` を実行し、OpenSearch がリポジトリに接続して書き込めることを確認します。

## ほかにできること

スナップショットリポジトリの権限 (S3 の IAM ロールやファイルシステムの権限など) で困っていませんか。ここが最もつまずきやすいポイントです。使っているリポジトリタイプ (`repository-s3`、`repository-azure` など) の公式ドキュメントを確認するか、OpenSearch コミュニティに質問してください。サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
