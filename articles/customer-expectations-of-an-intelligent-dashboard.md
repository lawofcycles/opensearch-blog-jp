---
title: "[翻訳] OpenSearch の調査: インテリジェントなダッシュボードアシスタントに対する顧客の期待"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ux", "ai", "dashboard"]
publication_name: "opensearch"
published: true
published_at: 2023-12-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/customer-expectations-of-an-intelligent-dashboard-assistant/

人工知能 (AI) への需要が高まるなか、ダッシュボードのユーザー体験の次の進化として、インテリジェントなアシスタントの開発が自然に求められています。ユーザー体験の質は、主にデザイン体験の成熟度で決まります。成熟度は 6 段階に分かれています。Nielsen の定義では、UX の成熟は「不在」「限定的」「萌芽」「構造化」「統合」の各段階を経て、最終的に最も望ましい「ユーザー主導」の段階に至ります (UX 成熟度は、プロダクトデザインにおけるプロセス、デザイン、リサーチ、リーダーシップの支援、UX の持続性を対象とします。詳しくは [The 6 Levels of UX Maturity](https://www.nngroup.com/articles/ux-maturity-model/) を参照してください)。

## 考慮すべき点

ユーザーがダッシュボードのデータを見る最終的な目的は、データを読み解いてビジネス上の意思決定に役立てることです。ダッシュボードを利用するユーザーが UX に何を求めるかは、可視化を設定する [ダッシュボード作成者](https://opensearch.org/blog/q1-survey-results/) (ダッシュボードを作る開発者やデータサイエンティスト) が重視する点とは異なることがよくあります。ダッシュボードの利用場面を考えるうえでは、ユーザーが可視化ツールを先回りして (予防的に) 使うのか、何かが起きてから対応のために使うのかという区別も役に立ちます。予防的な利用には、監視、コンプライアンスの確認、新しいプラットフォームの立ち上げがあります。事後対応としての利用には、アラートへの対応、不審なアクティビティの調査、データ侵害の発生時の対応があります。ただし、ログアナリストにとって最も差し迫った懸念は、データに対する内部脅威、ソーシャルエンジニアリング、セキュリティ監視で見つかる異常、ファイアウォールでの検知、脅威エンジニアリングです。こうした状況では、ユーザーにとって意味のある体験を提供するログ分析・セキュリティ分析のツールが求められます。

## 用語と期待

プロダクトマネージャーやデザイナーがダッシュボードを開発する際には、ユーザーの期待を考慮する必要があります。ユーザー固有のビジネス上の課題を解決するだけでなく、データを適切に可視化できるユーザー体験も提供しなければならないからです。ソフトウェアを開発するときは、口調、モード、カスタマイズ、パーソナライズをユーザーがどう受け止めるかを理解しておくことが重要です。そして AI アシスタントを開発するうえでは、何がユーザーの AI アシスタントへの信頼につながるのかを理解することが欠かせません。OpenSearch は、開発者 (ダッシュボード作成者) が構築するログ分析ソリューションの基盤として使われています。そこで、隔月開催のコミュニティミーティングを通じて開発者に参加を呼びかけ、ダッシュボード作成者でもある開発者 7 名とソリューションアーキテクト 2 名に協力してもらいました。[調査結果は、先日ヒューストンで開催された Graylog GO 2023 ユーザーカンファレンスで発表しました](https://graylog.registration.goldcast.io/events/7d8313a9-c8c1-4971-87ab-e3f59bcc6581?utm_campaign=Conference+Graylog+GO+2023&utm_source=Website&utm_medium=Large-eyebrow-banner#Registration)。

ダッシュボード作成者は、AI アシスタントとユーザーのやり取りを作り込むことにはあまり関心を示さず、AI の結果をユーザーに信頼してもらうことを重視していました。具体的な提案としては、代理指標 (proxy) の活用、精度の指標を示して信頼を高めること、結果の生成に使ったデータモデルを表示すること、よく表示される結果にユーザー評価を付けることが挙がりました。むしろ、作成者が強い関心を示したのは、AI アシスタントが自分たちの作業をどう手助けしてくれるかでした。

作成者が AI アシスタントに求めたのは、次のような手助けです。クエリを可視化に変換すること、最適なドキュメントへのリンクを示すこと、より良いダッシュボードを作るための提案をすること、可視化やダッシュボードの利用状況の監視について知見を示すこと、データの検索・構造化・可視化を支援することです。また、アラートや異常検知といった高度な分析の導入について AI アシスタントが提案してくれれば役に立つという意見もありました。一方、エンドユーザーとのやり取りや、その体験づくりにおける自分たちの役割について掘り下げて尋ねると、作成者は関与しない姿勢を見せました。ユーザーが AI アシスタントを信頼するかどうかについては強い懐疑を示しましたが、ユーザーの信頼を得る方法については全般的な意見も出してくれました。たとえば、視覚的な表現、精度と関連性に対する確信を高めること、ユーザーが自分で設定できるその他のカスタマイズなどです。

## AI と対話する

![](/images/customer-expectations-of-an-intelligent-dashboard/ae848f125c76.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/e55a608876aa.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/0b2c6a4f284a.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/0eddd99eb21f.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/b8969b2d067b.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/2b4db53031e8.png)

作成者へのインタビュー結果から、エンドユーザーが AI アシスタントに何を求めるのかを把握し、エンドユーザーにとって最適な体験をどう作るかを理解することが重要だとわかりました。そこで、ダッシュボードユーザー 385 名の回答を集約しました。回答者が使っていたツールは Kibana、Grafana、OpenSearch、Tableau、QuickSight です。まずログ分析ユーザーのフィードバックを分析しました。ログ分析ユーザーの 57.8% は Kibana のユーザーでした。主に使っているデータはログとトレースだという回答が最も多く、42.1% でした。AI アシスタントで何をしたいかを尋ねたところ、全員 (100%) がクエリの作成に AI アシスタントを使うと答え、57.8% が関連ドキュメントを探すのに使うと答えました。デザインと UX に関する知見は、より大きなサンプル全体から導き出しています。

## ユースケース

ダッシュボードで AI を使ったことがあるかを尋ねると、ほとんどのユーザー (97.9%) が使ったことがないと答えました。ダッシュボードユーザーの約 3 分の 1 (32.2%) は、メトリクスの監視にダッシュボードを使ったことがあると回答しています。約 4 分の 1 (23.4%) は、特定の質問に答えてもらうために AI アシスタントを使ったことがあると答えました。そのほかのユースケースとしては、ダッシュボードや可視化の作成に関する知見や推奨事項を得ること、ドリルダウンやフィルターの適用を手伝ってもらうこと、可視化・ダッシュボード・データを探すのを手伝ってもらうこと、調査結果を解釈してデータ内のパターンを見つけるのを手伝ってもらうことが挙がりました。

![](/images/customer-expectations-of-an-intelligent-dashboard/856f689d75cf.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/5c71884bf885.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/dcc8cd0c518a.png)

## 見た目に関する好み

ほとんどのユーザー (63.1%) は、AI アシスタントを常時表示しておくのではなく、必要なときだけ呼び出したいと考えていました。37.9% はアイコンやボタンを選択してアシスタントを呼び出したいと答え、82.5% は自然言語で AI アシスタントと会話したいと答えました。ダッシュボードユーザーは、関連ドキュメントを尋ねる用途 (73.7%) や、クエリを入力する用途 (70.9%) にも AI アシスタントを使いたいと考えていました。

![](/images/customer-expectations-of-an-intelligent-dashboard/ade9bf0ec297.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/ff9978d3d7b3.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/f63081fd7dea.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/b1dd86aff702.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/847a931f8508.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/84fd36b8cc09.png)

回答者のほとんどはダッシュボードで AI アシスタントを使ったことがありませんでしたが、83.6% は AI アシスタントが画面のどこに表示されるかについて明確なイメージを持っていました。42.8% は画面の右側に、58.4% は画面の左側に表示されると考えていました。インターフェースの優先度について尋ねると、半数以上 (62%) が AI アシスタントは補助的なインターフェースになると答えました。83.8% は AI アシスタントをチャットウィンドウの形で使いたいと考え、31.4% は質問を入力して回答を受け取れる検索バーの形を望んでいました。言葉づかいについては、テキストベースで、くだけた自然な語り口で AI アシスタントと会話することを期待していました。口調については、フォーマルな口調とインフォーマルな口調の両方を組み合わせる必要があるという回答で、この点はデザイン上さらに分析が必要です。

あらゆるタイプのユーザーに共通する重要なテーマは、技術への信頼でした。ユーザーは正確な結果を求めていました。さらに、AI アシスタントの口調や見た目などをパーソナライズしたいとも考えていました。AI アシスタントに名前を付ける、回答の長さや AI アシスタントの表示位置を変える、ダッシュボードの可視化やメトリクスを管理するといった形で自分で制御できることは利用者にとって重要で、AI アシスタントに当然備わっている機能として期待されているようです。何が信頼を強めるのかについては、さらなる調査が必要です。特にローコードユーザーについて、他のユーザーからの評価、結果の精度、結果の生成に使われたモデル、ビジネスやドメインの判断の根拠となる知見といった観点から調べる必要があります。

## サンプル情報

![](/images/customer-expectations-of-an-intelligent-dashboard/653f640b6949.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/3b80d18c7cb8.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/b3d59cbd774f.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/b38ef7dfe2ee.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/065965fb3bce.png)

![](/images/customer-expectations-of-an-intelligent-dashboard/10f9a5df562c.png)

本調査の結果は Graylog GO 2023 ユーザーカンファレンスで発表しました。

## 参考文献

- [Graylog GO 2023](https://graylog.registration.goldcast.io/events/7d8313a9-c8c1-4971-87ab-e3f59bcc6581?utm_campaign=Conference+Graylog+GO+2023&utm_source=Website&utm_medium=Large-eyebrow-banner#Registration)
- Nielsen Norman Group, "[The 6 Levels of UX Maturity](https://www.nngroup.com/articles/ux-maturity-model/)"
- Sundar, A. "[OpenSearch Dashboards: Community Insights](https://opensearch.org/blog/opensearch-dashboards-community-member-insights/)"
- Sundar, A. "[OpenSearch Project Q1 community survey results](https://opensearch.org/blog/q1-survey-results/)"
