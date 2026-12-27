---
title: "[翻訳] エラーログ: 未割り当てシャード (クラスタが yellow や red になる理由)"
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

https://opensearch.org/blog/error-logs/error-log-unassigned-shards-why-your-cluster-is-showing-yellow-or-red/

**エラーログ:** `"unassigned_shards"` がエラーメッセージとしてログファイルに直接出力されることは通常ありません。これはクラスタのヘルスを確認したときに目にする**ステータス指標**です。

```
GET _cat/shards?v

# または GET _cluster/health の結果

{
  "cluster_name" : "your-opensearch-cluster",
  "status" : "yellow",  <-- または "red"
  "timed_out" : false,
  "number_of_nodes" : 3,
  "number_of_data_nodes" : 3,
  "active_primary_shards" : 100,
  "active_shards" : 150,
  "relocating_shards" : 0,
  "initializing_shards" : 0,
  "unassigned_shards" : 50,  <-- これが原因です
  // ...
}
```

## なぜ発生するのか

`unassigned_shards` は、OpenSearch が 1 つ以上のシャード (プライマリシャードまたはレプリカシャード) をクラスタ内のどのノードにも割り当てられていないことを意味します。

- **Yellow ステータス:** すべてのプライマリシャードはアクティブですが、1 つ以上のレプリカシャードが未割り当ての状態です。データは失われておらず検索もできますが、レプリカによる冗長性はなくなっています。この状態でプライマリシャードを持つノードに障害が起きると、レプリカを昇格できるまで (レプリカが存在し、割り当て可能な場合に限ります) そのデータにアクセスできなくなるおそれがあります。
- **Red ステータス:** 深刻な状態です。1 つ以上のプライマリシャードが未割り当てになっています。該当するデータにはまったくアクセスできず、そのプライマリシャードを含むインデックスに対して検索も書き込みもできません。

よくある原因は以下のとおりです。

1. **ノードの停止・離脱:** プライマリシャードまたはレプリカシャードを持っていたノードが、クラスタから外れています。
2. **ディスク容量の不足:** シャードを配置できるノードのディスク使用率がウォーターマーク (デフォルトでは 85% など) を超えているため、新しいシャードを割り当てられません。
3. **割り当てルール:** `index.routing.allocation.require` や `exclude` の設定によって、シャードの割り当てが妨げられている可能性があります。
4. **シャードの破損:** まれに、シャードが破損して初期化できなくなることがあります。
5. **クラスタの再起動:** ローリング再起動の間は、ノードがオンラインに戻るまでシャードが一時的に未割り当てになります。通常は一時的なものです。

## ベストプラクティス

1. **ディスク容量を監視する:** すべてのノードのディスク使用量を事前に監視しておきます。ディスクの空き容量が少なくなりすぎると、OpenSearch はシャードの割り当てを拒否するようになり、最終的には書き込みもブロックします。
2. **ノードを安定させる:** ノードがクラスタから外れる原因 (ネットワークの問題、メモリ不足、クラッシュなど) を調査します。
3. **allocation explain API を確認する:** `GET _cluster/allocation/explain` に `?pretty&index=<index_name>&shard=<shard_id>&primary=<true/false>` を付けて実行すると、特定のシャードが割り当てられない理由の詳細がわかります。診断ではまずこのツールを使います。
4. **復旧の時間を確保する:** ノードの再起動や障害の後は、クラスタがシャードを自動的に再割り当てするまで待ちます。

## ほかにできること

`unassigned_shards` が解消しない場合や、allocation explain の結果の読み方がわからない場合は、一人で悩まずに OpenSearch コミュニティに相談してください。`help@opensearchsoftwarefoundation.org` に直接問い合わせることもできます。
