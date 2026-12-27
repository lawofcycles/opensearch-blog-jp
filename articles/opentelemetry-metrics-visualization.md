---
title: "[翻訳] OpenTelemetry で取り込んだメトリクスを OpenSearch で可視化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opentelemetry", "dataprepper", "observability", "kubernetes"]
publication_name: "opensearch"
published: true
published_at: 2024-07-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opentelemetry-metrics-visualization/

OpenSearch は、ログ、メトリクス、トレースを扱えるオブザーバビリティプラットフォームへと成長しつつあります。[Data Prepper](https://opensearch.org/docs/latest/data-prepper/) を使うと、この 3 種類のシグナルを OpenTelemetry (OTel) 形式で取り込めます。*ログ*は、検索インデックスをはじめとする OpenSearch と OpenSearch Dashboards の中核機能で十分にサポートされています。*トレース*には Observability プラグイン内に専用のセクションがあり、フレームグラフやサービスマップなどを利用できます。一方、OpenSearch の*メトリクス*のサポートは、外部の Prometheus データソースとの連携を主眼にしています。Data Prepper で取り込んだメトリクスを分析するには、可視化を自分で作る必要があります。本記事では、そうした可視化の作り方と、その土台になるデータモデルを解説します。内容は、私が顧客向けに定義済みダッシュボードを作成した [SAP Cloud Logging](https://discovery-center.cloud.sap/serviceCatalog/cloud-logging) での経験に基づいています。

## 目次

- 構成例
- OpenTelemetry のデータモデル
- Discover でのデータの確認と検索
- TSVB による可視化
- 標準の可視化
- Vega

## 構成例

まずは、よくあって再現もしやすいメトリクス生成のシナリオから始めます。ここでは、稼働中の Kubernetes (K8s) クラスターがあり、そのコンテナのメトリクスを分析したいとします。これらのメトリクスは、[OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) の [Kubelet Stats Receiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/kubeletstatsreceiver/README.md) で生成できます。クラスターでのレシーバーの設定方法はリンク先のドキュメントを参照してください。K8s エンドポイントの認証方式にはいくつかの選択肢があります。

Data Prepper にデータをエクスポートするには、gRPC プロトコルを使う `otlp` エクスポーターを設定するだけです。

```yaml
exporters:
  otlp:
    endpoint: "<your-DataPrepper-url>"
    tls:
      cert_file: "./cert.pem"
      key_file: "./key.pem"
```

この例では mTLS を使っていますが、ほかの認証方式も使えます。対応する Data Prepper の設定はおおよそ次のようになります。

```yaml
metrics-pipeline:
    source:
    otel_metrics_source:
        ssl: true
        sslKeyCertChainFile: "./cert.pem"
        sslKeyFile: "./key.pem"
    processor:
    - otel_metrics:
    sink:
    - opensearch:
        hosts: [ "<your-OpenSearch-url>" ]
        username: "otelWriter"
        password: "<your-password>"
        index: metrics-otel-v1-%{yyyy.MM.dd}
```

この例では、OpenSearch への接続に basic 認証を使っています。Data Prepper に必要な権限を持つ `otelWriter` バックエンドロールが必要です。この点はトレースの取り込みと同じです。

この構成のデータの流れ全体を以下の図に示します。

![](/images/opentelemetry-metrics-visualization/5871727a52bd.png)

構成が完了すると、OpenSearch には分析に使える多数のメトリクスが入ります。Kubelet Stats Receiver が出力するメトリクスとメタデータについては、[kubeletstats のドキュメント](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/receiver/kubeletstatsreceiver/documentation.md)を参照してください。

> ヒント: 開発チームにサービスを提供する立場であれば、この構成を自動化し、利用者が意識しなくて済むようにできます。SAP BTP では、[Kyma Telemetry モジュール](https://kyma-project.io/#/telemetry-manager/user/README)と [SAP Cloud Logging](https://discovery-center.cloud.sap/serviceCatalog/cloud-logging) を組み合わせてこれを実現しています。本記事はこのソリューションを土台にしています。

## OpenTelemetry メトリクスのデータモデル

OTel の [Metrics Data Model](https://opentelemetry.io/docs/specs/otel/metrics/data-model/) はドキュメントが整っており、リンク先でサポートされているメトリクスの種類を確認できます。本記事ではそこまで網羅的には扱わず、サンプルのデータポイントを見ながら必要な情報を集めます。今回の構成例では、次のようなデータポイントが見つかります (一部省略しています)。

```json
{
  "_source": {
    "name": "container.cpu.time",
    "description": "Total cumulative CPU time (sum of all cores) spent by the container/pod/node since its creation",
    "value": 120.353905,
    "flags": 0,
    "unit": "s",
    "startTime": "2024-04-10T06:49:56Z",
    "time": "2024-05-03T07:50:22.197391185Z",
    "kind": "SUM",
    "aggregationTemporality": "AGGREGATION_TEMPORALITY_CUMULATIVE",
    "isMonotonic": true,
    "serviceName": "otel-emailservice",
    "instrumentationScope.name": "otelcol/kubeletstatsreceiver",
    "instrumentationScope.version": "0.97.0",
    "resource.attributes.k8s@namespace@name": "example",
    "resource.attributes.k8s@deployment@name": "otel-emailservice",
    "resource.attributes.k8s@pod@name": "otel-emailservice-7795877686-r2lrt",
    "resource.attributes.k8s@container@name": "emailservice",
    "resource.attributes.service@name": "otel-emailservice"
  }
}
```

OTel はメトリクスを `name` で区別していることがわかります。各データポイントには汎用の `value` と `time` があり、これが可視化の基本となる時系列を構成します。このスキーマは、一見すると OpenSearch には向いていないように見えます。OpenSearch では、メトリクス名をキーとし、数値を値とするフィールドの方が扱いやすいからです。今回の例なら `{ "container.cpu.time": 120.353905}` のような形です。しかし、多くの種類のメトリクスを取り込むと、インデックスあたり 1,000 というフィールド数の上限にすぐ達してしまいます。

データポイントには、時系列の意味を決める種類 (kind) の情報も含まれています。この例は `SUM` (カウンター) で、単調増加します。`AGGREGATION_TEMPORALITY_CUMULATIVE` は、`value` が `startTime` から数え始めた現在のカウントであることを示します。もう一方の `AGGREGATION_TEMPORALITY_DELTA` の場合、`value` には `startTime` から `time` までの差分だけが入り、各区間は重なりません。変化率を可視化する場合などは、この意味の違いを考慮する必要があります。

最後に、データをさまざまな軸で切り分けるのに使えるメタデータフィールドがあります。これらは次の 3 つのグループに分かれます。

- *リソース属性 (resource attributes)* は、メトリクスの送信元を表します。例では K8s 上の位置 (namespace、Pod 名など) が入っています。
- *メトリクス属性 (metric attributes)* は、メトリクスの個別の側面を表します。今回の例にはこの属性はありませんが、メモリプールなどがこれに当たると考えてください。
- *計装スコープ (instrumentation scope)* は、メトリクスの取得方法を表します。今回の例では OpenTelemetry Collector の Kubelet Stats Receiver です。

属性名に `@` が多く含まれている点に注意してください。属性名とメトリクス名を定めている [OpenTelemetry セマンティック規約](https://github.com/open-telemetry/semantic-conventions)では、ここはドット「.」です。OpenSearch はドットをネストしたフィールドとして扱うため、Data Prepper は衝突を避ける目的で `.` を `@` に置き換えています。

> ヒント: OpenSearch で Piped Processing Language (PPL) を使って OTel データを操作する場合、@ を含むフィールド名はバッククォートで囲む必要があります。

これで最初の可視化を作るのに必要な情報がそろいました。`name` で対象を選び、`time` に沿った `value` を取り出せばよく、追加の切り口は属性から得られます。

## Discover: 生データの確認と保存済み検索

想定すべきデータモデルがわかったので、Discover プラグインでメトリクスを調べてみます。以下のスクリーンショットは、前述の構成例で収集した [OpenTelemetry Demo](https://github.com/open-telemetry/opentelemetry-demo) のメトリクスです。

![](/images/opentelemetry-metrics-visualization/a865da6a4c08.png)

計装スコープと K8s の namespace で絞り込んでいる点に注目してください。

Discover プラグインでは、`name:k8s.pod.cpu.time` のようなデータ絞り込み用の Dashboards Query Language (DQL) 式を試しながら作ったり、保存済み検索 (saved search) を作成したりできます。どちらも可視化で使います。

Discover の大きな利点の 1 つは、メトリクスの属性を手軽に確認できることです。どの属性が存在し、どのような値を取りうるかをプラグイン上で調べられます。

## TSVB による可視化

Time-Series Visual Builder (TSVB) は、時系列データ専用の可視化を提供しており、今回分析したいメトリクスに適しています。まず **Visualize プラグイン**を開きます。

![](/images/opentelemetry-metrics-visualization/e5fcebb8a2cd.png)

新しい可視化を作成し、**TSVB** を選びます。

![](/images/opentelemetry-metrics-visualization/a936b83c18a8.png)

最初に、グラフの下にある **Panel options** に移動します。

![](/images/opentelemetry-metrics-visualization/152ad0f65552.png)

ここでは次の項目を選択します。

- 例として使っているインデックスパターン `metrics-otel-v1-*`
- Data Prepper/OTel のデータモデルにある時刻フィールド `time`
- 1 分以上の間隔 (interval)
- Discover で試したパネルフィルタの DQL 式 `name:k8s.pod.cpu.time`

インデックスパターンは環境によって異なる場合があります。Discover で使ったものと同じパターンを指定してください。

最小間隔の設定は、検索期間が短いときに重要になります。TSVB は間隔の長さを自動で計算し、隣り合う間隔の点同士だけを線で結びます。値のない間隔があると、点が線でつながりません。

パネルフィルタに `name:k8s.pod.cpu.time` を指定すると、Pod の CPU 時間のメトリクスだけに絞り込まれます。最初に可視化するのはこのメトリクスです。

ここで **Data** タブに戻ります。

![](/images/opentelemetry-metrics-visualization/be9e85a170d1.png)

このタブで、可視化するデータを設定します。まず、フィールド `value` に対する集計 **Max** を選びます。これは累積の集計テンポラリティ (aggregation temporality) とよく合います。各間隔で CPU 時間の最大値 (つまり最新の値) が点としてグラフに描かれます。Pod ごとの CPU 時間を得るために、K8s の Pod 名で **Terms** 集計によるグループ化を行います。グラフが混み合わないよう、「Max of value」の降順で **Top 3** を選びます。これで、上位 3 つの Pod の CPU 時間の推移が得られます。

ゲージ型のメトリクスを可視化するのであれば、ここまでで完成です。しかし今回は SUM 型なので、もう少し手を加える必要があります。グラフ自体は問題なく見えますが、`startTime` が Pod ごとにばらばらなので、値を比較しづらくなっています。次のステップでは、次の画像のように SUM の変化率を計算します。

![](/images/opentelemetry-metrics-visualization/e4b47d49e683.png)

集計に、単位 1s の微分 (derivative) を追加します。これで、CPU がその Pod の処理に費やした時間の割合が計算されます。さらに、正の値だけに絞り込む集計を追加します。これにより、Pod の再起動によって生じる異常値が表示されなくなります。

なお、近道として、元の **Max** 集計を **Positive Rate** に置き換えることもできます。ただし、その場合は並べ替えに制約が出ます。スクリーンショットの最下行を見ると、並べ替えには **max of value** しか使えないことがわかります。これが現状でできる最善の方法です。**Positive Rate** を使った場合は、この選択肢すら使えなくなります。

**Options** タブの **Data Formatter** で **percent** を選ぶと、グラフが見やすくなります。以下の画像のように、Pod ごとの CPU 使用率の推移を確認できます。

![](/images/opentelemetry-metrics-visualization/31f33524ee67.png)

この推移データを累積和 (cumulative sum) で集計し直すこともできます。すると、選択した期間中に使われた CPU 時間が得られます。グラフの種類を **Top N** に切り替えると、以下の画像のような可視化になります。

![](/images/opentelemetry-metrics-visualization/09b45fabf886.png)

これで、上位 10 個の Pod を並べた棒グラフができました (**group by** のオプションで項目数を調整する必要があります)。

ここまでで、Pod の CPU 使用率について 2 種類の可視化を作成しました。可視化はいつでも保存でき、複数の可視化をまとめたダッシュボードに追加できます。TSVB では、グローバルフィルタを適用するかどうかを設定できます。そのため、フィルタを共有する大きなダッシュボードに可視化を組み込めます。TSVB にはほかにも多くの機能があり、さらに凝ったグラフを作成できます。TSVB の長所は、時系列の可視化を比較的手軽に作れることと、グラフの調整オプション、特にデータフォーマッターを調整できることです。

## 標準の可視化

次に、OpenSearch Dashboards が提供する標準の可視化を見ていきます。TSVB と比べると、作成には少し手間がかかります。その代わり、現在の可視化だけでなくダッシュボード全体に適用されるフィルタを作成できます。そのため、表示対象を選ぶセレクターとして使うのに向いています。

### K8s namespace のデータテーブル

まず、namespace ごとの Pod 数とコンテナ数を表示するデータテーブルを作ります。新しい可視化を作成し、**Data Table** を選びます。

![](/images/opentelemetry-metrics-visualization/a47143973776.png)

データソースとして、インデックスか保存済み検索を選ぶよう求められます。今回のテーブルでは、OTel メトリクスのインデックス全体を使えます。完成したテーブルを以下の画像で先に確認してから、作成に必要な手順を順に説明します。

![](/images/opentelemetry-metrics-visualization/ee22223c03ef.png)

テーブルの各行には Pod 数とコンテナ数が表示されます。この例では、`kyma-system` namespace に 23 個の Pod があり、すべてが Istio のコンテナを 1 つずつ実行しています。そのため、一意なコンテナ数が Pod 数よりも少なくなっています。

右側を見ると、Pod 数の計算方法がわかります。Pod 名が入っているフィールド `resource.attributes.k8s@pod@name` の値の一意な件数 (unique count) です。Pod ID を使うこともできますが、Pod 名には一意な接尾辞が付くので、意味としては同じです。Pod 名は、Kubelet Stats Receiver がリソース属性として設定しています。

コンテナ数は、**プラス記号のボタン**を選び、ほぼ同じ設定で追加できます。

![](/images/opentelemetry-metrics-visualization/a099759201b6.png)

カスタムラベルを指定すると、テーブルの見出しが見やすくなります。設定の変更は自動では反映されません。右下の **Update** ボタンを使って可視化に反映してください。

あとは、namespace ごとに行を分ける必要があります。これは、以下の画像のようにバケット集計で実現します。

![](/images/opentelemetry-metrics-visualization/91121f0893ec.png)

**+ split rows** を選び、フィールド `resource.attributes.k8s@namespace@name` に対する **Terms** 集計を指定して、テーブルを Pod 数の順に並べます。コンテナ数や、上で定義したほかのメトリクスで並べることもでき、まったく別のメトリクスを使う選択肢もあります。

取得する最大件数も指定できます。**Options** タブでは、1 ページあたりの行数を指定して結果をページ分割できます。同じタブで **total** 関数も選べます。ただし今回の例では、正しい値になるのは Pod 数の合計だけです。コンテナ数の合計では、複数の namespace に現れるコンテナを重複して数える可能性があるため、このオプションはオフのままにしています。

**Data** タブでは、**missing values** のバケットを作成することもできます。これはクエリのパフォーマンスをいくらか下げる可能性があります。クエリのパフォーマンスは、**inspect** ダイアログの **Requests** タブと **Response** タブでいつでも確認できます。

![](/images/opentelemetry-metrics-visualization/6511591c8fc1.png)

`"took": 1787` という値は、レイテンシが 1787 ms であることを示しています。この機能を使えば、集計やメトリクスの設定の違いがクエリの実行時間にどう影響するかをいつでも分析できます。複雑な可視化を作るときに役立ちます。

標準の可視化の大きな利点の 1 つは、グローバルフィルタを作成できることです。このテーブルでは、1 列目を使って特定の namespace に絞り込んだり (プラス記号)、除外したり (マイナス記号) できます。

![](/images/opentelemetry-metrics-visualization/ad4be7a10b9c.png)

どちらかのアイコンを選ぶと、対応するフィルタが作成され、ダッシュボード全体が再読み込みされます。そのため、データテーブルは、さまざまな軸でセレクターを提供するのに適しています。テーブルに表示する指標は、どのデータに注目すべきかをユーザーが判断する材料になります。今回の例では、namespace の規模と多様さの概要を示しています。

### 推移を表す折れ線グラフ

次に、先ほど TSVB で作った Pod の CPU 時間の可視化を、標準の折れ線グラフで再現してみます。標準の折れ線グラフでどこまでできるかを試すのが目的です。実際には、もう少し踏み込んで、Pod ごとのコンテナの CPU 時間を可視化します。

前の節で作ったデータテーブルでは、インデックスパターンを使いました。今回は、Discover プラグインできちんと保存済み検索を作成します。OTel メトリクスのインデックスを、メトリクス名 `container.cpu.time` で絞り込む必要があります。

![](/images/opentelemetry-metrics-visualization/a8f85f2e1e41.png)

このスクリーンショットには 2 つの方法が両方写っています。検索欄に DQL を入力する方法と、同等のフィルタを作成する方法です。この例では、フィルタを追加できることを示すために、namespace のフィルタも追加しています。折れ線グラフの作成時に参照できるよう、この検索を保存します。この方法の大きな利点は、可視化を作成している途中でも保存済み検索を修正できることです。

![](/images/opentelemetry-metrics-visualization/9e838e1e548a.png)

![](/images/opentelemetry-metrics-visualization/f4abc76e4ec4.png)

ここから、いくつかの設定を行います。まず x 軸から始めます。x 軸は date histogram にする必要があります。これにより、画面右上で選択した期間が時間ごとのバケットに分割されます。

![](/images/opentelemetry-metrics-visualization/11bec2260929.png)

OTel メトリクスのデフォルトの時刻フィールドは `time` です。空のバケットができないよう、バケットの最小長はメトリクスの送信間隔以上にする必要があります。実際の長さは、選択した期間に応じて決まります。

次に y 軸を設定します。

![](/images/opentelemetry-metrics-visualization/6d70383ca2ab.png)

各間隔の微分 (derivative) を使います。derivative は親集計 (parent aggregation) なので、時間バケットに対する集計も必要です。このメトリクスは単調増加するカウンターなので、ここでは最大値を使います。

TSVB と違って、微分のスケールは指定できません。つまり、微分の値は間隔の長さに依存します。x 軸にカスタムラベルを付けなかったのはこのためで、ラベルに間隔の長さが表示されるようにしています。これが、標準の折れ線グラフで最初にぶつかる制約です。

なお、derivative 集計を使うには、x 軸に date histogram を設定しておく必要があります。

仕上げとして、データ系列を K8s の Pod 名と K8s のコンテナ名で分割します。TSVB は 1 つのフィールドでのグループ化しかサポートしていなかったため、これは TSVB ではできなかったことです。以下の画像のように、まず Pod 名で分割します。

![](/images/opentelemetry-metrics-visualization/aae2483e6fd1.png)

並べ替えには、ここでも max 集計しか使えない点に注意してください。TSVB と同じく、微分の値でうまく並べ替えることはできません。Pod の次に、以下の画像のようにコンテナ名でさらに分割します。

![](/images/opentelemetry-metrics-visualization/42a9a73376c8.png)

「split series」の設定を追加すると、OpenSearch Dashboards から date histogram を最後に置く必要があるという通知が表示されます。バケット集計の順番は、**=** アイコンをドラッグ & ドロップして並べ替えられます。

設定がすべて終わったら、**Update** ボタンを選んでグラフを確認します。

![](/images/opentelemetry-metrics-visualization/4da94122991b.png)

コンテナごとに、時間間隔あたりの CPU 使用時間を表す線が描かれます。ラベルは Pod 名、コンテナ名の順に並びます。この順番は、集計の順番を変えれば変更できます。TSVB と同様に、凡例の長いラベルを見分けにくいという問題があります。パネルオプションで凡例を画面下部に移動しても改善しません。

データポイントにマウスを合わせると、追加の情報が表示されます。

![](/images/opentelemetry-metrics-visualization/0d691482cd45.png)

タイムスタンプと CPU 使用時間を確認できます。Pod 名とコンテナ名のラベルも表示されていますが、読み取りにくくなっています。これは 2 段階の集計をしているためで、Pod 名だけを使った方がはるかに良い選択でした。別の方法として、コンテナ名には **split series**、Pod 名には **split chart** を使うこともできます。

データポイントを選ぶと、フィルタ作成のダイアログが表示されます。

![](/images/opentelemetry-metrics-visualization/eb4526567bab.png)

これらのオプションを使ってデータを切り分けられます。これらのフィルタはダッシュボード全体に適用されます。

ここまでで、標準のグラフでサポートされている範囲いっぱいまで、推移の可視化を作り込みました。これで、標準の可視化で何ができるかがよくわかります。標準の可視化には、フィルタを作成できることと、複数の属性でグループ化できることという利点がありますが、データのフォーマットについては TSVB の方が手軽に扱えます。

## さらに進んだ可視化: Vega

本記事では、TSVB と標準の可視化を使って OTel メトリクスを設定し、表示する方法を見てきました。どちらの方法でも有用なグラフを作成でき、多くの知見が得られますが、制約もあります。その制約を乗り越えるために、OpenSearch Dashboards には強力な可視化ツールとして Vega もあります。Vega では任意の OpenSearch クエリを使えるうえ、[D3.js](https://d3js.org/) でデータを変換して可視化するための文法も用意されています。グローバルフィルタや期間の選択にもアクセスできるので、OpenSearch の他の機能と連携した探索や分析の流れを作れます。

Vega は習得の難易度がやや高く、Vega による可視化の解説には別の記事が必要になるでしょう。簡単な紹介とさらなるヒントについては、[Vega Visualizations](https://github.com/opensearch-project/opensearch-catalog/blob/main/visualizations/vega-visualizations.md) を参照してください。
