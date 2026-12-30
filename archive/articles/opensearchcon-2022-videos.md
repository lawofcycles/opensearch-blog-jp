---
title: "[翻訳] OpenSearchCon 2022 のセッション動画を公開しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "event", "observability", "search"]
publication_name: "opensearch"
published: true
published_at: 2022-12-12
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearchcon-2022-videos/

OpenSearchCon 2022 の動画を YouTube チャンネルで公開しました。オブザーバビリティ、ログ分析、検索の高速化など、さまざまなテーマのデモと講演を視聴できます。

## 基調講演

*OpenSearch Project の Eli Fisher 氏、[Dattell](https://dattell.com/) の Maria Hatfield 氏、PyLadies Munich および [Aiven Oy](https://aiven.io/) の Laysa Uchoa 氏、[Logz.io](https://logz.io/) の Jonah Kowall 氏が登壇しました。*

https://www.youtube.com/watch?v=nmmZlCkUd3o

## OpenSearch の異常検知と UEBA で実現できること

**Lennart Koopmann 氏 ([Graylog](https://go2.graylog.org/) 創業者兼 CTO)**

ブルートフォース攻撃やデータの持ち出しなど、サイバーセキュリティ上の重要な課題は、業種や規模を問わずあらゆる組織にとって潜在的なサイバー脅威の兆候になります。このセッションでは、OpenSearch のコンポーネントを使ってこうした異常を検知する方法の概要を紹介します。

https://www.youtube.com/watch?v=Be1FAcDHNO4

## OpenSearch Core のコードベース入門

**Nicholas Knize 氏 (OpenSearch メンテナー、Lucene コミッター、PMC メンバー)**

OpenSearch へのコントリビュートに興味はありませんか。どこから始めればよいか気になっている方もいるでしょう。このセッションでは OpenSearch Core を順に見ていきます。アーキテクチャと実装への理解を深め、すぐにコントリビュートを始められるようになることを目指します。

https://www.youtube.com/watch?v=OG2HTQq5wuM

## OpenSearch Kubernetes Operator の開発

**Ziv Segal 氏 ([Opster](https://opster.com/) CEO 兼共同創業者)**

OpenSearch Kubernetes Operator は、オープンソースソフトウェアコミュニティによる国際的な共同作業から生まれました。このセッションでは、インストール方法、ハードウェア要件、対応環境、ベストプラクティスなど、Operator について知っておくべきことを一通り説明します。標準で組み込まれたセキュリティ、オートスケーリング、アップグレード、Blue/Green デプロイなどの機能も紹介します。

https://www.youtube.com/watch?v=eFaMahOHUtc

## 数百 TB 規模のデータ

**Daniel Doubrovkine 氏 (OpenSearch プリンシパルエンジニア)**

**Prabhakar Sithanandam 氏 (OpenSearch プリンシパルエンジニア)**

2020 年、Pinterest は 1 日あたり 1.7 TB のデータを取り込んでおり、その年のうちに 3 TB まで増えました。それ以降、データ量は指数関数的に増えたどころではなく、爆発的に増えています。2022 年の今、1 日あたり数百 TB はもはや非現実的な数字ではなく、この先も同じ曲線で伸びていくと考えられます。いま問うべきなのは、OpenSearch が 1 日数 TB のデータを扱えるかどうかではありません。数百 TB のデータを扱うために OpenSearch がどのような形になる必要があり、それがいつまでに必要になるかです。この講演では、今後 10 年の OpenSearch に向けた、従来のやり方を大きく変えるアイデアを紹介し、検討します。

https://www.youtube.com/watch?v=IKiJHgM9tko

## 組織が OpenSearch へのコントリビュートから最大限の成果を得るには

**Jeff Zemerick 氏 ([OpenSource Connections](https://opensourceconnections.com/) 検索関連性コンサルタント)**

OpenSearch は Apache License で提供されているので、プロジェクトの将来に向けてコントリビュートする機会が大きく開かれています。では、コントリビュートから最大限の成果を得るにはどうすればよいのでしょうか。このセッションでは、よくある落とし穴とベストプラクティスを説明します。コードをコミットするだけで終わらず、OpenSearch Project へのコントリビュートの成果を最大化する方法がわかります。

https://www.youtube.com/watch?v=3j3IA546JQ8

## OpenSearch でマイクロサービスのオブザーバビリティを実現する方法

**Rafael Gumiero 氏 (Amazon Web Services シニアアナリティクススペシャリストソリューションアーキテクト)**

**Prashant Agrawal 氏 (Amazon OpenSearch Service 検索スペシャリストソリューションアーキテクト)**

ユーザー側のフロントエンドからサービスのバックエンドまで、トレースをログデータとあわせて計装、収集、相関付け、分析する方法を学べます。OpenSearch、OpenTelemetry、Fluent Bit、Data Prepper、OpenSearch Kubernetes Operator を使って、これらの考え方をデモで紹介します。

https://www.youtube.com/watch?v=w9qFfLeQk-M

## ハイブリッドマルチクラウド環境への OpenSearch ソリューションのデプロイ

**Mehdi Bendriss 氏 ([Canonical](https://canonical.com/) シニアソフトウェアエンジニア)**

このセッションでは、ハイブリッドマルチクラウド環境で OpenSearch をデプロイし運用するための、特定のクラウドベンダーに依存しない方法を紹介します。この方法には、オープンソースのソリューションである Charmed Operators を使います。最終的な目標は、開発者が本番環境で OpenSearch ソリューションを使い、運用できるようにし、導入のハードルを下げることです。

https://www.youtube.com/watch?v=qY1VS1-4c3g

## Data Prepper を使ったオブザーバビリティデータの取り込み

**David Venable 氏 (Amazon Web Services シニアソフトウェアエンジニア)**

**Rajiv Taori 氏 (Amazon Web Services プリンシパルプロダクトマネージャー - テクニカル)**

[Data Prepper](https://opensearch.org/docs/1.2/clients/data-prepper/index/) は、オブザーバビリティデータ向けのオープンソースのデータコレクターです。取り込み経路の最終段を担うスタンドアロンのアプリケーションとして動作します。チームは Data Prepper でデータパイプラインを作成し、アプリケーションのホストから受け取ったイベントを OpenSearch に取り込めます。Data Prepper はトレースデータとログイベントをステートフルに処理し、OpenSearch に取り込む前にデータを集約します。OpenSearch に送る前にイベントを変換する一連のプロセッサーも備えています。このセッションでは Data Prepper を紹介するだけでなく、Data Prepper が対応するユースケースをいくつか取り上げ、ログデータとトレースデータを OpenSearch に取り込むための使い方を説明します。

https://www.youtube.com/watch?v=M3Ffpg_1nBE

## 検索を高速化する: 並行処理とマージポリシーの活用

**Andriy Redko 氏 ([Aiven Oy](https://aiven.io/) スタッフソフトウェアデベロッパー)**

OpenSearch で大量のデータを扱いながらクエリを高速に返すのは難しい場合があり、残念ながらすべてのユースケースに通用する単一の解決策はありません。この講演では、この問題に対処する 2 つの手法を取り上げます。2 つの手法はある程度独立していますが、互いに深く関係しています。どちらも OpenSearch 2.1.0 の時点でコミュニティが利用できます。

https://www.youtube.com/watch?v=B1eYURNTTcQ

## 新しいマルチモーダル検索機能でデータを再発見する

**James Sharpnack 氏 (AWS シニアアプライドサイエンティスト)**

**Xingjian Shi 氏 (Amazon AI シニアアプライドサイエンティスト)**

現代の検索では、データベースに格納するデータはテキスト、画像、表形式など、どのモダリティでもありえます。このセッションでは、Amazon のオープンソース AutoML ソフトウェアである AutoGluon を使って、OpenSearch にマルチモーダル検索機能を追加する方法を検討します。マルチモーダル埋め込みを使うと、セマンティック検索を実行し、文脈上の意味に基づいてデータを取得できます。また、これらの埋め込みを使って異常なデータを検出し、データセット間の類似性を評価してモデルを改善する方法についても説明します。

https://www.youtube.com/watch?v=sefpRfJN9CA

## OpenSearch Project ロードマップ 2022 とその先

**Charlotte Henkle 氏 (OpenSearch シニアソフトウェア開発マネージャー)**

OpenSearch Project はこの 1 年で大きく成長しました。このセッションでは [OpenSearch のロードマップ](https://github.com/orgs/opensearch-project/projects/206) を展望し、次のリリースの計画から、まだ見通しの立たない遠い将来の構想、その間のあらゆる予定までを紹介します。

https://www.youtube.com/watch?v=IG16SNiIS0g

OpenSearchCon 2023 の最新情報は、フォーラムやソーシャルメディアのチャンネルでお知らせします。プロジェクトの最新リリースである OpenSearch 2.4.0 は [ダウンロード](https://opensearch.org/downloads.html) できます。使い方は [ドキュメント](https://opensearch.org/docs/latest/) を参照してください。

OpenSearch Project の最新情報は以下でフォローできます。

- [フォーラム](https://forum.opensearch.org/)
- [Twitter](https://twitter.com/OpenSearchProj)
- [LinkedIn](https://www.linkedin.com/company/opensearch-project?)
- [YouTube](https://www.youtube.com/@OpenSearchProject)
- [MeetUp](https://www.meetup.com/opensearch/)
