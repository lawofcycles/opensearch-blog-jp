---
title: "[翻訳] Data Prepper 2.1.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2023-03-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-1-0/

Data Prepper 2.1.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは Data Prepper にいくつかの新機能を追加し、あわせてメンテナーが安定性と性能を改善しました。新機能の多くは、GitHub の Issue や Pull Request という形でコミュニティから寄せられたものです。

## メトリクスの生成

Data Prepper を通過するログやトレースからメトリクスを作っておくと、OpenSearch (データストア、検索エンジン、可視化) の性能とスケーラビリティを大きく改善できます。メトリクスを生成すれば、一定期間のイベントを集計した値が手に入ります。生データをそのまま使うよりも、可視化やアラートの設定がしやすくなります。

Data Prepper 2.1 では、受信したすべてのイベントから OpenTelemetry 形式のメトリクスを生成できます。Data Prepper の aggregate プロセッサーに、ログとトレースのメトリクス生成に使える 2 つのアクションが加わりました。

- `histogram` アクションは、集計対象のデータフィールドのヒストグラムを生成します。ヒストグラムのデータには、ヒストグラムのバケットとバケットごとの件数に加えて、総件数、最小値、最大値、合計値が含まれます。
- `count` アクションは、集計対象のデータの件数を生成します。

どちらのアクションも aggregate プロセッサーの条件付き集計オプションと組み合わせることで、より意味のあるメトリクスを生成できます。

たとえば、`count` 集計アクションと `aggregate_when` オプションを使えば、エラーになったトレース (`status_code` が 2) の件数を取得できます。また、並列のサブパイプラインに別の aggregate プロセッサーを置くと、トレースのレイテンシーのヒストグラムも生成できます。

この例のパイプライン設定は次のようになります。

```yaml
trace-error-metrics-pipeline:
  source:
    pipeline:
      name: "span-pipeline"
  processor:
    - aggregate:
        identification_keys: ["serviceName", "traceId"]
        action:
          count:
        group_duration: "20s"
        aggregate_when: "/status_code == 2"
  sink:
     - opensearch
         hosts: ["https://opensearch:9200"]
        insecure: true
        username: "admin"
        password: "admin"
        index: trace-error-metrics
        
 trace-high-latency-metrics-pipeline:
  source:
    pipeline:
      name: "span-pipeline"
  processor:
    - aggregate:
        identification_keys: ["serviceName", "traceId"]
        action:
          histogram:
            key: "durationInNaos"
            record_minmax: true
            units: "nanoseconds"
            buckets: [1000000000, 1500000000, 2000000000]
        group_duration: "20s"
        aggregate_when: "/durationInNanos > 1000000000"
  sink:
      - opensearch
         hosts: ["https://opensearch:9200"]
         insecure: true
         username: "admin"
         password: "admin"
         index: trace-high-latency-metrics
```

## 異常検出

Data Prepper 2.1 では、異常検出を独立したプロセッサーとして導入しました。このプロセッサーはパイプラインの任意の位置に置くことができ、人工知能/機械学習 (AI/ML) の手法で異常を検出します。現時点で異常検出に使えるアルゴリズムは Random Cut Forest だけですが、今後ほかの AI/ML アルゴリズムに対応する可能性があります。入力イベントの数値フィールド (整数型または浮動小数点型) であれば、どのフィールドでも異常検出の対象に設定できます。

Data Prepper の異常検出では ML アルゴリズムをサーバー側で適用するため、ログやトレースの異常をよりスケーラブルかつ効率的に検出できます。

たとえば、トレースのレイテンシー (`durationInNanos`) のヒストグラムを生成する aggregate プロセッサーがあるとします。その後ろに異常検出プロセッサーを置くと、異常に高いレイテンシーを見つけられます。設定例を次に示します。

```yaml
trace-metric-anomaly-detector-pipeline:
  source:
    pipeline:
      name: "trace-high-latency-metrics-pipeline"
  processor:
    - anomaly_detector:
        keys: ["max"]
        mode:
          random_cut_forest:
  sink:
    - opensearch
         hosts: ["https://opensearch:9200"]
         insecure: true
         username: "admin"
         password: "admin"
         index: high-latency-traces-with-anomalies
```

## サンプリングとレート制限

Data Prepper 2.1 では、シンクに送るイベントの数を抑えるためのサンプリングとレート制限に対応しました。

これらの機能を使うと、通常のログやメトリクスを保存する際の OpenSearch クラスターの負荷を減らせます。たとえば、成功した HTTP リクエストのログや、ヘルスチェックのように繰り返し発生するリクエストの件数を絞り込めます。

サンプリングとレート制限は、どちらも aggregate プロセッサーのアクションとして設定できます。サンプリングを使うにはサンプリングの割合を指定し、レート制限を使うには 1 秒あたりのイベント数のオプションを設定します。

たとえば、次の割合サンプリングの設定では、イベントの 60% を OpenSearch に送ります。

```yaml
trace-normal-pipeline:
  source:
    pipeline:
      name: "span-pipeline"
  processor:
    - aggregate:
        identification_keys: ["serviceName"]
        action:
          percent_sampler:
            percent: 60
        group_duration: "30s"
        aggregate_when: "/status_code != 2 and /durationInNanos <= 1000000000"
 sink:
    - opensearch
         hosts: ["https://opensearch:9200"]
         insecure: true
         username: "admin"
         password: "admin"
         index: sampled-traces
```

レート制限アクションでは、1 秒あたりのイベント数を指定してイベントの数を制限します。`when_exceeds` オプションを使うと、イベント数が上限を超えたときの動作を指定できます。`when_exceeds` オプションには次の値を設定できます。

- `block`: イベントを受け付けられるようになるまで、現在のパイプラインのスレッドをブロックします (デフォルト値)。
- `drop`: 上限を超えたイベントを破棄します。

イベント数が一時的に急増したときに、イベントを 1 件も失いたくない場合は、`when_exceeds` を `block` に設定します。

次のレート制限の設定では、1 秒あたり 10 件のイベントを OpenSearch に送り、`drop` オプションを使います。

```yaml
trace-normal-pipeline:
  source:
    pipeline:
      name: "span-pipeline"
  processor:
    - aggregate:
        identification_keys: ["serviceName"]
        action:
          rate_limiter:
            events_per_second: 10
            when_exceeds: "drop"
        group_duration: "30s"
        aggregate_when: "/status_code != 2 and /durationInNanos <= 1000000000"
 sink:
    - opensearch
         hosts: ["https://opensearch:9200"]
         insecure: true
         username: "admin"
         password: "admin"
         index: sampled-traces
```

## OpenTelemetry ログ

Data Prepper はオープンな標準への対応を目標の 1 つにしています。今回、Data Prepper は [OpenTelemetry](https://opentelemetry.io/) のログ形式に対応しました。これまで Data Prepper は [HTTP Source プラグイン](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sources/http-source/)でログデータを受け付けており、このプラグインは [Fluent Bit](https://fluentbit.io/) などのツールと組み合わせて使えます。アプリケーションに [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) をデプロイし、ほかのサイドカーを置かずに済ませたい場合も、ログを Data Prepper に送れるようになりました。Data Prepper はそのログを OpenSearch にルーティングします。

## OpenSearch シンクの改善

Data Prepper を OpenSearch の前段の取り込みパイプラインとして動かす使い方は重要です。このリリースでは、Data Prepper の OpenSearch シンクをさらに使いやすくする改善を加えました。

Data Prepper は、トレースやログを異なるインデックスに動的にルーティングできるようになりました。そのためには、インデックス名をフォーマット文字列で定義します。フォーマット文字列にはイベントごとのプロパティを含められます。この機能により、Data Prepper は 1 つのシンクで任意の数のインデックスを扱えます。たとえば、アプリケーション識別子の異なるログがある場合、イベントをアプリケーションごとのインデックスにルーティングできます。

また、OpenSearch の既存の `routing` パラメーターを使って、ドキュメントを特定の OpenSearch シャードにルーティングできるようになりました。OpenSearch シンクに新しく追加された `routing_field` プロパティは、イベントのプロパティを使って OpenSearch 内でのルーティング先を指定します。ほとんどのユーザーは、ドキュメント ID の生成を OpenSearch に任せ、その ID からシャードを決めさせる方法を選びます。今回のリリースで、これらの値を Data Prepper から明示的に指定することもできるようになりました。

ルーティングフィールドとあわせて、ドキュメント ID の指定にネストしたフィールドを使えるようにしました。これまでは、ドキュメント ID として使いたい値を、イベントのルートにあるフィールドへコピーするしかありませんでした。

## 型変換

Data Prepper の [mutate プロセッサー群](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/mutate-event-processors#mutate-event-processors)に、新しく [convert entry](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/mutate-event-processors#convertentryprocessor) が加わりました。この機能は値をある型から別の型に変換します。条件付きルーティングの条件式で特に役立ちます。

たとえば、パイプラインで次のプロセッサーを使うと、`status` キーの値を `integer` に変換できます。

```yaml
...
processor:
  - convert_entry_type:
      key: "status"
      type: "integer"
...
```

## その他の改善

ここまでに紹介した新機能に加えて、Data Prepper 2.1.0 には次のような重要な改善が含まれています。

- OpenSearch シンクを持つ Data Prepper のパイプラインは、パイプラインの初期化時にシンクが利用できない場合、失敗せずに OpenSearch の起動を待つようになりました。
- OpenSearch シンクで、インデックスマッピングと Index State Management (ISM) テンプレートのファイルを Amazon Simple Storage Service (Amazon S3) バケットから読み込めるようになりました。
- Data Prepper の式で、等値演算子を使った条件に `null` 値のキーワードを書けるようになりました。
- パイプラインの安定性を高めるため、Java ヒープ使用量に対するサーキットブレーカーを追加しました。サーキットブレーカーが作動すると、ソースは新しいデータの受け付けを止め、プロセスのクラッシュを防ぎます。

変更点の一覧は[リリースノート](https://github.com/opensearch-project/data-prepper/releases/tag/2.1.0)を参照してください。

## 使ってみる

Data Prepper は、OpenSearch の Download & Get Started ページから[ダウンロード](https://opensearch.org/downloads.html)するか、Docker コンテナとしてインストールできます。安定性の向上、追加された管理オプション、新機能を利用するために、メンテナーはすべてのユーザーに Data Prepper 2.1.0 へのアップデートを勧めています。

また、Data Prepper 2.2 の開発もすでに始まっています。詳しくは[ロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。
