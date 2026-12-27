---
title: "[翻訳] Open Distro for Elasticsearch の SQL エンジンの概要"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "sql", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2020-06-12
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/an-overview-of-the-sql-engine-in-open-distro-for-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Open Distro for Elasticsearch は、ログ分析、検索、リアルタイムのアプリケーション監視、クリックストリーム分析などの用途で広く使われています。どの用途にも共通するのは、クエリを書いて実行し、検索結果を高速に得る必要がある点です。そのためには、JSON ベースの Elasticsearch のクエリ用ドメイン固有言語 (Query DSL) に精通していなければなりません。Query DSL は表現力が高い一方で習得に時間がかかり、人がその場でクエリを組み立ててデータを探索するためのインターフェースとしては設計されていません。この問題を解決するために、私たちは Open Distro for Elasticsearch に SQL エンジンを提供し、最初のリリース以降も機能を拡張してきました。その取り組みの一環として、Kibana ベースの SQL Workbench と新しい SQL CLI を追加することをお知らせします。これらにより、Open Distro for Elasticsearch のユーザーは SQL エンジンを使ってこれまで以上に簡単にデータを扱えるようになります。

SQL (Structured Query Language) は、データ分析の事実上の標準であるだけでなく、エンジニアや DevOps の専門家の間で最もよく使われている言語の 1 つです。Open Distro for Elasticsearch で SQL を使うと、検索結果を表形式で表示できます。ドキュメントは行、フィールドは列として表され、インデックス名は WHERE 句のテーブル名として扱われます。複雑な DSL クエリと同じ内容を、シンプルで宣言的な、読みやすい形で表現できます。新たに追加した SQL Workbench と SQL CLI に、既存の ODBC ドライバと JDBC ドライバ、SQL エンジンが対応している結合や数学関数・文字列関数を組み合わせると、データの抽出と分析を簡単に行えるうえ、複雑な分析の用途にも対応できます。

以下に、Open Distro for Elasticsearch の SQL エンジンの機能を紹介します。

## クエリツール

- [SQL Workbench](https://github.com/opendistro-for-elasticsearch/sql-workbench): SQL クエリをその場で実行し、SQL を対応する REST リクエストに変換し、結果をテキスト、JSON、JDBC、CSV 形式で表示・保存できる、Kibana に統合された多機能な視覚的ツールです。

![](/images/an-overview-of-the-sql-engine-in-open-distro-for/6ac1216e5f35.gif)

- [SQL CLI](https://github.com/opendistro-for-elasticsearch/sql-cli): SQL クエリをその場で実行し、SQL を対応する REST リクエストに変換し、結果をテキスト、JSON、JDBC、CSV 形式で表示・保存できる、単体で動く対話型のコマンドラインツールです。

![](https://opensearch.org/wp-content/uploads/2024/12/image-1.gif)

## コネクタとドライバ

- [ODBC ドライバ](https://github.com/opendistro-for-elasticsearch/sql-odbc): ODBC (Open Database Connectivity) ドライバを使うと、Tableau などのビジネスインテリジェンス (BI) アプリケーションに接続したり、データを CSV や JSON にエクスポートしたりできます。
- [JDBC ドライバ](https://github.com/opendistro-for-elasticsearch/sql-jdbc): JDBC (Java Database Connectivity) ドライバを使うと、Tableau などのビジネスインテリジェンス (BI) アプリケーションに接続したり、データを CSV や JSON にエクスポートしたりできます。

## クエリと削除のサポート

- [基本的なクエリ](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/basic/): データの検索と集計のために、SELECT 句と、FROM、WHERE、GROUP BY、HAVING、ORDER BY、LIMIT をサポートしています。
- [複雑なクエリ](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/complex/): 複数の Elasticsearch インデックスを対象とする、サブクエリ、結合、UNION、MINUS などの複雑なクエリをサポートしています。
- [メタデータクエリ](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/metadata/): SHOW コマンドと DESCRIBE コマンドで、Elasticsearch インデックスの基本的なメタデータを照会できます。
- [削除](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/delete/): すべてのドキュメント、または WHERE 句の条件を満たすドキュメントを削除できます。削除の対象は検索結果であり、実際の Elasticsearch インデックスからは削除されません。

## JSON と全文検索のサポート

- [JSON](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/partiql/): PartiQL 仕様に従って JSON をサポートしています。PartiQL は SQL 互換のクエリ言語で、データ形式を問わず、半構造化データやネストしたデータを照会できます。
- [全文検索のサポート](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/sql-full-text/): SQL コマンドを使って、数百万件のドキュメントを対象に全文検索を実行できます。

## 関数と演算子のサポート

- [関数と演算子](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/functions/): 文字列関数と文字列演算子、数値関数と数値演算子、日時関数をサポートしています。これらを使うには、ドキュメントのマッピングで fielddata を有効にします。

## 設定

- [設定](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/settings/): SQL の動作を制御する設定を表示、構成、変更できます。Elasticsearch クラスタを再起動する必要はありません。

## インターフェース

- [エンドポイント](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/endpoints/): Explain エンドポイントは、SQL クエリを変換した Elasticsearch Query DSL を表示します。cursor を使うと、ページ分割されたレスポンスを取得できます。

## モニタリング

- [モニタリング](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/monitoring/): stats エンドポイントでノード単位の統計情報を取得できます。

## リクエストとレスポンスのプロトコル

- [リクエストプロトコル](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/protocol/): リクエストプロトコルとして HTTP POST をサポートしています。
- [レスポンスプロトコル](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/protocol/): JDBC、CSV、Elastic DSL、Raw 形式などのレスポンスプロトコルをサポートしています。

Open Distro for Elasticsearch の SQL エンジンは、SQL を使って宣言的に Elasticsearch から検索結果を得るための、柔軟で使いやすい機能を幅広くそろえています。詳しくは[こちら](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/)を参照してください。

Open Distro for Elasticsearch の SQL エンジンや新しいツールについてフィードバックはありますか。Open Distro for Elasticsearch コミュニティからの提案、アイデア、意見をいつでも歓迎しています。提案は[こちら](https://github.com/opendistro-for-elasticsearch/community/issues)に投稿してください。
