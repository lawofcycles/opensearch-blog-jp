---
title: "[翻訳] エラーログ: ディスクの high ウォーターマーク超過 (最後の警告)"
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

https://opensearch.org/blog/error-logs/error-log-disk-high-watermark-exceeded-the-final-warning/

**エラーログ:** これはエラーではなく、`opensearch.log` ファイルに出力される重大な**警告**です。クラスタがロックされる (シリーズ第 5 回) *一歩手前*の段階で出力されます。

```
[WARN ][o.o.c.r.a.DiskThresholdMonitor] [your-node-name]
  high disk watermark [90%] exceeded on [node-id] [node-name]
  [data_path] free: [10gb/100gb],
  relocating shards...
```

## なぜ発生するのか

このログメッセージは、OpenSearch の自己防衛の仕組みが、あるノードのディスク空き容量が危険なほど少なくなっていることを知らせるものです。この段階で OpenSearch は状況を改善するための対処を自ら始めており、その対処はクラスタの動作に影響を与えることも少なくありません。

OpenSearch にはディスクのウォーターマークが 3 段階あります。

1. **Low (デフォルト 85%):** OpenSearch はこのノードに*新しい*シャードを割り当てなくなります。
2. **High (デフォルト 90%):** 今回の警告です。OpenSearch は、このノード上の既存のシャードを、ディスクに余裕のある他のノードへ積極的に*再配置*しようとします。
3. **Flood (デフォルト 95%):** OpenSearch は `ClusterBlockException` (シリーズ第 5 回) を発生させ、データの破損を防ぐためにこのノード上のすべてのインデックスを **read-only** にします。

このログが出ているということは、クラスタが大量のデータの移動 (シャードの再配置) を実行中だということです。再配置によって I/O とネットワークトラフィックが増えるため、クラスタのパフォーマンスが低下します。

## ベストプラクティス

1. **すぐに対応する:** クラスタが read-only になる前の最後の警告です。
2. **ディスク使用率の高いノードを特定する:** `GET /_cat/allocation?v&s=disk.percent:desc` を実行すると、全ノードの一覧がディスク使用率の高い順に表示されます。
3. **古いデータを削除する (最も早い対処法):** high ウォーターマークを下回る最も早い方法は、不要になった古いインデックスを削除することです。

    ```
    DELETE /my-old-logs-2025-01-01
    ```

4. **Index State Management (ISM) を導入する:** これが恒久的な解決策です。ISM ポリシーを設定し、一定期間が経過したインデックスを自動で削除またはロールオーバーするようにします (例: 30 日より古いログを削除する)。
5. **クラスタをスケールする:** データを削除できない場合は、データノードを追加するか、既存ノードのディスクサイズを増やす必要があります。

## ほかにできること

どのデータを削除すればよいか、ISM ポリシーをどう設定すればよいかがわからない場合もあるでしょう。これはクラスタを健全に運用するうえで欠かせない作業です。OpenSearch コミュニティで設定例を尋ねるか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
