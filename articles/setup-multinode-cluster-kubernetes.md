---
title: "[翻訳] Helm チャートを使って Kubernetes 上に OpenSearch のマルチノードクラスターを構築する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "kubernetes", "helm"]
publication_name: "opensearch"
published: true
published_at: 2021-11-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/setup-multinode-cluster-kubernetes/

## はじめに

OpenSearch はシングルノードのクラスターとしても、マルチノードのクラスターとしても動かせます。本番環境では、通常マルチノードのクラスターが必要です。このチュートリアルでは、Helm を使って OpenSearch のマルチノードクラスターを構築し、そのクラスターにアクセスできるように OpenSearch Dashboards を設定する方法を説明します。構築するのは 3 ノードのクラスターで、専用の master ノード 1 台、専用の coordinating ノード 1 台、データの取り込みを担う data ノード 1 台で構成します。それでは、K8s 上に OpenSearch のスタックを構築していきましょう。

## ステップ 1: Kubernetes を準備する

本記事ではデモのために、Docker Desktop でローカルの Kubernetes (略して *k8s*) クラスターを動かしています。このチュートリアルで使う Helm チャートのバージョンは、OpenSearch が 1.2.4、OpenSearch Dashboards が 1.0.6 です。[minikube](https://minikube.sigs.k8s.io/docs/start/) や [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) など、好きな環境を使ってかまいません。AWS、Google Cloud、Azure などのクラウドプロバイダーで Kubernetes クラスターを作成し、ローカル環境にそのコンテキストを設定してもかまいません。`kubectl` がインストールされていない場合は、[手順](https://kubernetes.io/docs/tasks/tools/#kubectl) に従ってインストールしてください。`kubectl` を使うと、Kubernetes クラスター上のデプロイメントをまとめて管理できます。

このチュートリアルでは「コンテキスト」を使います。コンテキストはアクセス用パラメーターをまとめたものです。各コンテキストは、Kubernetes クラスター、ユーザー、名前空間を 1 つずつ持ちます。現在のコンテキストとは、`kubectl` がその時点でデフォルトとして使うクラスターのことです。

現在のコンテキストは次のコマンドで確認できます。

```
> kubectl config current-context
```

別のコンテキスト (たとえば「docker-desktop」) に切り替えるには、次のコマンドを実行します。これで準備は完了です。

```
> kubectl config set-context docker-desktop
```

メモリは最低 4 GiB 必要です。断続的な失敗を避けるため、この構成では 8 GiB のメモリを空けておくことをお勧めします。

チャートのデプロイを管理するために、[Helm の Web サイトの手順](https://helm.sh/docs/intro/install/) に従って Helm をインストールします。

## ステップ 2: ノードごとの値を設定する

1. Helm リポジトリから [`values.yaml`](https://github.com/opensearch-project/helm-charts/blob/main/charts/opensearch/values.yaml) ファイルをコピーします。
2. `values.yaml` ファイルの内容を、`master.yaml`、`data.yaml`、`client.yaml` という 3 つの [Pod](https://kubernetes.io/docs/concepts/workloads/pods/) 設定ファイルにそれぞれコピーします。
3. `master.yaml` ファイルを開き、設定を次の値に変更します。

   ```yaml:master.yaml
   clusterName: "opensearch-cluster"

   nodeGroup: "master"

   masterService: "opensearch-cluster-master"

   roles:
     master: "true"
     ingest: "false"
     data: "false"
     remote_cluster_client: "false"

   replicas: 1
   ```

4. ファイルを保存して閉じます。
5. `data.yaml` ファイルを開き、次の設定を変更します。

   ```yaml:data.yaml
   clusterName: "opensearch-cluster"

   nodeGroup: "data"

   masterService: "opensearch-cluster-master"

   roles:
     master: "false"
     ingest: "true"
     data: "true"
     remote_cluster_client: "false"

   replicas: 1
   ```

   この設定では data Pod のレプリカを 1 つ作成します。ファイルを保存して閉じます。

6. `client.yaml` ファイルを開き、次の設定を変更します。

   ```yaml:client.yaml
   clusterName: "opensearch-cluster"

   nodeGroup: "client"

   masterService: "opensearch-cluster-master"

   roles:
     master: "false"
     ingest: "false"
     data: "false"
     remote_cluster_client: "false"

   replicas: 1
   ```

7. ファイルを保存して閉じます。

## ステップ 3: デプロイする

1. Helm リポジトリを追加します。

   ```
   helm repo add opensearch https://opensearch-project.github.io/helm-charts/
   ```

2. カスタマイズした YAML ファイルごとに 1 回ずつ、計 3 回 `helm install` コマンドを実行します。

   ```
   helm install opensearch-master opensearch/opensearch -f  usr/data/master.yaml
   helm install opensearch-data opensearch/opensearch -f  usr/data/data.yaml
   helm install opensearch-client opensearch/opensearch -f  usr/data/client.yaml
   ```

3. デプロイが完了するまで待ちます。デプロイの進行状況は `kubectl get pods` コマンドで確認できます。デプロイが成功すると、出力に **READY 1/1** と表示されます。

   ![Pods are Ready](/images/setup-multinode-cluster-kubernetes/45961c61a243.png)

4. OpenSearch Dashboards をデフォルトの設定で Helm からインストールします。

   ```
   helm install dashboards opensearch/opensearch-dashboards
   ```

5. 手順 3 と同じ方法で、OpenSearch Dashboards のデプロイ状況を確認します。

## ステップ 4: クラスターを操作する

1. ローカルからクラスターにアクセスするため、次のコマンドで `kubectl` を使ってポート 9200 にポートフォワードします。

   ```
   kubectl port-forward opensearch-cluster-master-0 9200
   ```

   ![](/images/setup-multinode-cluster-kubernetes/ec18a82702a1.png)

2. ターミナルで別のタブを開き、次のコマンドを実行してクラスターが動いていることを確認します。

   ```
   curl -XGET https://localhost:9200 -u 'admin:admin' --insecure
   ```

   ![](/images/setup-multinode-cluster-kubernetes/b0170d917a6c.png)

3. ローカルから OpenSearch Dashboards の URL にアクセスするには、ポート 5601 にポートフォワードします。まず Pod 名を確認します。

   ```
   kubectl get pods
   ```

   ![](/images/setup-multinode-cluster-kubernetes/963b679d76fd.png)

   Pod 名がわかったら、次のコマンドを実行してポート 5601 に `port-forward` します。

   ```
   kubectl port-forward dashboards-opensearch-dashboards-575ddd7c4b-cc28b 5601
   ```

   出力は次のとおりです。

   ![](/images/setup-multinode-cluster-kubernetes/97189995a02c.png)

4. http://localhost:5601/ にアクセスし、ユーザー名とパスワードに「admin」を入力すると、OpenSearch Dashboards を操作できます。

このチュートリアルでは、Helm や kubectl など、Kubernetes クラスターの管理に使うツールを紹介しました。チュートリアルを最後まで進めると、Kubernetes クラスター上でマルチノードの OpenSearch クラスターが動いている状態になります。Helm チャートのさまざまな機能を使えば、ログ収集やモニタリングなどの用途に使う本番環境のスタックを構築できます。なお、公式の Helm チャートには新しいリリースが出ている場合があり、構文が本記事と異なることがあります。詳細はリポジトリの [README](https://github.com/opensearch-project/helm-charts/blob/main/charts/opensearch/README.md) を参照してください。Happy helming!
