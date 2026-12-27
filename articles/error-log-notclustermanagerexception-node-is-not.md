---
title: "[翻訳] エラーログ: NotClusterManagerException (node is not a cluster manager)"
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

https://opensearch.org/blog/error-logs/error-log-notclustermanagerexception-node-is-not-a-cluster-manager/

**エラーログ:** このエラーは、クラスタ全体に関わるコマンド (設定の変更やヘルスチェックなど) を実行しようとして、そのリクエストを誤ったノードに送ったときに返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "not_cluster_manager_exception",
        "reason": "node is not a cluster manager"
      }
    ],
    "type": "not_cluster_manager_exception",
    "reason": "node is not a cluster manager"
  },
  "status": 503
}
```

## なぜ発生するのか

OpenSearch クラスタでは、ノードはそれぞれ異なるロールを持ちます。**クラスタマネージャー**ノードは、クラスタの状態管理 (インデックスの作成、シャードの移動、設定の変更など) を担う唯一のノードです。他のノードは「データ専用」や「インジェスト専用」の場合があります。

このエラーは、クラスタマネージャー*だけ*が処理できるリクエスト (`PUT /_cluster/settings` や `GET /_cluster/health` など) を、クラスタマネージャー**ではない**ノードに直接送ったことを意味します。

ノードロールを専用に分けている大規模クラスタで、クライアントやロードバランサーが適切なノードに適切なトラフィックを送るよう設定されていない場合によく発生します。

## ベストプラクティス

1. **クラスタマネージャーを特定する:** `GET /_cat/nodes?v` を実行し、`cm` (cluster manager) 列に `*` が付いているノードを探します。そのノードが*現在の*クラスタマネージャーです。
2. **管理系のリクエストはクラスタマネージャーノードに送る:** クライアントやアプリケーションは、クラスタレベルのリクエスト (`_cluster/*`、`_snapshot/*`、`_cat/*` など) を**クラスタマネージャー候補** (`opensearch.yml` で `node.role: cluster_manager`) のノード*だけ*に送るよう設定します。
3. **ロードバランサーを使う:** ロードバランサーを 2 つ用意する構成がベストプラクティスです。
    - **データ用 LB:** インデックス作成と検索のために、すべての「データ」ノードまたは「インジェスト」ノードのポート 9200 に振り分けます。
    - **管理用 LB:** 3 台の専用クラスタマネージャーノードのポート 9200 *だけ*に振り分けます。管理作業はすべてこの LB を経由して行います。
4. **クライアントに任せる:** OpenSearch クライアントに*すべての*ノードのリストを渡すと、スマートクライアントはクラスタのトポロジーを検出し、管理系のリクエストを自動でクラスタマネージャーにルーティングします。ただし、多くの場合はロードバランサー側でこの振り分けを行う方が障害に強くなります。

## ほかにできること

ノードロールを専用に分けたクラスタの設計は、OpenSearch をスケールさせるうえで重要な部分です。設計に迷ったら、アーキテクチャのパターンについてコミュニティに相談するか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
