---
title: "[翻訳] OpenSearch 2.6 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "security", "dashboards"]
publication_name: "opensearch"
published: true
published_at: 2023-02-28
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-opensearch-2-6/

OpenSearch 2.6.0 がリリースされました。今回のリリースでは OpenTelemetry の標準に沿った新しいデータスキーマが導入され、分析とオブザーバビリティのユースケースで今後さまざまな機能を実現するための土台ができました。ほかにも、インデックス管理の改善、セキュリティ分析ワークロードにおける脅威検出の強化、可視化ツールや機械学習 (ML) モデルなどへの機能追加が含まれています。以下でプロジェクトに加わった最新の機能を紹介します。新しいディストリビューションは [ダウンロード](https://www.opensearch.org/downloads.html) ページから入手できます。OpenSearch Dashboards はダウンロードしなくても [Playground](https://playground.opensearch.org/app/home#/) でいつでも試せます。

## OpenSearch のシンプルなスキーマでデータソースを活用

OpenSearch は分析と [オブザーバビリティ](https://opensearch.org/docs/latest/observing-your-data/index/) のユースケースに向けた機能を増やし続けています。その中で、ユーザーやコミュニティパートナーから、さまざまなソースから集めたメトリクス、トレース、ログのような非構造化データに標準的な方法でアクセスできるようにしたいという声が上がっていました。これに応えるため、OpenSearch 2.6.0 では OpenSearch 共通の統一データスキーマとして [Simple Schema for Observability](https://opensearch.org/docs/latest/observing-your-data/sso/) を導入しました。

このスキーマは、ログ、トレース、メトリクスといった分析とオブザーバビリティの主要なシグナルについて、[OpenTelemetry](https://opentelemetry.io/) の標準に準拠した構造化された定義を提供します。バージョン 2.6.0 では概念実証 (proof of concept) として、コミュニティのコントリビューターとの連携に基づく、すぐに使えるオブザーバビリティ用ダッシュボードを公開しています。この概念実証では、Calyptia の [Fluent Bit](https://fluentbit.io/) で [NGINX](https://www.nginx.com/) のログデータを扱い、ダッシュボードのコンテンツは [WorldTechIT](https://wtit.com/) が提供しています。コミュニティの皆さんにはこれを使ってスキーマを試し、フィードバックや今後開発してほしいダッシュボードの種類を寄せていただければと考えています。この概念実証は [OpenSearch Playground](https://observability.playground.opensearch.org/app/dashboards#/list?_g=(filters:!()),refreshInterval:(pause:!t,value:0),time:(from:now-15m,to:now)) ですぐに試せます。自分の環境で始める場合は [こちらのチュートリアル](https://github.com/opensearch-project/observability/blob/f96d5234ae24f9251796eab48c04ca123de0cea7/integrations/nginx/samples/preloaded/README.md) を参照してください。

新しいスキーマにより、コミュニティはデータパイプライン全体で共通の標準とフォーマットを前提にして、定義済みのダッシュボードや設定といった豊富な機能を作れるようになります。これは、テレメトリデータの取り込み、抽出、集約や、監視対象システムからの知見の発見を支えるさまざまな機能を実現するための重要な一歩です。この [RFC (request for comments)](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/3412) でコミュニティからのフィードバックをお待ちしています。

## インデックス管理ツールでクラスタ管理を簡単に

OpenSearch 2.6.0 では、クラスタ管理を簡単にする機能が追加されました。[2.5.0 リリース](https://opensearch.org/blog/opensearch-2-5-is-live/) で導入した [インデックス管理](https://opensearch.org/docs/latest/dashboards/im-dashboards/index/) UI を拡張し、[データストリーム](https://opensearch.org/docs/latest/opensearch/data-streams/) の作成、表示、管理を UI から直接行えるようになりました。また、OpenSearch の管理者は、インデックスやデータストリームの手動ロールオーバーや force merge も UI から実行できます。これにより OpenSearch クラスタの管理と保守を効率よく進められます。

![](https://opensearch.org/wp-content/uploads/2024/12/2.6_force_merge-2.gif)

## Security Analytics で脅威検出を強化

今回のリリースでは、[Security Analytics](https://opensearch.org/docs/latest/security-analytics/index/) の脅威検出機能も強化されました。OpenSearch 2.6.0 で脅威検出器 (threat detector) を作成するとき、単一のソースだけでなく [複数のインデックスやインデックスパターン](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/detectors-config/#step-1-define-a-detector) を使えるようになりました。脅威検出の対象として新たに 5 種類のログタイプが加わり、合計 13 種類になりました。追加されたのは Google Workspace のログ、GitHub Actions、Microsoft 365 のログ、Okta のイベント、Microsoft Azure のログです。さらに、多くの検出器タイプで、監視対象のログを可視化するためのダッシュボードが最初から用意されるようになりました。また、セキュリティの検出結果 (finding) が生成された時刻の前後のドキュメントをワンクリックで表示できるようになりました。これはセキュリティログの中にある、より大きな傾向を見つけるのに役立ちます。

## ML モデルの配置場所とステータスを確認

バージョン 2.6.0 には、experimental 機能として新しい ML の [モデルヘルスダッシュボード](https://opensearch.org/docs/latest/ml-commons-plugin/ml-dashboard/) が含まれています。このダッシュボードでは、クラスタ内の ML モデルがどこに配置されているかとそのステータスを確認できます。今後のリリースでも ML Commons の UI の開発を続け、セマンティック検索のデプロイやその他の ML ワークロードの管理を簡単にしていく予定です。

## OpenSearch Dashboards にマップを追加

プロジェクトでは、地理データの入力と可視化に関する改善を続けています。今回のリリースでは、OpenSearch Dashboards の [ダッシュボードパネルにマップを追加](https://opensearch.org/docs/latest/dashboards/visualize/maps/) できるようになりました。これまでマップは Maps プラグインの中でしか作成・表示できませんでしたが、今後は Dashboards の画面から離れずに、マップを使った可視化や分析を行えます。

![](https://opensearch.org/wp-content/uploads/2024/12/Embed_maps_to_dashboard.gif)

## ダッシュボードから直接レポートを生成

OpenSearch 2.6.0 は、プロジェクトのリリースサイクルとは別に今月公開された [OpenSearch Reporting CLI](https://opensearch.org/blog/whatsnew-reporting-cli/) に対応しています。この新しい CLI を使うと、OpenSearch Dashboards からレポートをプログラムで生成してダウンロードできます。Reporting CLI では PDF、PNG、CSV 形式のレポートを作成し、ファイルとして下流のメッセージングシステムに配信できます。使い始めるには [ドキュメント](https://opensearch.org/docs/latest/dashboards/reporting-cli/rep-cli-index/) を参照してください。

## トラフィックの急増から自動的に保護

OpenSearch は [search backpressure](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/search-backpressure/) の仕組みを使って、リソースを大量に消費する検索リクエストを特定し、ノードへのトラフィックがリソースの上限を超えたときにそのリクエストをキャンセルします。今回のリリースから、コーディネーターノードのレベルでもクエリをキャンセルできるようになりました。これにより、少数の重いクエリが原因で起こるトラフィックの急増から、より効率よくクラスタを保護できます。

## SigV4 でデータソースを認証

OpenSearch Dashboards から [複数のデータソースを追加](https://opensearch.org/docs/latest/dashboards/discover/multi-data-sources/) する機能は 2.6.0 でも experimental 機能のままです。ただし今回のリリースで、データソースのドメインに接続する際のリクエスト認証方式として [AWS Signature Version 4](https://docs.aws.amazon.com/AmazonS3/latest/API/sig-v4-authenticating-requests.html) (AWS SigV4) がサポートされました。これにより、AWS Identity and Access Management (IAM) 認証を有効にした Amazon OpenSearch Service のドメインなどにも接続できます。

## はじめよう

OpenSearch の最新バージョンは [こちら](https://www.opensearch.org/downloads.html) からダウンロードできます。OpenSearch Dashboards は [Playground](https://playground.opensearch.org/app/home#/) で実際に動かして試せます。今回のリリースの詳細は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.6.0.md) と [ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.6.0.md) を参照してください。今回のリリースへのフィードバックは [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。
