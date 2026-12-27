---
title: "[翻訳] Open Distro for Elasticsearch 1.7.0 でリアルタイム異常検知が利用可能に"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "anomalydetection", "opendistro", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2020-05-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/real-time-anomaly-detection-is-now-available-in-open-distro-for-elasticsearch-1-7-0/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

今回の [リリース](https://opendistro.github.io/for-elasticsearch/blog/odfe-updates/2020/05/Open-Distro-for-Elasticsearch-1.7.0-released/) で、ストリーミングアプリケーション向けのリアルタイム [異常検知](https://github.com/opendistro-for-elasticsearch/anomaly-detection) 機能が一般提供 (GA) になりました。プレビュー版にフィードバックを寄せてくださったコミュニティの皆さんに感謝します。異常検知機能は、教師なしアルゴリズムである [RCF](https://github.com/aws/random-cut-forest-by-aws) (Random Cut Forest) をベースにしています。RCF はライブデータから異常を検出し、問題が発生していく過程をリアルタイムに捉えます。RCF は長年の学術研究と産業界での研究に基づいた、実績のあるアルゴリズムです。データサイエンスのコミュニティに広く役立ててもらえるよう、オープンソースの RCF ライブラリも一般提供を開始しました。

異常検知の設計で重視したことの 1 つは、軽量にすることです。アプリケーションのワークロードを処理しているシステムリソースに負荷をかけないようにするためです。異常検知モデルの計算は Elasticsearch クラスタのノード間に分散されるので、スケーラビリティが高く、機械学習専用のノードも必要ありません。異常検知のシステム設計と RCF アルゴリズムの詳細は、過去に公開した記事 [Real-time Anomaly Detection in Open Distro for Elasticsearch](https://opendistro.github.io/for-elasticsearch/blog/odfe-updates/2019/11/real-time-anomaly-detection-in-open-distro-for-elasticsearch/) と [Random Cut Forests](https://opendistro.github.io/for-elasticsearch/blog/odfe-updates/2019/11/random-cut-forests/) を参照してください。

異常検知用の新しい [Kibana ユーザーインターフェイス](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin) を使えば、機械学習の知識がないユーザーでもこの機能を簡単に利用できます。可視化が充実しているので、どのデータポイントが異常の原因になったのかを簡単に見つけられます。このプラグインは Open Distro for Elasticsearch の [Alerting](https://github.com/opendistro-for-elasticsearch/alerting) と連携しており、異常が検出されるとサポート対象のさまざまなチャネルでユーザーに通知します。

図 1: 新しい異常検知ダッシュボード

図 2: 異常検知の結果ビュー
