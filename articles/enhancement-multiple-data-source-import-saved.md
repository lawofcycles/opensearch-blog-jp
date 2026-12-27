---
title: "[翻訳] 新機能紹介: 保存済みオブジェクトのインポートで複数データソースの情報を引き継げるように"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2024-02-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/enhancement-multiple-data-source-import-saved-object/

OpenSearch Dashboards は OpenSearch 2.4 で複数データソースのサポートを開始し、互換性のある複数の OpenSearch エンドポイントからデータを取得できるようになりました。この機能を有効にすると、サンプルデータを追加するときや OpenSearch Dashboards の Dev Tools コンソールでデータをクエリするときに、複数のデータソースに接続できます。ただし、ローカルファイルをアップロードして保存済みオブジェクトをインポートする操作には制約がありました。本記事では、OpenSearch Project がこの問題をどう解決したかを説明します。

`data_source.enabled` が `true` のときは複数データソース機能が有効になり、エクスポートしたオブジェクトにデータソースの情報が含まれます。そのため、これらのオブジェクトをダッシュボード上で可視化すると、可視化ツールはオブジェクトがどのデータソースから来たかを自動的に認識します。一方、複数データソースを有効にしていない状態で保存済みオブジェクトをインポートした場合や、データソース情報を持たないダッシュボードからインポートした場合は、インポートしたオブジェクトに必要なデータソース情報が欠けてしまいます。その結果、複数データソース機能を使うダッシュボードでは、これらのオブジェクトを正しく可視化できませんでした。

この問題に対処するため、保存済みオブジェクトをインポートするときにデータソースを指定できるようになりました。データソース情報を持たないオブジェクトには、指定した dataSourceId が `objectId` に付加されます。複数のデータソースからインポートする場合など、保存済みオブジェクトが別のデータソースの情報を持っている場合は、`objectId` にすでにそのデータソース情報が含まれているため、同じ規則で処理されます。たとえば dataSource1 に接続した状態で dataSource2 のオブジェクトをインポートする場合、`objectId` にはすでにデータソース情報が含まれており、その dataSourceId が置き換えられます。また、ID の形式は、複数データソースを有効にした状態でサンプルデータや Dev Tools を使うときと同じです。

## メリット

この機能強化には、次のメリットがあります。

- インポートした保存済みオブジェクトに正しいデータソース情報が付くため、データを正確に可視化できます。
- 異なるクラスター間を含め、ダッシュボード間で保存済みオブジェクトを移せるため、データの移行が容易になります。

## 保存済みオブジェクトの設定とインポート

接続済みのデータソースから保存済みオブジェクトをインポートするには、以下の手順で行います。

1. `opensearch_dashboards.yml` ファイルを探し、任意のテキストエディタで開きます。
2. `data_source.enabled` を `true` に設定します。
3. OpenSearch Dashboards に接続し、**Dashboards Management** > **Saved objects** に移動します。
4. **Import** > **Select file** を選択し、接続済みのデータソースから取得したファイルをアップロードします。
5. ドロップダウンメニューから適切な **Data source** を選び、**Conflict management** のオプションを設定してから **Import** ボタンを選択します。

## ユースケース

以下のデモで、複数データソース環境で保存済みオブジェクトを使うさまざまなユースケースの例を示します。

![](/images/enhancement-multiple-data-source-import-saved/7ea39a4c0bd0.gif)

![](/images/enhancement-multiple-data-source-import-saved/54aaff75cece.gif)
