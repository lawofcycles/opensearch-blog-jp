---
title: "[翻訳] Bottlerocket 上で Fluent Bit と OpenSearch を使って kubelet のログを収集する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "kubernetes", "bottlerocket", "fluentbit"]
publication_name: "opensearch"
published: true
published_at: 2022-07-20
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/bottlerocket-k8s-fluent-bit/

久しぶりに OpenSearch について書けるのがうれしいです。

本記事では、[Bottlerocket](https://github.com/bottlerocket-os/bottlerocket) を使った [Kubernetes](https://kubernetes.io/) 上で [OpenSearch Operator](https://github.com/Opster/opensearch-k8s-operator) を使って OpenSearch を動かし、さらに [Fluent Bit](https://fluentbit.io/) を追加して同じ Kubernetes クラスターのノードからログを収集する方法を紹介します。盛りだくさんに聞こえるかもしれませんが、心配はいりません。1 つずつ順に進めていきます。OpenSearch についてはご存じという前提で進めますが、それ以外のコンポーネントは次のとおりです。

- **OpenSearch Operator for Kubernetes** は、Kubernetes 環境での OpenSearch と OpenSearch Dashboards の設定を管理し、その詳細を抽象化します。
- **Fluent Bit** はログの処理と転送を行うツールです。本記事では、生のログを受け取って OpenSearch に送り、OpenSearch 側で処理させるために使います。
- **Bottlerocket** は、Kubernetes クラスターのノードで使う、コンテナ向けに最適化されたオープンソースの Linux ディストリビューションです。

この中で最もなじみが薄いのはおそらく Bottlerocket なので、他と何が違うのかを詳しく見ておきます。ほとんどの Linux ディストリビューションは汎用です。さまざまな種類のマシンで、多様なワークロードを動かせます。たとえば Ubuntu は、ノート PC でもクラウドのインスタンスでも使えます。汎用であるためには用途を前提にできないので、OS の汎用性を支えるために幅広いソフトウェアを含める必要があります。一方で、ルーター向けの OpenWrt や、[Doom を動かすことだけに最適化したもの](https://hackaday.com/2022/06/09/a-linux-distribution-for-doom/) のように、特定の用途に最適化した Linux ディストリビューションも数多くあります。これらのディストリビューションは目的こそまったく違いますが、不要なものを取り除き、必要なものだけを加えるという考え方は共通しています。Bottlerocket の目的は、コンテナをホストすることだけです。現在、Bottlerocket は EC2、VMware vSphere、ベアメタルで動かせます。今後は対応プラットフォームとハードウェアを増やす予定です。

コンテナのホストに実際に必要なものは、意外なほど少なくて済みます。Bottlerocket の大きな違いは、シェルがないことと、ルートファイルシステムが読み取り専用であることの 2 点です。シェルの代わりに、containerd を systemd から直接起動します。containerd は 2 つの独立したインスタンスとして動いています。1 つはオーケストレーションされるコンテナをホストするためのもので、もう 1 つは「ホストコンテナ」用です。ホストコンテナは、運用・管理の目的にだけ使う特権コンテナです。ノードの設定や操作には [Bottlerocket の API](https://github.com/bottlerocket-os/bottlerocket/tree/develop/sources/api/apiclient) を使います。この API は特権コンテナからしか使えません。起動に時間のかかるシェルやスクリプト、インタープリター型のソフトウェアを立ち上げる必要がないので、ノードの起動や再起動が速くなります。シェルがないことで、攻撃対象となる範囲も小さくなります。

![](/images/bottlerocket-k8s-fluent-bit/19cbbe0fcdae.png)

ただし、これによって困ることもあります。シェルがないのに、OpenSearch 用にノードを設定したり、ノードに Fluent Bit をインストールしたりするにはどうすればよいのでしょうか。その答えは、この先を読み進めるとわかります。

## OpenSearch を動かすためのノードの準備

### Bottlerocket ノードのセットアップ

OpenSearch には、Linux の設定 [`vm.max_map_count` に関する特別な要件](https://opensearch.org/docs/latest/opensearch/install/important-settings/) があります。この値は 262144 以上でなければならず、コンテナを動かしているホストマシン側でも設定が必要です。通常は `sysctl` を手動で実行するか、`/etc/sysctl.conf` に値を設定します。シェルがなく、ルートファイルシステムが読み取り専用の環境では難しそうに聞こえますが、実際にはそれほど大変ではありません。

必要な機能は、シェルや設定スクリプトの代わりに Bottlerocket API が提供しています。各ノードで API と `apiclient` を使えば設定できます。

```bash
apiclient set --json '{"kernel": {"sysctl": {"vm.max_map_count": "262144"} } }'
```

通常は control コンテナから `apiclient` を実行しますが、この変更のためにクラスター内のノードを 1 台ずつ手作業で回ることになります。誰もそんなことはしたくありません。Kubernetes には、クラスター内のすべてのノードで Pod を実行する DaemonSet という仕組みがあります。ただし、Kubernetes の特権を持たないコンテナでは、このコマンドを実行できません。そこで、適切な `securityContext` を持ち、Bottlerocket API へのソケット接続を備えた DaemonSet を、次の spec で作成します。

```yaml
---
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: api-pod
spec:
  selector:
    matchLabels:
      name: all-nodes
  template:
    metadata:
      labels:
        name: all-nodes
    spec:
      volumes:
      - name: api-socket
        hostPath:
          path: /run/api.sock
      - name: apiclient
        hostPath:
          path: /usr/bin/apiclient
      containers:
      - name:  api
        image: debian:bullseye-slim
        command:
        - /bin/sh
        - "-c"
        - "apiclient set --json '{\"kernel\": {\"sysctl\": {\"vm.max_map_count\": \"262144\" } } }'"
        volumeMounts:
        - mountPath: /run/api.sock
          name: api-socket
        - mountPath: /usr/bin/apiclient
          name: apiclient
        securityContext:
          privileged: true
```

これを `api-pod-daemonset.yaml` として保存した場合は、`kubectl apply -f ./api-pod-daemonset.yaml` で適用します。`kubectl get pods` を見ると、これらの Pod が再起動を繰り返していることが多いはずです。DaemonSet は継続して動き続ける前提で設計されていますが、今回は `apiclient set` を 1 回送れるだけの時間だけ動けば十分です。少なくとも 1 回実行されたことを確認したら、同じ spec ファイルを指定して `kubectl delete` を実行し、DaemonSet を削除します。DaemonSet が変更したのはノード自体の設定なので、DaemonSet を削除しても変更は元に戻りません。

EKS と [eksctl](https://eksctl.io/) を使っている場合は、この作業すら不要です。`eksctl create cluster` に渡す設定ファイルで、次のように `nodeGroups` に `bottlerocket` マップを追加します。

```yaml
...
nodeGroups:
    ...
    bottlerocket:
      settings:
        kernel:
          sysctl: 
            vm.max_map_count: "262144"
```

どちらの方法でも、グループ内のすべてのノードに正しい `vm.max_map_count` の値が設定されます。

## OpenSearch Operator で OpenSearch を動かす

最近開発された OpenSearch 用の Kubernetes Operator は、このクラスターでも問題なく動きます。OS が Bottlerocket であることを Operator は意識しません。以下の手順は、[OpenSearch Operator リポジトリのクイックスタートガイド](https://github.com/Opster/opensearch-k8s-operator/blob/main/docs/userguide/main.md) をもとにしています。

まず、Helm を使って `opensearch-operator` のリポジトリを追加し、インストールします。

```bash
helm repo add opensearch-operator https://opster.github.io/opensearch-k8s-operator/
```

```bash
helm install opensearch-operator opensearch-operator/opensearch-operator
```

次に、Operator 用の設定ファイルを作成します。ここでは `opensearch-cluster.yaml` という名前にしました。

```yaml:opensearch-cluster.yaml
apiVersion: opensearch.opster.io/v1
kind: OpenSearchCluster
metadata:
  name: opensearch-cluster
  namespace: default
spec:
  general:
    serviceName: opensearch-cluster
    httpPort: 9200
    version: 1.3.1
  dashboards:
    enable: true
    version: 1.3.1
    replicas: 1
    resources:
      requests:
         memory: "512Mi"
         cpu: "200m"
      limits:
         memory: "512Mi"
         cpu: "200m"
  nodePools:
    - component: masters
      replicas: 3
      diskSize: "5Gi"
      NodeSelector:
      resources:
         requests:
            memory: "2Gi"
            cpu: "500m"
         limits:
            memory: "2Gi"
            cpu: "500m"
      roles:
        - "data"
        - "master"
```

このファイルを kubectl で適用します。

```bash
kubectl apply -f opensearch-cluster.yaml
```

これにより、ブートストラップノードが作成され、続いて OpenSearch の master ノード用の Pod が 3 つと、OpenSearch Dashboards 用の Pod が 1 つ作成されます。起動中に `watch -n 2 kubectl get pods` を実行すると、Pod が順に立ち上がる様子をリアルタイムで確認できます。`opensearch-cluster-masters-2` が `running` 状態になれば、クラスターの準備は完了です。出力は次のようになります。

```
NAME                                                      READY   STATUS    RESTARTS   AGE
opensearch-cluster-dashboards-545f67d7f4-wp426            1/1     Running   0          8m4s
opensearch-cluster-masters-0                              1/1     Running   0          8m4s
opensearch-cluster-masters-1                              1/1     Running   0          5m28s
opensearch-cluster-masters-2                              1/1     Running   0          3m21s
opensearch-operator-controller-manager-597cbf7fd4-r8z59   2/2     Running   0          9m20s
```

Kubernetes クラスターをどのように動かし、公開し、アクセスするつもりかによっては、この時点では OpenSearch Dashboards にアクセスできないかもしれません。私の場合は、Ingress コントローラーを追加し、ルーティングルールを次のように設定しました。

```yaml
...  
  rules:
    - http:
        paths:
        - path: /
          pathType: Prefix
          backend:
            service:
              name: opensearch-cluster-dashboards
              port:
                number: 5601
```

Ingress を使う場合は、`kubectl get ingress/<name of your ingress controller>` でホスト名を取得し、ブラウザでそのホスト名を開きます。

OpenSearch Dashboards へのアクセス方法が決まったら、ユーザー名 `admin`、パスワード `admin` でログインして動作を確認してください。

## Fluent Bit の追加

ここまでで、汎用の Linux ディストリビューションの代わりに Bottlerocket を使った K8s クラスターが動いており、その中で OpenSearch と OpenSearch Dashboards が稼働しているはずです。OpenSearch に手作業でデータを投入することもできますが、ログを自動で収集する仕組みを用意したいところでしょう。本記事では、Fluent Bit がこのクラスター自身のノードのログを収集するように設定する方法を紹介します。

念のため断っておくと、これはログの永久機関のような構成です。多くのものをセットアップしておきながら、監視する対象はそれ自身です。より実践的な構成では、Kubernetes クラスターで OpenSearch と並んで他のワークロードが動いていたり、OpenSearch がまったく別のクラスターで動いていたりするでしょう。また、Fluentd や Logstash などのログアグリゲーターを、Fluent Bit と OpenSearch の間の中継役として使う人も多くいます。たいていのことと同じで、これらを組み合わせる唯一の正解はありません。

OpenSearch はデフォルトで認証が有効になっており、Fluent Bit はその認証情報を知っている必要があります。そこで、認証情報を Secret として登録します。kubectl を使って次のように登録できます。

```bash
kubectl create secret generic opensearchpass \
--from-literal=username=<your username> \
--from-literal=password=<your password>
```

今回は kubelet のログを対象にするので、ノードごとに Fluent Bit のインスタンスが必要です。方法はいくつもありますが、ここでは [Fluent Bit Operator](https://github.com/fluent/fluent-operator#fluent-bit) を使います。以下は [Kubesphere のウォークスルー](https://github.com/kubesphere-sigs/fluent-operator-walkthrough#using-fluent-bit-to-collect-kubelet-logs-and-output-to-elasticsearch) にあるクイックスタートを手直ししたものです。

```yaml:fluent-bit-opensearch.yaml
apiVersion: fluentbit.fluent.io/v1alpha2
kind: FluentBit
metadata:
  name: fluent-bit
  namespace: default
  labels:
    app.kubernetes.io/name: fluent-bit
spec:
  image: kubesphere/fluent-bit:v1.8.11
  containerLogRealPath: /var/log/containers
  positionDB:
    hostPath:
      path: /var/lib/fluent-bit/
  resources:
    requests:
      cpu: 10m
      memory: 25Mi
    limits:
      cpu: 500m
      memory: 200Mi
  fluentBitConfigName: fluent-bit-only-config
  tolerations:
    - operator: Exists
---
apiVersion: fluentbit.fluent.io/v1alpha2
kind: ClusterFluentBitConfig
metadata:
  name: fluent-bit-only-config
  labels:
    app.kubernetes.io/name: fluent-bit
spec:
  service:
    parsersFile: parsers.conf
  inputSelector:
    matchLabels:
      fluentbit.fluent.io/enabled: "true"
      fluentbit.fluent.io/mode: "fluentbit-only"
  filterSelector:
    matchLabels:
      fluentbit.fluent.io/enabled: "true"
      fluentbit.fluent.io/mode: "fluentbit-only"
  outputSelector:
    matchLabels:
      fluentbit.fluent.io/enabled: "true"
      fluentbit.fluent.io/mode: "fluentbit-only"
---
apiVersion: fluentbit.fluent.io/v1alpha2
kind: ClusterInput
metadata:
  name: kubelet
  labels:
    fluentbit.fluent.io/enabled: "true"
    fluentbit.fluent.io/mode: "fluentbit-only"
spec:
  systemd:
    tag: service.kubelet
    path: /var/log/journal
    db: /fluent-bit/tail/kubelet.db
    dbSync: Normal
    systemdFilter:
      - _SYSTEMD_UNIT=kubelet.service
---
apiVersion: fluentbit.fluent.io/v1alpha2
kind: ClusterFilter
metadata:
  name: systemd
  labels:
    fluentbit.fluent.io/enabled: "true"
    fluentbit.fluent.io/mode: "fluentbit-only"
spec:
  match: service.*
  filters:
  - lua:
      script:
        key: systemd.lua
        name: fluent-bit-lua
      call: add_time
      timeAsTable: true
---
apiVersion: v1
data:
  systemd.lua: |
    function add_time(tag, timestamp, record)
      new_record = {}
      timeStr = os.date("!*t", timestamp["sec"])
      t = string.format("%4d-%02d-%02dT%02d:%02d:%02d.%sZ", timeStr["year"], timeStr["month"], timeStr["day"], timeStr["hour"], timeStr["min"], timeStr["sec"], timestamp["nsec"])
      kubernetes = {}
      kubernetes["pod_name"] = record["_HOSTNAME"]
      kubernetes["container_name"] = record["SYSLOG_IDENTIFIER"]
      kubernetes["namespace_name"] = "kube-system"
      new_record["time"] = t
      new_record["log"] = record["MESSAGE"]
      new_record["kubernetes"] = kubernetes
      return 1, timestamp, new_record
    end
kind: ConfigMap
metadata:
  labels:
    app.kubernetes.io/component: operator
    app.kubernetes.io/name: fluent-bit-lua
  name: fluent-bit-lua
  namespace: default
---
apiVersion: fluentbit.fluent.io/v1alpha2
kind: ClusterOutput
metadata:
  name: es
  labels:
    fluentbit.fluent.io/enabled: "true"
    fluentbit.fluent.io/mode: "fluentbit-only"
spec:
  matchRegex: (?:kube|service)\.(.*)
  es:
    host: opensearch-cluster-masters
    port: 9200
    generateID: true
    logstashPrefix: fluent-log-fb-only
    logstashFormat: true
    timeKey: "@timestamp"
    httpUser: 
      valueFrom: 
        secretKeyRef:
          name: opensearchpass
          key: username
    httpPassword:
      valueFrom: 
        secretKeyRef:
          name: opensearchpass
          key: password
    tls:
      verify: false
```

Kubesphere のオリジナルとの主な違いは次のとおりです。

1. `FluentBit` の spec に `containerLogRealPath` を追加し、`/var/log/containers` を設定する必要があります。`containerLogRealPath` のデフォルトは `/containers` ですが、Bottlerocket ではこのパスが読み取り専用です。この設定を忘れると、Pod の起動時に `spec: failed to generate spec: failed to mkdir "/containers": mkdir /containers: read-only file system` というエラーになります。
2. `ClusterOutput` の spec では、`httpUser` と `httpPassword` のマップを追加し、`host` を本記事の前半で構築したクラスターに合わせて変更しました。これで接続情報が OpenSearch で使える形になります。
3. `tls` マップは `verify : false` に設定しました。OpenSearch に標準で付属している証明書が自己署名証明書だからです。

もう 1 つ補足すると、OpenSearch 専用の spec はまだないので、ここでは `es` の spec を使っています。OpenSearch と Elasticsearch は共通の系譜を持っているのでこの spec で接続でき、Fluent Bit 側も互換性チェックを一切行いません。

このファイルを `fluent-bit-opensearch.yaml` として保存したので、kubectl で次のように適用できます。

```bash
kubectl apply -f ./fluent-bit-opensearch.yaml
```

その後 `kubectl get pods` を見ると、次のような出力になるはずです。

```
NAME                                                      READY   STATUS    RESTARTS   AGE
fluent-bit-62bjg                                          1/1     Running   0          16m
fluent-bit-fqwm4                                          1/1     Running   0          16m
fluent-bit-n64pd                                          1/1     Running   0          16m
fluent-bit-rtn7m                                          1/1     Running   0          16m
fluent-bit-zb2kz                                          1/1     Running   0          16m
fluent-operator-9646748f-h8xvw                            1/1     Running   0          12m
opensearch-cluster-dashboards-545f67d7f4-wp426            1/1     Running   0          55m
opensearch-cluster-masters-0                              1/1     Running   0          55m
opensearch-cluster-masters-1                              1/1     Running   0          52m
opensearch-cluster-masters-2                              1/1     Running   0          50m
opensearch-operator-controller-manager-597cbf7fd4-r8z59   2/2     Running   0          56m
```

`fluent-bit-xxxx` の Pod が 5 つあるのは、私の環境が 5 ノードのクラスターだからです。Operator がクラスターのノード数を把握し、ノードごとに 1 インスタンスずつデプロイしています。

## すべてを組み合わせる

これですべてのコンポーネントがそろったので、全体がどうつながっているかを確認していきます。OpenSearch Dashboards を開き、Dev Tools (ハンバーガーメニュー > Management の見出しの下) に移動します。

画面の左側にクエリを入力できます。まず次のクエリを実行して、Fluent Bit から送られたデータのインデックスがあることを確認します。

```
GET /_cat/indices/fluent-log-*?h=index
```

再生ボタン (三角形の矢印) をクリックすると、Fluent Bit の設定例によって作成されたインデックス名が右側のパネルに表示されます。

次のクエリを実行して、そのうちの 1 つのインデックスの中身を見てみます。

```
GET /<index name>/_search
{
    "query": {
        "match_all": {}
    }
}
```

このクエリの結果は、右側に JSON 形式で表示されます。ログの各行は `hits.hits` の下にあります。

ここまでの基本的な情報をもとに、ダッシュボードや可視化を作成したり、[クエリを実行](https://opensearch.org/docs/2.1/search-plugins/sql/index/) したり、[アラートを設定](https://opensearch.org/docs/2.1/monitoring-plugins/alerting/index/) したりできます。さらに [異常検知](https://opensearch.org/docs/2.1/monitoring-plugins/ad/index/) を使えば、kubelet のログに現れる普段と違う変化を自動で見つけることもできます。

Bottlerocket、Kubernetes、OpenSearch、Fluent Bit は、組み合わせることで強力な仕組みになります。すべてを設定するにはいくつか特別な調整が必要ですが、必要な情報さえあれば難しいものではありません。さらに詳しく知りたい場合は、[Bottlerocket の GitHub リポジトリ](https://github.com/bottlerocket-os/bottlerocket) を参照するか、[Bottlerocket Discussion Forum](https://github.com/bottlerocket-os/bottlerocket/discussions) で質問してください。
