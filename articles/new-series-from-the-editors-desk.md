---
title: "[翻訳] 編集者のデスクから: OpenSearch とインクルージョン"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "documentation", "inclusivelanguage", "accessibility"]
publication_name: "opensearch"
published: true
published_at: 2022-08-31
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/new-series-from-the-editors-desk/

私たちは OpenSearch コミュニティに対して、網羅的で質の高いドキュメントを提供することを約束しています。その一環として、高い水準のコンテンツをどのような考え方で作っているのかを皆さんに知っていただきたいと考えています。そこで、コントリビューターの皆さんが私たちと協力しやすくなるよう、ヒントやガイダンス、ベストプラクティスを紹介するブログ記事を定期的に公開していきます。テクニカルライティング、スタイル、文体とトーン、ブランドメッセージなど、ドキュメント制作に関わるテーマを取り上げる予定です。このシリーズが役に立てばうれしく思いますし、取り上げたテーマについてのご意見もぜひお聞かせください。[コミュニティミーティング](https://www.meetup.com/OpenSearch/)、[フォーラムでのディスカッション](https://forum.opensearch.org/)、[GitHub リポジトリ](https://github.com/opensearch-project)を通じて、OpenSearch コミュニティの一員として気軽に声を上げてください。

## OpenSearch はすべての人のためのものであり、誰も排除しない

このシリーズの最初のテーマには、私たちのあり方や、コミュニティとしての互いの話し方の土台となるインクルージョン (包摂性) を選びました。OpenSearch はオープンソースプロジェクトとして、すべての人のためのものであり、誰も排除しません。私たちは OpenSearch コミュニティに集まる人々の多様な経歴や視点を大切にしており、経験の多寡に関係なく、どのコントリビューターからのフィードバックも歓迎します。

OpenSearch のドキュメントを作成するときは、インクルーシブで偏見のないコンテンツになるよう努めています。多様で世界中に広がる OpenSearch の読者とつながるためにインクルーシブな言葉を使い、言葉選びには注意を払っています。インクルーシブで偏見のないコンテンツは、すべての読者にとってわかりやすく、アクセスしやすくなります。そのため、障害者差別や性差別につながる言葉、人種差別的な構造やステレオタイプを温存する言葉は使いません。具体的には、コンテンツへの記載を認めない用語があり、文脈によって使用を避ける用語もあります。

## インクルーシブな用語

一部の文脈で問題となる用語の使用を積極的に減らすことが、ユーザーと業界に良い影響を与えるというのが私たちの考えです。そうした用語の代わりに、技術的により正確で、すべての読者を排除しない言葉や用語を使います。

以下の用語は、無意識の人種的偏見、暴力、政治的に慎重な扱いが必要な話題と結びつく可能性があるため、OpenSearch のコンテンツではできる限り使わないでください。なお、これらの用語の多くはまだ残っていますが、サポートを終了する方向で進めています。

| 使わない語 | 代わりに使う語 |
|---|---|
| abort | stop |
| black day | blocked day |
| blacklist | deny list |
| execute | start, run |
| hang | stop responding |
| kill | end, stop |
| master | primary, main, leader |
| master account | management account |
| slave | replica, secondary, standby |
| white day | open day |
| whitelist | allow list |

以下の用語は、一部の文脈で問題となる可能性があります。これらの用語を使ってはいけないという意味ではありません。使う際には連想されうる意味に注意し、人を指す言葉としては使わないでください。

| 使用を避ける語 | 代わりに使う語 |
|---|---|
| blackout | service outage, blocked |
| demilitarized zone (DMZ) | perimeter network, perimeter zone |
| disable | turn off, deactivate, stop |
| enable | turn on, activate, start |
| invalid | not valid |
| primitive | primitive data type, primitive type |
| purge | delete, clear, remove |
| segregate | separate, isolate |
| trigger | initiate, invoke, launch, start |

[バージョン 2.0](https://opensearch.org/blog/releases/2022/05/opensearch-2-0-is-now-available/) では、OpenSearch 全体で非インクルーシブな用語 (master、blacklist など) をインクルーシブな用語 (cluster manager、allow list など) に置き換えました。見落としがあると思われる場合はお知らせください。速やかに対応します。詳しくは、関連する [GitHub issue](https://github.com/opensearch-project/OpenSearch/issues/2589) を参照してください。

## アクセシビリティ

アクセシビリティとは、障害のある人でも内容を把握し、操作し、やり取りできるように Web サイト、ユーザーインターフェイス、ドキュメントを設計・作成することです。OpenSearch では、ドキュメントをすべての人が利用でき、役に立つものにするために、基本的なアクセシビリティのガイドラインに従っています。これらの原則に従うと、コンテンツ全般の使いやすさも向上します。

ドキュメントでは、以下の一般的なアクセシビリティのガイドラインに従っています。

- リンク: リンク先のページを十分に説明するリンクテキストを使います。たとえば「こちら」や「このリンク」ではなく、リンク先ページのタイトルを使います。ほとんどの場合、正式な相互参照 (リンク先ページのタイトル) が望ましいスタイルです。文脈が伝わり、リンクを選択したときにどこへ移動するのかを読者が把握できるためです。
- 画像:
  - 各画像について、十分な文脈を伝える導入文を付けます。
  - スクリーンリーダー向けに、画像を説明する代替テキスト (ALT テキスト) を付けます。
- 手順: マウスを使わない人もいるため、デバイスに依存しない動詞を使います。たとえば「click」ではなく「choose」を使います。
- 位置: 画像や別のセクションなど、コンテンツ内の別の要素の位置を示すときは、「above」や「below」ではなく、「preceding」「previous」「following」などの語を使います。

これらのガイドラインには一貫して従うよう努めていますが、見落としがあると思われる場合はお知らせください。皆さんと一緒に適切な修正を行います。

## ディスカッションに参加してください

OpenSearch は誰もが参加し貢献できるコミュニティであることを大切にしており、[OpenSearch スタイルガイドライン](https://github.com/opensearch-project/documentation-website/blob/main/STYLE_GUIDE.md)へのコミュニティからの貢献を歓迎します。ドキュメントは [OpenSearch ドキュメントのホームページ](https://opensearch.org/docs/latest)から参照できます。OpenSearch のドキュメントに貢献したい場合は、GitHub で issue を作成する方法や pull request を作成する方法を説明した [CONTRIBUTING.md](https://github.com/opensearch-project/documentation-website/blob/main/CONTRIBUTING.md) ファイルを参照してください。皆さんと一緒に取り組めることを楽しみにしています。
