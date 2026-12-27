---
title: "[翻訳] エラーログ: Connection refused (鍵のかかったドア)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "network", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-connection-refused-the-locked-door/

**エラーログ:** このエラーは、よく似た「Connection timed out」と同じく、OpenSearch のログには**出力されません**。**クライアントアプリケーション**が即座に受け取る、低レベルのネットワークエラーです。

```
# curl の場合

curl: (7) Failed to connect to 127.0.0.1 port 9200: Connection refused
```

Java アプリケーションのログでは次のように出力されます。

```
java.net.ConnectException: Connection refused
```

## なぜ発生するのか

原因のはっきりしたネットワークエラーです。サーバーの OS が接続を**能動的に拒否**しています。

ファイアウォールの問題では**ありません**。ファイアウォールはパケットを*破棄*するので、その場合は「Connection timed out」(シリーズ第 36 回) になります。「Connection refused」は、クライアントのリクエストがサーバーまでは*届いた*ものの、そのポート (例: 9200) で **listen しているプロセスがなかった**ため、OS が「誰もいない」という拒否応答をすぐに返したことを意味します。

主な原因は次のとおりです。

1. **OpenSearch が起動していない:** 最も多い原因です。そのノードの OpenSearch プロセスが停止している、クラッシュした、または起動に失敗しています。
2. **ポートが違う:** クライアントはポート `9200` に接続する設定になっているのに、OpenSearch ノードは (`opensearch.yml` で) 9201 など別のポートで listen するように設定されています。
3. **ホスト / IP が違う:** クライアントが*別のサーバー*に接続しています。たとえば、OpenSearch ノードの `10.1.2.4` ではなく、Web サーバーの `10.1.2.3` に接続しているケースです。
4. **`network.host` の設定が誤っている:** `opensearch.yml` で `network.host` が `localhost` (または `127.0.0.1`) に設定されています。この設定では、OpenSearch はそのマシン自身からの接続*だけ*を受け付けます。クライアントが*別の*サーバーから接続しようとすると、OS が接続を拒否します。

## ベストプラクティス

1. **プロセスが起動しているか確認する:** OpenSearch サーバーにログインし、次のコマンドを実行します。

    ```bash
    ps -ef | grep java | grep opensearch
    ```

2. プロセスが見つからなければ、OpenSearch は停止しています。`opensearch.log` を確認して、起動に失敗した理由を調べます。
3. **listen しているポートを確認する:** サーバー上で `netstat` を実行し、そのポートで*実際に* listen しているものを確認します。

    ```bash
    sudo netstat -tulpn | grep 9200
    ```

4. Java プロセスが表示されれば、OpenSearch は起動しています。*何も*表示されなければ、起動していないか、別のポートで動いています。
5. **`opensearch.yml` を確認する:** `opensearch.yml` を開き、次の 2 つの設定を確認します。
    - **`http.port`:** `9200` になっているか、それとも別の値か。
    - **`network.host`:** 本番クラスタでは、クライアントから到達できる IP アドレス (例: `_site_`、`_local_`、`0.0.0.0`) を**必ず**設定します。localhost になっていれば、それが原因です。

## ほかにできること

このエラーの原因は、ほとんどの場合、設定の食い違いかプロセスのクラッシュです。サーバー上で `ps`、`netstat`、`opensearch.yml` を確認すれば、たいていは根本原因を特定できます。サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
