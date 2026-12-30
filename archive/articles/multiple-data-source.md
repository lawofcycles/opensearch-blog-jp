---
title: "[翻訳] リリースハイライト: 複数データソース機能"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2022-11-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/multiple-data-source/

現在の OpenSearch Dashboards のアーキテクチャは、1 つの OpenSearch クラスターにしか接続できません。そのため、複数の OpenSearch クラスターのデータを参照したり、Dashboards のエンドポイント間を行き来したりするには、OpenSearch と Dashboards の一式をクラスターごとに用意する必要があります。この課題を解決するため、リリース 2.4 で Multiple Data Sources (複数データソース) 機能を発表します。この機能は実験的機能で、OpenSearch Dashboards から複数のデータソースに接続できるようにします。

## メリット

Multiple Data Sources 機能には、ユーザーにとって以下のメリットがあります。

- **コスト削減**: 数百の OpenSearch クラスターや互換クラスターを持つユーザー (エンタープライズの顧客など) が、同じ数の Dashboards サーバーを作成・保守する必要がなくなります。
- **パフォーマンス**: OpenSearch Dashboards は OpenSearch に対してヘルスチェックを実行します。OpenSearch と Dashboards を同じノードで動かす共有ノード構成では、このヘルスチェックによる CPU とシステムメモリの使用率が 10% に達することがあり、OpenSearch クラスターの CPU、メモリ、ネットワークに負荷がかかります。Multiple Data Sources を使うと、稼働する Dashboards インスタンスの総数を減らせるうえ、ヘルスチェックの対象を Dashboards 専用のメタデータストレージだけにできます。
- **使いやすさ**: 機密データへのユーザーのアクセスを管理する管理者は、複数のクラスターにまたがってユーザーの認証情報を個別に管理する必要がなくなります。複数の OpenSearch Dashboards を設定、インストール、プロビジョニング、運用する必要もありません。ユーザーも、データの分析や結合、レポート作成のために複数の OpenSearch Dashboards アプリケーションを行き来する必要がなくなります。
- **柔軟性**: 互換性のある任意のデータソースを追加、接続、削除できます。

## Multiple Data Sources 実験的機能の使い方

Multiple Data Sources を使うと、Dashboards から互換性のある複数の OpenSearch エンドポイントのデータをクエリできます。

- OpenSearch ドメインやお客様自身が管理する OpenSearch クラスターなど、OpenSearch DSL に対応したデータソースを追加・削除できます。
- 異なるインデックスパターンの時系列データを比較する可視化を作成し、それらのデータを 1 つのダッシュボードにまとめられます。

![](/images/multiple-data-source/348b1ac2ea1e.png)

## Multiple Data Sources 機能の仕組み

**全体のアーキテクチャ図**

![](/images/multiple-data-source/4a1d9b347437.png)

![](/images/multiple-data-source/0e5c43ca29b7.png)

Multiple Data Sources 機能では、新しい saved object として `data-source` が追加されます。`data-source` は、エンドポイントや認証情報など、データソースへの接続情報を保持します。ユーザーは Dashboards の UI または API から、データソースを動的に追加できます。

Multiple Data Sources 機能を使うと、データソースに関連付けられたインデックスパターンは、以下のような参照フィールドを持ちます。

![](/images/multiple-data-source/3dc12e103b72.png)

現在サポートしているデータソースの属性を、以下の疑似コードに示します。

```
DataSourceAttributes extends SavedObjectAttributes {
    title,
    description,
    endpoint,
    auth: {
      type,
      credentials,
    }
}
```

Dashboards の他のコンポーネントがユーザーのデータソースクラスターとやり取りできるように、この機能では既存の `opensearch_service` をフォークして、データソースへの接続を作成する用途に転用しています。Dashboards はデータソースにアクセスする必要があるとき、データソース ID をキーにメタデータストレージからデータソースの情報を取得し、対応するデータソースのエンドポイントにリクエストを送ります。

`dataSource` クライアントの使用例を以下に示します。

```ts
client: OpenSearchClient = await context.dataSource.opensearch.getClient(dataSourceId);
//Support for legacy client
apiCaller: LegacyAPICaller = context.dataSource.opensearch.legacy.getClient(dataSourceId).callAPI;
```

最初の開発フェーズでは、いくつかの Dashboards プラグイン (data、index pattern management、discover、visualize など) をデータソース機能と統合しました。これにより、ユーザーはこれらのプラグインの機能を使う際にデータソースを指定できます。

**全体のシーケンス図**

![](/images/multiple-data-source/3d9c3191d977.png)

設計の詳細は [Dashboards リポジトリ](https://github.com/opensearch-project/OpenSearch-Dashboards/tree/main/docs/multi-datasource) に追加する予定です。

## 今後の予定

OpenSearch Project チームは、Multiple Data Sources 機能の改善を続けています。現在取り組んでいる改善の一部を以下に挙げます。

- Dashboards プラグインのサポート: 現在の Multiple Data Sources 機能は、インデックスパターンを使った可視化で利用できます。チームは他のプラグインへの対応と、他のプラグイン内でデータソースを扱えるようにする作業を進めています。
- OpenSearch クライアントで、AWS SigV4 や JWT など、より多くの認証方式をサポートします。
- Dashboards とデータソースの間のバージョン互換性を改善します。

## Multiple Data Sources 機能を使ってみる

この機能のセットアップと使い方の詳細は、OpenSearch の [ドキュメント](https://opensearch.org/docs/latest/dashboards/discover/multi-data-sources/) を参照してください。この機能は、ローカル環境または [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試せます。フィードバックは [OpenSearch フォーラム](https://forum.opensearch.org/t/feedback-experimental-feature-connect-to-external-data-sources/11144) にお寄せください。この実験的機能への貢献に興味がある方は、OpenSearch Dashboards の [リポジトリ](https://github.com/opensearch-project/OpenSearch-Dashboards) へのコントリビュートを検討してください。
