---
title: "[翻訳] エラーログ: max file descriptors [X] is too low"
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

https://opensearch.org/blog/error-logs/error-log-max-file-descriptors-x-is-too-low/

**エラーログ:** OpenSearch ノードの起動を妨げる重要な **bootstrap check** のエラーです。`opensearch.log` に出力されます。

```
[ERROR][o.o.b.BootstrapChecks] [your-node-name]
  max file descriptors [4096] for opensearch process is too low,
  increase to at least [65535]
```

## なぜ発生するのか

これは安全のためのチェックです。OpenSearch (と、その土台である Lucene エンジン) は、多数のファイルを同時に開く必要があります。インデックス、シャード、シャード内のセグメントは、どれもファイルの集まりです。さらにクラスタは多数のネットワーク接続を開いたまま保持しており、OS はこれらの接続もファイルとして扱います。

OS には、ユーザーが開ける「ファイルディスクリプタ」(開いているファイル) の数にプロセス単位の上限があります。多くの Linux システムでは、この上限のデフォルト値がかなり小さく設定されています (例: 1024 や 4096)。

このエラーは、OpenSearch が OS の上限を確認し、その値が**本番環境で使うには小さすぎる**と判断したことを意味します。このまま起動すると、すぐにファイルディスクリプタを使い切ってクラッシュします。

## ベストプラクティス

本番クラスタでは必ず対処してください。方法は OpenSearch の実行方法によって異なります。

1. **`systemd` の場合 (RPM/Deb でインストールした場合):** 現在はこちらが推奨される方法です。
    - override ファイルを作成します。`sudo systemctl edit opensearch`
    - ファイルに次の行を追加して保存します。

        ```ini
        [Service]
        LimitNOFILE=65536
        ```

    - `systemd` デーモンをリロードし、OpenSearch を再起動します。

        ```bash
        sudo systemctl daemon-reload
        sudo systemctl restart opensearch
        ```

2. **`limits.conf` の場合 (tarball でインストールした場合):**
    - root で `/etc/security/limits.conf` を編集します。
    - 次の行を追加します (`opensearch` の部分は、OpenSearch を実行するユーザー名に置き換えてください)。

        ```
        opensearch  -  nofile  65536
        ```

    - 設定を反映するには、プロセスを起動する前に `opensearch` ユーザーで**一度ログアウトしてから再ログインする必要があります**。

## ほかにできること

`ulimit` の設定や、使っている OS でどの方法を選べばよいか迷う場合もあるでしょう。この設定は本番環境を構築するうえで欠かせない部分です。OpenSearch ドキュメントの「Bootstrap Checks」を確認するか、コミュニティに質問してください。直接サポートを受けたい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
