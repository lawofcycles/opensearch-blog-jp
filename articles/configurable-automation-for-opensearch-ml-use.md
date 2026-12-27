---
title: "[翻訳] OpenSearch の ML ユースケースに向けた設定可能な自動化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "machinelearning", "semanticsearch", "flowframework"]
publication_name: "opensearch"
published: true
published_at: 2024-04-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/configurable-automation-for-opensearch-ml-use-cases/

OpenSearch でセマンティック検索、ハイブリッド検索、マルチモーダル検索といった機械学習 (ML) の機能を使うには、複雑なセットアップや前処理を行う必要がありました。さらに、長いクエリを書かなければならず、時間がかかるうえに間違いも起こりやすくなります。

本記事では、[バージョン 2.13 でリリースされた](https://opensearch.org/blog/2.13-is-ready-for-download/) OpenSearch Flow Framework プラグインを紹介します。このプラグインは、こうした手間のかかる作業を簡単にするために作られました。プラグインを使えば、複雑なセットアップを 1 回の API 呼び出しで済ませられます。自動化用のテンプレートを用意しているので、コネクタの作成、モデルの登録とデプロイ、エージェントとツールの登録を 1 回の API 呼び出しで実行できます。複数の API を呼び出し、それぞれのレスポンスをもとに次の設定を組み立てる必要はもうありません。

## Flow Framework プラグイン以前

これまでは、[セマンティック検索のドキュメント](https://opensearch.org/docs/latest/search-plugins/semantic-search/)にあるとおり、セマンティック検索をセットアップするには *4 回の API 呼び出し*が必要でした。

1. リモートモデル用のコネクタを作成し、前処理と後処理の関数を指定する。
2. 前の手順で取得したコネクタ ID を使って、埋め込みモデルを登録する。
3. 登録したモデルのモデル ID を使って、ベクトル埋め込みを生成するインジェストパイプラインを設定する。
4. k-NN インデックスを作成し、前の手順で作成したパイプラインを設定する。

このセットアップを行うには、OpenSearch ML Commons の API に詳しい必要がありました。Flow Framework プラグインは、この作業を簡単にします。上のセマンティック検索の例を使って、プラグインでどれだけ簡単になるかを見ていきます。

## Flow Framework プラグインを使う場合

この例では、`semantic_search_with_cohere_embedding_query_enricher` ワークフローテンプレートを設定します。このテンプレートから作成したワークフローは、以下の設定を行います。

- 外部でホストされている Cohere のモデルをデプロイする
- そのモデルを使うインジェストパイプラインを作成する
- サンプルの k-NN インデックスを作成し、そのインデックスのデフォルトのモデル ID を定義する検索パイプラインを設定する

### ステップ 1: ワークフローを作成してプロビジョニングする

`semantic_search_with_cohere_embedding_query_enricher` ワークフローテンプレートを使うと、必須フィールドを 1 つ指定するだけでワークフローをプロビジョニングできます。必須フィールドは Cohere Embed モデルの API キーです。

```json
POST /_plugins/_flow_framework/workflow?use_case=semantic_search_with_cohere_embedding_query_enricher&provision=true
{
    "create_connector.credential.key" : "<YOUR API KEY>"
}
```

OpenSearch は一意のワークフロー ID を返します。この ID を使って、セットアップの進行状況を追跡・管理できます。

```json
{
  "workflow_id" : "8xL8bowB8y25Tqfenm50"
}
```

:::message
前の手順のワークフローは、デフォルトの k-NN インデックスを作成します。デフォルトのインデックス名は `my-nlp-index` です。
:::

テンプレートのデフォルト値は、リクエストボディで新しい値を指定すれば変更できます。このワークフローテンプレートのデフォルトパラメータ値の一覧は、[Cohere Embed semantic search defaults](https://github.com/opensearch-project/flow-framework/blob/2.13/src/main/resources/defaults/cohere-embedding-semantic-search-defaults.json) を参照してください。

### ステップ 2: インデックスにドキュメントを取り込む

ワークフローのプロビジョニングが完了したら、ワークフローが作成したインデックスにドキュメントを取り込めます。

```json
POST /my-nlp-index/_doc
{
  "passage_text": "Hello world",
  "id": "s1"
}
```

### ステップ 3: ベクトル検索を実行する

インデックスに対するベクトル検索も同じように簡単です。neural クエリ句を使えば、関連する結果を取得できます。

```json
GET /my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "Hi world",
        "k": 10
      }
    }
  }
}
```

Flow Framework プラグインによってこの複雑なセットアップが簡単になり、複雑な API を調べる手間をかけずに本来の作業に集中できるようになりました。私たちは、OpenSearch を手軽に使ってもらい、プロジェクトの新しい可能性を広げてもらうことを目指しています。

## ワークフローのリソースを確認する

作成したワークフローは、セマンティック検索に必要なリソースをすべてプロビジョニングしました。プロビジョニングされたリソースを確認するには、Get Workflow Status API にワークフローの `workflowID` を指定して呼び出します。

```json
GET /_plugins/_flow_framework/workflow/8xL8bowB8y25Tqfenm50/_status
```

## その他のデフォルトのユースケース

ほかのデフォルトのユースケースは、[置換テンプレート (substitution templates)](https://github.com/opensearch-project/flow-framework/tree/2.13/src/main/resources/substitutionTemplates) と、それぞれに対応する[デフォルト値](https://github.com/opensearch-project/flow-framework/tree/2.13/src/main/resources/defaults)で確認できます。

## 独自のユースケースを作成する

テンプレートは要件に合わせて変更できます。詳細は、[サンプルテンプレート](https://github.com/opensearch-project/flow-framework/tree/main/sample-templates)と [Automating configurations](https://opensearch.org/docs/latest/automating-configurations/index/) のドキュメントを参照してください。

## 今後の予定

OpenSearch の ML 機能をより簡単にプロビジョニングできるよう、引き続き改善を進めています。その一環として、ドラッグ & ドロップで操作できる使いやすいフロントエンドの画面を開発する予定です。この画面を使えば、ML 機能のプロビジョニングに伴う複雑な手順が簡単になり、ワークフローを手軽に設定・デプロイできるようになります。今後の更新をお待ちください。

ご意見やご提案があれば、以下の RFC にコメントしてください。

- [Backend RFC](https://github.com/opensearch-project/OpenSearch/issues/9213)
- [Frontend RFC](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4755)
- [Flow Framework の GitHub リポジトリ](https://github.com/opensearch-project/flow-framework)
- [Flow Framework Dashboards の GitHub リポジトリ](https://github.com/opensearch-project/dashboards-flow-framework)
