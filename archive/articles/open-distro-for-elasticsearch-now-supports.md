---
title: "[翻訳] Open Distro for Elasticsearch が Tableau と Microsoft Excel との連携に対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "sql", "tableau"]
publication_name: "opensearch"
published: true
published_at: 2020-07-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-now-supports-integration-with-tableau-and-microsoft-excel/

:::message alert
この記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移行したものです。記事の情報は最新ではない、または正確ではない可能性があります。
:::

Elasticsearch を、ビジネスインテリジェンス (BI) とデータ可視化の代表的なアプリケーションである Tableau と Microsoft Excel に接続できるようになりました。そのために、Open Distro for Elasticsearch SQL Engine に Open Distro for Elasticsearch - Tableau 連携と Open Distro for Elasticsearch - Excel 連携を追加しました。

Open Distro for Elasticsearch SQL Engine を使うと、SQL (Structured Query Language) で検索結果を表形式で取得できます。このとき、ドキュメントが行、フィールドが列、インデックスがテーブル名に対応します。SQL Engine は、Apache 2.0 ライセンスの Elasticsearch ディストリビューションである Open Distro for Elasticsearch の機能として提供されています。SQL Engine の主な機能の 1 つが ODBC (Open Database Connectivity) ドライバーで、Elasticsearch をさまざまな BI アプリケーションや分析アプリケーションに接続するために使います。今回、Tableau や Microsoft Excel といった BI・データ可視化アプリケーションとの連携を新たに追加し、ODBC ドライバーでできることを広げました。

Open Distro for Elasticsearch - Tableau 連携を使えば、Elasticsearch を Tableau に接続し、Elasticsearch から取得した検索結果をもとに高度な可視化を作成できます。同様に、Open Distro for Elasticsearch - Excel 連携を使えば、Elasticsearch を Microsoft Excel に接続し、Elasticsearch から取得したデータをより深く分析できます。Excel と連携すると、Excel 向けのセルフサービス BI 機能である Power Query などの高度な機能を検索結果に対して使えるほか、検索結果を CSV など任意の形式でエクスポートすることもできます。

Open Distro for Elasticsearch - Tableau 連携と Open Distro for Elasticsearch - Microsoft Excel 連携は、Open Distro for Elasticsearch 1.8 以降を実行しているクラスターで利用できます。Tableau と Excel との連携の詳細は、[Open Distro for Elasticsearch - Tableau Integration Documentation](https://github.com/opendistro-for-elasticsearch/sql/blob/develop/sql-odbc/docs/user/tableau_support.md) と [Open Distro for Elasticsearch - Excel Integration Documentation](https://github.com/opendistro-for-elasticsearch/sql/blob/develop/sql-odbc/docs/user/microsoft_excel_support.md) を参照してください。Open Distro for Elasticsearch の詳細は、[Web サイト](https://opendistro.github.io/for-elasticsearch/)を参照してください。
