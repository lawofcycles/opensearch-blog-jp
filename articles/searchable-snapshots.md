---
title: "[翻訳] OpenSearch 2.7 で searchable snapshots が一般提供になりました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "snapshot", "searchablesnapshots", "objectstorage"]
publication_name: "opensearch"
published: true
published_at: 2023-05-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/searchable-snapshots/

OpenSearch で searchable snapshots (検索可能なスナップショット) が一般提供 (GA) になりました。searchable snapshots を使うと、リモートリポジトリにスナップショットとして保存されたインデックスを、事前にローカルストレージへリストアすることなくリアルタイムに検索できます。必要なインデックスデータは検索リクエストに応じてその都度取得されます。また、取得したデータはローカルストレージにキャッシュされるので、性能が向上します。本記事では、searchable snapshots の設計と実装、性能、今後予定している機能強化について説明します。

## スナップショットを検索に使う

searchable snapshots が登場するまでは、スナップショット内のデータを検索するには、スナップショット全体を OpenSearch クラスターのノードにリストアする必要がありました。そのためにはインフラを増強しなければならず、コストも時間もかかっていました。

searchable snapshots を使えば、OpenSearch クラスター上からスナップショットを直接検索できます。アクセス頻度の低いインデックスをスナップショットとして保存しておけば、事前にクラスターへリストアしなくても検索できます。

searchable snapshots は、よく使われるデータブロックをクラスターノードにキャッシュします。キャッシュには LRU (Least Recently Used) 方式を使い、アクセスされなくなったデータブロックを削除して、現在使われているデータブロックのための領域を空けます。スナップショットからブロック単位でダウンロードしたデータブロックは、クラスターノード上の通常のインデックスと同じ場所に置かれます。つまり、スナップショットからダウンロードしたデータのキャッシュには、ノードのローカルストレージを使います。キャッシュ済みのデータに対する 2 回目以降の検索は、スナップショットからセグメントデータを再ダウンロードせずにノードのローカルストレージ (キャッシュ) から応答するので、速くなります。そのため、Amazon Simple Storage Service (Amazon S3)、Google Cloud Storage、Azure Blob Storage のような低コストのストレージに保存したスナップショットでも、実用的な性能で検索できます。

以下の図に、Amazon S3、Google Cloud Storage、Azure Blob Storage などのリモートストレージを使ってインデックスを作成する流れを示します。

![](/images/searchable-snapshots/a57888a28995.png)

## OpenSearch で searchable snapshots を有効にする

searchable snapshots を有効にする方法は、OpenSearch ドキュメントの[手順](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot/)を参照してください。

## 性能

`stackoverflow` データセットで searchable snapshots へのクエリとローカルインデックスへのクエリの性能を比較したところ、searchable snapshots の初回実行にはローカルインデックスの約 2 倍の時間がかかりました。一方、2 回目以降のクエリでは searchable snapshots がキャッシュ済みのデータを使うため、両者の性能はほぼ同じになりました。

以下の表は、シングルスレッドのテストランナーから Scroll API を使って [`stackoverflow`](https://www.kaggle.com/datasets/stackoverflow/stackoverflow) データセットの約 3,600 万件のドキュメントをスキャンしたときの所要時間 (秒) です。

| | **ローカルインデックス** | **searchable snapshot** |
|---|---|---|
| 初回スキャン | 588 | 1233 |
| 2 回目のスキャン | 590 | 641 |

なお、スナップショットを削除するには、そのスナップショットから作成した searchable snapshot インデックスを先にすべて削除しておく必要があります。

## ベンチマーク

ベンチマークデータは [`nyc_taxi`](https://github.com/topics/nyc-taxi-dataset) データセットで収集しました。以下のベンチマークでは、OpenSearch Benchmark の [nyc_taxis ワークロード](https://github.com/opensearch-project/opensearch-benchmark-workloads/tree/main/nyc_taxis)のウォームアップ回数を 0 に設定し、計測開始時点でキャッシュにデータが入っていない状態にしました。目標スループットは 1 秒あたり 1.5 オペレーションです。`search_clients` は、ホストの CPU コア数に合わせて 16 に設定しました。searchable snapshots のテストは、searchable snapshot インデックスを作成した直後に実施しました。

| | **ローカルインデックス** | **searchable snapshot** |
|---|---|---|
| **スループット (search ops/s)** | | |
| 最小 | 0.45 | 0.05 |
| 平均 | 1.48 | 1.38 |
| 中央値 | 1.50 | 1.45 |
| 最大 | 1.50 | 1.47 |
| **レイテンシ (ms)** | | |
| p50 | 1,065.84 | 1,111.07 |
| p90 | 1,099.68 | 1,162.98 |
| p99 | 1,177.59 | 11,287.20 |
| p99.9 | 2,212.63 | 20,595.50 |
| p100 | 2,212.72 | 20,596.00 |

## searchable snapshots を使う場面

searchable snapshots は、アクセス頻度が低い read-only のデータで、初回アクセス時のレイテンシが問題にならないものに使ってください。たとえばログ分析では、古いデータは更新されず、最新のデータに比べてクエリされる頻度も一般に低いので、searchable snapshots に向いています。

法務や医療などの業界では、データを一定期間保持することが求められます。このような場合、searchable snapshots はスナップショットに保存した過去データを検索するための軽量な仕組みとして使えます。これまでは、古いデータを検索したいときには、そのスナップショットをホットクラスターにリストアして検索できる状態にする方法がありました。今後は、検索速度がそれほど速くない可能性を許容したうえで、searchable snapshots を使ってそのまま検索できます。

## 注意点

searchable snapshots を使う際は、以下の点に注意してください。

- プリフェッチの仕組みがない: 先読みのアルゴリズムがないため、データセグメントに対して明示的に検索が実行されるまでデータは取得されません。そのため、初回の検索は毎回遅くなります。
- スナップショットのデータに対して多くのリソースを消費する検索を実行している間は、インデックス作成など OpenSearch クラスターの他の処理が遅くなる場合があります。

## 今後の予定

searchable snapshots では、以下の機能強化を予定しています。

1. リモートストアインデックス (更新可能なインデックス) に対する検索
2. インテリジェントなプリフェッチ
3. 時間のかかる検索や大規模な検索に対する保護機能 (ホットノードの処理への影響を防ぐ)
4. 検索性能を向上させるための並行検索 (concurrent search)

## searchable snapshots を試す

[OpenSearch 2.7 をダウンロード](https://opensearch.org/downloads.html)して、searchable snapshots を試してみてください。searchable snapshots の詳細については、OpenSearch ドキュメントの [Searchable snapshots](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot/) を参照してください。
