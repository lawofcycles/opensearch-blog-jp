---
title: "[翻訳] OpenSearch Project の 2022 年の振り返りと今後の予定"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "community", "roadmap"]
publication_name: "opensearch"
published: true
published_at: 2023-01-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-project-2022-recap-and-whats-next/

OpenSearch コミュニティにとって、2022 年はすばらしい 1 年でした。2023 年を迎えるにあたり、2022 年に達成できたことを振り返り、あわせて来年の予定を紹介します。

数字がすべてではありませんが、数字はプロジェクトの歩みを語るうえで欠かせません。OpenSearch、OpenSearch Dashboards、クライアントライブラリのダウンロード数は合計で 1 億回を超えました。また、496 人のコントリビューターが 8,760 件のプルリクエストを作成しました。コミュニティが一丸となって、多くの成果を生み出してくれました。

![](/images/opensearch-project-2022-recap-and-whats-next/b0e52f8aa68f.png)

パートナー各社からは、OpenSearch について次のような声をいただいています。

> 「2022 年、OpenSearch は [Apache 2.0 ライセンスの] オープンソースの検索・分析ソリューションとして、実用に耐える選択肢の地位を確立しました。概念実証を重ね、OpenSearch の進展を注意深く見守ってきた結果、2023 年以降は顧客が本番アプリケーションを OpenSearch に移行する準備が整うと考えています。」 ― Phil Lewis、CTO、[PureInsights](https://pureinsights.com/)

> 「OpenSearch の価値は、オープンソースライセンスであること、これまで有料サブスクリプションでしか使えなかった多くの新機能が使えること、そしてそれを支えるすばらしいコミュニティがあることの組み合わせにあり、誰にとっても得のある選択肢です。Aiven はオープンソースソフトウェアの専門家として、ユーザーや顧客の運用の手間を肩代わりし、彼らがビジネスの成長に集中できるようにしています。」 ― Hannu Valtonen、Chief Product Officer 兼共同創業者、[Aiven](https://aiven.io/)

> 「OpenSearch の採用と導入はスムーズで、難しいところはありませんでした。新しい機能をすぐに取り入れ、Graylog プラットフォームを強化できました。」 ― Robert Rhea、CTO、[Graylog](https://www.graylog.org/)

## 今後の予定

OpenSearch は、開発者のための検索・分析スイートになることを目指しています。この目標に向けて、2023 年もさまざまな取り組みを予定しています。

### コンポーネントの分離

OpenSearch Project の開始以来、私たちは多くのコンポーネントを分離する作業を進めてきました。最初のステップとして、プラグイン、ドキュメント、ビルドパイプラインをまとめて含んでいた元のリポジトリを、個別のリポジトリに分割しました。コードを物理的に分けたことで、コンポーネントを論理的に分離する段階に近づきました。

[拡張性プロジェクト (extensibility project)](https://github.com/opensearch-project/OpenSearch/issues/2447) は、3 つの方法でプラグインを分離します。1 つ目に、新しい拡張機能 (extension) 向けに標準 API を提供します。これにより、拡張機能を OpenSearch や OpenSearch Dashboards とは独立してリリースできるようになります (たとえば、拡張機能のバージョン 2.3.1 を OpenSearch 2.4.2 と組み合わせて使えます)。2 つ目に、拡張機能をサンドボックス環境で読み込みます。これにより、OpenSearch サーバーを再起動せずに拡張機能を読み込めるようになります。また、プラグインが OpenSearch と同じ実行環境を共有しなくなるため、セキュリティも向上します。3 つ目に、プラグインを簡単に見つけてインストールできるカタログを作成します。

[OpenSearch Dashboards を OpenSearch から分離する作業](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/3095)も進めています。この作業の 1 つは、異なるバージョンの OpenSearch が動いている場合でも、複数の OpenSearch クラスターに接続できるようにすることです。もう 1 つは、OpenSearch Dashboards を OpenSearch 以外のデータストアにも接続できるようにすることです。2.4 リリースでは Prometheus に接続できるようにし、ダッシュボード上でメトリクスを可視化できるようにしました。

### パフォーマンスの向上とコスト削減

パフォーマンス向上のために力を入れている分野の 1 つがレプリケーションです。セグメントレプリケーション機能を使うと、ドキュメント単位ではなくセグメント単位でレプリケーションを行えます。処理が完了したシャードをそのままコピーするだけなので、レプリカ側で必要な処理が減ります。このレプリケーション方式では、より小さいサイズのノードを使えます。その代わり、ネットワーク帯域をより多く必要とし、レプリケーションのレイテンシがわずかに増えます。

もう 1 つの重点分野が[リモートデータストア](https://github.com/opensearch-project/OpenSearch/issues/1968)です。ローカルのデータに加えて、リモートデータストアもサポートする予定です。この構成では、レプリカノードの translog とセグメントの保存にリモートストアを使います。これにより、ストレージコストを削減でき、コンピューティングとストレージを別々にスケールできます。また、復元ポイントと継続的なバックアップをサポートすることで、データの耐久性も高まります。最終的には、リモートストレージだけでクラスターを立ち上げられるようにすることを目指しています。

### 外部ツールとの連携

検索の分野では、検索結果の関連性を高めるために、2 段目のリランカーを使うのが一般的です。そこで、外部のリランカーとネイティブに連携できるリランキングプラグインを開発しています。外部のランカーの例としては、パーソナライズしたランキングを行う [Metarank](https://github.com/metarank/metarank) があります。連携してほしいランキングサービスがあれば、[GitHub](https://github.com/opensearch-project/search-processor/issues/36) で提案してください。

また、よく使われる多くのデータレイクと連携するためのクライアントライブラリも開発しています。Apache は、OpenSearch のメンテナーである [Andriy Redko](https://github.com/reta) の協力を得て、[OpenSearch 向けの Flink コネクタ](https://github.com/apache/flink-connector-opensearch)をリリースしました。MapReduce のユーザー向けには、[Hadoop 向けのコネクタ](https://github.com/opensearch-project/opensearch-hadoop)も開発しています。どちらもコミュニティから多くの要望が寄せられていたものです。OpenSearch と連携してほしいものがあれば、[こちらから提案してください](https://github.com/opensearch-project/opensearch-clients/issues/new?assignees=&labels=proposal&template=PROPOSAL_TEMPLATE.md&title=%5BPROPOSAL%5D)。

### ツールの拡充

クラスター管理を簡単にするために、2023 年にはいくつかのツールを予定しています。まず、OpenSearch Dashboards のインデックス管理 UI をいくつか改善します。よく使われるクラスター管理操作 (force merge、シャードの reroute、スナップショットなど) の画面を提供し、サイジングやセキュリティなどに関する推奨事項も UI 上で提示します。この画面は今後 Data Prepper などのコンポーネントにも対応させることができ、スタック全体を 1 か所で管理できるようになります。

アップグレードと移行を簡単にする作業も進めています。この作業はまだ初期段階です。アイデアや抱えている課題があれば、[OpenSearch-Migrations リポジトリ](https://github.com/opensearch-project/opensearch-migrations/issues)の issue でフィードバックをお寄せください。

検索については、最近、検索結果を比較するツールを追加しました。このツールを使うと、同じクエリに 2 つの異なる検索方式を適用し、結果を並べて比較できます。現時点ではシンプルなツールですが、検索の関連性を改善するユースケースで大いに役立つ可能性があります。[こちら](https://opensearch.org/docs/latest/search-plugins/search-relevance/index/)から試してみて、ほかにどのような機能があると便利か教えてください。

### まとめ

2023 年は、OpenSearch をさらに使いやすくすることに力を注ぎます。オブザーバビリティプラットフォーム、検索バックエンド、セキュリティ分析スイートのどれを構築する場合でも、OpenSearch が役に立つものであってほしいと考えています。コンポーネントを分離することで、機能をより早くリリースできるようになり、Dashboards で複数のデータストアのデータを可視化できるようになります。セグメントレプリケーションとリモートデータストアを使えば、クラスターのコストを削減しつつ全体のパフォーマンスを高められます。また、新しい連携機能により、すでに導入しているツールと組み合わせて開発できるようになります。ほかにも OpenSearch の使い勝手を良くするアイデアがあれば、[フォーラムにスレッドを立てて](https://forum.opensearch.org/c/feedback/6)お知らせください。みなさんとアイデアについて話し合い、協力しながら、2023 年も OpenSearch コミュニティにとってすばらしい 1 年にしていきたいと考えています。
