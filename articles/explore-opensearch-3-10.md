---
title: "[翻訳] OpenSearch 3.10 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "vectorsearch", "prometheus", "security"]
publication_name: "opensearch"
published: true
published_at: 2026-11-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/explore-opensearch-3-10/

## ハイブリッド検索の簡素化、AI エージェント向けオブザーバビリティの拡充、保存済みデータの取り込み

OpenSearch 3.10 では、オブザーバビリティ、検索、クラスタ運用の各領域に機能が追加されました。アプリケーションと AI エージェントの状態をより深く把握できるようになり、AI を活用した検索はよりシンプルで挙動を予測しやすくなりました。データの取り込みと復旧にも新しい手段が加わっています。OpenSearch 3.10 の主な新機能は以下の通りです。

- OpenSearch Observability Stack で、アプリケーションと AI エージェントの調査を速く進められるようになりました。依存先のデータベース、キュー、外部 API をサービスマップに表示でき、エージェントの会話をトレースして失敗した呼び出しまでたどれます。
- Vega / Vega-Lite の可視化から Prometheus のメトリクスをクエリできるようになりました。
- 時間範囲によるインデックスの絞り込みとクロスクラスタクエリのサポートにより、PPL クエリが高速化しました。
- 新しい fusion mode により、検索パイプラインなしでハイブリッドクエリを実行できるようになりました。
- Google Gemini Enterprise Agent Platform 上のモデルに、少ない手順で接続できるようになりました。
- 実験的機能として、LLM がクエリ全体を書く代わりに検索テンプレートを埋める方式が加わり、エージェント検索の挙動を予測しやすくなりました。
- pull-based ingestion の取り込み元が、オブジェクトストレージに保存されたデータにも広がりました。
- スナップショットからプラグインの状態を正しく復元できるようになりました。

OpenSearch 3.10 は[ダウンロード可能](https://opensearch.org/downloads/)です。以下で新機能を詳しく紹介します。変更点の全リストは[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-3.10.0.md)を参照してください。

## オブザーバビリティと分析

OpenSearch 3.10 では、[OpenSearch Dashboards](https://opensearch.org/platform/opensearch-dashboards/) から離れずに、症状から原因までたどれるようになりました。[Application Performance Monitoring](https://opensearch.org/platform/performance-monitoring/) (APM) のサービスマップには、サービスが依存しているデータベース、キュー、サードパーティ API が表示されるようになりました。[**Agent Traces**](https://docs.opensearch.org/latest/observing-your-data/agent-traces/index/#the-agent-traces-workflow) では AI エージェントの会話を追いかけ、失敗した LLM 呼び出しやツール呼び出しを特定できます。新しいグラフは visualization editor から作るのが基本になり、Vega の可視化で Prometheus のメトリクスも表示できるようになりました。PPL は、選択した時間範囲の外にあるインデックスを読み飛ばせるようになり、`flat_object` フィールドとリモートクラスタもクエリできるようになりました。これらの機能のいくつかは、[OpenSearch Observability Stack](https://opensearch.org/platform/observability-stack/) と [Data Prepper](https://docs.opensearch.org/latest/data-prepper/) 2.17 を必要とします。Data Prepper は OpenSearch 本体とは別にバージョン管理されています。

### データベース、キュー、外部 API をサービスマップに表示

OpenSearch 3.10 と Data Prepper 2.17 は、サービスが呼び出すデータベース、メッセージキュー、外部 API を検出できます。検出した依存先は APM に直接表示されます。Data Prepper はこれらの依存先をクライアントスパンから見つけ出します。対象には PostgreSQL、Valkey、Redis、Kafka、外部 HTTP サービス、LLM エンドポイントが含まれ、依存先側に計装を入れる必要はありません。APM では、各依存先が種別付きのノードとして表示され、それぞれ固有の rate、error、duration (RED) メトリクスを持ちます。トポロジーマップと **Services** カタログでは依存先がサービスと並んで一覧表示され、カタログは種別で絞り込めます。[**Discover Traces**](https://docs.opensearch.org/latest/observing-your-data/exploring-observability-data/discover-traces/) で 1 件のトレースを開いたときのトレースマップ、ウォーターフォール、トポロジーカードにも、同じ依存先が表示されます。APM のグラフには、すべての依存先のグラフで連動して動くクロスヘアが付きました。レイテンシの急上昇部分を拡大したり、[**Discover Metrics**](https://docs.opensearch.org/latest/observing-your-data/exploring-observability-data/discover-metrics/) で開いたりして、問題の原因が自分のコードにあるのか、データベース、キュー、サードパーティ API にあるのかを判断できます。詳細は [Services](https://observability.opensearch.org/docs/apm/services/) と [Service map](https://observability.opensearch.org/docs/apm/service-map/) を参照してください。

以下の図に、データベースとメッセージキューで絞り込んだ APM の **Services** カタログを示します。各依存先にレイテンシ、スループット、失敗率が表示されています。

![データベースとメッセージキューで絞り込んだ APM の Services カタログ。各依存先にレイテンシ、スループット、失敗率が表示されている](/images/explore-opensearch-3-10/5511a28e3a64.png)

### AI エージェントの会話をセッションから失敗した呼び出しまでトレース

AI エージェントを本番環境で動かすようになると、他のワークロードと同じように監視する必要があります。OpenSearch 3.10 と Data Prepper 2.17 では、**Agent Traces** に **Sessions** ビューが追加されました。このビューは、`gen_ai.conversation.id` 属性を使ってエージェントの実行を複数ターンの会話単位にまとめます。各セッションには最初のメッセージ、所要時間、トレース数、合計トークン数が表示され、フィルタでエラーのあるセッションだけに絞り込めます。会話をターンごとに読み進め、失敗したターンを開くと、失敗した LLM 呼び出しやツール呼び出しと、その呼び出しが使ったトークン数を確認できます。トレースのフライアウトには新しく **Related logs** タブが追加され、トレース中に出力されたログが一覧表示されます。スパンごとにそのスパンのログが表示されるため、失敗したツール呼び出しから対応するログ行をたどれます。エージェントを呼び出すチャットエンドポイントのように、HTTP サービスの中で動くエージェントもエージェント実行として検出されるようになりました。これにより、コードを変更せずに監視できる AI アプリケーションの範囲が広がります。詳細は [Agent tracing](https://observability.opensearch.org/docs/ai-observability/agent-tracing/) を参照してください。

以下の図に、**Agent Traces** の **Sessions** ビューを示します。エージェントの会話をターンごとに読め、各トレースの所要時間と合計トークン数を確認できます。

![Agent Traces の Sessions ビュー。エージェントの会話をターンごとに表示し、各トレースの所要時間と合計トークン数を示している](/images/explore-opensearch-3-10/7eb3ef538ee9.png)

### Vega / Vega-Lite で Prometheus のメトリクスを可視化

[Vega](https://docs.opensearch.org/latest/dashboards/visualize/visualize-app/vega/) は以前から OpenSearch Dashboards で最も自由度の高い可視化手段の 1 つでした。OpenSearch 3.10 では、Vega を [Prometheus](https://docs.opensearch.org/latest/dashboards/management/connect-prometheus/) のデータソースでも使えるようになりました。Vega / Vega-Lite の仕様から、PromQL を使って Prometheus のデータ接続をクエリできます。インタラクティブなメトリクスの可視化を、ログや検索の可視化と同じ画面に並べて作れます。たとえば Kubernetes のメモリを調べる可視化では、ある時点を選択すると、その時点のメモリ使用量を namespace と pod で分割したツリーマップで表示できます。データはサーバー側で取得するため、外部 URL を有効にする必要はありません。また、ダッシュボードの時間選択を変更すると可視化も更新されます。この機能はコミュニティからのコントリビューションです。[RFC](https://github.com/opensearch-project/OpenSearch/issues/22829) にコメントして、今後の改善に意見を寄せることができます。

### すべてのグラフを 1 つの visualization editor で作成

OpenSearch 3.10 では、新しいグラフを作るときの起点が visualization editor になりました。**Create visualization** では visualization editor が推奨され、**Discover** や **Metrics** から作り始めるためのショートカットも用意されています。従来の 19 種類の可視化タイプは、折りたたまれた検索可能な **Legacy visualization types** セクションに移動したため、既存の作業手順はそのまま使えます。visualization editor では、**Code/Builder** の切り替えスイッチを使って、PPL クエリを段階的に組み立てられます。ダッシュボード変数も、値の多いリストを扱えるようになりました。値の全リストを検索でき、新しい **Custom all value** フィールドでは、**All** を選択したときに使うクエリ値を指定できます。たとえば PromQL の正規表現なら `.+` を指定します。詳細は [Visualization editor](https://observability.opensearch.org/docs/dashboards/visualize/) と [Managing variables](https://observability.opensearch.org/docs/dashboards/variables/managing-variables/) を参照してください。

### Sankey チャートでデータの流れを可視化

**Discover** と **Dashboards** に新しく追加された **Sankey** 可視化では、サービスから重大度レベルへの流れのように、2 つのフィールド間でどれだけの量が流れているかを表示できます。PPL の `stats ... by` クエリから、source、target、value のフィールドを選ぶだけで直接作成できます。表示オプションとして、向き、ノードラベル、リンクの色、レベルごとのスタイルを設定できます。

以下の図に、`stats count() by agent, machine.os` から作成した Sankey チャートを示します。2 つのフィールド間の流れが表示されています。

![stats count() by agent, machine.os から作成した Sankey チャート。agent と machine.os の 2 つのフィールド間の流れを表示している](/images/explore-opensearch-3-10/9a3028f27d3b.png)

### PPL でより速く、より大規模にクエリ

OpenSearch 3.10 では、PPL クエリが高速化し、扱えるデータの種類も増えました。

- **時間範囲によるインデックスの絞り込み**: **Discover** は PPL クエリごとに選択中の時間範囲を送るようになりました。SQL プラグインはこの時間範囲を使い、その範囲のデータを持たないインデックスを、マッピングを読む前に読み飛ばします。直近 30 分を対象にした `logs-*` へのクエリで、パターンに一致するロールオーバー済みのインデックスをすべて読むことはなくなりました。この絞り込みはデータストリームのバッキングインデックスにも、`@timestamp`、`timestamp`、`time` で絞り込むクエリにも適用され、結果は絞り込みなしの場合と同じです。
- **`flat_object` フィールド**: PPL で `flat_object` フィールドの末端フィールド (`attributes.duration_ms` など) を読み取り、絞り込み、変換できるようになりました。`cast` と `typeof` を使えば型の変換と確認もできます。`=`、`in`、`like`、`isnull` などのフィルタは、インデックスに対するクエリとして実行されます。
- **クロスクラスタクエリ**: `source=remote:logs-*`、`*:logs-*`、ローカルとリモートのパターンを混在させたクエリが、PPL と **Discover** で使えるようになりました。これまでは、一致するインデックスがローカルクラスタにも存在する場合にしか動作しませんでした。詳細は [Cross-cluster search](https://observability.opensearch.org/docs/ppl/commands/search/#cross-cluster-search) を参照してください。
- **Unicode 文字列リテラル**: Calcite PPL エンジンで Unicode 文字列リテラルがサポートされました。
- **正規表現マッチの上限**: 新しい動的設定 `plugins.ppl.regex.match.limit` (デフォルト `100000`) で、1 回の `parse` / `rex` の正規表現マッチで実行するステップ数を制限できます。極端に処理の重いパターン 1 つがワーカースレッドを長時間占有することはなくなりました。

## 検索の高度化

AI を活用した検索アプリケーションでは、関連度のチューニングを簡単に設定できること、クエリ生成の挙動が予測しやすいこと、ベクトルストレージを効率よくスケールできることが重要です。OpenSearch 3.10 はこの 3 点すべてを前進させました。ハイブリッドのスコア統合をクエリ自体に持ち込む新しい fusion mode、エージェント検索向けの実験的な検索テンプレート、半精度ベクトル向けのより高い圧縮オプション、そして Google Gemini Enterprise Agent Platform 上のモデルへのより簡単な接続方法が加わっています。

### 検索パイプラインなしでハイブリッドクエリを実行

OpenSearch 3.10 では、`hybrid` クエリに fusion mode が導入されました。fusion mode では、スコアの正規化と統合を検索パイプラインではなくクエリ本文の中で直接定義できます。検索ロジックと統合の設定が 1 つのリクエストにまとまるため、ハイブリッド検索を設定しやすくなります。`source: pipeline` オプションを使えば、既存のパイプライン設定を再利用することもできます。fusion mode により、ハイブリッドクエリを他のクエリと組み合わせられるようになりました。パイプラインベースのハイブリッドクエリはトップレベルのクエリでなければなりませんが、fusion mode のハイブリッドクエリは `bool`、`dis_max`、別の fusion mode のハイブリッドクエリの中にネストでき、統合後の結果に rescoring が適用されます。fusion mode では、min-max、z-score、L2、reciprocal rank fusion といった既存の正規化と統合の手法をそのまま使えます。rescoring、`explain`、ページネーションも追加設定なしで利用できます。新しい `weights` パラメータを使うと、fusion mode でもパイプラインベースのクエリでも、リクエストごとにサブクエリの重みを設定できます。これにより、共有設定を変更せずにリクエスト単位で関連度を調整できます。詳細は [Fusion mode](https://docs.opensearch.org/latest/vector-search/ai-search/hybrid-search/fusion-mode/) を参照してください。

### ハイブリッドクエリで重複のないグループを 1 ページ分返す

collapse を使うハイブリッドクエリで、重複のないグループを 1 ページ分そろえて返せるようになりました。新しいインデックス設定を有効にすると、上位のドキュメントではなく上位のグループを収集します。そのため、スコアの高いドキュメントを多数持つ 1 つのグループが、他のグループをページから押し出すことはありません。商品、著者、カテゴリごとに 1 件ずつ結果を表示する検索画面に向いています。この機能はデフォルトで無効です。有効にする手順は [Collapsing hybrid query results](https://docs.opensearch.org/latest/vector-search/ai-search/hybrid-search/collapse/) を参照してください。

### Gemini Enterprise Agent Platform のモデルに接続

OpenSearch 3.10 では、Google Gemini Enterprise Agent Platform (旧 Vertex AI) 上のモデルに OpenSearch から接続しやすくなりました。OpenSearch 3.9 で導入された `google_cloud` コネクタプロトコルは、`aws_sigv4` が Amazon Bedrock や SageMaker に対して行うのと同じように、Google Cloud の認証情報をクラスタ内で管理します。このプロトコルはクラスタに代わって OAuth2 アクセストークンを作成・更新するため、有効期間の短いトークンをローテーションしたり、更新処理を自前で自動化したりする必要はありません。サービスアカウントキーと Application Default Credentials (GKE Workload Identity や Compute Engine のメタデータサーバーなど) をサポートしています。OpenSearch 3.10 では新たに、Gemini Enterprise Agent Platform のエンドポイントがデフォルトの信頼済みエンドポイントリストに含まれました。また、Gemini のテキスト生成、テキスト埋め込み、ストリーミング、バッチ推論向けの blueprint が更新・テストされたため、少ない手順で動作するコネクタを作成できます。詳細は [Google Cloud authentication](https://docs.opensearch.org/latest/ml-commons-plugin/remote-models/google-cloud/) を参照してください。

### 検索テンプレートでエージェント検索の挙動を予測しやすくする

[エージェント検索](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/index/)は、自然言語の質問を OpenSearch のクエリに変換します。OpenSearch 3.10 では、この変換の挙動を予測しやすくする実験的な方法として、エージェント検索テンプレートが導入されました。LLM にクエリ DSL 全体を書かせる代わりに、既存の検索テンプレートを登録しておきます。LLM は最も適したテンプレートを選び、クエリテキスト、フィルタ、ソートフィールドといったパラメータだけを埋めます。クエリの構造は利用者が管理し、モデルが生成するクエリテキストも少なくなるため、リクエスト間で結果がより一貫しやすくなります。テンプレートの穴埋めは、同じ登録済みテンプレートを使って OpenSearch クラスタでも [OpenSearch Agent Server](https://opensearch.org/blog/bringing-intelligence-to-opensearch-introducing-the-opensearch-agent-server/) でも実行できます。詳細は [Using search templates as examples](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/search-templates/) を参照してください。

### k-NN 検索で half-float ストレージとより高い圧縮率を組み合わせる

OpenSearch 3.10 は、3.9 で導入されたベクトルストレージと圧縮のオプションをさらに拡張しました。[半精度](https://docs.opensearch.org/latest/mappings/supported-field-types/knn-memory-optimized/#half-float-vectors) (`half_float`) ベクトルが 2-bit と 4-bit のスカラー量子化をサポートしたため、メモリと recall のバランスを取る際に、16-bit ストレージとより高い圧縮率を組み合わせられます。[量子化検索](https://docs.opensearch.org/latest/vector-search/optimizing-storage/knn-vector-quantization/)も高速化しました。新しい SIMD カーネルにより 2-bit / 4-bit インデックスのグラフ構築が高速化し、1-bit 量子化のクエリは事前計算したテーブルを使ってスコアを計算するようになりました。

### k-NN クエリを使える場面の拡大

percolator フィールドに保存した k-NN クエリは、ドキュメントを percolate する際にエラーにならず、exact search で実行されるようになりました。これにより、受け取ったドキュメントを保存済みのベクトルクエリと照合できます。また、Lucene エンジンで rescoring が `expand_nested_docs` と併用できるようになり、ネストされたドキュメントの結果がフル精度の距離で再計算されます。

### Intel Scalable Vector Search でクエリスループットを向上させグラフのメモリ使用量を削減

OpenSearch 3.10 では、k-NN プラグインに実験的なベクトル検索エンジン向けの sandbox エンジンフレームワークが追加されました。最初に組み込まれたエンジンは Intel Scalable Vector Search (SVS) です。SVS の Vamana グラフと LeanVec 圧縮は、同じ recall で HNSW-fp16 よりも大幅に高いクエリスループットと少ないグラフメモリを実現するように設計されており、高 recall の構成ほど差が大きくなります。LeanVec 圧縮を使った SVS は、recall 0.95 で Faiss HNSW-fp16 の 2.6 倍のクエリスループットを出し、グラフメモリの使用量は 37〜40% 少なくなりました。ベンチマーク結果は [RFC](https://github.com/opensearch-project/k-NN/issues/3224) に掲載されています。

## スケーラビリティと耐障害性

クラスタが扱うデータやテナントが増えるほど、データの取り込み、障害からの復旧、キャパシティ使用率の調整をよりシンプルに行う方法が必要になります。OpenSearch 3.10 では、[pull-based ingestion](https://docs.opensearch.org/latest/api-reference/document-apis/pull-based-ingestion/) の取り込み元がオブジェクトストレージに保存されたデータにも広がりました。また、スナップショットからの復元後に、プラグインが停止していたタスクを再開できるようになりました。ワークロードグループ向けのリクエストスロットリング、新しい Send Notification API、Query Insights の拡張も加わっています。

### pull-based ingestion でオブジェクトストレージから直接データを取り込む

pull-based ingestion は、OpenSearch がデータソースから直接データを取得する仕組みです。これまでの取り込み元は Apache Kafka や Amazon Kinesis などのストリーミングプラットフォームでした。OpenSearch 3.10 では、新しい object store ソースによって、この仕組みを保存済みのデータにも広げました。object store ソースは、Amazon S3、Google Cloud Storage、Azure Blob Storage、共有ファイルシステムから NDJSON ファイルを直接読み込みます。データベースのエクスポートや上流のジョブが出力したファイルも、別途ストリーミング層やバルクインデックス用のクライアントを用意せずに、同じ方法で OpenSearch に取り込めます。各レコードは固定のドキュメント ID に対応付けられるため、復旧やリプレイで重複が生じることはありません。最初のバージョンでは、非圧縮で追記のみの NDJSON をサポートします。そのため、取り込み中に変更されないデータの一括ロードに向いています。詳細は [Object store source](https://docs.opensearch.org/latest/im-plugin/pull-based-ingestion/object-store/) を参照してください。

### スナップショットからプラグインの状態を正しく復元

スナップショットは OpenSearch のデータを復旧・移動する主な手段ですが、システムインデックスからプラグインの状態を復元するのは難しい場合があります。Security プラグインは REST 管理者によるシステムインデックスの復元をブロックするため、通常は admin 証明書がないと復元できません。admin 証明書を使って復元しても、プラグインによっては新しいクラスタと状態が食い違うことがあります (たとえば、モニターが新しいドキュメントを読み飛ばしたり、管理対象のインデックスでポリシーが最初からやり直しになったりします)。OpenSearch 3.10 では、プラグイン向けに復元後のフックが追加されました。Alerting と Index State Management (ISM) はこのフックを使い、復元した状態を新しいクラスタに引き継ぎます。復元したアラートモニターは新しいドキュメントの読み取りを再開し、アラートと検出結果を書き込み続けます。ISM 管理下のインデックスは、最初からやり直さずに、スナップショット取得時の状態からポリシーを継続します。また Security プラグインでは、REST 管理者が承認済みリストに含まれるシステムインデックスを復元できるようになりました。そのため、リストに含まれるインデックスについては、災害復旧やクラスタ移行に admin 証明書が不要です。結果は復元の順序や設定によって変わる可能性があるため、復元を計画する前にプラグインごとのガイダンスを確認してください。詳細は [Restoring monitors and alerts from a snapshot](https://docs.opensearch.org/latest/observing-your-data/alerting/restore/) と [Restoring ISM from a snapshot](https://docs.opensearch.org/latest/im-plugin/ism/restore/) を参照してください。

### ワークロードグループごとに同時実行する検索リクエスト数を制限

OpenSearch 3.10 では、workload management にリクエストスロットリングが追加され、ワークロードグループが同時に実行する検索リクエストの数を制限できるようになりました。制限には、ノード単位の上限 (`node_limit`) と、クラスタ全体での厳密な上限 (`shared_limit`) があります。`node_limit` は各ノードがローカルで適用するため、レイテンシは増えません。`shared_limit` は分散協調のためにレイテンシが増えるので、クラスタ全体で厳密に制限する必要がある場合に限って使うのが適しています。ワークロードグループごとに、上限をグループ全体に適用するか、ユーザー単位か、ロール単位かを選べます。これにより、1 つのテナントが検索キャパシティをすべて使い切ることを防げます。キャパシティが空くまでリクエストをキューに入れる機能は、今後のリリースで予定されています。詳細は [Workload group throttling](https://docs.opensearch.org/latest/tuning-your-cluster/workload-management/workload-group-throttling/) を参照してください。

### 新しい Send Notification API で通知チャネルをどのアプリケーションからも再利用

新しい Send Notification API を使うと、アプリケーションやクライアントから、OpenSearch に設定済みのメール、チャット、SNS、Webhook のチャネルを通じてメッセージを送信できます。チャネルの種類ごとに個別の連携を作る必要はありません。各リクエストは、チャネル ID で指定した 1 つのチャネルに送信します。新しい `notifications_send_access` ロールを使うと、チャネルの作成や変更の権限を与えずに送信だけを許可できます。詳細は [Notifications API](https://docs.opensearch.org/latest/observing-your-data/notifications/api/#send-notification) を参照してください。

### Query Insights で実行中のクエリをユーザー、ロール、アプリケーション別に特定

OpenSearch 3.10 の Query Insights では、実行中の PPL クエリが **Live Queries** に 1 件ずつのエントリとして表示されます。また、ユーザー、ロール、アプリケーション ID の列が追加され、実行中クエリの表を並べ替えられるようになりました。これにより、特定のクエリを実行しているユーザーや、クラスタ負荷の発生元を特定しやすくなります。

## セキュリティ

OpenSearch 3.10 のセキュリティ関連のアップデートは、大規模なアクセス制御の管理と、機密性の高い鍵情報の保護に重点を置いています。今回のリリースでは、ロール、ロールマッピング、アクショングループ向けのバルク API が追加され、on-behalf-of トークンの鍵を AES-256-GCM 暗号化とともにキーストアに保存できるようになりました。監査ログとセキュリティ設定の操作で得られる情報も増えています。

### 多数のロール、ロールマッピング、アクショングループを一括で更新

OpenSearch 3.10 では、Security プラグインのロール、ロールマッピング、アクショングループの API に一括作成・一括更新の操作が追加され、1 回のリクエストで多数のアクセス制御定義を適用できるようになりました。各リクエストは、変更を書き込む前に全体が検証されます。無効なエントリや権限のないエントリが 1 つでもあれば、リクエスト全体が拒否されます。そのため、自動化や Infrastructure as Code のパイプラインから変更を適用する場合にも、セキュリティ設定の一貫性を保ちやすくなります。リクエストに含まれない定義は変更されないため、設定全体を書き直さずに、対象のロールだけを更新できます。

### on-behalf-of トークンの鍵をキーストアに保存

OpenSearch 3.10 では on-behalf-of トークンの保護を強化し、ロールクレームを導出鍵を使って AES-256-GCM で暗号化するようになりました。署名と暗号化に使う鍵は、security インデックスに保存する代わりに、ノードレベルのキーストアから読み込めます。鍵情報とそのパスワードを OpenSearch のキーストアに置くことで、社内の鍵管理ルールや FIPS 要件に合わせやすくなる場合があります。前のリリースからのローリングアップグレード中もトークンは有効なままです。既存のインライン鍵設定も引き続き使えるため、キーストアベースの鍵への移行はクラスタごとに自分のペースで進められます。詳細は [Authorization tokens](https://docs.opensearch.org/latest/security/access-control/authentication-tokens/) を参照してください。

### 監査ログからログイン失敗を調査

ログイン失敗の監査イベントに、ログインを試みたユーザー名と、認証情報が拒否された理由が記録されるようになりました。ユーザーが確定する前に認証が失敗した場合も記録されるため、不審なログイン試行を調査しやすくなります。トークンの生の値は保存されません。

### 共有インデックス内のすべてのリソースタイプを保護

リソース共有では、同じインデックスに保存されるすべてのリソースタイプをまとめて保護することが必須になりました。これにより、共有インデックスの一部だけが保護されていない状態を防げます。Security プラグインは起動時に設定ミスを警告します。アップグレード前に、保護対象のリソースタイプの設定を確認してください。

### Security の設定変更をバックグラウンドタスクとして実行

Security の設定を書き込む API が `wait_for_completion` パラメータを受け付けるようになりました。ロール、ロールマッピング、ユーザーなどの設定変更をバックグラウンドタスクとして実行し、Tasks API で状態を確認できます。大規模なクラスタでの自動化処理が失敗しにくくなります。デフォルトの動作は変わりません。

## インフラストラクチャの更新

OpenSearch 3.10 には、JDK のセキュリティパッチと、サポート対象のディストリビューションプラットフォームの変更が含まれます。

### JDK のセキュリティ修正とプラットフォームの更新

OpenSearch 3.10 には、2026 年 10 月のセキュリティ修正を含む更新版の OpenJDK ビルドが同梱されています。同梱の JDK を使っている環境では、JDK を別途アップグレードしなくてもこれらのパッチが適用されます。上流の JDK のプラットフォームサポートに合わせて、今回のリリースから macOS x64 向けのアーカイブディストリビューションは提供されなくなりました。Apple シリコンや Linux のユーザーには影響ありません。

## はじめかた

OpenSearch 3.10 は、お好みのディストリビューションで今すぐダウンロードできます。[OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試すこともできます。変更点の全リストは、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-3.10.0.md)、[ドキュメントリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-3.10.0.md)、更新された[ドキュメント](https://docs.opensearch.org/latest/)を参照してください。これらの機能が皆様のワークフローにどう役立つか、ぜひお聞かせください。フィードバックは[コミュニティフォーラム](https://forum.opensearch.org/)、[GitHub](https://github.com/opensearch-project/)、[Slack](https://opensearch.org/slack/) でお寄せください。Happy searching!

