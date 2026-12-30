---
title: "[翻訳] Data Prepper 2.6.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "dynamodb", "kafka"]
publication_name: "opensearch"
published: true
published_at: 2023-11-28
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-6-0/

Data Prepper 2.6.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは、DynamoDB からのデータ取り込みに対応しました。また、新しい Kafka バッファーでデータの耐久性を高められるようになり、Amazon OpenSearch Serverless のコレクションにも自動で接続できるようになりました。

## DynamoDB ソース

[Amazon DynamoDB](https://aws.amazon.com/dynamodb/) は、大規模かつ高性能なキーバリューデータベースです。開発者は通常、プライマリインデックスやセカンダリインデックスを使って DynamoDB をクエリします。一方で、DynamoDB のデータを検索・分析したいというチームも多くあります。Data Prepper と OpenSearch を使えば、DynamoDB のデータを検索・分析できるようになりました。

Data Prepper の新しい `dynamodb` ソースは、DynamoDB テーブルの項目を取り込み、OpenSearch でインデックスできるようにします。既存のデータは、DynamoDB のポイントインタイムリカバリでバックアップされたものをインポートできます。新しいデータについては、Data Prepper が DynamoDB Streams から読み取ることで、OpenSearch クラスターのデータを DynamoDB と同じ最新の状態に保ちます。

この機能は変更データキャプチャ (CDC) に対応しているので、OpenSearch のインデックスは DynamoDB の変更に追従します。項目の追加、更新、削除のいずれにも対応します。データを移す複雑な処理は Data Prepper が引き受けます。

## Kafka バッファー

Data Prepper は、プル型のソースから取得したデータが確実に OpenSearch に届くように、[エンドツーエンドの確認応答 (end-to-end acknowledgements)](https://opensearch.org/blog/End-to-end-acknowledgements-in-Data-Prepper) を提供しています。プッシュ型のソースについては、現在の Data Prepper はインメモリバッファーを使っているため、ノードがクラッシュするとデータを失うおそれがあります。こうしたソースでは、データを Data Prepper ノードのローカルではなく外部システムに保存することで、耐久性を高められます。

[Apache Kafka](https://kafka.apache.org/) は、オープンソースのイベントストリーミングプラットフォームです。耐久性が高く、設定した期間だけイベントを保存できます。そのため、Data Prepper でイベントを永続的に保存する先として適しています。

Data Prepper に、処理中のデータを Kafka に保存する新しいバッファータイプ `kafka` が加わりました。この機能を使うと、データを Data Prepper に直接送信し、Data Prepper が OpenSearch に保存するまでの間、データを Kafka に保持できます。

[OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) や [Fluent Bit](https://fluentbit.io/) などの既存のクライアントは、これまでと同じ方法で Data Prepper にデータを送信しながら、より高い耐久性を得られます。Data Prepper 内部でデータをどう保存するかはクライアントから切り離されているので、クライアントの設定を変える必要はありません。

さらに、Data Prepper の `kafka` バッファーはイベント単位の暗号化に対応しているので、必要に応じてクライアント側で暗号化できます。

## Amazon OpenSearch Serverless の改善

Data Prepper は、ネットワークポリシーを更新する新しいオプションによって、[Amazon OpenSearch Serverless](https://aws.amazon.com/opensearch-service/features/serverless/) との連携を改善しました。この機能を使うと、VPC ベースのコレクションに対する OpenSearch Serverless のネットワークポリシーを Data Prepper に作成させることができます。このポリシーを作成する権限を持つ開発者にとっては、セットアップの手間が一部減ります。この新しい設定は、OpenSearch シンクと OpenSearch ソースのどちらでも使えます。

## その他の機能

- Data Prepper の `s3` ソースは、Amazon Simple Queue Service (SQS) メッセージの可視性タイムアウトを延長することで、データの重複を防ぎます。必要な権限を追加したうえで、この機能を使ってデータの重複を避けることをおすすめします。
- `opensearch` ソースで `distribution_version` を設定できるようになり、Elasticsearch 7 のクラスターに接続できるようになりました。

## 使ってみる

- Data Prepper をダウンロードするには、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページにアクセスしてください。
- Data Prepper の使い始め方については、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.7 に向けて進行中の作業については、[Data Prepper roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下の方々に感謝します。

- [asuresh8](https://github.com/asuresh8) — Adi Suresh
- [asifsmohammed](https://github.com/asifsmohammed) — Asif Sohail Mohammed
- [chenqi0805](https://github.com/chenqi0805) — Qi Chen
- [daixba](https://github.com/daixba) — Aiden Dai
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [dlvenable](https://github.com/dlvenable) — David Venable
- [engechas](https://github.com/engechas) — Chase Engelbrecht
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [hshardeesi](https://github.com/hshardeesi) — Hardeep Singh
- [KarstenSchnitter](https://github.com/KarstenSchnitter) — Karsten Schnitter
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [mallikagogoi7](https://github.com/mallikagogoi7)
- [oeyh](https://github.com/oeyh) — Hai Yan
- [Periecle](https://github.com/Periecle) — Roman Kvasnytskyi
- [reta](https://github.com/reta) — Andriy Redko
- [wanghd89](https://github.com/wanghd89)
