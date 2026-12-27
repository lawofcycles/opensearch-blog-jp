---
title: "[翻訳] OpenSearch 2.12 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "apachespark", "vectorsearch", "machinelearning", "generativeai"]
publication_name: "opensearch"
published: true
published_at: 2024-02-20
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/two-dot-twelve-release/

OpenSearch 2.12 がリリースされ、[ダウンロード](https://opensearch.org/downloads.html)できるようになりました。本リリースでは、[検索](https://opensearch.org/platform/search/index.html) アプリケーションと分析アプリケーションの性能が向上したほか、使い勝手の改善や、OpenSearch の機械学習 (ML) ツール群に対する多数の機能強化が含まれています。また、OpenSearch と Apache Spark の連携機能も加わり、運用データを新しい方法で分析できるようになりました。2.12 の変更点の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.12.0.md) を参照してください。OpenSearch の可視化ツールで最新リリースを試すには、[OpenSearch Playground](https://playground.opensearch.org/app/home#/) を利用してください。

## Apache Spark との連携で運用データを分析

OpenSearch コミュニティでは、ダッシュボード、異常検知、地理空間機能といった OpenSearch の豊富な分析ツールが広く使われています。しかしコストの制約から、ユーザーは頻繁にアクセスする主要な運用データやセキュリティデータだけを OpenSearch に取り込み、アクセス頻度の低い二次的なデータは Amazon S3 や Azure Blob Storage などのオブジェクトストレージに置いておくのが一般的です。二次的なデータを分析する必要が生じると、ユーザーは一時的な分析のために手作業で OpenSearch に取り込むか、OpenSearch の機能をすべては使えない別のアドホックなクエリツールを使うしかありませんでした。今回 [Apache Spark](https://spark.apache.org/) との [新しい連携機能](https://github.com/opensearch-project/opensearch-spark/issues/3) が加わったことで、OpenSearch と Apache Spark を組み合わせて、すべての運用データを 1 か所で分析できるようになりました。これは OpenSearch をサードパーティの分析データソースと連携させるための最初の一歩です。この機能を試した方には、ぜひコミュニティにフィードバックを共有していただければと思います。

## 新機能による検索と分析の性能向上

OpenSearch コミュニティは、プロジェクトの立ち上げ以来 [大幅な性能改善](https://opensearch.org/blog/opensearch-performance-improvements/) を重ねてきました。本リリースでもその流れを受けて、検索アプリケーションの性能を高める更新を多数取り入れています。

- OpenSearch 2.10 で実験的機能として導入された [並行セグメント検索 (concurrent segment search)](https://opensearch.org/blog/concurrent_segment_search/) が、本リリースで一般提供 (GA) になりました。OpenSearch はデフォルトでは、各シャードのすべてのセグメントに対して検索リクエストを順番に実行します。この機能を使うと、シャード単位でインデックスのセグメントを並列にクエリできます。アグリゲーションや広い範囲指定を含む長時間のリクエストなど、さまざまな種類の検索クエリでレイテンシーが改善します。並行セグメント検索を有効にする方法はインストール形態によって異なります。詳しくは [ドキュメント](https://opensearch.org/docs/latest/search-plugins/concurrent-segment-search/) を参照してください。
- サブアグリゲーションを持たない [日付ヒストグラムアグリゲーション](https://opensearch.org/docs/latest/aggregations/bucket/date-histogram/) を、範囲フィルターに変換して実行できるようになりました。nyc_taxis ベンチマークでは [10〜50 倍の高速化](https://github.com/opensearch-project/OpenSearch/pull/11083#issuecomment-1820937321) を記録しています。この最適化は、自動日付ヒストグラム (auto date histogram) と、日付ヒストグラムを単一のソースとするコンポジットアグリゲーションにも適用されます。
- [マルチタームアグリゲーション](https://opensearch.org/docs/latest/aggregations/bucket/multi-terms/) が、カーディナリティの高い検索語に対して大幅に高速になりました。これにより、多くのプレフィックスクエリやワイルドカードクエリの性能が向上します。また、フィルター内でコンポジットアグリゲーションを使えるようになりました。
- 新しいフィールドタイプ [match-only text](https://opensearch.org/docs/latest/field-types/supported-field-types/match-only-text/) は text フィールドの一種で、term クエリと multi-term クエリの性能を保ったままストレージコストを削減できます。全文検索向けの OpenSearch [ベンチマークワークロード](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/pmc) の 1 つでは、text フィールドを `match_only_text` に置き換えたことで、必要なストレージ容量が [最大 20% 削減](https://github.com/opensearch-project/OpenSearch/issues/6836#issuecomment-1758529469) されました。
- [keyword](https://opensearch.org/docs/latest/field-types/supported-field-types/keyword/)、[numeric](https://opensearch.org/docs/latest/field-types/supported-field-types/numeric/)、[IP](https://opensearch.org/docs/latest/field-types/supported-field-types/ip/) の各フィールドタイプを使うクエリの性能も向上しました。これらのフィールドタイプは doc_values を使ったクエリで検索できるようになりました。doc_values を使うクエリはインデックス構造を使うクエリよりも性能がやや劣りますが、アクセス頻度の低いフィールドでは必要なストレージを減らせます。数値検索の term マッチングは、term がインデックス化され、かつ doc_values が有効になっている場合に高速になります。
- Lucene 9.9 へのアップグレードも性能向上に寄与しています。[Lucene の最新マイナーバージョン](https://cwiki.apache.org/confluence/display/LUCENE/ReleaseNote9_9_0) では、積極的な最適化によってさまざまな検索クエリの効率が改善されました。Lucene のクエリ性能の改善は、実際のクエリシナリオを反映するよう設計された [nightly ベンチマーク](https://home.apache.org/~mikemccand/lucenebench/) で確認できます。

## クエリ性能をリアルタイムに把握

検索の性能向上に加えて、本リリースでは [top N queries 機能](https://opensearch.org/docs/latest/observing-your-data/query-insights/top-n-queries/) によってレイテンシーの高いクエリを追跡できるようになりました。シンプルな OpenSearch の API ([GET /_insights/top_queries](https://opensearch.org/docs/latest/observing-your-data/query-insights/top-n-queries/#monitoring-the-top-n-queries)) で、最近の遅いクエリを取得できます。今後のリリースでは、CPU や JVM の使用量など、性能メトリクスの種類を増やす予定です。

## 拡充されたツールで ML アプリケーションを構築

昨年、OpenSearch では [ML 分野で多くの進展](https://opensearch.org/blog/opensearch-ai-retrospective/) がありました。2024 年最初のリリースとなる本バージョンでは、OpenSearch での ML アプリケーションの構築をより簡単にする強力な機能が多数加わりました。

- **会話型検索で検索体験を向上:** OpenSearch 2.11 で実験的機能として初めてリリースされた [会話型検索](https://opensearch.org/docs/latest/search-plugins/conversational-search/) は、OpenSearch のテキスト検索、ベクトル検索、ハイブリッド検索を、独自のミドルウェアなしで会話形式の体験に変えます。ユーザーは「OpenSearch とは何か」「生成 AI と組み合わせて使うにはどうすればよいか」といった一連のやり取りを通じて検索できます。会話型検索には、[AI コネクタ](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/) を使って ChatGPT や Claude2 などの生成系の大規模言語モデル (LLM) に情報を送る、検索拡張生成 (RAG) の [検索パイプライン](https://opensearch.org/docs/latest/search-plugins/conversational-search/#rag-pipeline) が含まれています。RAG パイプラインはクエリを処理する際に、インデックスからナレッジ記事を取得し、それを生成系 LLM に送って会話形式の応答を引き出します。この方法では生成系 LLM の応答を事実に基づかせるため、誤情報につながる [ハルシネーション](https://en.wikipedia.org/wiki/Hallucination_(artificial_intelligence)) を最小限に抑えられます。会話履歴も記録され、生成系 LLM に送るリクエストのコンテキストに含まれるため、LLM は進行中の会話について長期的な記憶を持てます。会話型検索は、より対話的な検索体験を提供し、情報検索の性能を高められます。
- **Amazon Bedrock 用のデフォルトのデータプロセッサーでセマンティック検索アプリケーションを構築:** 現在、AI コネクタの主な用途は [ニューラル検索](https://opensearch.org/docs/latest/search-plugins/neural-search/) のアーキテクチャでセマンティック検索を実現することです。このときコネクタは、外部モデルとニューラル検索アーキテクチャの間で安全にデータをやり取りする役目を担います。連携するモデルやサービスによってリクエストとレスポンスの形式が異なるため、それに合わせてデータの [前処理と後処理](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/blueprints/#built-in-pre--and-post-processing-functions) を実装する必要があります。AI コネクタの構築にかかる手間を減らすため、私たちはテキスト埋め込みとニューラル検索アーキテクチャの間でデータをやり取りするためのデフォルトの前処理・後処理プロセッサーを提供し、独自のプロセッサーを用意する必要を減らしてきました。2.12 では、[Amazon Bedrock](https://aws.amazon.com/bedrock/) のテキスト埋め込みコネクタ用のデフォルトプロセッサーをリリースしました。AI コネクタの構築方法は [こちらのブログ記事](https://community.aws/content/2ZUiRDEKnIg0PiwPevVTaJ7B9qg/introduction-to-opensearch-models) を参照してください。
- **ネストしたベクトルフィールドによる組み込みのチャンク分割でベクトル検索アプリケーションを簡素化:** 長いドキュメントを [ネストしたフィールド内の複数のベクトル](https://opensearch.org/docs/latest/search-plugins/knn/nested-search-knn/) として表現できるようになりました。k-NN クエリを実行すると、ネストしたフィールドのそれぞれが 1 つのベクトル (エンコードされた 1 つの長いドキュメント) として扱われます。これまでは、ベクトルのチャンクとして表現されたドキュメントをクエリするには、アプリケーション側に独自の処理ロジックを実装する必要がありました。この機能により k-NN クエリを実行するだけで済むため、ベクトル検索アプリケーションを作りやすくなります。

## Discover の改善

OpenSearch 2.10 では、OpenSearch Dashboards の Discover ツールの新バージョンをリリースしました。このバージョンでは、ユーザーインターフェイスを変更し、古い依存関係を削除しています。これらの改善の目的は、より直感的で一貫性のあるツールにすることでした。OpenSearch 2.11 では、旧バージョンの Discover に戻すオプションを削除しました。その後、新しい Discover の使い勝手に足りない点があるというフィードバックをコミュニティから受け、2.12 では表示密度、列の順序、並べ替えの操作などを改善しました。また、テーブル操作の改善や、フィールド選択バーの展開・折りたたみなど、ユーザーから要望のあった旧バージョンの要素も復活させました。2.12 では、以前の Discover (OpenSearch 2.9 相当) と新しい Discover を選べるようにする機能も再び導入しました。これにより、今後のリリースで新しい Discover に完全に移行する前に、フィードバックを集めて改善する時間を確保できます。新しい Discover へのフィードバックをお待ちしています。

## 実験的機能

OpenSearch 2.12 には、一般提供の前に新しいツールを試せるように実験的機能が含まれています。実験的機能は本番環境では使用しないでください。

- **生成 AI を活用したインタラクティブな体験を構築:** [OpenSearch Assistant Toolkit](https://opensearch.org/blog/opensearch-adds-new-generative-ai-assistant-toolkit/) が、OpenSearch 2.12 の実験的機能として利用できるようになりました。昨年 11 月に、ダウンロードして使える ML スキルとフレームワークの単体セットとしてリリースされたこのツールキットは、開発者が OpenSearch Dashboards で生成 AI を使った機能を構築するのに役立ちます。自然言語処理と文脈を踏まえた機能が統合されているため、開発者は生成 AI を使って対話的なユーザー体験を作ったり、OpenSearch のデータから知見を引き出したりできます。ツールキットには 11 月のリリース以降の更新がいくつか取り込まれており、その 1 つが、RAG のような複雑なワークフローを JSON テンプレートで簡単に開発できるようにする新しい実験的なフローフレームワークです。このツールキットで実現できる体験は、[OpenSearch Playground](https://playground.opensearch.org/) にログインして質問すると試せます。
- **新しいエージェントフレームワークと組み込みツールで LLM を使いやすく:** OpenSearch Assistant Toolkit には、[ML Commons](https://opensearch.org/docs/latest/ml-commons-plugin/) に追加された新しい実験的な [エージェントフレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/agents-tools/index/) も含まれています。このフレームワークはリモートの LLM を使って問題を段階的に解決し、LLM によって ML ツールを連携させられます。さまざまな種類のエージェントをサポートするよう設計された柔軟なフレームワークで、現時点ではフローエージェントと会話エージェントを備えています。本リリースでは ML Commons に [組み込みツール](https://opensearch.org/docs/latest/ml-commons-plugin/agents-tools/tools/index/) 群も追加されました。ユーザーが独自のツールを作ることもできます。
- **ML Commons のリソース設定を自動化:** 新しい実験的な [ワークフローエンジン](https://opensearch.org/docs/latest/automating-configurations/) を使うと、OpenSearch のリソースの設定を自動化できます。最初のリリースでは、モデル、コネクタ、エージェントツールなど [ML Commons](https://opensearch.org/docs/latest/ml-commons-plugin/) のリソースの設定に対応しています。これまでは、OpenSearch でさまざまな AI のユースケースを実現するために、リソースを手作業で作成するか、リソースを組み立てて管理する独自のスクリプトを書く必要がありました。この機能では、設定を自動化するワークフローを定義し、任意の OpenSearch クラスタで再利用できる持ち運び可能なテンプレートとしてまとめられます。詳しくは [こちらのチュートリアル](https://opensearch.org/docs/latest/automating-configurations/workflow-tutorial/) を参照してください。生成 AI エージェントを支えるモデル、コネクタ、エージェントツールの各リソースを作成するワークフローの例を紹介しています。
- **クラスタをまたぐモニターで複数のクラスタをクエリ:** 現在、[Alerting](https://opensearch.org/docs/latest/observing-your-data/alerting/index/) プラグインのモニターでクラスタをまたぐ検索を実行しようとしても、リモートクラスタへのアクセスに必要な権限がないため、できることが限られています。この実験的機能により、リモートクラスタを含む複数のクラスタにまたがって [アラートモニターの検索](https://opensearch.org/docs/latest/observing-your-data/alerting/per-cluster-metrics-monitors/) を実行できるほか、リモートクラスタのインデックスに基づいてモニターを作成できるようになりました。これにより、さまざまなデータソースやインデックスにまたがるオブザーバビリティデータを監視しやすくなります。

## OpenSearch 2.12 を始める

最新版の OpenSearch は [ダウンロードページ](https://opensearch.org/downloads.html) から入手できます。OpenSearch の新機能や強化された機能の詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.12.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.12.0.md)、[ドキュメント](https://opensearch.org/docs/2.12/) を参照してください。最新の可視化機能を試すには [OpenSearch Playground](https://playground.opensearch.org/app/home#/) が便利です。本リリースへのフィードバックは、これまでと同様に [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。
