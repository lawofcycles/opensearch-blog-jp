---
title: "[翻訳] リリース紹介: OpenSearch Playground"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "demo", "kubernetes"]
publication_name: "opensearch"
published: true
published_at: 2022-10-03
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-playground/

OpenSearch と OpenSearch Dashboards のライブデモ環境を公開しました。OpenSearch Playground を使うと、既存ユーザーも導入を検討中のユーザーも、何もインストールやダウンロードをせずに OpenSearch と OpenSearch Dashboards の機能を 1 か所で試せます。OpenSearch Playground には [playground.opensearch.org](https://playground.opensearch.org/) からアクセスできます。

## OpenSearch Playground でできること

OpenSearch Playground の最初のバージョンでは、匿名の read-only アクセスを提供しています。新機能を試したり、あらかじめ用意されたサンプルデータを見て回ったりできます。自分の環境に OpenSearch や OpenSearch Dashboards をインストール・設定しなくても、サンプルのダッシュボード、データの可視化、データソースを操作できます。また、自分のインスタンスにインストールや設定をしなくても、デモデータにクエリを投げたり、異常検知やオブザーバビリティといったプラグインの機能を評価したりできます。

**例: 異常検知のダッシュボード**

![](/images/opensearch-playground/f51bf79f7b76.png)

**例: オブザーバビリティのダッシュボード**

![](/images/opensearch-playground/6f88d3c91dd1.png)

## OpenSearch Playground の仕組み

大まかに言うと、OpenSearch Playground は AWS EKS (Elastic Kubernetes Service) 上でホストされた OpenSearch と OpenSearch Dashboards のデプロイメントです。[OpenSearch-helm-charts](https://github.com/opensearch-project/helm-charts) でデプロイし、[playground.opensearch.org](https://playground.opensearch.org/app/home) で一般公開しています。OpenSearch と OpenSearch Dashboards のログは [fluent bit](https://github.com/opensearch-project/dashboards-anywhere/blob/main/config/playground/metrics/fluent-bit/fluent-bit.yaml) で取り込み、[Alerting プラグイン](https://opensearch.org/docs/latest/monitoring-plugins/alerting/index/)でサイトの死活を監視して、サイトが停止したらアラートを発報します。OpenSearch Playground は OpenSearch の新しいリリースが出るたびに更新します。

**アーキテクチャの概要図**

![](/images/opensearch-playground/abf611aa519b.png)

チームが OpenSearch Playground をどのように構築したかについては、より詳しい設計の解説を今後の記事で紹介する予定です。それまでの間は、[GitHub の提案](https://github.com/opensearch-project/dashboards-anywhere/issues/9)で詳細を確認できます。

## 今後の予定

今回の OpenSearch Playground の公開で、read-only 権限でリアルタイムに操作を体験できるデモサイトを作るという短期目標は達成しました。ただし、ここで終わりではありません。現在取り組んでいる長期目標は以下のとおりです。

- ユーザーごとのセッション: GitHub ログインによるユーザー認証を追加し、個々のユーザーがより自由に試行錯誤できるようにしたいと考えています。これにより、編集内容の保持や保存など、評価中のユーザーが使える機能が増え、利用の流れを最初から最後まで体験できるようになります。
- ランディング体験の改善: 新機能、特定のユースケース、開発中の実験的機能をユーザーに案内するランディング体験を追加したいと考えています。新しいユーザーは、案内に沿ってデモを体験できるようになります。
- デモ、データ、ユースケースの拡充: デモデータ、ダッシュボード、可視化、厳選した体験コンテンツを追加し、OpenSearch Project が対応するユースケースの幅をよりわかりやすく示したいと考えています。
- パートナーの紹介: OpenSearch.org の [Partners ページ](https://opensearch.org/partners)と同様に、OpenSearch Playground 内でパートナーを直接紹介し、リンクを掲載したいと考えています。これにより、評価中のユーザーやコミュニティメンバーに、コミュニティやパートナーのプロジェクトをさらに知ってもらえます。

OpenSearch Playground の公開バックログを [GitHub](https://github.com/opensearch-project/dashboards-anywhere/projects/1) に作成しました。このテーマに興味があり、自分の知識を実践で活かしたい方は、ぜひ [**dashboards-anywhere**](https://github.com/opensearch-project/dashboards-anywhere) リポジトリへのコントリビュートを検討してください。

## ご要望をお聞かせください

この環境には今後も機能を追加していきます。ご要望があればお知らせください。

![](/images/opensearch-playground/d61f67228ad6.png =120x)
