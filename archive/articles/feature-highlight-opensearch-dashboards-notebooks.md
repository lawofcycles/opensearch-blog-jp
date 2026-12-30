---
title: "[翻訳] 機能詳解: OpenSearch Dashboards Notebooks"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "sql", "ppl"]
publication_name: "opensearch"
published: true
published_at: 2021-07-26
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/feature-highlight-opensearch-dashboards-notebooks/

OpenSearch Dashboards の [Notebooks](https://opensearch.org/docs/dashboards/notebooks/) を使うと、ライブのビジュアライゼーション、説明文、SQL や [Piped Processing Language (PPL)](https://opensearch.org/docs/search-plugins/ppl/index/) のクエリを 1 つにまとめ、データから読み取れることを順を追って伝えられます。さまざまなビジュアライゼーションを実行しながら対話的にデータを探索し、その結果をチームメンバーと共有して共同作業を進めることもできます。Notebooks は、ポストモーテムレポートの作成、運用ランブックの設計、インフラの状況をリアルタイムに反映するレポートの作成、さらにはドキュメント作成など、幅広い用途に使えます。OpenSearch 1.0 で Notebooks は本番環境で利用できる段階になりました。あわせて、マルチテナンシーへの対応、SQL や PPL といったクエリ言語のサポート、レポート機能との連携など、複数の機能強化が加わりました。

本記事では、Notebooks のよくある用途、機能の仕組み、使い始め方を紹介します。

## OpenSearch Dashboards Notebooks で解決する課題

Notebooks が登場する前は、テキスト、クエリ、ビジュアライゼーション、ダッシュボードを組み合わせて、OpenSearch に保存したデータを文脈付きで見せる手段が標準では用意されていませんでした。そのため、重要な結果や要約を、相手がすぐに理解できる形で伝えるのが困難でした。たとえば顧客の問題についてポストモーテムレポートを作成する場合、サポートエンジニア、DevOps 担当者、開発者、マネジメント層など、複数の関係者と協力する必要がありました。文書やレポートを作るには、テキストエディタ、Wiki、メモ、スクリーンショットなど、複数のツールを使い分けなければなりませんでした。この作業には時間がかかるうえ、出来上がった文書やレポートに含まれるデータやビジュアライゼーションは作成時点のまま更新されません。データが示す内容を最後まで説明しきれず、汎用的なダッシュボードやビジュアライゼーションを共有して、解釈を関係者に委ねるしかありませんでした。

## OpenSearch Dashboards Notebooks による解決方法

Notebooks は、この課題を解決するために作られました。Notebooks では、ライブデータとクエリに基づく充実したレポートを、対話的に、かつ共同で作成できます。レポートはセル (段落) 単位で構成し、各段落には Markdown、SQL や PPL のクエリ、ビジュアライゼーションを組み合わせられます。複数の期間 (タイムライン) を並べて表示できるので、データが示す内容を順を追って説明しやすくなります。作成したノートブックは PDF、PNG、または OpenSearch Dashboards のエンドポイントとして共有でき、OpenSearch Dashboards から直接最新の状態に更新できます。これにより、データに基づく探索や関係者との共同作業を進めやすくなります。今回のリリースでは、Notebooks を SQL / PPL クエリエンジン、レポートエンジン、OpenSearch Dashboards の API など、OpenSearch の他の機能やライブラリと連携させました。段落と Markdown のレンダリングには [nteract ライブラリ](https://nteract.io/) を使用しています。

## OpenSearch Dashboards Notebooks の使い方

まず、OpenSearch Dashboards で **Notebooks** を選択します。

### ステップ 1: ノートブックを作成する

1. **Create notebook** を選択し、内容がわかる名前を入力します。
2. **Create** を選択します。

ノートブックの名前変更、複製、削除を行うには **Actions** を選択します。

![](/images/feature-highlight-opensearch-dashboards-notebooks/8d8da2070dcf.gif)

### ステップ 2: 段落を追加する

段落は、データを説明するためのコードブロックとビジュアライゼーションを組み合わせたものです。

### コードブロックを追加する

コードブロックでは Markdown、SQL、PPL の各言語を使えます。

入力言語は、1 行目に `%[language type]` の形式で指定します。たとえば Markdown なら `%md`、SQL なら `%sql`、PPL なら `%ppl` と入力します。

### Markdown ブロックの例

```
%md
Add in text formatted in markdown.
```

![](/images/feature-highlight-opensearch-dashboards-notebooks/fae2b5ec7288.gif)

### SQL ブロックの例

```
%sql
Select * from opensearch_dashboards_sample_data_flights limit 20;
```

![](/images/feature-highlight-opensearch-dashboards-notebooks/9177040521b8.gif)

### PPL ブロックの例

```
%ppl
source=opensearch_dashboards_sample_data_logs | head 20
```

![](/images/feature-highlight-opensearch-dashboards-notebooks/9db061677614.gif)

### ビジュアライゼーションを追加する

1. ビジュアライゼーションを追加するには、**Add paragraph** を選択し、**Visualization** を選びます。
2. **Title** でビジュアライゼーションを選択し、日付の範囲を指定します。複数の期間を指定して、ビジュアライゼーションを比較することもできます。
3. 段落を実行して保存するには、**Run** を選択します。

![](https://opensearch.org/wp-content/uploads/2024/12/visualization_notebooks.gif)

### 段落に対する操作

段落に対しては、以下の操作を行えます。

- レポートの先頭に新しい段落を追加する
- レポートの末尾に新しい段落を追加する
- すべての段落を一度に実行する
- すべての段落の出力をクリアする
- すべての段落を削除する

![](/images/feature-highlight-opensearch-dashboards-notebooks/bf9e1def5a64.gif)

### サンプルノートブック

さまざまな用途を紹介する、以下のサンプルノートブックを用意しました。

- SQL を使って OpenSearch Dashboards のサンプルフライトデータをクエリする
- PPL を使って OpenSearch Dashboards のサンプル Web ログデータをクエリする
- PPL とビジュアライゼーションを使って、OpenSearch Dashboards のサンプル Web ログデータに対し、イベントの根本原因分析を試す

サンプルノートブックを追加するには、**Actions** を選択し、**Add sample notebooks** を選びます。

![](/images/feature-highlight-opensearch-dashboards-notebooks/3896a1c07bad.gif)

### レポートを作成する

ノートブックから PNG や PDF のレポートを作成できます。

1. 上部のメニューバーで **Reporting actions** を選択します。
2. **Download PDF** または **Download PNG** を選択できます。
    1. レポートはバックグラウンドで非同期に生成され、レポートのサイズによっては数分かかることがあります。ダウンロードの準備ができると通知が表示されます。
3. スケジュールに基づくレポートを作成するには、**Create report definition** を選択します。レポート定義の作成手順は、[レポート作成のドキュメント](https://opensearch.org/docs/dashboards/reporting/#create-reports-using-a-definition) を参照してください。
4. すべてのレポートを確認するには、**View all reports** を選択します。

![](/images/feature-highlight-opensearch-dashboards-notebooks/6fd4e489a7da.gif)

## コントリビュートするには

コントリビュートに興味がある方は、[GitHub issues](https://github.com/opensearch-project/dashboards-reports/issues) または [コミュニティフォーラム](https://discuss.opendistrocommunity.dev/) で連絡してください。正式なコントリビューションのガイドラインは [コントリビューションガイド](https://github.com/opensearch-project/dashboards-reports/blob/main/CONTRIBUTING.md) にまとめています。

## 謝辞

この機能に貢献してくれた [@ps48](https://github.com/ps48)、[@joshuali925](https://github.com/joshuali925)、[davidcui1225](https://github.com/davidcui1225)、[chloe-zh](https://github.com/chloe-zh)、[lvndc](https://github.com/lvndc) に感謝します。
