---
title: "[翻訳] 機能詳解: OpenSearch SQL の基本クエリ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "sql", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2022-02-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/feature-deep-dive-opensearch-sql-basic-queries/

本記事では、OpenSearch SQL がサポートする機能をいくつか紹介します。あわせて、SQL エンジンの内部の仕組みも簡単に説明します。

## OpenSearch SQL とは

OpenSearch SQL は ANSI SQL の `SELECT` 文に似ていますが、OpenSearch 内のデータを分析する目的に特化して設計されています。本記事では OpenSearch SQL を OSQL (OpenSearch Structured Query Language の略) と呼びます。従来の SQL に慣れたユーザーがすぐに使い始められるよう、OSQL の構文は ANSI SQL 仕様のサブセットに準拠させています。さらに、OpenSearch 固有の機能も SQL から使えるようにしています。たとえば [全文検索](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/functions.rst#match) をサポートしています。

## OpenSearch SQL の使い方

OpenSearch のユーザーは、使い慣れた REST インターフェイス `_plugin/sql` に対して、HTTP ボディにクエリを入れて送信できます。DBMS のユーザーは、[JDBC/ODBC](https://opensearch.org/downloads.html#drivers) ドライバーで OpenSearch ドメインに接続できます。Dashboards のユーザーは、[OpenSearch Dashboards の Query Workbench](https://opensearch.org/docs/latest/search-plugins/sql/workbench/) を使えば、SQL クエリをその場で実行して結果をダウンロードできます。対話的に SQL を実行するためのツールとして、[OpenSearch SQL CLI](https://pypi.org/project/opensearchsql/) も提供しています。

## 使用例

### 基本的なクエリ

*「レスポンスコードが 404 または 503 のエラーログを探す」*。OSQL は Query Workbench で実行できます。結果は表形式で表示され、JSON、JDBC、CSV、テキストの各形式でダウンロードできます。その他の例は [GitHub にあります](https://github.com/opensearch-project/sql/blob/main/docs/user/interfaces/protocol.rst)。

![](https://opensearch.org/wp-content/uploads/2024/12/basic_queries.gif)

### 関数

*「レスポンスコードが 404 または 503 のエラーログについて、ホストが何種類あるかを数える」*。OSQL は OpenSearch Dashboards のノートブックからも実行できます。この例ではホストは 4 種類あり、結果は表形式で表示されます。このほかにも多数の [集計](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/aggregations.rst) と [関数](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/functions.rst) をサポートしています。

![](/images/feature-deep-dive-opensearch-sql-basic-queries/760c51bb4129.gif)

### Explain

*「OSQL は OpenSearch の中でどのように実行されるのか」*。OpenSearch SQL の `explain` エンドポイントは、クエリの実行計画を返します。たとえば、以下のアニメーションのクエリは次の 3 つのクエリオペレーターで構成されます。

- `ProjectOperator` はコーディネーターノードで実行されます。子オペレーターの出力を読み込み、`originCountry` フィールドと `count` フィールドを射影します。
- `FilterOperator` はコーディネーターノードで実行されます。子オペレーターの出力を読み込み、`count > 500` を満たすドキュメントに絞り込みます。
- `OpenSearchIndexScan` は **DSL クエリ** で、検索エンドポイントを通じて OpenSearch 上で実行されます。

![](https://opensearch.org/wp-content/uploads/2024/12/explain.gif)

## SQL エンジンの内部

クエリは、クエリエンジン内部の主要な 5 つのコンポーネントを順に通過します。

1. **Language Processor** は文法に従ってクエリ文字列をパースし、AST (抽象構文木) を生成します。
2. **Core Engine** は AST を解析・最適化し、論理プランを組み立てます。
3. **Storage Engine** は差し替え可能なコンポーネントで、カタログのスキーマと、ストレージごとの最適化と実装を提供します。
4. **Execution Engine** は物理プランをスケジューリングして実行します。
5. **Protocol** はリクエストをパースし、レスポンスを整形します。

![](/images/feature-deep-dive-opensearch-sql-basic-queries/fc22f96645c9.png)

## コントリビュートするには

コントリビュートに興味がある方は、[GitHub issues](https://github.com/opensearch-project/sql/issues) または [コミュニティフォーラム](https://discuss.opendistrocommunity.dev/) で声をかけてください。正式なコントリビューションのガイドラインは [コントリビューションガイド](https://github.com/opensearch-project/sql/blob/main/CONTRIBUTING.md) にまとめています。
