---
title: "[翻訳] オープンソースの OpenSearch 向け Kubernetes Operator を公開"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "kubernetes", "helm"]
publication_name: "opensearch"
published: true
published_at: 2022-04-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/launching-open-source-operator-for-opensearch/

## 概要

OpenSearch プロジェクトの立ち上げ以来、完全にオープンソースの Kubernetes Operator はコミュニティから[多く寄せられていた要望](https://discuss.opendistrocommunity.dev/t/kubernetes-operator-support-for-the-fork/5267)でした。このたび OpenSearch Operator を[リリース](https://github.com/Opster/opensearch-k8s-operator/releases/tag/v0.9)しました。

[OpenSearch Operator](https://github.com/Opster/opensearch-k8s-operator) は Apache 2.0 ライセンスの完全にオープンソースな Kubernetes Operator です。OpenSearch クラスタと OpenSearch Dashboards のデプロイ、プロビジョニング、管理、オーケストレーションを自動化します。

Operator の開発は [Opster](https://opster.com/) が主導し、[SUSE Rancher](https://www.suse.com/)、[Maibornwolff](https://www.maibornwolff.de/en)、[AWS](https://aws.amazon.com/)、[Logz.io](https://logz.io/) などのパートナーが参加しています。

## Operator の機能

Operator は高レベルの API を提供するので、Kubernetes 上で OpenSearch の高度な運用作業を簡単に実行できます。

今回のリリースでは、複数の OpenSearch クラスタと OpenSearch Dashboards を管理できます。Operator を使うと、スケールアップとスケールダウン、バージョンアップグレード、ローリング再起動、ノードのメモリとディスクリソースの調整、デプロイのセキュリティ設定、証明書の管理を簡単に行えます。

今後のリリースでは、高度なシャード割り当て戦略、Prometheus と Grafana による監視、シャードのバランシングと割り当ての制御 (AZ/ラックの認識や hot/warm に基づく制御など)、使用負荷とリソースに基づくオートスケーリングにも対応する予定です。

## はじめに

Operator は [GitHub リポジトリ](https://github.com/Opster/opensearch-k8s-operator)で公開しています。

### ステップ 1: インストール

Operator のインストール方法は 2 つあります。

1. Helm chart によるインストール
2. ローカルインストール

### Helm chart によるインストール

Artifact Hub は、CNCF プロジェクトのパッケージや設定を検索、インストール、公開できる Web アプリケーションで、一般公開されている Helm chart も扱っています。Artifact Hub を使えばデプロイはとても簡単です。[こちらの手順](https://github.com/Opster/opensearch-k8s-operator#getting-started)に従って、OpenSearch Operator を取得し、`opensearch-operator-system` namespace にインストールしてください。

### ローカルインストール

- リポジトリをクローンします。
- `make build manifests` を実行して、コントローラーのバイナリとマニフェストをビルドします。
- Kubernetes クラスタ (k3d や minikube など) を起動し、`~/.kube/config` がそのクラスタを指していることを確認します。
- `make install` を実行して、Kubernetes クラスタに CustomResourceDefinition (CRD) を作成します。

どちらの方法を使うべきかという推奨は特にありません。どちらの方法でも、Kubernetes クラスタに OpenSearch Operator の Deployment と CRD がインストールされます。ソースコードを読んでみたい場合は 2 つ目の方法を使うとよいでしょう。

### ステップ 2: 新しい OpenSearch クラスタのデプロイ

`opensearch-operator` ディレクトリに移動し、`opensearch-cluster.yaml` をベースにクラスタを定義します。`clusterName` は、新しいクラスタを配置する namespace の名前にもなる点に注意してください。定義したら、次のコマンドを実行します。

```bash
kubectl apply -f opensearch-cluster.yaml
```

現在のインストールでは、OpenSearch が提供するデフォルトのデモ証明書を使ってデプロイします。デモ用途には適していますが、本番環境で使うのは安全ではありません。本番環境で使う場合は、デモ証明書を信頼できる認証局 (CA) が発行した証明書に置き換えることを推奨します。

### ステップ 3: OpenSearch クラスタの削除

クラスタを削除するには、OpenSearch クラスタのリソースを削除します。これにより、クラスタの namespace とその中のすべてのリソースが削除されます。

```bash
kubectl get opensearchclusters --all-namespaces
kubectl delete opensearchclusters my-cluster -n <namespace>
```

## 今後の予定

共同チームは、Operator の開発をさらに進め、より強力な機能を追加するために取り組んでいます。それまでの間、ぜひ [Operator を試して](https://github.com/Opster/opensearch-k8s-operator/blob/main/README.md#getting-started)みてください。[フィードバック](https://github.com/Opster/opensearch-k8s-operator/issues/new)や Operator の[開発](https://github.com/Opster/opensearch-k8s-operator/blob/main/docs/designs/dev-plan.md)への貢献も歓迎します。追加してほしい機能や自分で貢献したい機能があれば、気軽に [Issue](https://github.com/Opster/opensearch-k8s-operator/issues/new) を作成してください。

## Opster について

[Opster](https://opster.com/) の製品とサービスは、Elasticsearch と OpenSearch のデプロイのパフォーマンスを最適化し、安定性を高め、ハードウェアコストを削減します。
