---
title: "[翻訳] エラーログ: VersionConflictEngineException (楽観的な更新の失敗)"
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

https://opensearch.org/blog/error-logs/error-log-versionconflictengineexception-the-optimistic-update-failure/

**エラーログ:** 別のプロセスが変更したドキュメントを更新または削除しようとすると、このエラーが返ります。

```json
{
  "error" : {
    "root_cause" : [
      {
        "type" : "version_conflict_engine_exception",
        "reason" : "[index-name][doc-id]: version conflict, document already exists",
        "index_uuid" : "...",
        "shard" : "0",
        "index" : "index-name"
      }
    ],
    "type" : "version_conflict_engine_exception",
    "reason" : "[index-name][doc-id]: version conflict, document already exists",
    "shard" : "0",
    "index" : "index-name"
  },
  "status" : 409
}
```

## なぜ発生するのか

OpenSearch は**楽観的同時実行制御** (楽観的ロックとも呼ばれます) を採用しています。各ドキュメントは `_version` 番号を持っており、ドキュメントを取得するとその時点のバージョンも返されます。そのドキュメントを更新または削除するときに `if_seq_no` と `if_primary_term` (または古い方式の `version` パラメータ) を指定すると、OpenSearch はドキュメントの現在のバージョンが指定された値と一致するかを確認します。

バージョン番号が一致しない場合、最後に読み取った後に別のプロセスがそのドキュメントを変更したことを意味します。OpenSearch は他者の変更を上書きしないように、`VersionConflictEngineException` を返します。

これは望ましい動作です。複数の処理が同時に動く環境で、データの消失や不整合な状態を防いでくれます。

**よくあるシナリオ:**

1. **複数の書き込み元:** 2 つ以上のアプリケーションやスレッドが、同じドキュメントを同時に更新しようとしています。
2. **更新の遅延:** アプリケーションがドキュメントを読み取ってからしばらくの間に、別のプロセスがそのドキュメントを更新しています。アプリケーションが古いバージョンのまま更新しようとすると失敗します。
3. **意図しないリトライ:** リトライの仕組みが、古い更新リクエストを再送しています。

## ベストプラクティス

1. **同時実行を理解する:** 同時に発生する更新を適切に処理できるようにアプリケーションを設計します。
2. **リトライ戦略を実装する:** 本当に冪等な (安全にリトライできる) 更新であれば、`VersionConflictEngineException` を捕捉して操作をリトライします。リトライする前にドキュメントを読み直して最新の `_seq_no` と `_primary_term` (または `_version`) を取得し、その新しいバージョンに対して変更を適用し直す必要があります。
3. **初回の挿入には `op_type=create` を使う:** ドキュメントがまだ存在しない場合にだけ作成し、存在する場合には上書きを防ぎたいなら、`op_type=create` パラメータか `_create` エンドポイントを使います。ドキュメント ID がすでに存在すると、エラーが返ります。
4. **可能なら `_update` API を使う:** `_update` API は一般に安全性が高い方法です。内部でまずドキュメントを取得し、スクリプトや部分ドキュメントを適用してから更新を試みるため、バージョン管理を OpenSearch 側で処理してくれます。

## ほかにできること

同時更新に耐えるロジックの設計は難しい場合があります。`VersionConflictEngineException` への対処に苦労していて、アプリケーションの更新戦略の組み立て方について助けが必要なら、OpenSearch コミュニティから有益な知見を得られます。より踏み込んだアーキテクチャの相談は、[OpenSearch Slack チャンネル](http://opensearch.slack.com) で OpenSearch コミュニティに問い合わせてください。
