---
title: "[翻訳] エラーログ: failed to obtain node lock / Node is already locked"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "linux", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-failed-to-obtain-node-lock-node-is-already-locked/

**エラーログ:** 起動時に発生する致命的なエラーです。OpenSearch ノードが起動に失敗し、`opensearch.log` に次のように出力されます。

```
[ERROR][o.o.n.Node] [your-node-name]
  failed to obtain node lock, is another node running on the same data path?
java.lang.IllegalStateException:
  failed to obtain node lock on [/var/lib/opensearch/nodes/0]...
```

または次のように出力されます。

```
[ERROR][o.o.b.Bootstrap] [your-node-name]
  Exception
java.lang.IllegalStateException: Node is already locked...
```

## なぜ発生するのか

**OS レベルのファイルロックの競合**です。2 つの OpenSearch プロセスが誤って同時に起動し、*同じデータファイル*に書き込もうとすると、データが深刻に破損します。これを防ぐため、*先に*起動したプロセスが `data.path` ディレクトリに排他的な「ノードロック」(`write.lock` ファイル) を取得します。

このエラーは、ノードが起動しようとしたときに、`write.lock` ファイルが別のプロセスに**すでに取得されていた**ことを意味します。

主な原因は次のとおりです。

1. **別のノードが*実際に*起動している:** 最もわかりやすい原因です。同じサーバー上で、同じ `data.path` を指定した *2 つ目*の OpenSearch プロセスを誤って起動しようとしています。`ps aux | grep opensearch` を実行して、ほかに起動中の OpenSearch プロセスがないか確認します。
2. **古いロックファイルが残っている:** OpenSearch プロセスが (`kill -9` などで) *正常に終了せず*、ロックを解放できませんでした。新しいプロセスは起動時に古いロックファイルを見つけ、別のノードがまだ動いていると (誤って) 判断します。
3. **権限の問題:** `opensearch` ユーザーが `data.path` ディレクトリに対する読み取り・書き込み・実行の権限を正しく持っていないため、ロックファイルを作成または確認できません。
4. **ネットワークファイルシステム (NFS):** `data.path` に NFS マウントを (誤って) 使っています。NFS 上のファイルロックは信頼性が低いことで知られており、このエラーの原因になることがあります。**OpenSearch のデータパスを NFS 上に置かないでください。**

## ベストプラクティス

1. **ほかのプロセスを確認する:** まず `ps -ef | grep java | grep opensearch` を実行します。OpenSearch プロセスが 2 つ見つかったら、片方を停止します。
2. **ファイルの権限を確認する:** データディレクトリ全体の*所有者*が `opensearch` ユーザーになっていることを確認します。`sudo chown -R opensearch:opensearch /var/lib/opensearch` を実行します。
3. **古いロックを削除する (*確実な*場合のみ):** ほかに OpenSearch プロセスが動いていないことを **100% 確認できた**場合は、古いロックを手動で削除できます。
    - データパス (例: `/var/lib/opensearch/nodes/0`) に移動します。
    - `write.lock` ファイルを削除します。
    - ノードをもう一度起動します。
4. **ローカルディスクを使う:** `data.path` には必ず高速なローカルディスク (SSD、NVMe など) を使います。

## ほかにできること

ロックを削除してもノードが起動しない場合は、ファイルシステムや権限に別の問題がある可能性があります。OpenSearch コミュニティフォーラムでトラブルシューティングの相談ができます。直接サポートを受けたい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
