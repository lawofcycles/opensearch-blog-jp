---
title: "[翻訳] Elasticsearch 向けリアルタイム根本原因分析エンジンの紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "performanceanalyzer"]
publication_name: "opensearch"
published: true
published_at: 2020-07-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-real-time-root-cause-analysis-engine-in-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

[Open Distro for Elasticsearch バージョン 1.9.0](https://opendistro.github.io/for-elasticsearch/blog/odfe-updates/2020/07/Open-Distro-for-Elasticsearch-1.9.0-is-released/) で、Elasticsearch 向けのリアルタイム根本原因分析 (Root Cause Analysis、RCA) エンジンをリリースしました。運用担当者は RCA エンジンを使って Elasticsearch クラスタのボトルネックを診断し、特定できます。これまで Performance Analyzer で取得できた各種の低レベルなメトリクスに加えて、RCA エンジンは診断結果そのものを提供します。運用担当者は RCA の結果をもとに Elasticsearch の関連設定を調整し、ワークロードを見直すことで、クラスタの安定性と性能を保てます。本記事では、RCA エンジンの仕組みの一部と、Elasticsearch クラスタの診断での使い方を紹介します。

## はじめに

Elasticsearch の管理は、規模が大きくなるほど難しくなります。私たちは [Performance Analyzer](https://github.com/opendistro-for-elasticsearch/performance-analyzer) をリリースし、Elasticsearch のシャード、ノード、ストレージ、ネットワークリソースを詳しく可視化して、リソースの健全性と使用状況 (リソース不足、過剰使用、競合) を数値で把握できるようにしました。しかし、問題が起き始めたときにデバッグして根本原因を特定するには、運用担当者が Elasticsearch を深く理解している必要があります。RCA エンジンは、Elasticsearch クラスタの運用負荷を大きく減らします。多くのミッションクリティカルなシステムやアプリケーションが Elasticsearch に依存しているので、クラスタに性能や安定性の問題が起きたら、できるだけ早く正常な状態に戻さなければなりません。RCA エンジンを使えば、運用担当者はアラートを受け取ってからすぐに対処に移れます。RCA は Performance Analyzer が出力するメトリクスを使い、データベースとその下のインフラストラクチャ層で起きている性能や信頼性の問題を推定し、発生箇所を特定します。RCA は、問題を正確に (適合率と再現率の両面で) 診断し、その精度を保てる範囲でできるだけ短い時間で診断するように設計しています。

RCA エンジンの使い方を、ユースケースで見てみましょう。レプリカを持たないインデックスを格納した 3 ノード (ノード A、B、C) の Elasticsearch クラスタを管理しているとします。クラスタのヘルスは GREEN ですが、数分おきにクエリの拒否率が急上昇します。調べていくと、拒否されたクエリの対象データはすべてノード B にあることがわかりました。Performance Analyzer のメトリクスを確認すると、ノード B の JVM メモリ使用率と CPU 使用率がのこぎり波のように上下しています。

これらのメトリクスは、クエリが拒否されたタイミングと一致しています。調査は進みましたが、この挙動の根本原因はまだわかりません。原因は CPU とメモリのどちらでしょうか。どうすれば直るのでしょうか。ここで、とりあえず Elasticsearch ノードを再起動したくなるかもしれません。再起動すると、急上昇は止まります。すべて元に戻ったように見えますが、数分後にまったく同じ問題で呼び出されます。また調査のやり直しです。

このような調査は手間がかかり、サービスの SLA を守れなくなるおそれもあります。RCA エンジンを使うと、Elasticsearch の問題をデバッグする負担を減らせます。同じ問題を RCA エンジンで調べる手順を見てみましょう。

1. 何かがおかしいと気づいたので、選出されたマスターノード A に対して全体の RCA を問い合わせます。

```
 curl <master node>:9600/_opendistro/_performanceanalyzer/rca -XGET
```

2. ほとんどのリソースは健全ですが、`HighHeapUsageClusterRca` が unhealthy の状態になっています。そこで、この RCA を指定して詳しく確認します。

```
curl <master node>:9600/_opendistro/_performanceanalyzer/rca?name=HighHeapUsageClusterRca -XGET
```

3. RCA のレスポンスを見て、目立つ値がないか確認します。

```json
  {
    "HighHeapUsageClusterRca": [
        {
            "rca_name": "HighHeapUsageClusterRca",
            "state": "unhealthy",
            "timestamp": 1587426650942,
            "HotClusterSummary": [
                {
                    "number_of_nodes": 2,
                    "number_of_unhealthy_nodes": 1,
                    "HotNodeSummary": [
                        {
                            "host_address": "192.168.0.X",
                            "node_id": "JtlEoRowSI6iNpzpjlbp_Q",
                            "HotResourceSummary": [
                                {
                                    "resource_type": "young gen",
                                    "unit_type": "promotion rate in mb/s",
                                    "threshold": 400,
                                    "value": 500,
                                    ...
                                }
                            ]
                        }
                    ] 
                }
            ]
        }
    ]
}
```

4. 許容できる Young 領域のガベージコレクション (GC) の昇格率 (promotion rate) は 400 MB/s ですが、ノード B の実際の値は 500 MB/s です。このことから、クラスタの性能が周期的に悪化している原因は、この Young 領域の昇格率である可能性が最も高いと判断できます。オブジェクトが Young 領域から短時間で次々に昇格すると、JVM ヒープの Old 領域 (tenured 領域) が埋まっていきます。tenured 領域がいっぱいになると、Major GC という高コストな処理が起きます。Major GC の間、JVM は GC が終わるまで命令の実行を止めます。この GC 処理は CPU も大きく消費します。この問題は、Elasticsearch プロセスの `-XX:NewSize`、`-XX:MaxNewSize`、`-XX:SurvivorRatio` パラメータを変更して Young 領域のサイズを調整するだけで解決できる場合があります。

RCA は、大規模なクラスタで特に役立ちます。上と同じ問題が、100 ノードのマルチテナントな本番クラスタで起きたとしましょう。手作業で診断するのは干し草の山から針を探すようなものですが、RCA を使えば同じ基本手順で問題を切り分けられます。マスターノードに問い合わせ、出力を読み、適切な対処をするだけです。RCA フレームワークは軽量で拡張性が高く、自分のクラスタにとって重要な[リソース](https://opendistro.github.io/for-elasticsearch-docs/docs/pa/reference/)やその組み合わせを対象に、独自の RCA を書けます。今後、クラスタの平均修復時間 (MTTR) を短縮するために使える RCA を紹介する記事を順次公開する予定です。

## RCA フレームワークのシステム設計

RCA フレームワークでは、根本原因を、1 つ以上の症状 (symptom)、または 1 つ以上の RCA とメトリクスの関数として定義します。症状は、1 つ以上のメトリクスや他の症状に対して適用する演算です。根本原因が他の根本原因の関数になることもあります。以下の式に、これらの関係の例を示します。

```
// A resource state is a function of one or many metrics and theresholds. The
// function over the metrics and threshold is the evaluation function.
resource_state = f(metric1, threshold1)

// An rca is a function of one or many resource states and other metrics and some
// other RCAs. Not all of them are required.
rca = g(resource_state, metric2, threshold2, rca1)
```

RCA フレームワークは、分散データフローグラフとしてモデル化しています (図 1)。データは葉ノードから根に向かって下流へ流れます。グラフの葉ノードは Performance Analyzer のメトリクスを表し、これらのメトリクスに対して中間の計算を行います。中間ノードは RCA や派生した症状で、最終的な RCA の計算に使います。フレームワークは、複数の連結成分からなる 1 つの分析グラフを処理します。

![](/images/introducing-real-time-root-cause-analysis-engine/0fed09a86054.jpg)
*図 1: メトリクスとしきい値で構成した多層の RCA グラフ*

RCA の実行とは、クラスタの物理ノード上でデータフローグラフを評価することです (図 2)。RCA の有向非巡回グラフ (DAG) は、各 RCA を評価する時点でその RCA に必要なデータがすべて揃っているような順序で評価します。クラスタ内のノードは、グラフの評価結果を互いに送り合うこともできます。仕組みを単純にするため、他のデータノードが出力する結果を受け取るのは、現在アクティブなマスターノードだけにしています。

![](/images/introducing-real-time-root-cause-analysis-engine/6cd472f328b4.jpg)
*図 2: Elasticsearch ノードをまたいだ RCA グラフの実行モデル*

## ヒープ使用率の高さを診断する RCA

ほとんどの Elasticsearch クラスタは、JVM ヒープの使用率が適切で、設定も正しければ十分な性能を出します。しかし、トラフィックの自然な増加、顧客リクエストの急増、異常なクエリなど、さまざまな理由で Elasticsearch のヒープ使用率は急上昇することがあります。私たちは RCA フレームワークを使って、ヒープ使用率の問題を特定して診断するための JVM 向け RCA を 2 つ作りました。追加の設定なしで使える `HighHeapUsageClusterRca` は、JVM のガベージコレクタの Old 領域と Young 領域の問題を診断します。RCA API に問い合わせると、GC が健全でないかどうかと、どの消費元 (fielddata キャッシュやリクエストキャッシュ、Lucene セグメントのメモリなど) が最も多くメモリを使っているかをすぐに確認できます。

![](/images/introducing-real-time-root-cause-analysis-engine/cff49d302fa5.png)

## API の使い方

JVM RCA の出力をクラスタ単位で確認するには、*選出されたマスターノード* に対して以下の API を呼び出します。

```
curl --url "localhost:9600/_opendistro/_performanceanalyzer/rca?name=HighHeapUsageClusterRca" -XGET
```

上の API が返す RCA レスポンスの例を以下に示します。

```json
{
    "HighHeapUsageClusterRca": [
        {
            "rca_name": "HighHeapUsageClusterRca",
            "state": "unhealthy",
            "timestamp": 1587426650942,
            "HotClusterSummary": [
                {
                    "number_of_nodes": 3,
                    "number_of_unhealthy_nodes": 2,
                    "HotNodeSummary": [
                        {
                            "host_address": "192.168.144.X",
                            "node_id": "JtlEoRowSI6iNpzpjlbp_Q",
                            "HotResourceSummary": [
                                {
                                    "resource_type": "old gen",
                                    "threshold": 0.65,
                                    "value": 0.81827232588145373,
                                    "avg": NaN,
                                    "max": NaN,
                                    "min": NaN,
                                    "unit_type": "heap usage in percentage",
                                    "time_period_seconds": 600,
                                    "TopConsumerSummary": [
                                        {
                                            "name": "CACHE_FIELDDATA_SIZE",
                                            "value": 5907025640
                                        },
                                        {
                                            "name": "CACHE_REQUEST_SIZE",
                                            "value": 28375
                                        },
                                        {
                                            "name": "CACHE_QUERY_SIZE",
                                            "value": 12687
                                        }
                                    ],
                                }
                            ]
                        },
                        {
                            "host_address": "192.168.144.Y",
                            "node_id": "v2gdRXDFQHioIULQ5vn_7A",
                            "HotResourceSummary": [
                                {
                                    "resource_type": "young gen",
                                    "threshold": 400.0,
                                    "value": 512.8,
                                    "avg": NaN,
                                    "max": NaN,
                                    "min": NaN,
                                    "unit_type": "promotion rate in mb/s",
                                    "time_period_seconds": 600,
                                }
                            ]
                        }
                    ] 
                }
            ]
        }
    ]
}
```

JVM RCA API のレスポンスには、クラスタ内で unhealthy と判定されたノードの一覧が含まれます。各 unhealthy ノードには、unhealthy な JVM リソースの一覧が入れ子で付きます。このリソースのサマリーを見れば、JVM の問題の根本原因をすぐに特定できます。具体的には、ヒープの競合が JVM ヒープの Old 領域と Young 領域のどちらで起きているかと、設定したしきい値を超えているリソースメトリクスがわかります。

上のレスポンス例では、クラスタの 3 ノードのうち 2 ノードで JVM のメモリ使用率が高くなっています。一方のノードは Old 領域で、もう一方のノードは Young 領域で問題が起きています。ES プロセスの起動時に GC パラメータ `XX:CMSInitiatingOccupancyFraction` を 75 に設定したとします。この設定では、ヒープ使用率が 75% を超えると Major GC が始まります。しかし、レスポンス例を見ると、Old 領域で競合が起きている IP アドレス「192.168.144.X」のノードは、Major GC の後でも使用率が 81% あります。これは、Old 領域の大部分が、GC で回収できない長寿命のオブジェクトで占められていることを示しています。次に知りたいのは、その長寿命のオブジェクトが何かです。この JSON 出力の **TopConsumer** フィールドにその情報があり、最も多く使っているのは fielddata キャッシュ (5.9 GB) です。したがって、この問題を緩和する最も簡単な方法は、fielddata キャッシュをクリアし、fielddata キャッシュの上限をノードのヒープ領域の 40% などに設定してクラスタの安定性を高めることです。

## まとめ

新しい RCA エンジンを使うと、Elasticsearch クラスタの性能のボトルネックを自動で、すばやく診断できます。RCA エンジンは Performance Analyzer が提供する詳細なメトリクスをもとに根本原因を切り分けます。今後は、Elasticsearch クラスタでよく起きる他のボトルネック向けの RCA と、RCA の出力をまとめて統一的な推奨事項を出す意思決定フレームワークを追加する予定です。

Open Distro for Elasticsearch でこの機能を試し、[https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca) で開発チームにフィードバックをお寄せください。この機能へのコントリビューションも歓迎します。プロジェクトに参加する方法は、[コントリビューションガイドライン](https://github.com/opendistro-for-elasticsearch/performance-analyzer-rca/blob/master/CONTRIBUTING.md)を参照してください。
