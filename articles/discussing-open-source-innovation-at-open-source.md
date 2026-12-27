---
title: "[翻訳] Open Source Summit North America でオープンソースのイノベーションについて話しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "oss", "community", "event"]
publication_name: "opensearch"
published: true
published_at: 2024-04-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/discussing-open-source-innovation-at-open-source-summit-north-america/

![](/images/discussing-open-source-innovation-at-open-source/6bf280ffd269.png)

今週、[Linux Foundation](https://training.linuxfoundation.org/) が主催する [Open Source Summit North America](https://events.linuxfoundation.org/open-source-summit-north-america/) で OpenSearch について講演する機会をいただきました。このカンファレンスは毎年開催され、オープンソースの技術者、ビジネスリーダー、研究者などが集まります。教育的なセッションや併催イベントのプログラムも充実しており、OpenSearch Project はスポンサーとして参加しています。

Summit の基調講演には変わった形式があります。持ち時間は 5 分で、話す側にとっては難しくもあり、とても面白くもある形式です。私はこの時間をオープンソースとイノベーションの話に使うことにしました。

OpenSearch はオープンソースプロジェクトなので、イノベーションはコミュニティから始まり、コミュニティによって続いていきます。そのため、コミュニティを広げ、支え続けることは、プロジェクトにとっても、私が参加している[リーダーシップ委員会](https://opensearch.org/blog/announcing-opensearch-project-leadership-committee/)にとっても重要な優先事項です。

Open Source Summit の講演でもお話ししたとおり、OpenSearch を動かすコミュニティは大きく成長しました。スポンサー組織である Amazon Web Services の外部のコントリビューターは 2,000 人を超えています。個人のコントリビューターもいれば、Oracle、Aiven、Aryn、ByteDance、SAP、Intel、IBM など、ソフトウェアやサービスの分野で最大級の組織に所属する人もいます。コミュニティからのコントリビューションは平均で週に 100 件を超えています。メンテナーのコミュニティも拡大を続けており、19 の組織にわたって 200 人以上のメンテナーがいます。

一方で、このコミュニティを育て、活動しやすくするためにやるべきことはまだあるとも話しました。プロジェクトを追っている方は、すでにその取り組みに気付いているかもしれません。私たちはガバナンスモデルをよりオープンで透明なものにしようとしており、プロジェクトの運営や意思決定をどんどん公開の場に移しています。ここ数か月で、リリースミーティング、セキュリティトリアージミーティング、運営ミーティングなど、継続的に行っている重要な議論を公開し、誰でも参加できるようにしました。活発に成長するこのコミュニティを支える手段の 1 つとして、プロジェクトは今後もオープンなコミュニケーションとコラボレーションを優先していきます。

講演では、OpenSearch の効率性、スケーラビリティ、耐久性を高めるためにコミュニティが実現してきたイノベーションも紹介しました。最近の例としては、[セグメントレプリケーション](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/)や[リモートストレージ](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/remote-store/index/)のほか、クエリ層とインデックス作成層に入った数多くの最適化があります。今後もコミュニティの支援を受けながら、[Concurrent Segment Search](https://opensearch.org/docs/latest/search-plugins/concurrent-segment-search/) などの機能で OpenSearch のコアを強化していきます。

ログ分析の分野での進展についても話しました。たとえば OpenSearch と Apache Spark を統合し、データレイクに保存された運用オブザーバビリティデータやセキュリティデータをクエリできるようにしました。さらに、[Prometheus](https://prometheus.io/)、[OpenTelemetry](https://opentelemetry.io/)、[Grafana](https://grafana.com/grafana/plugins/grafana-opensearch-datasource/) などとのデータソース統合が最近加わり、分析やオブザーバビリティのユースケースで OpenSearch を使える範囲が広がっています。

検索と生成 AI も、[パートナー](https://opensearch.org/partners/)や幅広いコミュニティの大きな支援を受けて、プロジェクト内でイノベーションが続いている分野です。その一例が新しい [OpenSearch Assistant Toolkit](https://opensearch.org/blog/opensearch-adds-new-generative-ai-assistant-toolkit/) で、開発者は OpenSearch Dashboards の中に生成 AI を使った機能を組み込めます。今月リリースした [Flow Framework](https://opensearch.org/docs/latest/automating-configurations/index/) は、機械学習リソースへのアクセスと設定の作業を自動化し、ユーザーが AI を組み込んだワークフローを作れるようにします。また、OpenSearch のハイブリッド検索機能により、テキスト検索とニューラル検索を組み合わせる取り組みも引き続き進めています。[最新リリース](https://opensearch.org/blog/2.13-is-ready-for-download/)では、ベクトル検索を支える k-NN アルゴリズムの性能が向上し、k-NN インデックスのメモリ使用量を最大 50% 削減できるようになりました。

Open Source Summit の参加者にもお伝えしたとおり、OpenSearch のイノベーションを今後も積み重ねていくには、成長を続ける活発なコミュニティが必要です。まだ OpenSearch に積極的に関わっていない方も、ぜひ OpenSearch コミュニティに参加し、一緒に取り組み、[コントリビュート](https://github.com/opensearch-project/.github/blob/main/CONTRIBUTING.md)してください。参加の方法はいろいろあります。[コミュニティフォーラム](https://forum.opensearch.org/)や [Slack](https://opensearch.org/slack.html) チャンネルのほか、今年は [OpenSearchCon Europe](https://opensearch.org/events/opensearchcon/2024/europe/index.html)、[OpenSearchCon India](https://opensearch.org/events/opensearchcon/2024/india/index.html)、近日発表予定の OpenSearchCon North America といったイベントもあります。OpenSearch に関心を持っていただきありがとうございます。一緒に取り組める機会があることを願っています。
