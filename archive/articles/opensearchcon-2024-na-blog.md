---
title: "[翻訳] OpenSearchCon 2024: North America 開催レポート"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "community", "ai", "vectorsearch"]
publication_name: "opensearch"
published: true
published_at: 2024-12-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearchcon-2024-na-blog/

## はじめに

コミュニティ主導のオープンソースの検索・分析スイートである OpenSearch は、データを活用するアプリケーションの分野で存在感を増しています。先日サンフランシスコで開催された [OpenSearchCon 2024: North America](https://opensearch.org/events/opensearchcon/2024/north-america/index.html) には世界中から 350 名以上が参加し、このプラットフォームの影響力が広がっていることを示すイベントになりました。本記事では、今年のカンファレンスの主なハイライト、示唆に富むセッション、そして注目の発表を紹介します。

## 基調講演: OpenSearch の今後

イベントは、OpenSearch の Sr. Manager, Product Management である Eli Fisher による基調講演で幕を開けました。Eli は OpenSearch の今後のビジョンを示しました。主な発表は以下のとおりです。

- OpenSearch 2.x による AI 活用の可能性: Eli は OpenSearch 2.x リリースの詳細を紹介しました。OpenSearch AI toolkit、組み込みの検索拡張生成 (RAG) プロセッサ、concurrent segment search などの機能によって、AI を活用したアプリケーションの新しい可能性が広がります。
- OpenSearch の生成 AI ユースケース: Adobe の Engineering Manager である Anupam Chaturvedi は、Adobe が Acrobat の生成 AI アシスタントに OpenSearch をどのように活用しているかをデモで紹介しました。生成 AI の分野で OpenSearch が実際にどう使われているかを示す事例です。
- コミュニティの成長: [The Linux Foundation](https://www.linuxfoundation.org/) の Executive Director である Jim Zemlin は、OpenSearch を Linux Foundation に迎え入れたことについて話しました。OpenSearch Project はプロジェクトのガバナンスを開放し、中立的な組織に移ることで、「コミュニティのための、コミュニティによるプロジェクト」という創設時の理念を実現するための具体的な一歩を踏み出しています。

## 主なセッションとワークショップ

カンファレンスでは、以下をはじめとする有益なセッションやワークショップが多数行われました。

- セッション: [Airbnb Embedding Platform](https://www.youtube.com/watch?v=kpWQ55hVF90)
  Moutupsi Paul、Xiaotang Wang、Amulya Sharma によるセッションです。Airbnb が埋め込みプラットフォームのベクトルデータベースとして OpenSearch をどのように活用しているかを取り上げました。まず、Airbnb がゲスト、ホスト、マーケットプレイスに関する課題をベクトル埋め込みでどのように解決しているかを概説し、続いて Airbnb が OpenSearch をベクトルデータベースとして採用するに至った具体的なユースケースを紹介しました。得られた教訓と、OpenSearch をベクトルデータベースとして最適化するための戦略も共有されました。
- セッション: [Lucene And Beyond - Core Storage Extension In OpenSearch](https://youtu.be/-_mXJqvPw0o?si=7Lb1Y__uAZ7ZCc66)
  OpenSearch は、エンコーディング、トランザクション、マージ、検索を担う Lucene のコア API と密接に結び付いています。Samuel Herman によるこのセッションでは、OpenSearch のストレージエンコーディングを、Apache Spark のような一般的なビッグデータシステムで読み取れる形式 (Parquet や Avro など) に拡張する方法を取り上げました。
- セッション: [Bringing cloud native innovation from search platforms at Uber and Slack into OpenSearch](https://youtu.be/iZrFVqvTD9s?si=loButiXx8zm2PHob)
  Karthikeyan Ramasamy と Bryan Burkholder によるセッションです。両氏の組織では、低レイテンシーかつ高スループットのワークロードという独自の要件があり、それが運用しやすく、コスト効率が高く、ペタバイト規模のデータまでスケールできる独自の検索・ログ分析プラットフォームを開発するきっかけになりました。セッションでは、Uber と Slack が OpenSearch Project と協力し、自社プラットフォームで得た知見や技術を OpenSearch に取り込もうとしている取り組みを紹介しました。特に、reader と writer を分離したモジュール型のクラウドネイティブアーキテクチャと、サービス間通信のための高性能なメッセージングプロトコルに焦点を当てていました。
- セッション: [A deep dive into OpenSearch Serverless](https://www.youtube.com/watch?v=JPo_uF4Fw4M)
  Rohit Nair と Milav Shah によるセッションです。Amazon OpenSearch Serverless の仕組みを、アーキテクチャの詳細、性能と運用面の特性、今後のロードマップを含めて掘り下げました。

## まとめ: OpenSearch の次のステップ

このイベントは技術セッションの場であるとともに、オープンソース検索の分野に携わる仲間と交流する絶好の機会にもなりました。コミュニティラウンジは終始にぎわい、参加者が OpenSearch のエンジニア、コントリビューター、アドボケイトと交流できる気軽なミートアップも数多く開かれました。

OpenSearchCon の閉幕を迎えるころには、このカンファレンスが OpenSearch コミュニティにとって大きな節目になったことは明らかでした。新機能やオブザーバビリティの改善に関する発表、そしてオープンソースの原則を守り続ける姿勢に、参加者はプロジェクトの将来への期待を高めていました。

OpenSearch の 2024 年のロードマップでは、コントリビューターが取り組んでいる主要テーマとして、安定性・可用性・耐障害性 (StAR)、コスト・パフォーマンス・スケール (CoPS)、使いやすさ、オブザーバビリティとログ分析、検索と機械学習 (ML)、セキュリティ、モジュール型アーキテクチャが挙げられています。

OpenSearch Project の成長に合わせて、コミュニティから直接寄せられたアイデアやプロジェクトを盛り込んだロードマップを作るプロセスの効率化が進められています。AI/ML、検索、オブザーバビリティの分野で、プロジェクトがさらに大きな影響を与えようとしていることは明らかです。2025 年には、ヨーロッパ、インド、北米の 3 か所で OpenSearchCon を開催する予定です。[Upcoming Events](https://opensearch.org/events/) ページをブックマークしておくとともに、隔週で開催しているプロジェクトの [ミートアップ](https://www.meetup.com/opensearch/) や対面の [ユーザーグループ](https://www.meetup.com/pro/opensearchproject/) への参加もご検討ください。ぜひ OpenSearch を試してコミュニティに参加し、今後の展開にご期待ください。
