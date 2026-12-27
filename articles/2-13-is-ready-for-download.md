---
title: "[翻訳] OpenSearch 2.13 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "machinelearning", "generativeai", "alerting"]
publication_name: "opensearch"
published: true
published_at: 2024-04-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/2-13-is-ready-for-download/

OpenSearch 2.13 がリリースされ、[ダウンロード](https://opensearch.org/downloads.html)できるようになりました。最新版の OpenSearch には、AI を活用したアプリケーションの構築に役立つ機械学習 (ML) ツールが多数含まれています。あわせて、運用データへのアクセスと分析を容易にする改善や、OpenSearch クラスタの耐障害性を高める新しい手段も加わりました。新しいリリースは [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で実際に試せます。変更点の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.13.0.md) を参照してください。

## AI を活用した検索アプリケーションの設定を自動化

2.12 で experimental として導入された [flow framework](https://opensearch.org/docs/latest/automating-configurations/index/) が一般提供 (GA) となり、本番環境で使えるようになりました。この機能を使うと、セマンティック検索、マルチモーダル検索、会話型検索などの [高度な検索機能](https://opensearch.org/docs/latest/search-plugins/) が必要とする検索パイプラインや取り込みパイプラインのリソース設定を自動化できます。ml-commons のリソース設定を自動化する既存の機能に加えて、OpenSearch の AI ソリューションを持ち運び可能な [テンプレート](https://opensearch.org/docs/latest/automating-configurations/workflow-templates/) としてパッケージ化できるようになります。さらに、OpenAI、Amazon Bedrock、Cohere などの API と [コネクタ](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/#supported-connectors) 経由で連携するモデルについて、設定を自動化する定義済みテンプレートも追加しました。セマンティック検索、ニューラルスパース検索、ハイブリッド検索、マルチモーダル検索のさまざまな設定を自動化するテンプレートも用意しています。これらのテンプレートには自動化のワークフローが定義されており、より抽象度の高い宣言的なインターフェースを通じて 1 回の API 呼び出しで実行できます。そのため、何段階もの手順が必要だった設定作業が簡単になります。

## 更新されたコネクタで AI を活用したワークロードを構築

本リリースでは、OpenSearch の AI [コネクタ](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/index/) を改善しました。コネクタを使うと、OpenSearch を OpenAI、Cohere、Amazon SageMaker などの AI/ML サービスと連携させ、セマンティック検索のような AI を活用したワークロードを構築できます。今回、タイムアウトの設定とモデルの自動デプロイを行うための新しい設定を追加しました。これにより、AI サービスとの連携を以前より手軽に管理できます。

## FAISS エンジンのインデックスでメモリ使用量を削減

2.13 から、FAISS エンジンを使う k-NN インデックスで [量子化ベクトル](https://opensearch.org/docs/latest/search-plugins/knn/knn-vector-quantization/) をインデックスできるようになりました。1 次元あたり 4 バイトを必要とするベクトルをそのまま保存する代わりに、1 次元あたり 2 バイト (半精度浮動小数点数) に圧縮できます。これにより k-NN インデックスのサイズを縮小でき、精度とレイテンシへの影響を最小限に抑えながら、メモリ使用量を最大 50% 削減できる可能性があります。これまでベクトルの量子化は Lucene ベースの k-NN インデックスでしか使えませんでしたが、高性能でスケーラブルな FAISS エンジンのインデックスでも同じ利点を得られるようになりました。

## 生成 AI を活用したユーザー体験を構築

OpenSearch 2.12 で experimental 機能として導入された [OpenSearch Assistant Toolkit](https://opensearch.org/docs/latest/ml-commons-plugin/opensearch-assistant/) が GA になりました。このツールキットを使うと、開発者は OpenSearch 上で対話型の AI アシスタントを構築できます。ユーザーはこのアシスタントに自然言語で問いかけ、運用ログやセキュリティログのデータを検索できます。大規模言語モデル (LLM) と組み合わせれば、ユーザーは OpenSearch の Piped Processing Language (PPL) やデータのスキーマ、フィールドを知らなくても、生成 AI を使って運用上の問題をすばやく特定できます。チームに加わったばかりのメンバーや経験の浅いメンバーは、新しいクエリ言語を覚える必要がなくなります。経験のあるメンバーも、クエリを組み立てるたびにデータのスキーマを調べる手間を省けます。ユーザーは「過去 1 時間に payment サービスで 503 エラーは何件発生したか」のようにデータについて質問するだけで済み、OpenSearch が対応する PPL クエリを自動で生成して実行します。

## LLM の出力にガードレールを追加

OpenSearch は LLM と連携して生成 AI のユースケースを実現する機能を備えています。LLM は有害なコンテンツを生成する可能性があるため、本リリースでは OpenSearch の [agent framework](https://opensearch.org/docs/latest/ml-commons-plugin/agents-tools/index/) に、[ユーザー定義の正規表現ルール](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/guardrails/) や単語リストのサポートを追加しました。これらを使うと、連携した LLM が生成する不適切なテキストをフィルタリングできます。

## ハイブリッド検索の結果に集約を適用

[ハイブリッド検索](https://opensearch.org/docs/latest/search-plugins/hybrid-search/) はテキスト検索とニューラル検索の結果を組み合わせ、どちらか一方だけを使う場合よりも関連性の高い結果を返します。今回、組み合わせた結果に [post-filter](https://opensearch.org/docs/latest/search-plugins/hybrid-search/#combining-hybrid-search-and-aggregations) をかけたり、集約 (aggregation) を適用したりできるようになりました。これにより、ファセット検索のようなユースケースに対応できます。

## 外部データソースのクエリと管理を効率化

コストを最適化したい OpenSearch コミュニティのメンバーの中には、クエリの頻度が低いデータを OpenSearch の外にあるオブジェクトストアに保存している方もいます。2.9 で導入したデータソース機能では、新しい Apache Spark データソースタイプを作成して、オブジェクトストアに直接クエリを実行できます。[クエリの性能を高めたい](https://opensearch.org/docs/latest/dashboards/management/accelerate-external-data/) 方向けには、直接クエリを高速化する skipping index (2.9) と、データを OpenSearch のインデックスに直接取り込む materialized view と covering index (いずれも 2.11) をリリースしてきました。2.13 では、新しい skipping index のタイプとして [Bloom filter](https://opensearch.org/docs/latest/install-and-configure/configuring-opensearch/index-settings/) を追加しました。Bloom filter は、IP アドレスやホスト名のように取りうる値の種類が多いデータ型に対して、より効率的に動作します。また、[データソースの操作性](https://opensearch.org/docs/latest/dashboards/management/multi-data-sources/) も改善しました。コミュニティのメンバーは、[Query Workbench](https://opensearch.org/docs/latest/dashboards/query-workbench/) で SQL 文を書く代わりに、画面上でテーブルや高速化の設定を管理できるようになりました。今後のリリースでは、オブザーバビリティのログ機能を [Discover](https://opensearch.org/docs/latest/dashboards/discover/index-discover/) に統合し、クエリの操作性を改善する予定です。

この機能のコントリビューターは、コミュニティからのフィードバックを待っています。詳細の確認や意見の共有は [opensearch-spark](https://github.com/opensearch-project/opensearch-spark)、[sql-plugin](https://github.com/opensearch-project/sql/tree/main/plugin)、[opensearch-dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards) で行ってください。

## I/O ベースの admission control で耐障害性を向上

OpenSearch には、受信したリクエストによってクラスタが過負荷にならないようにするため、[search backpressure](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/search-backpressure/) や [shard indexing backpressure](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/shard-indexing-backpressure/) といった機能があります。これらは問題が起きてから対処する仕組みです。OpenSearch 2.13 ではこれに加えて、負荷の急増や増加からクラスタを事前に保護する仕組みを追加しました。新しく追加した [I/O ベースの admission control](https://opensearch.org/docs/latest/api-reference/nodes-apis/nodes-stats) では、クラスタの I/O 使用量が定義済みのしきい値を超えると、OpenSearch は I/O 使用率がしきい値を下回るまでリクエストを拒否します。JVM ベースや CPU ベースの admission control とは別に、クラスタの耐障害性を高める仕組みがもう 1 つ加わったことになります。

## クラスタをまたいでアラートをスケール

大量のデータを持つ OpenSearch コミュニティのメンバーは、スケーリング、コンプライアンス、災害対策の要件を満たすため、データを複数のクラスタやノードに分けて保存することがあります。データを複数のクラスタに保存していると、クラスタごとにアラートを管理しなければならず、手間がかかります。2.13 では、Alerting プラグインに新しく cross-cluster monitor を導入しました。cross-cluster monitor は OpenSearch のクラスタ横断検索 (cross-cluster search) を使ってリモートクラスタ上でアラートのクエリを実行するため、アラートの仕組みを 1 か所でまとめて管理しやすくなります。インデックス作成やクエリとは独立してアラートをスケールさせたい場合は、すべてのアラートタスクを管理するアラート専用のクラスタを構成できるようになりました。cross-cluster monitor の詳細は [アラートのドキュメント](https://opensearch.org/docs/latest/observing-your-data/alerting/index/) を参照してください。追加機能を提案したい場合は、[GitHub issue](https://github.com/opensearch-project/alerting) を作成してください。

## OpenSearch 2.13 を使い始める

最新版の OpenSearch は、さまざまなディストリビューションで [こちらからダウンロード](https://opensearch.org/downloads.html) できます。今回紹介した機能やその他の多くの新機能については、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.13.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.13.0.md/)、[ドキュメント](https://opensearch.org/docs/latest/) を参照してください。[OpenSearch Playground](https://playground.opensearch.org/app/home#/) は常に最新版に更新されているので、OpenSearch Dashboards の新しい可視化ツールを試せます。本リリースへのフィードバックは、ぜひ [コミュニティフォーラム](https://forum.opensearch.org/) で共有してください。

## *OpenSearchCon Europe がまもなく開催*

*OpenSearch Project は、初めてとなる [ヨーロッパでのユーザーカンファレンス](https://opensearch.org/events/opensearchcon/2024/europe/index.html) を 5 月 6 日と 7 日にベルリンで開催します。この地域のコミュニティメンバーが集まり、2 日間にわたって学びとコミュニティづくりを行います。ぜひご参加ください。講演募集には予想を大きく上回る応募があり、カンファレンスのプログラムはまもなく公開する予定です。[こちらから席を予約](https://tickets.plainschwarz.com/opensearchconeu/) してください。4 月 8 日まではアーリーバード価格で申し込めます。*
