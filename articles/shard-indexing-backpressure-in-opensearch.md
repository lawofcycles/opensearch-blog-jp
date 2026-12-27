---
title: "[翻訳] OpenSearch のシャードインデックスバックプレッシャー"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "indexing", "backpressure", "reliability"]
publication_name: "opensearch"
published: true
published_at: 2022-02-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/shard-indexing-backpressure-in-opensearch/

本記事では、OpenSearch 1.2.0 でリリースされた Shard Indexing Backpressure (シャードインデックスバックプレッシャー) 機能を詳しく紹介し、この機能がクラスタの信頼性をどのように高めるかを説明します。OpenSearch では `_bulk` などのインデックス API でクラスタにデータを書き込みます。書き込まれたデータは複数のデータノード上の複数のシャードに分散されます。しかし、クラスタ構成やシャード戦略が最適でない場合や、トラフィックの急増、ノードのリソース不足などのさまざまな理由で、インデックスリクエストの性能が低下することがあります。こうした問題は、ノード数の多い大規模クラスタやシャード数の多いインデックスほど深刻になります。性能が落ちるだけでなく、メモリ不足エラーや長いガベージコレクション (GC) の停止、スループットの低下が起き、データノード全体の可用性にも影響します。その結果、ノードは本来の処理をこなせなくなります。さらに、有効なバックプレッシャーがないと、ノードの離脱が連鎖的に広がり、クラスタ全体が危険にさらされます。

Indexing Backpressure は、こうした問題にリアルタイムで対処する仕組みです。特に、大量のデータを扱い、高いスループットが求められるマルチノードクラスタを対象にしています。Indexing Backpressure は、性能のしきい値を超えたときに、インデックスリクエストを選択的に破棄 (ロードシェディング) します。たとえば、クラスタ内で処理が止まったリクエストが多すぎる場合や、実行時間が長すぎるリクエストがある場合に、Indexing Backpressure が動作します。これにより、クラスタをこの種の連鎖的な障害から守れるだけでなく、影響を受けている経路だけを切り離すので、クラスタはそれ以外の処理を通常どおり続けられます。Indexing Backpressure はバックグラウンドでシャードごとの性能をリアルタイムに追跡し、動的なしきい値と比較します。あるシャードやノードが過負荷に陥り、クラスタ内の他のシャードやノードについていけなくなると、Indexing Backpressure はシャードリクエスト単位で適切なタイミングで拒否を判断します。これにより、障害の拡大を防ぎつつ、リクエストを公平に実行できます。

## Shard Indexing Backpressure による保護とは何か、なぜ重要なのか

現在の OpenSearch には、bulk インデックスリクエストによってデータノードが停止するのを防ぐ制御の仕組みがいくつかあります。具体的には、キューによる拒否、サーキットブレーカー、インデックストラフィックに対するノード単位のメモリ上限です。しかし、これらの仕組みはいずれも静的で、問題が起きてから反応するものです。

- **スレッドプールのキューサイズ**は静的な値で、リアルタイムに動的に変化しません。また、キューに入るリクエストごとにリソースの消費量は異なります。
- **サーキットブレーカー**はメモリ使用量をリアルタイムに追跡できますが、ほとんどのサーキットブレーカーは公平性を考慮せず、リクエストが必要とするリソースも区別せずに一律でリクエストを拒否します。
- **ノード単位の Indexing Pressure 上限**の仕組みは、ノードにあらかじめ設定した静的な上限に基づいて、過剰なインデックスリクエストを拒否します。サーキットブレーカーと同様に一律の拒否になります。

そのため、より細かい粒度、つまりシャードリクエスト単位で賢く拒否する仕組みが必要です。この仕組みがあれば、クラスタの性能低下の根本原因 (遅いインデックスリクエストや止まったインデックスタスク) を特定しやすくなります。問題を検出したら、過負荷のノードから健全なノードへ負荷を移すように、バックプレッシャーを適切に伝える必要があります。そうすれば、健全なノードはリクエストを処理する際に、バックオフや早期打ち切り (ショートサーキット) をより適切に判断できます。

## この機能による解決方法

Shard Level Indexing Backpressure は、クラスタ内で止まったリクエストや遅いリクエストが多すぎて主要な性能しきい値を超えたときに、インデックスリクエストを動的に拒否します。これにより、以下の原因から生じる障害の連鎖にクラスタ内のノードが巻き込まれるのを防ぎます。

1. **性能の低下:** 設定の変更、リソースの競合、ポイズンピルリクエスト (処理するとノードに障害を起こすリクエスト) などが原因で、シャードのインデックス性能が時間とともに低下します。
2. **遅いノード:** ディスクやネットワークボリュームなどのハードウェアの劣化や、スレッドプールのブロック、ミューテックスロックなどのソフトウェアのバグが原因で、データノード全体が遅くなります。
3. **止まったリクエスト (ブラックホール):** 下流のノードが遅いため、リクエストがいつまでも止まったままになり、応答が返ってきません。それにもかかわらず、上流のノードは処理できる速度よりも速くリクエストを受け付け続けます。
4. **トラフィックの急増:** トラフィックが急激に増え、リクエストがノード全体に一気に溜まります。
5. **シャード分布の偏り:** シャードの配置が適切でないために、負荷の集中する箇所やボトルネックが生じ、全体の性能に影響します。

Shard Level Indexing Backpressure は、上記のシナリオに対処するために、以下の主な機能を提供します。

- インデックスタスクの性能を、シャードごと、ノードの役割 (コーディネーター、プライマリ、レプリカ) ごとに細かく追跡します。
- 影響を受けているインデックスやシャードに関わる問題の経路に向けたリクエストだけを破棄し、他のリクエストはダウンタイムなしで処理を続けます。これにより、公平かつ選択的に拒否します。
- 拒否のしきい値は、設定可能なパラメータ (ノードのメモリ上限など) と動的なパラメータ (レイテンシの増加、スループットの低下など) の組み合わせで決まります。
- ノード単位とシャード単位の Indexing Pressure の統計情報を、stats API で確認できます。
- 拒否の判断を決める主要な性能しきい値を調整する設定があり、クラスタ固有の要件に合わせられます。
- 機能を Shadow-Mode と Enforced-Mode のどちらで動かすかを切り替える設定があります。Shadow-Mode はドライランのモードで、拒否の内訳メトリクスだけを公開し、実際の拒否は行いません。

## 動作の流れ

Shard Level Indexing Backpressure の中心となるのは、各シャードの運用上の必要量 (つまり受け付けているワークロード) に応じて、全体のメモリプールから各シャードへメモリ割り当てを動的に配分する処理です。OpenSearch は、シャード単位のメモリ使用量とスループットを組み合わせて、リクエストを処理するかどうかを判断します。これにより、遅いノード、止まったタスク、リソースを大量に消費するリクエスト、トラフィックの急増、偏ったシャード配置などによる性能低下が原因で、クラスタ内の他のノードが連鎖的に障害を起こすのを防ぎます。Shard Level Indexing Backpressure は、一次パラメータと二次パラメータに基づいて判断します。

### 一次パラメータ

一次パラメータは、ノードが過負荷に陥りつつあることを示す先行指標で、ソフトリミットで管理します。一次パラメータは次の 2 つです。

1. **シャードのメモリ上限超過:** シャードに割り当てたメモリ上限を超え、割り当てを増やす必要がある状態です。メモリ配分のアルゴリズムは、シャードの現在のメモリ使用量が、割り当てたシャードメモリのおよそ 85% になるよう常に調整します。使用率が 95% を超えると、このパラメータは上限超過とみなされます。
2. **ノードのメモリ上限超過:** インデックスリクエスト用にノードに割り当てたメモリ上限の合計を超えた状態です。ノード単位の現在のメモリ使用量が、インデックス処理用に割り当てたノードメモリ全体の 70% を超えた時点で、このパラメータは上限超過とみなされます。

一次パラメータが上限を超えても、その時点ではまだ実際の拒否は行いません。代わりに二次シグナルの評価を始めます。

### 二次パラメータ

二次パラメータは、リクエストのスループットやリクエストの正常完了など、シャード単位の細かい性能に基づきます。シャードのこれらの状態はリクエストのたびに更新しますが、評価するのは一次パラメータが上限を超えたときだけです。二次パラメータは次の 2 つです。

1. **スループット:** シャード単位で 1 バイトあたりのリクエストレイテンシを追跡し、シャードのスループットが過去の性能と比べて大きく下がった場合を性能低下とみなします。
2. **成功したリクエスト:** シャード単位で成功したインデックスリクエストも追跡し、未完了のリクエストが多数ある場合にシグナルを出します。これにより、止まったリクエストによるメモリの蓄積を早い段階で検出し、必要なバックプレッシャーをかけます。

ノード上で一次パラメータのいずれかと二次パラメータのいずれかがしきい値を超えると、Indexing Backpressure が有効になります。その結果、そのノード上の影響を受けたシャードに対する新しいリクエストやタスクが拒否されます。

Indexing Backpressure の仕組みは公平です。リクエストを選択的に拒否する対象は問題のあるインデックスやシャードだけで、それ以外のリクエストは処理を続けられます。以下の図に、こうしたシナリオを含むシャードの状態遷移を示します。

![シャードの状態遷移図](/images/shard-indexing-backpressure-in-opensearch/19e6052f5da0.png)

### Shard Indexing Backpressure の stats API

この仕組みが収集した性能と拒否の統計情報は REST API で公開されており、ユーザーは状況をより詳しく把握できます。

- `GET /_nodes/_local/stats/shard_indexing_pressure`
  - インデックスリクエストの拒否について、ノード単位の統計情報を返します。
- `GET /_nodes/stats/shard_indexing_pressure`
  - 各ノードについて、インデックスの統計情報と拒否のシャード単位の内訳を返します。対象はホットシャード (現在アクティブに書き込みが行われているシャード) だけです。
- `GET /_nodes/_local/stats/shard_indexing_pressure?include_all`
  - 各ノードについて、インデックスの統計情報と拒否のシャード単位の内訳を返します。アクティブに書き込みが行われているシャードと、最近書き込みがあったシャードをすべて含みます。
- `GET /_nodes/_local/stats/shard_indexing_pressure?top`
  - 拒否に関するインデックス統計情報を最上位で集計した値を返します。シャードごとの統計情報は含みません。

#### レスポンスの例

```json
{
  "_nodes": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "cluster_name": "runTask",
  "nodes": {
    "q3e1dQjFSqyPSLAgpyQlfw": {
      "timestamp": 1613072111162,
      "name": "runTask-0",
      "transport_address": "127.0.0.1:9300",
      "host": "127.0.0.1",
      "ip": "127.0.0.1:9300",
      "roles": [
        "data",
        "ingest",
        "master",
        "remote_cluster_client"
      ],
      "attributes": {
        "testattr": "test"
      },
      "shard_indexing_pressure": {
        "stats": {
          "[index_name][0]": {
            "memory": {
              "current": {
                "coordinating_in_bytes": 0,
                "primary_in_bytes": 0,
                "replica_in_bytes": 0
              },
              "total": {
                "coordinating_in_bytes": 299,
                "primary_in_bytes": 299,
                "replica_in_bytes": 0
              }
            },
            "rejection": {
              "coordinating": {
                "coordinating_rejections": 0,
                "breakup": {
                  "node_limits": 0,
                  "no_successful_request_limits": 0,
                  "throughput_degradation_limits": 0
                }
              },
              "primary": {
                "primary_rejections": 0,
                "breakup": {
                  "node_limits": 0,
                  "no_successful_request_limits": 0,
                  "throughput_degradation_limits": 0
                }
              },
              "replica": {
                "replica_rejections": 0,
                "breakup": {
                  "node_limits": 0,
                  "no_successful_request_limits": 0,
                  "throughput_degradation_limits": 0
                }
              }
            },
            "last_successful_timestamp": {
              "coordinating_last_successful_request_timestamp_in_millis": 1613072107990,
              "primary_last_successful_request_timestamp_in_millis": 0,
              "replica_last_successful_request_timestamp_in_millis": 0
            },
            "indexing": {
              "coordinating_time_in_millis": 96,
              "coordinating_count": 1,
              "primary_time_in_millis": 0,
              "primary_count": 0,
              "replica_time_in_millis": 0,
              "replica_count": 0
            },
            "memory_allocation": {
              "current": {
                "current_coordinating_and_primary_bytes": 0,
                "current_replica_bytes": 0
              },
              "limit": {
                "current_coordinating_and_primary_limits_in_bytes": 51897,
                "current_replica_limits_in_bytes": 77845
              }
            }
          }
        },
        "total_rejections_breakup": {
          "node_limits": 0,
          "no_successful_request_limits": 0,
          "throughput_degradation_limits": 0
        },
        "enabled": true,
        "enforced" : true
      }
    }
  }
}
```

## この機能に貢献するには

新しいトピックについてのフィードバックや提案があれば、遠慮なく Issue を作成するか、フォーラムに投稿してください。貢献したい場合は、以下のリンクから始めるのがおすすめです。

Meta Issue と関連 PR:

- https://github.com/opensearch-project/OpenSearch/issues/478
- https://github.com/opensearch-project/OpenSearch/pull/1336
