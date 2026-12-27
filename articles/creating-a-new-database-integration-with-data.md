---
title: "[翻訳] Data Prepper で新しいデータベース連携を作成する手順"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "mongodb", "dynamodb", "java"]
publication_name: "opensearch"
published: true
published_at: 2024-11-05
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/creating-a-new-database-integration-with-data-prepper/

Data Prepper はオープンソースのデータコレクターで、トレースデータやログデータを収集、フィルタリング、エンリッチ、集約できます。Data Prepper を使うと、OpenSearch での後続の分析や可視化に向けてデータを整えられます。

Data Prepper のパイプラインは、ソース、任意で指定するプロセッサー群、1 つ以上のシンクという 3 つの主要コンポーネントで構成されます。詳細は [Data Prepper key concepts and fundamentals](https://opensearch.org/docs/latest/data-prepper/#key-concepts-and-fundamentals) を参照してください。以降のセクションでは、Data Prepper に新しいデータベースのソース連携を実装する手順を説明します。

## プッシュ型ソースとプル型ソース

Data Prepper のソースプラグインは、プッシュ型とプル型の 2 種類に分かれます。

HTTP や OpenTelemetry (OTel) などの *プル型ソース* は、複数の Data Prepper コンテナに簡単にスケールできます。*プッシュ型ソース* は、Kubernetes、NGINX、Docker Swarm などの負荷分散の仕組みを使って、ワークロードを複数の Data Prepper コンテナに振り分けます。

:::message
訳注: 原文ではこの段落の「プル型」と「プッシュ型」が入れ替わっています。HTTP ソースや OTel ソースはクライアントから送られてくるデータを受け付けるプッシュ型ソースで、ロードバランサーで負荷を分散します。source coordination を使うのはプル型ソースです (次の段落の説明が正しい内容です)。
:::

プッシュ型ソースと異なり、プル型ソースは [source coordination](https://opensearch.org/docs/latest/data-prepper/managing-data-prepper/source-coordination/) を使って、複数のコンテナ間でのスケーラビリティと作業の分散を実現します。source coordination は、[Kinesis Client Library](https://docs.aws.amazon.com/streams/latest/dev/shared-throughput-kcl-consumers.html) と同様に、外部ストアをリーステーブルとして使います。

## source coordination の作業パーティションを定義する

Data Prepper は source coordination を使って、作業パーティションを複数の Data Prepper コンテナに分配します。

source coordination を使う新しい Data Prepper ソースを作るときは、最初に作業パーティションを特定し、その範囲を決めます。

作業パーティションの定義はソースごとに異なります。`s3` ソースでは、Amazon Simple Storage Service (Amazon S3) の各オブジェクトが 1 つのパーティションです。`opensearch` ソースではインデックスがパーティションになります。Amazon DynamoDB ソースには 2 種類のパーティションがあり、エクスポートには S3 のデータファイルを、ストリーム処理にはシャードを使います。

## source coordination に対応した Data Prepper プラグインを作成する

source coordination を使うプラグインは、メインのプラグインクラスと設定クラスの 2 つのクラスで構成されます。設定クラスには、データのエンドポイント、認可情報、パフォーマンスチューニング用のパラメータなど、ユーザーが入力する項目をすべて定義します。プラグインの動作に必要なユーザー入力は、すべてこの設定クラスで指定してください。

実装の出発点としては、Data Prepper リポジトリの[サンプルソースコード](https://github.com/graytaylor0/data-prepper/blob/SourceCoordinationSampleSource/data-prepper-plugins/sample-source-coordination-source/src/main/java/SampleSource.java)を参照してください。

この例は[架空のデータベースソース](https://github.com/graytaylor0/data-prepper/blob/SourceCoordinationSampleSource/data-prepper-plugins/sample-source-coordination-source/src/main/java/SampleSourceConfig.java)の基本的な設定を示しており、必要な項目は `database_name`、`username`、`password` だけです。プラグイン名と設定クラスは `@DataPrepperPlugin` アノテーションで定義します。

このソースを Data Prepper で動かす `pipeline.yaml` ファイルは次のようになります。

```yaml
version: 2
sample-source-pipeline:
  source:
   sample_source:
     database_name: "my-database"
     username: 'my-username'
     password: 'my-password'
  sink:
    - stdout:
```

## source coordination API を使う

[source coordination インターフェイス](https://github.com/opensearch-project/data-prepper/blob/main/data-prepper-api/src/main/java/org/opensearch/dataprepper/model/source/coordinator/enhanced/EnhancedSourceCoordinator.java)は、[source coordination ストア](https://github.com/opensearch-project/data-prepper/blob/main/data-prepper-api/src/main/java/org/opensearch/dataprepper/model/source/SourceCoordinationStore.java)を操作するメソッドを定義しています。

これらのメソッドで、パーティションの CRUD 操作や、`acquireAvailablePartition(String partitionType)` による次の利用可能なパーティションの取得ができます。source coordination でよく使われるパターンでは、1 つの Data Prepper コンテナを「リーダー」にして、パーティションの検出と作成を担当させます。具体的には、起動時に「リーダーパーティション」を初期化し、`acquireAvailablePartition(LeaderPartition.PARTITION_TYPE)` を使ってパーティション管理の役割を割り当てます。

次のコードスニペットは、各パーティションが個々のデータベースファイルに対応する架空のデータベースを使って、source coordination の基本的な処理の流れを示しています。[コード全体](https://github.com/graytaylor0/data-prepper/blob/6e38dead8e9beca089381519654f329b82524b9d/data-prepper-plugins/sample-source-coordination-source/src/main/java/DatabaseWorker.java#L40)は GitHub で参照できます。

```java
public void run() {

    while (!Thread.currentThread().isInterrupted()) {
        try {

            // 1 - Check if this node is already the leader. If it is not, then try to acquire leadership in case the leader node has crashed
            if (leaderPartition == null) {
                final Optional<EnhancedSourcePartition> sourcePartition = sourceCoordinator.acquireAvailablePartition(LeaderPartition.PARTITION_TYPE);
                if (sourcePartition.isPresent()) {
                    LOG.info("Running as a LEADER that will discover new database files and create partitions");
                    leaderPartition = (LeaderPartition) sourcePartition.get();
                }
            }

            // 2- If this node is the leader, run discovery of new database files and create partitions
            if (leaderPartition != null) {
                final List<EnhancedSourcePartition<DatabaseFilePartitionProgressState>> databaseFilePartitions = discoverDatabaseFilePartitions();
                LOG.info("Discovered {} new database file partitions", databaseFilePartitions.size());

                databaseFilePartitions.forEach(databaseFilePartition -> {
                    sourceCoordinator.createPartition(databaseFilePartition);
                });

                LOG.info("Created {} database file partitions in the source coordination store", databaseFilePartitions.size());
            }

            // 3 - Grab a database file partition, process it by writing to the buffer, and mark that database file partition as completed
            final Optional<EnhancedSourcePartition> databaseFilePartition = sourceCoordinator.acquireAvailablePartition(DatabaseFilePartition.PARTITION_TYPE);

            // 4 - If it's empty that means there are no more database files to process for now. If it's not empty, the database file is processed and then marked as COMPLETED in the source coordination store
            if (databaseFilePartition.isPresent()) {
                processDataFile(databaseFilePartition.get().getPartitionKey());
                sourceCoordinator.completePartition(databaseFilePartition.get());
            }

        } catch (final Exception e) {
            LOG.error("Received an exception in DatabaseWorker loop, retrying");
        }
    }
}
```

Data Prepper で source coordination を実装するときの主な構成要素と処理の流れは次のとおりです。

1. Data Prepper の起動時にリーダーパーティションを作成します ([該当コード](https://github.com/graytaylor0/data-prepper/blob/6e38dead8e9beca089381519654f329b82524b9d/data-prepper-plugins/sample-source-coordination-source/src/main/java/SampleSource.java#L41)を参照してください)。リーダーパーティションは 1 つだけで、`acquireAvailablePartition(LeaderPartition.PARTITION_TYPE)` の呼び出しに成功した Data Prepper ノードに割り当てられます。このノードが新しいデータベースファイルを検出する役割を担います。
2. リーダーパーティションを持つ Data Prepper ノードは、架空のデータベースに問い合わせて、source coordination ストアに新しいパーティションを作成します。これにより、このソースを実行しているすべてのノードがデータベースファイルのパーティションにアクセスできるようになります。
3. 処理するデータベースファイルのパーティションを取得します。処理が必要なパーティションがない場合は、空の `Optional` が返ります。
4. データベースファイルを処理し、そのレコードを個別の `Events` として Data Prepper のバッファに書き込みます。すべてのレコードをバッファに書き込んだら、source coordination ストアでそのデータベースファイルのパーティションを `COMPLETED` にします。これにより、同じファイルが再度処理されることはありません。

## source coordination を使う Data Prepper を実行してテストする

新しいプラグインを作る前に、Data Prepper をローカルでセットアップして実行しておく必要があります。以下の手順では、source coordination を使って MongoDB から OpenSearch にドキュメントをストリーミングするように Data Prepper を設定します。この例では Data Prepper のインスタンスを 1 つだけ使いますが、同じパイプライン設定と、`data-prepper-config.yaml` で定義した共通の source coordination ストア設定を使って複数のインスタンスを実行すれば、source coordination によってスケールさせられます。

### ステップ 1: ローカル開発用に Data Prepper をセットアップする

さまざまな環境で Data Prepper を実行する方法の全体像は、[OpenSearch Data Prepper Developer Guide](https://github.com/opensearch-project/data-prepper/blob/main/docs/developer_guide.md) にまとまっています。

新しいソースプラグインを作るには、次のコマンドで Data Prepper リポジトリをクローンし、ソースからビルドする必要があります。

- Data Prepper リポジトリをクローンします。

```bash
git clone https://github.com/opensearch-project/data-prepper.git
```

- Data Prepper をソースからビルドします。

```bash
./gradlew assemble
```

### ステップ 2: MongoDB をローカルでセットアップする

まず、[MongoDB のインストールガイド](https://www.mongodb.com/docs/manual/installation/)に従って MongoDB をインストールし、設定します。MongoDB を起動する前に、[Convert a Standalone Self-Managed mongod to a Replica Set](https://www.mongodb.com/docs/manual/tutorial/convert-standalone-to-replica-set/) の手順で [MongoDB の change stream](https://www.mongodb.com/docs/manual/changeStreams/) を有効にします。

次に、`mongosh` を実行して MongoDB シェルを起動し、次の構文でシェル内に新しいユーザーとパスワードを作成します。このユーザー名とパスワードは、後で Data Prepper の `pipeline.yaml` ファイルで使います。MongoDB のユーザー作成の詳細は [Create User Documentation](https://www.mongodb.com/docs/manual/reference/method/db.createUser/) を参照してください。

```
use admin
db.createUser({"user": "dbuser","pwd": "admin1234","roles": []});
```

続いて、`demo` という名前の新しいデータベースを作成します。

```
use demo
```

次に、次の構文で `demo` データベースに `demo_collection` という名前の新しい MongoDB コレクションを作成します。

```
db.createCollection("demo_collection")
```

最後に、次の構文でコレクションにサンプルレコードを追加します。これらのレコードは、MongoDB パイプラインのエクスポートフェーズで処理されます。

```
db.demo_collection.insertOne({"key-one": "value-one"})
db.demo_collection.insertOne({"key-two": "value-two"})
db.demo_collection.insertOne({"key-three": "value-three"})
```

### ステップ 3: OpenSearch をローカルでセットアップする

OpenSearch をローカルで実行するには、[Installation quickstart](https://opensearch.org/docs/latest/getting-started/quickstart/) の手順に従います。

### ステップ 4: Amazon S3 バケットを作成する

[Create a new S3 bucket](https://docs.aws.amazon.com/AmazonS3/latest/userguide/creating-bucket.html) の手順でバケットを作成します。既存のバケットがある場合、このステップは省略できます。MongoDB の change stream を読み取れるのは一度に 1 つのノードだけです。そのため、マルチノード構成で複数の Data Prepper コンテナが並列に処理して OpenSearch に書き込めるように、この S3 バケットを使います。

### ステップ 5: DynamoDB と S3 にアクセスするための AWS 認証情報を取得する

Data Prepper が DynamoDB の source coordination ストアとステップ 4 の S3 バケットを操作できるように、次のポリシーの権限を持つ AWS ロールを設定します。`MONGODB_BUCKET`、`REGION`、`AWS_ACCOUNT_ID` は自分の環境の値に置き換えてください。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "s3Access",
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": [ "arn:aws:s3:::{{MONGODB_BUCKET}}/*" ]
    },
    {
      "Sid": "allowReadingFromS3Buckets",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:GetBucketLocation",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::{{MONGODB_BUCKET}}",
        "arn:aws:s3:::{{MONGODB_BUCKET}}/*"
      ]
    },
    {
      "Sid": "allowListAllMyBuckets",
      "Effect":"Allow",
      "Action":"s3:ListAllMyBuckets",
      "Resource":"arn:aws:s3:::*"
    },
    {
      "Sid": "ReadWriteSourceCoordinationDynamoStore",
      "Effect": "Allow",
      "Action": [
        "dynamodb:DescribeTimeToLive",
        "dynamodb:UpdateTimeToLive",
        "dynamodb:DescribeTable",
        "dynamodb:CreateTable",
        "dynamodb:GetItem",
        "dynamodb:DeleteItem",
        "dynamodb:PutItem",
        "dynamodb:Query"
      ],
      "Resource": [
        "arn:aws:dynamodb:${REGION}:${AWS_ACCOUNT_ID}:table/DataPrepperSourceCoordinationStore",
        "arn:aws:dynamodb:${REGION}:${AWS_ACCOUNT_ID}:table/DataPrepperSourceCoordinationStore/index/source-status"
      ]
    }
  ]
}
```

次のコマンドを実行し、先ほど定義したロールに対応する認証情報の `Access Key Id` と `Secret Access Key` を入力します。

```bash
aws configure
```

続いて、次の環境変数を設定します。

```bash
export AWS_REGION="{{REGION}}"
export SOURCE_COORDINATION_PIPELINE_IDENTIFIER="test-mongodb"
```

`SOURCE_COORDINATION_PIPELINE_IDENTIFIER` は、ステップ 6 で `data-prepper-config.yaml` ファイルに定義する `partition_prefix` と同じ値にする必要があります。

### ステップ 6: data-prepper-config.yaml ファイルを作成する

Data Prepper の source coordination ストアは `data-prepper-config.yaml` ファイルで設定します。現時点では、このストアは DynamoDB だけをサポートしています。

`data-prepper/release/archives/linux/build/install/opensearch-data-prepper-$VERSION-linux-x64/config/` ディレクトリに `data-prepper-config.yaml` という名前のファイルを作成します。次の内容を記述し、`REGION` を DynamoDB テーブルを置くリージョンに、`ROLE_ARN_FROM_STEP_5` を該当するロールの Amazon リソースネーム (ARN) に置き換えてください。

```yaml
ssl: false
source_coordination:
  partition_prefix: "test-mongodb"
  store:
    dynamodb:
      sts_role_arn: "{{ROLE_ARN_FROM_STEP_5}}"
      table_name: "DataPrepperSourceCoordinationStore"
      region: "{{REGION}}"
      skip_table_creation: false
```

`skip_table_creation` パラメータを `false` にすると、Data Prepper は起動時にテーブルがなければ作成します。2 回目以降の実行では、このフラグを `true` にすると起動が速くなります。

`partition_prefix` を使うと、source coordination ストア上でパイプラインをソフトリセットできます。新しいソースプラグインをテストするときは、このプレフィックスを `test-mongodb-1`、`test-mongodb-2` のように変えていくと、Data Prepper は前回までのテスト実行で作られた DynamoDB の項目を無視します。

### ステップ 7: `pipeline.yaml` ファイルを作成する

`data-prepper/release/archives/linux/build/install/opensearch-data-prepper-$VERSION-linux-x64/pipelines/` ディレクトリに、次の内容で `pipeline.yaml` ファイルを作成します。`S3_BUCKET_NAME`、`S3_BUCKET_REGION`、`ROLE_ARN_FROM_STEP_5`、OpenSearch のパスワードは自分の環境に合わせて変更してください。

```yaml
pipeline: 
  workers: 2 
  delay: 0 
  buffer: 
    bounded_blocking: 
      batch_size: 125000 
      buffer_size: 1000000 
  source: 
    mongodb: 
      host: "localhost" 
      port: 27017 
      acknowledgments: true 
      s3_bucket: "{{S3_BUCKET_NAME}}"  
      s3_region: "{{S3_BUCKET_REGION}}" 
      s3_prefix: "mongodb-opensearch"
      insecure: "true" 
      ssl_insecure_disable_verification: "true" 
      authentication:
        username: "dbuser"
        password: "admin1234"
      collections: 
        - collection: "demo.demo_collection"
          export: true
          stream: true
      aws:
        sts_role_arn: "{{ROLE_ARN_FROM_STEP_5}}"
  sink: 
    - opensearch:  
        hosts: [ "http://localhost:9200" ] 
        index: "mongodb-index" 
        document_id: "${getMetadata(\"primary_key\")}" 
        action: "${getMetadata(\"opensearch_action\")}" 
        document_version: "${getMetadata(\"document_version\")}" 
        document_version_type: "external" 
        # Default username
        username: "admin"
        # Change to your OpenSearch password if needed. For running OpenSearch with Docker Compose, this is set by the environment variable OPENSEARCH_INITIAL_ADMIN_PASSWORD
        password: "OpenSearchMongoDB1#"
        flush_timeout: -1
```

### ステップ 8: パイプラインを実行する

AWS 認証情報を設定し、MongoDB と OpenSearch の両方をローカルマシンで起動したら、パイプラインを起動できます。

まず、Data Prepper のバイナリがあるディレクトリに移動します。

```bash
cd data-prepper/release/archives/linux/build/install/opensearch-data-prepper-$VERSION-linux-x64
```

次に、以下のコマンドで Data Prepper を起動します。

```bash
bin/data-prepper
```

### ステップ 9: エクスポートされたドキュメントを OpenSearch で確認する

エクスポートが完了するまで待ちます。1 分ほどかかることがあります。Data Prepper が `org.opensearch.dataprepper.plugins.source.s3.ScanObjectWorker - Received all acknowledgments for folder partition` のようなログを出力したら、`http://localhost:5601` を開いて OpenSearch Dashboards にアクセスします。

**Dev Tools** アプリケーションを開き、コンソールエディタに `GET mongodb-index/_search` と入力して、ステップ 2 で作成した MongoDB のドキュメントを取得します。

### ステップ 10: MongoDB にサンプルドキュメントを追加する

次のコマンドで MongoDB にサンプルドキュメントを追加します。

```
db.demo_collection.insertOne({"key-four": "value-four"})
db.demo_collection.insertOne({"key-five": "value-five"})
db.demo_collection.insertOne({"key-six": "value-six"})
```

これで、Data Prepper の MongoDB ソースが MongoDB の change stream からこれらのドキュメントを取り出します。

### ステップ 11: ストリーミングされたドキュメントを OpenSearch で確認する

Data Prepper が再び `org.opensearch.dataprepper.plugins.source.s3.ScanObjectWorker - Received all acknowledgments for folder partition` のようなログを出力したら、**Dev Tools** に戻り、`GET mongodb-index/_search` でもう一度インデックスを検索します。

### ステップ 12: リソースをクリーンアップする

作業が終わったら、DynamoDB の source coordination ストアと S3 バケットを削除し、Data Prepper、MongoDB、OpenSearch のインスタンスを停止してください。

## まとめ

本記事では、Data Prepper のアーキテクチャと、source coordination を使ってスケーラブルなプラグインを作成する手順を説明しました。新しいデータベースプラグインの提案、プラグイン作成についての相談、Data Prepper に関する一般的な質問があれば、Data Prepper リポジトリで[新しいディスカッションを作成](https://github.com/opensearch-project/data-prepper/discussions)してください。Data Prepper のコミュニティとメンテナーが皆さんの取り組みをサポートします。
