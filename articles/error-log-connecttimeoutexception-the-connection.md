---
title: "[翻訳] エラーログ: ConnectTimeoutException (確立されなかった接続)"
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

https://opensearch.org/blog/error-logs/error-log-connecttimeoutexception-the-connection-that-never-was/

**エラーログ:** このエラーは、`SocketTimeoutException` と同じく OpenSearch のログには**出力されません**。接続が確立される*前*の段階で、**クライアントアプリケーションのログ**に出力されます。

```
java.net.ConnectException: Connection timed out
```

クライアントによっては次のように出力されます。

```
org.opensearch.client.transport.ConnectTimeoutException:
  Connect timeout retrieving node versions
```

## なぜ発生するのか

これは低レベルの**ネットワーク接続の失敗**です。`SocketTimeoutException` (シリーズ第 32 回) とは*別物*です。`SocketTimeoutException` は接続が確立された*後*、データを待っている間に発生します。

`ConnectTimeoutException` は、クライアントが OpenSearch ノードの IP アドレスとポート (例: `10.1.2.3:9200`) に対して新しいネットワーク接続 (ソケット) を開こうとしたものの、許容されたタイムアウト時間 (多くの場合は数秒) 以内に**応答すら得られなかった**ことを意味します。

主な原因は次のとおりです。

1. **ファイアウォール / セキュリティグループ:** 最も多い原因です。クライアント側、サーバー側、またはネットワーク経路上のファイアウォールが接続パケットを**破棄**しています。クライアントは「応答してください」という意味のパケット (`SYN` パケット) を送りますが、返事が来ないためタイムアウトします。
2. **OpenSearch が停止している:** 対象ノードの OpenSearch プロセスが動いておらず、ポート 9200 で listen しているものがありません。
3. **IP アドレスまたはポートが違う:** クライアントに設定されている OpenSearch クラスタの IP アドレスまたはポートが誤っています。
4. **ネットワークのルーティングの問題:** サブネットのルートの誤りなどネットワーク設定の不備により、クライアントのパケットがサーバーまで届いていません。

**注意:** このエラーは「Connection Refused」エラーとは異なります。「Connection Refused」は*能動的な*拒否です。サーバーの OS までは到達*できて*いますが、ポートが閉じています。「Connection Timed Out」は*受動的な*失敗で、送ったパケットが応答のない場所に消えています。

## ベストプラクティス

1. **`telnet` または `nc` で確認する:** クライアントが動いているのと*まったく同じマシン*から、低レベルのツールで接続を確認します。

    ```bash
    # ポート 9200 への接続を試す
    telnet 10.1.2.3 9200
    ```

2. この `telnet` コマンドが応答しないまま止まり、最終的に「Connection timed out」と表示された場合は、ネットワークかファイアウォールの問題と判断できます。
3. **すべてのファイアウォールを確認する:**
    - **サーバーのファイアウォール:** OpenSearch ノードの `iptables` または `firewalld` を確認します。
    - **クラウドのセキュリティグループ:** OpenSearch ノードのセキュリティグループ (AWS、Azure、GCP など) のインバウンドルールを確認します。クライアントの IP アドレスからポート 9200 への通信を許可しているでしょうか。
    - **クライアントのファイアウォール:** クライアントマシンの*アウトバウンド*ルールを確認します。
4. **`opensearch.hosts` の設定を確認する:** クライアントの設定に書かれた IP アドレスとポートを再確認します。

## ほかにできること

ネットワークのデバッグは手間がかかります。`telnet` で接続できない場合は、ネットワークチームやクラウドエンジニアリングチームに相談してください。`telnet` の失敗結果を見せ、クライアントからサーバーまでの経路を調べてもらいます。一般的な質問は [OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
