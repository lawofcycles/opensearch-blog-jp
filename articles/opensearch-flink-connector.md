---
title: "[翻訳] Apache Flink Connector for OpenSearch"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "flink", "streaming"]
publication_name: "opensearch"
published: true
published_at: 2023-02-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-flink-connector/

Apache Flink® と OpenSearch® は、どちらも広く知られ、成功を収めているオープンソースプロジェクトです。使ったことがなくても、検索やストリーミングデータ変換のユースケースで名前を見聞きしたことはあるでしょう。それには理由があります。2 つのプロジェクトが対象とする技術分野は異なりますが、どちらもそれぞれの役割を十分に果たしているからです。

本記事では、Apache Flink Connector for OpenSearch が 2 つのプロジェクトをどのようにつなぐのかを説明します。このコネクタを使うと、データ変換の結果を OpenSearch のインデックスに直接書き込めます。

![](/images/opensearch-flink-connector/1d62a6bb0820.png)

## Flink とは

[公式プロジェクトサイト](https://flink.apache.org/) では次のように説明されています。

> Apache Flink は、無制限 (unbounded) および有限 (bounded) のデータストリームに対してステートフルな計算を行うためのフレームワークであり、分散処理エンジンです。Apache Flink は一般的なあらゆるクラスタ環境で動作し、インメモリの速度で、どのような規模でも計算を実行できるように設計されています。

Apache Flink は Stratosphere の分散実行エンジンのフォークとして始まり、2014 年 3 月に Apache Incubator プロジェクトになりました。2014 年 12 月には Apache のトップレベルプロジェクトとして承認されています。

Flink は、Java、Python、Scala でアプリケーションを作るための基盤を提供する **フレームワーク** であると同時に、垂直方向にも水平方向にもスケールできる **分散処理エンジン** でもあります。無制限のデータセット (ストリーミングなど) と有限のデータセット (バッチ) の両方を対象にデータパイプラインを作成でき、計算の要件に応じてさまざまな抽象度の API を使い分けられます。データの読み込みと書き出しは、Apache Kafka と同様に、差し替え可能な専用のコネクタを通じて行います。Apache Flink のコネクタのエコシステムは今も拡大を続けており、新しい技術への対応が定期的に追加されています。

こうした特徴から、Apache Flink は幅広い業界やユースケースで、オープンソースのデータ処理基盤の第一候補になっています。

## Aiven が他の選択肢ではなく Apache Flink を選んだ理由

Aiven はドッグフーディングを実践しています。つまり、Aiven 自身が Aiven の上で動いており、顧客に提供しているものと同じデータ基盤を社内でも運用しています。社内のニーズに対してオープンソースのソリューションを評価し、経験を積み、安定して運用できる状態にしてから、自信が持てた段階で顧客に提供する、というのが私たちの基本的な進め方です。

Flink にも同じ進め方を取りました。Flink を選んだ理由は、オープンソースであること (Aiven はオープンソースを重視しており、[専任の OSPO チーム](https://aiven.io/blog/aivens-open-source-program-office) もあります) と、大規模で多様な、協力的なコミュニティがあることです。

技術面では、Flink はデータ処理のデファクトスタンダードになるための条件をすべて備えています。具体的には次のとおりです。

- 無制限のデータパイプラインと有限のデータパイプラインを統一的に扱えます。そのため、バッチからストリーミングへの移行は、データの入力元と出力先を定義し直すだけで済みます。
- 計算とデータストレージが分離されています。そのため、変換処理の層を設計し直さずにバックエンドを変更できます。
- 大規模なワークロードに対応できるよう、垂直方向にも水平方向にもスケールします。
- 充実した SQL インターフェースを備えており、私たちが必要とするデータ変換をすべて SQL で書けます。
- さまざまな抽象度の言語 SDK が用意されています。
- PostgreSQL®、Apache Kafka®、そして今回から OpenSearch といった他のオープンソースツールとネイティブに連携できます。

## Aiven での Flink の使い方

[Apache Flink の SQL 関数](https://nightlies.apache.org/flink/flink-docs-master/docs/dev/table/functions/systemfunctions/) は種類が豊富なので、Flink では非常に多様なデータパイプラインを定義できます。Aiven では、従来の分析やフィルタリングのワークロードに加えて、主に次の 2 つのユースケースで Flink を使っている、または使う予定です。

- **ストリーミング結合**: Aiven のデータは Apache Kafka を通じてストリーミングされています。Flink のジョブで、さまざまなソースからのデータをその場で統合し、ルックアップやデータの検証を行います。これにより、データウェアハウスの負荷を減らせます。
- **セッション化**: データウェアハウスで「ユーザーセッション」を算出するには多くのリソースが必要です。[Flink のウォーターマーク機能](https://nightlies.apache.org/flink/flink-docs-master/docs/dev/table/functions/systemfunctions/) を使うと、シンプルな SQL クエリでセッション化を実行できます。

## Flink を始めるには

[Apache Flink のドキュメント](https://nightlies.apache.org/flink/flink-docs-master/) は、ツールの背景にある理論と実際の使い方の両方を詳しく解説しており、とても役に立ちます。

最初のデータパイプラインを定義するときは、Flink で最も抽象度の高い SQL レイヤーを使うと取り組みやすいでしょう。最低限の機能を備えた [Docker 版の Flink](https://github.com/aiven/sql-cli-for-apache-flink-docker) で試すこともできますし、より使いやすい [Aiven for Apache Flink](https://aiven.io/flink?utm_source=blog&utm_medium=organic&utm_campaign=blog_opensearch_flink_opensearch_connector) を使うこともできます。

実践的な例としては、Apache Flink といくつかの SQL 文で [リアルタイムのアラートの仕組みを構築する方法](https://docs.aiven.io/docs/products/flink/howto/real-time-alerting-solution) を参照してください。

## Apache Flink Connector for OpenSearch でできること

[Apache Flink Connector for OpenSearch](https://github.com/apache/flink-connector-opensearch/) を使うと、Apache Flink から [OpenSearch](https://opensearch.org/) のインデックスにデータを書き込めます (シンク側)。インデックスからの読み込み (ソース側) には対応していません。このコネクタは Apache Flink がサポートする多数のコネクタに最近加わったもので、リリース **1.16** 以降で利用できます。

[Apache Flink Connector for OpenSearch](https://github.com/apache/flink-connector-opensearch/) は、DataStream API と Table API の 2 種類の API に対応しています。OpenSearch で使い始めるには Table API が最も手軽です。多くのユーザーになじみのある SQL で書けるからです。[公式の手順](https://nightlies.apache.org/flink/flink-docs-release-1.16/docs/connectors/table/opensearch/) に従って、SQL 版のコネクタをダウンロードし、Apache Flink クラスタにデプロイしてください。

## Apache Flink Connector for OpenSearch を使ってみる

OpenSearch クラスタを準備するには、[OpenSearch のインストール手順](https://opensearch.org/docs/latest/opensearch/install/index/) に従ってください。ローカルで OpenSearch クラスタを動かす最も手早い方法は、[Docker コンテナ](https://opensearch.org/docs/latest/opensearch/install/docker/) を起動することです。

```bash
docker run -d                           \
    -p 9200:9200                        \
    -p 9600:9600                        \
    -e "discovery.type=single-node"     \
    opensearchproject/opensearch:2.5.0
```

OpenSearch の最新バージョンは [**2.5.0**](https://opensearch.org/blog/opensearch-2-5-is-live/) ですが、[Apache Flink Connector for OpenSearch](https://github.com/apache/flink-connector-opensearch/) は `1.x` と `2.x` のどの OpenSearch バージョンでも使えます。

### Apache Flink SQL Client で OpenSearch にデータを書き込む

OpenSearch クラスタが起動したら、Apache Flink の [SQL Client](https://nightlies.apache.org/flink/flink-docs-master/docs/dev/table/sqlclient/) を使って、OpenSearch をバックエンドとするテーブルを作成できます。次の SQL 文は、`users` という名前の OpenSearch インデックスを参照する Apache Flink のテーブル定義 (`myUserTable`) を作成します。

```sql
CREATE TABLE myUserTable (
  user_id STRING,
  user_name STRING,
  uv BIGINT,
  pv BIGINT,
  PRIMARY KEY (user_id) NOT ENFORCED
) WITH (
  'connector' = 'opensearch',
  'hosts' = 'https://localhost:9200',
  'username' = 'admin',
  'password' = 'admin',
  'allow-insecure' = 'true',
  'index' = 'users'
);
```

`'connector' = 'opensearch'` パラメータはコネクタの種類を指定します。`hosts`、`username`、`password` は、書き込み先の OpenSearch のエンドポイントと認証情報を指定します。OpenSearch のディストリビューションはデフォルトでセキュリティが有効になっており、HTTPS での通信とユーザー名・パスワードによる認証が必須です。`allow-insecure` コネクタオプションを指定すると、自己署名証明書を使うクラスタにも接続できます。`index` パラメータは書き込み先の OpenSearch インデックスを指定します。

このテーブルにデータを挿入すると何が起きるのか、試してみましょう。

次の SQL 文は、`myUserTable` テーブルにデータを挿入します。

```sql
INSERT INTO myUserTable VALUES ('u1', 'admin', 100, 200)
```

データは書き込み先の OpenSearch インデックス `users` に反映されているはずです。次のように `curl` コマンドでインデックスを検索して確認できます。

```bash
curl -ki -u admin:admin https://localhost:9200/users/_search?pretty
```

結果の `_source` フィールドには、先ほどの SQL 文で指定した値が含まれているはずです。

```json
{
  ...,
  "hits" : {
    ...,
    "hits" : [
      {
        "_index" : "users",
        "_id" : "u1",
        "_score" : 1.0,
        "_source" : {
          "user_id" : "u1",
          "user_name" : "admin",
          "uv" : 100,
          "pv" : 200
        }
      }
    ]
  }
}
```

### Apache Flink DataStream API で OpenSearch にデータを書き込む

[Apache Flink DataStream API](https://nightlies.apache.org/flink/flink-docs-master/docs/dev/datastream/overview/) を使うと、Apache Flink のデータパイプラインを Java や Scala で書けます。この API からも Apache Flink Connector for OpenSearch を使えます。

使用するビルドツールごとに必要な依存関係については、[OpenSearch SQL Connector](https://nightlies.apache.org/flink/flink-docs-release-1.16/docs/connectors/table/opensearch/) の手順を参照してください。次の例は、前述の SQL ベースのコードと同じように、OpenSearch インデックス `users` にデータを書き込みます。

```java
final StreamExecutionEnvironment env = StreamExecutionEnvironment
        .createRemoteEnvironment("localhost", 8081);

final Collection<Tuple4<String, String, Long, Long>> users = new ArrayList<>();
users.add(Tuple4.of("u1", "admin", 100L, 200L));

final DataStream<Tuple4<String, String, Long, Long>> source = env.fromCollection(users);
final OpensearchSink<Tuple4<String, String, Long, Long>> sink =
    new OpensearchSinkBuilder<Tuple4<String, String, Long, Long>>()
        .setHosts(new HttpHost("localhost", 9200, "https"))
        .setEmitter( (element, ctx, indexer) -> {
            indexer.add(
                Requests
                    .indexRequest()
                    .index("users")
                    .id(element.f0)
                    .source(Map.ofEntries(
                        Map.entry("user_id", element.f0),
                        Map.entry("user_name", element.f1),
                        Map.entry("uv", element.f2),
                        Map.entry("pv", element.f3)
                    )));
                })
        .setConnectionUsername("admin")
        .setConnectionPassword("admin")
        .setAllowInsecure(true)
        .setBulkFlushMaxActions(1)
        .build();

source.sinkTo(sink);
env.execute("OpenSearch end to end sink test example"); 
```

先ほどの例と同じく、データは OpenSearch インデックス `users` に反映されているはずです。

## コントリビュートの方法

[Apache Flink Connector for OpenSearch](https://github.com/apache/flink-connector-opensearch/) は [Apache Software Foundation](https://www.apache.org/) がホストしているので、誰でもコントリビュートできます。

手順はとてもシンプルです。

- [JIRA issue](https://issues.apache.org/jira/projects/FLINK) を作成します。
- [Apache Flink Connector for OpenSearch のリポジトリ](https://github.com/apache/flink-connector-opensearch/) にプルリクエストを作成します。
- 必要であれば、プルリクエストがマージされた後に、[リリースプロセス](https://cwiki.apache.org/confluence/display/FLINK/Creating+a+flink-connector+release) に従ってコネクタのリリースを依頼します。

Apache Flink には大きなコミュニティがあり、プロジェクトは活発に開発されています。変更のレビューやマージには時間がかかることもありますが、それを理由にコントリビュートをためらう必要はありません。現在開発中の興味深い新機能の 1 つに、[こちらの提案](https://cwiki.apache.org/confluence/display/FLINK/FLIP-171%3A+Async+Sink) に基づく新世代のシンクの実装があります。[関連するプルリクエスト](https://github.com/apache/flink-connector-opensearch/pull/5) はすでに作成されているので、ぜひ確認してコントリビュートしてください。

開発に参加したい場合や、Apache Flink コミュニティの動向を追いたい場合は、[メーリングリスト](https://flink.apache.org/community.html#how-to-subscribe-to-a-mailing-list) の購読や公式の [Slack チャンネル](https://flink.apache.org/community.html#slack) への参加を検討してください。
