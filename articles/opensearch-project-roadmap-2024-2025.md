---
title: "[翻訳] OpenSearch Project ロードマップ 2024–2025"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "roadmap", "vectorsearch", "observability", "security"]
publication_name: "opensearch"
published: true
published_at: 2024-09-12
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-project-roadmap-2024-2025/

OpenSearch は、検索エンジン、データ取り込みシステム、各言語のクライアント、分析用のユーザーインターフェースからなるオープンソースの製品群です。[OpenSearch Project](https://github.com/opensearch-project) は、検索、ベクトルデータベース、ログ分析、セキュリティ分析の分野で OpenSearch を最初に選ばれるオープンソースソリューションにし、生成 AI アプリケーションのバックエンドとしても定番にすることを目指しています。OpenSearch のコントリビューターとメンテナーは、これらすべての分野で速いペースで開発を進めています。[1,400 人を超えるコントリビューター](https://metrics.opensearch.org/_dashboards/app/dashboards#/view/f1ad21c0-e323-11ee-9a74-07cd3b4ff414)が [110 以上の公開 GitHub リポジトリ](https://github.com/orgs/opensearch-project/repositories?q=visibility%3Apublic+archived%3Afalse)で日々作業しており、OpenSearch は急速に成長しているオープンソースプロジェクトです。

プロジェクトの開発を適切な方向に進めるため、短期と長期の両方の改善内容が見えやすくなるようにプロジェクトのロードマップを刷新しました。これにより、コミュニティはフィードバックを出しやすくなり、優先順位付けや共同作業も進めやすくなります。また、コントリビューターの取り組みをコミュニティのニーズに沿わせることにもつながります。そのために、OpenSearch Project は最近、**テーマ別でコミュニティ主導の** [**OpenSearch ロードマップボード**](https://github.com/orgs/opensearch-project/projects/206)を作るための[新しい公開プロセスを導入しました](https://github.com/opensearch-project/.github/issues/196)。本日、そのロードマップボードを紹介します。ロードマップボードを見れば、コミュニティはプロジェクトの技術的な方向性を大まかに把握でき、フィードバックも共有しやすくなります。

本記事では、OpenSearch の 2024–2025 年のロードマップを、OpenSearch のコントリビューターが新しい開発を進めている主要な分野を中心に説明します。これらの分野は、次の 9 つの主要テーマに分類しています。

1. **ベクトルデータベースと生成 AI**
2. **検索**
3. **使いやすさ**
4. **オブザーバビリティ、ログ分析、セキュリティ分析**
5. **コスト、パフォーマンス、スケーラビリティ**
6. **安定性、可用性、耐障害性**
7. **セキュリティ**
8. **モジュラーアーキテクチャ**
9. **リリースとプロジェクトの健全性**

この後は、まず「ロードマップの概要」でロードマップのテーマごとに主要な開発分野を要約します。全体を詳しく知りたい読者向けに、「ロードマップの詳細」ではテーマごとに節を設け、主要な新機能の情報と、各機能に関連する GitHub の RFC や META issue へのリンクを載せています。

## ロードマップの概要

技術としての OpenSearch は、検索、ストリーミングデータ、ベクトルの 3 つの主要分野で新しい開発を進めています。検索のユースケースでは、テキストによる手法とセマンティックな手法を使って、エンドユーザーのクエリをアプリケーションを支える情報カタログ (インデックスに格納されたもの) と照合します。*ストリーミングデータ*には、生のログデータ、オブザーバビリティのトレースデータ、セキュリティイベントデータ、メトリクスデータ、IoT (Internet of Things) イベントのようなその他のイベントデータなど、幅広い種類のリアルタイムデータが含まれます。ベクトルデータには、埋め込みを生成する大規模言語モデル (LLM) の出力、機械学習 (ML) モデルが生成するベクトル、音声や動画などのメディアをエンコードしたものが含まれます。

OpenSearch のロードマップは、対象とするワークロードに応じて、特定のワークロード向けに縦割りで整理されている部分と、複数のワークロードに横断的に整理されている部分があります。**検索ワークロード**に関する機能はテーマ 1 とテーマ 2 で説明します。**ベクトルワークロード**に関する機能はテーマ 1 で説明します。**ストリーミングデータワークロード**に関する機能はテーマ 4 で説明します。**3 種類すべてのワークロード**に関する機能は、テーマ 3 とテーマ 5〜9 で説明します。

**テーマ 1 (ベクトルデータベースと生成 AI)** は、ベクトルワークロードの価格性能と使いやすさが中心です。量子化、ディスクストレージ、GPU の活用によってコストを削減する新機能を開発します。使いやすさの面では、埋め込みベクトルを使って検索結果を改善する作業を、始めやすく使いやすくする機能を提供します。**テーマ 2 (検索)** では、コア検索のクエリ機能の強化、クエリプランニングを備えた新しいクエリエンジンの構築、Lucene の新機能との密な連携、検索の関連性の改善、Data Prepper を使った外部データソースを対象とする検索に取り組みます。**テーマ 3 (使いやすさ)** には、より充実したダッシュボード体験と、インストールと移行を簡単にし、複数データソースに対応するサーバーレスダッシュボードの構築が含まれます。**テーマ 4 (オブザーバビリティ、ログ分析、セキュリティ分析)** では、OpenTelemetry などの業界標準との連携によってメトリクス、ログ、トレースのワークフローを統一することに重点を置きます。あわせて、SQL と PPL の機能の充実、Discover を分析ワークフローの主要な入口に位置付けること、さまざまな分析ユースケースに向けた Data Prepper の改善、連携のとれたセキュリティ分析ワークフローの開発にも取り組みます。**テーマ 5 (コスト、パフォーマンス、スケーラビリティ)** には、コア検索エンジンのパフォーマンス改善、シャード管理のスケーリング、ワークロードごとのコンテキストに応じたテンプレートの提供、リモートストアを基盤とする階層型ストレージへの移行、クラスタ管理のスケーリングが含まれます。**テーマ 6 (安定性、可用性、耐障害性)** には、クエリの可視化、クエリの耐障害性、ワークロード管理、クラスタ管理の耐障害性に関する機能が含まれます。**テーマ 7 (セキュリティ)** は、デフォルトで安全な仕組みの提供と、プラグインのエコシステムの拡大に合わせた簡素なプラグインセキュリティモデルの採用が中心です。**テーマ 8 (モジュラーアーキテクチャ)** では、さまざまなデプロイ形態に合うように OpenSearch のコードベースをモジュール化し、疎結合なサービス指向アーキテクチャへ移行します。**テーマ 9 (リリースとプロジェクトの健全性)** では、継続的インテグレーション/継続的デリバリー (CI/CD) を簡素化してリリースを高速に自動化する取り組みと、コミュニティの健全性と運用状況を測るメトリクスダッシュボードの取り組みを詳しく説明します。

## ロードマップの詳細

以下の節では、各テーマを詳しく説明します。関連する RFC と META issue は[新しいロードマップボード](https://github.com/orgs/opensearch-project/projects/206/views/11)で確認できます。これらの分野の開発への貢献やフィードバックを通じて、ぜひ OpenSearch コミュニティに参加してください。

### ロードマップテーマ 1: ベクトルデータベースと生成 AI

OpenSearch のロードマップには、OpenSearch のベクトルデータベースと ML 機能に関する新しい取り組みがいくつか含まれています。これらの取り組みでは、ベクトル検索を強化し、ML を活用したアプリケーションや連携をより柔軟かつ簡単に構築できるようにすることを重視しています。AI の進歩によって、スキルレベルを問わずエンドユーザーの検索体験は大きく変わりつつあります。OpenSearch は AI モデルを組み込むことで、すべてのユーザーにより関連性の高い検索結果を返します。経験のある開発者は、クエリの書き換え、結果のリランキング、パーソナライゼーション、セマンティック検索、要約、検索拡張生成 (RAG) といった手法を追加で適用し、検索結果の精度をさらに高められます。これらの手法の多くはベクトルデータベースを前提としています。生成 AI の広がりに伴い、k-NN インデックスを基盤とするベクトルデータベースとして OpenSearch を採用する例が増えています。計画中の新機能によって、OpenSearch のベクトルデータベース機能は使いやすく効率的になり、運用コストも下がります。

**ベクトル検索の価格性能**: ベクトル検索の価格性能をさらに高めるため、いくつかの主要な取り組みを計画しています。その 1 つが、量子化したベクトルを使う[ディスク最適化された近似最近傍 (ANN) 検索](https://github.com/opensearch-project/k-NN/issues/1779)です。この方式は事前学習を必要とせず、再現率を維持したまま最大 32 倍の圧縮と 70% のコスト削減を実現します。また、反復的な直積量子化 (PQ) などの手法や[バイナリベクトル](https://github.com/opensearch-project/k-NN/issues/1764)などのデータ型を使って、メモリ使用量を削減する機能の最適化も進めています。さらに、意味的な類似度に基づいてインデックスを整理し、クエリのスループットを 2 倍にするスマートルーティング機能を実装しています。あわせて、テナント単位で再現率の高い ANN 検索を行うためのマルチテナンシーとスマートフィルタリングを可能にし、GPU を使って k-NN インデックスの構築時間を大幅に短縮します。GPU による構築は、CPU ベースのインフラストラクチャと比べて価格性能比が 10〜40 倍優れています。また、全精度のベクトルを Amazon Simple Storage Service (Amazon S3) などのコールドストレージに保存することで、コストをさらに下げる予定です。スマートルーティング機能は、近傍の埋め込みを同じノードに配置することでクエリの効率を高めます。マルチテナンシーとスマートフィルタリングの機能は、厳しい再現率の目標を満たしつつ大規模なデータセットを細かくフィルタリングする必要があるユースケースに向けたもので、効率とコスト効率を高めます。OpenSearch はすでに、HNSWPQ と IVFPQ による PQ や、byte 形式と fp16 形式によるスカラー量子化 (SQ) といったメモリ使用量の削減手法を提供しています。現在は、全精度ベクトルを使う場合と同程度の再現率を保ちながら、ベクトルをさらに圧縮する手法に投資しています。これらの新機能によってベクトル検索の価格性能は大きく向上し、幅広いアプリケーションで手軽かつ低コストに使えるようになる見込みです。

**初期設定での使いやすさ**: OpenSearch は、初期設定のままでも使いやすいベクトル検索を目指しています。ワークロードに合わせてクラスタをチューニングするためのツールやアルゴリズムが豊富に用意されている点はコミュニティから評価されていますが、選択肢が多すぎると適切な設定を選ぶのが難しくなります。この問題に対応するため、OpenSearch の AutoTune 機能は、再現率、レイテンシー、スループットなどのメトリクスに基づいて、ワークロードに最適なハイパーパラメータの値を推奨します。さらに、トラフィックのパターンとハードウェアリソースに応じて、インデックス作成スレッドを自動でチューニングし、[concurrent segment search](https://github.com/opensearch-project/OpenSearch/issues/6798) を有効にする、より賢いデフォルト設定を導入する予定です。チューニングの手順を簡単にし、適切なデフォルト値を提供することで、ユーザーは手作業で細かく設定しなくても最適なパフォーマンスを得られるようになります。

**ニューラル検索**: データ取り込みのパフォーマンスは、特に大規模なデータセットを扱うユーザーにとって、ニューラル検索を導入する際の大きな障壁でした。これに対応するため、バージョン 2.16 で通信のオーバーヘッドを減らすオンラインバッチ推論のサポートを導入しました。今後は[オフラインバッチ推論](https://github.com/opensearch-project/ml-commons/issues/2891)をサポートし、取り込みのパフォーマンスをさらに高めます。Amazon SageMaker、Amazon Bedrock、OpenAI、Cohere などの推論サービスが持つオフラインバッチ処理機能を使うことで、ユーザーは Amazon S3 などの任意のストレージにあるバッチリクエストを直接処理できるようになります。これにより、取り込みのスループットが大きく向上し、同時にコストも削減できます。オフラインバッチ推論ではリモートサービスとのリアルタイム通信が不要になるため、ニューラル検索の性能を最大限に引き出せます。ユーザーが大規模なデータセットを効率よく処理し、パフォーマンスを犠牲にしたり過大なコストをかけたりすることなく、高度な検索機能を大規模に使えるようにすることを目指しています。

**ニューラルスパース検索**: ニューラルスパース検索は、開発者にとってもう 1 つのセマンティック検索の選択肢です。スパースエンコーディングモデルは、関連するトークンが意味的に近い重みを持つような、絞り込まれたトークン集合を作ります。ニューラルスパースインデックスは Lucene の転置インデックスにトークンと重みを格納するため、トークンベースの高速な候補取得と、内積による高速なスコアリングが可能です。OpenSearch 2.13 リリースでは、独自に事前学習した[スパースエンコーダー](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill)を Hugging Face で公開しました。今後の最適化で、モデルの有効性と効率の両方を高めます。

- **より強力なモデル**: OpenSearch は、関連性と効率の両方を高めるため、ニューラルスパースモデルのチューニングを続けます。
- **重みの量子化**: スパースな語の重みのペイロードを圧縮することでインデックスサイズを大きく削減し、BM25 と同程度のコストで使えるようにします。
- **多言語対応**: ニューラルスパースモデルは、英語に加えて少なくとも 3 つの言語に対応します。

**ML を活用した検索の開発プロセス**: ML を活用した検索の開発体験を高め、開発プロセスを簡単にすることを最優先にしています。そのために、OpenSearch Dashboards に[ローコードの検索フロービルダー](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4755)を導入し、最小限のコーディングで AI を活用した検索機能を作成・カスタマイズできるようにします。さらに、ML Commons のモデルサービングフレームワークと検索パイプラインの機能を拡張し、OpenAI や Cohere の埋め込みモデルなど、さまざまなサードパーティモデルを容易に組み込めるようにします。これにより柔軟性が高まり、開発者はそれぞれのユースケースに最も適したソリューションを使えるようになります。

**ML コネクタ認定プログラム**: ML の急速な進化と新しい推論サービスの登場に追従するため、コミュニティやサービスプロバイダーが好みの推論モデル向けのブループリントを提供できるセルフサービス型の認定プログラムを始めます。OpenSearch はすでに、[Cohere](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/cohere_connector_embedding_blueprint.md) や [OpenAI](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/openai_connector_embedding_blueprint.md) などの主要なサービス向けに、すぐに使えるブループリントを提供しています。ただし、新しいブループリントを追加するには、[Cohere のチャットモデル向けブループリントを追加するこのプルリクエスト](https://github.com/opensearch-project/ml-commons/pull/1991)のように、手作業によるコードレビューとマージが必要です。新しい認定プログラムでは、ユーザーが好みのモデル向けのブループリントを提出し、自動化されたパイプラインで検証と承認を受けられます。承認されたブループリントは OpenSearch のバージョンリリースと一緒に配布されるため、コミュニティ全体がその恩恵を受けられ、OpenSearch はこの分野の最新の進歩に追従し続けられます。

**OpenSearch Assistant Toolkit**: [OpenSearch Assistant Toolkit](https://github.com/opensearch-project/dashboards-assistant/issues/18) は、OpenSearch Dashboards 向けの AI アシスタントの作成を支援します。主な目的は、OpenSearch の機能を簡単に操作できるようにし、使いやすさを高めることです。たとえば、自然言語のクエリを使えば、独自のクエリ言語を覚えなくても OpenSearch を操作できます。このツールキットを使うと、OpenSearch のユーザーは独自のユースケースに合わせた AI アプリケーションを構築できます。ツールキットには組み込みのスキルが含まれており、開発者は LLM を使ってデータに基づく新しい可視化の作成、データの要約、異常検出器の設定支援を行えます。OpenSearch Assistant は初心者にも経験者にも操作の手順を示し、複雑な作業を簡単にして、OpenSearch を効率よく使えるようにします。詳細は[こちらの動画](https://www.youtube.com/watch?v=VTiJtGI2Sr4)を参照してください。

### ロードマップテーマ 2: 検索

OpenSearch は、大規模なデータ環境を扱いながら正確で関連性の高い結果を返す、スケーラブルで信頼性が高く高速な検索体験を提供するように設計されています。コミュニティは、最新のワークロードの水準やビジネスのニーズに合わせて、OpenSearch のコア検索機能を進化させることに取り組んでいます。コア検索エンジンへの継続的な投資の一環として、ロードマップでは次の主要な改善に重点を置いています。

**クエリ機能の強化**: OpenSearch コミュニティは、クエリ機能の拡張を続けています。[derived fields](https://github.com/opensearch-project/OpenSearch/issues/1133)、[wildcard フィールド](https://github.com/opensearch-project/OpenSearch/issues/5639)、[ビットマップフィルタリング](https://github.com/opensearch-project/OpenSearch/pull/14774)などの機能によって検索クエリの柔軟性が高まり、ユーザーはデータからより的確な情報を引き出せます。[combined_fields (BM25F)](https://github.com/opensearch-project/OpenSearch/issues/3996) のような新しいランキング手法やアルゴリズムを採用することで検索結果の関連性が向上し、検索体験がさらに改善されます。また、クエリの[分類](https://github.com/opensearch-project/OpenSearch/issues/10250)と[インサイト](https://github.com/opensearch-project/OpenSearch/issues/11429)を導入する予定です。これにより、細かい粒度で監視して問題のあるクエリを特定し、ボトルネックを診断して、パフォーマンスを最適化できるようになります。

**高度なクエリエンジン**: コアのクエリエンジンをさらに強化するため、[SQL プラグイン](https://github.com/opensearch-project/sql)の高度な機能を OpenSearch 本体に直接組み込む計画です。この取り組みは、異なるクエリ言語にまたがるクエリプランニングと分散実行を統一し、OpenSearch のクエリドメイン固有言語 (DSL)、SQL、[Piped Processing Language (PPL)](https://github.com/opensearch-project/sql/tree/main/ppl) の機能差を縮めることを目的としています。この統合によって、より高度なクエリ最適化と分散実行が可能になり、大規模なデータをより効率よく処理できるようになります。コアエンジンに [join のサポート](https://github.com/opensearch-project/OpenSearch/issues/15185)を導入すると、ユーザーはデータセットを結合して分析する強力な手段を得られます。これらの機能は、リレーショナル形式のデータを扱うユーザーにとって重要で、パフォーマンスを犠牲にせずに複雑なクエリを実行できるようになります。クエリエンジンを改善するうえで重要な一歩は、検索コーディネーターのロジックを、シャードレベルの Lucene 検索ロジックから分離することです。この分離によって、検索コーディネーターは複雑な分散処理のロジック (join を含む) に専念し、さまざまなデータソースからの結果を処理できるようになります。データソースには、今後サポートする予定のリレーショナルデータベースや Parquet ファイルのような Lucene 以外のデータソースも含まれます。

**クエリのパフォーマンス**: クエリエンジン全体の速度と規模の面では、OpenSearch は [writer/searcher の分離](https://github.com/opensearch-project/OpenSearch/issues/15237)に向けて進んでいます。これにより、インデックス作成と検索の処理をより柔軟に管理できるモジュール化されたフレームワークが実現します。[Star Tree インデックス](https://github.com/opensearch-project/OpenSearch/issues/15257)や、検索の実行と通信への [Protobuf](https://github.com/opensearch-project/OpenSearch/issues/10684) の導入といった取り組みによってコストがさらに下がり、パフォーマンスが向上して、より大量のデータも効率よく扱えるようになります。ロードマップには、クエリ処理に関する主要な改善もいくつか含まれています。具体的には、[近似](https://github.com/opensearch-project/OpenSearch/pull/13788)の手法による[範囲クエリのパフォーマンス](https://github.com/opensearch-project/OpenSearch/issues/13566)の改善、date histogram などの集計の高速化、[concurrent segment search の強化](https://github.com/opensearch-project/OpenSearch/issues/15136)、[tiered caching](https://github.com/opensearch-project/OpenSearch/issues/13566) による多段のリクエストキャッシュの開発、Rust と SIMD 演算の組み込みです。

**コア依存ライブラリへの貢献**: OpenSearch の基盤となるアーキテクチャを最適化するコミュニティ主導の取り組みの一環として、Lucene 検索ライブラリへの貢献を続けています。代表的な例は、現在進行中の [BKD の doc ID エンコーディング](https://github.com/apache/lucene/pull/13521)に関する作業で、インデックス作成とクエリのパフォーマンスを改善します。こうした貢献によって、OpenSearch は Lucene の最新の改善を取り込み、検索技術の最先端に立ち続けられます。

**ハイブリッド検索の強化**: OpenSearch は、テキストクエリとベクトルクエリを組み合わせるハイブリッド検索によって、検索の関連性を高め続けています。既存のスコアベースの正規化と結合の手法に加えて、OpenSearch は [*reciprocal rank fusion*](https://github.com/opensearch-project/neural-search/issues/865) と呼ばれる順位ベースの手法をリリースする予定です。この手法は検索結果を順位に基づいて結合するもので、ユーザーはスコアの分布を考慮したうえで手法を選べます。さらに、ハイブリッド検索に[ページネーションとプロファイリングの機能](https://github.com/opensearch-project/neural-search/issues/280)を追加し、スコアの正規化と結合の各段階でスコアをデバッグできるようにします。これらの強化によって、より正確で示唆に富む検索結果が得られるとともに、ランキングの過程も把握しやすくなります。

**ユーザー行動のインサイト**: 検索のユーザーは、検索の関連性を高め、手作業を減らすために AI を活用するようになっています。しかし、データのフィードバックループがないと、内部が見えないモデルの学習やチューニングは困難です。ユーザーが検索に関するインサイトを得て、チューニングのフィードバックループを構築できるように、[User Behavior Insights](https://github.com/opensearch-project/OpenSearch/issues/12084) (UBI) をリリースします。UBI は、標準のデータスキーマ、サーバー側の収集コンポーネント、クエリ側の収集コンポーネント、分析用ダッシュボードで構成されます。これにより、ユーザーは検索行動の記録と分析、モデルの学習とファインチューニングを標準的な方法で行えるようになります。

**他のデータベースからの取り込み**: OpenSearch は Data Prepper を使って Amazon DynamoDB や Amazon DocumentDB のデータベースからデータを取り込めるため、これらのデータソースの検索エンジンとして OpenSearch を使えます。Data Prepper は新しい種類のデータベースへの対応を続けており、当面の目標は SQL データベースのサポートです。この新しいソースの種類によって、コミュニティは [Amazon Aurora や Amazon Relational Database Service (Amazon RDS)/MySQL のデータベースを含む](https://github.com/opensearch-project/data-prepper/issues/4561)、さらに多くのデータベースを検索できるようになります。

### ロードマップテーマ 3: 使いやすさ

OpenSearch Dashboards は、OpenSearch ユーザーに直感的なインターフェースと強力な可視化・分析ツールを提供します。また、OpenSearch Dashboards には高度な分析のユースケースに対応する多くの機能とツールが含まれています。これらの使いやすいツールによって、OpenSearch の管理者とエンドユーザーの両方が、データの探索、監視、管理を簡単に行えます。

**より充実したダッシュボード体験**: データの可視化をより直感的で強力にするため、動的でインタラクティブな機能を計画しています。さらに、[複数のデータソース](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/1388)を扱えるようにし、データソースをまたがるアラートなどの連携や操作を 1 つのインターフェースで行えるようにすることを目指しています。この取り組みの一環として、*データセット*という概念を導入する予定です。データセットは OpenSearch Dashboards のインデックスパターンの概念を拡張したもので、リレーショナルデータベースや Prometheus など、異なる種類のデータソースを扱えるようにします。これにより、ユーザーは OpenSearch Dashboards のインターフェースから、さまざまなデータソースのデータにアクセスして可視化できるようになります。また、OpenSearch Dashboards に [*ワークスペース*](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4615)という概念も導入します。ワークスペースは、検索、オブザーバビリティ、セキュリティ分析のそれぞれに特化した画面構成を提供し、ユーザーのワークフローを簡単にします。さらに、ワークスペースのアセットを共同で扱いやすくし、データ接続も改善します。

**サーバーレスダッシュボードと移行**: OpenSearch Dashboards の戦略には、[リリースと配布を OpenSearch エンジンから切り離す](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/5804)ことも含まれています。OpenSearch Dashboards を、OpenSearch のインストールとは独立したスタンドアロンのアプリケーションとして実行できるようにすることを目指しています。OpenSearch Dashboards はワークスペースに基づく独自の認証とアクセス制御を持つようになり、OpenSearch Dashboards の保存済みオブジェクト用に専用のデータベースを使うオプションも提供する予定です。設定とカスタマイズを簡単にするため、[ワンクリックでのインストールとセットアップ](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/7111)を実装し、ユーザーがすぐに使い始められるようにすることを構想しています。また、[プラグイン管理](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/5877)を簡単にし、アプリケーションを再起動せずに OpenSearch Dashboards を拡張できるようにする予定です。旧バージョンの OpenSearch Dashboards や Grafana などの他のツールから、データを円滑に移行できるようにする[移行ツールキット](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/5757)の開発も目指しています。さらに、新しいユーザーに主要な機能とセットアップの手順を案内する[インタラクティブなオンボーディング](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/7035)も実装します。加えて、生成 AI を使ってプラットフォーム内でリアルタイムに支援するライブヘルプを組み込み、ヘルスとステータスの監視を改善してプラットフォームの耐障害性を高める予定です。OpenSearch Dashboards 全体のパフォーマンス改善にも取り組みます。具体的には、アプリケーションと可視化の[読み込み時間を最適化](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4630)し、スムーズで応答の速いユーザー体験を実現します。現状のパフォーマンスのボトルネックを分析し、対象を絞った最適化を実装して、特に大規模または複雑なデータセットを扱う場合の OpenSearch Dashboards のレイテンシーを減らし、応答性を高めます。

### ロードマップテーマ 4: オブザーバビリティ、ログ分析、セキュリティ分析

OpenSearch Project は、オブザーバビリティとセキュリティ分析の機能を強化し続けています。機能を拡張しパフォーマンスを改善しながら、一貫性があり使いやすい体験を作ることに取り組んでいます。2024–2025 年のロードマップでは、ユーザーが期待するコスト効率とスケーラビリティを維持しつつ、より統一された、強力で直感的な体験を提供することに重点を置いています。

**OpenTelemetry のサポート**: OpenSearch は OpenTelemetry Protocol (OTLP) のサポートを組み込むことでオブザーバビリティ機能を強化し、メトリクス、ログ、トレースを取り込めるようにしました。OTLP はベンダーに依存しないプロトコルで、テレメトリーデータの送信方法を標準化しています。これにより、さまざまな種類のオブザーバビリティデータ (トレース、メトリクス、ログ) を OpenSearch に直接送りやすくなります。OpenTelemetry との連携によって、開発チームと運用チームはトレース、メトリクス、ログを 1 つのワークフローで取り込めます。その結果、複雑な分散システム全体でオブザーバビリティデータを収集・分析する方法が、より効率的で標準的なものになります。OpenTelemetry と OTLP を十分にサポートしていることで、OpenSearch は重要なオブザーバビリティデータの保存、分析、可視化のための強力なプラットフォームとなり、インフラストラクチャ全体のシステムパフォーマンスの監視や問題のトラブルシューティングが簡単になります。トレース、メトリクス、ログの管理、監視、分析における課題に対応するため、OpenSearch は OpenTelemetry と互換性のある新しい[スキーマ](https://github.com/opensearch-project/simple-schema)を導入しました。このスキーマは、[OpenSearch カタログ](https://github.com/opensearch-project/opensearch-catalog/releases)を通じて、NGINX、HAProxy、Kubernetes などの一般的なシステム向けの定義済みダッシュボードに対応しています。さらに、異なるテレメトリーデータの生成元から送られた、共通の構造を持つデータに対して、インデックスをまたいだクエリを実行できます。OpenSearch は、新たに出てくるオブザーバビリティのユースケースに対応するためにスキーマの強化を続け、より高度な相関分析とアラートの仕組みを開発していきます。OpenSearch の機能をさらに試すには、[こちらのデモ](https://github.com/opensearch-project/opentelemetry-demo?tab=readme-ov-file#running-this-demo)を参照してください。

**Apache Spark を使った低コストでスケーラブルな分析**: OpenSearch に保存するとコストがかかりすぎたり、データ量が多くてスケーラビリティに懸念があったりするため、コミュニティのメンバーの多くは OpenSearch の外にあるコスト最適化されたクラウドストレージにデータを保存しています。これまで、OpenSearch の外にあるデータを分析するには、ツールを切り替えるか、その場限りの取り込みパイプラインを作る必要がありました。[OpenSearch と Apache Spark の連携](https://github.com/opensearch-project/OpenSearch/issues/14524)を使うと、OpenSearch の外にあるデータを分析でき、ストレージコストを最大 90% 削減できる可能性があります。OpenSearch は、[Spark Streaming を使ってクラウドストレージ上のデータをインデックス化する機能](https://github.com/opensearch-project/opensearch-spark)のサポートを追加しました。当然、アナリストは OpenSearch のインデックスとクラウド上のデータを結合したいと考えます。今後リリースする Iceberg 互換の[テーブルフォーマット](https://github.com/opensearch-project/OpenSearch/issues/8639)によって、OpenSearch のインデックスとクラウドストレージの間で複雑な join を実行できるようになり、プラットフォームをまたいだデータ分析がしやすくなります。さらに、このテーブルはインデックス機能を組み込むことで Iceberg を拡張し、テキストフィールドの検索インデックス、ベクトルインデックス、地理空間インデックスを作成できるようにします。クエリの実行時には、これらのインデックスが自動的に使われ、全文検索、ニューラル検索、地理空間検索が最適化されます。当初、この機能は Iceberg と完全に互換性のあるカスタマイズ版の Iceberg をベースにし、*OpenSearch Table* という名前になる可能性があります。この機能が Iceberg 本体に統合されれば、すべてのクエリエンジンで利用できるようになります。

**統一されたクエリ体験 (PPL と SQL の橋渡し)**: 2024 年末までに、Discover 内で SQL と PPL を共通のインターフェースに統合します。この統合によって、アナリストはツールを切り替えずに好みの言語を使えるようになり、作業の効率が上がります。クエリを書きやすくするため、オートコンプリートと入力候補の提示の機能も追加します。2025 年に向けては、OpenSearch の PPL と SQL の機能を大きく強化する計画です。[PPL](https://github.com/orgs/opensearch-project/projects/214/views/2) では、[JOIN](https://github.com/opensearch-project/sql/issues/2913)、lookup、JSON 検索の機能を含む 30 以上の新しい PPL のコマンドと関数を導入します。これらの追加によって、特にオブザーバビリティとセキュリティの分野で、より高度な分析を実行できるようになります。SQL エンジンも、標準化と相互運用性に重点を置いた[大規模なアップグレード](https://github.com/opensearch-project/sql/issues/2674)を進めています。ベクトル検索、地理空間検索、高度な SQL クエリがサポートされ、さらに強力な分析が可能になります。

**Discover を分析の中心に**: [Discover を分析ワークフローの主要な入口](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/8069)に位置付けます。近いうちに、Discover の画面を離れることなく、クエリの絞り込みから可視化の作成、トレース分析、レポートの生成、アラートの設定へと移れるようになります。こうして各機能をつなげることで、ワークフローが簡単になり、時間を節約でき、作業の切り替えも減ります。ここで挙げたワークフローにコミュニティの関心があることは把握していますが、機能は汎用的に作るため、コミュニティは自分たちのニーズに合わせたカスタムのワークフローを簡単に組み込めます。

**オブザーバビリティツールの強化**: OpenSearch は、既存の機能とユーザー体験を強化するため、いくつかの新しいオブザーバビリティ機能に取り組んでいます。その 1 つが [correlation zones フレームワーク](https://github.com/opensearch-project/opensearch-catalog/issues/123)の開発です。このフレームワークは、重大な問題をより効率よく特定することで、サイトリライアビリティエンジニア (SRE) の日常業務を簡単にし、自動化することを目指しています。フレームワークは異常やインシデントを相関ゾーンに分類するため、SRE は常時監視する必要が減り、重要な部分に集中できます。さらに、OpenSearch は [Trace Analytics](https://github.com/opensearch-project/dashboards-observability/issues/2141) プラグインの最適化も進めています。ストレージ機能の改善、UI の強化、クエリパフォーマンスの向上、他の OpenSearch Dashboards プラグインとの円滑な連携を追加します。これには、設定の保存機能、カスタムインデックスとクラスタをまたぐクエリのサポート、ログ、トレース、メトリクスの相関の改善が含まれます。OpenSearch はダッシュボードでの [PromQL](https://github.com/opensearch-project/dashboards-observability/issues/2139) のサポートにも取り組んでいます。これにより、ユーザーは Prometheus のデータソースに直接クエリを実行できるようになり、オブザーバビリティ機能とデータ連携の選択肢がさらに広がります。

**Data Prepper**: Data Prepper を使うと、コミュニティはトレース、ログ、メトリクスを OpenSearch に取り込めます。現在、これらのシグナルを取り込む主な手段は、gRPC、HTTP、Apache Kafka を経由する OpenTelemetry と、Amazon S3 からの読み込みです。コミュニティは OpenSearch にデータを取り込む別の手段も求めており、Data Prepper はそれらのサポートを計画しています。1 つ目は [Amazon Kinesis ソース](https://github.com/opensearch-project/data-prepper/issues/1082)で、ストリーミングデータでよく使われている Amazon Kinesis からデータを取得できるようになります。2 つ目として、既存の OpenSearch API を使ってデータを取り込むための[新しい OpenSearch API ソースの提供](https://github.com/opensearch-project/data-prepper/issues/4180)を計画しています。この API は、当初は [OpenSearch Bulk API](https://github.com/opensearch-project/data-prepper/issues/248) を使ったリクエストを受け付け、今後は他のドキュメント更新 API にも対応します。3 つ目として、Data Prepper はシンクとして [Apache Kafka をサポート](https://github.com/opensearch-project/data-prepper/issues/1986)します。現在も Data Prepper を使って Apache Kafka から読み込むことはできますが、Kafka クラスタへの取り込みツールとして Data Prepper を使うことへの関心が高まっています。Data Prepper の主要なユースケースの 1 つはオブザーバビリティと分析であり、メンテナーとコミュニティはこれらの重要なユースケースに向けて Data Prepper の機能を改善し続けています。

**セキュリティ分析**: 私たちの使命は、セキュリティチームと運用チームが脅威や運用上の問題をすばやく発見して切り分けられるようにし、業務への影響を最小限に抑え、機密データを保護することです。OpenSearch のユーザーは、セキュリティと運用のデータをクラスタに取り込み、リアルタイムのセキュリティ脅威の検出と相関分析、セキュリティイベントの調査、運用傾向の可視化を行って、有益なインサイトを得ています。[Security Analytics](https://github.com/opensearch-project/security-analytics) は、一般的なセキュリティイベントログ向けの 3,300 を超える脅威検出ルールの組み込みライブラリ、脅威インテリジェンスのフレームワーク、リアルタイムの検出ルールエンジン、インシデント対応チームに通知するアラート機能、イベント間の関連を特定する相関ルールエンジンを提供しています。今後 1 年で、ユーザーが脅威をより速く発見して対処できるように、統一された体験を作ります。検出器を作成しなくてもセキュリティのインサイトを得られるようにし、新しいセキュリティログの種類へのサポートを広げ、新しい脅威インテリジェンスフィードとの連携を追加し、データマッピングのワークフローを簡単にします。既存のワークフローに生成 AI の機能を組み込み、スキルレベルを問わずユーザーが脅威検出の設定、セキュリティルールの作成、セキュリティのインサイトや修復手順の取得を簡単に行えるようにします。さらに、コンプライアンスや調査の目的で過去のログをクエリして分析できるように、調査ワークフローを改善します。ServiceNow や PagerDuty などのインシデント対応システムやケース管理システムとのネイティブな連携によって、ユーザーは更新情報を 1 か所で監視できるようになります。

### ロードマップテーマ 5: コスト、パフォーマンス、スケーラビリティ

**検索のパフォーマンスと新しいクエリエンジン**: データ量が増え、ワークロードが複雑になる中で、価格性能は引き続き OpenSearch ユーザーにとって最優先の事項です。[以前の記事](https://opensearch.org/blog/opensearch-performance-2.14/)で紹介したとおり、OpenSearch は最近、エンジンのパフォーマンスを大きく改善しました。OpenSearch 1.0 と比べて、最近の OpenSearch のバージョンでは、テキストクエリが 50%、複数語のクエリが 40% 改善し、term クエリは 100 倍、date histogram は 50 倍高速になっています。これらの改善は、[パフォーマンスロードマップ](https://github.com/orgs/opensearch-project/projects/153)にまとめたエンジンのパフォーマンス最適化によるものです。このロードマップには、[ドキュメントの並べ替え](https://github.com/opensearch-project/OpenSearch/issues/12257)、[クエリの書き換え](https://github.com/opensearch-project/OpenSearch/issues/12390)、[動的な枝刈り](https://github.com/opensearch-project/OpenSearch/issues/11959)、件数のみのキャッシュといった今後の取り組みも含まれています。さらに OpenSearch コミュニティは、カスタムエンジン、並列化、組み合わせ可能なアーキテクチャといった新しい技術を、すべてオープンソースの枠組みの中で取り入れるため、コアエンジンを進化させる取り組みを始めています。これには、[インデックス作成と検索の分離](https://github.com/opensearch-project/OpenSearch/issues/14596)に向けたエンジンの再設計と、よりモジュール化された柔軟なシステムの提供が含まれます。また、クライアントとサーバー間の通信に [gRPC](https://github.com/opensearch-project/OpenSearch/issues/15190) のような効率的なバイナリ形式を使い、ノード間のメッセージングに [Protobuf](https://github.com/opensearch-project/OpenSearch/issues/6844) を使うことで通信を高速化する取り組みは、初期段階で有望な結果が出ています。Lucene 本体への貢献を積極的に続けながら、大規模環境でのエンジンのパフォーマンスをさらに高めるため、[クラウドネイティブなアーキテクチャ](https://github.com/opensearch-project/OpenSearch/issues/14637)の構築にも力を入れています。

**アプリケーションベースのコンテキストテンプレート**: [アプリケーションベースのコンテキストテンプレート](https://github.com/opensearch-project/OpenSearch/issues/12683)は、ユースケースごとの定義済みテンプレートで、そのユースケースに適した設定をまとめて提供します。たとえば、[logs テンプレート](https://github.com/opensearch-project/opensearch-system-templates/blob/main/src/main/resources/org/opensearch/system/applicationtemplates/v1/logs.json)を基に作成したインデックスには、Zstd 圧縮コーデックと `log_byte_size` マージポリシーが設定されます。この設定によってディスク使用量が減り、全体的なパフォーマンスが向上します。マルチフィールドインデックスは、複数のフィールドをまたいで検索するクエリでもレイテンシーを一定に保つことを目指しています。マルチフィールドインデックスの最初の実装は [Star Tree インデックス](https://github.com/opensearch-project/OpenSearch/issues/12498)として利用できます。ロードマップには、メトリクス、トレース、イベント向けなど、コンテキストに応じたテンプレートを追加する計画が含まれています。また、Star Tree インデックスを含む専用の最適化によって、既存のテンプレートを強化することも目指しています。

**シャード管理のスケーリング**: [シャード分割](https://github.com/opensearch-project/OpenSearch/issues/12918)は、読み取りと書き込みのトラフィックを止めずに、サイズやスループットに応じてシャードをスケーリングする機能の提供を目指しています。検索のユースケースでは、プライマリシャードの数を事前に予測するのが難しい場合があります。その結果、OpenSearch クラスタに負荷が集中し、パフォーマンスに影響が出ることがあります。シャードをホストするノードのリソースが不足し、Lucene インデックス内のドキュメント数のハードリミット (20 億) に達する可能性もあります。現在、この問題を解決する方法として、ドキュメントの再インデックスとインデックスの分割の 2 つがあります。ドキュメントの再インデックスでは、インデックス全体を、プライマリシャードの数がより多い新しいインデックスに再インデックスします。この処理は非常に遅く、追加のコンピューティングリソースと I/O が必要です。インデックスの分割では、まずインデックスを read-only に設定してから全シャードを分割するため、ユーザーにとっては書き込みが停止する時間が発生します。さらに、Split API はシャード単位の粒度で分割できないため、負荷の集中している 1 つのシャードだけを個別にスケーリングすることはできません。インプレースのシャード分割は、これらの制限を解消し、より総合的にシャードをスケーリングする方法を提供します。大きなクラスタを運用するうえでの課題の 1 つは、一連の配置制約を守りながら、多数のシャードを最適に割り当てることです。すべての配置の決定は順番に実行されるため、クラスタマネージャーはインデックスの作成や設定の更新といった他の重要な操作を優先できず、それらの操作が最終的にタイムアウトすることがあります。この問題に対応するため、すべての配置の決定を[最適化](https://github.com/opensearch-project/OpenSearch/issues/15872)し、処理時間に[上限を設けて](https://github.com/opensearch-project/OpenSearch/pull/14848)早く終わるようにすることで、重要なタスクが待たされ続けることを防ぎます。

**リモートストレージと自動ストレージ階層化**: OpenSearch はすでにリモートストアのインデックスを提供しており、耐久性とインデックス作成のパフォーマンスを改善しています。このアーキテクチャを基に、エンドツーエンドの[多層ストレージ](https://github.com/opensearch-project/OpenSearch/issues/3739)を提供する計画です。これにより、ユーザーはコストとパフォーマンスの最適なバランスを得られます。[warm 層](https://github.com/opensearch-project/OpenSearch/issues/12809)は、コンピューティングリソースあたりにより多くのストレージを扱い、すべてのデータをローカルに置かなくても [warm データに対するインタラクティブな検索](https://github.com/opensearch-project/OpenSearch/issues/13806)を維持します。オンデマンドの cold 層はコンピューティングとストレージを分離し、ユーザーは大量のデータを保存して、必要なときに検索可能にできます。さらに、ユーザーのインデックス設定を簡単にするため、ユースケースごとの新しいインデックステンプレートを導入します。

**プルベースの取り込み**: 外部のイベントストリームからイベントを取得するネイティブの[プルベースの取り込み](https://github.com/opensearch-project/OpenSearch/issues/10610)には、現在のプッシュベースのモデルと比べて利点があります。取り込みスループットの急増にうまく対応できることと、インデックス作成ノードで translog が不要になることです。OpenSearch はプルベースのインデックス作成をサポートするように拡張でき、優先度に基づく取り込みも可能になります。時間的制約のある重要な更新を優先度の低いイベントから切り離し、取り込みが急増したときは優先度の低いイベントを抑制して対応できます。

**リモートストレージを使うクラスタ向けの次世代スナップショット**: [Snapshots v2](https://github.com/opensearch-project/OpenSearch/issues/15057) は、リモートストレージを使うクラスタでスナップショットのスケーラビリティを高め、クラスタマネージャーでのシャードごとの状態更新への依存を減らすことを目指しています。新しいスナップショットは、タイムスタンプに基づくピン留めの方式を使います。スナップショット作成時にシャードレベルのファイルを特定する代わりに、スナップショットのタイムスタンプをピン留めし、ファイルの特定はリストア時まで遅らせます。この方式によってスナップショットの処理が大幅に速くなり、大規模なクラスタでもスナップショット操作が数分で完了するとともに、データのバックアップに伴う計算負荷も大きく減ります。タイムスタンプのピン留めは、[Point-In-Time-Restore (PITR)](https://github.com/opensearch-project/OpenSearch/issues/1147) など、今後の機能の基本的な構成要素になります。

**管理 API のスケーリング**: 大規模なクラスタ構成では、最新の状態がローカルやリモートストアにある場合でも、複数の管理 API がアクティブなクラスタマネージャーノードから cluster state を取得するため、クラスタマネージャーノードがスケーリングのボトルネックになります。現在進めている最適化によって、ほとんどの場合、コーディネーターノードは[リクエストをクラスタマネージャーノードに転送せずに管理 API に応答](https://github.com/opensearch-project/OpenSearch/pull/12252/)できるようになります。また、CAT Shards や CAT Snapshots などの API では、クラスタが 10 万シャード以上に拡大するとレスポンスのサイズが大きくなります。これらの API に[ページネーション](https://github.com/opensearch-project/OpenSearch/issues/14258)と[キャンセル](https://github.com/opensearch-project/OpenSearch/issues/13908)を導入し、メタデータのサイズに関係なく効率よく動作し続けるようにする予定です。Stats API と Cluster API にも複数の最適化を実装しています。これにより重複した処理がなくなり、ユーザーのリクエストを受け取ったコーディネーターノードに応答する前に、データノード側で[事前集計](https://github.com/opensearch-project/OpenSearch/pull/14426)を行うようになります。

### ロードマップテーマ 6: 安定性、可用性、耐障害性

OpenSearch は、他の分散システムでも使われている Lucene 検索エンジンを基盤として、大規模な検索と分析の機能を提供するように設計されています。OpenSearch Project は、安定性と耐障害性を改善し、サービスの可用性を高めることに時間と労力を注いできました。以下に、計画している主要な取り組みをいくつか紹介します。

[**コーディネーターレベルのレイテンシーの可視化**](https://github.com/opensearch-project/OpenSearch/issues/7334): この取り組みにより、ユーザーは OpenSearch における検索リクエスト実行の各フェーズを把握できるようになります。この可視化は、各フェーズのレイテンシーのメトリクスを監視して、ワークロードに起きている変化を統計的に見つけたい場合に特に役立ちます。最近導入したコーディネーターのスローログを使うと、「遅い」リクエストを、各検索フェーズに費やした時間の内訳とともに記録できます。これまでは、このような内訳は query フェーズと fetch フェーズでしか取得できませんでした。

[**Query Insights**](https://github.com/opensearch-project/OpenSearch/issues/11429): 最近、計算コストの高いクエリ (上位 N 件のクエリ) をユーザーが確認できる機能を導入しました。今後は、より包括的な分析を提供するため、OpenSearch を OpenTelemetry などの外部のメトリクスコレクターと連携させる予定です。現在は、レイテンシー、CPU、メモリ使用率、さらにはクエリの構造など、さまざまなメトリクスに基づいてクエリを分析できます。実行プロファイルの可視化をサポートすることで、ユーザーはワークロードの実行におけるボトルネックを簡単に特定できるようになります。十分なインサイトデータが集まれば、AI/ML を使ってレコメンデーションシステムを構築し、最終的にはユーザーがほとんど手を加えなくてもクラスタの設定を自動で管理できるようにします。

[**クエリの耐障害性**](https://github.com/opensearch-project/OpenSearch/issues/1329): クラスタの安定性に対する大きなリスクの 1 つは、メモリを消費し続ける暴走クエリです。こうしたクエリはメモリ不足を引き起こし、深刻な結果を招く可能性があります。search backpressure は、OpenSearch のホストのメモリや CPU が不足しているときに、こうした問題のあるクエリを自動で特定して終了させる仕組みを導入します。サーキットブレーカーやスレッドプールのサイズのしきい値といった既存の仕組みは汎用的な対策ですが、問題のあるクエリを狙って対処するものではありません。新しい search backpressure と強制キャンセルの手法は、こうした制限に対処するように設計されています。

[**ワークロード管理**](https://github.com/opensearch-project/OpenSearch/issues/11061): OpenSearch の環境には多数のテナントが存在することが多く、すべてのテナントが同じサービス品質 (QoS) を受けます。しかしこれは、不慣れなテナントが想定以上のクラスタリソースを消費し、他のテナントの体験を悪化させる可能性があることを意味します。アドミッションコントロールと search backpressure はクラスタの安定性をベストエフォートで確保しますが、一貫した QoS を保証するものではありません。クエリグループの導入によって、OpenSearch クラスタのシステム管理者は、検索ワークロードに対してテナント単位でパフォーマンスを分離し、テナントごとのクエリグループを管理し、テナントのワークロードにリソースベースの上限を適用できるようになります。この強化によって、システム管理者は一部のワークロードの実行を他より優先できるようになり、QoS の保証レベルがさらに向上します。

[**cluster state の管理**](https://github.com/opensearch-project/OpenSearch/issues/13257): クラスタマネージャーノードは、クラスタ内のすべての管理操作を管理します。これらの操作には、インデックスの作成と削除、既存のインデックスのフィールドの更新、スナップショットの作成、ノードの追加と削除が含まれます。インデックスや、その他のエンティティ (データストリーム、テンプレート、エイリアス、スナップショット、プラグインが保存するカスタムエンティティ) に関するメタデータは、cluster state と呼ばれるデータ構造に格納されます。cluster state への変更はすべてクラスタマネージャーノードが処理し、そのノードのローカルディスクに永続化します。OpenSearch はバージョン 2.12 から、耐久性を保証するために cluster state をリモートに保存する機能をサポートしています。リモートの cluster state を導入したことで、リモートストアを使うクラスタでは、すべてのクラスタマネージャーノードを入れ替えてもデータが失われません。クラスタマネージャーノードは cluster state の更新を処理し、更新後の状態をクラスタ内のすべてのフォロワーノードに送信します。クラスタマネージャーノードは更新後の状態をクラスタ内のすべてのノードに公開する役割を担っているため、状態のサイズとフォロワーノードの数が増えるにつれて、クラスタマネージャーノードの負荷は大きくなります。これはクラスタの安定性と可用性に影響します。クラスタマネージャーノードの負荷を減らすため、cluster state の公開にリモートストアを使うことを提案しています。クラスタマネージャーノードは cluster state 全体をリモートストアに公開し、各フォロワーノードはそれをダウンロードします。公開される cluster state には、クラスタ内の各データノードに割り当てられたシャードの対応関係を保持する[シャードルーティングテーブル](https://github.com/opensearch-project/OpenSearch/issues/14164)のような一時的なエンティティも含まれます。クラスタマネージャーノードは cluster state 全体を公開する代わりに、新しい状態が利用可能になったことと、その状態のリモートの場所だけを伝えます。状態をリモートで公開することで、cluster state の変更時にクラスタマネージャーノードで発生するメモリ、CPU、トランスポートスレッドの負荷が減ります。また、すべてのノードが cluster state 全体を保持する必要がなくなり、データノードやコーディネーターノードは必要なエンティティをオンデマンドでダウンロードできるようになります。これは、よりクラウドネイティブなアーキテクチャを目指す私たちの方針に沿ったものです。リモート公開は OpenSearch 2.17 で一般提供される予定で、今後のバージョンでさらに強化する予定です。

[**Data Prepper のパイプライン DLQ**](https://github.com/opensearch-project/data-prepper/issues/3857): Data Prepper は、OpenSearch がダウンしている間はデータをバッファリングし、クラスタが利用できない状態が続く場合は最終的にデッドレターキュー (DLQ) に書き込むことで、耐障害性を提供しています。現在サポートしている DLQ の書き込み先は、ローカルファイルと Amazon S3 です。現状の制限として、データが DLQ に送られるのはシンクへの書き込みに失敗した場合だけです。パイプライン内での処理中など、それ以外の失敗ではデータは DLQ に送られません。提案中のパイプライン DLQ を使うと、Data Prepper は失敗したイベントを DLQ に送るか、そのまま下流に送り続けるかを選べるようになり、どちらにするかはパイプラインの作成者が決められます。これにより、パイプライン全体でデータの耐障害性が向上します。さらに、パイプライン DLQ は他のパイプラインと同じく 1 つのパイプラインとして扱われ、Apache Kafka など、Data Prepper がサポートする任意のシンクに書き込めます。

### ロードマップテーマ 7: セキュリティ

セキュリティは、最新のワークロードにとって最も基本的な前提条件です。OpenSearch では、セキュリティ機能は主に Security プラグインで実装されており、豊富な機能を提供しています。具体的には、さまざまな認証バックエンド (SAML、JWT、LDAP)、認可の基本機能、きめ細かなアクセス制御 (ドキュメントレベルセキュリティとフィールドレベルセキュリティ、DLS/FLS)、転送中の暗号化などです。OpenSearch では[新しいプラグイン機能が急速に開発されており](https://github.com/orgs/opensearch-project/projects/206/views/11?sliceBy%5Bvalue%5D=Security)、コミュニティからの関心も高まっています。この成長は、セキュリティ面で重要な影響も伴います。また、セキュリティのためにパフォーマンスを犠牲にしてはなりません。これらの課題に対応するため、OpenSearch はセキュリティを強化する次の取り組みに注力しています。

[**プラグインリソースの権限**](https://github.com/opensearch-project/security/issues/4500): 既存のユースケースをサポートしつつ、リソースの共有をより細かく制御できる、プラグインリソースの共有の仕組みを開発しています。対象となるリソースの例として、ML Commons プラグインのモデルグループ、Time Series Analytics プラグインの異常検出器、Alerting プラグインの検出器があります。

[**プラグインの分離**](https://github.com/opensearch-project/security/issues/4439): OpenSearch は、プラグインに対してゼロトラストのモデルへ移行しています。クラスタ管理者は、インストール前にプラグインが要求する[すべての権限を確認](https://github.com/opensearch-project/security/issues/2860)できるようになります。

[**権限評価の最適化**](https://github.com/opensearch-project/security/issues/3870): パフォーマンスは OpenSearch の重点項目です。Security プラグインの中に、特にインデックスの数やユーザーにマッピングされたロールの数が多いクラスタで、パフォーマンスを大きく改善できる箇所を特定しました。

[**API トークン**](https://github.com/opensearch-project/security/issues/4009): API トークンは、権限をトークンに直接関連付けることで、OpenSearch クラスタを操作する新しい方法を提供します。クラスタ管理者は、発行したトークンとその利用状況をすべて確認し、制御できます。

[**使いやすさ**](https://github.com/opensearch-project/security-dashboards-plugin/issues/2070): クラスタ管理者のセキュリティ設定を簡単にすることを目指しています。便利なセキュリティ機能の多くは、OpenSearch Dashboards から操作できないため、あまり使われていません。これに対応するため、管理者がレートリミッターを設定して認証されていない攻撃者からクラスタを保護できる、セキュリティ用のダッシュボードページを追加します。

今後は、[認可などのセキュリティの基本機能を切り出してプラグイン化](https://github.com/opensearch-project/security/issues/4702)し、Open Policy Agent (OPA) や Cedar など、ポリシー評価のための新しいオープン標準と連携できるようにする可能性もあります。

### ロードマップテーマ 8: モジュラーアーキテクチャ

OpenSearch は、クラウドネイティブなユースケースに向けて、**適切にカプセル化された機能の迅速な開発と柔軟なデプロイアーキテクチャ**を可能にするため、十分にサポートされたモジュール性の実現に取り組んでいます。これまで OpenSearch は、レプリケーションや耐久性などのすべての機能をクラスタ内で実装するクラスタモデルとしてデプロイ・運用されてきました。プロジェクトは自然な形で成長し、プラグインを通じて多くの拡張ポイントを提供してきましたが、その中核はいまもモノリシックなサーバーモジュールに依存しており、アーキテクチャ全体で密結合になっています。世界中に分散したコミュニティの中でプロジェクトが成長するにつれて、このモノリシックなアーキテクチャは維持できないボトルネックになっていきます。次世代のクエリエンジンのような新しい取り組みは、密結合のコンポーネントでは実現できません。さらに、Java Security Manager は Java ランタイムから非推奨化・削除される予定であり、推奨される代替手法 ([shallow sandboxing](https://inside.java/2021/04/23/security-and-sandboxing-post-securitymanager/)) は、[適切にモジュール化されたコードを前提とする新しい言語機能](https://github.com/opensearch-project/OpenSearch/issues/1588)の利用に依存しています。[モジュール化の取り組み](https://github.com/opensearch-project/OpenSearch/issues/5910)の全体的な目標は、クラスタの機能を強くカプセル化しつつ、同じ OpenSearch のコアコードをすべての形態 (たとえば、オンプレミスのクラスタや大規模なマネージドのサーバーレスサービス) で実行できるようにすることです。これにより、プロジェクト全体で、より独立した開発と新しい取り組みが進めやすくなります。

### ロードマップテーマ 9: リリースとプロジェクトの健全性

すべてのロードマップテーマにわたって、コードの改善から機能リクエストまでさまざまな貢献が寄せられる中、OpenSearch コミュニティは協力してコードベースの安定性を維持し、すべてのアクティブなブランチで CI/CD パイプラインが成功し続けるようにしています。これにより、新しいコントリビューターと既存のコントリビューターの両方にとって信頼できる基盤ができ、バグが減り、機能の完全性が守られます。リポジトリの健全性を示す主要なメトリクスは、[Ops Dashboard](https://metrics.opensearch.org/_dashboards/app/dashboards#/view/f1ad21c0-e323-11ee-9a74-07cd3b4ff414?_g=(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:now-4y,to:now))&_a=(description:'OpenSearch%20Ops%20Metrics',filters:!(),fullScreenMode:!f,options:(hidePanelTitles:!f,useMargins:!t),query:(language:kuery,query:''),timeRestore:!t,title:'OpenSearch%20Ops%20Metrics',viewMode:view)) で公開されています。

OpenSearch の[リリースプロセス](https://github.com/opensearch-project/.github/blob/main/RELEASING.md)は完全に自動化されており、OpenSearch Benchmark などの製品ではワンクリックでリリースできる仕組みもあります。各製品は[セマンティックバージョニング (semver)](https://opensearch.org/blog/what-is-semver/) に従っており、互換性を壊す変更はメジャーバージョンでのみ行われます。リリースは、コードフリーズとリリース候補の生成から始まる決められた[スケジュール](https://opensearch.org/releases.html#release-schedule)に沿って進み、手作業による承認を不要にする自動化されたワークフローで実行されます。また、リリースパイプラインを最初から最後まで効率化し、状況を把握できるようにするため、[Central Release Dashboard](https://opensearch.org/release-dashboard) を構築しています。

## 参加するには

本記事で紹介したすべての新しい取り組みを成功させるには、コミュニティの参加が欠かせないと考えています。オープンソースコミュニティの皆さんに、ロードマップを確認し、フィードバックを寄せ、OpenSearch Project に貢献していただくようお願いします。皆さんのインサイトと貢献は、これらの目標を達成し、OpenSearch を改善し続けるうえで非常に貴重なものです。

GitHub issue を作成し、[機能リクエストのテンプレート](https://github.com/opensearch-project/.github/blob/main/.github/ISSUE_TEMPLATE/FEATURE_REQUEST_TEMPLATE.md)に従えば、いつでも[新しいアイデアや機能を提案](https://github.com/opensearch-project/.github/blob/main/FEATURES.md)できます。提案した機能は、対応するラベル (Meta、RFC、Roadmap など) を付けることで[公開ロードマップ](https://github.com/orgs/opensearch-project/projects/206/views/11)に掲載されます。ロードマップには全リポジトリの該当 issue が自動で反映され、わかりやすいようにテーマ別に分類されます。プロセスの改善に関する質問や提案があれば、気軽に連絡するか、[GitHub](https://github.com/opensearch-project) で直接貢献してください。

皆さんの参加は OpenSearch の将来を形作るものなので、ぜひ積極的にプロジェクトに参加してください。コミュニティに関わり、アイデアを共有し、開発に貢献することで、新しい取り組みを推進し、プロジェクトを改善するうえで重要な役割を担うことになります。オープンソースへの継続的なご支援とご協力に感謝します。

*本記事の作成にご協力いただいた Karthikeyan Ramasamy (Uber)、Shuyi Z. (Uber)、Shubham Gupta (Uber)、George Luong (Slack/Salesforce)、Austin Lee (Aryn)、Andriy Redko (Aiven)、Yuncheng Lu (ByteDance)、Tianjin Li (Cohere)、および AWS のコントリビューター (Anandhi Bumstead、Carl Meadows、Michael Froh、Shweta Thareja、Saurabh Singh、Kunal Khatua、Andrew Ross、Sean Zheng、Anirudha Jadhav、Gopala Krishna Ambareesh、Yan Zeng、Huan Jiang、Vamshi Vijay Nakkirtha、Craig Perkins、Jiaxiang (Peter) Zhu、Joshua Bright、David Venable、Bukhtawar Khan、Prabhakar Sithanandam、Ranjith Ramachandra、Sorabh Hamirwasia、Charlie Yang、Rohit Wali、Peng Huo、Fanit Kolchina) に心より感謝します。*
