---
title: "[翻訳] OpenSearch 2.1 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "snapshot", "aggregation", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2022-07-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-1-is-available-now/

OpenSearch 2.1 の [ダウンロード](https://opensearch.org/downloads.html) が始まりました。今回のリリースには、検索、分析、オブザーバビリティの用途でパフォーマンスを高め、機能を広げる新機能と大きな改善が含まれています。OpenSearch 2.1 では、OpenSearch コミュニティから繰り返し要望が寄せられていた機能をいくつも提供します。機械学習 (ML) ワークロードを大規模に実行するための専用ノードタイプ、データ保護機能の強化、より柔軟な検索オプション、ユーザーインターフェースの改良などです。

今回のリリースは、先日公開した [OpenSearch 2.0](https://opensearch.org/blog/releases/2022/05/opensearch-2-0-is-now-available/) をベースにしています。OpenSearch 2.0 では Lucene 9 への対応による新機能とパフォーマンス改善、ML ツールの拡充、新しいモニタリング機能と通知機能などを提供しました。

バージョン 2.1 の変更点の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.1.0.md) を参照してください。本記事では主な機能を紹介します。

## ML ワークロード専用のリソース

[OpenSearch 1.3](https://opensearch.org/blog/releases/2022/03/launch-announcement-1-3-0/) で ML Commons プラグインを公開して以来、OpenSearch を使って自分のデータで大規模な ML モデルを学習・デプロイするユーザーが増えています。ML Commons を使うこうしたワークロードは多くの処理リソースを必要とします。そのため、データノードに分散して実行すると、検索やデータ取り込みといった重要なタスクのパフォーマンスを下げるおそれがありました。

ユーザーからは、ML タスクを本番のインデックスから切り離したいという声が寄せられていました。今回追加した [ML ノード](https://github.com/opensearch-project/ml-commons/issues/79) を使うと、ML ワークロードを実行する専用のノードタイプを構成できます。クラスタのパフォーマンスへの影響を気にせずに、ML モデルを好きなだけ大きくできます。専用の ML ノードの構成は簡単です。ノードを必要な仕様で構成し、YAML ファイルでクラスタに追加します。

## Snapshot Management によるスナップショットの自動化

OpenSearch には、クラスタのインデックスと状態をバックアップ・リストアするための [スナップショット](https://opensearch.org/docs/latest/opensearch/snapshots/index/) 機能があります。これまでのバージョンでは、スナップショットを手動で管理するか、外部の管理ツールを使う必要がありました。コミュニティからは、OpenSearch の中で完結して管理できる自動化の仕組みを求める声が多く寄せられていました。

2.1 では、[Index Management (IM) プラグイン](https://opensearch.org/docs/latest/im-plugin/index/) の [Snapshot Management 機能](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-management/) で、スナップショットを自動化して管理できるようになりました。時間ベースの Snapshot Management ポリシーを作成し、インデックスのグループに対してスナップショットを作成する間隔やスケジュールを指定できます。保持するスナップショットの数と保持期間も定義できます。また、OpenSearch Dashboards の UI から、すべてのスナップショットとスナップショットポリシーを簡単に管理できます。

![](https://opensearch.org/wp-content/uploads/2024/12/snapshot-management_80.gif)

2.1 リリースでは、このほかにも multi-terms aggregation、ユーザーインターフェースの更新、地図のズームレベルの拡大といった注目すべき改善があります。

**Multi-terms aggregation** を使うと、複数の term ソースから動的にバケットを作成し、指定した順序で上位の結果を返せます。たとえば、直近 1,000 件のドキュメントを対象に、平均 CPU 使用率が 90% を超えるサーバーの数を拠点ごとに集計し、多い順に並べる分析が考えられます。これまでこの種の検索は OpenSearch Dashboards でしか実行できませんでした。2.1 では [multi-terms aggregation](https://github.com/opensearch-project/OpenSearch/issues/1629) が OpenSearch 本体の機能になりました。検索の負荷を関係するすべての OpenSearch ノードに分散し、指定したデータだけをダッシュボードに返すので、効率よく処理できます。

**ユーザーインターフェースの更新** では、[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/1583) 全体でヘッダーとメニューのデザインと構成を見直しました。画面の領域を節約し、ナビゲーションを簡単にするとともに、カスタムメニューをより柔軟に整理できるようにしています。

**ズームレベルの拡大** により、OpenSearch Dashboards のユーザーは地図をより詳しく表示できます。既存のラスタタイルで、地図を最大 14 倍までズームできるようになりました (従来は 10 倍)。[この改善](https://github.com/opensearch-project/maps/issues/4) は OpenSearch Dashboards のすべてのバージョンで利用できます。変更は地図サーバー側のバックエンドで有効化されているため、クラスタをアップグレードする必要はありません。

最後に、OpenSearch を使って開発する人々に大きな影響を与える機能について、フィードバックやコントリビューションを寄せてくださった OpenSearch コミュニティの皆さんに心から感謝します。2.x リリースラインの [ロードマップ](https://github.com/orgs/opensearch-project/projects/206) では、2022 年 8 月の OpenSearch 2.2 を皮切りに、今後も新しい機能を提供していきます。2.2 では、セキュリティ分析、リアルタイムのオブザーバビリティツール、異常検出、メモリ管理などの大きな更新を予定しています。いつもどおり、[コミュニティミーティング](https://www.meetup.com/OpenSearch/)、[フォーラム](https://forum.opensearch.org/)、[GitHub リポジトリ](https://github.com/opensearch-project) を通じて、OpenSearch コミュニティにぜひご意見をお寄せください。

## 使ってみる

OpenSearch 2.1 は [こちらからダウンロード](https://opensearch.org/downloads.html) できます。使い始める際は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.1.0.md) と最新の [ドキュメント](https://opensearch.org/docs/latest) を確認してください。
