---
title: "[翻訳] OpenSearch 2.4 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "neuralsearch", "securityanalytics", "observability", "windows"]
publication_name: "opensearch"
published: true
published_at: 2022-11-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-4-is-available-today/

OpenSearch 2.4.0 では、Windows のサポート、Security Analytics、新しい地理空間機能が加わったほか、検索、分析、オブザーバビリティの各ユースケースに向けたさまざまな改善が入りました。

2022 年最後のマイナーリリースとなる今回は、地理空間、検索、セキュリティ分析、オブザーバビリティなど幅広いユースケースにわたって 25 以上の機能追加と改善を行いました。Windows 環境のサポートをはじめ、プロジェクトとして初めて提供する機能をすぐに自分の環境で使い始められます。以下で OpenSearch 2.4 の新機能を順に紹介します。使い始めるには [ダウンロード](https://opensearch.org/downloads.html) ページを参照してください。

## セマンティック検索の導入と実験的ツールによる検索結果の改善

OpenSearch で初めて、ドキュメントに対するセマンティック検索を自動で実行できるようになりました。機械学習 (ML) モデルが意味や文脈の情報を補うので、検索結果の質が上がります。バージョン 2.4.0 で実験的機能として追加された一連の機能を使うと、従来の BM25 によるテキスト検索と、ディープラーニングを使ったセマンティック検索を組み合わせられます。関連性、再現率、適合率を高めるために検索クエリを調整する手段が増えることになります。この機能は新しい [プラグイン](https://opensearch.org/docs/latest/neural-search-plugin/index/) で提供されます。このプラグインを使うと、ML モデルをアップロードし、ドキュメントとクエリをベクトル化して、k-NN でドキュメントを検索できます。

OpenSearch 2.4.0 では、手元のドキュメント群に合わせて言語モデルを構築する機能も実験的機能としてサポートしています。最良の結果を得るには、対象のドキュメント群に合わせてセマンティック検索モデルをファインチューニングすることが重要です。ただし、一般に大量の学習データが必要になるため、これまでは難しい場合がありました。今回のリリースからは、事前学習済みのクエリ生成モデルを使って、自分のドキュメントからクエリと応答のペアを生成できます。

これらのツールを使うには、YAML の設定で機能を有効にする必要があります。今回のリリースに含まれるセマンティック検索のツールは実験的機能なので、本番環境以外での利用を推奨します。手元のドキュメントストアでこれらの機能を試してみてください。セマンティック検索についてのフィードバックは [こちら](https://forum.opensearch.org/t/feedback-neural-search-plugin-experimental-release/11501) で受け付けています。

さらに、セマンティック検索を含むさまざまなランキング手法を UI 上で並べて [比較できる](https://github.com/opensearch-project/dashboards-search-relevance/issues/2) 新しい [プラグイン](https://opensearch.org/docs/2.4/search-plugins/search-relevance/index/) も実験的ツールとして含まれています。たとえば BM25 による検索の結果と ML モデルによる結果を比較すれば、2 つのランキングを見比べながら検索結果を調整できます。

![](https://opensearch.org/wp-content/uploads/2024/12/search_comparison.gif)
*Search Comparison: 画像検索「wild west」に対する 2 組の結果を検索比較ツールで表示した例。左は BM25 による検索、右はカスタム言語モデルを使った検索の結果です。BM25 はフレーズの文脈を考慮しないため、「wild west」を「west」virginia state university、「wild」animal、「west」highland terrier と一致させています。右側では、キャプションに「wild」も「west」も含まれていませんが、「cowboy」「horse」「rodeo」といった語をもとに、クエリによりよく合う結果を返しています。*

## 独自の ML モデルの統合

2.4.0 リリースでは、実験的機能として model serving framework が導入されました。これにより、ユーザーが独自の [ML モデルを OpenSearch に](https://opensearch.org/docs/latest/ml-commons-plugin/model-serving-framework/) アップロードできるようになります。このバージョンのフレームワークは、セマンティック検索に使うテキスト埋め込みモデルの統合をサポートしています。今回のリリースは、画像検索や音声検索、自然言語処理 (NLP) を使った分析など、さまざまなユースケースに向けて OpenSearch で ML を統合して運用しやすくするための第一歩です。OpenSearch の ML 機能を使っている方は、ぜひこの新機能を試してみてください。この機能のロードマップに加えてほしい内容があれば [こちら](https://forum.opensearch.org/t/feedback-machine-learning-model-serving-framework-experimental-release/11439) で教えてください。

## 特定の時点のデータに対するクエリ

2.4.0 のもう 1 つの新機能が [Point in Time (PIT) 検索](https://opensearch.org/docs/latest/opensearch/point-in-time/) です。これまでは、同じデータセットに対してクエリを実行して同じ結果を得る方法がありませんでした。元のデータが変わると検索結果も変わるため、クエリ結果を比較したり分析したりするのが難しくなっていました。今回のリリースからは PIT を指定して、固定された同じデータセットに対して異なるクエリを実行し、一貫した結果を得られます。バージョン 2.4.0 ではこの機能を API から利用でき、将来のバージョンで UI からも使えるようにする予定です。

## 分析ワークロードを 1 つの画面で扱う

OpenSearch コミュニティからは、環境内の異なるクラスタにまたがるデータを 1 つの画面 (single pane of glass) で可視化したいという要望が寄せられていました。バージョン 2.4.0 のリリースで、OpenSearch Dashboards はこの要望に応える方向へ大きく前進しました。OpenSearch Dashboards が初めて [複数のデータソース](https://opensearch.org/docs/2.4/dashboards/discover/multi-data-sources/) をサポートし、異なる OpenSearch エンドポイントへの接続を管理して、異なる OpenSearch クラスタのデータから可視化やダッシュボードを作成できるようになりました。この機能は実験的機能として提供されており、データを統一的に参照できるようにするために [プロジェクトのロードマップ](https://github.com/orgs/opensearch-project/projects/206) に挙げている多くの機能のうち最初のものです。本番環境以外でこの機能を試し、今後の開発に役立つフィードバックを [こちら](https://forum.opensearch.org/t/feedback-experimental-feature-connect-to-external-data-sources/11144) でお寄せください。

セキュリティ管理を強化するため、Security プラグインで [異なる認証方式を設定できる](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/2100) 機能も追加しました。これまでの OpenSearch Dashboards では、設定できる認証方式 (Basic、OpenID Connect、SAML など) は 1 つだけでした。ユーザーからは、SSO を含む複数の方法でログイン認証を設定したいという要望がありました。今回のリリースからは、統合されたログイン/ログアウト UI でこの機能を利用できます。

## オブザーバビリティにメトリクス分析とログパターンの自動生成を追加

今回のリリースから、オープンソースの監視ソリューションである [Prometheus](https://prometheus.io/) のメトリクスデータと、OpenSearch に集約したログデータから得たメトリクスデータを可視化できるようになりました。これにより、ログやトレースとメトリクスをまたいでデータを分析し、相関を調べられます。これまでの OpenSearch の Observability プラグインで取り込んで可視化できるのは、監視対象の環境のログとトレースだけでした。[この機能](https://github.com/opensearch-project/sql/issues/561) を使うと、デジタル資産をより細かい粒度で観測でき、インフラストラクチャの健全性をより深く把握して、根本原因の分析にも役立てられます。

メトリクスデータを分析して他のシグナルと関連付ければ、問題の根本原因をすばやく突き止めたり、インフラストラクチャとサービスの利用パターンの関係を理解したりできます。たとえば、ログデータを集計してユーザーのスループットのメトリクスを抽出し、Prometheus のような外部のメトリクスストアにあるインフラストラクチャのデータと関連付ければ、スループットの増加に応じてメモリ使用量やコンピューティング使用量がどう変化するかを確認できます。

OpenSearch Dashboards には [ログパターン](https://github.com/opensearch-project/observability/issues/850) 機能も追加され、オブザーバビリティの機能がさらに充実しました。この機能はログデータからパターンを自動生成し、可視化や相関分析に使えるようにします。大量のデータを自動で分析して特徴的なパターンを検出し表示するので、問題の特定と対応にかかる時間を短縮でき、パターンのベースラインを決めて継続的に監視するのも簡単になります。生成したパターンを使って、ログデータの外れ値を検出したり、取り込み対象から除外できるノイズの多いログデータを見つけたりできます。2.4.0 では生のイベントデータの正規表現プロファイルをもとにログパターンを作成します。今後のリリースでは、ML を使ったパターン生成も追加する予定です。

## Windows への直接デプロイ

2.4.0 リリースでは、OpenSearch と OpenSearch Dashboards の [Windows x64 ディストリビューション](https://github.com/opensearch-project/opensearch-build/issues/33) を提供してほしいという、コミュニティからの長年の要望に応えました。初めて、OpenSearch 一式を Windows 環境に直接デプロイできるようになります。このディストリビューションは ZIP 形式で提供され、Performance Analyzer を除くすべての OpenSearch プラグインをサポートし、他のディストリビューションと共通の UI を備えています。[Windows 用のアーティファクトはこちら](https://opensearch.org/downloads.html) からダウンロードできます。使い始めるときは [ドキュメント](https://opensearch.org/docs/2.4/opensearch/install/windows/) を参照してください。

## Security Analytics で潜在的な脅威を特定

ユーザーが OpenSearch を新しいユースケースに広げていくなかで、セキュリティイベントのログを分析して潜在的な脅威を検出・調査したいという要望が多く寄せられていました。OpenSearch は、OpenSearch と OpenSearch Dashboards 向けの新しい [Security Analytics](https://opensearch.org/docs/latest/security-analytics/index/) プラグインを 2.4.0 で実験的機能として導入しました。このプラグインには、攻撃のシグネチャの特定、セキュリティ上の検出結果 (finding) からのアラート作成、ダッシュボードによる脅威パターンの可視化に使えるさまざまなツールが含まれています。2,000 以上のオープンソースの Sigma ルールがあらかじめ同梱されており、Windows、Netflow、DNS、AWS CloudTrail などの複数のログソースをサポートしています。Security Analytics を使えば、データやビジネス上重要なインフラストラクチャを保護する手段の選択肢が広がります。

## クラスタの耐障害性の向上

今回のリリースでは、OpenSearch の使いやすさの改善に加えて、クラスタの信頼性と耐障害性を高める新機能も追加しました。

[クラスタマネージャーのタスクスロットリング](https://opensearch.org/docs/2.4/opensearch/cluster-manager-task-throttling/) を使うと、データノードからクラスタマネージャーノードに送信されるタスクの量に上限を設定できます。クラスタマネージャーに送られてくるタスクを抑制することで、保留中のタスク数が急増してクラスタマネージャーの性能が落ち、クラスタの可用性に影響するような事態を防げます。

[Search backpressure](https://opensearch.org/docs/2.4/opensearch/search-backpressure/) は、クラスタのリソースを使い果たして性能低下や障害につながるトラフィックの急増などの問題から OpenSearch クラスタを保護し、耐障害性を高めます。この機能は個々の検索リクエストに必要なリソースを監視し、リソースの空き状況に応じてリクエストを別のノードにルーティングできます。これにより、需要が高い時間帯でもノードとクラスタを安定して稼働させやすくなります。

新しい [ゾーン単位の重み付き検索リクエストルーティングポリシー](https://github.com/opensearch-project/OpenSearch/issues/2859) は、OpenSearch の分散処理の仕組みを使って、性能が低下しているゾーンや障害が発生しているゾーンに検索トラフィックを送らないようにポリシーを設定できます。

[スナップショットの復元](https://opensearch.org/docs/2.4/opensearch/snapshots/snapshot-restore/) 機能を使うと、OpenSearch Dashboards の UI から既存のスナップショットのデータを復元できます。OpenSearch Project は [2.1.0 リリース](https://opensearch.org/blog/releases/2022/07/opensearch-2-1-is-available-now) で、[Index Management (IM)](https://opensearch.org/docs/latest/im-plugin/index/) プラグインの一部として [スナップショット管理](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-management/) を導入し、OpenSearch のインデックスのユーザーデータを自動スナップショットでバックアップできるようにしました。これまでは、スナップショットを復元するには restore API を使う必要がありました。

## Searchable snapshots でストレージ管理と復旧を簡単に

スナップショットの管理に役立つもう 1 つの新機能が [searchable snapshots](https://opensearch.org/docs/2.4/opensearch/snapshots/searchable_snapshot/) です。リモートリポジトリにスナップショットとして保存されているインデックスを、インデックスのデータ全体を事前にディスクへダウンロードすることなく検索できるようになりました。時間を節約でき、ストレージ容量も抑えられます。この実験的機能は、プロジェクトの [ストレージに関する全体構想](https://github.com/opensearch-project/OpenSearch/issues/2578) の一環として OpenSearch の性能、スケーラビリティ、コストを改善することを目指す [ストレージロードマップ](https://github.com/opensearch-project/OpenSearch/issues/3739) のフェーズ 2 にあたります。この機能についてのフィードバックは [GitHub issue を作成](https://github.com/opensearch-project/OpenSearch/issues/new/choose) してお寄せください。

## 地理空間データ向けの新機能

OpenSearch 2.4.0 では、OpenSearch Dashboards の地理空間ツールに 2 つの新しいフィールド型が加わりました。[xy point フィールド](https://opensearch.org/docs/2.4/opensearch/supported-field-types/xy-point/) と [xy shape フィールド](https://opensearch.org/docs/2.4/opensearch/supported-field-types/xy-shape/) を使うと、それぞれデカルト座標で表した点とデカルト座標上の図形をインデックスして検索できます。これらのフィールド型は、地理データ向けに以前から提供している緯度経度のフィールド型に加わる形になります。もう 1 つの新機能である [GeoHex grid aggregation](https://opensearch.org/docs/2.4/opensearch/geohexgrid-agg/) を使うと、Hexagonal Hierarchical Geospatial Indexing System (H3) を使うデータセットをインデックスし、OpenSearch Dashboards の座標マップで可視化できます。

## OpenSearch 2.4.0 を使い始める

最新バージョンの [OpenSearch はこちら](https://opensearch.org/downloads.html) からダウンロードできます。OpenSearch Dashboards は [Playground](https://playground.opensearch.org/app/home#/) で実際に試せます。本記事で紹介した機能やその他の機能の詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.4.0.md)、[ドキュメント](https://opensearch.org/docs/2.4/)、[ドキュメントサイトのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.4.0.md) を参照してください。OpenSearch 2.4.0 の新機能を詳しく掘り下げる記事も今後公開していくので、定期的にこのブログを確認してください。
