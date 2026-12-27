---
title: "[翻訳] OpenSearch 2.7 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "segmentreplication", "searchablesnapshot", "observability", "securityanalytics"]
publication_name: "opensearch"
published: true
published_at: 2023-05-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/get-started-opensearch-2-7-0/

OpenSearch 2.7.0 が [ダウンロードできるようになりました](https://opensearch.org/downloads.html)。最新版の OpenSearch では、検索、分析、オブザーバビリティ、セキュリティのアプリケーション向けにさまざまな新機能が加わり、管理機能と使い勝手も大きく改善されました。本リリースでは、これまで実験的機能として提供されていた主要な機能のいくつかが一般提供 (GA) になりました。セグメントレプリケーションや searchable snapshot などを本番環境で使える日を、私たちと同じように皆さんも心待ちにしていたのではないでしょうか。新機能の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.7.0.md) を参照してください。OpenSearch の可視化ツールは [Playground](https://playground.opensearch.org/app/home#/) で試せます。

## searchable snapshot で大規模環境を効率化する

[searchable snapshot](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot) は OpenSearch 2.4.0 で実験的機能として導入されました。リモートリポジトリにスナップショットとして保存されたインデックスを、インデックス済みデータ全体を事前にクラスタのストレージへダウンロードすることなく、リアルタイムに検索できます。性能、安定性、管理面の改善 ([こちらで管理](https://github.com/orgs/opensearch-project/projects/55/views/1)) を経て本番環境で使えるようになりました。searchable snapshot を使うと、リモートストレージを活用しながら、作業時間とストレージ容量を節約できます。本リリースで、プロジェクトの [ストレージロードマップ](https://github.com/opensearch-project/OpenSearch/issues/3739) のフェーズ 2 が一般提供になりました。

## セグメントレプリケーションで性能を向上する

[セグメントレプリケーション](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/) が一般提供になり、データのレプリケーション方式をもう 1 つ選べるようになりました。取り込み量の多いワークロードでは性能が向上する可能性があります。セグメントレプリケーションは、Lucene のセグメントファイルをプライマリシャードからレプリカへコピーします。Lucene のセグメントは一度書き込んだら変更しない構造なので、コピーが必要なのは新しいセグメントファイルだけです。その結果、ネットワーク使用量と refresh にかかる時間は増えますが、インデックス作成のスループットが上がり、リソース使用量は下がります。セグメントレプリケーションとドキュメントレプリケーションのどちらかを選べるようになりました。ドキュメントレプリケーションでは、インデックスでドキュメントが追加、削除、更新されるたびに、プライマリシャードと各レプリカが同じインデックス作成処理を並行して実行します。セグメントレプリケーションは OpenSearch 2.3.0 で実験的機能としてリリースされ、一般提供に向けて多くのコントリビューションを受けました。その経過は [こちらのプロジェクト](https://github.com/orgs/opensearch-project/projects/99) で管理されています。

## 複数のデータソースのデータを可視化・探索する

OpenSearch Dashboards の [複数データソース](https://opensearch.org/docs/latest/dashboards/discover/multi-data-sources/) 対応も本番環境で使えるようになりました。複数の OpenSearch クラスタにまたがるデータソースを動的に管理し、それらのデータソースをもとにインデックスパターンを作成し、特定のデータソースに対してクエリを実行し、複数の可視化を 1 つのダッシュボードにまとめられます。この機能は OpenSearch 2.4.0 で実験的機能として公開されました。その後 2.7.0 に向けて、Dev Tools コンソールとの統合や使い勝手の改善などの機能が追加されています。経過は [こちらの Issue](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/3577) で管理されています。

## flat object でオーバーヘッドを減らす

複雑な JSON オブジェクトには、多数のサブフィールドが含まれることがよくあります。インデックスが大きくなると、各フィールドをマッピングするためのオーバーヘッドがストレージとメモリを過剰に消費し、クラスタの性能と耐障害性に影響する「マッピング爆発」を引き起こすおそれがあります。新しい [flat object](https://opensearch.org/docs/latest/field-types/flat-object) フィールド型を使うと、すべてのフィールドを個別にインデックス化せずに、複雑な JSON オブジェクトをインデックスに保存できます。flat object を定義すると、オブジェクトとその中のすべてのオブジェクトを保存できます。サブフィールドを個別にインデックス化する必要はなく、DSL と SQL ではドット記法を使ってサブフィールドに keyword としてアクセスできます。これにより、データに合わせてインデックスマッピングを調整し、リソースをより適切に管理・活用できます。

## OpenSearch Dashboards でオブザーバビリティ機能を使う

2.7.0 でも、オブザーバビリティ機能を OpenSearch Dashboards の中核機能として統合する取り組みが続いています。メインメニューからオブザーバビリティ機能に簡単にアクセスでき、Dashboards の中でオブザーバビリティのダッシュボードを作成・選択でき、イベント分析の可視化 (PPL) を OpenSearch Dashboards の新規または既存のダッシュボードに追加できます。OpenSearch Dashboards で新しいダッシュボードを作成すると、オブザーバビリティのダッシュボードが選択肢として表示されます。よく使うイベント分析の PPL 可視化を既存のダッシュボードに追加することもできます。この機能の詳細は [ドキュメント](https://opensearch.org/docs/latest/observing-your-data/event-analytics/) を参照してください。

## 図形ベースのフィルターで地理空間データをクエリする

本リリースでは OpenSearch Dashboards の地理空間ツールがさらに強化され、地理空間フィールド型を対象に [地理空間データをフィルタリング](https://opensearch.org/docs/latest/dashboards/visualize/maps/) できるようになりました。以前のバージョンでは、ドキュメントレイヤーで地理空間以外のフィールド型によるフィルタリングしかできませんでした。本リリースからは、地図上の選択範囲に矩形や多角形を描いてデータをフィルタリングできます。このフィルターは地理空間データに適用され、空間的な関係を判定します。この機能を使うと、地理座標 (geo_point) または地理形状 (geo_shape) がクエリのジオメトリと交差する、ジオメトリを含む、ジオメトリの内側にある、またはジオメトリの内側にないドキュメントを返せます。

![](https://opensearch.org/wp-content/uploads/2024/12/shape-filters-2-5x.gif)

## OpenSearch の地図を各地域の言語で表示する

2.7.0 では、OpenSearch インスタンスに設定された言語で、ラベルや内容を表示した地図が自動的に描画されるようになりました。以前のバージョンでは、地図は提供元ライブラリの言語で描画されていました。本リリースからは、サポートされている言語の中から好きな言語で地図を表示できます。リリース時点では、表示言語は OpenSearch Dashboards の YAML 設定ファイルで指定します。今後のリリースでは、ドロップダウンメニューから言語を選べるようになる予定です。

## コンポーネントテンプレートで管理を簡素化する

OpenSearch 2.7.0 では、OpenSearch Dashboards のインデックス管理 UI に [コンポーネントテンプレート](https://opensearch.org/docs/latest/dashboards/im-dashboards/component-templates/) を直接追加し、複数のインデックステンプレートの管理を簡素化しました。これまで、複数のインデックステンプレートを管理する場合は設定が重複しやすく、その分 cluster state が大きくなるという問題がありました。また、複数のテンプレートを変更するには、テンプレートごとに手作業で更新する必要がありました。コンポーネントテンプレートは 2.5.0 で導入されたインデックス管理 UI をさらに強化するもので、共通の設定、マッピング、エイリアスを再利用可能な部品として切り出すことで、これらの問題を解消します。

![](/images/get-started-opensearch-2-7-0/8b188f897580.gif)

## OpenSearch Dashboards でテナントを動的に設定する

[動的なテナント管理](https://opensearch.org/docs/latest/security/multi-tenancy/dynamic-config/) も、OpenSearch の管理者の作業時間を減らすアップデートです。OpenSearch Dashboards では、インデックスパターン、可視化、ダッシュボードなどのオブジェクトを保存・共有する場所としてテナントを使います。管理者は、どのユーザーがテナントにアクセスできるか、どのレベルのアクセスを与えるかを制御できます。以前のバージョンでは、テナントの作成とマッピングは Dashboards で行えましたが、テナントの設定は YAML ファイルで行っていました。そのため、ノード間で設定を揃えるには各データノードで変更する必要があり、変更を反映するには Dashboards の再起動が必要でした。本リリースからは、管理者が Dashboards 上でテナント機能の確認、設定、有効化・無効化を行えるようになり、再起動せずに変更を反映できます。

## 負荷の集中しているシャードを特定して性能を維持する

本リリースでは、OpenSearch の [Performance Analyzer](https://opensearch.org/docs/latest/monitoring-your-cluster/pa/index/) プラグインのツール群に [ホットシャードの特定](https://opensearch.org/docs/latest/monitoring-your-cluster/pa/rca/shard-hotspot) 機能が加わりました。ホットシャードとは、インデックス内の他のシャードよりも、コンピューティング、メモリ、ネットワークのいずれかのリソースを多く消費しているシャードです。放置すると、インデックス全体でクエリのスループットが下がり、レイテンシーが増え、クラスタの可用性に影響するおそれがあります。Performance Analyzer の根本原因分析エージェントを使ってクラスタ内のホットシャードを特定できるようになりました。特定したホットシャードに対処することで、クラスタの性能を改善できます。

## 組み込みの相関分析ツールでセキュリティイベントを分析する

セキュリティイベントを構成するログデータは、複数のインデックスやデータストリームにまたがることがあります。関連するイベント同士の関係を可視化できれば、セキュリティアナリストにとって有益な手がかりになります。本リリースに実験的機能として含まれる [相関エンジン](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/correlation-config) を使うと、セキュリティイベントデータに相関ルールを定義できます。これにより、DNS、Netflow、Active Directory などの異なるログソースをまたいで、精度の高い検出結果 (finding) を得られます。相関エンジンが作るナレッジグラフを使って、複数のインデックスやデータストリームにまたがる関連イベントのデータを特定、保存、呼び出しできます。監視対象インフラストラクチャ内の異なるシステムをまたいだパターンの発見や関係の調査に役立ちます。なお、実験的機能は本番環境以外でのみ使用することを推奨します。

## ML モデルの可用性を高める

本リリースでは実験的機能の機械学習 (ML) フレームワークが更新され、ML モデルの [自動再ロードの仕組み](https://opensearch.org/docs/latest/ml-commons-plugin/cluster-settings/#Enable-auto-redeploy) が新たに加わりました。シャットダウン後にクラスタが再起動したときや、ノードがクラスタに再参加したときに、デプロイ済みのモデルを自動で再ロードするよう検索クラスタを設定できます。これにより復旧時間を最小限に抑え、ML モデルをより早く本番環境に戻せます。

## OpenSearch 2.7.0 を試す

最新版の [OpenSearch はダウンロードできます](https://opensearch.org/downloads.html)。これらの機能をはじめとする多くの機能の詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.7.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.7.0.md/)、[ドキュメント](https://opensearch.org/docs/2.7/) を参照してください。ダウンロードする前にツールを試すなら [OpenSearch Playground](https://playground.opensearch.org/app/home) を使ってください。OpenSearch 2.7.0 の新機能をさらに詳しく紹介するブログ記事も今後公開する予定です。
