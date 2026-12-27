---
title: "[翻訳] エラーログ: memory locking requested but memory is not locked"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "linux", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-memory-locking-requested-but-memory-is-not-locked/

**エラーログ:** ノードの起動時に `opensearch.log` に出力される重要なエラーです。このエラーが出るとノードは起動しません。

```
[ERROR][o.o.b.BootstrapChecks] [your-node-name]
  memory locking requested for OpenSearch process but memory is not locked.
  This can result in part of the JVM heap being swapped out.
  Increase RLIMIT_MEMLOCK (ulimit -l).
```

## なぜ発生するのか

このエラーは、あなた (または管理者) が `opensearch.yml` 設定ファイルで `bootstrap.memory_lock: true` を設定しているときに発生します。

この設定は本番環境で**強く推奨**されるものです。OpenSearch はこの設定を受けて、JVM ヒープを物理メモリ上に「ロック」するよう OS に要求します。ロックされたヒープは、はるかに低速なディスクへ「スワップ」されることがありません。JVM ヒープがスワップされると、ガベージコレクションの停止時間が極端に長くなり、クラスタが著しく不安定になります。

このエラーは「メモリのロックを*要求された*が、OS に*拒否された*」という意味です。

OS が要求を拒否するのは、`opensearch` ユーザーにメモリをロックするための権限 (`ulimit -l unlimited`) がないためです。

## ベストプラクティス

OpenSearch を実行するユーザーに `memlock` の権限を付与する必要があります。方法は OpenSearch のインストール方法によって異なります。

1. **`systemd` の場合 (RPM/Deb でインストールした場合):**
    - override ファイルを作成します。`sudo systemctl edit opensearch`
    - ファイルに次の行を追加します。

        ```ini
        [Service]
        LimitMEMLOCK=infinity
        ```

    - ファイルを保存し、次のコマンドを実行します。

        ```bash
        sudo systemctl daemon-reload
        sudo systemctl restart opensearch
        ```

2. **tarball でインストールした場合 (または `systemd` 以外の init を使う場合):**
    - `/etc/security/limits.conf` を編集します。
    - 次の行を追加します (OpenSearch を実行するユーザーが `opensearch` 以外の場合は、そのユーザー名に置き換えてください)。

        ```
        opensearch  -  memlock  unlimited
        ```

    - ファイルを保存します。設定を反映するには、プロセスを再起動する前に `opensearch` ユーザーで**一度ログアウトしてから再ログインする必要があります**。

## 修正の確認

再起動後に次のコマンドを実行します。`true` が返れば対処は完了です。

```
GET _nodes?filter_path=nodes.*.process.mlockall
```

## ほかにできること

`ulimit` の設定や、使っている OS でどの方法を選べばよいか迷う場合もあるでしょう。これはセットアップでつまずきやすい点です。OpenSearch コミュニティに質問するか、本番環境の構築について [OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
