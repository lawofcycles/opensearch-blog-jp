---
title: "[翻訳] OpenSearch 2.11 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "machinelearning", "security", "rag"]
publication_name: "opensearch"
published: true
published_at: 2023-10-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/get-started-opensearch-2-11/

OpenSearch 2.11 が [リリース](https://opensearch.org/downloads.html) されました。本リリースには、[オブザーバビリティ](https://opensearch.org/platform/observability/index.html) アプリケーション向けの新機能、[検索](https://opensearch.org/platform/search/index.html) ツールの選択肢の拡大、データの耐久性の強化などが含まれており、試せる実験的機能も新たに加わっています。本リリースの変更点の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.11.0.md) を参照してください。OpenSearch Dashboards は [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試せます。

## マルチモーダル検索をアプリケーションに組み込みやすく

本リリースでは、ニューラル検索を使ったテキストと画像のマルチモーダル検索が導入されました。この機能を使うと、商品カタログの項目 (商品画像と説明文) のような画像とテキストの組を、見た目と意味の類似度にもとづいて検索できます。これにより、より関連性の高い結果を返す新しい検索体験を作れます。たとえばユーザーが「白いブラウス」と検索すると、該当する商品画像が返ってきます。これは、この検索を支える機械学習 (ML) モデルが、言葉の意味と画像の視覚的な特徴を結び付けられるためです。画像で検索して見た目の似た商品を探すことも、テキストと画像の両方で検索して特定の商品カタログ項目に最も近い商品を探すこともできます。アプリケーションからマルチモーダルモデルに直接接続してマルチモーダル検索クエリを実行できるので、独自のミドルウェアを作る必要はありません。マルチモーダルのセマンティック検索の始め方は [マルチモーダル検索のドキュメント](https://opensearch.org/docs/latest/search-plugins/neural-multimodal-search/) を参照してください。今後のリリースでは、この機能で扱える入力の種類が増える予定です。

## セマンティック検索アプリケーションに最適な検索方式を選べるように

これまで OpenSearch がテキストベースの [ベクトル検索](https://opensearch.org/platform/search/vector-database.html) で提供していたのは、密ベクトル検索 (dense retrieval) だけでした。本リリースから、セマンティック検索アプリケーションで [スパース検索 (sparse retrieval)](https://opensearch.org/docs/latest/search-plugins/neural-sparse-search/) と密ベクトル検索のどちらかを選べるようになりました。

どちらの方式にもトレードオフがあり、どちらが適しているかはアプリケーションによって変わります。たとえば密ベクトル検索は一般に検索の関連性が高い一方で、メモリと計算リソースを多く消費し、レイテンシーも高くなります。これに対して新しいスパース検索には、長所の異なる 2 つのモードがあります。document-only モードは BM25 検索に近い低レイテンシーで動作しますが、密ベクトル方式と比べて高度な構文の利用に制限があります。bi-encoder モードは検索の関連性を最大化できますが、レイテンシーは高くなります。今回の更新により、性能、精度、コストの要件に最も合う方式を選べるようになりました。各方式の詳細と、ワークロードごとの利点については、今後公開予定のブログ記事で取り上げます。

## 検索結果を比較してチューニングする

OpenSearch 2.4 で実験的機能として導入された [検索結果比較ツール](https://opensearch.org/docs/latest/search-plugins/search-relevance/index/#compare-search-results) が、本リリースで一般提供 (GA) となり、本番ワークロードで使えるようになりました。このツールを使うと、以下の UI の例のように、2 つの異なる検索クエリの結果を OpenSearch Dashboards で並べて比較できます。たとえばテキスト検索の結果とセマンティック検索クエリの結果を比較すれば、両方のランキングを見ながら結果をチューニングできます。

![](/images/get-started-opensearch-2-11/00203dbf82fb.png)

## スナップショットと remote-backed storage の連携による効率的なデータ保護

現在の OpenSearch には、データの耐久性を高める組み込みの仕組みが 2 つあります。1 つは [remote-backed storage](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/remote-store/index/) で、すべてのトランザクションをインデックス単位で、任意のクラウドストレージサービスに自動で保存できます。もう 1 つは [スナップショット](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/index/) で、クラスターのインデックスとメタデータのスナップショットを、設定済みのリポジトリに任意のタイミングで作成できます。本リリースで追加された機能を使うと、データを丸ごと複製する代わりに、remote-backed storage のリポジトリにあるデータを参照するスナップショットを作成できます。これにより、計算リソースの負荷を抑えて、スナップショットをより効率的に使えます。

## Security Analytics の使い勝手の改善

最近実施した [ユーザビリティ調査](https://forum.opensearch.org/t/user-feedback-on-security-analytics-updates/15579) の結果を受けて、本リリースでは [Security Analytics](https://opensearch.org/platform/security-analytics/index.html) を使い始めやすくするための UI の更新を行いました。新しいワークフローでは、OpenSearch Dashboards で [脅威検出器 (threat detector) を作成](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/detectors-config/) してアラートを設定する手順が簡単になりました。手順の数を減らし、一部のフォーム項目の意味をわかりやすくしています。また、[ログタイプ](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/log-types/) にカテゴリが追加されました。組み込みのログタイプとカスタムログタイプが定義済みのカテゴリに分類されるので、フィルタリングや並べ替えが容易になります。

## OpenSearch Dashboards のセキュリティ強化

OpenSearch 2.11 で、OpenSearch Dashboards から AngularJS への依存を取り除く [長期プロジェクト](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/1560) が完了しました。AngularJS はすでにサポートが終了 (end-of-life) しているため、今回の対応は OpenSearch Dashboards の技術基盤を新しくし、セキュリティを強化することにつながります。変更内容の詳細とユーザーへの影響については、最近公開した [GitHub の告知](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4993) を確認してください。

## プラグイン開発向けに REST レイヤーでの認可を導入

[REST レイヤーの認可](https://opensearch.org/docs/latest/security/access-control/rest-layer-authz/) を使うと、プラグイン開発者は transport レイヤーの認可に加えて、REST エンドポイントに対してもアクセス制御を設定できます。これまで OpenSearch は、認可チェックを transport レイヤーでのみ実施していました。しかし extension は REST レイヤーだけを通して OpenSearch クラスターとやり取りするため、extension の導入に合わせて REST レイヤーでも認可チェックを実装する必要がありました。この機能は独立した機能として提供されており、プラグイン開発者はルートにもう 1 段のセキュリティを追加できます。この機能を extension フレームワークに統合する作業は現在進行中です。

## 実験的機能

OpenSearch 2.11 には、一般提供前の新しいツールを試せるように、実験的機能が含まれています。実験的機能は本番環境で使用しないでください。

## トレースで OpenSearch のリクエストを追跡する

OpenSearch 2.11 では、OpenSearch のリクエストとタスクをトレースする機能が実験的機能として導入されました。本リリースで導入された新しいフレームワークを使うと、開発者は OpenSearch のリクエストとタスクが分散アーキテクチャ内のコンポーネントやサービスをどのように通過するかを追跡できます。ユーザーもこの機能を有効にすれば、リクエストをトレースしてシステム内での経路を監視したり、リクエストのレイテンシーを計測したりできます。本リリースでは、この機能をネットワークレイヤー、REST レイヤー、transport レイヤーで利用できます。今後の開発では、トレースとスパンのデータを異なる粒度や異なるコードパスで収集する機能が追加される予定です。詳細と試し方は [ドキュメント](https://opensearch.org/docs/latest/observing-your-data/trace/distributed-tracing/) を参照してください。フィードバックは [RFC (request for comments)](https://github.com/opensearch-project/OpenSearch/issues/6750) にお寄せください。

## 検索拡張生成 (RAG) のパイプラインをカスタマイズする

本リリースでは、OpenSearch 2.10 で実験的なツールキットとして導入された [会話型検索 (conversational search)](https://opensearch.org/docs/latest/ml-commons-plugin/conversational-search/) の機能を強化し、検索拡張生成 (RAG) パイプラインをカスタマイズするための新しいパラメータをいくつか追加しました。これらは省略可能なパラメータで、生成 AI アプリケーションの中で OpenSearch が大規模言語モデル (LLM) とやり取りする方法を調整できます。利用できるパラメータは、この機能の [ドキュメント](https://opensearch.org/docs/latest/ml-commons-plugin/conversational-search/) を参照してください。

最新版の OpenSearch は [ダウンロードページ](https://opensearch.org/downloads.html) から入手できます。ここで紹介した機能やその他の多くの機能の詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.11.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.11.0.md/)、[ドキュメント](https://opensearch.org/docs/2.11/) を参照してください。[OpenSearch Playground](https://playground.opensearch.org/app/home) を使えば、ダウンロードする前に可視化ツールキットをすぐに試せます。OpenSearch 2.11 の新機能をさらに詳しく紹介するブログ記事も今後公開する予定です。
