---
title: "[翻訳] Calyptia と OpenSearch が提携し、Fluent Bit と Fluentd 向けのコネクタを開発"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "fluentbit", "fluentd", "logging"]
publication_name: "opensearch"
published: true
published_at: 2022-01-20
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/calyptia-partner-blog-announcement/

[Calyptia](https://calyptia.com/) と OpenSearch プロジェクトチームは、[Fluent Bit](https://fluentbit.io/) と [Fluentd](https://www.fluentd.org/) 向けの OpenSearch コネクタを共同で開発するために[提携しました](https://calyptia.com/2022/01/20/calyptia-and-opensearch-partner-to-build-first-party-connectors-to-fluent-bit-and-fluentd/)。Fluent Bit と Fluentd はどちらも [Cloud Native Computing Foundation (CNCF)](https://www.cncf.io/) を卒業 (graduated) したオープンソースプロジェクトで、ログの収集、加工、転送に広く使われています。

**Fluent Bit とは** Fluent Bit はログプロセッサー兼フォワーダーです。さまざまなソースからログなどのデータを収集し、フィルターで情報を付加したうえで、複数の送信先に送ります。性能を重視して設計されており、高いスループットを出しながら CPU とメモリの使用量を低く抑えるように最適化されています。C で書かれていて、プラグインで機能を追加できるアーキテクチャを採用しています。入力、フィルター、出力のプラグインは [70 種類以上](https://github.com/fluent/fluent-bit/tree/master/plugins)あります。

**Fluentd とは** Fluentd はログデータの収集、加工、転送を行うデータコレクターです。Ruby で書かれており、データソース、データ出力、パーサー、フォーマッター、フィルターなど [500 種類以上のプラグイン](https://www.fluentd.org/plugins/all)に対応しています。

Calyptia は Fluentd と Fluent Bit のメンテナーとして、Fluent プロジェクトについて豊富な知見を持っています。広く使われているこの 2 つのツールに OpenSearch コネクタを追加する作業を、Calyptia と一緒に進められることを楽しみにしています。Calyptia の共同創業者で Fluent Bit の作者でもある Eduardo Silva 氏は次のように述べています。

*「OpenSearch のリリース以来、Fluent Bit と Fluentd から使える本番運用向けの OpenSearch コネクタを求める声は増え続けています。OpenSearch プロジェクトチームと協力してこれらのコネクタを開発し、ログデータの収集、パース、保存、分析までを特定のベンダーに依存しないオープンソースで一貫して提供できるようにしたいと考えています。」*

OpenSearch へのデータの収集、加工、送信には、すでに Data Prepper や OpenSearch Logstash Output Plugin といったツールがあります。ここに Fluent Bit と Fluentd が加わることを嬉しく思います。コネクタの詳細や開発の進み具合は、[Fluentd の GitHub リポジトリ](https://github.com/fluent/fluentd)と [Fluent Bit の GitHub リポジトリ](https://github.com/fluent/fluent-bit)で確認できます。

## 参加方法

[OpenSearch](https://github.com/opensearch-project)、[Fluent Bit](https://github.com/fluent/fluent-bit/)、[Fluentd](https://github.com/fluent/fluentd) へのコントリビューションをお待ちしています。ほとんどの種類のコントリビューションは、[issue](https://github.com/opensearch-project/OpenSearch/issues) を作成するところから始まります。解決方法がすでに分かっている場合でも、解決したい問題の説明を書いておくと、プルリクエストをレビューする人全員が背景を理解しやすくなります。
