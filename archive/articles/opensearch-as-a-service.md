---
title: "[翻訳] パートナー紹介: Virtuozzo DevOps PaaS で OpenSearch をサービスとして提供する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "paas", "cloud", "logstash"]
publication_name: "opensearch"
published: true
published_at: 2022-01-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-as-a-service/

Platform as a Service (PaaS) の大きな利点の 1 つは、サービスプロバイダーとエンドユーザーの双方にとって柔軟性が高いことです。PaaS を使えば、どのようなアプリケーションでもサービスとして提供できます。このたび、[Virtuozzo DevOps PaaS](https://www.virtuozzo.com/devops-platform-as-a-service/) ソリューションで利用できる認定コンテナに、新たに [OpenSearch](https://opensearch.org/) が加わりました。

OpenSearch は、コミュニティ主導のオープンソースの検索エンジンです。Web サイトの検索、アプリケーションの監視、データの集約と分析に使えます。

OpenSearch は安全で高品質な検索・分析スイートで、機能の変更や追加も簡単に行えます。そして今回、Virtuozzo DevOps PaaS を使って、自動クラスタリング付きで簡単にデプロイできるようになりました。

Virtuozzo DevOps PaaS は、Virtuozzo の一部門である Jelastic が提供しています。本記事では、OpenSearch の概要、自動クラスタリングを使ったデプロイ方法、使い始める方法を紹介します。

## OpenSearch クラスターの構成要素

Virtuozzo DevOps PaaS の OpenSearch クラスターは、以下の構成要素を 1 つの自動クラスタリングソリューションにまとめたものです。

- **[OpenSearch](https://docs.jelastic.com/opensearch-cluster/#opensearch)**: 分散型でマルチテナントに対応した全文検索を提供するオープンソースの検索エンジン
- **[OpenSearch Dashboards](https://docs.jelastic.com/opensearch-cluster/#opensearch-dashboards)** (オプション): OpenSearch ノードに保存されたデータを可視化するツール (Kibana 7.10.2 から派生)
- **[Logstash](https://docs.jelastic.com/opensearch-cluster/#logstash)** (オプション): データ処理を担うツール
- **[Beats](https://docs.jelastic.com/opensearch-cluster/#beats-add-on)** (オプション): アドオンとしてインストールできる単機能のデータシッパー。クライアントノードから Logstash または OpenSearch にデータを送信する

この構成では、**Beats** のデータシッパーがクライアントノードでデータを収集して **Logstash** に送り、Logstash が必要な変換を行ったうえで **OpenSearch** に保存します。**OpenSearch Dashboards** は補助的な可視化ツールです。

![](/images/opensearch-as-a-service/9e83a8d2bd68.png)

## OpenSearch クラスターのインストール

Virtuozzo DevOps PaaS での OpenSearch クラスターの作成は、手順が単純で、すべて自動化されています。作成は[トポロジーウィザード](https://docs.jelastic.com/setting-up-environment/)から直接行えます。

**NoSQL database** セクションで **OpenSearch** スタックを選択します。[自動クラスタリング](https://docs.jelastic.com/auto-clustering/)はデフォルトで有効になっており、必要な設定が自動で行われます。

![](/images/opensearch-as-a-service/a570fdcc148e.png)

対応するオプションを有効にすれば、**OpenSearch Dashboards** と **Logstash** も追加できます。

DevOps PaaS で利用できる OpenSearch の構成要素の詳細は、[OpenSearch Cluster のドキュメント](https://docs.jelastic.com/opensearch-cluster/)を参照してください。

## 始めてみませんか

高性能で管理しやすい OpenSearch クラスターが必要な場合は、[Virtuozzo DevOps PaaS のサービスプロバイダー](https://jelastic.cloud/)のいずれかで試してみてください。

OpenSearch クラスターをはじめ、さまざまな形態の PaaS を自社の顧客にサービスとして提供することに関心があれば、ぜひお手伝いさせてください。詳しくは[こちらからお問い合わせください](https://www.virtuozzo.com/company/contact/)。
