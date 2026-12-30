---
title: "[翻訳] OpenSearch Project ニュースレター Volume 1, Issue 2"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "community"]
publication_name: "opensearch"
published: true
published_at: 2023-03-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/newsletter/

OpenSearch Project のニュースレターをお届けします。このニュースレターは毎月配信しており、OpenSearch の最新ニュース、コミュニティから寄せられたコンテンツ、今後のイベントなどを紹介しています。

![](/images/opensearch-newsletter/80286f62bd8a.png)

## 最新情報

[OpenSearch 2.6 がリリースされました!](https://opensearch.org/blog/introducing-opensearch-2-6/) OpenSearch 2.6.0 が利用可能になりました。このリリースでは OpenTelemetry の標準に沿った新しいデータスキーマが加わり、アナリティクスやオブザーバビリティのユースケースで今後さまざまな機能を提供するための土台になります。ほかにも、インデックス管理の改善、セキュリティ分析ワークロードでの脅威検出の強化、可視化ツールや機械学習 (ML) モデルなどへの機能追加が含まれています。

[OpenSearch フォーラムのリーダーボードが公開されました!](https://forum.opensearch.org/leaderboard?sc_channel=sm&sc_campaign=Open_Source&sc_publisher=LINKEDIN&sc_geo=GLOBAL&sc_outcome=awareness&trk=opensearchproject) OpenSearch フォーラムにリーダーボードができました。用意してくれたコミュニティマネージャーの [Kris Freedain](https://www.linkedin.com/in/krisfreedain/) に感謝します。フォーラムへの訪問、「いいね」、投稿など、コミュニティでの活動に応じてポイントが付与されます。

[Data Prepper 2.1.0 がリリースされました!](https://opensearch.org/blog/Announcing-Data-Prepper-2.1.0/) Data Prepper 2.1.0 の[ダウンロード](https://opensearch.org/downloads.html#data-prepper)が可能になりました。このリリースでは Data Prepper にいくつかの新機能が加わり、メンテナーによって安定性とパフォーマンスも改善されています。新機能の多くは、GitHub の Issue やプルリクエストという形でコミュニティから寄せられたものです。

## コミュニティのブログ

[**Text search vs. Vector search: Better together?**](https://towardsdatascience.com/text-search-vs-vector-search-better-together-3bd48eb6132a) OpenSearch でハイブリッド検索の仕組みを構築し、テキスト検索とベクトル検索それぞれの長所を活かす方法を解説しています。

[**Top 8 Open-Source Observability & Testing Tools**](https://medium.com/kubeshop-i/top-8-open-source-observability-testing-tools-9341a361a634) [Tracetest.io](https://tracetest.io/) のシニアデベロッパーである Adnan Rahić が、オブザーバビリティとテストの両方に使える強力なオープンソースツールをまとめています。Tracetest.io は OpenSearch Project のパートナーです。

[**AWS: Why We Support Sustainable Open Source**](https://thenewstack.io/aws-why-we-support-sustainable-open-source/) AWS のオープンソース戦略責任者である David Nalley が、AWS がオープンソースに貢献し、持続可能なオープンソースソフトウェアを支援する理由を説明しています。

[**How to handle serverful resources when using ephemeral environments**](https://theburningmonk.com/2023/02/how-to-handle-serverful-resources-when-using-ephemeral-environments/) サーバーレスアーキテクチャが RDS や OpenSearch のようなサーバーを持つリソースに依存していると、一時的な環境 (ephemeral environment) を使うのが難しくなることがあります。AWS Serverless Hero の Yan が、この問題をどう扱うかを解説しています。

[**OpenSearch Community Q1 Survey Results.**](https://opensearch.org/blog/q1-survey-results/) 四半期ごとに実施しているコミュニティアンケートの第 1 四半期の結果で、OpenSearch は高い評価を得ました。ネットプロモータースコア (NPS) は 57.8、UX 健全性スコアは 77.2 でした。アンケートの全結果と分析は最新のブログ記事を参照してください。

## RFC (Request For Comments)

- [Search Pipeline RFC](https://forum.opensearch.org/t/rfc-search-pipelines/12099/2)
- [ML Model Health Dashboard RFC](https://forum.opensearch.org/t/feedback-ml-commons-ml-model-health-dashboard-for-admins-experimental-release/12494/2)
- [Standard Search Logging Metrics and Data Reuse For Relevance](https://forum.opensearch.org/t/rfc-standard-search-logging-metrics-and-data-reuse-for-relevance/12212/3)

## 今後のイベント

[**FOSS Backstage、2023 年 3 月 13 日〜14 日**](https://23.foss-backstage.de/) FOSS Backstage に参加される方は、コミュニティマネージャーの [Kris Freedain](https://twitter.com/KrisFreedain) またはプロダクトマーケティングマネージャーの [James McIntyre](mailto:jamtyre@amazon.com) に連絡してください。コミュニティづくりやオープンソースについて話す時間を喜んで設けます。

**[DevRelCon Yokohama](https://yokohama-2023.devrelcon.dev/)、2023 年 3 月 10 日〜11 日** OpenSearch のデベロッパーアドボケイトである [David Tippett](https://twitter.com/dtaivpp) が、3 月 11 日に DevRelCon Yokohama で「Advocating in the Open」と題して登壇します。

**[KubeCon](https://events.linuxfoundation.org/kubecon-cloudnativecon-europe/) + CloudNativeCon Europe、2023 年 4 月 18 日〜21 日** [Cloud Native Computing Foundation](https://www.cncf.io/) の旗艦カンファレンスで、主要なオープンソースおよびクラウドネイティブのコミュニティから、導入企業や技術者がオランダのアムステルダムに集まります。会期は 2023 年 4 月 18 日から 21 日です。OpenSearch チームと会う方法の詳細は、コミュニティマネージャーの [Kris Freedain](https://twitter.com/KrisFreedain) またはデベロッパーアドボケイトの [Nate Boot](https://twitter.com/nateboot) に問い合わせてください。

[Meetup](https://www.meetup.com/opensearch/) グループに登録すると、最新のミーティングや各地のユーザーグループに参加できます。#OpenSearch の最新ニュースは [Twitter](https://twitter.com/OpenSearchProj) と [LinkedIn](https://www.linkedin.com/company/opensearch-project/) でフォローしてください。質問や OpenSearch コミュニティとの交流には[フォーラム](https://forum.opensearch.org/)を利用してください。
