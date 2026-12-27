---
title: "[翻訳] 1 つの OpenSearch Dashboards で複数クラスタを管理すると助かる 3 つのシナリオ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "visualization"]
publication_name: "opensearch"
published: true
published_at: 2024-05-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/top-3-scenarios-where-managing-multiple-clusters-with-one-opensearch-dashboards-is-a-life-saver/

OpenSearch のデータを可視化するツールである OpenSearch Dashboards には、複数データソース機能があります。この機能を使うと、複数の OpenSearch クラスタにあるデータを 1 つのダッシュボードにまとめて可視化できます。別々のデータソースを 1 つの画面に統合できるので、データ分析の作業が簡単になり、手間のかかるデータ集約処理も不要になって、作業効率が上がります。複数の OpenSearch クラスタに接続してデータを可視化できるようになることで、オブザーバビリティやガバナンス、データに基づく意思決定をこれまで以上に進められます。

複数データソース機能は OpenSearch 2.4 以降で利用できます。この機能は認証方式 (AWS Signature Version 4、Basic 認証)、Vega による可視化、データ管理機能 (保存済みオブジェクトのインポート) に対応しています。OpenSearch 2.14 では、9 つのダッシュボード機能 (インデックス管理、機械学習 [ML]、検索の関連性、異常検知、マップ、セキュリティ、通知、Query Workbench、トレース分析) と一部の可視化 (Time Series Visual Builder (TSVB) と Region Map) で、複数データソースを使えるようになりました。複数のクラスタがある環境で特定のクラスタを他より頻繁に使う場合は、デフォルトのクラスタを設定できるようになりました。設定したクラスタは Dashboards のすべての機能から参照されます。

本記事では、1 つの OpenSearch Dashboards インスタンスで複数データソースのデータを管理したくなる代表的な 3 つのシナリオを説明します。

## シナリオ 1: 分散したデータソースをまとめて分析する

データが複数のクラスタに分散している企業では、これまでユーザーは一時的な取り込みパイプラインを用意して、分析用の中央リポジトリにデータを集める必要がありました。複数データソースに対応したことで、OpenSearch Dashboards では 1 つのダッシュボードから複数のデータソースのデータを検索・可視化できるようになりました。この機能は Vega、TSVB、Region Map、インデックスパターンを使う可視化など、さまざまな可視化に対応しています。分散したデータを 1 か所で一貫した形で見渡せます。

以下の画像に、OpenSearch Dashboards が複数のデータソースのデータを 1 つのダッシュボードにまとめて表示する様子を示します。

データソースセレクターを使うと、別々のクラスタに対してクエリを実行して分析できます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/76915e0e5553.png)

![](/images/top-3-scenarios-where-managing-multiple-clusters/22112957b0b1.png)

以下の画像に、異なるデータソースのデータから作成した TSVB の可視化を示します。

![](/images/top-3-scenarios-where-managing-multiple-clusters/a67bb940bad5.png)

Vega 仕様の `url` フィールド内に新しい `data_source_name` フィールドを指定するだけで、名前で指定した 1 つ以上のデータソースのデータを使って Vega の可視化を作成できます。以下の画像に仕様の設定例を示します。

![](/images/top-3-scenarios-where-managing-multiple-clusters/0914b78755fe.png)

複数データソース機能では、インデックスパターン名にプレフィックスを付けられます。これにより、インデックスパターンを作成するときにどのパターンかを見分けやすくなります。

![](/images/top-3-scenarios-where-managing-multiple-clusters/ef968fcfe0a9.png)

また、上部のナビゲーションバーにあるアイコンをクリックすると、現在のマップレイヤーが参照しているデータソースが表示されます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/7ddf1fc34a5d.png)

## シナリオ 2: データ管理とガバナンスを一元化する

1 つのダッシュボードで複数のデータソースを分析するだけでなく、リモートクラスタの運用管理もできます。インデックス、セキュリティポリシー、通知、ML モデルを管理する際に、対象のデータソースを 1 つのダッシュボードから選べます。

OpenSearch Dashboards では、インデックスの作成・参照・更新・削除といったあらゆるインデックス操作や、インデックスマッピング、テンプレート、エイリアスの管理を、1 つのインスタンスから複数のデータソースに対して実行できます。

画面右上のナビゲーションバーでデータソースを切り替え、インデックスを選んで、実行したい操作を選択します。インデックス名を選択すると、そのインデックスの詳細情報が表示されます。データソースの一意な識別子 (UUID) であるデータソース ID は URL に含まれるので、特定のページをブックマークしたり、そのまま共有したりできます。

以下の画像に、Index State Management の右上にあるデータソースセレクターを示します。

![](/images/top-3-scenarios-where-managing-multiple-clusters/f3e6776c95bc.png)

![](/images/top-3-scenarios-where-managing-multiple-clusters/f099db2df503.png)

OpenSearch Dashboards は、複数のデータソースにまたがるセキュリティ管理にも対応しています。以下の画像のように、管理者は DATA SOURCES ドロップダウンメニューから対象のクラスタを選び、各クラスタのロールと内部ユーザーを一か所で管理できます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/551e42b36ca0.png)

以下の画像のように、通知チャネルも管理できます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/6476b817e12f.png)

以下の画像のように、リモートの ML モデルも管理できます。事前学習済みモデルは、Dev Tools コンソールから選択したクラスタにデプロイします。

![](/images/top-3-scenarios-where-managing-multiple-clusters/2ce8f80fe6da.png)

以下の画像の Dev Tools コンソールも複数データソース機能に対応しています。対象のデータソースを選択してコマンドを実行すれば、バックエンドのデータを 1 か所から直接検索できます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/8158970b6c85.png)

以下の画像のように、複数データソース機能を使うと、OpenSearch Dashboards の 1 つの画面から複数の OpenSearch クラスタの異常検知器 (anomaly detector) を作成・参照・変更できるので、管理の手間が減ります。

![](/images/top-3-scenarios-where-managing-multiple-clusters/1e68b08dafe4.png)

## シナリオ 3: クラスタ間で検索結果を比較する

検索トラフィックを複数の OpenSearch クラスタで処理している場合、複数データソース機能を使えば、`Compare search results` アプリケーションのデータソースセレクターで、1 つの OpenSearch Dashboards インスタンスからそれらのクラスタの検索結果を比較できます。

![](/images/top-3-scenarios-where-managing-multiple-clusters/6dc02d18d42f.png)

## まとめ

OpenSearch Dashboards の複数データソース機能は、データの分析と管理を大きく前進させる機能です。分散したデータソースへのアクセスを 1 つの画面にまとめることで、ユーザーはデータ全体を見渡した分析や運用の効率化ができ、根拠のある判断をより早く下せます。多くの組織が別々のシステムにまたがるデータの管理と分析に苦労しているなか、この機能によって OpenSearch Dashboards は、データのオブザーバビリティ、ガバナンス、探索を一元的に行うための有力な選択肢になります。複数のクラスタのデータを統合できることで、データ基盤全体で生産性、コラボレーション、データに基づく意思決定をこれまで以上に高められます。

取り上げてほしい別のシナリオがあれば、ぜひお知らせください。

OpenSearch Dashboards の複数データソース対応の開発に携わった Ramakrishna Chilaka、Prabhat Sharma、Derek Ho、Junqiu Lei、Jackie Han、Riya Saxena、Sumukh Hanumantha Swamy、Lin Wang、Ella Zhu、Emma Jin、Huy Nguyen、Zhongnan Su に感謝します。
