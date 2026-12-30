---
title: "[翻訳] OpenSearch Dashboards で ML モデルのステータスを確認できるようになりました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "dashboards", "mlcommons"]
publication_name: "opensearch"
published: true
published_at: 2023-04-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/ml-deployment-status/

[OpenSearch 2.6](https://opensearch.org/blog/introducing-opensearch-2-6/) より前のバージョンでは、OpenSearch にデプロイした機械学習 (ML) モデルのステータスを確認する手段は [ML Commons Profile API](https://opensearch.org/docs/latest/ml-commons-plugin/api/#profile) しかありませんでした。Profile API は ML ノードごとに整理したデータを返しますが、そのレスポンスからは、ある ML ノードにデプロイされた特定のモデルのステータスまでは分かりませんでした。

ML チームは、OpenSearch Dashboards で利用できる最初の ML 機能として、[デプロイ済みモデルダッシュボード](https://opensearch.org/docs/latest/ml-commons-plugin/ml-dashboard/#deployed-models-dashboard)を試験的機能としてリリースしました。デプロイ済みモデルダッシュボードを使うと、クラスタ内の各 ML ノードで、デプロイ済みの各モデルが応答しているかどうかを確認できます。

## デプロイ済み ML モデルのステータスをモデル単位で確認する

デプロイ済みモデルダッシュボードは、以下の画像のように OpenSearch Dashboards の **Machine Learning** セクションにあります。

![](/images/ml-deployment-status/da0fd1eb10d5.png)

デプロイ済みモデルダッシュボードには、デプロイ済みモデルについて以下の情報が表示されます。

- **Name**: アップロード時に付けたモデルの名前。
- **Status**: モデルが応答しているノードの数。
  - すべてのノードが応答している場合、ステータスは **Green** になります。
  - 一部のノードだけが応答している場合、ステータスは **Yellow** になります。
  - どのノードも応答していない場合、ステータスは **Red** になります。
- **Model ID**: モデルの ID。

モデルの応答状況をさらに詳しく確認したい場合は、**View status details** を選択します。以下の画像のように、モデルが配置された ML ノードごとの詳細ビューが表示されます。

![](/images/ml-deployment-status/1f8bca9e8066.png)

詳細ビューがあれば、Profile API を手動で呼び出し、複雑なレスポンスを読み解いてどの ML ノードが応答しているかを調べる必要はありません。詳細ビューには、応答している ML ノードと応答していない ML ノードが Node ID 付きで表示されるので、デプロイ時の問題を調査するときに役立ちます。

## モデルの絞り込みと検索を簡単にする

多数のモデルをデプロイしていると、Profile API で目的のモデルを探すのは手間がかかります。デプロイ済みモデルダッシュボードでは、デプロイ済みの全モデルを以下の項目で検索、絞り込みできます。

- モデル名
- モデル ID
- モデルのステータス

さらに、デプロイ済みモデルダッシュボードは、選択した間隔でデータを自動更新できます。更新間隔を設定するには、以下の画像のように **Clock** アイコンを選択し、更新間隔を指定してから **Start** を選択します。

![](/images/ml-deployment-status/c0469ecefca0.gif)

## 今後の予定

OpenSearch Dashboards の ML 機能は試験的機能なので、本番環境では使用しないでください。機能を試してみたい場合は、[Enabling ML in Dashboards](https://opensearch.org/docs/latest/ml-commons-plugin/ml-dashboard/#enabling-ml-in-dashboards) を参照するか、[ML OpenSearch Dashboard Playground](https://ml.playground.opensearch.org/app/ml-commons-dashboards/overview) にアクセスしてください。

デプロイ済みモデルダッシュボードの最新情報の確認やフィードバックの投稿は、[OpenSearch Forum のディスカッション](https://forum.opensearch.org/t/feedback-ml-commons-ml-model-health-dashboard-for-admins-experimental-release/12494)で受け付けています。
