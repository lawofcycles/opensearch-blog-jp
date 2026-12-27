---
title: "[翻訳] エラーログ: ClusterBlockException (index read-only エラー)"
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

https://opensearch.org/blog/error-logs/error-log-clusterblockexception-the-index-read-only-error/

**エラーログ:** クラスタにデータを書き込もうとしたとき (index や update の実行時) に、次のエラーが返されます。

```
org.opensearch.cluster.block.ClusterBlockException: 
  blocked by: [FORBIDDEN/12/index read-only / allow delete (api)];
```

クラスタのヘルスレスポンスやログに、次のメッセージが出ている場合もあります。

```
[WARN ][o.o.c.r.a.DiskThresholdMonitor] 
  flood stage disk watermark [95%] exceeded on [node-id] [...] 
  all indices on this node will be marked read-only
```

## なぜ発生するのか

これは OpenSearch がクラスタを守るために備えている重要な仕組みです。`FORBIDDEN/12` というコード付きの `ClusterBlockException` は、ほとんどの場合、1 つ以上のノードでディスクの空き容量がなくなったことを意味します。

OpenSearch にはディスクの「ウォーターマーク」が 3 段階あります。

- **Low ウォーターマーク (デフォルト 85%):** OpenSearch はこのノードに新しいシャードを割り当てなくなります。
- **High ウォーターマーク (デフォルト 90%):** OpenSearch はこのノード上のシャードを他のノードへ再配置しようとします。
- **Flood stage ウォーターマーク (デフォルト 95%):** 最も危険な段階です。ディスクが完全に埋まってデータが破損するのを防ぐため、OpenSearch はすべての書き込み操作をブロックし、そのノード上のインデックスを read-only にします。

## ベストプラクティス

- **すぐにディスク使用率を確認する:** `GET _cat/allocation?v&s=disk.percent:desc` を実行すると、全ノードのディスク使用率が使用率の高い順に表示されます。
- **空き容量を確保する (応急処置):** 最も早い解決方法は、不要になった古いインデックスを削除することです。
- **ブロックを解除する (必須の手順):** ディスクの空き容量を確保しても、OpenSearch は read-only ブロックを自動では解除しません。次のリクエストで手動で解除する必要があります。

```
PUT _cluster/settings
{
  "persistent": {
    "cluster.blocks.read_only_allow_delete": null
  }
}
```

**再発を防ぐ (恒久的な対策):**

- **Index State Management (ISM)** のポリシーを設定し、一定期間が経過したインデックスを自動で削除またはロールオーバーするようにします (例: 30 日より古いログを削除する)。
- クラスタにデータノードを追加します。
- 既存ノードのディスクサイズを増やします。

## ほかにできること

ディスクの空き容量を確保できない場合や、read-only ブロックをうまく解除できない場合は、OpenSearch コミュニティに相談すると取れる選択肢を一緒に検討できます。クラスタのサイジングや ISM ポリシーについて直接サポートを受けたい場合は、**help@opensearchsoftwarefoundation.org** に問い合わせてください。
