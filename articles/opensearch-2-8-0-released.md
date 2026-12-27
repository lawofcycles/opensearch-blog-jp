---
title: "[翻訳] OpenSearch 2.8 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "searchpipelines", "segmentreplication", "vectorsearch"]
publication_name: "opensearch"
published: true
published_at: 2023-06-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-2-8-0-released/

[OpenSearch 2.8.0](https://www.opensearch.org/downloads.html) がリリースされました。本リリースには、コミュニティで話題になりそうな新機能、機能強化、実験的機能が多数含まれています。機械学習、検索、オブザーバビリティのワークロード向けの新しいツールが加わり、インデックスとデータを管理しやすくする機能強化もいくつか入りました。以下で 2.8.0 の新機能を順に紹介します。

## PPL で複数の OpenSearch クラスタにまたがってデータをクエリする

本リリースでは OpenSearch のオブザーバビリティ向けツールが拡充され、Piped Processing Language (PPL) によるクエリが [クラスタ横断](https://opensearch.org/docs/latest/observing-your-data/cross-cluster-replication/) に対応しました。Observability のログ機能を使って、複数の OpenSearch クラスタに保存されたデータをクエリし、可視化できます。この機能はドメインの境界を越えて動作します。そのため、どの OpenSearch クラスタのどのインデックスのデータでも 1 つの画面からクエリでき、単一のデータソースを扱うときと同じ操作をそのデータに対して行えます。

## インデックス管理作業の簡素化

refresh、flush、キャッシュのクリアといったインデックス操作は、管理者がインデックスを管理するためによく行う作業です。これまで、インデックスやデータストリームの refresh と flush、データストリームのキャッシュのクリアには API を使う必要がありました。本リリースでは、これらの操作を [インデックス管理のユーザーインターフェース](https://opensearch.org/docs/latest/dashboards/im-dashboards/index-management) から実行できるようになりました。最新のデータを検索対象にするためのインデックスの refresh なども、画面上のクリック操作だけで済みます。

2.8.0 では OpenSearch の [Index State Management (ISM)](https://opensearch.org/docs/latest/im-plugin/ism/index/) にも新機能が加わり、時間のかかるインデックス操作について通知を送れるようになりました。reindex、split、shrink などのインデックス操作は、完了まで数分から数時間かかることがあります。これらのジョブが完了したときに自動で通知が届くよう設定できます。通知は OpenSearch Dashboards、コマンドライン、ISM ポリシーのいずれからでも設定できます。

## 実験的機能による検索アプリケーションの拡張

2.8.0 では実験的機能として [検索パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/index/) が利用できます。検索パイプラインを使うと、OpenSearch クラスタ内で検索プロセッサを連結し、クエリの書き換えや検索結果の再ランキングといったコンポーネントを組み込めます。検索アプリケーションの開発者は、複雑な検索プロセッサの連鎖を OpenSearch 内に組み込めるようになり、エンドユーザー側で追加の処理を行う必要がなくなります。本リリースには filter_query、rename_field、script request の 3 つの組み込みプロセッサが含まれています。プロジェクトでは、この機能や、コミュニティにとって有用な他の種類のプロセッサについて、開発者からのフィードバックを求めています。フィードバックは [RFC (Request for Comments)](https://forum.opensearch.org/t/rfc-search-pipelines/12099) にお寄せください。これらのツールは [OpenSearch Playground](https://searchapps.playground.opensearch.org/app/home) でも試せます。

## 既存機能の強化

本リリースでは既存機能にもさまざまな強化が加えられています。更新内容の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.8.0.md) を参照してください。

- OpenSearch 2.7.0 で一般提供 (GA) となった [セグメントレプリケーション](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/) が、本リリースで更新されました。混在バージョンのクラスタに対応し、異なるバージョンの OpenSearch を実行しているノード間でもセグメントをレプリケーションできるようになりました。OpenSearch のアップグレード時にセグメントレプリケーションを使ってダウンタイムを短縮したり、クラスタレベルのデフォルトの [インデックスレプリケーション方式](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/#setting-the-replication-type-on-a-cluster) として選択したりできます。
- OpenSearch 2.7.0 で一般提供となった [searchable snapshot](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot) では、性能が改善されました。searchable snapshot のインデックスに対するクエリは、デフォルトでプライマリシャードに送られるようになりました。これによりキャッシュをより効率よく使えるようになり、クエリのレイテンシーが短くなります。また、1 つ以上のインデックスのファイルキャッシュを API でクリアできるようになりました。
- OpenSearch Dashboards が Node.js 14、16、18 に対応しました。ユーザーはこれらのバージョンから Web アプリケーションの実行環境を選べます。これまでの 2.x 系は Node.js 14 を同梱して配布していましたが、OpenSearch 2.8.0 には Node.js 16 が同梱されています。
- OpenSearch のベクトル検索機能では、k-NN の実装に 2 つの強化が加わりました。1 つ目は [ネイティブメモリの割り当ての最適化](https://github.com/opensearch-project/k-NN/issues/922) で、大規模なワークロードでの安定性が向上します。2 つ目は [Apache Lucene の更新](https://github.com/opensearch-project/k-NN/issues/785) で、k-NN インデックスの書き込み性能が向上します。
- OpenSearch 2.7.0 で本番ワークロード向けにリリースされた OpenSearch Dashboards の [複数データソース](https://opensearch.org/docs/latest/dashboards/discover/multi-data-sources/) のサポートにより、複数の OpenSearch クラスタにまたがるデータソースの管理や、複数の可視化を 1 つのダッシュボードにまとめることなどができるようになっていました。本リリースでは [SigV4 認証タイプ](https://opensearch.org/docs/latest/dashboards/discover/multi-data-sources/) により Amazon OpenSearch Serverless にも対応しました。

## 使ってみる

[最新バージョンの OpenSearch](https://www.opensearch.org/downloads.html) は Download & Get Started ページからダウンロードできます。OpenSearch Dashboards は [OpenSearch Playground](https://playground.opensearch.org/app/home#/) でそのまま試せます。本リリースの詳細は、[プロジェクトのリリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.8.0.md) と [ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.8.0.md) を参照してください。皆さんからのご意見をいつもお待ちしています。本リリースへのフィードバックは [コミュニティフォーラム](https://forum.opensearch.org/) にお寄せください。

*9 月 28 日のご予定はお決まりですか? [OpenSearchCon 2023](https://opensearch.org/OpenSearchCon2023.html) への参加をご検討ください。OpenSearch コミュニティの年次イベントで、OpenSearch エコシステム全体からユーザーと開発者がシアトルに集まります。皆さんもぜひご参加ください。現在、自身の事例を共有してくれる登壇者を募集しています。6 月 16 日まで応募を受け付けている [Call for Presentations](https://opensearch.org/blog/call-for-presentations-bring-your-ideas-to-opensearchcon-2023/) を参照してください。*
