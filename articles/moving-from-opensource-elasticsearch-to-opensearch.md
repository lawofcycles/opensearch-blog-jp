---
title: "[翻訳] オープンソース版 Elasticsearch から OpenSearch への移行"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "migration"]
publication_name: "opensearch"
published: true
published_at: 2021-10-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/moving-from-opensource-elasticsearch-to-opensearch/

*本記事は 2022 年 11 月 16 日に技術的な正確性を保つために更新されています。*

オープンソース版 Elasticsearch から OpenSearch へのアップグレード手順は、現在使っている Elasticsearch のバージョン、インストール方法、許容できるダウンタイム、コストをどこまで重視するかによって変わります。本記事では、あらゆる状況に合わせた推奨手順を示すのではなく、アップグレードの大まかな進め方を説明します。

本記事は、アップグレード手順を最新の内容に更新したものです。

## オープンソース版 Elasticsearch から OpenSearch へのアップグレードとは

ここでいう *アップグレード* とは、クラスタを新しいメジャーバージョン、または現在のメジャーバージョンの最新マイナーバージョンに移行することです。メジャーバージョンのアップグレードには互換性のない変更 (breaking changes) が含まれるため、推奨される移行パスに従って進める必要があります。マイナーバージョンのアップグレードは比較的簡単です。

Elasticsearch から OpenSearch にアップグレードすると、設定とインデックスは次のように移行されます。

- クラスタ設定: 新しいクラスタでサポートされている動的設定はすべて移行され、非推奨になった設定はアーカイブされます。
- インデックス: 互換性のあるインデックス (つまり、すべてのデータ) は、新しいバージョンのソフトウェアから読み書きできます。

`opensearch.yml` や `elasticsearch.yml` ファイルで定義した静的設定は、アップグレード時に自動では移行されません。OpenSearch の各バージョンには [`opensearch-upgrade`](https://opensearch.org/docs/latest/upgrade-to/upgrade-to/#upgrade-tool) ツールが同梱されています。このツールは Elasticsearch クラスタに接続し、`elasticsearch.yml` に定義されたクラスタの静的設定を `opensearch.yml` に自動で移行します。秘密情報を Elasticsearch の keystore に保存している場合も、`opensearch-upgrade` ツールで移行を自動化できます。

## アップグレードの準備

オープンソース版 Elasticsearch、または OpenSearch の古いマイナーバージョンを使っていて、OpenSearch の最新バージョンにアップグレードしたい場合は、以下の作業が必要です。

まず、既存クラスタのスナップショットを取得してデータをバックアップします。手順は [Upgrade to OpenSearch](https://opensearch.org/docs/latest/upgrade-to/index/) を参照してください。

次に、既存クラスタと移行先のバージョンの間で互換性があるかを確認します。OpenSearch は、オープンソース版 Elasticsearch の最終バージョンである 7.10.2 からフォークしたものです。

- インデックスは、現在のメジャーバージョンと 1 つ前のメジャーバージョンとの間で互換性があります (OpenSearch 1.x 以降は、オープンソース版 Elasticsearch 6.x と 7.x で作成したインデックスを読み書きできます)。
- ワイヤー互換性 (ノード間通信の互換性) は、すべてのメジャーバージョンと、最新メジャーバージョンのマイナーバージョンとの間で保たれています。OpenSearch 1.x 以降は、オープンソース版 Elasticsearch 6.8.x と 7.x のクラスタに参加できます。

オープンソース版 Elasticsearch 6.x より前に作成したインデックスは、クラスタを OpenSearch にアップグレードする前に再インデックスするか削除する必要があります。互換性のないインデックスが残っていると、クラスタは起動に失敗します。

6.x より前のバージョンで作成したインデックスのデータを新しいバージョンに移行するには、[Reindex API](https://opensearch.org/docs/latest/api-reference/document-apis/reindex/) を使います。例を以下に示します。

```json
POST /_reindex
{
   "source":{
      "index":"my-old-index"
   },
   "dest":{
      "index":"my-new-index"
   }
}
```

最後に、[OpenSearch のダウンロードページ](https://opensearch.org/downloads.html) から最新バージョンの OpenSearch をダウンロードします。インストール方法は [Install and Configure OpenSearch](https://opensearch.org/docs/latest/opensearch/install/index/) を参照してください。

[以前の記事](https://opensearch.org/blog/technical-posts/2021/07/how-to-upgrade-from-opendistro-to-opensearch/) で説明したとおり、Open Distro はオープンソース版 Elasticsearch をベースにしているため、アップグレードパスも同じです。選んだパスの手順に沿ってクラスタをアップグレードしてください。

## オープンソース版 Elasticsearch から OpenSearch へのサポートマトリクス

| オープンソース版 Elasticsearch | 推奨されるアップグレードパス |
|---|---|
| 7.0 〜 7.10.2 | OpenSearch 1.x へリスタートアップグレードまたはローリングアップグレード |
| 6.8 | 7.10.2 へリスタートアップグレードまたはローリングアップグレード |
| 6.0 〜 6.7 | 6.8 へリスタートアップグレードまたはローリングアップグレード |
| 5.6 | 6.8 へリスタートアップグレードまたはローリングアップグレード |
| 5.0 〜 5.5 | 5.6 へリスタートアップグレードまたはローリングアップグレード |

## クライアントとツール

Beats、Logstash、Fluentd、Fluent Bit などのツールを引き続き使いたい場合は、[Agents and Ingestion Tools](https://opensearch.org/docs/latest/clients/agents-and-ingestion-tools/index/) を参照してください。一部のクライアントやツールにはバージョンチェックが組み込まれており、そのままでは動作しません。OpenSearch はこの問題への暫定的な対処として互換性フラグを用意しており、このフラグを有効にするとバージョンとして 7.10.2 を返します。有効にするには、クラスタ設定を次のように変更します。

```json
PUT _cluster/settings
{
  "persistent": {
    "compatibility": {
      "override_main_response_version": true
    }
  }
}
```

OpenSearch は、Python、NodeJS、Go など主要なプログラミング言語向けの [クライアント](https://opensearch.org/docs/latest/clients/index/) も提供しています。

## おわりに

オープンソース版 Elasticsearch から OpenSearch への移行に必要な情報は以上です。これをもとに、ワークロードに合ったパスを選んでください。繰り返しになりますが、アップグレードを始める前に必ずバックアップを取得してください。
