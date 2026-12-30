---
title: "[翻訳] パートナー紹介: Hidora なら OpenSearch をワンクリックでインストールできる"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "paas", "cloud", "logstash"]
publication_name: "opensearch"
published: true
published_at: 2022-02-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/partner-hidora/

## Hidora について

[Hidora](https://hidora.io/) は、あらゆる規模の企業向けのカスタムソリューションの提供を専門としています。効率的で安全かつスケーラブルなクラウドホスティングを、自社の要件に合わせて使いたい場合は、Hidora Cloud Hosting Solutions が適しています。プランは複数あり、それぞれ要件に応じてスケールできるので、自社に最適なものを選べます。Hidora の PaaS を使えば、開発者は DevOps の考え方に沿って、数分でアプリケーションをホストできます。

## OpenSearch のホスティングに Hidora を選ぶ理由

Hidora はパートナーの Jelastic と協力し、OpenSearch スタックのデプロイを細部まで作り込みました。現在提供しているバージョンは 1.2.3 です。再デプロイ機能を使えば、アップデートも簡単に行えます。OpenSearch クラスターのスケール、ストレージの拡張、ノードの追加は数秒で完了します。

## トポロジーウィザードでワンクリックインストール

カスタマイズ用の画面で、クラスターの構成を定義できます。

![](/images/partner-hidora/cbd13fd930ac.png)

- OpenSearch Dashboards と Logstash を有効にするかどうかを選ぶ
- OpenSearch クラスターに作成するノード数を決める
- パブリック IPv4 または IPv6 を割り当てるか、Shared Load Balancer (SLB) 経由でアクセスを管理する
- Cloudlet の割り当てをリアルタイムに変更して、ノードのリソースをスケールする

作成された OpenSearch ノードは、環境内のノード間の内部通信にポート *9200* を、Shared Load Balancer 経由の外部サービスからの接続にポート *4848* を使います。どちらの場合も HTTP Basic 認証を使います (パスワードは **Reset Password** ボタンでリセットできます)。

![](/images/partner-hidora/54e87fcb8da2.png)

コンポーネント間の接続設定はすべて自動で行われます。手動で設定する必要はなく、作成後すぐに使い始められます。OpenSearch Dashboards には、OpenSearch ノードと同じ認証情報でアクセスできます。

![](/images/partner-hidora/3aa278ca213d.png)

## ワンクリックで導入できる Beat エージェントのアドオン

すでに Hidora でアプリケーションをホストしていて、それを OpenSearch で監視したい場合もあるでしょう。Hidora には、エージェントをワンクリックでデプロイし、ログとメトリクスを OpenSearch スタックに送るアドオンがあります。これを使えば、環境にオブザーバビリティを簡単に取り入れられます。

![](/images/partner-hidora/d558630c7ca7.png)

## Logstash パイプラインの管理

Logstash の設定は、組み込みのファイルエクスプローラーで簡単に管理できます。FTP アドオンをデプロイして、設定管理をさらに便利にすることもできます。

![](/images/partner-hidora/1d804eed9909.png)

## 環境の監視機能を内蔵

プラットフォームに組み込まれた監視機能でクラスターの状態を確認できます。リソースが不足したときにはアラートも届きます。

![](/images/partner-hidora/bbf308599bc1.png)

## さらに踏み込んだ使い方

Hidora では、プラットフォームへの安全な SSH アクセスを提供しています。カスタムの Docker イメージを使ってクラスターを細かく調整することもできます。OpenSearch スタックでは、ほかの認定テンプレートと同じく、管理ダッシュボードのファイルマネージャー、Web SSH、管理ダッシュボードのログビューアーなどの機能をすべて使えます。

![](/images/partner-hidora/da1e39ed6cbe.png)

## Data Prepper による APM に対応予定

Hidora の OpenSearch サービスの次のバージョンでは、Data Prepper を使ったオブザーバビリティ機能と、OpenTelemetry 標準に対応したトレース分析が加わります。これまでと同じく、ウィザードからワンクリックでデプロイできます。

## 従量課金

Hidora の料金体系は、ほかのクラウドベンダーとは異なります。Hidora では、実際に使った分だけを支払います。

たとえば 16 GB の RAM を持つサーバーを作成し、アプリケーションが 2 GB のメモリしか使っていない場合、支払いは 2 GB 分だけです。

負荷のピーク時には Hidora がアプリケーションにリソースを追加で割り当て、不要になったら回収します。

![](/images/partner-hidora/e787aaea5ef7.png)

## スイスでホスティング

Hidora のデータセンターは、ISO9001、ISO27001、ISAE3402、PCI DSS の認証を受けた SafeHost のデータセンター内にあり、洪水、土砂崩れ、地震のリスクがきわめて低い場所にあります。スイスはデータプライバシー法があるため、機密性の面でもデータの保管先として最適な国の 1 つです。

OpenSearch Swiss Cloud サービスに興味がある方は、この非常に高速なソリューションを試して、今日から環境をデプロイしてみてください。

[Hidora.io の OpenSearch Swiss Cloud](https://hidora.io/services/opensearch-swiss-cloud/)
