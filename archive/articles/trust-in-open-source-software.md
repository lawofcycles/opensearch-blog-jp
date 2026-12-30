---
title: "[翻訳] オープンソースソフトウェアへの信頼"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "oss", "community", "survey"]
publication_name: "opensearch"
published: true
published_at: 2024-01-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/trust-in-open-source-software/

オープンソースプロジェクトがコミュニティからの信頼を高める方法はいくつもあります。[Linux Foundation が推奨する戦略](https://www.linuxfoundation.org/blog/12-ways-to-improve-the-effectiveness-and-impact-of-enterprise-open-source-development)には、次のようなものがあります。影響力のある仲間やメンターを見つけること、オープンで協調的な環境で開発を進めること、オープンソース開発を支える柔軟な IT インフラを採用すること、オープンソースの環境に合わせて設計された指標を追跡すること、コードのコントリビューションに対しては状況に合わせた軽量な進め方を取ること、情報を共有すること、プロダクトやサービスに貢献して時代に取り残されないようにすること、そしてメンテナーを支援することです。ほかにも、技術的負債を減らすこと、社内の人材を育てること、メンタリングプログラムを用意すること、技術的な議論に参加して存在感を高めることも重要です。私たちは 2023 年第 4 四半期に、OpenSearch Project への信頼を測定しました。本記事では、その結果の一部を紹介するとともに、コミュニティに実際に関わり、直接顔を合わせることがコミュニティの信頼を高めるうえでどう役立つかを詳しく説明します。

## 透明性

透明性はオープンソースプロジェクトを支える柱の 1 つですが、それでも信頼については疑問の声がよく上がります。[オープンソースのコードに批判的な人たちは、コントリビューターが自分の変更を十分に厳しく見直しているのかを問題にしています。見直しが足りなければ、悪意のある (bad faith) コミットが紛れ込むおそれがあるからです](https://fleker.medium.com/dont-trust-open-source-software-it-s-inherently-insecure-f2d87cdb76d4)。また、責任の所在があいまいになりやすいこと、開発者がハッカーに狙われやすいことなどのリスクを挙げて、オープンソースの仕組みがセキュリティを考慮して設計されているのかを疑問視する声もあります。ソースコードは誰でも変更・配布できるので、開発者がプロジェクトを信頼できるかどうかが重要になります。[個人の開発者も企業も、ゼロからコードを開発するより使う方が簡単だという理由で、オープンソースソフトウェアを信頼しています](https://www.makeuseof.com/reasons-trust-open-source-software/)。

## アンケートの結果

Linux Foundation は、[セキュリティ意識](https://openssf.org/blog/2023/05/17/we-want-to-hear-from-you-take-the-openssf-software-security-awareness-survey/)やオープンソースプログラムの[成功度](https://www.linuxfoundation.org/resources/open-source-guides/measuring-your-open-source-program-success)を測定する方法を提案しています。とはいえ、組織への信頼を測る方法はほかにもあります。[組織への信頼の根幹にあるもの](https://quip-amazon.com/dXW4AMSGm2A8/2023-November-Ubuntu-Summit#temp:C:INI3011cd950fe84e75acd602795)は、個人と組織の関係の質です。信頼は本質的に多層的な構成概念で、文化に根ざし、時間とともに変化し、複数の側面を持ち、組織のコミュニケーションの結果として生まれます。また、信頼は組織の財務にも測定可能な影響を与えます。

私たちは 2023 年第 2 四半期と第 3 四半期に [OpenSearch.org](https://opensearch.org/) でアンケートを実施し、パートナー向けの連絡やコミュニティミーティングを通じて告知しました。回答したコミュニティメンバーは 36 名です。回答者の 91.7% は OpenSearch をセルフサービスで利用しており、66.7% は自身の役割をインフラ担当と回答し、63.9% はログ分析のユースケースで OpenSearch を使っていました。回答者の OpenSearch に対する評価は比較的好意的で、NPS (Net Promoter Score) は 64 でした (第 1 四半期は 57.8)。回答者の所属組織はさまざまで、22% は従業員数 10,000 人を超える大規模組織に所属していました。

![](/images/trust-in-open-source-software/ca92fb4bb801.png)

![](/images/trust-in-open-source-software/fa37f30fec3f.png)

![](/images/trust-in-open-source-software/993ed80af038.png)

![](/images/trust-in-open-source-software/f8dc2cfb3ef4.png)

私たちが最も知りたかったのは、OpenSearch への信頼の度合いです。信頼に関するスコアは、回答者の平均で 10 点中 7.4 点でした。信頼の測定には KDPaine & Partners の尺度を採用しました。この尺度は 6 つの側面で構成されています。具体的には、信頼性 (dependability) の認識 (4 項目、7.8、α = .89)、相互コントロール (control mutuality) の認識 (3 項目、7.4、α = .96)、コミットメントの認識 (5 項目、7.5、α = .94)、満足度 (5 項目、7.1、α = .95)、共同的関係 (communal relationship) の質 (2 項目、7.5、α = .77)、そして重要な項目として交換的関係 (exchange relationship) の質 (1 項目、7.5) です。コミュニティがどう受け止めているかに応じて、オープンソースプロジェクトは[さまざまな方法で信頼を高められます](https://www.linuxfoundation.org/blog/12-ways-to-improve-the-effectiveness-and-impact-of-enterprise-open-source-development)。

![](/images/trust-in-open-source-software/3bcd872aba6b.png)

## OpenSearch Project のコミュニティづくりと信頼への取り組み

コミュニティの信頼を築く取り組みの 1 つとして、私たちは月 2 回の[コミュニティミーティング](https://forum.opensearch.org/tag/community-meeting)を開催しています。このミーティングには、プロジェクトに関心のある方を招き、自分が作っているものや OpenSearch の使い方を発表してもらっています。より多くのコミュニティメンバーがリアルタイムで参加できるように、開催時刻は太平洋時間の午前 8 時か午後 3 時にしています。ミーティングは録画され、[OpenSearch Project の YouTube チャンネル](https://www.youtube.com/c/OpenSearchProject)にも公開されます。また、開発チームは[トリアージミーティング](https://opensearch.org/events/)の公開開催も始めました。コミュニティメンバーから、GitHub 上の非同期のやり取りだけでなく、作業の優先順位を決めるメンテナーのチームと直接話す形でもっと関わりたいという声が寄せられたためです。これによって、コミュニティメンバーが特定の Issue に自ら手を挙げて取り組みやすくなりました。さらに、コミュニティが利用できる場として、[ブログの投稿窓口](https://github.com/opensearch-project/project-website/issues/new?assignees=&labels=new+blog%2C+untriaged&projects=&template=blog_post.md&title=)、プロジェクトの [ソーシャル](https://www.linkedin.com/company/opensearch-project/)[メディア](https://twitter.com/OpenSearchProj)のチャネル、[フォーラム](https://forum.opensearch.org/)、公開の [Slack](https://opensearch.org/slack.html) ワークスペースがあり、いずれも世界中での会話を後押ししています。私たちはカンファレンスでの講演も行っており、ユーザーグループの活動を引き続き支援し、毎年 [OpenSearchCon](https://opensearch.org/events/opensearchcon/) を開催しています。こうした取り組みによって、コミュニティは 1 年を通じてさまざまな形で、さまざまな場所に集まれます。

@[youtube](__7vf2AdPDM)

[プレゼンテーションのスライドはこちら](https://github.com/krisfreedain/files/blob/main/presentations/2023-11-05%20Ubuntu%20Summit%20Presentation.pdf)

### 参考文献

1. Paine, K. "[Guidelines for Measuring Trust in Organizations](https://www.claytonschools.net/cms/lib/MO01000419/Centricity/Domain/2/NSPRA2009/2003_MeasuringTrust.pdf)"
2. King, B. "[You Don't Trust Open-Source Software? 6 Reasons Why You Should](https://www.makeuseof.com/reasons-trust-open-source-software/)"
3. Felker, N. "[Don't Trust Open-source Software. it's Inherently Insecure](https://fleker.medium.com/dont-trust-open-source-software-it-s-inherently-insecure-f2d87cdb76d4)"
4. Linux Foundation. "[12 Ways to Improve the Effectiveness and Impact of Enterprise Open Source Development](https://www.linuxfoundation.org/blog/12-ways-to-improve-the-effectiveness-and-impact-of-enterprise-open-source-development)"
5. [The Amazon Effect on Open Source](https://thenewstack.io/the-amazon-effect-on-open-source/)
6. [The Open Source Strategy of Amazon Web Services](https://thenewstack.io/the-open-source-strategy-of-amazon-web-services/)
