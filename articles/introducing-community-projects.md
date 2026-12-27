---
title: "[翻訳] コミュニティプロジェクトページを公開しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "community", "oss"]
publication_name: "opensearch"
published: true
published_at: 2021-06-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-community-projects/

多くのオープンソースプロジェクトは、そのプロジェクトの上に、あるいはそのプロジェクトのために作られたソフトウェアのエコシステムから恩恵を受けています。たとえば Node Package Manager (NPM) は、JavaScript を使い始めるハードルを下げています。NPM には JavaScript ソフトウェアの開発中に直面する問題を解決するさまざまなモジュールが公開されており、ユーザーはモジュールをすばやく検索してインストールし、自分の JavaScript プロジェクトに直接組み込めます。OpenSearch にも同じようなエコシステムがあれば、それぞれの OpenSearch 環境をより活用できるようになります。その第一歩として、[opensearch.org](https://opensearch.org/) に [コミュニティプロジェクトページ](https://opensearch.org/community_projects/) を開設したことをお知らせします。このページでは、OpenSearch コミュニティが OpenSearch コミュニティのために作ったプロジェクトを紹介します。

![](/images/introducing-community-projects/9daaf31305dc.png)

## どのようなプロジェクトを掲載できますか?

前述のとおり、このページの目的は OpenSearch コミュニティが OpenSearch コミュニティのために作ったプロジェクトを紹介することです。OpenSearch の利用を助けるプロジェクトや、OpenSearch をより活用できるようにするプロジェクトであれば、ライセンスを問わず掲載できます。OpenSearch プラグイン、OpenSearch Dashboards プラグイン、クライアントライブラリ、データ取り込みツールなどが対象になります。たとえば最初に掲載したプロジェクトは [OpenSearch Plugin Template](https://github.com/AmiStrn/opensearch-plugin-template-java) ([AmiStrn](https://github.com/AmiStrn) さん作) です。各プロジェクトには、*名前*、*説明*、*アイコン (任意)*、*ライセンス*、*オーナー*、*ダウンロードリンク (任意)* を記載します。

## プロジェクトをページに追加するにはどうすればよいですか?

プロジェクトの追加は、プルリクエスト (PR) を作成するだけで済みます。[コミュニティプロジェクトページ](https://opensearch.org/community_projects/) の説明に従ってプロジェクト情報を追加する場所を確認し、PR を提出してください。PR を作成すると、OpenSearch ウェブサイトのメンテナーが 1 人以上でレビューし、問題があれば一緒に解決します。PR がマージされると、ウェブサイトが更新されてあなたのプロジェクトが掲載されます。

## 今後の予定

今回はコミュニティプロジェクトを紹介する取り組みの第一歩です。今後、このページには検索機能、タグ、プロジェクトの種類などを追加していきます。最終的には、誰でも簡単に検索でき、自分の OpenSearch や OpenSearch Dashboards の環境に組み込めるプロジェクトのカタログを作ることを目指しています。追加したいプロジェクトがあれば、[ウェブサイトのリポジトリ](https://github.com/opensearch-project/project-website) に PR を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/) で連絡してください。

このページの最初のバージョンの作成に協力してくれた以下の方々に感謝します。

- Plugin Template の掲載を申し出てくれた [AmiStrn](https://github.com/AmiStrn) さん
- Flattened Data Type プラグインの掲載を申し出てくれた [aparo](https://github.com/aparo) さん
- 本記事とプロジェクトページの PR をレビューしてくれた [stockholmux](https://github.com/stockholmux) さん
- ページのデザインを担当してくれた [kgcreative](https://github.com/kgcreative) さん
