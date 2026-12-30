---
title: "[翻訳] OpenSearch 2.14 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "hybridsearch", "vectorsearch", "machinelearning", "langchain"]
publication_name: "opensearch"
published: true
published_at: 2024-05-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/explore-opensearch-2-14/

OpenSearch 2.14 がリリースされ、[ダウンロード](https://opensearch.org/downloads.html)できるようになりました。最新版の OpenSearch には、性能の向上、使い勝手の改善、利用できるデータソースの拡大に加え、より良い検索アプリケーションや機械学習 (ML) アプリケーションを構築するための更新が多数含まれています。本記事では新機能の一部を紹介します。詳しくは [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.14.0.md) と更新された [ドキュメント](https://opensearch.org/docs/latest/) を参照してください。最新版の OpenSearch Dashboards は、これまでと同様に [OpenSearch Playground](https://playground.opensearch.org/app/home#/) ですぐに試せます。

今回のリリース紹介は、これまでと少し構成を変えています。最近公開した [RFC (Request for Comments)](https://github.com/opensearch-project/.github/issues/196) では、[公開ロードマップ](https://github.com/orgs/opensearch-project/projects/206) の整理方法についていくつかの案を検討しています。目的は、OpenSearch へのコントリビューションの流れを簡素化し、プロジェクトの方向性を見えやすくし、コントリビューションを OpenSearch コミュニティの優先事項にさらに沿わせることです。この提案では、コントリビューションをいくつかのテーマ案に分類しています。

コントリビューションに新しい分類のタグやラベルが付けられるにつれて、ロードマップもこれらのテーマに沿った形に整理されていきます。フィードバックや提案があれば、RFC にコメントしてください。更新したロードマップによって、コミュニティメンバーや OpenSearch について知りたい方が、計画中の機能の範囲と、それぞれの機能がプロジェクトの方向性をどう支えるのかを把握しやすくなることを期待しています。そこで本記事では、2.14 の機能更新をこれらのテーマごとに整理して紹介します。

## コスト、性能、スケール

以下の機能は、ユーザーが OpenSearch 環境の **コスト、性能、スケール** を改善できるようにするというプロジェクトの優先事項を反映したものです。

### ハイブリッド検索の性能向上

OpenSearch 2.10 で導入された [ハイブリッド検索](https://opensearch.org/blog/hybrid-search/) は、ベクトル類似度 (k-NN) を使うニューラル検索とテキスト検索の利点を組み合わせ、どちらか一方だけを使う場合よりも質の高い結果を返します。この機能を使うユーザーが増えていることから、私たちは性能の最適化を続けています。OpenSearch 2.14 では [ハイブリッド検索の改善](https://github.com/opensearch-project/neural-search/issues/705) をリリースしました。ケースによっては性能が最大 4 倍向上する場合があります。

### マルチレンジ走査による日付ヒストグラムクエリの高速化

OpenSearch 2.12 では日付ヒストグラムクエリの性能が大きく向上しましたが、OpenSearch 2.14 ではさらに改善が加わりました。2.12 では、サブアグリゲーションを含まないクエリについて、nyc_taxis ベンチマークワークロードで 10 倍から 50 倍の高速化を実現しました。今回のリリースでは [性能最適化](https://github.com/opensearch-project/OpenSearch/pull/13317) としてマルチレンジ走査 (multi-range traversal) を追加しました。以下のベンチマーク結果のとおり、http_logs ワークロードでは最大 70%、nyc_taxis では 20〜40% の [日付ヒストグラムクエリの性能向上](https://github.com/opensearch-project/opensearch-build/issues/4562#issuecomment-2103212378) を確認しています。この最適化により、[PubMed Central](https://www.ncbi.nlm.nih.gov/pmc/tools/ftp/) (PMC) ベンチマークでこれらのクエリに見られていた性能の劣化も解消されました。

![2.13 から 2.14 にかけてのアグリゲーションクエリの性能向上](/images/explore-opensearch-2-14/ac2ccded2e66.png)
*2.13 から 2.14 にかけてのアグリゲーションクエリの性能向上*

### リクエストキャッシュの階層型キャッシュによる検索効率の改善 (実験的機能)

OpenSearch 2.14 では、リクエストキャッシュ内の [階層型キャッシュ](https://opensearch.org/docs/latest/search-plugins/caching/tiered-cache/) を実験的機能としてサポートしました。OpenSearch は RequestCache のようなオンヒープキャッシュを使ってデータ取得を高速化し、検索レイテンシを大きく改善しています。ただし、オンヒープキャッシュのサイズはノードの利用可能なメモリに制限されます。データセットが大きくなるとこの制限が問題になり、キャッシュの追い出しやキャッシュミスが起きます。この問題を緩和するため、本リリースでは IndicesRequestCache 向けの階層型キャッシュの仕組みを導入し、はるかに大きなデータセットをキャッシュできるようにしました。階層型キャッシュのフレームワークは複数の階層で構成され、階層ごとにサイズと性能特性が異なります。オンヒープキャッシュのような上位の高速な階層から追い出されたアイテムは、ディスクキャッシュのような下位の低速な階層に移されます。下位の階層は容量が大きい反面、レイテンシも高くなります。本リリースには、階層型キャッシュに必要なディスクキャッシュの実装を提供する cache-ehcache も新たに含まれています。この実験的機能を試したい方は、ドキュメントで詳細とインストール手順を確認してください。

## 使いやすさ

本リリースには、ナビゲーション、データの発見、データの探索の各領域で OpenSearch の **使いやすさ** を改善する継続的な取り組みを反映した更新が含まれています。

### 一貫したナビゲーションとデータ探索ツールで複数のデータソースにアクセス

OpenSearch Dashboards の [複数データソース](https://opensearch.org/docs/latest/dashboards/management/multi-data-sources/) のサポートにより、複数の OpenSearch クラスタにまたがるデータソースを管理し、可視化を 1 つのダッシュボードにまとめられます。本リリースでは、複数データソースの機能を 9 つの外部 Dashboards プラグインに拡張しました。対象は Index Management、ML Commons、Search Relevance、Anomaly Detection、Maps、Security、Notifications、Trace Analytics、Query Workbench です。また、コアプラグインの Region Map と time-series visual builder (TSVB) の 2 つでも複数データソースを使えるようになりました。ナビゲーションバーに表示したりページに埋め込んだりできる新しいメニューコンポーネントにより、データソースやダッシュボードをまたいで一貫したインターフェイスを提供します。これらの更新は、さまざまなデータソースや業務のデータを可視化して知見を引き出すための、統一された「dashboards anywhere」のユーザー体験に向けた一歩です。

### クラスタ設定の柔軟性向上 (実験的機能)

OpenSearch の複数データソース機能に関連して、[クラスタレベルの動的アプリケーション設定](https://opensearch.org/docs/latest/dashboards/csp/csp-dynamic-configuration/) が実験的機能として追加されました。この機能を使うと、Content Security Policy (CSP) ルールなどの追加のクラスタ設定を安全かつ柔軟に制御できます。セキュリティ基準を維持しつつ、良好なユーザー体験を保つことに役立ちます。

## 検索と ML

OpenSearch 2.14 では、ML を活用したアプリケーションやインテグレーションを構築しやすくするため、OpenSearch の **検索と ML** のツールキットにいくつかの機能が加わりました。

### API ネイティブな取り込みで任意の ML モデルを統合し、ソリューションを素早く構築

[ML フレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/integrating-ml-models/) の更新により、任意の ML モデルを統合し、[Ingest API](https://opensearch.org/docs/latest/api-reference/ingest-apis/index/) を通じてモデルでデータストリームを拡充できるようになりました。モデル API は、カスタムモデルや AI サービス向けに、ユーザー定義のモデルインターフェイス (モデルの入力と出力に対する厳密な型付け) をサポートしました。これらの API は AI コネクタによって動作し、AI コネクタは任意の ML モデルホスティングや AI API プロバイダーと統合できます。

これまで ML フレームワークで統合できるのはテキスト埋め込みモデルに限られており、Ingest API 経由でベクトル埋め込みを生成する埋め込み用の取り込みプロセッサーが用意されていました。本リリースでは [ML 推論プロセッサー](https://opensearch.org/docs/latest/ingest-pipelines/processors/ml-inference/) を導入しました。このプロセッサーを使うと、統合済みの任意の ML モデルで推論を実行し、パイプラインのデータを拡充できます。対象となるモデルには、固有表現抽出 (NER)、光学文字認識 (OCR)、画像メタデータ抽出 (物体の分類器や検出器)、マルチモーダル埋め込み、言語検出や個人を特定できる情報 (PII) の検出などがあります。これらのモデルを使えば、メタデータの自動生成やインテリジェントな文書処理を伴う多様なユースケースに対応できます。こうした処理は従来は人手に頼ることが多く、時間がかかり、非効率で、規模を広げるとコストもかさむものでした。今後は標準化された API を通じてネイティブな統合と抽象化を利用できるため、モデルプロバイダーを容易に切り替えながら、より素早く構築できます。

### LangChain アプリケーションのセマンティックキャッシュとして OpenSearch を利用

OpenSearch は LangChain アプリケーション向けのセマンティックキャッシュを提供するようになりました。セマンティックキャッシュは OpenSearch の k-NN インデックスを使って大規模言語モデル (LLM) のリクエストとレスポンスをキャッシュします。高価な LLM 呼び出しを減らせるので、コストを削減できます。これまでも、OpenSearch の [ベクトルストア](https://python.langchain.com/docs/integrations/vectorstores/opensearch/) と [検索拡張生成](https://python.langchain.com/docs/templates/rag-opensearch/) (RAG) テンプレートを使って、LangChain 上でチャットボットなどのアプリケーションを構築できました。今回から、OpenSearch を [セマンティックキャッシュ](https://python.langchain.com/docs/integrations/llms/llm_caching/#opensearch-semantic-cache) としても使えます。たとえば「how do I use OpenSearch for vector search」のような LLM リクエストへのレスポンスをキャッシュしておけば、「instruct me on using OpenSearch as a vector database」のような類似のリクエストには、追加の高価な LLM 呼び出しなしで応答できます。

### ベクトルインターフェイスでニューラルスパースクエリを構築

バージョン 2.11 でリリースされた [ニューラルスパース](https://opensearch.org/docs/latest/search-plugins/neural-sparse-search/) 機能は、セマンティックスパースエンコーダーを使ってセマンティック検索アプリケーションの構築を簡単にします。これまでニューラルスパース検索は、クエリ時の ML 推論パイプラインを抽象化して管理する高レベルのクエリインターフェイスから利用していました。ユーザーはこのインターフェイスを通じて、語句ベースのクエリや自然言語クエリを実行できました。本リリースでは、より低レベルのベクトルクエリインターフェイスを追加しました。このインターフェイスでは、重み付きトークンのリストとして表したスパースベクトルを入力に渡してニューラルスパースクエリを実行できます。これにより、ML 推論とパイプライン処理をクライアント側で管理する選択肢が加わりました。ユーザーはクライアント側でスパースベクトルを重み付きトークンのリストとして生成し、このトークンリストをクエリに入力して、意味的に類似したドキュメントを取得します。

### 最大距離またはベクトルスコアで k-NN の結果をフィルタリング

これまで類似検索は、k-NN、つまり最も類似した「上位 k 件」のドキュメントを見つけることを前提に設計されてきました。本リリースでは [k-NN クエリインターフェイス](https://opensearch.org/docs/latest/search-plugins/knn/radial-search-knn/) を拡張し、一定の最大距離またはベクトルスコアの範囲内にある結果だけを取得できるようにしました。この機能は、類似度が十分に高い結果 (たとえば 0.95 以上) をすべて取得したいユースケースに適しています。関連性の高い結果が「上位 k 件」の枠に入らないために取りこぼされることを防げます。

### インデックスエイリアスに対応した検索パイプライン

[検索パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/index/) は、ハイブリッド検索や会話型検索などの OpenSearch の機能を支える中核コンポーネントです。検索パイプラインを使うと、サーバー側でクエリリクエストと検索結果を拡充するプロセッサーの並びを設定できます。今回の [機能強化](https://opensearch.org/docs/latest/search-plugins/search-pipelines/using-search-pipeline/) により、1 つの検索パイプラインを複数のインデックスやエイリアスのデフォルトとして使えるようになりました。インデックスエイリアスと組み合わせて検索パイプラインを使えるので、パイプラインを再利用しやすくなります。

## 安定性、可用性、耐障害性

2.14 リリースには、配布アーティファクトの **安定性、可用性、耐障害性** を支える更新も含まれています。

### アーティファクト検証用の新しい PGP 公開鍵

OpenSearch の現在の PGP 公開鍵は 2024 年 5 月 12 日に有効期限を迎えます。今後もアーティファクトの署名を検証できるよう、有効期限が 2025 年 5 月 12 日の鍵に更新しました。TAR/ZIP/DEB/RPM のアーティファクトを検証する場合は、https://opensearch.org/verify-signatures.html から新しい公開鍵をダウンロードしてください。APT と YUM のリポジトリでは、次回のインストール時にパッケージマネージャーが更新された鍵の取得を自動的に試みます。

## OpenSearch 2.14 を始める

最新版の OpenSearch は [ダウンロードページ](https://opensearch.org/downloads.html) から入手できます。新しいツールの詳細は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.14.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.14.0.md/)、[ドキュメント](https://opensearch.org/docs/latest/) を参照してください。新しい可視化オプションを試すには [OpenSearch Playground](https://playground.opensearch.org/app/home#/) が便利です。本リリースへのフィードバックは、これまでと同様に [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。

*OpenSearch のイベントは世界各地に広がっています。ユーザーカンファレンスの規模が大きくなり、初の OpenSearchCon India の開催が近づいています。6 月 26 日にベンガルールで開催される OpenSearch コミュニティのイベントにぜひご参加ください。詳しくは [こちらのページ](https://opensearch.org/events/opensearchcon/2024/india/index.html) を参照してください。また、第 3 回となる [OpenSearchCon North America](https://opensearch.org/events/opensearchcon/2024/north-america/index.html) は 9 月 24〜26 日にサンフランシスコで開催されることが正式に決まりました。[講演の募集 (Call for Presentations)](https://opensearch.org/events/opensearchcon/2024/north-america/cfp.html) を受け付けていますので、早めに応募してください。*
