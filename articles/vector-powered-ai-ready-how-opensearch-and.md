---
title: "[翻訳] ベクトルを基盤に AI に備える: OpenSearch と Freshworks が描く検索の未来"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "genai", "opensearchcon"]
publication_name: "opensearch"
published: true
published_at: 2025-06-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/vector-powered-ai-ready-how-opensearch-and-freshworks-are-shaping-the-future-of-search/

OpenSearchCon India の会場は熱気に包まれていました。それには理由があります。満席の基調講演で、AWS と Freshworks のリーダーが、生成 AI とエージェント型 AI の時代に検索がどう変わりつつあるのか、そして両者のコミュニティがベクトルを基盤にして次世代の体験をどう作っているのかを語りました。

## エージェント型 AI 時代の OpenSearch

検索はもはやキーワードだけの問題ではありません。生成 AI と大規模言語モデルの普及により、組織は文脈や意図、意味を理解できる検索システムを必要とするようになりました。OpenSearch はこの課題に正面から取り組むために、セマンティック検索、ハイブリッド検索、マルチモーダルデータのサポート、さらには対話型のエージェントワークフローといった機能を積極的に開発してきました。

この変化の中心にあるのが OpenSearch のベクトルエンジンです。開発者はベクトルエンジンを使って、ドキュメントや画像から Transformer モデルが生成した埋め込みまで、情報量の多い非構造化データをインデックスして検索できます。これにより、AI を前提とした検索アプリケーションをこれまでになく簡単に構築できるようになりました。

OpenSearch Project で検索のエンジニアリングを率い、Technical Steering Committee のメンバーでもある **Pallavi Priyadarshini** 氏は次のように説明しました。「私たちは検索の可能性を大きく広げようとしています。セマンティック検索、ハイブリッド検索、マルチモーダル検索、そして今ではエージェント型 AI まで、すべて OpenSearch のベクトルエンジンとオープンソースコミュニティの力によって実現しています」

[**OpenSearch 3.0**](https://opensearch.org/blog/unveiling-opensearch-3-0/) のリリースは、この取り組みにおける大きな前進でした。OpenSearch 3.0 では、OpenSearch 1.3 と比べて 9.5 倍の性能向上、ベクトルエンジンの GPU アクセラレーション、エージェントワークフロー向けの Model Context Protocol (MCP) のネイティブサポート、ハイブリッド検索とインデックス作成の高速化、Lucene 10 に関連する改善、新しいオブザーバビリティ機能が加わり、クラウドネイティブなアーキテクチャに向けた機能も多数追加されました。これらはすべて、大規模環境での性能と柔軟性を保ちながら、現在の AI スタックを支えるために作られています。

![OpenSearchCon India の基調講演](/images/vector-powered-ai-ready-how-opensearch-and/90340f158eb8.png)
*OpenSearchCon India 2025 で基調講演を行う Pallavi Priyadarshini 氏*

## 実例: Freshworks

[Freshworks](http://www.freshworks.com) は、**120 か国以上に 75,000 社を超える顧客**を持つグローバルな SaaS 企業で、AI への転換の中心に OpenSearch を据えています。同社はカスタマーエクスペリエンス (CX) とエンプロイーエクスペリエンス (EX) の製品群を拡大するなかで、検索やオブザーバビリティから生成 AI、対話型の体験まで、幅広い用途に OpenSearch を使っています。

Freshworks は**ペタバイト規模のデータと月間数百万件のクエリ**を扱っており、地域、ワークロード、ユーザーの期待のいずれに対してもスケールできるソリューションを必要としていました。OpenSearch はその条件を満たしました。キーワード検索だけでなく、高度なハイブリッド検索やベクトルベースの検索にも対応できたからです。

**Freshworks のエンジニアリングおよび Responsible AI 担当 VP の Sreedar Gade** 氏は次のように述べています。「私たちは 5 つのベクトルデータベースを評価しました。その中で OpenSearch が際立っていたのは、性能とコストの面だけではありません。すでに私たちの検索スタックの基盤だったことも理由です。OpenSearch を使えば、テキスト、チャット、マルチモーダルデータを横断した統合的なハイブリッド検索の体験を、1 ミリ秒未満のレイテンシで提供できます」

Freshworks は、人間のエージェントを支援する AI コパイロットから、完全に自律して動くチャット型アシスタント、顧客が所有するデータソースを横断するフェデレーション検索まで、OpenSearch をインテリジェントな対話を支える中核エンジンとして活用しています。

## スケールを前提としたイノベーション

この協力関係で注目すべきなのは、技術そのものよりも、両者が同じビジョンを共有している点です。OpenSearch と Freshworks はどちらも、性能、オープン性、そしてアーキテクチャの長期的なスケーラビリティに投資しています。フェデレーションされたデータレイクをまたいで検索を広げる場合も、マルチエージェントワークフローをスケールさせる場合も、両チームは今後 10 年のインテリジェントなアプリケーションの基盤を築いています。

OpenSearch の AI/ML コネクタフレームワーク、ベクトルを前提に設計されたインフラストラクチャ、そして拡大を続けるエコシステムのおかげで、こうした機能の実装とスケールはこれまでになく手軽になっています。

**検索の未来についてさらに詳しく知りたい方へ**
👉 [OpenSearchCon India の基調講演](https://youtu.be/SRhbPSaAars?feature=shared)の全編はこちらから視聴できます。
