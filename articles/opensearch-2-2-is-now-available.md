---
title: "[翻訳] OpenSearch 2.2 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "knn", "sql", "anomalydetection"]
publication_name: "opensearch"
published: true
published_at: 2022-08-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-2-is-now-available/

OpenSearch 2.2 の [ダウンロード](https://opensearch.org/downloads.html) が始まりました。今回のリリースには 23 の新機能と 12 の改善が含まれており、検索、分析、オブザーバビリティのワークロード向けのソリューションを構築・最適化しやすくなります。以下では、機械学習 (ML) モデル、データの可視化、クラスタの耐障害性などを強化する主な機能を紹介します。詳細はいつもどおり [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.2.0.md) を参照してください。

**更新**: 8 月 12 日、OpenSearch プロジェクトは security プラグインの脆弱性に関する [セキュリティアドバイザリ](https://github.com/opensearch-project/security/security/advisories/GHSA-f4qr-f4xx-hjxw) を公開しました。この脆弱性があると、ユーザーが特定の情報へのアクセスを制限していても、リクエストからその機密情報にアクセスできてしまいます。この問題は OpenSearch 2.2.0 で修正済みです。2.0.0 または 2.1.0 を使っている場合は、脆弱性を解消するために 2.2.0 へのアップグレードを推奨します。

## 新しい ML 機能とアルゴリズム

**ロジスティック回帰**: 今回のリリースでは、[ML Commons プラグイン](https://opensearch.org/docs/latest/ml-commons-plugin/index/) に [ロジスティック回帰アルゴリズム](https://github.com/opensearch-project/ml-commons/issues/318) が加わり、OpenSearch の ML 機能が広がりました。ロジスティック回帰は、「はい/いいえ」や「真/偽」のように 2 つの値のどちらかをとる結果をモデル化する用途によく使われます。新しいサンプルが特定のカテゴリに当てはまるかどうかを予測するといった分類問題を解くのに使える手法で、自然言語処理、レコメンデーションシステム、不正検知などの分野でさまざまなユースケースに応用できます。

**Lucene の HNSW 実装**: 2.2 リリースでは、プロジェクトと Lucene コミュニティの協力により、[近似 k-NN 検索](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/) 向けに Lucene の hierarchical navigable small worlds (HNSW) アルゴリズムの実装が [追加されました](https://github.com/opensearch-project/k-NN/issues/380)。これにより OpenSearch ユーザーは、プラットフォームに依存しない Lucene ベースの k-NN 検索と、C 言語ベースのライブラリである Non-Metric Space Library (Nmslib) や Facebook AI Similarity Search (Faiss) のどちらかを選べるようになりました。Nmslib と Faiss は、高いパフォーマンスとスケーラビリティが求められるワークロードに向いています。

**RCFSummarize アルゴリズム**: 今回のリリースでは、データを似たもの同士のグループに分けられる新しいクラスタリングアルゴリズム [RCFSummarize](https://github.com/opensearch-project/ml-commons/issues/356) も導入しました。RCFSummarize は従来の k-means アルゴリズムと違い、カテゴリ数を表す k の値を指定する必要がありません。実際の k をデータから適応的に求めるので、データから知見を得やすくなります。

OpenSearch 2.2 には、このほかにも以下の更新が含まれています。

**関連度による検索**: OpenSearch 2.2 では、Structured Query Language (SQL) や Piped Processing Language (PPL) を使って、入力クエリとの関連度でインデックス内のドキュメントを検索できるようになりました。[この更新](https://github.com/opensearch-project/sql/issues/182) により、関連度に基づく検索を組み立てる手段として、OpenSearch のクエリドメイン固有言語 (DSL) に加えて別の方法を選べるようになります。[SQL プラグイン](https://opensearch.org/docs/latest/search-plugins/sql/index/) で使えるようになった関連度ベースの関数と検索パラメータの全体像は、[この機能のドキュメント](https://github.com/opensearch-project/sql/blob/main/docs/user/ppl/functions/relevance.rst) を参照してください。

**Awareness 属性**: OpenSearch クラスタのバランスを保ち、ゾーンやラック単位の障害に耐えられるようにするため、[新しい設定オプション](https://github.com/opensearch-project/OpenSearch/issues/3367) を追加しました。`routing.allocation.balance.awareness` を有効にすると、レプリカ数が最大でも 2 つの awareness 属性 `cluster.routing.allocation.awareness.attributes` と `cluster.routing.allocation.awareness.force.zone.values` の倍数になるように制御されます。詳しくは [クラスタ構成に関するドキュメント](https://opensearch.org/docs/latest/opensearch/cluster/#advanced-step-6-configure-shard-allocation-awareness-or-forced-awareness) を参照してください。

**リージョンマップでのカスタム GeoJSON のサポート**: 2.2 より前は、OpenSearch Dashboards のリージョンマップで可視化に使えるベクターマップは限られたものだけでした。[この機能](https://github.com/opensearch-project/geospatial/issues/122) により、GeoJSON 形式で独自のリージョンをアップロードし、OpenSearch Dashboards の可視化でベクターマップとして使えるようになりました。可視化の上に独自の地理的な境界を描くこともできます。GeoJSON になじみがない方は [こちら](https://geojson.org/) から始めてください。

**データロールアップの強化**: データ分析のワークロードでは、古い時系列データからも価値のある知見が得られます。しかし、古くなったデータセットをすべてそのまま保持し続けると、ストレージのコストがかさみます。2.2 の OpenSearch では、いくつかの [ロールアップ機能の強化](https://github.com/opensearch-project/index-management/issues/408) を行いました。Mustache テンプレートを使って、古いデータの集計結果を動的に決まるターゲットインデックスにロールアップできます。また、複数のターゲットインデックスに対して 1 つの検索クエリを実行できるようになりました。これらの機能を使えば、データの粒度を下げてコストの負担を抑えつつ、古い時系列データを引き続き活用できます。

**異常の詳細ページでの特徴量の寄与度の表示**: OpenSearch はバージョン 1.2 で、異常検知機能に特徴量の寄与度 (feature attribution) と期待値を追加しました。今回のリリースでは、どのデータが異常の原因になっているかを把握しやすくする [新しいユーザー体験](https://github.com/opensearch-project/anomaly-detection/issues/299) を導入しました。この更新により、以下の例のように、異常検知の詳細ページに特徴量の寄与度と期待値が表示されます。

![](/images/opensearch-2-2-is-now-available/d30d61bf129b.png)

![](/images/opensearch-2-2-is-now-available/bfe8ead0f9f8.png)

## 使ってみる

OpenSearch 2.2 は [こちらからダウンロード](https://opensearch.org/downloads.html) できます。最新の [ドキュメント](https://opensearch.org/docs/latest) と [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.2.0.md) を確認してください。バージョン 2.3 で予定している新機能や改善については、[OpenSearch Project のロードマップ](https://github.com/orgs/opensearch-project/projects/206) で随時お知らせします。
