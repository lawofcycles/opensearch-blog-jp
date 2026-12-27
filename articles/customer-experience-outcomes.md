---
title: "[翻訳] 対象を絞ったユーザー中心のプロダクトデザイン改善がもたらす顧客体験の成果"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ux", "survey"]
publication_name: "opensearch"
published: true
published_at: 2024-03-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/customer-experience-outcomes/

## ユーザー体験の課題

ソフトウェアの改善では、新しい機能を追加することが優先されがちです。プロダクトマネージャーや開発者はアジャイルな進め方を採ることが多く、技術的な機能を段階的に積み上げていきます。このときユーザー体験の一貫性をおろそかにすると、ユーザーが目的を達成するまでの流れが途切れ途切れになります。特にローコードユーザーへの影響は大きくなります。コードを書くユーザーは変化に合わせて使い方を変えられるかもしれませんが、ローコードユーザーは、ソフトウェアの更新が自分の目的の達成に役立たないときに苛立ちや不満を感じたと報告することが多くあります。

ユーザーはソフトウェアを操作するとき、エピソード記憶と意味記憶という 2 種類の記憶を使います。エピソード記憶は時間の流れに沿った記憶で、意味記憶は概念的な記憶です。人はオンライン環境をこの両方の形で捉えることができ、ソフトウェアを操作しながら 2 つを切り替えています。機能を少しずつ拡張していく際に、ワークフロー上でユーザーのタスクが論理的にどう積み重なっていくかを考慮しないナビゲーションを作ると、体験が損なわれます。そうしたプロダクトは設計の質が低いままとなり、ユーザーを指導し、トレーニングし、支援するためのカスタマーサポートが継続的に必要になります。

## ユーザー体験をどう測るか

[Customer Outcome Framework](https://productmanagementuniversity.com/launches-customer-outcome-framework/) は、顧客体験をトップダウンで捉えるフレームワークです。Customer Experience Outcome (CXO) は、[プロダクトが実行すべき重要なタスクと、それをどの程度うまく実行すべきかを定義します](https://lithespeed.com/drive-input-customer-experience-outcomes/#:~:text=What%20is%20a%20Customer%20Experience%20Outcome%20or,a%20plan%20for%20success:%20%E2%80%9CIf%20we%20do)。CXO の指標を一通りそろえる場合は、[品質とロイヤルティの指標](https://www.forrester.com/research/cx-index/) を含めることがあります。このほかの成果指標としては、[満足度と不満度のスコア](https://www.dynatrace.com/news/blog/user-experience-score-the-one-metric-to-rule-them-all/)、[UMUX 指標](https://testscience.org/measuring-usability/#UMUX)、[UMUX-Lite 指標](https://testscience.org/measuring-usability/#UMUX-LITE)、[SUS スコア](https://testscience.org/measuring-usability/#SUS) などがあります。

## OpenSearch の体験の成果

OpenSearch の CXO を測定するために、まず役割と専門領域にもとづいて [ユーザー層](https://opensearch.org/blog/q1-survey-results/) を定義しました。これを検証したうえで、各ユーザーの体験のうち要となる段階をユーザーフローとして切り出しました。アンケートの長さを抑えるため、要となる段階は意図的に 3〜6 個に絞っています。各段階について、ユーザーがその体験をどう受け止めたかを表す 4 つの指標で評価してもらいました。満足度、不満度、有用性、使いやすさを数値化するために UMUX の尺度を採用しています。各段階の評価のあとには、どうすれば改善できるかを自由に回答してもらいました。アンケートは 2 四半期 (2023 年第 3〜第 4 四半期) にわたって実施し、OpenSearch Dashboards のユーザーから合計 130 件の回答を得ました。

![](/images/customer-experience-outcomes/d61650c99e0d.png)

![](/images/customer-experience-outcomes/c8d465a4eeac.png)

![](/images/customer-experience-outcomes/b24938f75a3a.png)

![](/images/customer-experience-outcomes/b9764c42f21e.png)

![](/images/customer-experience-outcomes/e0a3bb105143.png)

![](/images/customer-experience-outcomes/57920cf4ce10.png)

![](/images/customer-experience-outcomes/a38ff32bd565.png)

## 調査結果と改善点

評価対象の体験のうち、全体で最も評価が高かったのは Security Analytics Producer の体験 (82.58%) でした。一方、Dashboards Consumer (68.98%) と Infra Admin (69.13%) の体験には改善の余地があることがわかりました。また、Infra User の体験のうちデプロイ (63.95%) と移行 (69.53%)、Dashboards Consumer の体験のうち根本原因分析 (65.28%) とアドホック分析 (67.83%) も改善できることがアンケート結果から示されました。

これらの結果は、すでに把握している体験の改善に役立てています。一方で、体験の流れが途切れている箇所について、特に検索とアナリティクスのユーザー層からのフィードバックを求めています。[2024 Search and Analytics Survey](https://www.research.net/r/JJGMP3R) からぜひフィードバックをお寄せください。このアンケートは Linux Foundation Research が実施しています。フィードバックのデータを以下の図に示します。

![](/images/customer-experience-outcomes/dd2b5c6bbe9f.png)

![](/images/customer-experience-outcomes/1017c540dd40.png)

![](/images/customer-experience-outcomes/86aadf2b4bce.png)

![](/images/customer-experience-outcomes/c80972d25604.png)

![](/images/customer-experience-outcomes/8da68fc9bce4.png)

![](/images/customer-experience-outcomes/78b912b295bf.png)

### 参考文献

- [https://lithespeed.com/drive-input-customer-experience-outcomes/](https://lithespeed.com/drive-input-customer-experience-outcomes/#:~:text=What%20is%20a%20Customer%20Experience%20Outcome%20or,a%20plan%20for%20success:%20%E2%80%9CIf%20we%20do)
- [https://productmanagementuniversity.com/launches-customer-outcome-framework/](https://productmanagementuniversity.com/launches-customer-outcome-framework/)
- [https://www.forrester.com/research/cx-index/](https://www.forrester.com/research/cx-index/)
- [https://testscience.org/measuring-usability/#UMUX](https://testscience.org/measuring-usability/#UMUX)
- [https://testscience.org/measuring-usability/#UMUX-LITE](https://testscience.org/measuring-usability/#UMUX-LITE)
- [https://testscience.org/measuring-usability/#SUS](https://testscience.org/measuring-usability/#SUS)
