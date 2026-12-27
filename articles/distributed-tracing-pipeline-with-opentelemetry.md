---
title: "[翻訳] OpenTelemetry Collector、Data Prepper、OpenSearch で分散トレーシングパイプライン構築"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opentelemetry", "dataprepper", "jaeger", "kubernetes"]
publication_name: "opensearch"
published: true
published_at: 2021-12-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/distributed-tracing-pipeline-with-opentelemetry/

ここ数年、マイクロサービスやサービスメッシュが注目を集めるにつれて、アプリケーションの開発と運用におけるオブザーバビリティの重要性は急速に高まっています。分散サービスの挙動は予測しにくいものです。どれだけ手を尽くしても、こうしたシステムでは障害や性能のボトルネックは避けられず、しかも原因の切り分けが困難です。このような環境では、アプリケーションの挙動を深く把握できることが、ソフトウェア開発チームと運用担当者にとって欠かせません。

オブザーバビリティのツールは今も増え続けています。特にメトリクス、エラーログ、分散トレースの分野で顕著です。これらの情報は、サービスの性能を最適化したり、問題をトラブルシューティングしてサービスの信頼性を高めたりするうえで役立ちます。こうした背景から、トレースデータを取り込み、処理し、可視化したうえでクエリやアラートに使える分散トレーシングパイプラインを作ることには意味があります。

[Dow Jones](https://www.dowjones.com/) でも、アプリケーションとマイクロサービスを [EKS](https://docs.aws.amazon.com/whitepapers/latest/overview-deployment-options/amazon-elastic-kubernetes-service.html) と [Istio](https://istio.io/) をベースにしたサービスメッシュへ移行していく中で、同じ取り組みを始めました。サービスメッシュが生成するテレメトリデータから導いた要件は、私たちのトレース量に合わせてスケールでき、ホストや実装言語に関係なくアプリケーションで使える分散トレーシングパイプラインを持つことでした。OpenTelemetry はトレース、メトリクス、ログを全面的にサポートし、単一の実装を提供しているため、この構想にぴったり合いました。

OpenTelemetry (OTEL) は OpenTracing と OpenCensus が統合して生まれたプロジェクトです。CNCF の incubating プロジェクトで、コントリビューション数では CNCF で 2 番目に活発です。OTEL は発足当初から、テレメトリデータの収集と転送の方法を標準化する単一の API とライブラリ群の提供を目指してきました。

[OpenTelemetry プロジェクトで最初に stable に到達したコンポーネントはトレーシングでした](https://opentelemetry.io/status/)。その後、コレクター以外のほぼすべてのトレースコンポーネントが stable の成熟度に達し、メトリクスも順調に進み、ログの初期作業も始まっています。Dow Jones では、OpenTelemetry プロジェクトをベースにした分散トレーシングパイプラインを本番稼働させました。本記事では、私たちの構成で採用した設計判断のいくつかと、自分で構築するためのソースコードを紹介します。

## トレーシングパイプラインのコンポーネント

パイプラインの中核に OpenTelemetry を据えることは決まっていましたが、それ以外にトレースの保存先 (sink)、トレースを可視化してクエリするツール、そしてフェデレーション型のアーキテクチャを作るためにトレースをエクスポートするツールを決める必要がありました。検討を重ねた結果、以下のコンポーネントを採用しました。

- OpenTelemetry: トレースデータの生成、伝播、収集、処理、エクスポートに使います。

- OpenSearch: トレースの保存先 (sink) として使います。

  OpenSearch は、Apache 2.0 ライセンスの Elasticsearch 7.10.2 と Kibana 7.10.2 から派生した、コミュニティ主導のオープンソースの検索・分析スイートです。マネージドの Trace Analytics プラグイン、可視化とユーザーインターフェイスを担う OpenSearch Dashboards も備えています。

- Data Prepper と Jaeger: OpenTelemetry のトレースデータを、OpenSearch Dashboards と Jaeger の両方が解釈できる形式に変換して OpenSearch にエクスポートします。Jaeger と OpenSearch Dashboards はいずれ OpenTelemetry Protocol (OTLP) のトレースをネイティブに扱えるようになる予定なので、この変換処理は近いうちに不要になるはずです。

  [Jaeger](https://www.jaegertracing.io/) は、サービス呼び出しの連鎖全体のデータを分析してリクエストやトランザクションを追跡・計測するツールで、マイクロサービスアーキテクチャのレイテンシの問題を把握しやすくします。分散トレーシング専用のツールで、サービスをまたいでトレースやスパンをクエリできるシンプルな Web UI を持っています。Jaeger では、個々のトレースについて、関連するトレースとスパンの実行をウォーターフォール形式のグラフで確認できます。各トレースでのサービス呼び出し、各サービスと各スパンでの所要時間、エラーを含む各スパンのペイロード内容も確認できます。

  Data Prepper は OpenSearch の新しいコンポーネントです。OpenTelemetry Collector からトレースデータを受け取り、集約、変換、正規化して、OpenSearch Dashboards で分析・可視化できる形にします。

- OpenSearch の Trace Analytics プラグイン: トレースの可視化とクエリに使います。

  Trace Analytics プラグインは、トレースデータを Trace Group ビューと Service Map ビューに集約し、トレースデータからアプリケーションの性能を監視できるようにします。個々のトレースを検索・分析するだけでなく、これらの機能を使うことで、開発者は問題が起きてから対処するのではなく、アプリケーションの性能問題を前もって見つけられます。

## アーキテクチャ

パイプラインのコンポーネントが大まかに決まった後に残った作業は、コンポーネント同士をうまく連携させ、要件どおりにスケールさせることでした。このトレーシングパイプラインはすでに本番環境で稼働しており、1 日あたり 4〜6 TB のトレースを処理しています。処理の流れを簡単にまとめると次のとおりです。

→ アプリケーションは OpenTelemetry のライブラリや API でトレースを計装し、OpenTelemetry エージェントに送信します。

→ OpenTelemetry エージェントは、マイクロサービスから受け取ったトレースを処理・バッチ化して、OpenTelemetry のゲートウェイコレクターに送信します。

→ コレクターはトレースを処理・サンプリングし、バックエンドにエクスポートします。私たちの構成ではバックエンドは Data Prepper と Jaeger collector です。これらのバックエンドがデータを変換して OpenSearch にエクスポートします。

→ OpenSearch Dashboards の Trace Analytics プラグインと Jaeger が、OpenSearch 上のトレースデータを可視化し、クエリできるようにします。

![](/images/distributed-tracing-pipeline-with-opentelemetry/8debb178767d.png)

ここからは、分散トレーシングパイプラインの中をトレースが流れる順に、さらに詳しく見ていきます。

## 詳細

### Step 1: トレースの生成と伝播

#### トレースの生成

分散トレーシングパイプラインを使うには、まずトレースを生成し、伝播させる必要があります。OpenTelemetry は API や SDK などのツール群を提供しており、よく使われる言語やフレームワークと連携して、OTLP や OpenTelemetry Collector といった OpenTelemetry のエコシステムに組み込めるようになっています。

OpenTelemetry は、各ツールが stable になるまでの状況を追える[ステータスページ](https://opentelemetry.io/status/)を公開しています。また、サービスの分散トレースを[手動計装または自動計装](https://opentelemetry.io/docs/concepts/instrumenting/)で生成する方法のドキュメントも用意しています。

このドキュメントに沿って進めれば、サービスで標準的な OTEL トレースを生成できるはずです。

#### トレースの伝播

サービスでトレースを生成できたら、それらを分散トレースにするためにコンテキスト伝播が必要です。コンテキスト伝播は、サービス間やプロセス間でコンテキストを受け渡す仕組みです。コンテキストはリクエストに注入され、受け取ったサービスがそれを取り出します。取り出したコンテキストは、新しいスパンの親として使われます。そのサービスがさらに別のリクエストを送る場合は、他のサービスに向けてコンテキストを注入し、同じことが繰り返されます。

OpenTelemetry が対応しているコンテキスト伝播のプロトコルはいくつかあります。

- [W3C Trace-Context HTTP Propagator](https://w3c.github.io/trace-context/)

- [B3 Zipkin HTTP Propagator](https://github.com/openzipkin/b3-propagation)

この方式は、私たちのサービスメッシュ PaaS とよく合います。Istio は Envoy の分散トレーシング機能を使っており、最初からトレーシングとの連携機能を備えているためです。具体的には、Istio にはさまざまなトレーシングバックエンドをインストールし、プロキシがトレースのスパンを自動でバックエンドに送るよう設定するオプションがあります。ただし、プロキシがスパン情報を送ったときにスパンを 1 つのトレースへ正しく関連付けられるように、アプリケーション側で [B3 Zipkin HTTP Propagator](https://github.com/openzipkin/b3-propagation) のヘッダーを伝播させる必要があります。これは OpenTelemetry がサポートするコンテキスト伝播プロトコルでもあるので、OpenTelemetry ともそのまま連携できます。

### データの収集

トレースデータを生成してサービス間で伝播できるようになったら、次はテレメトリデータの収集です。OpenTelemetry プロジェクトは [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) でこれを実現しています。OpenTelemetry Collector は、テレメトリデータの受信、処理、エクスポートをベンダーに依存しない形で実装したものです。オープンソースのオブザーバビリティデータ形式に対応して 1 つ以上のバックエンドへエクスポートするために、複数のエージェントやコレクターを動かし、運用し、保守する必要がなくなります。さらに、コレクターを使うことでエンドユーザーが自分のデータを管理できます。計装ライブラリがテレメトリデータをエクスポートする既定の送信先もコレクターです。

OpenTelemetry のバイナリには主に 2 つのデプロイ方法があります。本番ワークロードでは、両方を組み合わせることが推奨されています。

- エージェント: アプリケーションと一緒に、またはアプリケーションと同じホスト上で動くコレクターインスタンスです (バイナリ、サイドカー、DaemonSet など)。

- ゲートウェイ: 独立したサービスとして動く 1 つ以上のコレクターインスタンスです (コンテナや Deployment など)。通常はクラスター、データセンター、リージョンごとに配置します。

今回の構成では、エージェントとゲートウェイを組み合わせてデプロイします。

### Step 2: OpenTelemetry エージェント

OpenTelemetry エージェントを DaemonSet としてデプロイし、すべての EKS ワーカーノードでトレースを受信、処理、エクスポートします。エージェントは、テレメトリデータを受信 (push 型と pull 型の両方) できるほか、カスタムタグやインフラストラクチャ情報などのメタデータをテレメトリデータに付加できます。さらに、バッチ処理、リトライ、暗号化、圧縮など、本来ならクライアント側の計装で扱う必要がある処理をエージェントに任せられます。

Kubernetes (k8s) クラスターでは、エージェントを DaemonSet とサイドカーのどちらでもデプロイできます。テスト環境でパイプラインを作っていて、Kubernetes Deployment としてデプロイされた (水平スケール可能な) OpenTelemetry Collector に直接トレースを送りたい場合は、このステップを省略することもできます (推奨はしません)。

![](/images/distributed-tracing-pipeline-with-opentelemetry/f3cb8de229a9.png)

:::details クリックして展開: OpenTelemetry エージェントの K8s マニフェスト
```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: otel-agent-conf
  namespace: tracing
  labels:
    app: opentelemetry
    component: otel-agent-conf
data:
  otel-agent-config: |
    receivers:
      otlp:
        protocols:
          grpc:
          http:
    exporters:
      otlp:
        endpoint: "otel-collector.tracing:4317"
        tls:
          insecure: true
        sending_queue:
          num_consumers: 20
          queue_size: 10000
        retry_on_failure:
          enabled: true
      loadbalancing:
        protocol:
          otlp:
            # all options from the OTLP exporter are supported
            # except the endpoint
            tls:
              insecure: true
            sending_queue:
              num_consumers: 20
              queue_size: 10000
            retry_on_failure:
              enabled: true
        resolver:
          dns:
            hostname: otel-collector.tracing
            port: 4317
    processors:
      resource:
        attributes:
        - key: k8s.cluster.region
          value: "region-name"
          action: insert
        - key: k8s.cluster.name
          value: "cluster-name"
          action: insert
        - key: k8s.cluster.env
          value: "environment-name"
          action: insert
      # The resource detector injects the pod IP
      # to every metric so that the k8sattributes can
      # fetch information afterwards.
      resourcedetection:
        detectors: ["eks"]
        timeout: 5s
        override: true
      memory_limiter:
        check_interval: 1s
        limit_percentage: 50
        spike_limit_percentage: 30
    extensions:
      memory_ballast:
        size_in_percentage: 20
    service:
      pipelines:
        traces/1:
          receivers: [otlp]
          processors: [memory_limiter, batch, resourcedetection, resource]
          exporters: [loadbalancing]
---
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: otel-agent
  namespace: tracing
  labels:
    app: opentelemetry
    component: otel-agent
spec:
  selector:
    matchLabels:
      app: opentelemetry
      component: otel-agent
  template:
    metadata:
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8888"
        prometheus.io/path: "/metrics"
      labels:
        app: opentelemetry
        component: otel-agent
    spec:
      containers:
        - command:
            - "/otelcontribcol"
            - "--config=/conf/otel-agent-config.yaml"
          image: otel/opentelemetry-collector-contrib:0.37.1
          name: otel-agent
          env:
            - name: POD_IP
              valueFrom:
                fieldRef:
                  fieldPath: status.podIP
            # This is picked up by the resource detector
            - name: OTEL_RESOURCE
              value: "k8s.pod.ip=$(POD_IP)"
          resources:
            limits:
              cpu: 500m #TODO - adjust this to your own requirements
              memory: 500Mi #TODO - adjust this to your own requirements
            requests:
              cpu: 100m #TODO - adjust this to your own requirements
              memory: 100Mi #TODO - adjust this to your own requirements
          ports:
            - containerPort: 55680 # Default OpenTelemetry receiver port.
              hostPort: 55680
            - containerPort: 4317 # New OpenTelemetry receiver port.
              hostPort: 4317
          volumeMounts:
            - name: otel-agent-config-vol
              mountPath: /conf
          livenessProbe:
            httpGet:
              path: /
              port: 13133 # Health Check extension default port.
          readinessProbe:
            httpGet:
              path: /
              port: 13133 # Health Check extension default port.
      volumes:
        - configMap:
            name: otel-agent-conf
            items:
              - key: otel-agent-config
                path: otel-agent-config.yaml
          name: otel-agent-config-vol
---
```
:::

### Step 3: OpenTelemetry ゲートウェイ

OpenTelemetry エージェントは、テレメトリデータを OpenTelemetry Collector のゲートウェイに転送します。ゲートウェイクラスターは独立したサービスとして動き、テールベースサンプリングなど、エージェントにはない高度な機能を提供します。また、ゲートウェイクラスターを置くことで、データの送信に必要な外部への送信経路 (egress ポイント) の数を抑えられ、API トークンの管理も 1 か所にまとめられます。ゲートウェイクラスター内の各コレクターインスタンスは互いに独立して動くので、シンプルなロードバランサーでスケールできます。今回はゲートウェイを Kubernetes の [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) としてデプロイします。

K8s の Deployment は柔軟に伸縮でき、パイプラインを流れるトレースの量に応じて Horizontal Pod Autoscaler で自動的にスケールアップ、スケールダウンできます。

![](/images/distributed-tracing-pipeline-with-opentelemetry/b3283dcce300.png)

エージェントとゲートウェイを組み合わせたアーキテクチャにすると、[Tail Sampling Processor](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md) を高い可用性で使えるようにもなります。Tail Sampling Processor を使うと、トレースのサンプリングをより賢く判断できます。特にレイテンシは、トレースが完了した後でないと計測できないため、この恩恵が大きくなります。コレクターはパイプラインの末端にあって分散トレースの全体像を把握しているので、サンプリングの判断は OpenTelemetry Collector で行い、トレースデータのうち互いに独立した部分ごとにサンプリングします。

現時点では、この processor はコレクターのインスタンスが 1 つの場合にしか動作しません。回避策として [Trace ID を考慮した負荷分散](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/exporter/loadbalancingexporter/README.md)を使い、複数のコレクターインスタンスに対応させて単一障害点を避けます。このロードバランサー exporter はエージェントの設定に追加します。この exporter は、テールベースサンプリングのために、同じトレースに属するスパンとログを常に同じバックエンドのゲートウェイコレクターへエクスポートします。

### テールベースサンプリングのためのトレースのフィルタリング

トレースのサンプリングには、複数のフィルターを組み合わせて使います。テールサンプリングのフィルターは「該当したものを選ぶ」方向の指定しかできません。いずれかのフィルターにトレースが該当すればサンプリングされ、どのフィルターにも該当しなければサンプリングされません。テールベースサンプリングのフィルターは、目的の動作になるよう組み合わせて使えます。

- latency: トレースの所要時間に基づいてサンプリングします。所要時間は、最も早い開始時刻と最も遅い終了時刻から求め、その間に何が起きたかは考慮しません。

- probabilistic: トレースのうち一定の割合をサンプリングします。

- status_code: ステータスコード (`OK`、`ERROR`、`UNSET`) に基づいてサンプリングします。

- rate_limiting: トレースごとの 1 秒あたりのスパン数に基づいてサンプリングします。

- string_attribute: 文字列属性の値の一致に基づいてサンプリングします。完全一致と正規表現の一致の両方に対応しています。

フィルターにはブロックリストの機能がないため、サンプリングしたくない特定のサービスを除いてすべてをサンプリングするための回避策を使います。`string_attribute` フィルターを使って、除外用のフィルターを作ります。このフィルターは、サンプリングしたくない特定のサービスのトレースを捨て、それ以外のトレースをすべてサンプリングします。手順は次のとおりです。

→ エージェントの設定で attribute processor を使い、すべてのトレースにキーと値のペア (例: `retain_span`/`false`) をスパン属性として追加します。

→ エージェントの設定にもう 1 つ attribute processor を追加し、サンプリングしたくない特定のサービスについてはこの値を `false` で上書きします。

→ ゲートウェイの設定で、テールベースサンプリングの string attribute フィルターに `key: retain_span` と `value: true` を指定します。`retain_span: true` 属性を持たないトレースはサンプリングされません。

:::details クリックして展開: OpenTelemetry Collector の K8s マニフェスト
```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: otel-collector-conf
  namespace: tracing
  labels:
    app: opentelemetry
    component: otel-collector-conf
data:
  otel-collector-config: |
    receivers:
      otlp:
        protocols:
          grpc:
          http:
    processors:
      # This processor inspects spans looking for matching attributes.
      # Spans that DONT MATCH this will have a new attribute added named retain-span
      # This is then used by the tail_sampling processor to only export spans that
      # have the retain-span attribute.
      # All conditions have to match here to be excluded.
      attributes/filter_spans1:
        exclude:
          match_type: strict
          attributes:
            - {key: "foo", value: "bar"}
        actions:
          - key: retain-span
            action: insert
            value: "true"
      attributes/filter_spans2:
        include:
          match_type: regexp
          regexp:
            # cacheenabled determines whether match results are LRU cached to make subsequent matches faster.
            # Cache size is unlimited unless cachemaxnumentries is also specified.
            cacheenabled: true
          span_names: ["serviceA*"]
        actions:
          - key: retain-span
            action: update
            value: "false"
      # Any policy match will make the trace be sampled !, enable regex didnt caused nothing to match
      tail_sampling:
        decision_wait: 10s
        expected_new_traces_per_sec: 300
        policies:
          [   
            {
              name: policy-retain-span,
              type: string_attribute,
              string_attribute: {key: retain-span, values: ['true']}
            },
            {
            name: rate-limiting-policy,
            type: rate_limiting,
            rate_limiting: {spans_per_second: 35}
            },
            {
            name: probabilistic-sampling,
            type: probabilistic,
            probabilistic: {sampling_percentage: 50}
            }
          ]
      # The k8sattributes in the Agent is in passthrough mode
      # so that it only tags with the minimal info for the
      # collector k8sattributes to complete
      k8sattributes:
        passthrough: true
      memory_limiter:
        check_interval: 1s
        limit_percentage: 50
        spike_limit_percentage: 30
    extensions:
      memory_ballast:
        size_in_percentage: 20
    exporters:
      logging:
        loglevel: info
      otlp/data-prepper:
        endpoint: data-prepper-headless:21890
        tls:
          insecure: true
      jaeger:
        endpoint: "http://jaeger-collector.tracing.svc.cluster.local:14250"
        tls:
          insecure: true
    service:
      pipelines:
        traces/1:
          receivers: [otlp]
          processors: [memory_limiter, k8sattributes, attributes/filter_spans1, attributes/filter_spans2, tail_sampling]
          exporters: [jaeger, otlp/data-prepper]
---
apiVersion: v1
kind: Service
metadata:
  name: otel-collector
  namespace: tracing
  labels:
    app: opentelemetry
    component: otel-collector
spec:
  ports:
    - name: otlp # Default endpoint for OpenTelemetry receiver.
      port: 55680
      protocol: TCP
      targetPort: 55680
    - name: grpc-otlp # New endpoint for OpenTelemetry receiver.
      port: 4317
      protocol: TCP
      targetPort: 4317
    - name: metrics # Default endpoint for querying metrics.
      port: 8888
  selector:
    component: otel-collector
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: otel-collector
  namespace: tracing
  labels:
    app: opentelemetry
    component: otel-collector
spec:
  selector:
    matchLabels:
      app: opentelemetry
      component: otel-collector
  minReadySeconds: 5
  progressDeadlineSeconds: 120
  replicas: 4 #TODO - adjust this to your own requirements
  template:
    metadata:
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8888"
        prometheus.io/path: "/metrics"
      labels:
        app: opentelemetry
        component: otel-collector
    spec:
      containers:
        - command:
            - "/otelcontribcol"
            - "--log-level=debug"
            - "--config=/conf/otel-collector-config.yaml"
          image: otel/opentelemetry-collector-contrib:0.37.1
          name: otel-collector
          resources:
            limits:
              cpu: 2 #TODO - adjust this to your own requirements
              memory: 4Gi #TODO - adjust this to your own requirements
            requests:
              cpu: 1 #TODO - adjust this to your own requirements
              memory: 2Gi #TODO - adjust this to your own requirements
          ports:
            - containerPort: 55680 # Default endpoint for OpenTelemetry receiver.
            - containerPort: 4317 # Default endpoint for OpenTelemetry receiver.
            - containerPort: 8888 # Default endpoint for querying metrics.
          volumeMounts:
            - name: otel-collector-config-vol
              mountPath: /conf
          livenessProbe:
            httpGet:
              path: /
              port: 13133 # Health Check extension default port.
          readinessProbe:
            httpGet:
              path: /
              port: 13133 # Health Check extension default port.
      volumes:
        - configMap:
            name: otel-collector-conf
            items:
              - key: otel-collector-config
                path: otel-collector-config.yaml
          name: otel-collector-config-vol
---
```
:::

### トレースの整形とエクスポート

ここまでで、分散トレースの生成、コンテキストの伝播、テールベースサンプリングによるサンプリングができました。次は、クエリエンジンが分析できる形にトレースデータを整形する必要があります。Dow Jones では、このデータのクエリと可視化に Jaeger を使うチームと OpenSearch Dashboards を使うチームがあります。OpenTelemetry を使えば、同じコレクターから複数のバックエンドにデータを送れます。ただし現時点では注意点が 1 つあります。[OpenSearch Dashboards の Trace Analytics プラグイン](https://opensearch.org/docs/1.2/observability-plugin/trace/ta-dashboards/)と [Jaeger](https://www.jaegertracing.io/) は、どちらも OpenTelemetry のデータを変換しないと可視化できません。そのため、最後の変換を担うサーバー側のコンポーネントが必要になります。

- Jaeger collector

  [Jaeger では、今後の Jaeger のバックエンドコンポーネントを OpenTelemetry Collector ベースにする作業が進められています](https://www.jaegertracing.io/docs/1.21/opentelemetry/)。この統合が完了すれば、OpenTelemetry Collector のすべての機能を Jaeger のバックエンドコンポーネントで使えるようになります。これが実験的な段階にある間は、Jaeger UI (query コンポーネント) がトレースデータを読み込んで可視化できるよう、OpenSearch に送る前に Jaeger collector でトレースを変換する必要があります。Jaeger collector は、Horizontal Pod Autoscaler 付きの Deployment としてデプロイします。

:::details クリックして展開: Jaeger collector の Helm チャート
```yaml
# All operations of service foo are sampled with probability 0.8 except for operations op1 and op2 which are probabilistically sampled with probabilities 0.2 and 0.4 respectively.
# All operations for service bar are rate-limited at 5 traces per second.
# Any other service will be sampled with probability 1 defined by the default_strategy.

provisionDataStore:
  cassandra: false
storage:
  type: elasticsearch
  elasticsearch:
    scheme: https
    usePassword: false
    host: "opensearch-arn.us-east-1.es.amazonaws.com"
    port: "443"

tag: 1.22.0

agent:
  enabled: false

collector:
  autoscaling:
    enabled: true
    targetMemoryUtilizationPercentage: 80
  service:
  serviceAccount:
    name: jaeger
  samplingConfig: |-
    {
      "service_strategies": [
        {
          "service": "foo",
          "type": "probabilistic",
          "param": 0.8
        },
        {
          "service": "bar",
          "type": "ratelimiting",
          "param": 5
        }
      ],
      "default_strategy": {
        "type": "probabilistic",
        "param": 1.0
      }
    }

query:
  enabled: false
```
:::

- Data Prepper

  Jaeger と同様に、OpenSearch の Trace Analytics で分散トレースを可視化するには、トレースを OpenSearch 向けに変換する必要があります。[Data Prepper](https://github.com/opensearch-project/data-prepper) は、OpenSearch の Trace Analytics 機能を提供するうえで中心となるコンポーネントです。Data Prepper は OpenSearch プロジェクトのデータ取り込みコンポーネントで、AWS Distro for OpenTelemetry Collector または OpenTelemetry Collector からテレメトリデータを集める、最後の変換を担うサーバー側コンポーネントです。集めたデータを変換してから、OpenSearch に保存してインデックスします。

  ドキュメントを前処理するために、Data Prepper ではソース、バッファー、一連の processor、sink を指定したパイプラインを設定できます。データパイプラインを設定すると、Data Prepper がソース、sink、バッファーの設定を管理し、パイプラインを設定したすべての Data Prepper インスタンス間で状態を維持します。1 つの Data Prepper インスタンスに 1 つ以上のパイプラインを設定できます。パイプラインの定義には少なくとも source と sink の属性が必要です。バッファーを指定しなければ既定のバッファーが使われ、processor を指定しなければ processor なしで動作します。Data Prepper は Horizontal Pod Autoscaler 付きの Deployment としてデプロイできます。

:::details クリックして展開: Data Prepper の K8s マニフェスト
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  namespace: tracing
  labels:
    app: data-prepper
  name: data-prepper-config
data:
  pipelines.yaml: |
    entry-pipeline:
      workers : 8
      delay: "100"
      buffer:
        bounded_blocking:
          # buffer_size is the number of ExportTraceRequest from otel-collector the data prepper should hold in memeory.
          # We recommend to keep the same buffer_size for all pipelines.
          # Make sure you configure sufficient heap
          # default value is 512
          buffer_size: 4096
          # This is the maximum number of request each worker thread will process within the delay.
          # Default is 8.
          # Make sure buffer_size >= workers * batch_size
          batch_size: 512
      source:
        otel_trace_source:
          health_check_service: true
          ssl: false
      prepper:
        - peer_forwarder:
            discovery_mode: "dns"
            domain_name: "data-prepper-headless"
            ssl: false
      sink:
        - pipeline:
            name: "raw-pipeline"
        - pipeline:
            name: "service-map-pipeline"
    raw-pipeline:
      workers : 8
      buffer:
        bounded_blocking:
          # Configure the same value as in otel-trace-pipeline
          # Make sure you configure sufficient heap
          # default value is 512
          buffer_size: 4096
          # The raw prepper does bulk request to your elasticsearch sink, so configure the batch_size higher.
          # If you use the recommended otel-collector setup each ExportTraceRequest could contain max 50 spans. https://github.com/opendistro-for-elasticsearch/data-prepper/tree/v0.7.x/deployment/aws
          # With 64 as batch size each worker thread could process upto 3200 spans (64 * 50)
          batch_size: 512
      source:
        pipeline:
          name: "entry-pipeline"
      prepper:
        - otel_trace_raw_prepper:
      sink:
        - opensearch:
            hosts:
              - "https://opensearch-arn.us-east-1.es.amazonaws.com"
            insecure: false
            aws_sigv4: true
            aws_region: "region-name"
            trace_analytics_raw: true
    service-map-pipeline:
      workers : 1
      delay: "100"
      source:
        pipeline:
          name: "entry-pipeline"
      prepper:
        - service_map_stateful:
      buffer:
        bounded_blocking:
          # buffer_size is the number of ExportTraceRequest from otel-collector the data prepper should hold in memory.
          # We recommend to keep the same buffer_size for all pipelines.
          # Make sure you configure sufficient heap
          # default value is 512
          buffer_size: 512
          # This is the maximum number of request each worker thread will process within the delay.
          # Default is 8.
          # Make sure buffer_size >= workers * batch_size
          batch_size: 8
      sink:
        - opensearch:
            hosts:
              - "https://opensearch-arn.us-east-1.es.amazonaws.com"
            insecure: false
            aws_sigv4: true
            aws_region: "region-name"
            trace_analytics_service_map: true
  data-prepper-config.yaml: |
    ssl: false
---
apiVersion: v1
kind: Service
metadata:
  namespace: tracing
  labels:
    app: data-prepper
  name: data-prepper-headless
spec:
  clusterIP: None
  ports:
    - name: "21890"
      port: 21890
      targetPort: 21890
  selector:
    app: data-prepper
---
apiVersion: v1
kind: Service
metadata:
  namespace: tracing
  labels:
    app: data-prepper
  name: data-prepper-metrics
spec:
  type: NodePort
  ports:
    - name: "4900"
      port: 4900
      targetPort: 4900
  selector:
    app: data-prepper
---
apiVersion: apps/v1
kind: Deployment
metadata:
  namespace: tracing
  labels:
    app: data-prepper
  name: data-prepper
spec:
  replicas: 4
  selector:
    matchLabels:
      app: data-prepper
  strategy:
    type: Recreate
  template:
    metadata:
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "4900"
        prometheus.io/path: "/metrics"
        sidecar.istio.io/inject: "false"
      labels:
        app: data-prepper
    spec:
      containers:
        - args:
            - java
            - -jar
            - /usr/share/data-prepper/data-prepper.jar
            - /etc/data-prepper/pipelines.yaml
            - /etc/data-prepper/data-prepper-config.yaml
            - -Dlog4j.configurationFile=config/log4j2.properties
          image: amazon/opendistro-for-elasticsearch-data-prepper:1.1.0
          imagePullPolicy: IfNotPresent
          name: data-prepper
          resources:
            limits:
              cpu: 1
              memory: 2Gi
            requests:
              cpu: 200m
              memory: 400Mi
          ports:
            - containerPort: 21890
          volumeMounts:
            - mountPath: /etc/data-prepper
              name: prepper-configmap-claim0
            - mountPath: config
              name: prepper-log4j2
      restartPolicy: Always
      volumes:
        - name: prepper-configmap-claim0
          configMap:
            name: data-prepper-config
        - name: prepper-log4j2
          configMap:
            name: data-prepper-log4j2
---
apiVersion: v1
kind: ConfigMap
metadata:
  namespace: tracing
  labels:
    app: data-prepper
  name: data-prepper-log4j2
data:
  log4j2.properties: |
    status = error
    dest = err
    name = PropertiesConfig

    property.filename = log/data-prepper/data-prepper.log

    appender.console.type = Console
    appender.console.name = STDOUT
    appender.console.layout.type = PatternLayout
    appender.console.layout.pattern = %d{ISO8601} [%t] %-5p %40C - %m%n

    rootLogger.level = warn
    rootLogger.appenderRef.stdout.ref = STDOUT

    logger.pipeline.name = com.amazon.dataprepper.pipeline
    logger.pipeline.level = info

    logger.parser.name = com.amazon.dataprepper.parser
    logger.parser.level = info

    logger.plugins.name = com.amazon.dataprepper.plugins
    logger.plugins.level = info
---
```
:::

### Sink: OpenSearch

アーキテクチャ図からわかるように、トレースの送信先と保存先には OpenSearch を使っています。[OpenSearch](https://opensearch.org/) は高速な検索機能と水平スケーラビリティを備えているため、トレースデータをはじめとするオブザーバビリティデータの保存と検索に適しています。

![](/images/distributed-tracing-pipeline-with-opentelemetry/ed0962ee08d5.png)

Jaeger collector と Data Prepper は、同じ OpenSearch クラスターにトレースを送るよう設定できます。どちらも、互いに重ならないプレフィックスを付けた名前でインデックスを作成します。OpenSearch でインデックスパターンを設定すれば、それぞれ別のビューを作れます。

- Jaeger: `jaeger-span*`

- Trace Analytics: `otel-v1-apm-span*`

Trace Analytics と Jaeger UI (query コンポーネント) は、プレフィックスに基づいてそれぞれのインデックスを分析するよう設定されているため、互いに干渉しません。これにより、1 つの OpenSearch サービスで複数のデータ形式を共存させられます。

### Step 4: 可視化

ここまで来れば、難しい部分は終わっています。分散トレースが生成され、コンテキストが伝播し、テールベースサンプリングでサンプリングされ、変換されたうえで、別々のインデックスパターンで OpenSearch にエクスポートされている状態になっているはずです。

ここからは実際にパイプラインを使って、トレースを可視化し、クエリを実行し、ダッシュボードを作成し、アラートを設定していきます。OpenSearch Dashboards の Trace Analytics プラグインは OpenSearch に付属するマネージドのプラグインですが、私たちは [Jaeger Frontend/UI](https://www.jaegertracing.io/docs/1.28/frontend-ui/) を自前でホストしています。これはシンプルな Jaeger UI で、Traces View と Traces Detail View で分散トレースをクエリできます。私たちは Jaeger Query を EKS クラスター内に Deployment としてデプロイしています。Jaeger Query は Horizontal Pod Autoscaler 付きの Deployment としてもデプロイできます。

![](/images/distributed-tracing-pipeline-with-opentelemetry/757ac29b77bc.png)

- Jaeger UI (Query)

  Jaeger でトレースを可視化するには、Jaeger Query を動かす必要があります。Jaeger Query は API エンドポイントと React/JavaScript の UI を提供します。このサービスはステートレスで、通常はロードバランサーの背後で動かします。

:::details クリックして展開: Jaeger Query の Helm チャート
```yaml
# All operations of service foo are sampled with probability 0.8 except for operations op1 and op2 which are probabilistically sampled with probabilities 0.2 and 0.4 respectively.
# All operations for service bar are rate-limited at 5 traces per second.
# Any other service will be sampled with probability 1 defined by the default_strategy.

provisionDataStore:
  cassandra: false
storage:
  type: elasticsearch
  elasticsearch:
    scheme: https
    usePassword: false
    host: "opensearch-arn.us-east-1.es.amazonaws.com"
    port: "443"

tag: 1.22.0

agent:
  enabled: false

collector:
  enabled: false

query:
  enabled: true
  agentSidecar:
    enabled: false
  service:
    type: LoadBalancer
    port: 443
    annotations:
      service.beta.kubernetes.io/aws-load-balancer-ssl-cert: ""
      service.beta.kubernetes.io/aws-load-balancer-internal: 0.0.0.0/0
  config: |-
    {
      "dependencies": {
        "dagMaxNumServices": 200,
        "menuEnabled": true
      },
      "menu": [
    {
      "label": "Open Telemetry Resources",
      "items": [
        {
          "label": "Open Telemetry Client Instrumentation",
          "url": "https://opentelemetry.io/docs/"
        }
          ]
        }
      ],
      "archiveEnabled": true,
      "search": {
        "maxLookback": {
          "label": "7 Days",
          "value": "7d"
        },
        "maxLimit": 1500
      }
    }

spark:
  enabled: false

esIndexCleaner:
  enabled: false

esRollover:
  enabled: false

esLookback:
  enabled: false
```
:::

OpenSearch Dashboards の Trace Analytics は、アプリケーションを計装し直さなくても使えます。パイプラインにトレースが流れ始めると、OpenSearch に `otel-v1*` というプレフィックスのインデックスが作成されるはずです。インデックスが作成されると、OpenSearch Dashboards の Trace Analytics プラグインでトレースを可視化できるようになります。サービスマップ、エラーとスループットのグラフ、サービスごとのウォーターフォール形式のトレースビューも表示されます。

![](/images/distributed-tracing-pipeline-with-opentelemetry/e347f518c378.png)

## テスト

これで分散トレーシングパイプラインができました。次は、トレースを生成してエージェントにエクスポートするアプリケーションを起動します。アプリケーションのコードや、手動計装と自動計装のどちらを使うかによって手順は変わりますが、[OpenTelemetry の計装ドキュメント](https://opentelemetry.io/docs/)を読めば始められるはずです。

この構成では、OTEL エージェントは DaemonSet として動いています。サービスからは、同じホスト (ワーカーノード) 上のエージェントにトレースをエクスポートします。ホストの IP は、[Kubernetes の Downward API](https://kubernetes.io/docs/tasks/inject-data-application/downward-api-volume-expose-pod-information/#capabilities-of-the-downward-api) で環境変数 `HOST_IP` に設定して取得できます。この環境変数を、計装コードで送信先アドレスとして参照します。

アプリケーションのマニフェストで、環境変数 `HOST_IP` を注入していることを確認してください。

```yaml
env:
  - name: HOST_IP
    valueFrom:
      fieldRef:
          fieldPath: status.hostIP
```

パイプラインを構築するには、Kubernetes マニフェストファイルと (Jaeger 用の) Helm チャートを適用します。マニフェストは本記事の本文に掲載しているほか、参照しやすいように [opensearch-blog GitHub リポジトリ](https://github.com/dowjones/opensearch-blog/tree/master/source)にも置いてあります。

## 今後の予定

EKS クラスター上で動く、OpenTelemetry プロジェクトをベースにしたスケーラブルな分散トレーシングパイプラインを構築しました。私たちが OpenTelemetry に移行した大きな理由の 1 つは、トレースだけでなくメトリクスやログも含めたテレメトリデータの取り込み、処理、エクスポートを単一のバイナリにまとめることでした。[パイプライン](https://github.com/open-telemetry/opentelemetry-collector/blob/main/docs/design.md#pipelines)を作成すれば、テレメトリデータを好きなオブザーバビリティプラットフォームに向けて複数のバックエンドへエクスポートできます。

Data Prepper 1.2 (2021 年 12 月) のリリースでは、Fluent Bit から OpenSearch にログを送り、Grok でログを加工できるようになる予定です。こうして取り込んだログを OTEL コレクターから届くトレースと関連付ければ、OpenSearch Dashboards でサービスの問題をさらに掘り下げて調べられます。1 つの統合されたビューでサービスを調査できるようになるため、開発者と運用担当者にとって強力な機能になるはずです。

そうなると、次のステップは自然と、このパイプラインを分散トレーシングだけのパイプラインから分散テレメトリパイプラインへと拡張していくことになります。

コメント、質問、訂正があれば、[Twitter](https://twitter.com/kub3rkaul) か、メール (kuber.kaul@dowjones.com) でお知らせいただくか、GitHub Issue を作成してください。

[EP チーム](https://github.com/orgs/newscorp-ghfb/teams/dj-ep/members)と [Chris Nelligan](https://github.com/nelliganc) に感謝します。

アーキテクチャ図は [cloudcraft.io](https://www.cloudcraft.co/) で作成しました。
