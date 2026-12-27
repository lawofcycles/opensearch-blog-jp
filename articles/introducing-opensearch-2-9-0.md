---
title: "[翻訳] OpenSearch 2.9.0 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "machinelearning", "alerting", "security"]
publication_name: "opensearch"
published: true
published_at: 2023-07-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-opensearch-2-9-0/

OpenSearch 2.9.0 がリリースされ、[ダウンロード](https://opensearch.org/downloads.html) できるようになりました。今回のリリースには、より良い検索ソリューションを構築し、アプリケーションに機械学習 (ML) を組み込みやすくするための新機能が含まれています。あわせて、セキュリティ分析ワークロードや地理空間データの可視化などにも更新が加わりました。新しい圧縮コーデックも追加され、性能が大きく向上し、インデックスのサイズも小さくなります。開発者向けには、OpenSearch 上に機能を構築する作業を簡単にする extensions SDK (ソフトウェア開発キット) を experimental として提供します。以下では OpenSearch と OpenSearch Dashboards の最新バージョンの主な内容を紹介します。変更点の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.9.0.md) を参照してください。

## 検索パイプラインで検索を強化

検索に携わる開発者は、検索クエリと検索結果の両方を改善する新しい手段を求めています。[検索パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/index/) が一般提供 (GA) となり、1 つ以上のプロセッサを並べたリストを設定して、OpenSearch の内部で検索リクエストとレスポンスを変換できるようになりました。クエリの書き換えや検索結果のリランキングといった処理をプロセッサとして OpenSearch に直接組み込めるので、検索アプリケーションの精度と効率が上がり、独自開発の手間も減らせます。

検索パイプラインには filter_query、rename_field、script request の 3 つの組み込みプロセッサがあります。また、独自のプロセッサを作りたい開発者向けに新しい API も用意しました。検索パイプラインは [OpenSearch Playground](https://searchapps.playground.opensearch.org/app/home) で実際に試せます。これらの機能はプロジェクトとして今後も優先的に改善を続けていく予定です。新しいプロセッサへの要望やその他のアイデアがあれば、[RFC (request for comments)](https://forum.opensearch.org/t/rfc-search-pipelines/12099) にお寄せください。

## セマンティック検索アプリケーションをより簡単に構築

OpenSearch Project は OpenSearch 2.4.0 で [ニューラル検索](https://opensearch.org/docs/latest/search-plugins/neural-search/) を experimental 機能としてリリースしました。2.9.0 でニューラル検索は本番の検索ワークロードで使える段階になりました。ニューラル検索を使うと、ドキュメントとクエリをベクトル化し、変換後のベクトルを k 近傍法 (k-NN) で検索できます。これにより、OpenSearch の [ベクトルデータベース](https://opensearch.org/platform/search/vector-database.html) 機能を使って [セマンティック検索](https://opensearch.org/blog/semantic-search-solutions/) のようなアプリケーションを構築できます。従来の BM25 によるテキスト検索とディープラーニングを使ったセマンティック検索を組み合わせられるようになったので、検索の関連性を高めるためのクエリ調整の選択肢が広がります。

## OpenSearch クラスタ内で ML モデルを統合・管理

セマンティック検索のようなアプリケーションには、ML モデルとの統合が欠かせません。本リリースでは [ML フレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/model-serving-framework/) が GA となり、ML モデルを運用に乗せて統合する作業が簡単になりました。このフレームワークは 2.4.0 で model-serving framework という名前の experimental 機能としてリリースされたものです。独自の ML モデルを OpenSearch にアップロードでき、[PyTorch](https://pytorch.org/) や [ONNX](https://onnx.ai/) などのさまざまなツールで作ったテキスト埋め込みモデルをサポートします。ニューラル検索などのアプリケーションで使うためにモデルをデプロイ可能な状態にする面倒な作業は、フレームワーク側が引き受けます。GA に向けた準備の一環として、OpenSearch 2.9.0 では [ML モデルのアクセス制御](https://opensearch.org/docs/latest/ml-commons-plugin/model-access-control/) も導入しました。この機能を使うと、管理者はフレームワーク経由で統合した個々のモデルへのアクセスを制御できます。

## 外部で管理されている ML モデルを統合

OpenSearch 2.9.0 では ML フレームワークの機能が拡張され、統合を行う開発者が人工知能 (AI) サービスや ML プラットフォームへの [コネクタ](https://opensearch.org/docs/latest/ml-commons-plugin/connectors/) を少ない手間で作れるようになりました。必要なのは JSON でブループリントを定義することだけです。この AI コネクタを使うと、接続先のサービスやプラットフォームでホストされているモデルを、[セマンティック検索](https://opensearch.org/docs/latest/search-plugins/neural-search/) などの ML ワークロードで利用できます。コネクタの作り方はドキュメントに記載しています。この機能の例として、本リリースには Amazon SageMaker でホストされたモデル用のコネクタが含まれています。近いうちに Cohere Rerank と OpenAI ChatGPT 用のコネクタも公開する予定で、その後も連携先を増やしていきます。

## ベクトルデータベース機能の強化で検索を拡張

本リリースから、OpenSearch の [近似 k-NN 実装](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/) は、Facebook AI Similarity Search (FAISS) エンジンを使う場合も [クエリの事前フィルタリング](https://opensearch.org/docs/latest/search-plugins/knn/filter-search-knn/) をサポートします。FAISS で構築した k-NN インデックスに対して、近傍検索を行う前にメタデータでクエリを絞り込めるようになったので、k-NN 検索の効率と性能が上がります。これまで OpenSearch で事前フィルタリングを使えたのは Lucene のインデックスだけでした。

OpenSearch k-NN のもう 1 つの更新として、Lucene の [バイトサイズのベクトル](https://opensearch.org/docs/latest/search-plugins/knn/knn-index/) をサポートしました。1 次元あたり 4 バイトではなく 1 バイトに量子化したベクトルを取り込んで使えます。精度が下がる可能性はありますが、ベクトルの読み込み、保存、ベクトル検索に必要なストレージとメモリを減らせます。

## OpenSearch Dashboards でモニターと検出器を作成

普段環境の監視に使っている主要なダッシュボード上に、アラートや異常を直接重ねて表示できるようになりました。本リリースでは OpenSearch の [アラート](https://opensearch.org/docs/latest/observing-your-data/alerting/index/) と [異常検出](https://opensearch.org/docs/latest/observing-your-data/ad/index/) を OpenSearch の可視化ツールと統合し、システムやインフラストラクチャを監視するユーザーの作業を効率化しました。ユーザーは OpenSearch Dashboards の VISLIB チャートや折れ線グラフの可視化から、アラートのモニターや異常検出器を直接作成できます。作成後は、設定した可視化の上にアラートや異常を重ねて表示できます。すでにモニターや検出器を定義しているユーザーは、それらを可視化に関連付けることもできます。アラートや異常検出器を作るために可視化ツールと必要な情報の間を行き来する必要がなくなるので、データの探索や新たな発見がしやすくなります。

![](/images/introducing-opensearch-2-9-0/d1f9974c3122.gif)

## 複合モニターで意味のあるアラート通知を実現

2.9.0 では OpenSearch の [アラート](https://opensearch.org/docs/latest/observing-your-data/alerting/index/) 機能に [複合モニター](https://opensearch.org/docs/latest/observing-your-data/alerting/composite-monitors/) が新たに加わりました。複合モニターを使うと、複数の個別モニターが生成するアラートを連結して 1 つのワークフローにまとめられます。ユーザーには、複数のモニターにまたがる組み合わせのトリガー条件が満たされたときに通知が届きます。これにより、複数の条件に基づいてデータソースを分析し、データについてより細かい知見を得られます。対象を絞った通知を作りつつ、アラート全体の量を減らせるようになります。

## 新しいインデックス圧縮オプションで性能を向上

OpenSearch には、インデックスを圧縮する組み込みのコーデックがあります。コーデックの選択はインデックスファイルのサイズとインデックス作成の性能に影響します。これまでのバージョンには 2 種類のコーデックがありました。1 つは圧縮より性能を優先するデフォルトのコーデックです。もう 1 つは best_compression コーデックで、高い圧縮率によりインデックスサイズを小さくできますが、インデックス作成時の CPU 使用率が上がる可能性があり、レイテンシが大きくなることもあります。2.9.0 では、Facebook の [Zstandard 圧縮アルゴリズム](https://github.com/facebook/zstd) を使う 2 つの新しいコーデック、[zstd と zstd_no_dict](https://opensearch.org/docs/latest/im-plugin/index-codecs/) を追加しました。どちらのコーデックも圧縮と性能のバランスを取ることを目指しています。zstd_no_dict は辞書圧縮の機能を使わないため、インデックスサイズがわずかに大きくなる代わりに、インデックス作成と検索の性能が上がる可能性があります。

新しい zstd と zstd_no_dict コーデックでは、圧縮レベルをインデックス設定 (`index.codec.compression_level`) で指定できます。この設定はほかのコーデックでは使えません。圧縮レベルは圧縮率と速度のトレードオフを決めます。圧縮レベルを高くするとストレージサイズは小さくなりますが、圧縮に使う CPU リソースが増えます。最適なトレードオフはワークロードのさまざまな特性によって変わるため、全体の性能を最適化するには複数のレベルを試すのが一番です。

![](/images/introducing-opensearch-2-9-0/c2828f40767c.png)

上の図のとおり、[NYC Taxis データセット](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/nyc_taxis) を使ったテストでは、zstd はデフォルトのコーデックと比べて圧縮率が最大 35% 向上しました。スループットは zstd で最大 7%、zstd_no_dict で最大 14% 向上しました。2.9.0 にアップグレードしたあと、新規または既存のインデックスの設定を変更すれば、この性能向上を得られます。

## Security Analytics で脅威検出を簡素化

Security Analytics は、[Open Cybersecurity Schema Framework](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/detectors-config/#amazon-security-lake-logs) (OCSF) に準拠したログデータの新しい取り込みスキーマをサポートしました。これにより、Amazon Route 53、AWS CloudTrail、Amazon Virtual Private Cloud (Amazon VPC) の OCSF ログを扱えます。また、OpenSearch Security Analytics の [相関エンジン](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/correlation-config/) も GA になりました。独自の相関ルールを作成すると、DNS、Netflow、Active Directory などの異なるログソースにまたがる検出結果 (finding) の一覧と、それらを視覚的に表したナレッジグラフが表示されます。セキュリティ調査ではこのナレッジグラフを使って関連する検出結果を分析し、異なるシステムにまたがる脅威のパターンや関係を見つけられます。ナレッジグラフを活用すれば、組織内の潜在的なセキュリティ脅威にすばやく対応できます。

## 地理空間の形状データでメトリクスを集約

OpenSearch は地理空間データを [geoshape](https://opensearch.org/docs/latest/field-types/supported-field-types/geo-shape/) と [geopoint](https://opensearch.org/docs/2.3/opensearch/supported-field-types/geo-point/) のフィールドタイプで保存します。以前のバージョンでも geopoint データタイプに対しては集約を実行できました。2.9.0 からは geoshape データタイプの集約も、API から使えるバックエンドの機能としてサポートします。本リリースで geoshape に対応した集約は次の 3 種類です。

- [geo_bounds](https://opensearch.org/docs/latest/query-dsl/aggregations/metric/geobounds/#aggregating-geoshapes): フィールド内のすべての地理座標を含むバウンディングボックスを計算するメトリクス集約
- [geo_hash](https://opensearch.org/docs/latest/query-dsl/aggregations/bucket/geohash-grid/#aggregating-geoshapes): geoshape をグリッドのセルを表すバケットにグループ化するマルチバケット集約
- [geo_tile](https://opensearch.org/docs/latest/query-dsl/aggregations/bucket/geotile-grid/#aggregating-geoshapes): geoshape を地図タイルを表すバケットにグループ化するマルチバケット集約

## シャードとインデックスの健全性を監視

OpenSearch には、OpenSearch クラスタの健全性を監視するための [さまざまなメトリクス](https://opensearch.org/docs/latest/observing-your-data/alerting/monitors/#create-cluster-metrics-monitor) があります。本リリースでは CAT shards と CAT indices のモニターを追加しました。これにより、すべてのプライマリシャードとレプリカシャードの状態に加えて、インデックスの健全性やリソース使用量に関する情報を監視でき、サービスの稼働維持に役立ちます。

## 新しい SDK で OpenSearch の機能を拡張

OpenSearch Project は、さまざまなワークロードやユースケースに合わせて OpenSearch の機能を拡張する [プラグイン](https://github.com/opensearch-project/opensearch-plugins#opensearch-plugins) 群を管理しています。いくつかの理由から、プラグインは OpenSearch のプロセス内で動作します。そのため、プラグインは OpenSearch とのバージョン互換性を保つ必要があり、プラグインのリソースも OpenSearch クラスタと一緒にスケールします。開発者が新しいプラグインを作るには、OpenSearch のアーキテクチャとコードベースをかなり深く理解している必要があります。

一部の開発者からは、これらの制約を緩和した形で OpenSearch 互換のツールを作る方法がほしいという要望が寄せられていました。その第一歩として、本リリースでは OpenSearch の extension を構築するためのツールを提供する [SDK](https://opensearch.org/docs/latest/developer-documentation/extensions) を experimental として導入しました。OpenSearch Extensions SDK は、OpenSearch やインストール済みのほかのプラグイン・extension と通信するための明確に定義されたインターフェースを提供します。extension を OpenSearch のバージョンから切り離せるほか、リソースも OpenSearch と分離できます。ほかにも、開発者が OpenSearch 上で新しい機能を作り、ユーザーがそれをデプロイしやすくするための変更が多数含まれています。SDK は [opensearch-sdk-java リポジトリ](https://github.com/opensearch-project/opensearch-sdk-java/) から入手できます。

## はじめよう

OpenSearch の最新バージョンは [こちら](https://www.opensearch.org/downloads.html) からダウンロードできます。OpenSearch Dashboards は [Playground](https://playground.opensearch.org/app/home#/) で実際に操作できます。本リリースの詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.9.0.md) と [ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.9.0.md) を参照してください。本リリースへのフィードバックを [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。

*9 月 27〜29 日のご予定はお決まりですか? [OpenSearchCon 2023](https://opensearch.org/OpenSearchCon2023.html) へのご参加をぜひご検討ください。OpenSearch コミュニティが年に 1 度集まるこのイベントでは、OpenSearch エコシステム全体からユーザーと開発者がシアトルに集まります。皆さんのご参加をお待ちしています。*
