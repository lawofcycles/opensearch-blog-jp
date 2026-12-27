---
title: "[翻訳] OpenSearch Dashboards の可視化に異常とアラートを重ねて表示する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dashboards", "alerting", "anomalydetection"]
publication_name: "opensearch"
published: true
published_at: 2023-08-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/alert-anomaly-visual/

うれしいお知らせがあります。

コミュニティで広く使われているダッシュボードからプラグインの機能を使えるようにする、という構想に向けて最初の一歩を踏み出しました。Anomaly Detection の detector 作成ワークフローと Alerting の monitor 作成ワークフローを、それぞれダッシュボード上の操作に組み込みました。2.9 より前は、ダッシュボードで見ている内容の詳細をユーザーが覚えておき、ダッシュボードを離れて Anomaly Detection プラグインや Alerting プラグインの画面に移動してから detector やアラートを作成する必要がありました。

今後はその必要がありません。特定の集計を使った OpenSearch Dashboards の折れ線グラフの可視化から、異常検知の detector や Alerting の monitor を直接作成できます。新しい detector や monitor/アラートを作成すると、設定した可視化の上に異常やアラートが重ねて表示されます。すでに detector や monitor を定義しているユーザーは、既存の detector や monitor を可視化に関連付けることもできます。関連付けを使うと、依存先のサービスのように、その可視化に直接は表示されていないサービスも追跡できます。

本記事では、Alerting プラグインや Anomaly Detection プラグインの画面を使わずに、保存済みの可視化から新しい異常検知の detector や Alerting の monitor を作成する方法と、既存の monitor や detector を可視化に追加する方法を説明します。すでに detector や monitor を設定している場合の関連付け方法も説明します。最後に、イベントが可視化の上にどのように重ねて表示されるかを紹介します。どのイベントがトリガーされたかを確認できるので、根本原因の分析を効率よく進められます。

## 用語

本記事で使う用語を以下にまとめます。

- *OpenSearch Dashboards の可視化 (visualization)* は、ダッシュボード内で定義された可視化です。
- *Anomaly Detection プラグイン* は、[Random Cut Forest (RCF) アルゴリズム](https://github.com/aws/random-cut-forest-by-aws) を使って集計データ内の異常を検出する、無料の OpenSearch プラグインです。RCF は、データセット内の異常なデータポイントを検出する教師なしアルゴリズムです。
- *Alerting プラグイン* は、OpenSearch のヘルス状態や機械が生成したログを監視し、アラートをトリガーするための無料の OpenSearch プラグインです。

## はじめに

この機能はデフォルトで有効になっています。無効にするには、**OpenSearch Dashboards** > **Stack Management** > **Advanced Settings** を開き、**Visualization** ペインにある **Enable plugin augmentation** をオフにします。作業を始める前に、以下を確認してください。

- OpenSearch と OpenSearch Dashboards のバージョン 2.9 以降をインストールしていること。[Install and upgrade OpenSearch](https://opensearch.org/docs/latest/install-and-configure/index/) を参照してください。
- Anomaly Detection プラグインと Alerting プラグインをインストールしていること。詳細は [Managing OpenSearch Dashboards plugins](https://opensearch.org/docs/latest/install-and-configure/install-dashboards/plugins/) を参照してください。
- ローカル環境を起動していること。OpenSearch Playground は読み取り専用なので、以降のチュートリアルの手順はローカル環境で実行してください。

現時点でサポートしているのは、y 軸のメトリクス集計 (count、average、max など) と x 軸の date histogram 集計だけです。

### 可視化から monitor や detector を作成する

可視化から新しい monitor や detector を作成するには、まず [ダッシュボードを保存](https://opensearch.org/docs/latest/dashboards/dashboard/index/#saving-dashboards) します。次に、**Options** ドロップダウンのコンテキストメニューから **Alerting** または **Anomaly Detection** を選択します。以下の画像に画面のスナップショットを示します。ヒントとして、固定のしきい値を使う場合 (CPU 使用率の急上昇、メモリ使用量、ディスク使用量を監視するメトリクスなど) は Alerting の monitor を作成し、それ以外の場合は異常検知の detector を作成してください。

![](/images/alert-anomaly-visual/4972bcf0d8e9.png)
*図 1: **Options** コンテキストメニューを表示したダッシュボードパネル*

Alerting と Anomaly Detection のどちらを選んでも、可視化のデータに基づいてアラートや異常に関する一部の情報が自動で入力されます。新しい monitor や detector を作成する代わりに、既存の monitor や detector を関連付けることもできます。以降のチュートリアルで、これらのワークフローを順に説明します。

### 可視化から detector を追加する

可視化に detector を追加する方法は、新しい detector を作成する方法と既存の detector を関連付ける方法の 2 つがあります。ユースケースに合う方を選んでください。以下の手順で両方の方法を説明します。

1. 可視化の Options ドロップダウンのコンテキストメニューから **Anomaly Detection** を選択します。以下の画像を参照してください。

![](/images/alert-anomaly-visual/anomaly-options-context-menu.png)
*図 2: **Anomaly Detection** コンテキストメニュー*

2. **Anomaly Detection** ドロップダウンのコンテキストメニューから **Add anomaly detector** を選択します。以下の画像を参照してください。

![](/images/alert-anomaly-visual/f2d8c4c5319f.png)
*図 3: **Add anomaly detector** コンテキストメニュー*

3. **Create new detector** または **Associate existing detector** を選択します。
    - 新しい detector を作成する場合は、**Detector details** と **Model Features** に必要な情報を入力します。
    - 既存の detector を関連付ける場合は、**Select detector to associate** のドロップダウンリストから detector を選択します。
4. 選んだ方法に応じて **Create detector** または **Associate detector** を選択し、detector を可視化に追加します。以下の画像を参照してください。

| Create detector | Associate detector |
|---|---|
| ![Create detector の画面](/images/alert-anomaly-visual/78fc4d036291.png) | ![既存の detector を関連付ける画面](/images/alert-anomaly-visual/526ccf30d78d.png) |

クラスタで Alerting プラグインが有効になっている場合は、異常検知の detector をもとに monitor を作成することもできます。detector の作成に成功すると成功通知のポップアップが表示されるので、そこで **Set up alerts** を選択します。Alerting の monitor の定義方法として、作成した異常検知の detector があらかじめ設定されます。

### 可視化から monitor を追加する

可視化に monitor を追加する方法は、新しい monitor を作成する方法と既存の monitor を関連付ける方法の 2 つがあります。ユースケースに合う方を選んでください。

1. 可視化の Options コンテキストメニューから **Alerting** を選択します。以下の画像を参照してください。

![](/images/alert-anomaly-visual/9dbc9e7bb366.png)
*図 4: **Alerting** コンテキストメニュー*

2. **Alerting** ドロップダウンのコンテキストメニューから **Add alerting monitor** を選択します。以下の画像を参照してください。

![](/images/alert-anomaly-visual/7f7d74022720.png)
*図 5: **Add alerting monitor** コンテキストメニュー*

3. **Create new monitor** または **Associate existing monitor** を選択します。
    - 新しい monitor を作成する場合は、**Monitor details** に必要な情報を入力します。
    - 既存の monitor を関連付ける場合は、**Select monitor to associate** のドロップダウンリストから monitor を選択します。
4. 選んだ方法に応じて **Create monitor** または **Associate monitor** を選択し、monitor を可視化に追加します。以下の画像を参照してください。

| Create monitor | Associate monitor |
|---|---|
| ![Create monitor の画面](/images/alert-anomaly-visual/85f54f8572bc.png) | ![Associate monitor の画面](/images/alert-anomaly-visual/db027a33fdb4.png) |

### イベントを表示する

monitor や detector を新しく作成した場合も既存のものを関連付けた場合も、選択した条件に基づいてダッシュボード上のイベントがトリガーされます。トリガー条件の詳細は **View Events** ページで確認できます。**View Events** メニューを開く方法は 2 つあります。可視化上のイベントを選択するか、可視化のコンテキストメニューから **View Events** を選択します。以下の画像を参照してください。

![](/images/alert-anomaly-visual/1c32b5fe17b3.png)
*図 6: **View events** コンテキストメニュー*

以下の画像のとおり、イベントのフライアウト (画面の端からスライドして表示されるパネル) は 2 つのセクションに分かれています。上のセクションには、ダッシュボード上の可視化と同じイベントの集計ビューと時間範囲で可視化が表示されます。フライアウトを更新すると、新しいデータを取得できます。下のセクションには、個々のイベントの詳細が表示されます。このセクションは、まずプラグイン (Anomaly Detection または Alerting) ごとに、次にそのプラグイン内の個々のリソース (異常検知の detector または Alerting の monitor) ごとに整理されています。このビューでは、どのプラグインリソースがイベントを生成したか、そのイベントがいつ生成されたかを確認できます。各プラグインリソースの名前の横には、そのリソースのイベントの総数が表示されます。特定のプラグインリソースや、そのリソースが生成したイベントの詳細を見るには、リソース名を選択します。新しいタブが開き、そのプラグインのリソースの詳細が表示されます。フライアウトの下部には時間範囲が固定で表示されるので、個々のイベントの時間的な関係を目で見て把握できます。

![](/images/alert-anomaly-visual/6d6a96a4fe82.png)
*図 7: Alerting の monitor と異常検知の detector の詳細、および折れ線グラフの可視化を表示したイベントのフライアウト*

この機能の開発は続けています。新しいコンポーネントを追加し、それらを共通コンポーネントとして提供することで、ユーザーが自分のアプリケーションでも使えるようにする予定です。また、以下の制限の解消にも取り組んでいます。

- 1 つの可視化に関連付けられるオブジェクトの数は 10 個までです。
- サポートしているのは、時系列データを含む折れ線グラフの可視化だけです。

今後のリリースで改善内容をお知らせする予定です。

## コミュニティへのフィードバックのお願い

OpenSearch Project では、この機能へのフィードバックを募集しています。Alerting と異常検知の可視化ワークフローについて、機能や使い勝手をどう改善できるかを教えてください。フィードバックは GitHub の [Alerting リポジトリ](https://github.com/opensearch-project/alerting-dashboards-plugin) または [Anomaly Detection リポジトリ](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin) に Issue として投稿してください。

この機能は多くの人の協力で実現しました。特に、以下のコントリビューターの尽力に感謝します。
[@lezzago](https://github.com/lezzago)、[@ohltyler](https://github.com/ohltyler)、[@amitgalitz](https://github.com/amitgalitz)、[@jackiehanyang](https://github.com/jackiehanyang)、[@xeniatup](https://github.com/xeniatup)、[@kamingleung](https://github.com/kamingleung)、[@KrooshalUX](https://github.com/KrooshalUX)、[@joshuarrrr](https://github.com/joshuarrrr)、[@ashwin-pc](https://github.com/ashwin-pc)、[@vagimeli](https://github.com/vagimeli)、[@brijos](https://github.com/brijos)

## 関連リソース

この機能の詳細は、以下の OpenSearch ドキュメントを参照してください。

- [Alerting visualizations and dashboards](https://opensearch.org/docs/latest/observing-your-data/alerting/dashboards-alerting/)
- [Anomaly detection visualizations and dashboards](https://opensearch.org/docs/latest/observing-your-data/ad/dashboards-anomaly-detection/)
