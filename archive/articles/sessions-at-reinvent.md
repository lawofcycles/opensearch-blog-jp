---
title: "[翻訳] re:Invent の OpenSearch セッション"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "aws", "reinvent", "amazonopensearchservice", "vectordatabase"]
publication_name: "opensearch"
published: true
published_at: 2023-11-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/sessions-at-reinvent/

[![](/images/sessions-at-reinvent/8254e8f6a74d.jpg)](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=OpenSearch)

re:Invent が目前に迫ってきたので、特に面白そうな OpenSearch のセッションをいくつか紹介します。オープンソースの OpenSearch を扱うセッションも Amazon OpenSearch Service を扱うセッションもありますが、どちらも OpenSearch をどのような形で運用していても役に立つ内容です。

## 1. OPN311 - Extending OpenSearch

日時: 11 月 27 日 10:00〜11:00 (PST)
会場: [Wynn, Level 1, Palmer 2](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=OPN311)

Stephen Crawford と Daniel Doubrovkine (通称 DB) が、OpenSearch を拡張する方法を詳しく解説します。extension を作りたい方、検索パイプラインや取り込みパイプラインにステップを登録したい方、独自のプラグインを開発している方にとって、このチョークトークは最初の一歩を踏み出す手助けになるはずです。

## 2. ANT312 - Using Amazon OpenSearch Service as a vector database for gen AI apps

日時: 11 月 30 日 11:30〜13:30 (PST)
会場: [Caesars Forum, Level 1, Forum 118](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=ANT312)

生成 AI の話題だけに関心がある方には、このセッションがおすすめです。Arun Lakshmanan と Jianwei Li が、生成 AI アプリケーションのコンテキストストアとして OpenSearch を使う方法と、生成 AI を組み込んだ包括的なソリューションを構築するために OpenSearch が提供しているツールを紹介します。

## 3. OPN202 - Logging with Amazon EKS, Bottlerocket, Fluent Bit, and OpenSearch

日時: 11 月 29 日 15:00〜17:00 (PST)
会場: [Venetian, Level 3, Murano 3203](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=OPN202)

Bottlerocket の Senior Developer Advocate である Kyle Davis と一緒に、このエンドツーエンドのワークショップを担当できることを楽しみにしています。このワークショップでは、シェルを持たないクラスタでオブザーバビリティを実現する方法を扱います。まず、セキュリティを強化したコンテナ向け OS である Bottlerocket を実行するノード上に EKS クラスタをデプロイします。次に、OpenSearch と Fluent Bit をデプロイして、そのクラスタのオブザーバビリティを確保します。事前の経験は必要ありませんので、ぜひ会場でお会いしましょう。

## 4. ANT210 - Improve your search with vector capabilities in OpenSearch Service

日時: 11 月 30 日 14:30〜15:30 (PST)
会場: [Caesars Forum, Level 1, Summit 201](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=ANT210)

OpenSearch は単なるベクトルデータベースではなく、3 つのベクトルデータベースを 1 つにまとめたものだということをご存知でしょうか。OpenSearch では、FAISS、nmslib、Lucene のベクトルストアを使い分けられます。このセッションでは、Intuit の Achal Kumar と、AWS の Aruna Govindaraju、Jon Handler が、OpenSearch をベクトルストアとして使い、より関連性の高い検索結果を得る方法を解説します。また、Intuit が Amazon OpenSearch Service を使ってどのように検索結果の関連性を高めているかを、当事者から直接聞くことができます。

## 5. COM310 - Processing over 450 million events per day in real time with AWS

日時: 11 月 27 日 17:30〜17:50 (PST)
会場: [Venetian, Level 2, Hall B, Expo, Booth #1480, Theater 3](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=COM310)

OpenSearch はオブザーバビリティのソリューションとしてもスケールします。A3Data の Neylson Crepalde が、月 5 TB という大量のログを対象にオブザーバビリティを実現している事例を紹介します。採用したアーキテクチャと、その過程で得た多くの教訓について話します。

## 6. ANT301 - What's new in Amazon OpenSearch Service

日時: 11 月 30 日 16:00〜17:00 (PST)
会場:

- [Caesars Forum, Level 1, Summit 201](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=ANT301)
- [Mandalay Bay, Level 2, South, Mandalay Bay Ballroom L, Content Hub, Teal Screen](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=ANT301-SC1)
- [MGM Grand, Level 1, Boulevard 163, Content Hub, Yellow Screen](https://hub.reinvent.awsevents.com/attendee-portal/catalog/?search=ANT301-SC2)

最後に紹介するのは、一番の注目セッションです。Amazon OpenSearch Service の新機能をぜひ会場で確認してください。このセッションでは、Mukul (AWS の Search Services 担当 GM)、Carl (AWS の OpenSearch 担当ディレクター)、Bill Burket (EA のエンジニアリングリーダー) が、OpenSearch での開発をさらに快適にする多くの新機能を紹介します。見逃せないセッションです。

## その他の見どころ

ここまでのセッションは、OpenSearch を使っている人や開発している人から学ぶ機会ですが、ほかにも交流の場はいくつもあります。The OpenSearch Project のブース (#105) と Modern Apps のブース (#1390) には多くのエキスパートがいます。会場で皆さんと話せるのを楽しみにしています。OpenSearch について話したい方は、[パブリック Slack](https://opensearch.org/slack.html) で気軽に私に連絡してください。
