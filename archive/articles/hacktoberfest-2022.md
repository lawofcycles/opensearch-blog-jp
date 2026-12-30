---
title: "[翻訳] Hacktoberfest 2022"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "hacktoberfest", "oss", "community"]
publication_name: "opensearch"
published: true
published_at: 2022-10-03
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/hacktoberfest-2022/

![](/images/hacktoberfest-2022/cda7eb995cfc.png)

Hacktoberfest の季節がやってきました。Hacktoberfest をご存じない方のために説明すると、毎年 10 月に開催される、オープンソースプロジェクトへのコントリビューションを促進するイベントです。オープンソースのメンテナーやコントリビューターの活動をたたえるとともに、新しい開発者がオープンソースプロジェクトに参加しやすくすることを目的としています。

詳しくは GitHub や [DigitalOcean の Hacktoberfest ページ](https://hacktoberfest.com/)を参照してください。オープンソースへの第一歩を踏み出す人向けに、なかなか魅力的な特典が用意されています。OpenSearch でもこれとは別に独自の特典を用意しています。詳細は後ほど紹介します。

## オープンソースプロジェクトへの「コントリビューション」とは

コントリビューションにはさまざまな形があります。プロジェクトを円滑に運営するには、オープンソースプロジェクトを使っている人が見つけたバグを報告してくれることが欠かせません。報告されたバグを修正するにも、コミュニティの協力が必要です。プロジェクトを使ってもらうためには、充実したドキュメントやハウツー記事、さらには動画も必要です。プロジェクトのフォーラムで質問に回答してくれる人も求めています。フォーラムには多くの質問が寄せられており、その答えをあなたが知っているかもしれません。

まとめると、オープンソースプロジェクトへのコントリビューションには次のような方法があります。

- コード
  - バグ修正
  - テスト
  - 機能追加
  - コード例
- コード以外
  - ドキュメント
  - 機能リクエスト
  - バグ報告
  - ブログ記事
  - チュートリアル
  - フォーラムでの回答

## 何にコントリビュートすればよいか

最初は小さなコントリビューションから始めることをおすすめします。OpenSearch には「good first issue」ラベルの付いた Issue の一覧があり、ここから始めるのがよいでしょう。以下のクエリで good first issue の一部を確認できます。

## [good first issue を探す](https://github.com/search?q=org%3Aopensearch-project+is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22)

取り組みたい Issue が見つかったら、そのリポジトリの `CONTRIBUTING.md` ファイルを確認してください。そのリポジトリにコントリビュートする手順が書かれています。また、特定の Issue に取り組む場合は、その Issue にコメントして、自分が作業中であることを他の人に知らせておくとよいでしょう。

一般的なコントリビューションの流れは、リポジトリをフォークし、変更を加え (コミット時は `git commit -s -m "<your commit message>"` のように `-s` を付けてコミットに署名するのを忘れないでください)、プルリクエスト (PR) を提出する、というものです。詳しい手順は [First Contribution Guide](https://github.com/firstcontributions/first-contributions) で解説されています。

途中で疑問があれば、Issue 上でメンテナーに @ メンションして質問できます。メンテナーはそのリポジトリの `MAINTAINERS.md` ファイルに記載されています。メンテナーの状況によっては返信に数日かかることもあるので、気長に待ってください。数日たっても返信がない場合は、別のメンテナーに連絡してもかまいません。

## 先ほど触れた特典について

お待たせしました。PR が Hacktoberfest の達成条件にカウントされるのに加えて、OpenSearch では以下のリーダーボードを実施します。オープンソースプロジェクトを支えてくれているすべてのコントリビューターへの感謝を込めた企画です。

リーダーボードのポイント上位 5 名には、ウォーターボトル、スウェットシャツ、ステッカーパックが入ったノベルティセットを贈ります。それ以外のコントリビューターも全員、OpenSearch ステッカーを無料で受け取れます。フォーラムでの回答を除き、コントリビューションでポイントを獲得するには、GitHub で Issue を作成し、その Issue に Hacktoberfest タグが付いている必要があります。Issue は 2022 年 10 月 31 日 23:59 (UTC+0) までに提出してください。さらに、メンテナーによって hacktoberfest-approved ラベルが付けられている必要があります。

OpenSearch 以外のプラットフォームで公開したブログ記事をカウントしてもらうには、[opensearch-project/project-website](https://github.com/opensearch-project/project-website) リポジトリの Issue でブログ記事のリンクを提出してください。その際に Hacktoberfest タグを付けるよう依頼してください。メンテナーが適切と判断すれば hacktoberfest-approved ラベルが付き、ポイントとしてカウントされます。

![](/images/hacktoberfest-2022/b0fd4521a836.png)

皆さんからのコントリビューションを楽しみにしています。ライブ配信などの Hacktoberfest 関連コンテンツを見逃さないよう、OpenSearch の [Twitter](https://twitter.com/OpenSearchProj)、[LinkedIn](https://www.linkedin.com/company/opensearch-project)、[YouTube](https://www.youtube.com/c/OpenSearchProject) をフォローしてください。また、質問があれば何でも、フォーラムの [Hacktoberfest 2022](https://forum.opensearch.org/t/hacktoberfest-2022/11129) トピックにスレッドを立ててください。Happy Hacking!
