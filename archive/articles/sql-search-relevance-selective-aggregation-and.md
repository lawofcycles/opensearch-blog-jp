---
title: "[翻訳] OpenSearch SQL の検索関連性、選択的集計、ウィンドウ関数"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "sql"]
publication_name: "opensearch"
published: true
published_at: 2022-09-12
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/sql-search-relevance-selective-aggregation-and-window-functions-in-opensearch/

[IEEE Spectrum の 2022 年の調査](https://spectrum.ieee.org/top-programming-languages-2022)によると、SQL は人気の高いプログラミング言語の 6 位に入っています。IEEE は GitHub、Google、Stack Overflow、Twitter、IEEE Xplore からデータを集め、重み付けしてこの順位を出しました。OpenSearch には [SQL で OpenSearch にクエリを発行する](https://opensearch.org/blog/feature/2022/02/feature-deep-dive-opensearch-sql-basic-queries/)手段があることをご存じでしょうか。最近のリリースで、SQL プラグインは検索関連性 (search relevance)、選択的集計 (selective aggregation)、ウィンドウ関数に対応しました。SQL プラグインでクエリを発行するには、REST API を使う方法と OpenSearch Query Workbench を使う方法があります。本記事では OpenSearch Playground 環境の Query Workbench を使って、検索関連性、選択的集計、ウィンドウ関数を順に紹介します。

使うのは、[Playground 環境](https://playground.opensearch.org/)または [Docker によるデモ環境](https://opensearch.org/docs/latest/opensearch/install/docker/)から誰でも利用できる[サンプルデータ](https://playground.opensearch.org/app/home#/tutorial_directory)です。まだ追加していなければ、最初に "Sample web logs" を追加します。次に [Query Workbench](https://playground.opensearch.org/app/opensearch-query-workbench) を開きます。ここからは、あなたがセキュリティ研究者で、システムのアクティビティを継続的に把握したいという想定で進めます。検索関連性、選択的集計、ウィンドウ関数を使うと、このアクティビティを監視できます。

## 検索関連性

検索関連性の機能を使うと、ログなどのデータを検索して特定のドキュメントを見つけられます。次の例では count を使って、指定した条件に合うログの件数を求めています。

GET リクエストが 503 サーバーエラーになったログを検索し、クライアント IP アドレスごとのエラー件数を集計します。

```sql
SELECT clientip, COUNT(*) AS cnt
FROM opensearch_dashboards_sample_data_logs
WHERE MATCH(message, "GET 503", operator="AND")
GROUP BY clientip
ORDER BY cnt DESC
```

また、highlight 関数を使うと、一致した語をハイライトしたテキストが返ります。

```sql
SELECT clientip, HIGHLIGHT(message)
FROM opensearch_dashboards_sample_data_logs
WHERE MATCH_PHRASE(message, "Linux x86_64")
```

## 選択的集計

選択的集計は、データセット全体にわたる合計を把握したいときに役立ちます。SQL プラグインでは、特定の条件で絞り込んだ集計もできます。たとえば、誰かが機密データを社外に持ち出したときに対応できるよう、システム内の大きなファイル転送を把握しておきたいとします。次の例では[選択的集計](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/aggregations.rst#filter-clause)を使って、バイト数が 10,000 を超える HTTP リクエストの件数を求めています。

```sql
SELECT
    COUNT(*) AS totalReq,
    COUNT(*) FILTER(WHERE bytes > 10000) AS totalLargeReq
FROM opensearch_dashboards_sample_data_logs
```

## ウィンドウ関数

[集計ウィンドウ関数](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/window.rst#aggregate-functions)を使うと、任意の時間ウィンドウで集計結果を簡単に計算できます。たとえば、異常なトラフィックパターンを見つけるために 1 日ごとの Web アクセス数を把握したい場合は、次のクエリを使います。

```sql
SELECT
    date,
    SUM(dailyCnt) OVER(ORDER BY date) AS cumulative
FROM (
    SELECT
     DATE_FORMAT(timestamp, '%Y/%m/%d') AS date,
     COUNT(*) AS dailyCnt
    FROM opensearch_dashboards_sample_data_logs
    GROUP BY date
) AS tmp
ORDER BY date
```

では、社員がアクセスした Web サイトの上位 10 件を監視したい場合はどうでしょうか。これは典型的な「グループごとの上位 K 件」の問題として解けます。次のクエリは[ランキングウィンドウ関数](https://github.com/opensearch-project/sql/blob/main/docs/user/dql/window.rst#ranking-functions)を使って、日ごとにアクセス数の多い URL の上位 10 件を取得します。

```sql
SELECT date, url, cnt
FROM (
    SELECT
     date, url, cnt,
     RANK() OVER(PARTITION BY date ORDER BY cnt DESC) AS rnk
    FROM (
      SELECT
        DATE_FORMAT(timestamp, '%Y/%m/%d') AS date,
        url AS url,
        COUNT(*) AS cnt
      FROM opensearch_dashboards_sample_data_logs
      GROUP BY date, url
    ) AS a
) AS r
WHERE rnk <= 10
ORDER BY date, rnk
```

皆さんの環境では OpenSearch の SQL をどのように使っていますか。うまくいったユースケースがあれば、ぜひ教えてください。欲しい機能が見当たらない場合や開発に参加したい場合は、[SQL の GitHub リポジトリ](https://github.com/opensearch-project/sql)で Issue を作成してください。
