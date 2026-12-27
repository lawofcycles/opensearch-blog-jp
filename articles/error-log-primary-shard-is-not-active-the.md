---
title: "[翻訳] エラーログ: primary shard is not active (インデックス作成のブロック)"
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

https://opensearch.org/blog/error-logs/error-log-primary-shard-is-not-active-the-indexing-block/

**エラーログ:** ドキュメントをインデックスしようとして (`POST` または `PUT` リクエスト)、次の 503 Service Unavailable エラーが返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "no_shard_available_action_exception",
        "reason": null,
        "index_uuid": "...",
        "shard": "0",
        "index": "my-new-index"
      }
    ],
    "type": "unavailable_shards_exception",
    "reason": "[my-new-index][0] primary shard is not active, wait operation timed out",
    "index_uuid": "...",
    "shard": "0",
    "index": "my-new-index"
  },
  "status": 503
}
```

## なぜ発生するのか

OpenSearch は、書き込みリクエストを受け付ける前に、そのドキュメントの書き込み先となる**プライマリシャード**がアクティブで利用可能な状態であることを求めます。このエラーは、OpenSearch がドキュメントのルーティング先を決めようとしたときに、書き込み先のプライマリシャードが利用できなかったことを表しています。

よくある原因は次のとおりです。

1. **クラスタが `red` になっている (最も多い原因):** クラスタに未割り当ての*プライマリ*シャードがあります。そのデータのプライマリコピーをどのノードも保持していないため、そのシャードへの書き込みはすべてブロックされます。クラスタのステータスが `red` になっているのはこのためです。
2. **一時的な状態:** このエラーは、次のような一時的な状況でも発生することがあります。
    - **インデックスの作成直後:** `CREATE INDEX` コマンドを送った*直後*、ほぼ同時にアプリケーションがそのインデックスへの書き込みを試みた場合です。プライマリシャードのノードへの割り当てがまだ完了していません。
    - **ノード障害の直後:** プライマリシャードを保持していたノードに障害が発生した直後です。別のノード上のレプリカが新しいプライマリに*昇格される途中*であり、その間のわずかな時間はプライマリが「アクティブでない」状態になります。
3. **割り当ての問題:** ディスク容量の不足や割り当てルールなどが原因でプライマリシャードを割り当て*られず* (本シリーズの Blog #1 を参照)、クラスタが `yellow` または `red` になっている場合です。

## ベストプラクティス

1. **クラスタのヘルスを確認する:** 最初に実行するコマンドは常に `GET /_cluster/health` です。`status` が `red` であれば、未割り当てのプライマリシャードがあります。これが根本的な問題です。
2. **Allocation Explain API を使う:** クラスタが `red` の場合は、シャードが未割り当てになっている*理由*を調べます。`GET /_cluster/allocation/explain` API を使うと、正確な理由 (例:「node has no disk space」) を確認できます。
3. **`wait_for_active_shards` を使う:** 新しいインデックスを*作成する*ときは、リクエストにこのパラメータを付けます。こうすると、`CREATE INDEX` コマンドはプライマリシャードの準備が整うまで「成功」を返しません。

    ```bash
    PUT /my-new-index?wait_for_active_shards=1
    ```

4. **クライアント側でリトライを実装する:** ノード障害やインデックス作成に伴う一時的なエラーであれば、指数バックオフでリクエストをリトライするようにクライアントを設定します。

## ほかにできること

クラスタが `red` のまま抜け出せず、原因もわからない場合は、`_cluster/allocation/explain` API が一番の手がかりになります。この API の出力を OpenSearch のコミュニティフォーラムに投稿するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
