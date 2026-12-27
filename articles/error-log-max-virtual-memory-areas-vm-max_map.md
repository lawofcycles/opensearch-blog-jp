---
title: "[翻訳] エラーログ: max virtual memory areas vm.max_map_count [...] is too low"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "linux", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-max-virtual-memory-areas-vm-max_map_count-is-too-low/

**エラーログ:** これも OpenSearch ノードの起動を妨げる重要な **bootstrap check** のエラーです。`opensearch.log` に出力されます。

```
[ERROR][o.o.b.BootstrapChecks] [your-node-name]
  max virtual memory areas vm.max_map_count [65530] is too low,
  increase to at least [262144]
```

## なぜ発生するのか

これは安全のためのチェックです。OpenSearch と Lucene は、ディスク上のシャードデータにアクセスするために `mmap` (メモリマップトファイル) を多用します。`mmap` はファイルのデータをプロセスの仮想メモリ空間に直接マッピングする方式で、I/O の効率が高い方法です。

インデックスのセグメント (およびその他のコンポーネント) は、それぞれ個別のメモリマップを必要とします。OS は 1 つのプロセスが持てるメモリマップ領域の数に上限を設けており、この上限を定義しているのが `vm.max_map_count` です。

デフォルト値 (例: `65530`) は、OpenSearch のようなプロセスには小さすぎます。OpenSearch は多数のシャードにまたがって数十万ものファイルを開くことが珍しくありません。この上限に達すると OpenSearch はクラッシュします。この bootstrap check はノードの起動そのものを止めることで、将来の障害を未然に防ぎます。

## ベストプラクティス

本番クラスタでは必ず対処してください。**ホスト OS** でこの上限を引き上げる必要があります。

1. **一時的な対処 (テスト用):**

    ```bash
    sudo sysctl -w vm.max_map_count=262144
    ```

2. この設定はすぐに反映されますが、再起動すると*元に戻ります*。
3. **恒久的な対処 (推奨):**
    - `/etc/sysctl.conf` を編集します (または `/etc/sysctl.d/99-opensearch.conf` のような新しいファイルを作成します)。
    - 次の行を追加します。

        ```ini
        vm.max_map_count=262144
        ```

    - ファイルを保存します。
    - `sudo sysctl -p` (または `sudo sysctl --system`) を実行すると、再起動せずにファイルの新しい設定を反映できます。

対処を反映したら、OpenSearch ノードを再起動できます。

## ほかにできること

この設定は、安定したクラスタに必要な重要な `sysctl` 設定の 1 つです (`nofile` の上限も同様です)。OS レベルのチューニングに不安がある場合は、OpenSearch ドキュメントに「Bootstrap Checks」の専用ページがあります。コミュニティに質問したり、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせたりすることもできます。
