---
title: "[翻訳] OpenSearch 2.3.0 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "segmentreplication", "remotestorage", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2022-09-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-3-is-ready-for-download/

[OpenSearch 2.3.0 がリリースされました](https://opensearch.org/downloads.html#opensearch)。新しい機能をぜひ試してみてください。今回のリリースでは、OpenSearch ユーザーから要望の多かった 3 つの新機能を優先して開発しました。いずれもパフォーマンス、データの耐久性、使いやすさを大きく改善する機能です。これらは実験的機能として提供するので、必要に応じて導入することも、これまでどおりの方法を使い続けることもできます。ぜひこれらの機能を実際に使い、ご自身の環境での動作、追加してほしい機能、改善できる点についてフィードバックをお寄せください。以下で各機能と、フィードバックの送り先を紹介します。

## セグメントレプリケーション

セグメントレプリケーションは、OpenSearch がデータを複製する新しい方式で、取り込み量の多いワークロードでパフォーマンスが向上します。現在の OpenSearch はドキュメントレプリケーションという方式を使っています。この方式では、インデックス内のドキュメントが追加、削除、更新されるたびに、プライマリシャードと各レプリカで並行してインデックス処理を行います。つまり、トランザクションごとに各レプリカシャードで同じ処理を再実行する必要があります。セグメントレプリケーションを選ぶと、レプリカで処理を再実行する代わりに、プライマリシャードからレプリカへ Lucene のセグメントファイルをコピーします。Lucene のセグメントは一度書き込んだら変更されない構造なので、コピーする必要があるのは新しいセグメントファイルだけです。既存のセグメントファイルが変わることはありません。この方式ではインデックス処理のスループットが上がり、リソース使用量が下がります。その代わり、ネットワーク使用量が増え、refresh にかかる時間が長くなります。

この機能の有効化の方法は [ドキュメント](https://opensearch.org/docs/latest/opensearch/segment-replication/index/) を参照してください。1 つのクラスタ内で、ドキュメントレプリケーションを使うインデックスとセグメントレプリケーションを使うインデックスを混在させることもできます。この機能の設計の詳細や初期のパフォーマンス測定結果は [こちらの GitHub issue](https://github.com/opensearch-project/OpenSearch/issues/2194) で確認でき、フィードバックもこの issue で受け付けています。

## リモートバックストレージ

セグメントレプリケーションの導入に伴い、OpenSearch ではデータ損失からクラスタを守る新しい手段として、リモートバックストレージ (remote-backed storage) を使えるようになりました。OpenSearch 2.3.0 では、インデックスに対するすべてのトランザクションを、選択したクラウドストレージサービス上の耐久性の高いリモートストレージに自動でバックアップできます。これまで OpenSearch ユーザーがハードウェア障害に備えるには、スナップショットでバックアップを取るか、インデックスデータのレプリカを追加するしかありませんでした。どちらの方法にも制約があります。スナップショットの場合、最後にスナップショットを取得した後にインデックスしたデータは失われる可能性があります。レプリカを追加して維持する場合は、ストレージと処理リソースを大きく消費します。

この実験的機能を使うと、Amazon Simple Storage Service (Amazon S3)、Azure Blob Storage、Google Cloud Storage、Oracle Cloud Infrastructure (OCI) Object Storage を使って、OpenSearch クラスタのインデックスごとにリモートバックストレージを設定できます。リモートバックストレージを有効にする方法はいくつかあり、詳細は [機能のドキュメント](https://opensearch.org/docs/latest/opensearch/remote) で説明しています。

クラウドを使ったバックアップとリストアでデータの耐久性が上がることは、OpenSearch ユーザーにとって大きな利点になると考えています。ご自身のクラスタでこの機能がどう動作するか、[GitHub](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/2337) でフィードバックをお寄せください。

## ドラッグ & ドロップによる可視化

OpenSearch Dashboards には、データを可視化して探索するための多彩なツールがあります。今回、データから可視化を作成し、その場で調整する操作をより速く、直感的に行えるようにしました。このリリースから、可視化キャンバス上でドラッグ & ドロップ操作によって可視化を作成できます。可視化の種類、インデックスパターン、データフィールドをすばやく切り替えられるほか、選択したデータの特徴に基づいて別の可視化の候補も表示されます。

ドラッグ & ドロップによる可視化は 2.3.0 リリースの実験的機能です。[こちら](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/2280) でフィードバックを受け付けています。ぜひ試してみて、データの可視化にほかにどんな機能がほしいかを教えてください。詳細と、手元のデータへの適用方法は、この機能の [ドキュメント](https://opensearch.org/docs/latest/dashboards/drag-drop-wizard/) を参照してください。

![](/images/opensearch-2-3-is-ready-for-download/9363ce0c509a.gif)

## OpenSearch 2.3.0 を試す

OpenSearch 2.3.0 は [こちら](https://opensearch.org/downloads.html#opensearch) からダウンロードできます。このリリースには、OpenSearch と OpenSearch Dashboards に対するいくつかの更新と修正も含まれています。更新内容の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.3.0.md) を参照してください。最新の [ドキュメント](https://opensearch.org/docs/latest) もあわせて確認してください。バージョン 2.3.0 をダウンロードして、OpenSearch を最新の状態に保ちましょう。
