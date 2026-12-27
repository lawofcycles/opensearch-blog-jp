---
title: "[翻訳] OpenSearch 2.5 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dashboards", "observability", "securityanalytics", "jaeger"]
publication_name: "opensearch"
published: true
published_at: 2023-01-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-5-is-live/

OpenSearch 2.5.0 が [ダウンロード](https://opensearch.org/downloads.html) できるようになりました。今年最初のリリースでは中核機能に力を入れており、クラスタ管理の新しい手段や改善に加えて、データへのアクセス、管理、可視化のためのツールが加わりました。これらの機能の多くは土台となるもので、プロジェクトは [2023 年以降も](https://github.com/orgs/opensearch-project/projects/206) これをもとに機能を広げていく予定です。既存ツールの更新も含まれており、Jaeger のスキーマで保存されたデータを使ったトレース分析に対応したほか、Security Analytics が一般提供 (GA) になりました。今回のリリースを使ってみたら、ぜひフィードバックをお寄せください。いただいた声をもとに、これらの機能でコミュニティに何を提供できるかを決めていきます。OpenSearch Dashboards はソフトウェアをダウンロードしなくても [Playground](https://playground.opensearch.org/app/home#/) でいつでも試せます。

## インデックス管理 UI の強化でクラスタ運用を簡単に

これまで、基本的な管理操作や手動での対応には REST API か YML の設定を使う必要がありました。今回のリリースでは [インデックス管理 UI の強化](https://opensearch.org/docs/latest/dashboards/admin-ui-index/index/) をいくつか行い、OpenSearch Dashboards に統一的な管理パネルを用意するための最初の一歩を踏み出しました。新しい画面を使うと、よく行うインデックス操作やデータストリーム操作を簡単に実行できます。インデックス、インデックステンプレート、エイリアスの作成、参照、更新、削除 (CRUD) とマッピングの設定を UI から行えるほか、インデックスの open、close、reindex、shrink、split も UI から実行できます。UI はリクエストを送信する前にインデックスのステータスとデータを検証し、更新前には変更内容を保存済みの設定と比較できます。

![](https://opensearch.org/wp-content/uploads/2024/12/admin-ui.gif)

これにより、クラスタ管理者、特にツールを使い始めたばかりの人や、REST や YML の設定に慣れていない人にとって使いやすくなると考えています。今後は、クラスタの設定、監視、管理などをまとめて扱える統一的な管理パネルに向けて、UI の機能を大幅に増やしていく予定です。UI を拡張していくうえで [優先すべき領域についてのフィードバック](https://github.com/opensearch-project/index-management-dashboards-plugin/issues/284) をお待ちしています。

## OpenSearch Dashboards で Jaeger のトレースデータを分析

OpenSearch Dashboards で、広く使われているオープンソースの [Jaeger](https://www.jaegertracing.io/) が収集したトレースデータを分析できるようになりました。OpenSearch Dashboards の Observability では、OpenSearch に保存された Jaeger のデータを使ってトレースを分析でき、同じ UI の中でトレースデータのソースとして Data Prepper と Jaeger のどちらかを選べます。すでに Jaeger のトレースデータを OpenSearch に保存している場合は、[Trace Analytics](https://opensearch.org/docs/latest/observability-plugin/trace/index/) を使ってエラー率やレイテンシーを分析できます。トレースを絞り込んだり、トレース内の span の詳細を確認したりして、サービスの問題箇所を特定することもできます。詳しくは OpenSearch ドキュメントの [Analyze Jaeger trace data](https://opensearch.org/docs/latest/observability-plugin/trace/trace-analytics-jaeger/) を参照してください。

![](https://opensearch.org/wp-content/uploads/2024/12/Jaeger-traces.gif)

## 複数のデータソースからレイヤー構成のマップを作成

これまでの OpenSearch Dashboards では、マップを作るときに使えるデータソースは 1 つだけで、レイヤーも 1 つに限られていました。今回のリリースから、複数のソースの生データを使って [複数レイヤーのマップ](https://opensearch.org/docs/latest/dashboards/maps) を作成し、レイヤーを操作しながら新しい知見を得られるようになりました。この機能を使うと、異なるインデックスのデータを 1 つの可視化にまとめたり、レイヤーを追加・削除して相関を見つけたり、ズームレベルごとに異なるデータを表示したりできます。マップを作成する人やアナリストは、地理空間データについて新しい角度から問いを立て、答えを見つけられるようになります。

![](https://opensearch.org/wp-content/uploads/2024/12/dashboard-maps-preview.gif)

## Debian 環境に直接デプロイ

[Ubuntu](https://ubuntu.com/) などの Debian 系 Linux ディストリビューションのユーザーから、OpenSearch の Debian 向けディストリビューションがほしいという要望が寄せられていました。今回のリリースでプロジェクト初の [Debian 向けディストリビューション](https://opensearch.org/downloads.html) を提供し、OpenSearch と OpenSearch Dashboards を Debian サーバーに直接デプロイできるようになりました。インストール手順は [OpenSearch ドキュメント](https://opensearch.org/docs/latest/install-and-configure/install-opensearch/debian/) に記載しています。このディストリビューションの構築に大きく貢献してくれた、プロジェクトパートナーの [Graylog](https://www.graylog.org/) をはじめとする OpenSearch コミュニティの皆さんに感謝します。

## インデックス単位でリモートバックストレージを利用

今回のリリースでは、OpenSearch 2.3 で experimental 機能として導入したリモートバックストレージ (remote-backed storage) をもとに、[リモートバックインデックスのリクエスト単位の耐久性](https://opensearch.org/docs/latest/opensearch/remote) を追加しました。この機能を使うと、Amazon Simple Storage Service (Amazon S3)、Azure Blob Storage、Google Cloud Storage、Oracle Cloud Infrastructure (OCI) Object Storage を使って、インデックス単位でリモートバックストレージを利用できます。クラウドを使ったバックアップと復元によってデータの耐久性が高まるので、ぜひ試してみてください。お使いのクラスタでどう動作したかについての [フィードバック](https://github.com/opensearch-project/OpenSearch/issues/4576) をお待ちしています。なお、experimental 機能は本番環境以外で使うことを推奨しています。

## 既存機能の強化

今回のリリースには、既存機能の強化も多数含まれています。更新内容の一覧は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.5.0.md) を参照してください。

- 2.4.0 で experimental 機能として導入した OpenSearch と OpenSearch Dashboards 向けの [Security Analytics](https://opensearch.org/docs/latest/security-analytics/index/) が一般提供になり、本番ワークロードで使えるようになりました。Security Analytics には 2,000 以上の [Sigma セキュリティルール](https://github.com/SigmaHQ/sigma) があらかじめ用意されており、Windows、Netflow、DNS、AWS CloudTrail など複数のログソースに対応しています。運用に支障が出る前に潜在的なセキュリティ脅威を監視し、検出するためのさまざまなツールを備えています。
- OpenSearch 2.4.0 では、ユーザーが独自のテキスト埋め込み用機械学習 (ML) モデルをアップロードできる experimental 機能として [model-serving framework](https://opensearch.org/docs/latest/ml-commons-plugin/model-serving-framework/) を導入しました。OpenSearch 2.5.0 では、CUDA 対応 GPU を使える ML ノード上で ML モデルを実行できるようになりました。これにより価格性能比が改善し、セマンティック検索のクエリを支える深層学習モデルの推論レイテンシーを短縮できる可能性があります。
- OpenSearch のユーザーは [インデックスロールアップ](https://opensearch.org/docs/latest/im-plugin/index-rollups/index/) を使って、古い時系列データを集計済みのインデックスに圧縮しています。データの粒度を粗くすることで、ストレージコストと性能を改善できる可能性があります。今回のリリースでは、ロールアップインデックスの検索に使える [クエリの種類](https://opensearch.org/docs/latest/opensearch/query-dsl/full-text/) に [query string クエリ](https://opensearch.org/docs/latest/im-plugin/index-rollups/index/#query-string-queries) が加わり、目的のデータを探しやすくなりました。
- これまで OpenSearch が管理者に示すヘルス状態は、クラスタ全体のものだけでした。今回のリリースでは、[シャード割り当ての awareness](https://opensearch.org/docs/2.0/opensearch/cluster/#advanced-step-6-configure-shard-allocation-awareness-or-forced-awareness) を設定している場合に、awareness 属性の単位でクラスタのヘルス状態を確認できるようになりました。

## OpenSearch 2.5 を使ってみる

OpenSearch 2.5.0 は [こちらからダウンロード](https://opensearch.org/downloads.html) できます。OpenSearch Dashboards は [Playground](https://playground.opensearch.org/app/home) で実際に試せます。今回のリリースの詳細は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.5.0.md) と [ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.5.0.md) を参照してください。OpenSearch の詳細は [OpenSearch ドキュメント](https://opensearch.org/docs/latest) を参照してください。

今回のリリースについてのご意見を [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。
