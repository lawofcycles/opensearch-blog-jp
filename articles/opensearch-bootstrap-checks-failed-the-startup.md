---
title: "[翻訳] エラーログ: OpenSearch bootstrap checks failed (起動を止めるエラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "linux", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/opensearch-bootstrap-checks-failed-the-startup-blocker/

**エラーログ:** `opensearch.log` に出力され、ノードの起動を止める上位レベルのエラーです。このエラーは個々の原因をまとめる「ラッパー」にあたり、実際の原因はその直前の行に出力されます。

```
[2025-11-03T20:30:00,000][ERROR][o.o.b.Bootstrap] [your-node-name] 
  node-name: OpenSearch bootstrap checks failed
[2025-11-03T20:30:00,000][ERROR][o.o.b.Bootstrap] [your-node-name] 
  1: memory locking requested for OpenSearch process but memory is not locked
[2025-11-03T20:30:00,000][ERROR][o.o.b.Bootstrap] [your-node-name] 
  2: max virtual memory areas vm.max_map_count [65530] is too low, increase to at least [262144]
```

## なぜ発生するのか

これは**重要な安全機能**です。OpenSearch は、自身が開発用マシンで動いていないこと (たとえば localhost 以外の IP アドレスに bind されていること) を検出すると、サーバーが本番環境向けに設定されているかを確かめるために一連の「bootstrap check」を実行します。

チェックが 1 つでも失敗すると、OpenSearch は**意図的に起動を拒否します**。性能の低下、動作の不安定化、データ損失につながる設定のまま本番クラスタを動かさないようにするためです。

`OpenSearch bootstrap checks failed` というメッセージ自体は、その直前または直後の行を確認するよう促しているだけです。よく見られる失敗には次のものがあります。

- **`memory locking requested...`:** (以前の記事を参照してください)
- **`max virtual memory areas vm.max_map_count [...] is too low`:** OS のメモリマップ数の上限が低すぎます。
- **`max file descriptors [65535] for opensearch process is too low`:** OS の同時に開けるファイル数の上限が低すぎます。
- **`heap size not set`:** `config/jvm.options` で JVM ヒープ (`-Xms` と `-Xmx`) を設定していません。

## ベストプラクティス

これらのチェックを回避しないでください。1 つずつ修正します。

1. **`vm.max_map_count` の場合:**
    - **恒久的な修正:** `/etc/sysctl.conf` を編集し、`vm.max_map_count=262144` の行を追加します。
    - **反映:** `sudo sysctl -p` を実行します。

2. **`max file descriptors` の場合:**
    - **systemd (RPM/Deb):** `sudo systemctl edit opensearch` を実行し、次の内容を追加します。

        ```ini
        [Service]
        LimitNOFILE=65536
        ```

    - **tarball:** `/etc/security/limits.conf` を編集し、`opensearch - nofile 65536` を追加します。

3. **`heap size` の場合:**
    - `config/jvm.options` を編集します。
    - `-Xms` と `-Xmx` を同じ値に設定します (例: `-Xms4g -Xmx4g`)。値はサーバーの RAM の 50% 程度を目安にし、30〜32 GB 程度を超えないようにします。

## ほかにできること

この一覧にない bootstrap check で失敗している場合は、OpenSearch のドキュメントに全チェックの一覧があります。本番環境の設定について、コミュニティに質問したり、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせたりすることもできます。
