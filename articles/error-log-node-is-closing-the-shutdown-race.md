---
title: "[翻訳] エラーログ: node is closing (シャットダウン時の競合状態)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-node-is-closing-the-shutdown-race-condition/

**エラーログ:** このエラーは、Logstash などの*クライアント*アプリケーションのログや、bulk レスポンス内の失敗として現れます。多くの場合、別の例外に包まれた形で出力されます。

```text
[WARN ][o.o.a.b.TransportBulkAction] [your-node-name]
  [index-name][0] failed to execute bulk item (index) ...
org.opensearch.transport.NodeClosingException: node is closing
```

JSON レスポンスの root cause として現れることもあります。

```json
"root_cause": [
  {
    "type": "illegal_state_exception",
    "reason": "node is closing"
  }
]
```

## なぜ発生するのか

これは**競合状態 (race condition)** です。通常は深刻なバグではなく、クライアントの障害耐性を高める必要があることを示しています。

このエラーは次の流れで発生します。

1. OpenSearch ノードがグレースフルシャットダウンを開始します (ローリングリスタートの実施中や、クラウドのオートスケーリングによるインスタンスの終了時など)。
2. ノードの内部状態が「closing」になります。
3. ノードがシャットダウンを開始した*後*に、クライアント (またはロードバランサー) がその*特定の*ノードへ*新しい*リクエスト (検索や bulk の項目など) を送ります。
4. 「closing」状態のノードは、新しいリクエストを `NodeClosingException` または `IllegalStateException: node is closing` ですぐに拒否します。

ローリングリスタートやノードのシャットダウンの最中であれば、これは**正常な動作**です。

## ベストプラクティス

1. **クライアント側でリトライを実装する:** 最も重要な対策です。クライアントアプリケーション (Logstash、Filebeat、独自のコード) は、このエラーを捕捉してリクエストをリトライするよう**必ず**設定してください。指数バックオフ付きの適切なリトライポリシーがあれば、リクエストはクラスタ内の正常な別のノードに送り直されます。
2. **ロードバランサーを適切に設定する:** ロードバランサー (AWS ALB/NLB、Nginx など) 経由で接続している場合は、ヘルスチェックが正しく設定されていることを確認してください。「closing」状態のノードはヘルスチェックに失敗し、ロードバランサーはそのノードへの新しいトラフィックの送信を止めるべきです。これでこのエラーを最小限に抑えられます。
3. **シャットダウン前にノードからシャードを退避させる:** 計画メンテナンスでは、クラスタのアロケーション除外設定を使ってノードを「ドレイン」できます。この設定により、ノードをシャットダウンする*前*に、OpenSearch がそのノード上のすべてのシャードを別のノードへ移動します。その結果、ノードがトラフィックを受けなくなるまでの時間を確保できます。

    ```json
    PUT _cluster/settings
    {
      "transient": {
        "cluster.routing.allocation.exclude._ip": "10.0.0.123"
      }
    }
    ```

## ほかにできること

再起動を*していない*ときにこのエラーが出る場合は、ノードが不安定で不規則にシャットダウンしている可能性があります。その場合は `opensearch.log` で `OutOfMemoryError` などの致命的なエラーを確認してください。障害に強いクライアントの作り方については、コミュニティに相談するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
