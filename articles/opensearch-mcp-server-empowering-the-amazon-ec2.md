---
title: "[翻訳] OpenSearch MCP サーバーで Amazon EC2 チームの droplet 分析を効率化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "mcp", "aws", "ec2", "ai"]
publication_name: "opensearch"
published: true
published_at: 2025-09-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-mcp-server-empowering-the-amazon-ec2-teams-droplet-analysis/

## はじめに

Amazon Elastic Compute Cloud (Amazon EC2) チームは最近、OpenSearch Model Context Protocol (MCP) サーバーを使って droplet の品質調査のやり方を大きく変えました。Amazon Q を複数の OpenSearch クラスターに同時に接続することで、これまで手作業で時間のかかっていたプロセスを、効率的な自動化ワークフローに置き換えています。本記事では、Amazon EC2 チームがこの仕組みをどう実装したか、どのような技術的なセットアップを行ったか、そしてどのような成果が得られたかを紹介します。

## 課題

EC2 チームはフリート全体の droplet の品質を管理しており、信頼性を保つために障害や性能劣化を調査しています。調査に使うデータは、さまざまな AWS リージョンにある複数の OpenSearch クラスターに分散しており、クラスターごとに異なるコンポーネントのログを保存していました。そのため、エンジニアはトラブルシューティングのたびに次のような複数のステップを踏む必要がありました。

- あるクラスターを検索して、最初の手がかりを見つける。
- 見つかった情報を使って、別のクラスターにクエリを投げる。
- 複数のデータソースにまたがってデータを突き合わせる。
- 根本原因が特定できるまで、これを繰り返す。

この手作業のプロセスでは、どのデータがどこにあり、どう検索すればよいかを深く知っている必要がありました。チームは、システムをまたいでデータを探したり突き合わせたりするよりも、問題の解決そのものにエンジニアの時間を使うべきだと考えました。

## ソリューション

EC2 チームは、以下を組み合わせたソリューションを実装しました。

- データを分析して知見を提示するエージェントとしての **Amazon Q CLI**

:::message
本記事では Amazon Q CLI を使ってソリューションを紹介していますが、Claude や OpenAI など、MCP をサポートする他の AI エージェントを使うこともできます。
:::

- 複数の OpenSearch クラスターへの接続を担う **OpenSearch MCP サーバー**
- エージェントを実行し、クラスターに安全にアクセスするためのインスタンスロールをアタッチした **EC2 インスタンス**
- 各クラスターへ安全に認証するための **AWS Identity and Access Management (IAM) ベースの認証**

以下のアーキテクチャ図に、これらのコンポーネントの連携を示します。

![](/images/opensearch-mcp-server-empowering-the-amazon-ec2/2447ea2881d5.png)
*Amazon Q CLI が、OpenSearch MCP サーバーを実行する EC2 インスタンスに接続する構成です。OpenSearch MCP サーバーは EC2 インスタンスプロファイルから認証情報を取得し、クエリの内容に応じて実行時に適切な IAM ロールを引き受け、対応する OpenSearch クラスター (hardware-logs、droplet-metrics、system-events) にアクセスします。*

この構成の要は、OpenSearch MCP サーバーのマルチクラスター接続機能です。この機能によって、EC2 チームは 1 つのインターフェイスから複数の OpenSearch クラスターを操作できます。クラスターごとにツールを用意する必要がないため、ツールが増えすぎてエージェントが扱いきれなくなる事態も避けられます。

## 実装手順

### ステップ 1: IAM 認証をセットアップする

EC2 チームのインフラストラクチャは、異なる AWS アカウントにある 3 つの OpenSearch クラスターで構成されています。

- **hardware-logs**: ハードウェアエンジニアリングのデータと障害イベントを保存する
- **droplet-metrics**: パフォーマンスメトリクスとシステムのテレメトリを保存する
- **system-events**: ライフサイクルイベントと管理操作を保存する

分散したこれらのクラスターに安全にアクセスするため、チームは EC2 インスタンスを起点とする認証の仕組みを実装しました。これにより、適切なセキュリティ管理を保ちながら、1 か所から 3 つのクラスターすべてに接続できます。

**IAM のセットアップ手順**:

1. 3 つのクラスターアクセス用ロールを作成する (各クラスターのアカウントで実施)。まず EC2 チームは、各 OpenSearch クラスターにアクセスできる IAM ロールを、それぞれのクラスターがある AWS アカウントに 1 つずつ作成しました。各ロールには、メインアカウントの EC2 インスタンスロールからの引き受けを許可する信頼ポリシーが必要です。

   **例: hardware-logs クラスター用のロール (アカウント: 123456789012)**

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Principal": {
           "AWS": "arn:aws:iam::111111111111:role/EC2InstanceRole"
         },
         "Action": "sts:AssumeRole"
       }
     ]
   }
   ```

   **注意**: 残り 2 つのクラスター用ロールについても、それぞれのアカウント (234567890123 と 345678901234) で同様の信頼ポリシーを作成しています。

   各ロールには、OpenSearch にアクセスするための権限ポリシーも必要です。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "es:ESHttpGet",
           "es:ESHttpPost",
           "es:ESHttpPut",
           "es:ESHttpDelete"
         ],
         "Resource": "arn:aws:es:REGION:ACCOUNT_ID:domain/CLUSTER_NAME/*"
       }
     ]
   }
   ```

2. EC2 インスタンスロールを作成する。

   チームは、以下の信頼ポリシーを持つ EC2 インスタンス用の IAM ロールを作成しました。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Principal": {
           "Service": "ec2.amazonaws.com"
         },
         "Action": "sts:AssumeRole"
       }
     ]
   }
   ```

3. ロールを引き受けるためのポリシーをアタッチする。

   EC2 インスタンスロールが別の AWS アカウントにあるクラスターアクセス用ロールを引き受けられるように、チームは以下のポリシーを EC2 インスタンスロールにアタッチしました。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": "sts:AssumeRole",
         "Resource": [
           "arn:aws:iam::123456789012:role/hardwareLogsClusterAccessRole",
           "arn:aws:iam::234567890123:role/dropletMetricsClusterAccessRole",
           "arn:aws:iam::345678901234:role/systemEventsClusterAccessRole"
         ]
       }
     ]
   }
   ```

   **注意**: このポリシーにより、EC2 インスタンスロールは 3 つのクラスターアカウントにあるロールを引き受けられます。

4. インスタンスプロファイルを作成する。EC2 チームはインスタンスプロファイルを作成し、EC2 インスタンスの起動時にアタッチしました。

### ステップ 2: Amazon Q CLI で OpenSearch MCP サーバーを使うよう設定する

次に、チームは `~/.aws/amazonq/mcp.json` ファイルを編集し、EC2 インスタンス上の Amazon Q CLI が OpenSearch MCP サーバーを使うように設定しました。

```json:~/.aws/amazonq/mcp.json
{
  "mcpServers": {
    "opensearch-mcp-server": {
      "command": "uvx",
      "args": [
        "opensearch-mcp-server-py",
        "--mode", "multi",
        "--config", "/path/to/config.yml"
      ],
      "env": {}
    }
  }
}
```

### ステップ 3: OpenSearch クラスターの設定を定義する

続いて、すべての OpenSearch クラスターを定義した YAML 設定ファイル (`clusters.yml`) を作成しました。

```yaml:clusters.yml
version: "1.0"
description: "OpenSearch cluster configurations"

clusters:
  # Cluster for hardware engineering data (Account: 123456789012)
  hardware-logs:
    opensearch_url: "https://<Hardware cluster URL>"
    iam_arn: "arn:aws:iam::123456789012:role/hardwareLogsClusterAccessRole"
    aws_region: "us-east-1"

  # Cluster for droplet metrics (Account: 234567890123)
  droplet-metrics:
    opensearch_url: "https://<Metrics cluster URL>"
    iam_arn: "arn:aws:iam::234567890123:role/dropletMetricsClusterAccessRole"
    aws_region: "us-west-2"

  # Cluster for system events (Account: 345678901234)
  system-events:
    opensearch_url: "https://<Events cluster URL>"
    iam_arn: "arn:aws:iam::345678901234:role/systemEventsClusterAccessRole" 
    aws_region: "eu-west-1"
```

各クラスターへの認証は、EC2 インスタンスにアタッチしたインスタンスロールで管理しました。クラスターはそれぞれ別の AWS アカウントにあるため、OpenSearch MCP サーバーは以下の流れで認証します。

- アタッチされた IAM インスタンスロールから認証情報を取得する
- クラスターごとに指定された IAM の Amazon Resource Name (ARN) のロールを、アカウントの境界を越えて引き受ける

**注意**: この認証の流れが成り立つのは、インフラストラクチャのセットアップ時に以下の信頼関係を構成しているためです。

- EC2 インスタンスロールに、引き受け先の IAM ロールを引き受ける権限がある (ステップ 1 で設定)。
- 引き受け先の各ロールが、EC2 インスタンスロールを信頼している (ステップ 1 で設定)。

**このソリューションの主な利点**:

- **セキュリティの向上**: インスタンスに静的な認証情報を保存しない
- **管理の簡素化**: IAM ロールでアクセス制御を一元管理できる
- **AWS のベストプラクティスに準拠**: 本番環境向けに推奨されるセキュリティパターンに従っている
- **認証情報の自動ローテーション**: 認証情報は AWS が自動的に更新する

OpenSearch MCP サーバーは、ベーシック認証 (ユーザー名とパスワード) や AWS 認証情報を直接使う認証など、ほかの認証方式もサポートしています。認証方式の詳細は [OpenSearch MCP Server User Guide](https://github.com/opensearch-project/opensearch-mcp-server-py/blob/main/USER_GUIDE.md#authentication) を参照してください。

### ステップ 4: Amazon Q にコンテキストを与える

どのクラスターにクエリを投げるべきかを Amazon Q が適切に判断できるように、チームは利用できるクラスターとその中身を説明する以下のコンテキストプロンプトを Amazon Q に与えました。

```text
The following OpenSearch clusters are available:

* hardware-logs: Contains detailed hardware engineering logs including voltage readings, temperature data, and hardware failure events.
* droplet-metrics: Stores performance metrics for droplets including CPU, memory, network, and storage metrics.
* system-events: Contains system-level events, lifecycle events, and administrative actions.

When investigating droplet failures, first check system-events for any lifecycle events, then examine hardware-logs for potential hardware failures, and finally analyze droplet-metrics for performance anomalies.
```

このコンテキストプロンプトによって、Amazon Q はデータの構成を把握し、適切な調査手順を自分で組み立てられるようになります。

## ワークフローの実際

このセットアップにより、EC2 チームは droplet の問題の調査を Amazon Q に依頼できるようになりました。以下にやり取りの例を示します。

**ユーザーのクエリ**: 昨日発生した、ハードウェア ID ABC123 の droplet 障害を分析してください。

**Amazon Q の処理**:

1. Amazon Q は、複数の OpenSearch クラスターを確認する必要があると判断します。
2. クエリ対象のクラスターを指定して、OpenSearch MCP サーバーのツールを呼び出します。

   ```json
   {
     "arguments": {
       "opensearch_cluster_name": "system-events",
       "index": "lifecycle-events",
       "query": {
         "bool": {
           "must": [
             { "match": { "hardware_id": "ABC123" } },
             { "range": { "timestamp": { "gte": "now-1d", "lte": "now" } } }
           ]
         }
       }
     },
     "name": "SearchIndexTool"
   }
   ```

3. 関連するライフサイクルイベントが見つかると、次にハードウェアのログにクエリを投げます。

   ```json
   {
     "arguments": {
       "opensearch_cluster_name": "hardware-logs",
       "index": "voltage-readings",
       "query": {
         "bool": {
           "must": [
             { "match": { "hardware_id": "ABC123" } },
             { "range": { "timestamp": { "gte": "2025-07-09T00:00:00", "lte": "2025-07-09T18:30:00" } } }
           ]
         }
       }
     },
     "name": "SearchIndexTool"
   }
   ```

4. 最後に、障害に至るまでのパフォーマンスメトリクスを分析します。

   ```json
   {
     "arguments": {
       "opensearch_cluster_name": "droplet-metrics",
       "index": "performance-metrics",
       "query": {
         "bool": {
           "must": [
             { "match": { "hardware_id": "ABC123" } },
             { "range": { "timestamp": { "gte": "2025-07-09T17:30:00", "lte": "2025-07-09T18:30:00" } } }
           ]
         }
       }
     },
     "name": "SearchIndexTool"
   }
   ```

**応答の例**: ハードウェア ID ABC123 の droplet 障害の分析結果

**根本原因:** 障害の前に電圧の異常を検出

- 18:15:23 のシステムイベント: 緊急シャットダウンが開始された
- ハードウェアのログで、18:10:05 から電圧の変動が見られる
- パフォーマンスメトリクスでは、18:09:30 に CPU 温度が 85°C まで上昇している

**タイムライン:**

- 18:09:30: CPU 温度が 85°C に急上昇
- 18:10:05: 電圧の変動が始まる (3.1V から 2.7V)
- 18:15:23: 緊急シャットダウンが開始
- 18:15:45: droplet の障害を記録

**推奨事項:** ハードウェア ID ABC123 の電力供給系統を調査してください。チケット P12345678 でも同様の電圧異常が確認されています。

## 結果と効果

この仕組みの導入によって、EC2 チームは次のような効果を得ています。

- **調査時間の短縮**: これまで手作業での突き合わせに数時間かかっていた作業が、数分で終わるようになりました。
- **正確性の向上**: 体系的な手順でデータを集めるため、データ収集時の人為的なミスがなくなります。
- **知識の共有**: 経験の浅いエンジニアでも、複雑な問題を調査できるようになりました。
- **パターンの認識**: これまで「原因不明」とされていた障害のうち、約 30 件を分類できました。
- **分析の標準化**: すべての調査を一貫した形式で行うため、チーム内での連携がしやすくなります。

## まとめ

EC2 チームは、OpenSearch MCP サーバーと Amazon Q を組み合わせて実際の運用課題に取り組み、こうした分析を自動で行えるシステムを作り上げました。マルチクラスター接続機能と IAM 認証を組み合わせることで、問題をすばやく診断して解決策を提示できる仕組みを構築しており、フリート全体の droplet の品質向上につながることが期待されます。

このアプローチは、分散したデータソースについて同様の課題を抱える他のチームにも応用できます。AI を活用した運用の中核となるコンポーネントとして、OpenSearch MCP サーバーが柔軟に使えることを示す事例でもあります。さらに、自動化パイプラインを導入する、コンテキストプロンプトに調査の例を追加する、プロンプトを継続的に改善してより良い推奨事項を引き出す、といった取り組みによって、調査の質をさらに高められます。
