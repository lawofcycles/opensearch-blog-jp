---
title: "[翻訳] OpenSearch KEDA スケーラーで Kubernetes ワークロードをスケーリングする"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "kubernetes", "keda", "observability", "opentelemetry"]
publication_name: "opensearch"
published: true
published_at: 2026-07-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/scaling-kubernetes-workloads-with-the-opensearch-keda-scaler/

:::message
**TL;DR:** OpenSearch KEDA スケーラー (SAP がコントリビュートし、KEDA 2.20 以降で利用可能) を使うと、OpenSearch のクエリ結果を指標にして Kubernetes ワークロードをスケーリングできます。別途メトリクスパイプラインを用意する必要はありません。ログやトレースがすでに OpenSearch に入っているなら、429 エラーの件数や p95 レイテンシをサーバー側で計算し、その値をそのままスケーリングの指標に使えます。OpenSearch の検索テンプレートと組み合わせれば、クエリをパラメータ化し、単体でテストでき、複数のサービスで再利用できます。
:::

Kubernetes は、CPU とメモリの使用量に基づいてワークロードをスケーリングする機能を標準で備えています。しかし実際のスケーリング判断は、ログやトレース、キューの状態など、別の場所にある指標をもとに行うことがよくあります。[KEDA](https://keda.sh/) は、Kubernetes のコントロールプレーンの外で発生する任意のイベントに基づいて Kubernetes ワークロードをスケーリングできるようにし、この不足を補います。SAP がコントリビュートし KEDA 2.20 で導入された OpenSearch スケーラーを使えば、OpenSearch にすでに保存されているデータをスケーリングの指標として使えます。このスケーラーは、セルフマネージドでもクラウドでも、あらゆる OpenSearch のデプロイ環境で動作します。

## KEDA とは

KEDA は、イベント駆動でワークロードを自動スケーリングする機能を Kubernetes に追加する CNCF プロジェクトです。標準の Kubernetes Horizontal Pod Autoscaler (HPA) を置き換えるのではなく、HPA と併用します。HPA はリソースメトリクスに基づいてワークロードをスケーリングしますが、KEDA はメッセージキュー、データベース、HTTP エンドポイント、OpenSearch などの外部ソースにクエリを発行して値を取り出し、その値でレプリカ数を制御します。レプリカ数を 0 にすることもできます。サポートされているソースと設定オプションの一覧は [KEDA のドキュメント](https://keda.sh/docs/) を参照してください。

## OpenSearch の値でスケーリングする理由

OpenSearch は、オブザーバビリティデータの保存先として広く使われています。OpenTelemetry や Fluent Bit で収集したログや、計装したアプリケーションから送られる分散トレースがその例です。こうしたデータには、サービスの実際の状態や負荷を表す指標が多く含まれています。OpenSearch スケーラーを使えば、それらの指標を Kubernetes に渡すための専用のメトリクスパイプラインを構築しなくても、OpenSearch に直接クエリを発行して取得できます。

[OpenSearch のアラート機能](https://opensearch.org/docs/latest/observing-your-data/alerting/index/) を使ったことがある方には、見覚えのある仕組みだと思います。クエリを定期的に実行し、しきい値と比較し、アクションを実行するという流れです。KEDA スケーラーも同じロジックに従いますが、アクションは通知ではなく、クラスタと直接連携した Kubernetes のスケーリング判断です。2 つの機能は補い合う関係にあり、アラート機能は人に向けた通知に、KEDA はインフラの自動対応に使います。

以下の 2 つのシナリオで具体的に説明します。

### 429 レスポンスの発生率でスケーリングする

アプリケーションが HTTP 429 (Too Many Requests) レスポンスを返し始めたら、それは過負荷であることを明示的に示しています。アクセスログを OpenSearch に保存していれば、直近の一定時間内の 429 レスポンスの件数を数え、その件数をスケーリングの指標に使えます。件数が増えると KEDA はレプリカを追加し、0 に戻るとワークロードを再びスケールダウンします。指標とスケーリングの対応が直接的で、指標の意味も明確です。

### p95 リクエストレイテンシでスケーリングする

スループットのメトリクスだけでは、サービスが飽和しているのではなく遅くなっている状況を見逃すことがあります。分散トレースを OpenSearch に保存していれば、OpenSearch の percentiles 集計を使って、直近の一定時間のリクエスト処理時間の 95 パーセンタイルを計算できます。p95 がしきい値 (たとえば 500 ms) を超えると、KEDA がワークロードをスケールアップします。集計の計算は OpenSearch がサーバー側で行い、KEDA は計算結果の数値を読むだけです。このパターンから、両者を組み合わせる利点がわかります。OpenSearch のクエリ言語で書けるロジックはすべて、そのままスケーリングのロジックとして使えます。

## OpenSearch の検索テンプレート

KEDA の設定にクエリの JSON をそのまま埋め込む代わりに、OpenSearch ではクエリを [検索テンプレート](https://opensearch.org/docs/latest/search-plugins/search-template/) として保存し、パラメータ化できます。検索テンプレートは名前付きのパラメータを持つ保存済みスクリプトで、パラメータはクエリの実行時に置換されます。p95 レイテンシのクエリでは時間の範囲を変えたくなるので、検索テンプレートが適しています。以下に例を示します。

```json
PUT _scripts/request-latency-p95
{
  "script": {
    "lang": "mustache",
    "source": {
      "size": 0,
      "query": {
        "bool": {
          "filter": [
            { "term":  { "span.kind": "SPAN_KIND_SERVER" } },
            { "range": { "endTime": { "gte": "now-{{lookback}}", "lte": "now" } } }
          ]
        }
      },
      "aggs": {
        "latency_p95": {
          "percentiles": {
            "field": "durationInNanos",
            "percents": [95]
          }
        }
      }
    }
  }
}
```

このテンプレートは名前で呼び出し、`lookback` をパラメータとして渡せます。

```json
GET otel-v1-apm-span*/_search/template
{
  "id": "request-latency-p95",
  "params": {
    "lookback": "5m"
  }
}
```

OpenSearch は `{{lookback}}` を `5m` に置き換え、集計結果を返します。

```json
{
  "aggregations": {
    "latency_p95": {
      "values": {
        "95.0": 46892376.34360143
      }
    }
  }
}
```

`aggregations.latency_p95.values.95.0` の値 (この例では約 46.9 ms) を KEDA が読み取り、目標のしきい値と比較します。検索テンプレートを使うと KEDA のマニフェストが読みやすくなり、スケーラーに組み込む前にクエリを単体でテストできます。

## OpenSearch KEDA スケーラーの設定

以下の例を適用する前に、Kubernetes クラスタに KEDA をインストールし、クラスタ内から OpenSearch に接続できるようにしておく必要があります。Helm やプレーンな YAML マニフェストを使ったインストール方法は、[KEDA のデプロイに関するドキュメント](https://keda.sh/docs/2.20/deploy/) を参照してください。

スケーラーは、`ScaledObject` 内のトリガーとして設定します。主なパラメータは以下のとおりです。

| パラメータ | 説明 |
|:--|:--|
| `addresses` | OpenSearch の host:port アドレスをカンマ区切りで並べたリスト |
| `index` | クエリ対象のインデックス (複数ある場合はセミコロン区切りのリスト) |
| `searchTemplateName` | 保存済みの検索テンプレートの名前 (`query` とは同時に指定できない) |
| `parameters` | 検索テンプレートに渡す `key:value` ペアをセミコロンで区切ったもの |
| `valueLocation` | レスポンス内のメトリクス値の位置を指す [GJSON](https://github.com/tidwall/gjson) のパス式 |
| `targetValue` | KEDA がスケーリングを開始するしきい値 |
| `activationTargetValue` | KEDA がレプリカ数 0 の状態からワークロードを起動するしきい値 (デフォルト: 0) |

### 例: 429 レスポンスの発生率でスケーリングする

429 のケースでは変えたいパラメータがないので、検索テンプレートよりもクエリを直接書く方が自然です。まず、OpenSearch の認証情報を格納した Kubernetes Secret を作成します。KEDA では、スケーリングの設定にパスワードを直接書く代わりに `TriggerAuthentication` リソースを使い、認証情報を設定から切り離します。

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: opensearch-credentials
type: Opaque
stringData:
  password: <your-password>
---
apiVersion: keda.sh/v1alpha1
kind: TriggerAuthentication
metadata:
  name: opensearch-auth
spec:
  secretTargetRef:
    - parameter: password
      name: opensearch-credentials
      key: password
```

次に、トリガーにクエリを直接埋め込んだ `ScaledObject` を作成します。

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: my-deployment-scaler
spec:
  scaleTargetRef:
    name: my-deployment
  minReplicaCount: 1
  maxReplicaCount: 10
  triggers:
    - type: opensearch
      metadata:
        addresses: "https://opensearch.example.com:9200"
        index: "logs-otel-v1*"
        query: |
          {
            "size": 0,
            "query": {
              "bool": {
                "filter": [
                  { "term":  { "attributes.http.response.status_code": 429 } },
                  { "range": { "@timestamp": { "gte": "now-5m" } } }
                ]
              }
            }
          }
        valueLocation: "hits.total.value"
        targetValue: "10"
        activationTargetValue: "1"
        username: "admin"
      authenticationRef:
        name: opensearch-auth
```

ここでは `valueLocation` に、クエリが返すドキュメント件数である `hits.total.value` を指定しています。必要なのは合計件数だけなので、`size` を `0` にしてドキュメント本体を取得しないようにしています。直近 5 分間に該当するレスポンスが 10 件を超えると、KEDA はすぐにワークロードをスケールアップします。

時間の範囲を決めるときは、取り込みの遅延を考慮してください。ログやトレースが出力されてから OpenSearch に届くまでに 2 分かかる場合、範囲を 1 分にするとクエリは常に 0 件を返します。ほとんどのパイプラインでは、5〜10 分の範囲から始めるのが無難です。その代わり、急なスパイクへの反応は少し遅くなります。

### 例: p95 レイテンシでスケーリングする

まず、検索テンプレート `request-latency-p95` を OpenSearch に保存します。次に、上で定義したものと同じ `TriggerAuthentication` を参照する `ScaledObject` を作成します。

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: my-deployment-scaler
spec:
  scaleTargetRef:
    name: my-deployment
  minReplicaCount: 1
  maxReplicaCount: 10
  triggers:
    - type: opensearch
      metadata:
        addresses: "https://opensearch.example.com:9200"
        index: "otel-v1-apm-span*"
        searchTemplateName: "request-latency-p95"
        parameters: "lookback:5m"
        valueLocation: "aggregations.latency_p95.values.95\\.0"
        targetValue: "500000000"
        username: "admin"
      authenticationRef:
        name: opensearch-auth
```

`valueLocation` フィールドでは GJSON のパス構文を使って OpenSearch のレスポンス JSON をたどり、p95 の値を取り出します。KEDA はこの値を `targetValue` (500,000,000 ナノ秒、つまり 500 ms) と比較し、その比率に応じてレプリカ数を調整します。

## クエリの対象を特定のワークロードに絞る

ここまでの例では、インデックス内のすべてのスパンを対象にクエリを発行していました。実際のクラスタでは複数のサービスが同じインデックスにトレースを書き込むので、クエリの対象をスケーリングするワークロードに絞る必要があります。[OpenTelemetry のセマンティック規約](https://opentelemetry.io/docs/specs/semconv/resource/k8s/) は、この目的に使える Kubernetes の標準リソース属性を定義しています。対象を絞るのに特に役立つのは次の 2 つです。

- `k8s.deployment.name`: Kubernetes Deployment の名前
- `k8s.namespace.name`: Deployment が動作している namespace

これらの属性は、デフォルトではコンテナ内から参照できません。OpenTelemetry Collector や Fluent Bit のように Kubernetes の情報を扱えるコレクターを使うか、OTel SDK で明示的に付与するように設定して、計装の段階で追加する必要があります。これらの属性をテンプレートのパラメータにすれば、同じ検索テンプレートを複数のサービスで再利用できます。

```json
PUT _scripts/request-latency-p95-by-deployment
{
  "script": {
    "lang": "mustache",
    "source": {
      "size": 0,
      "query": {
        "bool": {
          "filter": [
            { "term": { "span.kind": "SPAN_KIND_SERVER" } },
            { "term": { "resource.attributes.k8s.deployment.name": "{{deployment}}" } },
            { "term": { "resource.attributes.k8s.namespace.name": "{{namespace}}" } },
            { "range": { "endTime": { "gte": "now-{{lookback}}", "lte": "now" } } }
          ]
        }
      },
      "aggs": {
        "latency_p95": {
          "percentiles": {
            "field": "durationInNanos",
            "percents": [95]
          }
        }
      }
    }
  }
}
```

`ScaledObject` では、スケーリング対象の Deployment 自身の名前をパラメータの値として渡します。

```yaml
parameters: "lookback:5m;deployment:my-service;namespace:my-namespace"
```

Deployment の名前は `ScaledObject` を書く時点でわかっているので、スケーリングするワークロードごとに、自分自身を指すパラメータを持つ `ScaledObject` を用意します。テンプレート自体は共有したままです。

429 の例のようなログベースのクエリにも、同じ考え方を適用できます。ログレコードには通常、出力元のワークロードを識別する `service.name` 属性や Kubernetes のリソース属性が含まれています。これを `term` フィルターとして追加すれば、件数を数える対象を特定の Deployment に絞れます。

## 次のステップ

OpenSearch スケーラーは KEDA 2.20 以降で利用できます。パラメータの完全なリファレンスと、相互 TLS を含む認証の追加例は [KEDA OpenSearch スケーラーのドキュメント](https://keda.sh/docs/2.20/scalers/opensearch/) に掲載されています。

すでにログやトレースを OpenSearch に保存しているなら、メトリクスパイプラインを追加しなくても、そのオブザーバビリティデータを Kubernetes のスケーリング判断に直接使えます。
