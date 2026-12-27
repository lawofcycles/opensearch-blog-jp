---
title: "[翻訳] 質問は適切な相手に、適切な形でできていますか?"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "community", "oss"]
publication_name: "opensearch"
published: true
published_at: 2022-10-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/asking-the-right-people-the-right-questions/

問題に行く手を阻まれて助けが必要なのに、その助けが見つからないとき、私はいつもひどくがっかりします。逆に、生身の人間に助けてもらい、悩んでいたのは自分だけではなかったと分かったときほどうれしいことはありません。残念ながら (あるいは幸いなことに)、人の考え方はそれぞれ違うので、ある人にとって十分な情報が別の人にとっても十分とは限りません。そこで本記事では、OpenSearch に関する質問をどこですれば答えが得られるのか、そしてどうすれば質問を分かりやすくできるのかを紹介します。お互いに助け合っていきましょう。

## 本当に知りたいことは何か

質問をどこに持っていくのが一番よいかを決める前に、質問そのものの性質を考えておくと役に立ちます。あなたが本当に知りたいことは何でしょうか。

まず、**「自分が本当に必要としているものは何か」** を自問してみてください。

- 設定ファイルについて助けてほしいのか
- 既存の機能の使い方を知りたいのか
- 意味の分からないエラーメッセージを解決したいのか

次に、**「どのような回答がほしいのか」** を自問してみてください。

- 情報だけを伝える回答がほしいのか
- 設定ファイルの例がほしいのか
- コード例がほしいのか

そして、**「自分が試したことを見せる」** のを忘れないでください (「ログがなければ、起きていないのと同じ」とも言います)。

- 設定ファイルについて助けが必要なら、現在使っている設定ファイルをコードブロックに入れて提示してください。
- エラーメッセージが出ているなら、それも共有してください。
- スクリーンショットがあれば、それも提示してください。

これで準備は整いました。

## どこに行けばよいか

問題の内容と、どのような助けがほしいかによって、行き先は OpenSearch の [GitHub リポジトリ](https://github.com/orgs/opensearch-project/repositories)、[ドキュメント](https://opensearch.org/docs/latest/)、[フォーラム](https://forum.opensearch.org/) の 3 つのうち 1 つ以上になります。どこを使うべきかは問題の詳細によって決まります。

どこで質問する場合も、まずは既存の情報を検索してください。**このことは何度でも念を押します**。

## ドキュメント

ある機能が何をするのか、どう動くのか、どう設定すればよいのかが分からない場合は、まず [ドキュメント](https://opensearch.org/docs/latest/) を参照してください。説明と例が載っています。

ドキュメントは、あなた (**そう、あなたです!**) が私たちに協力できる場でもあります。[ドキュメントサイトのリポジトリに Issue を作成](https://github.com/opensearch-project/documentation-website/issues/new?assignees=&labels=untriaged&template=issue_template.md&title=%5BDOC%5D) してください。ドキュメントへの貢献は誰からでも受け付けています。気軽に Issue を作成したり、PR を送ったりしてください。

## GitHub

機能リクエストやバグ報告には GitHub が最適です。

OpenSearch や OpenSearch Dashboards に、現時点でできないことをできるようにしてほしい場合は、機能リクエストを作成してください ([OpenSearch](https://github.com/opensearch-project/OpenSearch/issues/new?assignees=&labels=enhancement%2C+untriaged&template=feature_request.md&title=)/[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/new?assignees=&labels=enhancement&template=feature_template.md&title=))。考えている新機能が何をするのか、どのような見た目になりそうか、何に使いたいのかなどを、できるだけ具体的にコミュニティに伝えてください。

**まずは既存の情報を検索してください。** 自分のアイデアについて誰かがすでに機能リクエストを作成しているなら、GitHub で賛成のリアクション (thumbs up) を付けて、自分も関心があることをコミュニティに知らせてください。その機能をどう作るべきかについて、大事だと思う点があれば共有してください。その機能の開発には、あなたも他の人と同じだけ関わっているのです。

バグかもしれないと思ったときはどうするか。機能を正しく設定したことに確信があり (フォーラムで誰かに設定を確認してもらうのもよいでしょう)、それでもおかしな挙動が続くなら、**バグ報告** を出すタイミングかもしれません ([OpenSearch](https://github.com/opensearch-project/OpenSearch/issues/new?assignees=&labels=bug%2C+untriaged&template=bug_template.md&title=%5BBUG%5D)/[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/new?assignees=&labels=bug%2C+untriaged&template=bug_template.md&title=%5BBUG%5D))。

**まずは既存の情報 (この場合は GitHub 上のバグ報告) を検索してください。** 同じ問題にすでに誰かが取り組んでいるかもしれません。そのバグが自分にも当てはまるなら、賛成のリアクションを付けてください。正式な修正が入るまでの回避策を誰かが教えてくれることもあります。

どこに持っていけばよいか分からなくても心配はいりません。もう 1 つ選択肢があります。

## フォーラム

[OpenSearch のコミュニティ](https://forum.opensearch.org/) にはさまざまな人がいて、あらゆる分野の専門家が集まっています。よく分からないことがある、意味の分からないエラーが出る、あるいは単に意見がほしいという場合は、フォーラムに来てください。まだアカウントがなければ作成してください。フォーラムも、コミュニティの一員になる方法の 1 つです。質問に答えることで自分の専門知識が身に付くだけでなく、自分の知識を共有することでコミュニティ全体の知見も育っていきます。

同じ質問を重複して投稿しないよう、**まずはフォーラムの既存トピックを検索してください**。誰かが同じ質問をしていて、回答の 1 つが解決策としてマークされているかもしれません。

## 共有しよう

私たちのコミュニティにはさまざまな人がいて、共有できる知識がたくさんあります。お互いに共有していきましょう。ログを共有してください。設定を共有してください。考えた過程を共有してください。コードやコード例を共有し、他の人にもコードやコード例を求めてください。共有することで、コミュニティとその知見が育っていきます。

いつものように、OpenSearch コミュニティへの参加を歓迎します。まずは [フォーラム](https://forum.opensearch.org/) で質問に答えるところから始めるのがおすすめです。GitHub で [「Good First Issue」](https://github.com/search?q=org%3Aopensearch-project+is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22) ラベルの付いた Issue に取り組むのも、よい始め方です。David Tippett によるライブ配信 [Contributing To Open Source](https://www.youtube.com/watch?v=_g46WiGPhFs) も参照してください。さらに特典もあります。今は [Hacktoberfest](https://opensearch.org/blog/community/2022/10/hacktoberfest-2022/) の期間中なので、参加するとウォーターボトル、スウェットシャツ、ステッカーセットが入ったノベルティパックがもらえるかもしれません。
