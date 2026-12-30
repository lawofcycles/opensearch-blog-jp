---
title: "[翻訳] OpenSearch 2.11 までのパフォーマンス改善の進捗"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "performance", "benchmark", "lucene", "elasticsearch"]
publication_name: "opensearch"
published: true
published_at: 2024-01-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-performance-improvements/

OpenSearch は、開発者がデータの取り込み、検索、可視化、分析に使う、コミュニティ主導のオープンソースの検索・分析スイートです。OpenSearch Project は [2021 年 1 月に発表](https://aws.amazon.com/blogs/opensource/stepping-up-for-a-truly-open-source-elasticsearch/)され、Elasticsearch 7.10.2 のオープンソースフォークとして始まりました。OpenSearch 1.0 は [2021 年 7 月](https://opensearch.org/blog/opensearch-general-availability-announcement/)に本番利用向けにリリースされました。ライセンスは [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0) (ALv2) で、コードベースはすべて [GitHub で公開](https://github.com/opensearch-project)しています。プロジェクトはこれまで一貫して、大量のインデックス作成と低レイテンシの検索に向けて、オープンソースのコアエンジンの性能改善に取り組んできました。レイテンシを下げて効率を上げることで、すべてのユーザーに最良の体験を提供することを目指しています。

本記事では、OpenSearch がこれまでに実施してきた戦略的な改善と性能関連の機能を全体的に紹介します。あわせて、今後の [Performance Roadmap](https://github.com/orgs/opensearch-project/projects/153/views/1) も紹介します。最新バージョンの OpenSearch 2.11 のコアエンジンの性能を、フォーク直前の状態と比較し、フォーク以降の進歩に焦点を当てます。この目的のため、OpenSearch のフォーク元のベースラインとして Elasticsearch 7.10.2 を選び、フォーク後に提供したすべての変更 (OpenSearch 1.0〜2.11) を測定できるようにしました。これらの改善はコミュニティとの協力で実現したものです。OpenSearch Project は、特に性能改善の分野でコミュニティの参加をさらに広げたいと考えています。

## これまでの性能改善

OpenSearch の性能改善は、大きく次の 3 つに分類できます。

1. **インデックス作成の性能**
2. **クエリの性能**
3. **ストレージ**

以下の図に、リリース以降の OpenSearch の性能改善をまとめます。

![](/images/opensearch-performance-improvements/19cdca7b62e8.png)

ログ分析のワークロードは一般にインデックス作成の負荷が高く、リソースを多く消費する特定のクエリに頼ることが多くあります。一方、検索のワークロードでは、インデックス作成とクエリの比率がより均等です。以下で詳しく説明する Elasticsearch 7.10.2 と OpenSearch 2.11 の比較分析では、インデックス作成スループットが 25% 向上し、よく使われるクエリタイプの一部でクエリレイテンシが 15〜98% 短縮しました。さらに Zstandard 圧縮を使うと、ディスク上のデータサイズが 15〜30% 減少しました。

### インデックス作成の性能への取り組み

今年リリースした OpenSearch の主要機能のいくつかは、インデックス作成の効率を改善しました。OpenSearch はインデックス作成の処理方法を設計し直し、**セグメントレプリケーション**を実現しました。セグメントレプリケーションは、元のドキュメントではなくインデックスのセグメントを複製する物理レプリケーションの方式です。Lucene の [Near-Real-Time (NRT) Segment Index Replication API](https://blog.mikemccandless.com/2017/09/lucenes-near-real-time-segment-index.html) をもとにした新しいレプリケーション戦略で、OpenSearch 2.7 で一般提供を開始しました。セグメントレプリケーションでは、デフォルトのドキュメントレプリケーションと比べて取り込みスループットが最大 25% 向上しました。セグメントレプリケーションの詳細は[こちらの記事](https://opensearch.org/blog/segment-replication/)を参照してください。

バージョン 2.10 では **remote-backed storage** を導入しました。これにより、Amazon Simple Storage Service (Amazon S3) や Oracle Cloud Infrastructure (OCI) Object Storage などのオブジェクトストレージにセグメントを直接書き込めるようになり、データの耐久性が上がります。remote-backed storage を使うと、取り込んだデータはすべて、ローカルディスクに加えて設定したリモートストアにも保存されます。リモートストアは refresh のたびに自動的にポイントインタイムのリカバリポイントになります。そのため、設定したリモートストアと同じ耐久性で、目標復旧時点 (RPO) ゼロを達成できます。詳細は[こちらの記事](https://opensearch.org/blog/remote-backed-storage/)を参照してください。

### クエリの性能への取り組み

OpenSearch は、多様なユースケースに向けて幅広いクエリタイプをサポートしています。包括的な検索機能から、さまざまな集計、フィルタリング、ソートまで揃っています。ベクトル検索の普及を受けて、OpenSearch が大きく改善したクエリ性能の分野の 1 つが、大規模なベクトルクエリの処理です。OpenSearch のベクトルエンジンは、数十億規模のベクトル検索を、低いレイテンシと高い再現率で高速に実行できます。

最近追加したスカラー量子化と直積量子化 (product quantization) により、クラスタのメモリ使用量を最大 80% 削減しました。ネイティブライブラリ (`nmslib` と `faiss`) と、SIMD 命令を使う HNSW を取り入れたことで、ベクトルのインデックス作成と検索クエリが高速になりました。数十億件のドキュメントを使った大規模なテストでは、OpenSearch は Lucene の ANN 検索と比べてレイテンシが約 30% 低くなりました。詳細は[こちらのパートナー紹介記事](https://opensearch.org/blog/aws-knn-algorithms-workload-optimizations/)を参照してください。

ログ分析、時系列データ、検索でよく使われるクエリタイプについても、コアのクエリ性能に幅広く投資を続けています。Elasticsearch 7.10.2 からのフォーク以降、OpenSearch は多くのクエリタイプで大きく改善しました。私たちが実施したベンチマークでは、match all、範囲クエリ、集計クエリ、全文検索クエリなど、よく使われるクエリ操作で 15〜98% の性能向上が見られました。ベンチマークの主な結果は以降のセクションで紹介します。

### ストレージへの取り組み

ストレージも、ログ分析と検索のワークロード全体の効率を左右する大きな要素です。OpenSearch 2.9 以降では Zstandard 圧縮を使えます。デフォルトの圧縮とほぼ同じ CPU 使用率のまま、ディスク上のデータサイズを 30% 削減できます。進行中の取り組みの 1 つである `match_only_text` フィールドの追加 ([#11039](https://github.com/opensearch-project/OpenSearch/pull/11039) を参照) では、主にテキストデータフィールドの最適化により、ディスク上のデータを約 25% 削減できる見込みが得られています。この機能は次期リリースの OpenSearch 2.12 で利用できる予定です。

## 測定した性能改善

Elasticsearch 7.10.2 と OpenSearch 2.11 の性能を比較するため、ログ分析、時系列、検索で広く使われるシナリオのクエリ操作を実行しました。各バージョンを動かすクラスタでクエリを実行し、得られた性能を記録しました。以下のサブセクションで、この検証の主な結果を紹介します。

### ログ分析

ログ分析のユースケースでは、OpenSearch Project のマクロベンチマークツールである [OpenSearch Benchmark](https://opensearch.org/docs/latest/benchmark/index/) の `http_logs` ワークロードを使い、よく使われるクエリ操作を再現しました。主な結果は以下のとおりです。

- ソート付きの `match_all` クエリは、全体的に 20 倍以上高速になりました。この分野での複数の改善 ([#6321](https://github.com/opensearch-project/OpenSearch/pull/6321) と [#7244](https://github.com/opensearch-project/OpenSearch/pull/7244) を参照) と、Lucene 側のその他の改善によるものです。
- タイムスタンプでの昇順・降順の sort-after クエリは、全体で最大 70 倍高速になりました。導入した最適化 ([#6424](https://github.com/opensearch-project/OpenSearch/pull/6424) や [#8167](https://github.com/opensearch-project/OpenSearch/issues/8167) など) は、`int`、`short`、`float`、`double`、`date` などのさまざまな数値型に適用されます。
- `search_after` などのよく使われるその他のクエリでは、レイテンシが約 60 分の 1 になりました。検索時に不要なセグメントを適切にスキップする改善 ([#7453](https://github.com/opensearch-project/OpenSearch/pull/7453) を参照) によるものです。より良い検索体験のため、scroll クエリの代わりに `search_after` クエリの利用を推奨します。
- テキストクエリのストレージ使用量とインデックス作成・検索のレイテンシを改善する `match_only_text` フィールドの実装を進めています ([#11039](https://github.com/opensearch-project/OpenSearch/pull/11039) を参照)。

### 時系列

範囲データや時系列データに対する集計については、OpenSearch Benchmark の `nyc_taxis` と `http_logs` のワークロードを使い、よく使われるさまざまなユースケースをベンチマークしました。主な結果は以下のとおりです。

- 集計のユースケースでよく使われる範囲クエリは、約 50〜75% 改善しました。Lucene (Elasticsearch 7.10.2 の v8.8 から OpenSearch 2.11 の v9.7) や JDK (Elasticsearch 7.10.2 の JDK15 から OpenSearch 2.11 の JDK17) などのアップグレードによるものです。
- 時間単位の集計と multi-term 集計も 5〜35% 改善しました。前述の時系列関連の改善によるものです。
- `date_histograms` と `date_histogram_agg` のクエリは、マルチノード環境で同等の性能か、5% から約 20% のわずかな性能低下を示しました。この問題には、プロジェクトの継続的な取り組みの中で対応を進めています ([#11083](https://github.com/opensearch-project/OpenSearch/pull/11083) を参照)。
- 日付ヒストグラム集計については、SIMD を使って日付を最も近い間隔 (年、四半期、月、週、日など) に切り捨てることで性能を改善する変更を予定しています ([#11194](https://github.com/opensearch-project/OpenSearch/pull/11194) を参照)。

### 検索

テキストクエリについては、OpenSearch Benchmark の `pmc` ワークロードを使い、よくあるさまざまなユースケースを再現しました。主な結果は以下のとおりです。

- テキスト検索のフレーズクエリと term クエリは、レイテンシが 25〜65% 短縮しました。
- スクロール関連のよく使われるクエリは、レイテンシが約 15% 短縮し、ユーザー体験全体が向上しました。

## バージョン 2.11 で利用できる、オプションの性能向上機能

前のセクションで紹介したコアエンジンの最適化は、デフォルトで有効です。これに加えて OpenSearch 2.11 には、ユーザーが必要に応じて有効にできる主要な性能向上機能がいくつかあります。これらの機能は以前のバージョンにはなかったため、各機能を個別に有効にして別途ベンチマークしました。結果は以下のとおりです。

- [**LogByteSize マージポリシー**](https://github.com/opensearch-project/OpenSearch/issues/9241): 昇順・降順のソートクエリで 40〜70% の改善が見られました。タイムスタンプでソートし、セグメント間でタイムスタンプの重なりが少ない時系列データで有利です。
- [**Zstandard 圧縮**](https://opensearch.org/docs/latest/im-plugin/index-codecs/#changing-an-index-codec): OpenSearch ユーザーは、新しい Zstandard 圧縮コーデックをデータに適用できるようになりました。デフォルトの圧縮とほぼ同じ CPU 使用率のまま、ディスク上のデータサイズを 30% 削減できます。
- [**Concurrent segment search**](https://opensearch.org/blog/concurrent_segment_search/): クエリフェーズで、シャードレベルの各リクエストが複数のセグメントを並行して検索できるようにしたところ、複数のクエリタイプでレイテンシが短縮しました。集計クエリでは 50〜70%、範囲クエリでは 65%、時間単位でデータを集計する集計クエリでは 50% 改善しました。

## 今後のロードマップ

OpenSearch Project は、検索、取り込み、ストレージの各操作でコアエンジンの性能を継続的に改善していきます。[GitHub 上の OpenSearch Project のロードマップ](https://github.com/orgs/opensearch-project/projects/153/views/1)は常に更新されており、本記事で皆さんに紹介できることをうれしく思います。このロードマップはコアエンジンの改善を特に重視しつつ、ベンチマークやクエリの可視化といった重要な分野も含んでいます。今後も短期・長期の改善計画をロードマップに継続的に反映していく予定です。私たちは性能を投資の最優先事項に据えており、OpenSearch ユーザーは OpenSearch 2.12 をはじめとする 2024 年の新しいリリースで、影響の大きい改善を順次利用できるようになります。

今後のリリースでも、特定のクエリタイプを対象にコアエンジンの改善を続けます。また、Protobuf の統合、クエリの書き換え、階層型キャッシュ (tiered caching)、SIMD や Rust による実装といった幅広い戦略的な取り組みにより、コアエンジンをさらに強化します。コアエンジンの改善に加えて、OpenSearch のツール群の改善にも取り組みます。現在取り組んでいる改善の 1 つが query insights 機能で、性能に影響を与えている上位 N 件のクエリを特定できます。さらに、コミュニティメンバーがベンチマークを使いやすくするための取り組みも進めています。投資分野とその他の改善の一覧を確認したり、フィードバックを送ったりするには、GitHub の OpenSearch [Performance Roadmap](https://github.com/orgs/opensearch-project/projects/153/views/1) を参照してください。

OpenSearch のこれまでの性能改善のまとめは以上です。以下の付録では、ベンチマークを再現したい読者向けに、ベンチマークの詳細を記載します。

---

## 付録: 実行内容と結果の詳細

ここからは、使用した性能ベンチマークの詳細、その実行方法、結果の全体を知りたい方に向けた内容です。ベンチマーク環境を構築してこれらの実行を再現したい OpenSearch ユーザー向けに、各結果にセットアップの詳細を添えています。このセクションでは、最新バージョンの OpenSearch 2.11 と、フォーク直前の状態である Elasticsearch 7.10.2 のコアエンジンの性能を比較します。中間地点として OpenSearch 2.3 の性能も測定しています。

### OpenSearch Benchmark とワークロード

[**OpenSearch Benchmark**](https://github.com/opensearch-project/opensearch-benchmark) は、OpenSearch Project のマクロベンチマークツールです。OpenSearch のユーザーと開発者は、このツールを使って OpenSearch クラスタの性能指標を生成・可視化できます。主な用途は次のとおりです。

- OpenSearch クラスタ全体の性能を監視する。
- クラスタを新しいバージョンにアップグレードする利点を評価し、判断する。
- インデックスのマッピングやクエリの変更など、ワークフローの変更がクラスタに与える影響を評価する。

[**OpenSearch Benchmark workloads**](https://github.com/opensearch-project/opensearch-benchmark-workloads) は、1 つ以上のベンチマークシナリオで構成されます。ワークロードには通常、1 つ以上のデータコーパスをインデックスに取り込む処理と、ベンチマークの一部として実行するクエリと操作の集合が含まれます。

性能評価には以下のワークロードを使いました。text/term クエリ、ソート、集計、ヒストグラム、範囲などを対象にしています。

- [HTTP logs ワークロード](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/http_logs#http-logs-workload): [1998 年のサッカーワールドカップの Web サーバーログ](http://ita.ee.lbl.gov/html/contrib/WorldCup.html)をもとにしたワークロードです。(Web) サーバーログでの性能評価に使い、OpenSearch のログ分析のユースケースに最も近い内容です。
- [NYC taxis ワークロード](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/nyc_taxis#nyc-taxis-workload): [2015 年のニューヨークのイエローキャブ](https://www.nyc.govs.ite/tlc/about/tlc-trip-record-data.page)の乗車データを含むワークロードです。高度に構造化されたデータでの性能評価に使います。時系列データの集計や日付ヒストグラムのユースケースに適しています。
- [PMC ワークロード](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/pmc#pmc-workload): [PubMed Central (PMC)](https://www.ncbi.nlm.nih.gov/pmc/tools/ftp/) から取得したデータを含むワークロードです。全文検索の性能評価に使い、OpenSearch の検索のユースケースに沿った内容です。

各評価のセットアップ固有の構成は、以降のセクションで結果とあわせて記載します。

## ベースラインの比較分析: Elasticsearch 7.10.2 vs. OpenSearch 2.3 vs. OpenSearch 2.11

Elasticsearch 7.10.2 (フォーク前)、OpenSearch 2.3 (中間リリース)、OpenSearch 2.11 (テスト時点の最新バージョン) の性能を比較しました。この分析では、異なるユースケースの性能を評価するために 3 つのワークロード (`http-logs`、`nyc-taxis`、`pmc`) を使いました。目的は、Elasticsearch 7.10.2 からのフォーク以降のコアエンジンの性能を比較できる指標を示すことです。以降のセクションのベンチマーク結果は、[OpenSearch Benchmark](https://github.com/opensearch-project/opensearch-benchmark) による夜間実行で得た 7 日分のデータの平均値で、外れ値は意図的に除外しています。詳細結果の各表には改善率の列があります。この列は以前のリリースに対する OpenSearch 2.11 の改善を示し、正の値は改善、負の値は性能低下を表します。

### 詳細結果: Elasticsearch 7.10.2 vs. OpenSearch 2.3 vs. OpenSearch 2.11 (シングルシャードの性能)

**目的**: コーディネーションのレベルで入り込む変数を排除し、データノードのクエリ性能に絞って評価する。

**セットアップ**: データノード 1 台 (r5.xlarge、RAM 32 GB、ヒープ 16 GB)。インデックス設定は 1 シャード、レプリカ 0。

**`http_logs` ワークロードの結果**: 以下の表は、`http_logs` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| 200s-in-range | 13 | 5 | 5.33 | -7% | 59% |
| 400s-in-range | 2.73 | 2 | 2.53 | -26% | 7% |
| asc_sort_size | 4,262.2 | 4,471 | 4.6 | 100% | 100% |
| asc_sort_timestamp | 10.73 | 785 | 6.47 | 99% | 40% |
| asc_sort_with_after_timestamp | 4,576 | 5,368 | 34.47 | 99% | 99% |
| default | 2.91 | 3 | 3 | 0% | -3% |
| desc_sort_size | 3,800.4 | 3,994 | 9.53 | 100% | 100% |
| desc_sort_timestamp | 39.18 | 5,228 | 58.8 | 99% | -50% |
| desc_sort_with_after_timestamp | 5,824.27 | 6,925 | 87.8 | 99% | 98% |
| hourly_agg | 9,387.55 | 9,640 | 9,112.4 | 5% | 3% |
| multi_term_agg | N/A | 14,703 | 9,669.8 | 34% | N/A |
| range | 28.18 | 12 | 13.4 | -12% | 52% |
| scroll | 213.91 | 173 | 197.4 | -14% | 8% |
| term | 3.45 | 3 | 3.4 | -13% | 1% |

**`nyc_taxis` ワークロードの結果**: 以下の表は、`nyc_taxis` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| autohisto_agg | 559.13 | 596 | 554.6 | 7% | 1% |
| date_histogram_agg | 562.4 | 584 | 545.07 | 7% | 3% |
| default | 4.73 | 6 | 5.07 | 15% | -7% |
| distance_amount_agg | 13181 | 12796 | 15285 | -19% | -16% |
| range | 654.67 | 213 | 213.4 | 0% | 67% |

**`pmc` ワークロードの結果**: 以下の表は、`pmc` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| articles_monthly_agg_cached | 2 | 2 | 2.4 | -20% | -20% |
| articles_monthly_agg_uncached | 26.5 | 27 | 27.8 | -3% | -5% |
| default | 6.5 | 6 | 5.2 | 13% | 20% |
| phrase | 8.25 | 6 | 6.4 | -7% | 22% |
| scroll | 894.5 | 857 | 753.8 | 12% | 16% |
| term | 9 | 5 | 5.6 | -12% | 38% |

### 詳細結果: Elasticsearch 7.10.2 vs. OpenSearch 2.3 vs. OpenSearch 2.11 (マルチシャードの性能)

**目的**: コーディネーション層を加え、プライマリシャードを持つ複数ノードにまたがる並列検索の性能を評価する。

**セットアップ**: データノード 3 台 (r5.xlarge、RAM 32 GB、ヒープ 16 GB)。クラスタマネージャーノード 3 台 (c5.xlarge、RAM 8 GB、ヒープ 4 GB)。インデックス設定は 3 シャード、レプリカ 0。

**`http_logs` ワークロードの結果**: 以下の表は、`http_logs` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| 200s-in-range | 9.8 | 6 | 6.85 | -14% | 30% |
| 400s-in-range | 5.8 | 5 | 5.5 | -10% | 5% |
| asc_sort_size | 1,451.13 | 1,602 | 8.35 | 99% | 99% |
| asc_sort_timestamp | 10.4 | 291.5 | 10.58 | 96% | -2% |
| asc_sort_with_after_timestamp | 1,488.25 | 1,910.5 | 25.38 | 99% | 98% |
| default | 6 | 6 | 6.3 | -5% | -5% |
| desc_sort_size | 1,281.3 | 1,431 | 13.91 | 99% | 99% |
| desc_sort_timestamp | 34.4 | 1,878.5 | 91.9 | 95% | -167% |
| desc_sort_with_after_timestamp | 1,887.7 | 2,480 | 85.78 | 97% | 95% |
| hourly_agg | 2,566.9 | 3,115 | 2,937 | 6% | -14% |
| multi_term_agg | N/A | 5205 | 3603 | 31% | N/A |
| range | 18.1 | 9 | 8.95 | 1% | 51% |
| scroll | 340.1 | 267 | 323.85 | -21% | 5% |
| term | 5.8 | 6 | 6.45 | -8% | -11% |

**`nyc_taxis` ワークロードの結果**: 以下の表は、`nyc_taxis` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| autohisto_agg | 208.92 | 217 | 212.93 | 2% | -2% |
| date_histogram_agg | 198.77 | 218 | 209.4 | 4% | -5% |
| default | 8.46 | 7 | 9.67 | -38% | -14% |
| distance_amount_agg | 4,131 | 4,696 | 5,067.4 | -8% | -23% |
| range | 281.62 | 73 | 79.53 | -9% | 72% |

**`pmc` ワークロードの結果**: 以下の表は、`pmc` ワークロードでの Elasticsearch 7.10.2、OpenSearch 2.3、OpenSearch 2.11 のベンチマーク比較です。各バージョンの `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | ES 7.10.2 (p90 値) | OS 2.3.0 (p90 値) | OS 2.11.0 (p90 値) | OS 2.11.0 の改善率 (vs. OS 2.3.0) | OS 2.11.0 の改善率 (vs. ES 7.10.2) |
|---|---|---|---|---|---|
| articles_monthly_agg_cached | 3.55 | 3 | 3.71 | -24% | -5% |
| articles_monthly_agg_uncached | 12 | 12 | 12.43 | -4% | -4% |
| default | 9 | 6 | 6.79 | -13% | 25% |
| phrase | 8.18 | 7 | 7.14 | -2% | 13% |
| scroll | 755.18 | 593 | 642.79 | -8% | 15% |
| term | 9 | 7 | 7.14 | -2% | 21% |

## OpenSearch 2.11 の新機能による性能向上

以下のセクションでは、性能を向上させる OpenSearch 2.11 の機能を紹介します。

### LogByteSize マージポリシー

ログ分析の分野では、これまで Tiered マージポリシーがシャードのマージを効率よく行う基盤となってきました。OpenSearch 2.11 では LogByteSize マージポリシーを導入しました。この新しいポリシーは常に隣接するセグメント同士をマージするため、タイムスタンプでソートし、セグメント間でタイムスタンプの重なりが少ない時系列データで特に有利です。

この検証の主な結果は以下のとおりです。

- 昇順ソートのタイムスタンプクエリは 75% 以上改善しました。この改善は [#9241](https://github.com/opensearch-project/OpenSearch/issues/9241) の貢献によるものです。
- 降順ソートのタイムスタンプクエリは約 40% 改善し、Tiered マージポリシーを上回りました。
- *after* タイムスタンプ付きの昇順・降順ソートのユースケースでは性能が低下しました。これは、このマージポリシーを小規模なワークロードで使った場合の既知のケースです。
- multi-term 集計、`hourly_agg`、範囲、scroll クエリなど、ログ分析でよく使われるその他のユースケースは同等の性能で、新しいセグメントマージポリシーにより 5% 未満のわずかな改善が見られました。

#### 詳細結果: OS 2.11 の Tiered マージポリシー vs. OS 2.11 の LogByteSize マージポリシー

**セットアップ**: データノード 3 台 (r5.xlarge、RAM 32 GB、ヒープ 16 GB)。クラスタマネージャーノード 3 台 (c5.xlarge、RAM 8 GB、ヒープ 4 GB)。インデックス設定は 3 シャード、レプリカ 0、`max_segment_size`: 500 MB、`refresh_interval`: 1 s。

**`http_logs` ワークロードの結果**: 以下の表は、`http_logs` ワークロードでの OpenSearch 2.11 の Tiered マージポリシーと LogByteSize マージポリシーのベンチマーク比較です。各構成の `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | OS 2.11 Tiered (p90 値) | OS 2.11 LogByteSize (p90 値) | 改善率 (vs. Tiered マージポリシー) |
|---|---|---|---|
| 200s-in-range | 6 | 6 | 0% |
| 400s-in-range | 5 | 6 | -20% |
| asc_sort_size | 9 | 8 | 11% |
| asc_sort_timestamp | 34 | 8 | 76% |
| asc_sort_with_after_timestamp | 13 | 68 | -423% |
| default | 7 | 6 | 14% |
| desc_sort_size | 11 | 10 | 9% |
| desc_sort_timestamp | 29 | 17 | 41% |
| desc_sort_with_after_timestamp | 35 | 130 | -271% |
| hourly_agg | 2816 | 2809 | 0% |
| multi_term_agg | 2739 | 2800 | -2% |
| range | 7 | 8 | -14% |
| scroll | 349 | 344 | 1% |
| term | 7 | 6 | 14% |

### Zstandard コーデックによる圧縮

OpenSearch ユーザーは、新しい Zstandard 圧縮コーデックをデータに適用できるようになりました。インデックス作成時に `index.codec` 設定で `zstd` または `zstd_no_dict` を指定するか、[既存インデックスのコーデックを変更](https://opensearch.org/docs/latest/im-plugin/index-codecs/#changing-an-index-codec)できます。既存の `zlib` と `lz4` のコーデックも引き続きサポートし、デフォルトは `lz4` です。

以降のセクションのベンチマーク結果は、OpenSearch Benchmark による夜間実行で得た 5 日分のデータの平均値です。

#### 主な結果

主な結果は以下のとおりです。

- 新しい `zstd` コーデックにより、取り込みスループットが 5〜8% 向上しました。この向上は、コーデック関連のプルリクエスト ([#7908](https://github.com/opensearch-project/OpenSearch/pull/7908)、[#7805](https://github.com/opensearch-project/OpenSearch/issues/7805)、[#7555](https://github.com/opensearch-project/OpenSearch/issues/7555)) によるものです。
- ディスク上のデータサイズは、デフォルトの `lz4` コーデックと比べて約 30% 減少しました。CPU 使用率はデフォルトの圧縮とほぼ同じです。
- 検索の p90 レイテンシはほとんど変わらず、一部の項目で 2% 未満のわずかな差があっただけでした。

#### 詳細結果: OpenSearch 2.11 のデフォルト (`lz4`) 圧縮 vs. OpenSearch 2.11 の `zstd` 圧縮 (マルチシャード)

**セットアップ**: データノード 3 台 (r5.xlarge、RAM 32 GB、ヒープ 16 GB)。クラスタマネージャーノード 3 台 (c5.xlarge、RAM 8 GB、ヒープ 4 GB)。インデックス設定は 3 シャード、レプリカ 0。

**インデックス作成スループットの結果 (docs/sec)**: 以下の表は、`http_logs` と `nyc_taxis` のワークロードでの、OpenSearch 2.11 のデフォルトコーデックと `zstd` コーデックのインデックス作成スループットの比較です。`zstd` を使ったときの改善率もあわせて示します。

| ワークロード | OS 2.11 デフォルトコーデック (平均値) | OS 2.11 zstd コーデック (平均値) | 改善率 (vs. デフォルトコーデック) |
|---|---|---|---|
| http_logs | 209,959.75 | 220,948 | 5% |
| nyc_taxis | 118,123.5 | 127,131 | 8% |

**`nyc_taxis` 検索ワークロードの結果**: 以下の表は、`nyc_taxis` ワークロードでの OpenSearch 2.11 のデフォルトコーデックと `zstd` コーデックのベンチマーク比較です。改善率もあわせて示します。

| 操作 | OS 2.11 デフォルトコーデック (p90 値) | OS 2.11 zstd コーデック (p90 値) | 改善率 (vs. デフォルトコーデック) |
|---|---|---|---|
| autohisto_agg | 216.75 | 208 | 4% |
| date_histogram_agg | 211.25 | 205.5 | 3% |
| default | 8 | 7.5 | 6% |
| distance_amount_agg | 5,012 | 4,980 | 1% |
| range | 74.5 | 77.5 | -4% |

#### 詳細結果: `zstd` 圧縮でのディスク上のインデックスデータサイズ (バイト、シングルシャード)

**セットアップ**: OpenSearch 2.11.0、シングルノード (r5.xlarge、RAM 32 GB、ヒープ 16 GB)。インデックス設定は 1 シャード、レプリカ 0。

**ディスク上のデータサイズの結果 (バイト)**: 以下の表は、`http_logs` と `pmc` のワークロードでの、OpenSearch 2.11 のデフォルトコーデックと `zstd` コーデックのディスク上のデータサイズの比較です。改善率もあわせて示します。

| ワークロード | デフォルトの圧縮 (バイト) | ZSTD (バイト) | ZSTD_NO_DICT (バイト) | ZSTD の改善率 (vs. デフォルトコーデック) | ZSTD_NO_DICT の改善率 (vs. デフォルトコーデック) |
|---|---|---|---|---|---|
| http_logs | 20,056,770,878.5 | 15,800,734,037 | 16,203,187,551 | 21% | 19% |
| pmc | 20,701,211,614.5 | 15,608,881,718.5 | 15,822,040,185 | 25% | 24% |

### Concurrent search による改善 (*2.11 では実験的機能*)

OpenSearch 2.11 で実験的機能としてリリースした concurrent segment search により、実行速度を上げられるようになりました。デフォルトでは、OpenSearch は検索リクエストのクエリフェーズで、各シャードのすべてのデータセグメントを順番に処理します。concurrent search を使うと、シャードレベルの各リクエストが、クエリフェーズで複数のセグメントを並行して検索できます。各シャードはセグメントを[複数のスライス](https://opensearch.org/blog/concurrent_segment_search/)に分割します。各スライスは、別々のスレッドで並列に実行される作業単位です。そのため、シャードレベルのリクエストの最大並列度はスライス数で決まります。すべてのスライスの処理が終わると、OpenSearch はスライスの結果に reduce 処理を実行し、それらをマージしてシャードレベルのリクエストの最終結果を生成します。

以下のベンチマーク結果は、concurrent search による改善を示します。OpenSearch Benchmark による 4 日以上の夜間実行で得たデータの平均値です。

#### 主な結果

主な結果は以下のとおりです。

- `nyc_taxis` ワークロードなどの集計クエリでは、デフォルト構成と比べて 50〜70% 性能が向上しました。
- ログ分析のユースケースの範囲クエリでは、約 65% 改善しました。
- `http_logs` ワークロードのような、時間単位でデータを集計する集計クエリでは、最大 50% 性能が向上しました。
- auto histogram や date histogram のクエリはレイテンシが同等で、目立った改善も低下もありませんでした。
- `multi_term_agg`、`asc_sort_size`、`dec_sort_size`、`scroll` の各クエリでは性能が低下しました。concurrent search のコントリビューターは、この問題を詳しく調べ、次期 OpenSearch 2.12 の GA リリースに向けて対応を進めています。

#### 詳細結果: OpenSearch 2.11 の concurrent search 有効 vs. 無効

**セットアップ**: OpenSearch 2.11.0、シングルノード (r5.2xlarge、RAM 64 GB、ヒープ 32 GB)。インデックス設定は 1 シャード、レプリカ 0。

**`nyc_taxis` ワークロードの結果**: 以下の表は、`nyc_taxis` ワークロードでの OpenSearch 2.11 の concurrent search 無効時と有効時 (0 スライスと 4 スライス) のベンチマーク比較です。各構成の `took` 時間のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | CS 無効 (p90 値) | CS 有効、0 スライス (p90 値) | CS 有効、4 スライス (p90 値) | 改善率 (0 スライス) | 改善率 (4 スライス) |
|---|---|---|---|---|---|
| autohisto_agg | 575 | 295 | 287 | 49% | 50% |
| date_histogram_agg | 563 | 292 | 288 | 48% | 49% |
| default | 6 | 6 | 5 | 0% | 17% |
| distance_amount_agg | 15,043 | 4,691 | 4744 | 69% | 68% |
| range | 201 | 73 | 77 | 64% | 62% |

**`http_logs` ワークロードの結果**: 以下の表は、`http_logs` ワークロードでの OpenSearch 2.11 の concurrent search 無効時と有効時 (0 スライスと 4 スライス) のベンチマーク比較です。各構成のレイテンシの 90 パーセンタイル (p90) と、観測された改善率を示します。

| 操作 | CS 無効 (p90 値) | CS 有効、0 スライス (p90 値) | CS 有効、4 スライス (p90 値) | 改善率 (0 スライス) | 改善率 (4 スライス) |
|---|---|---|---|---|---|
| 200s-in-range | 6 | 4 | 4 | 33% | 33% |
| 400s-in-range | 2 | 2 | 2 | 0% | 0% |
| asc-sort-timestamp-after-force-merge-1-seg | 20 | 20 | 22 | 0% | -10% |
| asc-sort-with-after-timestamp-after-force-merge-1-seg | 85 | 86 | 86 | -1% | -1% |
| asc_sort_size | 3 | 5 | 5 | -67% | -67% |
| asc_sort_timestamp | 4 | 4 | 4 | 0% | 0% |
| asc_sort_with_after_timestamp | 34 | 33 | 34 | 3% | 0% |
| default | 4 | 4 | 3 | 0% | 25% |
| desc-sort-timestamp-after-force-merge-1-seg | 64 | 62 | 67 | 3% | -5% |
| desc-sort-with-after-timestamp-after-force-merge-1-seg | 67 | 66 | 68 | 1% | -1% |
| desc_sort_size | 6 | 91 | 9 | -1417% | -50% |
| desc_sort_timestamp | 26 | 34 | 28 | -31% | -8% |
| desc_sort_with_after_timestamp | 63 | 61 | 63 | 3% | 0% |
| hourly_agg | 8180 | 3832 | 4034 | 53% | 51% |
| multi_term_agg | 9818 | 40015 | 54107 | -308% | -451% |
| range | 15 | 12 | 13 | 20% | 13% |
| scroll | 179 | 375 | 212 | -109% | -18% |
| term | 3 | 3 | 3 | 0% | 0% |

---

*技術ロードマップに貢献してくださった OpenSearch のコア開発者の皆さんに感謝します。本記事の執筆にあたり、Michael Froh、Andriy Redko、Jonah Kowall、Amitai Stern、Jon Handler、Prabhakar Sithanandam、Mike McCandless、Anandhi Bumstead、Eli Fisher、Carl Meadows、Mukul Karnik の各氏から多くの提案をいただきました。また、編集を担当した Fanit Kolchina 氏と Nathan Bower 氏、図版を作成した Carlos Canas 氏に感謝します。*
