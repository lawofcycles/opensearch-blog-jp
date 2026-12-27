---
title: "[翻訳] Open Distro for Elasticsearch の根本原因分析を紹介します"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "performanceanalyzer"]
publication_name: "opensearch"
published: true
published_at: 2019-10-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-root-cause-analysis-with-open-distro-for-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro For Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Elasticsearch クラスタの運用上の挙動を把握したいなら、根本原因分析を使うと、クラスタの可用性とパフォーマンスに影響する根本的な問題を特定できます。根本原因分析 (Root Cause Analysis、RCA) は問題解決の手法の 1 つで、解決したい問題の症状を調べ、その症状からさかのぼって問題の原因を突き止めます。

私たちは Open Distro for Elasticsearch 向けに根本原因分析エンジンを開発しています。このエンジンは Performance Analyzer と組み合わせて、ユーザーが Elasticsearch クラスタの可用性とパフォーマンスを改善するのを助けます。根本原因分析エンジンは現在設計中で、[設計提案に対するフィードバック](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/master/rca/rfc-rca.pdf)を受け付けています。Open Distro for Elasticsearch が皆さんのニーズにも応えられるよう、ぜひコメントやユースケースをお寄せください。

Open Distro for Elasticsearch には Performance Analyzer プラグインが付属しており、[Elasticsearch クラスタの診断メトリクスを計算して公開](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearchs-performance-analyzer-kibana/)します。Elasticsearch のユーザーはこのツールを使って、クラスタのボトルネックを計測し、把握できます。Open Distro for Elasticsearch には軽量なクライアントである [PerfTop](https://github.com/opendistro-for-elasticsearch/perftop) も同梱されています。PerfTop は Performance Analyzer の診断メトリクスをリアルタイムで可視化します。PerfTop を使ったデバッグについては[こちらの記事](https://aws.amazon.com/blogs/opensource/analyze-your-open-distro-for-elasticsearch-cluster-using-performance-analyzer-and-perftop/)を参照してください。

[根本原因分析フレームワーク](https://github.com/opendistro-for-elasticsearch/performance-analyzer/blob/master/rca/rfc-rca.pdf)は Performance Analyzer のアーキテクチャを拡張し、根本原因を計算するデータフローグラフを構築します。

質問があれば、お気軽にご連絡ください。GitHub で私たち (Alolita [@alolita](https://github.com/alolita)、Partha [@aesgithub](https://github.com/aesgithub)、Balaji [@sendkb](https://github.com/sendkb)) をメンションして質問していただけます。

RCA フレームワークの開発は、今後数週間のうちに始める予定です。このフレームワークの構築と、Elasticsearch をより管理しやすくする取り組みに、コミュニティの皆さんもぜひ参加してください。

皆さんの関心とフィードバックがあれば、根本原因分析フレームワークは Open Distro for Elasticsearch を使うすべての人にとって役立つツールになります。

フィードバックをお待ちしています。

Alolita Sharma、Partha Kanuparthy、Balaji Kannan
