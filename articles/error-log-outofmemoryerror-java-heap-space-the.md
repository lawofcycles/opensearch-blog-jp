---
title: "[翻訳] エラーログ: OutOfMemoryError: Java heap space (ノードのクラッシュ)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "jvm", "java", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-outofmemoryerror-java-heap-space-the-node-crash/

**エラーログ:** このエラーは整った JSON 形式のエラーではありません。Java Virtual Machine (JVM) の致命的なエラーで、`opensearch.log` または `gc.log` に出力されます。たいていはこの直後にノードがクラッシュします。

```
ERROR: Enormous heap memory setting detected.

java.lang.OutOfMemoryError: Java heap space
Dumping heap to /var/lib/opensearch/java_pid1234.hprof ...

Heap dump file created [123456789 bytes in 20.123s]
```

次のように出力されることもあります。

```
[ERROR][o.o.b.OpenSearchUncaughtExceptionHandler] [your-node-name]
```

## なぜ発生するのか

遭遇しうるエラーの中でも特に深刻なものです。OpenSearch のプロセス (Java アプリケーション) が、割り当てられた上限 (ヒープサイズ) を超えるメモリを確保しようとして失敗したことを意味します。このエラーが出たノードは、ほぼ確実に応答しなくなり、停止します。

このエラーは `CircuitBreakingException` とは**別物**です。サーキットブレーカーは、問題のあるクエリを止めることで `OutOfMemoryError` (OOM) を*防ぐ*仕組みです。OOM が発生したということは、サーキットブレーカーで防げなかったか、サーキットブレーカーの対象外の処理がメモリを圧迫したということです。

主な原因は次のとおりです。

1. **ヒープサイズが小さすぎる:** ノードの負荷に対して、割り当てたヒープが足りていません (例: 重い集計を処理するノードのヒープが 1 GB しかない)。
2. **サーキットブレーカーの上限が高すぎる:** 利用者自身か、プラグインがサーキットブレーカーの上限を引き上げすぎています (例: `indices.breaker.total.limit: 99%`)。この状態では、サーキットブレーカーがヒープを保護できません。
3. **メモリリーク:** OpenSearch 本体、またはより多いケースとしてサードパーティ製プラグインの不具合により、メモリが解放されずに消費され続けています。
4. **Fielddata:** カーディナリティの高い `text` フィールドで `fielddata=true` を有効にしたことで、通常のサーキットブレーカーを経由せずに大量のデータがヒープに読み込まれています。
5. **極端に大きなリクエスト:** 数百万件のドキュメントを含む bulk リクエストや、数十億件を対象とする terms 集計のように、1 件の巨大なリクエストがヒープを使い切ってしまうことがあります。

## ベストプラクティス

1. **ヒープサイズを正しく設定する:** `config/jvm.options` を編集し、`-Xms` (最小値) と `-Xmx` (最大値) を**同じ値**に設定します。値は**サーバーの総 RAM の 50%** とし、**約 30〜32 GB を超えない**ようにします。
2. **RAM の 50% は OS に残す:** サーバーの RAM の残り 50% は無駄になるわけでは*ありません*。OS はこのメモリをファイルシステムキャッシュ (Lucene の「ページキャッシュ」) に使います。ファイルシステムキャッシュは検索性能を保つうえで*欠かせません*。
3. **ヒープダンプを分析する:** `java_pid1234.hprof` ファイル (ヒープダンプ) がデバッグの手がかりになります。**Eclipse MAT** や **VisualVM** などのツールでこのファイル (サイズが非常に大きくなることがあります) を開くと、どのオブジェクトがメモリを消費していたかを特定できます。多くの場合、問題のあるクエリやプラグインがそこから直接わかります。
4. **`fielddata=true` を確認する:** `GET /_cluster/settings` と `GET /*/_settings` を実行し、`text` フィールドで `fielddata` が有効になっているインデックスがないか調べます。見つかった場合は無効にし、代わりに `.keyword` フィールドを使います。

## ほかにできること

`OutOfMemoryError` は深刻なエラーです。ヒープダンプを自分で読み解けない場合は、コミュニティフォーラムで質問するとよいでしょう。その際は、クラスタの構成、ヒープサイズ、エラー発生時に何が起きていたかを詳しく伝える必要があります。ヒープダンプの専門的な分析が必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
