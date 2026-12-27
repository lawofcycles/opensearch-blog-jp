---
title: "[翻訳] エラーログ: HTTP 429 Too many requests / EsRejectedExecutionException"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-http-429-too-many-requests-and-esrejectedexecutionexception-overloaded-cluster/

**エラーログ:** クライアントアプリケーションが短時間に大量のリクエストを送ると、HTTP 429 ステータスコードが返されます。

```
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
```

OpenSearch のログには、これに対応するサーバー側のエラーが出力されます。

```
[WARN ][o.o.c.c.EsRejectedExecutionException] [your-node-name] 
  rejected execution of [...] on EsThreadPoolExecutor[name=your-cluster/write, queue capacity = 200, 
  org.opensearch.common.util.concurrent.OpenSearchThreadPoolExecutor@...].
  Processor will be throttled.
```

## なぜ発生するのか

OpenSearch が HTTP 429 (Too Many Requests) を返すのは、クラスタの負荷が高すぎるためです。クラスタが完全に応答しなくなる事態を防ぐため、OpenSearch は新しいリクエストを意図的に拒否しています。

OpenSearch のログに出力される `EsRejectedExecutionException` は、あるノードの特定の**スレッドプール**のキューが満杯になったことを示します。OpenSearch は操作の種類ごとに別々のスレッドプール (`write`、`search`、`bulk` など) を使います。

- **`[write]` スレッドプール:** インデックス作成リクエストや bulk リクエストが多すぎます。
- **`[search]` スレッドプール:** 検索クエリが多すぎます。
- ほかのスレッドプール (`get`、`refresh` など) でも拒否は起こりますが、頻度は高くありません。

キューが満杯になると、OpenSearch はその種類のリクエストをそれ以上処理できないため、新しく届いたリクエストを拒否します。これはクラスタを守るための重要な仕組みです。

## ベストプラクティス

1. **クライアント側でバックオフとリトライを実装する:** クライアント側で取れる対策の中で最も重要です。429 を受け取ったら、少し待ってからリクエストをリトライします。クラスタにさらに負荷をかけないよう、**指数バックオフ** (1 秒待ち、次は 2 秒、その次は 4 秒、と待ち時間を延ばす方法) を使います。
2. **データ投入の速度を落とす:** `write` で拒否が発生している場合は、アプリケーションがインデックス作成リクエストを送る頻度を下げます。大きな bulk リクエストを小さく分割することも検討してください。
3. **クエリを最適化する:** `search` での拒否が頻繁に起きる場合は、検索クエリを見直してリソース消費を減らします。負荷の大きい集計やスクリプトがないか確認してください。
4. **クラスタの処理能力を増やす:**
   - データノードを追加して負荷を分散します。
   - 既存のノードの CPU やメモリを増やすか、より高速なストレージに変えてスケールアップします。
   - 特定のロール専用のノードを用意することも検討します (データノードと ingest ノードを分けるなど)。
5. **スレッドプールを監視する:** `GET _cat/thread_pool?v` を実行すると、すべてのスレッドプールのキューサイズと拒否されたタスク数を確認できます。どこがボトルネックになっているのかを正確に特定するのに役立ちます。

## ほかにできること

`429` エラーに対処するには、アプリケーションがかける負荷とクラスタの処理能力をよく把握しておく必要があります。OpenSearch コミュニティでは、スケーリングや最適化の方法について情報を共有しています。クラスタのサイジングやパフォーマンスチューニングについて詳しく相談したい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
