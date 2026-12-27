---
title: "[翻訳] Vega の可視化で OpenSearch Dashboards を使いやすくする"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "vega", "visualization", "observability"]
publication_name: "opensearch"
published: true
published_at: 2024-05-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/improving-dashboards-usability-with-vega/

## はじめに

ダッシュボードの画面が使いにくいと、ユーザーは操作のたびにつまずき、不満を募らせます。ソフトウェアの使いやすさを高めるには、ユーザー体験に焦点を絞って取り組む必要があります。さらに、出来の悪い画面はカスタマイズの自由度も狭めます。カスタマイズ性は、コードを書いて作り込むユーザーが特に重視する要件です。それでも、こうした障壁を回避してユーザーに使いやすいダッシュボードを提供する方法はあります。特に恩恵を受けるのは、コードをあまり書かないもののデータを読み解く力が高く、データの理解を画面の使い勝手に頼っているユーザーです。

その一例が [Vega](https://github.com/opensearch-project/opensearch-catalog/blob/main/visualizations/DashboardLinkingNavigation.md) です。Vega は独自の可視化を作成するための表現力の高い言語で、OpenSearch Dashboards に組み込まれています。これを使うと、標準の可視化では表現できない複雑なチャートやグラフを、細部までカスタマイズして作成できます。見た目や表現を細かく制御できるので、ダッシュボードの見栄えも良くなります。この柔軟性は、複雑なデータセットを可視化するときや、標準より凝った表示形式が必要なときに特に役立ちます。データの面白いところは、さまざまな方法で理解できることです。ユーザーは感覚に頼らず、概念としてデータを把握することもできます。

一方で、ユーザーは人間の基本的な感覚を通してデータを理解することもできます。たとえば、リンゴが 2 つあるのを見る (視覚)、酸っぱいオレンジや塩辛いプレッツェルを味わう (味覚)、A0 と C8 の音を聞き比べる (聴覚)、ペットや石に触れる (触覚)、靴やラベンダーの香りを嗅ぐ (嗅覚) といった具合です。人間はもともと知覚するようにできており、知覚を通して世界を理解しています。自分が知覚したものに自信があれば、自分が理解したと考えている内容にも自信が持てます。知っていることに自信があれば、他の人にも確信を持って伝えられます。その結果、より良い判断ができるようになります。さらに重要なのは、より明確に、確信を持って伝えられるようになることです。ダッシュボードの文脈では、データを深く理解していることが相手を説得する強い材料になります。ここまでに述べたことは、データの理解を助ける考え方です。たとえば 2 つの変数の相関係数が高ければ、その 2 つの変数の関係を確信を持って語れます。この関係は、点のばらつきが小さい散布図を見せるとよりうまく伝わります。視覚的に伝えると、情報を素早くたどれるようになります。

これは、認知科学で「流暢性 (fluency)」と呼ばれるものを生み出します。流暢性とは、情報の処理や思考のしやすさのことです。処理はどこかの時点で止まり、私たちは知覚したものを理解したと判断します。情報を数字 (平均値や中央値などの基本的な統計量) で受け取ると、棒グラフのように視覚的に示された場合よりも処理に時間がかかります。知覚による処理は、概念による理解とは違い、その場ですぐに理解することを助けます。データを解釈する人は、データを知覚的に理解できたときに処理しやすさを強く感じます。これが流暢性です。流暢性は 1 つの可視化の中だけで生じるものではありません。ユーザーは可視化の間を行き来するときにも、処理しやすさを感じられます。一貫したストーリーを伝えられない可視化が並んでいると、流暢性は損なわれます。よく構成され、論理的につながった可視化をダッシュボードに並べると、データを理解するときの処理しやすさと流暢性が高まります。最終的に、ダッシュボードのユーザーはより良い判断ができるようになります。

## OpenSearch Dashboards はどう役立つか

OpenSearch Dashboards は、ほぼリアルタイムでデータを検索、分析、可視化できる、スケーラブルで使いやすい画面を提供します。

- **スケーラビリティ**: 大規模なデータを、サーバーで構成されたクラスタ全体に分散して管理します。
- **リアルタイム処理**: 検索結果とデータ分析の結果をほぼ即座に返します。
- **柔軟性**: ログ、メトリクス、トレースなど、さまざまな形式とソースのデータを扱えます。
- **分析**: 高度な集約機能を使って、複雑なクエリや分析を実行します。
- **組み込みの可視化**: すぐに使える可視化とインテグレーションを備えています。これらはパフォーマンスと使いやすさを高め、オブザーバビリティのユースケースに合わせたソリューションを提供するように設計されています。

ここから分かるように、データの可視化と表現は、正確で情報量の多いものでなければなりません。

そこで、次の疑問が生まれます。データの視覚表現を効果的に組み立てるために、私たちはどのようなツールを提供しているのでしょうか。

現在、データを視覚的に表現する主な方法は、インデックスにクエリを発行して、その結果を表示することです。クエリは、フィルタと集約を組み合わせた検索で構成できます。多くの場合、複数のクエリ結果を 1 つのまとまった可視化にまとめたくなります。そこで役立つのが Vega です。

Vega はデータセットという考え方を使います。各データセットはそれぞれ別のクエリで作成されるので、描画の段階で複数のデータセットを組み合わせて加工し、1 つの結論として示せます。

Vega は本質的には汎用のデータ可視化ツールキットです。そこで私たちは、特定の分野のユースケースに合わせて、あらかじめ定義済みで設計方針の明確な可視化コンポーネントのカタログを作成しました。これらのユースケースはカタログにまとめられており、コミュニティは自分たちの仕様や要件に合わせて組み合わせたり拡張したりできます。

[カタログリポジトリ](https://github.com/opensearch-project/opensearch-catalog)には、こうした分野別の可視化が含まれており、以下のコンポーネントを簡単にインストールできます。

- [オブザーバビリティ分野の可視化](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability)
- [Service Map ウィジェット](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability/service-map)
  - ネットワークの静的な画像の代わりに、インシデントの深刻度を複数の観点から反映する動的なマップを作成できます。
  - ![service map](/images/improving-dashboards-usability-with-vega/e1dc6a262e00.png)
- [Service Metrics Graphs](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability/services-metrics-graphs)
  - ![Service Metrics Graphs](/images/improving-dashboards-usability-with-vega/350a35fe5245.png)
- [Trace Gantt ウィジェット](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability/traces-gantt-chart)
  - ![Trace Gantt Widget](/images/improving-dashboards-usability-with-vega/98888209ffa2.png)
- [Service Duration ウィジェット](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability/service-duration-heatmap)
  - ![Service Duration Widget](/images/improving-dashboards-usability-with-vega/7f10454685ee.png)
- [HTTP Network Graph ウィジェット](https://github.com/opensearch-project/opensearch-catalog/tree/main/visualizations/observability/http)
  - ![HTTP Network Graph Widget](/images/improving-dashboards-usability-with-vega/204c8ac6da8c.png)

---

## チュートリアルとデモの使い方

上記の各可視化には、使い方と構成の詳しい説明が付いており、以下の項目で構成されています。

- **Introduction**: その分野で可視化が置かれる文脈を説明します。
- **General info**: 可視化のユースケースに関する一般的な情報を示します。
- **Visualization structure**: 可視化の構成とその各部分を詳しく説明します。
- **Data model**: Vega 仕様のデータモデルを説明します。
- **Widget queries**: ウィジェットが使うクエリを詳しく説明します。
- **Screenshots**: ウィジェットのスクリーンショットや可視化を示します。
- **Prerequisite**: 前提となるインデックスとスキーマを定義します。
- **Try me**: サンプルデータ入りの、構築済みの Vega ステージング環境へのリンクです。

ここまで充実した説明を用意したのは、導入しやすくするためと、コミュニティが貢献しやすい雰囲気を作るためです。

---

### Vega で可視化間をリンクするチュートリアル

ダッシュボードの可視化を改善する取り組みの一環として、使い方のベストプラクティスと推奨事項を分かりやすく説明する短いチュートリアルを作成しました。

> 多くの場合、ユーザーにとってはアプリケーションの画面遷移を作り込むことが重要です。たとえば、ボタンを押したり可視化の要素を選択したりするだけで、ある視点から別の視点へスムーズに移動できるようにすることです。

OpenSearch Dashboards は標準ではこれに対応しておらず、実現するには工夫が必要です。次の[チュートリアル](https://github.com/opensearch-project/opensearch-catalog/blob/main/visualizations/DashboardLinkingNavigation.md)では、Vega のウィジェットを使ってこれを実現する方法を紹介します。

---

## まとめ

ここまで説明してきたように、私たちの目標は、ダッシュボードを構築する人の作業環境を簡素化、改善し、一般的なユースケースを簡単かつ包括的にサポートすることです。

コミュニティの皆さんには、カタログの開発に引き続き参加していただければと思います。目指しているのは、開発者や構築者が分野別のユースケースに向けて次世代のツール群を組み立てるときに、このカタログが主な入り口になることです。ご意見は [GitHub](https://github.com/opensearch-project/opensearch-catalog) または [OpenSearch フォーラム](https://forum.opensearch.org/)でお寄せください。

---

## デモ

以下は、すべての Vega ウィジェットとリンク機能を組み合わせて、オブザーバビリティのユースケースを構成した短い動画です。

- [デモ動画](https://opensearch.org/wp-content/uploads/2024/12/demo-showcase.mov)

ネットワークの静的な画像の代わりに、インシデントの深刻度を複数の観点から反映する動的なマップを作成できます。

- [Service Map のデモ動画](https://opensearch.org/wp-content/uploads/2024/12/service-map-demo.mov)
