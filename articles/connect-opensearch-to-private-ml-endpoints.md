---
title: "[翻訳] OpenSearch をプライベートな ML エンドポイントに接続する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "aws", "vpc"]
publication_name: "opensearch"
published: true
published_at: 2026-07-28
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/connect-opensearch-to-private-ml-endpoints/

:::message
**TL;DR**: OpenSearch ML Commons は、VPC やファイアウォールの内側にあるプライベートな ML エンドポイントに接続できます。

セルフマネージドの OpenSearch では、`plugins.ml_commons.connector.private_ip_enabled: true` を直接設定します。

Amazon OpenSearch Service では、VPC egress を有効にしたうえで、サポートチケットで `private_ip_enabled` 設定の適用を依頼します。

どちらの場合も、信頼するエンドポイントの正規表現パターンを設定し、プライベート URL を指すコネクタを作成します。設定を変更した後はモデルを再デプロイしてください。よくある落とし穴として、新しい設定を反映するにはモデルをいったんアンデプロイしてから再デプロイする必要があります。
:::

機械学習を本番環境に導入する組織の多くは、セキュリティ、規制への準拠、コスト効率といった理由から、モデルをプライベートなインフラストラクチャでホストしています。ファインチューニングした言語モデル、独自の埋め込みサービス、特定用途向けの推論エンドポイントは、仮想プライベートクラウド (VPC) の中や社内ファイアウォールの内側で稼働していることが多く、パブリックなインターネットからはアクセスできません。

OpenSearch の ML Commons プラグインはプライベートエンドポイントへの接続に対応しており、サービスを外部に公開することなく社内の ML インフラストラクチャと連携できます。この機能を使うと、次のことができます。

- ネットワーク内のプライベート IP アドレスでホストされているモデルに接続する
- プライベートな SageMaker エンドポイント、社内の API ゲートウェイ、セルフホストの推論サーバーなど、VPC 内でホストされているサービスにアクセスする
- セキュリティ方針で求められる厳格なネットワーク分離を維持する
- トラフィックをパブリックなインターネットに流さないことで、レイテンシとデータ転送コストを抑える

本記事では、セルフマネージドの OpenSearch と Amazon OpenSearch Service のそれぞれについて、プライベートエンドポイントへの接続を設定する方法を説明します。よくあるトラブルとその対処方法も紹介します。

## 前提条件

- OpenSearch または Amazon OpenSearch Service 2.15 以降
- プライベートな ML 推論エンドポイント (プライベートな SageMaker エンドポイントやセルフホストのモデルサーバーなど)
- Amazon OpenSearch Service の場合は、VPC 内に構成され、VPC egress が有効になっているドメイン
- クラスター設定を変更するための適切な AWS Identity and Access Management (IAM) 権限

## セルフマネージドの OpenSearch での手順

セルフマネージドの OpenSearch では、クラスター設定でプライベート IP への接続を直接有効にできます。VPC egress の設定やサポートチケットは必要ありません。`plugins.ml_commons.connector.private_ip_enabled` を `true` に設定し、あわせて信頼するエンドポイントのパターンを指定します。

### 手順 1: ML のプライベート IP 設定を有効にし、信頼するエンドポイントを設定する

```json
PUT /_cluster/settings
{
  "persistent": {
    "plugins.ml_commons.connector.private_ip_enabled": true,
    "plugins.ml_commons.trusted_connector_endpoints_regex": [
      "^https://internal-ml-api\\.company\\.com/.*$",
      "^https://10\\.0\\..*"
    ]
  }
}
```

### 手順 2: コネクタを作成する

プライベートエンドポイントを指すコネクタを作成します。

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Internal ML Model",
  "description": "Private inference endpoint",
  "version": "1.0",
  "protocol": "http",
  "parameters": {
    "endpoint": "https://internal-ml-api.company.com"
  },
  "credential": {
    "roleArn": "arn:aws:iam:::role/"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "${parameters.endpoint}/v1/predict",
      "headers": {
        "Content-Type": "application/json"
      },
      "request_body": "{ \"input\": \"${parameters.input}\" }"
    }
  ]
}
```

### 手順 3: モデルを登録してデプロイする

モデルを登録します。

```json
POST /_plugins/_ml/models/_register
{
  "name": "my_private_model",
  "function_name": "remote",
  "description": "Model with private IP",
  "connector_id": "connector123"
}
```

モデルをデプロイします。

```json
POST /_plugins/_ml/models/model123/_deploy
```

### 手順 4: モデルの推論をテストする

predict リクエストを送信してモデルをテストします。

```json
POST /_plugins/_ml/models/model123/_predict
{
  "parameters": {
    "input": "What is machine learning?"
  }
}
```

## Amazon OpenSearch Service での手順

Amazon OpenSearch Service では、VPC egress による接続のための追加設定が必要です。

### 手順 1: VPC egress を有効にする

[VPC egress のドキュメント](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/vpc-egress.html#vpc-egress-enable)に従って、ドメインで VPC egress を有効にします。

### 手順 2: ML のプライベート IP 設定を有効にする

Amazon OpenSearch Service のドメインでプライベート IP への接続を有効にするには、サポートチケットを提出して、ドメインに `plugins.ml_commons.connector.private_ip_enabled` 設定を適用してもらいます。この設定は、ネットワークのセキュリティ統制を徹底するためにサービス側で管理されています。

### 手順 3: 信頼するエンドポイントを設定する

OpenSearch は、コネクタの URL を信頼済みエンドポイントの許可リストと照合します。接続先のプライベートエンドポイントに一致する正規表現パターンを設定します。

```json
PUT /_cluster/settings
{
  "persistent": {
    "plugins.ml_commons.trusted_connector_endpoints_regex": [
      "^https://internal-ml-api\\.company\\.com/.*$",
      "^https://10\\.0\\..*"
    ]
  }
}
```

:::message
**セキュリティのベストプラクティス**: 正規表現パターンはできるだけ限定的に書いてください。`^https://.*$` のように範囲の広いパターンは、あらゆるエンドポイントへの接続を許可してしまうため避けてください。パターンの対象は、既知のホスト名や CIDR 範囲に絞り込みます。
:::

### 手順 4: コネクタを作成してモデルをデプロイする

セルフマネージドの OpenSearch で説明した手順 (前述の手順 2〜4) と同じ手順で行います。

## トラブルシューティング

### 問題 1: 「Remote Inference host name has private ip address」

**症状**: `private_ip_enabled` を有効にし、信頼するエンドポイントを設定した後も、このエラーが出続ける。

**原因**: 設定を変更した後にモデルを再デプロイしていません。ML Commons は設定をモデルのデプロイ時に読み込みます。

**対処**: モデルをアンデプロイしてから再デプロイします。

```json
# モデルをアンデプロイする
POST /_plugins/_ml/models/model123/_undeploy

# モデルを再デプロイする
POST /_plugins/_ml/models/model123/_deploy
```

### 問題 2: プライベートエンドポイントへの接続がタイムアウトする

**原因**: ネットワークのルール (セキュリティグループ、ネットワーク ACL、ルートテーブル) が、OpenSearch クラスターと接続先エンドポイントの間のトラフィックを遮断しています。

**対処**: OpenSearch ノードからエンドポイントの IP とポートへのアウトバウンドトラフィックが許可されているか確認します。あわせて、エンドポイント側がクラスターのサブネットまたはセキュリティグループからのインバウンドトラフィックを許可しているかも確認します。

### 問題 3: コネクタの作成は成功するが、predict で「endpoint not matched」が返る

**原因**: コネクタに設定した URL が、`trusted_connector_endpoints_regex` のどのパターンにも一致していません。

**対処**: 正規表現がパスとスキームを含めた URL 全体に一致するようにします。たとえば、`^https://10\\.0\\..*` は `https://10.0.1.5/v1/predict` には一致しますが、`http://10.0.1.5/v1/predict` には一致しません (`https` と `http` の違いに注意してください)。

## まとめ

OpenSearch をプライベートな ML エンドポイントに接続すると、モデルを自社のネットワーク境界の内側に置いたまま、安全かつ低レイテンシで推論を実行できます。プライベートエンドポイントへの接続を設定するときは、次の点に注意してください。

- クラスターレベルで**プライベート IP を有効にする**。
- **信頼するエンドポイントの正規表現パターンを限定的に書き**、既知のエンドポイントだけにアクセスを制限する。
- Amazon OpenSearch Service では、ネットワーク到達性を確保するために **VPC egress を設定する**。
- コネクタやクラスターの設定を変更した後は、**必ずモデルを再デプロイする**。

## 参考資料

詳しくは以下の資料を参照してください。

- [Amazon OpenSearch Service VPC egress](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/vpc-egress.html)
- [ML Commons connectors (セルフマネージドの OpenSearch)](https://docs.opensearch.org/latest/ml-commons-plugin/remote-models/connectors/)
- [ML Commons connectors (Amazon OpenSearch Service)](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/ml-create.html)
