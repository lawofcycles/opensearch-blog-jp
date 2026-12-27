---
title: "[翻訳] エラーログ: SocketTimeoutException: Read timed out (応答を得られないクライアント)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "network", "jvm", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-sockettimeoutexception-read-timed-out-the-unresponsive-client/

**エラーログ:** このエラーは OpenSearch のログには**出力されません**。出力されるのは**クライアントアプリケーションのログ** (Java、Python、Go のアプリケーションや Logstash など) だけです。

```
java.net.SocketTimeoutException: Read timed out
```

クライアントライブラリによっては次のように出力されます。

```
ConnectionTimeout: ReadTimeoutError(HTTPConnectionPool(...):
  Read timed out. (read timeout=10))
```

## なぜ発生するのか

これは**クライアント側のネットワークエラー**で、OpenSearch のエラーでは*ありません*。アプリケーションが OpenSearch にリクエストを送って応答を待っていたものの、応答を 1 つも受け取る*前に*ネットワーク接続がタイムアウトしたことを意味します。

`timed_out: true` のエラー (シリーズ第 16 回) とは別物です。`timed_out: true` は OpenSearch が*正常に*返した応答で、*クエリ*が途中で処理を打ち切ったことを伝えています。一方、`SocketTimeoutException` は*ネットワーク接続そのもの*が待ちきれずに切れたことを示します。

主な原因は次のとおりです。

1. **非常に時間のかかるクエリ:** 実行に長い時間 (例: 60 秒以上) がかかるクエリを送ったのに、クライアントのネットワークタイムアウトが 10 秒や 30 秒に設定されています。サーバーが処理を終える前に、クライアントが待つのをやめてしまいます。
2. **長いガベージコレクション (GC) の停止:** リクエストを処理している OpenSearch ノードが、JVM の長い「Stop-the-World」ガベージコレクションによって 10〜30 秒以上停止しています。停止中のノードは「処理中です」という応答すら返せないため、クライアントのソケットはそのままタイムアウトします。
3. **ネットワーク機器:** クライアントと OpenSearch の間にあるファイアウォール、ロードバランサーなどのネットワーク機器が独自のアイドルタイムアウト (例: 30 秒) を持っていて、接続を切断しています。
4. **ノードのクラッシュ:** OpenSearch ノードがリクエストを受け取った*後*、応答を返す*前*にクラッシュしています (例: `OutOfMemoryError`)。

## ベストプラクティス

1. **OpenSearch のログで GC を確認する:** 最初に疑うべき原因です。クライアントがタイムアウトした*時刻と同じ時刻*の、各ノードの `opensearch.log` と `gc.log` を確認します。長い GC の停止に関するメッセージ (「gc」「pause」「duration」など) を探してください。数秒続く停止が見つかった場合は、JVM ヒープのチューニングが必要です。
2. **クライアントのタイムアウトを延ばす (慎重に):** クライアントのソケットタイムアウトを延ばすこともできます (例: 10 秒から 60 秒へ)。ただしこれは一時的な対処です。遅いノードをアプリケーションが長く待つようになるだけです。
3. **クエリを最適化する:** クエリが単に遅いだけなら最適化します (シリーズ第 16 回を参照してください)。Profile API を使ってボトルネックを特定します。
4. **ロードバランサーのタイムアウトを確認する:** ロードバランサー (AWS ELB/ALB など) を使っている場合は、その「idle timeout (アイドルタイムアウト)」の設定を確認し、*想定される*最も長いクエリの実行時間より長くなっていることを確かめます。

## ほかにできること

長い GC の停止が疑われるものの `gc.log` の読み方がわからない場合は、OpenSearch コミュニティが分析を手伝います。JVM チューニングを詳しく相談したい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
