---
title: "[翻訳] OpenSearch 2.0 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "lucene", "alerting", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2022-05-26
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-0-is-now-available/

OpenSearch 2.0 の一般提供を開始しました。このリリースには OpenSearch コミュニティ全体から寄せられたフィードバックとコントリビューションが取り込まれており、多くの新機能と性能改善が含まれています。開発者が革新的なソリューションを作るときに頼れる機能、使いやすさ、オープンソースならではの柔軟性を備えた分散検索・分析ツールセットを作るために、コミュニティの皆さんが協力してくださったことに感謝します。

ここでは、OpenSearch 2.0 で使えるようになった新機能と改善点の一部を紹介します。すべての変更点は[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.0.0.md)を参照してください。

## Lucene 9.1

2.0 リリースで、OpenSearch は Lucene 9.1 にアップグレードしました ([Lucene 9.1 のドキュメント](https://lucene.apache.org/core/9_1_0/index.html))。最新の Lucene に移行したことで、このリリースでいくつもの改善が入り、今後のリリースでもさらに恩恵が得られます。2.0 では、このアップグレードによって次の改善が加わりました。

- **性能の最適化**: Lucene 9.1 では、多次元ポイントのインデックス作成が [10〜15% 高速化](https://lucene.apache.org/core/corenews.html#apache-lucenetm-900-available)され、ポイントとしてインデックスされたフィールドでのソートは[数倍高速](https://lucene.apache.org/core/corenews.html#apache-lucenetm-900-available)になりました。Lucene 9 の ConcurrentMergeScheduler は高速な I/O を前提とするようになりました。これまではシステムが最新の I/O を備えているかどうかをヒューリスティックで判定しており、判定を誤るケースがありました。そうしたケースではインデックス作成速度が向上する見込みです。また、Lucene 9 ではすべてのファイル形式のバイト順がビッグエンディアンからリトルエンディアンに変わり、[ポスティングリストのデコードが高速化](https://issues.apache.org/jira/browse/LUCENE-9027)されました。
- **Java Jigsaw モジュールのサポート**: バージョン 9.1 から、Lucene の JAR はモジュール記述子と依存関係の情報を持つ正式な Java モジュールになりました。これは、ツールセットをよりモジュール化し拡張しやすくするという OpenSearch の継続的な取り組みとも方向性が一致しています。

## ドキュメントレベルのアラート

**ドキュメントレベルのアラート** ([GitHub issue](https://github.com/opensearch-project/alerting/issues/238)) を使うと、ドキュメントごとにアラートを生成するモニターを作成できます。このモニターはセキュリティ検知でよく使われるもので、OpenSearch に既にあるクエリレベルとバケットレベルのアラートモニターと同様の方式で動作します。クエリレベルとバケットレベルのアラートはデータを集約した結果を対象にしますが、ドキュメントレベルのアラートはインデックス内の各ドキュメントに対してアラートを発行できます。そのため、モニターのアラートを発生させたドキュメントやレコードを特定でき、タイムスタンプに基づく監視で生じる取りこぼしや重複も避けられます。

![](https://opensearch.org/wp-content/uploads/2024/12/docLevelMonitor.gif)

## 通知

新しい **Notifications プラグイン** ([GitHub issue](https://github.com/opensearch-project/notifications/issues/181)) は、OpenSearch に統一された通知の仕組みを追加します。これまでは通知チャネルをプラグインごとに個別に設定・管理する必要がありましたが、バージョン 2.0 からは Notifications プラグインで、対象となる OpenSearch プラグインの通知を 1 か所で設定・管理できます。たとえば、Alerting プラグインの通知を管理するだけでなく、[Index State Management](https://opensearch.org/docs/latest/im-plugin/ism/index/) (ISM) プラグインでスケジュールされたアクションが完了したときにも通知を送れます。

![](/images/opensearch-2-0-is-now-available/245dd094bcfd.gif)

## ML Commons のアップグレード

バージョン 1.3 で導入された **ML Commons プラグイン** ([GitHub リポジトリ](https://github.com/opensearch-project/ml-commons)) に、バージョン 2.0 で 2 つの新しいアルゴリズムが加わりました。ML Commons は、OpenSearch の機械学習 (ML) 機能を新たなワークロードに広げ、ML 機能を作る手間を減らし、ML 処理の計算、リソース管理、セキュリティを一元化するためのプラグインです。新たに追加された線形回帰 (linear regression) と localization のアルゴリズムは、既存の k-means と [Random Cut Forest](https://opensearch.org/blog/odfe-updates/2019/11/random-cut-forests/) に加わり、ML モデルの構築と学習のための幅広い基盤になります。線形回帰は、予測分析向けの ML モデルの開発を簡単にすることを目的としています。localization は、検出された異常やイベントの主な要因を明らかにするアルゴリズムです。これを使えば、異常の要因を特定する ML 手法の開発にすぐ取りかかれ、根本原因分析などのユースケースでの分析と可視化に役立てられます。

## 包括的でない用語の置き換え

このリリースでは、OpenSearch 全体で包括的でない用語 (master、blacklist など) を包括的な用語 (cluster manager、allowlist など) に置き換えました ([GitHub issue](https://github.com/opensearch-project/OpenSearch/issues/2589))。

## RPM パッケージマネージャー

バージョン 1.3.2 に続き、バージョン 2.0 でも **RPM パッケージマネージャー**向けのディストリビューションを提供します ([GitHub issue](https://github.com/opensearch-project/opensearch-build/issues/27))。これにより、Red Hat 系の Linux ディストリビューションに OpenSearch を簡単にインストールできます。対応する Linux のバージョンは[こちら](https://opensearch.org/docs/latest/opensearch/install/compatibility/)を参照してください。

## 互換性のない変更と既存バージョンのサポート継続

OpenSearch はセマンティックバージョニング ([SemVer](https://semver.org/)) に従っているため、互換性のない変更 (breaking change) は今回のようなメジャーバージョンのリリースにしか含めません。バージョン 2.0 の互換性のない変更には、上で紹介した Lucene のアップグレードや包括的な用語への置き換えのほか、Notifications プラグインの追加に伴う Destination API の変更などがあります。バージョン 2.0 の互換性のない変更の一覧は[ドキュメント](https://github.com/opensearch-project/OpenSearch/issues/2480)を参照してください。

なお、OpenSearch 1.x のリリースラインは引き続きサポートします。非推奨化とサポート期間の詳細は [FAQ の 3.28 節](https://opensearch.org/faq#q3.28)を参照してください。

## プロジェクトへのコントリビューション

皆さんの意見とコントリビューションは OpenSearch プロジェクトに大きな影響を与えています。Lucene のアップグレードから新しいプラグイン、ML 機能の強化まで、このリリースには OpenSearch コミュニティからの貴重なコントリビューションが数多く含まれています。OpenSearch 2.0 にコントリビュートしてくださったすべての方に深く感謝します。

さらに詳しく知りたい方、具体的な質問がある方、フィードバックを寄せたい方は、[OpenSearch.org](https://opensearch.org/) にアクセスするか、GitHub の [OpenSearch](https://github.com/opensearch-project/OpenSearch/issues) または [OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues) で issue を作成するか、[フォーラム](https://forum.opensearch.org/)に投稿してください。定期的に開催している[コミュニティミーティング](https://www.meetup.com/OpenSearch/)でも、毎回最新情報の共有と質疑応答の時間を設けています。

ほとんどの種類のコントリビューションは、issue を作成するところから始まります。すぐに参加したい方は、「help wanted」ラベルの付いた issue を探してみてください。

## OpenSearch 2.0 を使い始める

OpenSearch 2.0 は[こちら](https://opensearch.org/versions/opensearch-2-0-0.html)からダウンロードできます。使い始める際は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.0.0.md)と更新された[ドキュメント](https://opensearch.org/docs/2.0/)もあわせて参照してください。
