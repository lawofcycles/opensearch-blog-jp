---
title: "[翻訳] TSVB と Vega で複数のデータソースのデータを可視化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "vega", "visualization"]
publication_name: "opensearch"
published: true
published_at: 2024-06-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/vega-tsvb-mds-visualizations/

## はじめに

[複数データソース](https://opensearch.org/blog/multiple-data-source/)機能を使うと、複数の OpenSearch クラスタのデータを可視化できます。これまでは一部の可視化タイプしか対応していませんでしたが、OpenSearch Dashboards 2.13 と 2.14 のリリースで、複数データソース機能が [Vega](https://opensearch.org/docs/latest/dashboards/visualize/vega/) と [Time-Series Visual Builder (TSVB)](https://opensearch.org/docs/latest/dashboards/visualize/viz-index/#tsvb) の可視化タイプにも対応しました。

本記事では、OpenSearch Dashboards でこれらの可視化タイプを使い、複数のデータソースのデータを可視化する方法を紹介します。

## TSVB と Vega とは

TSVB は、詳細な時系列の可視化を作成するためのデータ可視化ツールです。主な特徴は、インデックスのデータに基づいて特定の時点にアノテーション (マーカー) を付けられることで、これにより複数のインデックスのデータを関連付けて表示できます。時系列の可視化に加えて、TSVB にはエリア、折れ線、メトリクス、ゲージ、Markdown、データテーブルのパネルがあります。OpenSearch Dashboards 2.14 以降では、可視化ごとにデータソースを選択できます。

[Vega](https://vega.github.io/vega/) と [Vega-Lite](https://vega.github.io/vega-lite/) は、OpenSearch のデータと [Vega のデータ](https://vega.github.io/vega/docs/data/)を使って独自のデータ可視化を作成する、オープンソースの宣言的な可視化ツールです。OpenSearch のクエリを直接書くことに慣れた上級者向けのツールです。OpenSearch Dashboards 2.13 以降では、OpenSearch のクエリごとに `data_source_name` を指定できます。

## 複数データソースから TSVB の可視化を作成する

作業を始める前に、`opensearch_dashboards.yml` ファイルで以下の設定が有効になっていることを確認してください。

```yaml:opensearch_dashboards.yml
data_source.enabled: true
vis_type_timeseries.enabled: true
```

### ステップ 1: データソースを設定して接続する

OpenSearch Dashboards を開き、以下の手順で行います。

1. 左側のメニューから **Dashboards Management** を選択します。
2. **Data sources** を選択し、**Create data source** ボタンを選択します。
3. **Create data source** ページで、以下の GIF のように接続情報とエンドポイント URL を入力します。

![](/images/vega-tsvb-mds-visualizations/4515a4e3562c.gif)

4. **Home page** で **Add sample data** を選択します。**Data source** で作成したデータソースを選び、以下の画像のように **Sample web logs** データセットの **Add data** ボタンを選択します。

![](/images/vega-tsvb-mds-visualizations/4d4dbc2e19c8.png)

これで設定は完了です。データの可視化を始められます。

### ステップ 2: 可視化を作成する

以下の手順で可視化を作成します。

1. 左側のメニューから **Visualize** を選択します。
2. **Visualizations** ページで **Create Visualization** を選択し、以下の画像のようにポップアップウィンドウで **TSVB** を選択します。

![](/images/vega-tsvb-mds-visualizations/023046a49a41.png)

![](/images/vega-tsvb-mds-visualizations/fad99e3b4760.png)

3. 続けてデータソースを指定します。

### ステップ 3: データを指定する

TSVB の可視化を作成すると、デフォルトのインデックスパターンに基づいてデータが表示されることがあります。インデックスパターンを変更したり、その他の設定を行ったりするには、以下の手順で可視化をカスタマイズします。

1. **Panel options** を選択します。
2. **Data source** で、データを取得する OpenSearch クラスタを選択します。ここでは作成したデータソースを選びます。
3. **Index name** に `opensearch_dashboards_sample_data_logs` を入力します。
4. **Time field** で `@timestamp` を選択します。この設定で、可視化を描画する時間範囲の基準となるフィールドを指定します。

以下の GIF に、この手順の操作を示します。

![](/images/vega-tsvb-mds-visualizations/34944b78e342.gif)

以下の画像に、出力された TSVB の可視化を示します。

![](/images/vega-tsvb-mds-visualizations/4d4dbc2e19c8.png)

### ステップ 4: アノテーションを追加する

アノテーションを使うと、時系列の可視化データ上にマーカーを配置できます。以下の手順で可視化にアノテーションを付けます。

1. ページ左上の **Time Series** を選択します。
2. **Annotations** タブを選択し、**Add data source** を選択します。
3. **Index name** フィールドに対象のインデックスを指定します。ここでは前の手順と同じインデックス `opensearch_dashboards_sample_data_logs` を引き続き使います。
4. **Time field** で `@timestamp` を選択します。
5. **Fields** に `timestamp` を入力します。
6. **Row template** に `timestamp` を入力します。

以下の画像のように、可視化が自動で更新されてアノテーションが表示されます。

![](/images/vega-tsvb-mds-visualizations/64af8113d864.png)

## 複数データソースから Vega の可視化を作成する

作業を始める前に、`opensearch_dashboards.yml` ファイルで以下の設定が有効になっていることを確認してください。

```yaml:opensearch_dashboards.yml
data_source.enabled: true
vis_type_vega.enabled: true
```

### ステップ 1: データソースを設定して接続する

OpenSearch Dashboards を開き、以下の手順で行います。

1. 左側のメニューから **Dashboards Management** を選択します。
2. **Data sources** を選択し、**Create data source** ボタンを選択します。
3. **Create data source** ページで、以下の GIF のように接続情報とエンドポイント URL を入力します。

![](/images/vega-tsvb-mds-visualizations/61e37981037b.gif)

4. **Home page** で **Add sample data** を選択します。**Data source** で作成したデータソースを選び、**Sample web logs** データセットの **Add data** ボタンを選択します。

これで設定は完了です。データの可視化を始められます。

### ステップ 2: 可視化を作成する

1. 左側のメニューから **Visualize** を選択します。
2. **Visualizations** ページで **Create Visualization** を選択し、以下の画像のようにポップアップウィンドウで **Vega** を選択します。

![](/images/vega-tsvb-mds-visualizations/6bf7d7f4d61f.png)

![](/images/vega-tsvb-mds-visualizations/04413a8310bf.png)

### ステップ 3: Vega の仕様を追加する

1. `data_source_name` に作成したデータソースが指定されていることを確認します。
2. 以下の Vega の仕様をコピーします。

```
{
  $schema: https://vega.github.io/schema/vega-lite/v5.json
  data: {
    url: {
      %context%: true
      %timefield%: @timestamp
      index: opensearch_dashboards_sample_data_logs
      data_source_name: YOUR_DATA_SOURCE_TITLE
      body: {
        aggs: {
          1: {
            date_histogram: {
              field: @timestamp
              fixed_interval: 3h
              time_zone: America/Los_Angeles
              min_doc_count: 1
            }
            aggs: {
              2: {
                avg: {
                  field: bytes
                }
              }
            }
          }
        }
        size: 0
      }
    }
    format: {
      property: aggregations.1.buckets
    }
  }
  transform: [
    {
      calculate: datum.key
      as: timestamp
    }
    {
      calculate: datum[2].value
      as: bytes
    }
  ]
  layer: [
    {
      mark: {
        type: line
      }
    }
    {
      mark: {
        type: circle
        tooltip: true
      }
    }
  ]
  encoding: {
    x: {
      field: timestamp
      type: temporal
      axis: {
        title: @timestamp
      }
    }
    y: {
      field: bytes
      type: quantitative
      axis: {
        title: Average bytes
      }
    }
    color: {
      datum: Average bytes
      type: nominal
    }
  }
}
```

3. 右下の **Update** ボタンを選択すると、以下の GIF のようにデータが可視化されます。

![](/images/vega-tsvb-mds-visualizations/0aae363b5692.gif)

## まとめ

本記事では、複数のデータソースから TSVB と Vega の可視化を作成する方法を紹介しました。データの可視化の幅がこれまで以上に広がります。この機能を使ってみた感想は、OpenSearch Project の複数データソースチームにフィードバックとしてお寄せください。チームへの連絡先は [OpenSearch フォーラムのフィードバック用トピック](https://forum.opensearch.org/t/feedback-multiple-data-sources-support-for-tsvb-and-vega/19598)です。
