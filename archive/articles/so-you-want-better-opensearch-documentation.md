---
title: "[翻訳] OpenSearch のドキュメントをもっと良くしたいですか？"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "documentation", "opensearchcon", "community"]
publication_name: "opensearch"
published: true
published_at: 2024-06-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/so-you-want-better-opensearch-documentation/

[OpenSource Connections](https://opensourceconnections.com/) の [Charlie Hull](https://opensourceconnections.com/team/charlie-hull/) と私 [Eric Pugh](https://opensourceconnections.com/team/eric-pugh/) は、[OpenSearchCon Europe 2024](https://opensearch.org/events/opensearchcon/2024/europe/index.html) の「アンカンファレンス」の枠で、OpenSearch ドキュメントの現状について話し、コミュニティからフィードバックをもらう機会を得ました。このテーマを選んだのは、昨年秋にシアトルで開かれた OpenSearchCon 2023 で、OpenSearch Documentation Manager の [Heather Halter](https://www.linkedin.com/in/heather-halter/) と話したことがきっかけです。

![](/images/so-you-want-better-opensearch-documentation/407c3303969d.jpg)

https://www.youtube.com/watch?v=eRLmIzevC-4

最初に、半分冗談で「Reddit を検索したいときは、Google で『(やりたいこと) のやり方 +Reddit』と検索すれば欲しい情報が見つかる」という話をしました。OpenSearch についても、多くの人が同じように Google で「(やりたいこと) のやり方 +Elasticsearch」と検索して情報を探しています。OpenSearch は Elasticsearch のフォークとして始まったので、これは意外なことではありません。この話に何人かがうなずき、小さな笑いも起きました。

次に、[The Documentation System](https://docs.divio.com/documentation-system/) を紹介しました。これは「ドキュメントの大統一理論 (*The Grand Unified Theory of Documentation*)」とも呼ばれています。[Diátaxis](https://diataxis.fr/) という名前で知っている人もいるかもしれません (この 2 つのサイトの関係は私もよくわかっていません)。この考え方はドキュメントを、チュートリアル (Tutorials)、ハウツーガイド (How-To Guides)、解説 (Explanation)、リファレンス (Reference) の 4 つの象限に分けます。概念を説明した[動画](https://www.youtube.com/watch?v=t4vKPhjcMZg)もあります。

![](/images/so-you-want-better-opensearch-documentation/33622510143f.jpg)

6 週間ごとに新しいリリースが出ることを考えると、OpenSearch のドキュメントは*リファレンス*の部分がかなりよくできています。私は昨年末からドキュメントへの貢献を始め、最近 [opensearch-project/documentation-website](https://github.com/opensearch-project/documentation-website) リポジトリのメンテナーになりました。新しいドキュメントの追加も既存ドキュメントの改善も、絶えず続いています。ライターと開発者の人数比や、少し前までのプロジェクトの状況を考えると、どちらにも十分追いつけていると思います。

一方で、残りの 3 つの象限には改善の余地があります。*リファレンス*の中に*チュートリアル*や*解説*の内容が混ざっているため、基本的な考え方を理解したいだけなのに、細かい動作の説明を延々と読み進めることになりがちです。また、既存の[ブログ](https://opensearch.org/blog/)には優れた記事が大量にあり、これを使えばドキュメントの他の象限を充実させられます。サードパーティのブログへのリンクを始めれば、なおさらです。私は今後、この分野にもっと力を入れるつもりです。

続いて Charlie が参加者に意見を求め、多くの質問やコメントが集まりました。その後、私が Heather Halter に回答をお願いしました。Heather の回答は*斜体*で示しています。

**「Google で検索すると古いバージョンの OpenSearch ドキュメントがよく出てきて、戸惑います。Google が最新のコンテンツを正しくインデックスするようにできませんか?」**

*この点はリダイレクト戦略の導入などでかなり改善してきましたが、現在は古いページすべてに canonical リンクを追加する計画を進めています。第 2 四半期末までにこの作業を終えることが目標で、下半期には大きな改善が見られるはずです。*

**「質問の答えになる GitHub issue を見つけたら ⭐ を付けています」という声がありました。スターの多い GitHub issue のコメントを探し、それをドキュメントの改善箇所を見つける指標にしてはどうか、という提案もありました。**

*すばらしい提案です!*

**ドキュメントの不足に気づいた人が、改善の PR を出すところまで進まないのはなぜか、という質問に対しては、「2 歳の子どもがいて夜に作業させてもらえない」という回答がありました。**

*コミュニティからの貢献は大歓迎で、簡単に始められるようにしています。[CONTRIBUTING.md](https://github.com/opensearch-project/documentation-website/blob/main/CONTRIBUTING.md) ファイルを確認し、ドキュメント作成のプロセスと貢献の方法を説明した [YouTube 動画](https://www.youtube.com/watch?v=zmVC3fQwnVI)を見てください。[good first issue](https://github.com/opensearch-project/documentation-website/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22) や [help wanted](https://github.com/opensearch-project/documentation-website/issues?q=is%3Aopen+is%3Aissue+label%3A%22help+wanted%22) のラベルが付いた issue から探すこともできます。*

**API の後方互換性も課題として挙がりました。API の変更点を時系列でもっとわかりやすく伝えられるとよい、という意見です。**

*機能が導入されたリリースは「Introduced (バージョン)」というラベルで示しています。ただ、過去にさかのぼってすべてを洗い出すのは大仕事です。フィールドタイプについてこれを行うよう提案をもらったので、誰かが取り組めるように「[good first issue](https://github.com/opensearch-project/documentation-website/issues/6993)」のラベルを付けました。*

**ある参加者は、特にオープンソースにおいて「開発者はドキュメントを書きたがらない」とは思わない、と述べました。そのうえで、ドキュメントに貢献するハードルを引き続き下げていく必要がある、という意見でした。**

*コンテンツの執筆は開発者にますます頼るようになっており、良いドキュメントをより簡単かつ速く書けるツールを検討しています。また、プロセスには自動のスタイルチェッカーを組み込んでいます。このチェッカーが誤りを修正してくれるので、開発者はより良い文章の書き方を身につけられます。*

**サイト内検索に何が使われているのかという質問があり、OpenSearch だと答えたところ、ハイブリッド検索やベクトルといった OpenSearch の新機能をウェブサイトの検索にも使えないか、という議論になりました。Kris Freedain が「一緒にやりたい人はいますか?」と声をかけると、少なくとも 1 人が手を挙げました ;-)。**

*現在、ウェブサイト全体の検索体験をどう改善するかを検討しています。興味がある方は [Kris Freedain](https://opensearch.org/community/members/kris-freedain.html) に連絡してください。*

*OpenSearch のドキュメントについて他にもフィードバックがあれば、[フォーラム](https://forum.opensearch.org/c/feedback/6)や [Slack](https://opensearch.slack.com/archives/C052GAV1MQF) で連絡するか、`documentation-website` リポジトリに [issue を作成](https://github.com/opensearch-project/documentation-website/issues/new/choose)してください。最近公開した [OpenSearch Documentation Strategy](https://github.com/opensearch-project/documentation-website/issues/7189) への意見もお待ちしています。*

すばらしいコミュニティとつながる場を用意してくれた OpenSearch チームに感謝します。当日の盛り上がりはこちらの[記事](https://opensearch.org/blog/OpenSearchCon-europe-2024-shines-in-berlin/)で振り返ることができます。[OpenSearchCon North America](https://opensearch.org/events/opensearchcon/2024/north-america/index.html) で皆さんにお会いできるのを楽しみにしています!
