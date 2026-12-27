---
title: "[翻訳] エラーログ: ShardNotAvailableException / no such shard"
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

https://opensearch.org/blog/error-logs/error-log-shardnotavailableexception-no-such-shard/

**エラーログ:** 特定のシャードが見つからないとき、このエラーが OpenSearch のログに出力されるか、クエリ失敗時の `root_cause` として返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "shard_not_available_exception",
        "reason": "no such shard",
        "index_uuid": "...",
        "shard": "0",
        "index": "my-index"
      }
    ],
    "type": "search_phase_execution_exception",
    // ...
  },
  "status": 503
}
```

## なぜ発生するのか

これは低レベルのルーティングエラーです。クラスタマネージャーノードは、あるシャード (例: `my-index` のプライマリシャード `0`) が特定のデータノード上にあると*認識している*ため、検索リクエストをそのノードに送ります。ところが、リクエストを受け取ったデータノードは「そのシャードは持っていない」と応答します。

つまり、**cluster state** (クラスタマネージャーが正しいと*認識している*状態) と**ノードのローカル状態** (データノードが実際に*把握している*状態) の間に食い違いが生じています。

よくある原因は次のとおりです。

1. **古い cluster state:** リクエストを受け取ったノードが持っているクラスタの情報が古く、シャードが別のノードに移動したことをまだ知らない。ノードの参加や離脱が頻繁に起きるなど、クラスタ構成の変動が激しいときに発生することがあります。
2. **シャードの再配置・リカバリ:** シャードをそのノードへ移動 (再配置) している途中、またはそのノード上でリカバリしている途中で、処理が失敗またはキャンセルされた。cluster state は更新されたものの、データノード側のローカル状態は中途半端なまま残っています。
3. **データパスの破損:** まれに、ディスク上のシャードのファイルが削除または破損しているのに、ノードがまだそれに気付いていないことがあります。この場合、クエリのためにシャードを開こうとした時点で失敗します。

## ベストプラクティス

1. **クラスタのヘルスを確認する:** `GET /_cluster/health` を実行し、ステータスが `green` かどうかを確認します。`yellow` または `red` であれば未割り当てのシャードが存在しており、それが根本原因である可能性が高いです。
2. **`_cat/shards` を確認する:** `GET /_cat/shards?v&h=index,shard,prirep,state,node,unassigned.reason` を実行し、エラーに出ているインデックスとシャードを探します。
    - `state` は何になっているか (例: `INITIALIZING`、`RELOCATING`、`UNASSIGNED`)
    - `unassigned.reason` は何か
3. **reroute を強制する (慎重に):** シャードが `UNASSIGNED` のまま動かず、ディスク容量などの根本的な問題をすでに解消している場合は、OpenSearch に割り当てを手動で再評価させてみてください。

    ```bash
    POST /_cluster/reroute?retry_failed=true
    ```

4. **ノードを再起動する:** 本来持っているはずのシャードについて、特定の 1 ノードだけが*継続的に* `ShardNotAvailableException` を返す場合、そのノードの cluster state が古くなっている可能性があります。そのノードだけを再起動すると、ノードはクラスタに再参加し、正しい cluster state を取得し直します。

## ほかにできること

シャードが `UNASSIGNED` のまま動かず、`_cluster/allocation/explain` API (本シリーズの第 1 回で紹介) でも解決の糸口が見つからない場合は、複雑なリカバリが必要なケースかもしれません。OpenSearch コミュニティに相談するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
