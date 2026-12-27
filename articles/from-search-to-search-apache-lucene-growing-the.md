---
title: "[翻訳] Search から Search & Apache Lucene へ: OpenSearchCon の中核トラックを広げる"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "lucene", "event", "cfp"]
publication_name: "opensearch"
published: true
published_at: 2026-08-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/from-search-to-search-apache-lucene-growing-the-heart-of-opensearchcon/

:::message
**TL;DR:** 昨年の OpenSearchCon のパートナーラウンドテーブルで、あるコミュニティメンバーから「Apache Lucene には専用のカンファレンスがなくなった」という指摘がありました。Lucene は OpenSearch を支える検索エンジンなので、私たちは Search トラックを Search & Apache Lucene トラックに拡大しました。関連性チューニング、アナライザー、スコアリング、技術的な掘り下げを扱うための専用の場です。その結果、質の高い CFP の応募が大きく増え、カンファレンスはより充実し、より多くの人に開かれたものになりました。[9 月 22 日から 24 日にサンノゼで開催される OpenSearchCon にぜひご参加ください。](https://events.linuxfoundation.org/opensearchcon-north-america/register/)
:::

[OpenSearchCon](https://events.linuxfoundation.org/opensearchcon-north-america/) は、これまで一貫して、検索技術を開発し、保守し、その限界を押し広げている人たちのためのイベントです。私たちは、業界の第一線で活躍する人たちが成功事例や失敗から得た教訓を共有できる場を作ることを目指してきました。ただ、本当に大切なフィードバックは、イベント後のアンケートではなく、会場での会話の中から出てくることがあります。

## コミュニティからの声

[昨年の OpenSearchCon North America](https://www.youtube.com/playlist?list=PLzgr9zSpws14nCUmupVPypGXq87rcFp5Y) のパートナーラウンドテーブルで、セッショントラックについて議論していたときのことです。当時の *Search* トラックの説明は、OpenSearch エコシステムの運用やアーキテクチャの側面に大きく寄っていました。説明文は次のとおりです。

*「Search トラックでは、パフォーマンス最適化、サーバーレスアーキテクチャ、ワークロード管理、機械学習との統合に関するセッションを通じて、OpenSearch の使い方を大きく変える方法を探ります。」*

この説明に問題があったわけではありません。しかし議論の中で、ある参加者が説得力のある指摘をしました。*「[Apache Lucene](https://lucene.apache.org/) のコミュニティには、専用の単独カンファレンスがなくなってしまいました。Lucene コミュニティと一緒に OpenSearchCon を広げてはどうでしょうか。」*

この問いかけは、私たちの心に強く残りました。Apache Lucene は OpenSearch の土台となるライブラリであり、両者は切り離せません。Lucene を使う実務者、ライブラリのメンテナー、関連性の専門家たちが拠り所となるカンファレンスを必要としているなら、それは OpenSearchCon であるべきです。

## CFP の対象を広げる

私たちはこのフィードバックをすぐに受け止めました。プラットフォームとしての OpenSearch ばかりに目を向けていたせいで、その内部で動いているエンジンと、それを開発している優れたコミュニティに光を当てる機会を逃していたことに気づいたのです。

次回の講演募集 (CFP) では、箇条書きを 1 項目足すだけでなく、トラックそのものを *Search & Apache Lucene* を中心に全面的に定義し直しました。このカテゴリの新しい説明は次のとおりです。

*Search & Apache Lucene: デモ、技術的な掘り下げ、充実した検索アプリケーションを構築するための新しい手法を通じて、検索や関連性に取り組む実務者同士がつながる場です。関連性チューニングや効率的なマッチングから、アナライザーやスコアリングまで、OpenSearch を支える検索エンジンライブラリである Lucene を深く学べます。*

## コミュニティのフィードバックがもたらしたもの

この変更への反響は、想像以上でした。Lucene コミュニティをはっきりと招き入れたことで、質の高い CFP の応募が大きく増えました。応募の多くは、検索が「どのように」動くのかを深く掘り下げています。現代のアプリケーションを可能にしている数学、言語学、インデックス処理の中核ロジックがその対象です。

これは単なる名称の変更ではなく、私たちの決意の表れです。私たちは OpenSearchCon を、グローバルなクラスターを管理している人も、Lucene のコア向けにカスタムアナライザーを書いている人も含め、検索の技術と科学に情熱を持つすべての人が真っ先に選ぶカンファレンスにしたいと考えています。

## 今後に向けて

講演を応募してくださった方、手法を共有してくださった方、そしてより広いエコシステムに開かれた場になるよう私たちに働きかけてくださった方、**ありがとうございます!** Lucene コミュニティは、私たちの歴史にとっても未来にとっても欠かせない存在です。このトラックがこれからも成長していくことを楽しみにしていますし、今年のステージで披露される技術的な掘り下げや新しい手法を心待ちにしています。

検索を深く掘り下げてみませんか。[OpenSearchCon North America](https://events.linuxfoundation.org/opensearchcon-north-america/) は 9 月 22 日から 24 日にサンノゼで開催されます。Lucene の内部構造から本番規模のクラスターまで、あなたに合ったトラックが用意されています。[セッションスケジュール](https://events.linuxfoundation.org/opensearchcon-north-america/program/schedule/)を確認して、[今すぐ参加登録](https://events.linuxfoundation.org/opensearchcon-north-america/register/)してください。会場でお会いできるのを楽しみにしています!
