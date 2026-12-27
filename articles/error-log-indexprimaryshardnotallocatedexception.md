---
title: "[翻訳] エラーログ: IndexPrimaryShardNotAllocatedException (red 状態のインデックス)"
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

https://opensearch.org/blog/error-logs/error-log-indexprimaryshardnotallocatedexception-the-red-index/

**エラーログ:** `red` 状態のインデックスにクエリを実行すると、このエラーが `root_cause` として返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "index_primary_shard_not_allocated_exception",
        "reason": "primary shard is not allocated",
        "index_uuid": "...",
        "shard": "0",
        "index": "my-red-index"
      }
    ],
    "type": "unavailable_shards_exception",
    // ...
  },
  "status": 503
}
```

## なぜ発生するのか

このエラーは、特定のインデックスについて **`red` のクラスタステータス**を引き起こしている、まさにそのエラーです。そのインデックスの**プライマリシャード** (データの主たるコピー) が、*どの*ノードにも割り当てられていないことを意味します。

プライマリシャードがオフラインのため、そのシャードが持つデータには一切アクセスできません。書き込みも読み取りもできない状態です。

よくある原因は次のとおりです。

1. **ノード障害 (レプリカなし):** プライマリシャードを保持していた*唯一の*ノードに障害が発生し、プライマリに昇格できるレプリカシャードが他のノードに存在しなかった。
2. **割り当ての失敗:** クラスタの再起動直後 (またはインデックスの作成直後) で、OpenSearch がプライマリシャードの割り当てを*試みている*ものの、ディスク容量の不足、割り当てルール、シャードの破損などが原因で失敗している。
3. **クラスタの初期化中:** クラスタが起動中で、cluster manager ノードがまだ割り当て処理を終えていない。

## ベストプラクティス

1. **`_cat/health` を確認する:** クラスタの `status` が `red` になっていることを確認します。
2. **未割り当てのシャードを探す:** `GET /_cat/shards?v&h=index,shard,prirep,state,unassigned.reason` を実行し、状態が `UNASSIGNED` の `p` (プライマリ) シャードを探します。
3. **Allocation Explain API を使う (最も重要):** 最も頼りになるツールです。プライマリシャードを割り当てられない理由を*具体的に*教えてくれます。

    ```bash
    GET /_cluster/allocation/explain
    {
      "index": "my-red-index",
      "shard": 0,
      "primary": true
    }
    ```

4. **根本原因を解消する:** `explain` API の結果に理由が示されます。「Disk threshold exceeded」であればディスクの空き容量を確保する必要があります。「No node matches allocation rules」であれば設定を見直す必要があります。
5. **常にレプリカを使う:** このエラーを未然に防ぐため、本番環境のインデックスでは**必ず** `number_of_replicas` を `1` 以上に設定してください。

## ほかにできること

`red` のクラスタから抜け出せない場合は、`_cluster/allocation/explain` API の出力が解決の手がかりになります。その出力を OpenSearch のコミュニティフォーラムに投稿するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
