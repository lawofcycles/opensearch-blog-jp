---
title: "[翻訳] OpenSearch の移行とアップグレードに使えるトラフィックキャプチャ & リプレイツールの紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "migration", "kafka"]
publication_name: "opensearch"
published: true
published_at: 2023-10-26
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-live-traffic-capture-and-replay-for-migrations-and-upgrades/

OpenSearch への移行を支援するツールとして、稼働中のトラフィックをキャプチャしてリプレイするソリューションのベータ版を公開しました。このツールを使うと、移行元クラスタに届く実際のトラフィックをキャプチャし、指定したシャドークラスタに対してリアルタイムまたはオフラインでリプレイできます。これにより、本番と同じワークロードで綿密なテストと分析を行えます。実際のワークロードの下で移行元クラスタと移行先クラスタの性能や挙動を比較すれば、移行やバージョンアップグレードで起こりうる問題を早い段階で見つけられるので、OpenSearch へ問題なく切り替えられます。

このツールにはさまざまな使い道があります。移行先の OpenSearch クラスタへのライブ移行に使えるほか、トラフィックを記録してオフラインでリプレイし、最適なシャーディング戦略やハードウェア構成を見極めるための総合的な評価にも使えます。異なるバージョン間の比較分析にも使えます。いずれの用途でも、判断の材料になるのはユーザー自身の実際のワークロードデータです。クラスタの移行やバージョンアップグレードは込み入った作業になりがちですが、このツールはその各段階で判断の手がかりを提供します。

すぐに使い始めてツールを試せるように、デモ環境を用意しています。デプロイ方法は、Docker コンテナを使ったローカル環境と AWS の 2 通りです。どちらの場合も、まず [GitHub リポジトリ](https://github.com/opensearch-project/opensearch-migrations/tree/capture-and-replay-v0.1.0)を clone するか、[リリースページ](https://github.com/opensearch-project/opensearch-migrations/releases/tag/0.1.0)から署名付きの tarball をダウンロードします。

Docker でローカルにデプロイするには、`cd TrafficCapture` を実行してから `./gradlew :dockerSolution:composeUp` を実行します。これで以下のコンテナがビルド・セットアップされます。Capture Proxy をインストールした Elasticsearch 7.10 ノード、キャプチャしたデータを保存する Kafka ノード、Traffic Replayer、最新リリースの OpenSearch を実行するノード、Migration Console です。各コンテナには exec で入って詳しく確認できます。中でも Migration Console はユーザーが操作する CLI として作られており、`./runTestBenchmarks.sh` などのスクリプトがあらかじめ入っています。このスクリプトを使うと、OpenSearch Benchmark のワークロード一式を手軽に実行できます。ワークロードは Elasticsearch ノードに対して直接実行されます。そのトラフィックを Capture Proxy が記録し、Traffic Replayer が OpenSearch ノードに対してリプレイします。元のレスポンスとリプレイ時のレスポンスは、Migration Console から参照できる共有ドライブに保存されます。このソリューションは AWS 上にもネイティブにデプロイでき、その場合は Amazon Managed Streaming for Apache Kafka (Amazon MSK)、AWS Fargate、Amazon Elastic File System (Amazon EFS) を利用できます。セットアップと設定については[こちらの README](https://github.com/opensearch-project/opensearch-migrations/blob/capture-and-replay-v0.1.0/TrafficCapture/README.md) を、ソリューションの詳しい設計については [Architecture.md](https://github.com/opensearch-project/opensearch-migrations/blob/capture-and-replay-v0.1.0/docs/Architecture.md) を参照してください。

現時点でサポートしているのは、Elasticsearch 7.x のうち 7.10 までのバージョンと、OpenSearch 1.x、2.x、Amazon OpenSearch Serverless です。ツールは Apache 2.0 ライセンスのオープンソースで、無料で利用できます。現在のところ、小〜中規模のワークロードに適しています。今後もサポートするバージョンを増やし、スケーラビリティを改善して、大規模なワークロードでも十分な性能が出るようにツールを強化していきます。

ぜひこのソリューションを試して、フィードバックをお寄せください。皆さんの知見や経験は、このツールをより使いやすく改良していくうえで欠かせません。問題が起きたときや改善の提案があるときは、遠慮なく [GitHub に issue を作成](https://github.com/opensearch-project/opensearch-migrations/issues/new/choose)してください。フィードバックをお待ちしています。
