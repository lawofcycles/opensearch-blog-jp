---
title: "[翻訳] 履歴データとリアルタイムストリーミングに対する異常検出"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "anomalydetection", "dashboards"]
publication_name: "opensearch"
published: true
published_at: 2021-11-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/real-time-and-historical-ad/

異常検出を使うと、大量のログをさまざまな方法で分析できます。アプリケーション監視、イベント検出、不正検出のように、リアルタイムに検出する必要がある分析もあります。一方で、過去のデータを分析して傾向やパターンを把握し、根本原因を切り分けて再発を防ぐための分析もあります。OpenSearch の異常検出プラグインは、これまでもリアルタイムのストリーミングデータに対応していました。OpenSearch 1.1.0 では、新たに履歴データに対する異常検出に対応しました。履歴データとリアルタイムのユースケースは、組み合わせて使うことがよくあります。たとえば、リアルタイムで異常を見つけたあとに、過去に同じようなパターンがなかったかを履歴データで検出することがあります。逆に、まず過去のデータから異常を探し、そのあとでシステムをリアルタイムに監視するよう異常検出を設定することもあります。OpenSearch 1.1.0 では、異常検出の設定手順も新しい統合フローにまとまりました。このフローでは、一度設定した検出器 (detector) をリアルタイム分析と履歴分析の両方に使えます。本記事では、統合フローの各ステップを例に沿って説明します。

`service_1` というサービスのさまざまな性能メトリクスを格納する `service_1_metrics` というインデックスを考えます。`service_1_metrics` インデックスには `host`、`cpu_utilization`、`mem_utilization`、`timestamp` の各フィールドがあります。`host` はメトリクスを送ってきたホスト、`cpu_utilization` はそのホストが報告した現在の CPU 使用率 (%)、`mem_utilization` はそのホストが報告した現在のメモリ使用率 (%)、`timestamp` はメトリクスを収集した時刻です。ここでは、CPU 使用率とメモリ使用率のメトリクスに異常検出を設定したいとします。

ステップ 1 では、検出器の基本設定を定義します。検出器は個々の異常検出タスクのことで、クラスタ内で同時に複数の検出器を動かせます。検出器の設定項目は、検出器の名前と説明、データソースの詳細、検出器の間隔です。この例では `service_1_metrics` インデックスを選択します。必要に応じてデータフィルターを追加し、インデックス内で `host` が null のドキュメントを無視するといった前処理も加えられます。タイムスタンプフィールドには `timestamp` を指定します。「Operation settings」では、「Detector interval」の設定で結果を収集する頻度を調整できます。`service_1_metrics` が 1 分ごとに全ホストから結果を収集し、ホストごとに新しいドキュメントを 1 分ごとにインデックスしているとします。この場合、デフォルトの 10 分間隔で問題ありません。検出器はリアルタイムのソースデータを集約し、10 分ごとに異常検出の結果を出力します。

![](/images/real-time-and-historical-ad/97212a9d44f7.png)

ステップ 2 では、特徴量 (feature) やその他のモデル設定を行います。特徴量は検出器ごとに最大 5 つまで設定できます。この例では、CPU 使用率のメトリクスを分析する特徴量と、メモリ使用率のメトリクスを分析する特徴量の 2 つを作成します。「Categorical fields」では、ソースデータを分割するためのフィールドを任意で選択できます。たとえば `host` フィールドを選択すると、インデックス内で見つかった一意のホストごとに別々の異常検出結果が出力され、データをより細かく分析できます。カテゴリフィールドを選択しない場合は、すべてのデータが 1 つの時系列として扱われ、異常検出結果も 1 系列だけ出力されます。

選択が終わったら、「Preview anomalies」をクリックして、検出器がどのような結果を出すかを事前に確認することもできます。プレビューでは既存のソースデータをサンプリングし、サンプルの異常検出結果を出力します。

![](/images/real-time-and-historical-ad/b8ffe7cf0f28.png)

ステップ 3 では、検出器の作成と同時に実行する異常検出ジョブとして、リアルタイムと履歴のどちらを動かすかを選択します。履歴分析を選択した場合は、検出を行う日付範囲を設定できます。`service_1_metrics` インデックスにすでに 30 日分のデータがあるなら、過去 30 日間を対象に履歴分析を実行し、データ内で過去に異常が検出されるかを確認するとよいでしょう。

![](/images/real-time-and-historical-ad/eb77a0a0e9bd.png)

ステップ 4 では、前のステップで選択した内容を確認し、必要なら編集できます。「Create detector」をクリックすると検出器が作成され、選択したリアルタイム分析や履歴分析が開始されます。これらのジョブは、あとからいつでも開始・再開できます。

![](/images/real-time-and-historical-ad/2bca338c29ba.png)

作成後、リアルタイムの結果は「Real-time results」タブで、履歴の結果は「Historical analysis」タブで確認できます。「Detector configuration」タブには、既存のリアルタイムと履歴の異常検出ジョブが共通で使う設定が表示されます。

![](/images/real-time-and-historical-ad/fc228b4cec50.png)

履歴の結果を表示する画面はリアルタイムの結果の画面とほぼ同じですが、便利な機能がいくつか追加されています。

- 下図で赤く囲んだ「Modify historical analysis range」ボタンをクリックすると、新しい日付範囲を選択して履歴分析をいつでも実行し直せます。*この画面に保存・表示されるのは**最新の**履歴分析ジョブだけです。以前の実行とその異常検出結果は破棄されます。*

![](/images/real-time-and-historical-ad/31c0a6d3a2da.png)

- 履歴分析の実行中は、画面が自動的に更新され、途中までの結果が進捗バーと一緒に表示されます。検出ジョブが終わると、異常検出結果を拡大して確認できます。また、「Daily max」/「Weekly max」/「Monthly max」ボタンをクリックすると、その場で結果を集約できます。現時点で対応している集約は、anomaly grade の最大値だけです。

![](/images/real-time-and-historical-ad/2acee5fcd9b6.png)

![](/images/real-time-and-historical-ad/65060b7ac1b7.png)

1.1.0 では、Anomaly Detection Dashboards Plugin にほかにもいくつか変更が加わっています。

- 検出器の一覧画面に、履歴分析に関する列が追加されました。検出器に既存の履歴分析がある場合は「View results」リンクが表示され、クリックすると検出器の詳細画面の「Historical analysis」タブに移動します。

![](/images/real-time-and-historical-ad/cac8acd40676.png)

- サンプル検出器の画面は、新しい「Overview」画面に移りました。Overview 画面には、異常検出に関する概要情報も追加で表示されます。この画面には、サイドナビゲーションバーの「Anomaly detection」タイトルをクリックすればいつでも移動できます。

![](/images/real-time-and-historical-ad/e645ef5c8576.png)

## まとめ

本記事では、OpenSearch 1.1.0 でリリースされた 2 つの新機能を紹介しました。1 つは履歴データに対する異常検出で、もう 1 つは OpenSearch Dashboards の統合フローです。統合フローでは、一度設定するだけでリアルタイムデータと履歴データの両方で異常を検出できます。履歴データに対する異常検出を使うと、過去のデータの傾向やパターンを分析して把握できます。そこから得た知見は、より適切な意思決定や計画の改善に役立ち、アプリケーション全体の運用効率の向上につながります。

開発チームは、異常検出や機械学習の新機能を一緒に開発してくれるコントリビューターを歓迎しています。詳しくは GitHub リポジトリの [Anomaly Detection OpenSearch Plugin](https://github.com/opensearch-project/anomaly-detection) と [Anomaly Detection OpenSearch Dashboards Plugin](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin) を参照してください。
