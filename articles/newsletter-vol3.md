---
title: "[翻訳] OpenSearch Project ニュースレター Volume 1, Issue 3"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchbenchmark", "python", "kubecon"]
publication_name: "opensearch"
published: true
published_at: 2023-04-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/newsletter-vol3/

OpenSearch Project のニュースレターをお届けします。このニュースレターは毎月配信しており、OpenSearch の最新ニュース、コミュニティから寄せられたコンテンツ、今後のイベントなどを紹介しています。

![](/images/newsletter-vol3/e268a20a2a8d.png)

## 最新情報

**OpenSearch の Slack を開設しました。** OpenSearch の公開 Slack ワークスペースを[開設](https://opensearch.org/blog/slack-workspace/)し、すでに利用できます。ぜひ参加して、OpenSearch コミュニティと一緒に活動してください。

**Python 3.10 と 3.11 に対応した OpenSearch Benchmark 0.2.0 を[リリース](https://pypi.org/project/opensearch-benchmark/)しました。** ESRally からフォークして以来、初めての OpenSearch Benchmark (OSB) のリリースです。いくつかの修正が含まれており、Docker/ECR でも入手できるようになりました。長く活動が止まっていたこのプロジェクトですが、現在は多くの人が参加し、活発に開発が進んでいます。

**OpenSearch 1.3.9 を[リリース](https://opensearch.org/versions/opensearch-1-3-9.html)しました。Debian に対応しています。**

**College Contributor Initiative (CCI) で 111 件の PR が作成されました。** 最初に参加した 100 名の学生コントリビューターに続き、先週から 2 期目となる 190 名の新しい学生コントリビューターの受け入れを始めました。

**OpenSearch SDK に、プラグインや extension から別の extension のアクションを呼び出せる仕組みが組み込まれました。** これにより、Job Scheduler が extension 上でスケジュール済みのジョブを実行するといった、プラグインの主要な機能が extension でも使えるようになります。

**OpenSearch High Level Python Client (opensearch-dsl-py) は、[opensearch-py クライアントのバージョン 2.2.0](https://github.com/opensearch-project/opensearch-py/releases/tag/v2.2.0) から OpenSearch Python Client (opensearch-py) に統合されました。** opensearch-dsl-py はバージョン 2.1.0 で非推奨になっています。統合によって、高レベルクライアントと低レベルクライアントの両方に改善を揃えて反映しやすくなります。

## 注目の Issue

- [Clients Support of Extensions](https://github.com/opensearch-project/opensearch-clients/issues/55) の提案
- [Add Search to Remote-backed Index](https://github.com/opensearch-project/OpenSearch/issues/6528)
- [マイナーリリースのプロセス変更](https://github.com/opensearch-project/.github/issues/150)の提案
- [OpenSearch への Protobuf 導入](https://github.com/opensearch-project/OpenSearch/issues/6844)の提案
- [SDK を OpenSearch リポジトリへ移す](https://github.com/opensearch-project/opensearch-sdk-java/issues/616)提案
- [SDK から o.o.client:opensearch-java への依存をなくす](https://github.com/opensearch-project/opensearch-sdk-java/issues/625)提案

## Good First Issue

- [Add minDocs condition to the Rollover API](https://github.com/opensearch-project/OpenSearch/issues/6780)
- [Improve extension-from-scratch example with Get, Update, and Delete functionality](https://github.com/opensearch-project/opensearch-sdk-java/issues/611)

## 今後のイベントとミーティング

**[KubeCon](https://events.linuxfoundation.org/kubecon-cloudnativecon-europe/) + CloudNativeCon Europe (2023 年 4 月 18 日〜21 日)。OpenSearch はブース P16 に出展します。** [Cloud Native Computing Foundation](https://www.cncf.io/) の旗艦カンファレンスで、主要なオープンソースおよびクラウドネイティブのコミュニティから、導入企業や技術者がオランダのアムステルダムに集まります。ブース P16 では OpenSearch の技術者と話ができ、最新の機能のデモも見られます。パートナーの [Opster](https://opster.com/) も、コミュニティ向けツールの最新の改良点を紹介し、Kubernetes の最先端の動向を解説します。本イベントの前に開催される Observability Day にも参加するので、ブース T10 にもお立ち寄りください。OpenSearch チームとの面会について詳しくは、シニアマーケティングマネージャーの [Patti Juric](mailto:pattijur@amazon.com) か、デベロッパーアドボケイトの [Nate Boot](https://twitter.com/nateboot) までご連絡ください。

**[Haystack Conference (2023 年 4 月 24 日)](https://haystackconf.com/)** OpenSearch Project について話したい方は、デベロッパーアドボケイトの [David Tippett](mailto:dtip@amazon.com) までご連絡ください。David は Haystack 2023 で登壇も予定しています。Haystack は、検索、マッチング、関連性が事業の成果に直結する組織のためのカンファレンスです。検索部門のマネージャー、開発者、関連性エンジニア、データサイエンティストが集まり、新しい取り組みを模索し、万能の解決策に頼らず、それぞれ固有の課題で実際にうまくいった方法を共有します。

**[Open Source Summit North America (2023 年 5 月 10 日)](https://events.linuxfoundation.org/open-source-summit-north-america/)** Open Source Summit は、オープンソースの開発者、技術者、コミュニティリーダーが集まり、協力し、情報を共有し、課題を解決し、知見を得るための主要なイベントです。オープンソースのイノベーションを進め、オープンソースのエコシステムを持続可能なものにすることを目指しています。オープンソースのコードとコミュニティに貢献する人たちが集まる場です。Open Source Summit で OpenSearch チームと話したい方は、[David Tippett](mailto:dtip@amazon.com) までご連絡ください。

最新のミーティングやローカルユーザーグループに参加するには、[Meetup](https://www.meetup.com/opensearch/) グループに登録してください。

OpenSearch の最新ニュースは [Twitter](https://twitter.com/OpenSearchProj) と [LinkedIn](https://www.linkedin.com/company/opensearch-project/) で発信しています (#OpenSearch)。ぜひフォローしてください。

質問や OpenSearch コミュニティとの交流には[フォーラム](https://forum.opensearch.org/)を利用してください。

月刊ニュースレターに載せたいコンテンツは[こちらから投稿](https://github.com/opensearch-project/project-website/issues/new?assignees=&labels=newsletter%2C+untriaged&template=newsletter.md&title=)してください。
