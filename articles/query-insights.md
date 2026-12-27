---
title: "[翻訳] OpenSearch Query Insights で検索クエリの実行状況を詳しく把握する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "performance", "observability"]
publication_name: "opensearch"
published: true
published_at: 2024-10-31
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/query-insights/

検索・分析の分野では、性能がすべてを左右します。エンジニアは、検索クエリが速いだけでなく、リソースを無駄なく使っていることも確かめる必要があります。しかし、検索処理の内部で何が起きているかを把握するのは簡単ではありません。そこで役立つのが、OpenSearch の新機能 Query Insights です。Query Insights を使うと、検索クエリの性能を詳しく把握できます。ボトルネックを特定して性能を改善し、最終的にはユーザーにより良い体験を提供できます。

## Query Insights とは

Query Insights は、検索クエリの実行状況を詳しく把握するための OpenSearch のフレームワークです。クエリごとの性能データを収集・分析し、リソースを最も多く消費しているクエリの特定、クエリのレイテンシーの把握、クエリ本文 (source) の追跡を行うための機能を提供します。トラブルシューティングや性能改善、検索環境の安定運用に大いに役立ちます。

## Query Insights が重要な理由

応答が速く効率のよい検索基盤を維持するには、検索クエリの性能を把握することが欠かせません。Query Insights を使えば、CPU やメモリを最も多く消費しているクエリや、レイテンシーの高いクエリをすぐに特定できます。そのため、最も改善が必要な箇所に絞って最適化に取り組めます。Query Insights を使うと、次のことができます。

- 性能のボトルネックを特定する: リソースの使用量が多いクエリや実行効率の悪いクエリなど、システムを遅くしているクエリを簡単に見つけられます。
- リソースの割り当てを最適化する: リソースがどのように使われているかを把握できるので、シャードの再配置やスケーリングについて根拠を持って判断できます。
- トラブルシューティングを効率化する: 詳細なメタデータとクエリの実行ステージの情報をもとに、特定のノードやタスクまで掘り下げて、性能問題の根本原因を突き止められます。

## Query Insights の主な機能

- Top N クエリ: 最も要望の多かった機能の 1 つが、レイテンシー、CPU 使用量、メモリ消費量の上位のクエリを特定する機能です。システムの性能への影響が最も大きいクエリに絞って最適化できます。
- 詳細なクエリメタデータ: 各クエリのレコードには、タイムスタンプ、クエリ本文 (source)、対象のインデックス、ノード ID、タスク単位のリソース使用量といった必要な情報が含まれます。これらのデータは、各クエリがどのような状況で実行されたかを理解し、最適化について根拠を持って判断するために欠かせません。
- クエリエクスポーター: Query Insights フレームワークには、クエリの性能データをローカルのインデックスやデータレイクに保存するエクスポーターがあります。この履歴データは、CPU 使用率の急上昇やノードの離脱など、過去に起きた性能問題を調査するときに大いに役立ちます。
- ダッシュボード連携 (今後提供予定): Query Insights ダッシュボードを今後提供する予定です。このダッシュボードでは、上位のクエリとその性能メトリクスを可視化します。クエリの性能を継続的に監視・分析するのがさらに簡単になります。

## アーキテクチャ

Query Insights のアーキテクチャは、新しい Query Insights プラグイン、追加された OpenSearch のコンポーネント、メトリクスを収集するために連携させた既存コンポーネントで構成されます。これらを組み合わせて、詳しい分析結果と推奨事項を提供します。大まかに言うと、Query Insights フレームワークは次のコンポーネントで構成されます。

- コレクター: 検索クエリの実行のさまざまな段階で、性能に関するデータを収集します。
- プロセッサー: Query Insights プラグインに組み込まれており、コレクターが収集したデータに対して軽量な集計と処理を行います。
- ユーザー向けの機能: API、ダッシュボード、メトリクス、エクスポーターなど、ユーザーが操作する各種の窓口を通じて、分析結果と推奨事項をユーザーに提示します。

以下のアーキテクチャ図に、これらのコンポーネント間のやり取りを示します。

![](/images/query-insights/e41e5ac490c7.png)

## 使用例

Query Insights の有用さをわかりやすく示すために、実践的なユースケースをいくつか取り上げ、検索の最適化作業をどのように効率化できるかを見ていきます。

### 例 1: リソースを多く消費するクエリを特定する (CPU 使用量の Top N クエリ)

シナリオ: OpenSearch クラスターの CPU 使用率が高くなっていることに気づきました。原因を調べるために、30 分間のウィンドウで CPU 使用量の上位 N 件のクエリを追跡します。

手順は以下のとおりです。

1. CPU 使用量による Top N クエリの監視を有効にします。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.cpu.enabled" : true
  }
}
```

2. 監視ウィンドウのサイズを 30 分に設定します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.cpu.window_size" : "30m"
  }
}
```

3. 上位 10 件のクエリを追跡するために、N を 10 に設定します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.cpu.top_n_size" : 10
  }
}
```

4. CPU 使用量の Top N クエリを取得します。

```json
GET /_insights/top_queries?type=cpu
```

レスポンスには、直近 30 分間で CPU リソースを最も多く使用した 10 件のクエリが返されます。これをもとに、どのクエリを最適化すべきかを判断できます。

### 例 2: 遅い検索クエリを診断する (レイテンシーの Top N クエリ)

シナリオ: ユーザーから検索クエリが遅いという報告があり、直近 1 時間に実行されたクエリのうち最も時間のかかったものを見つける必要があります。

手順は以下のとおりです。

1. レイテンシーによる Top N クエリの監視を有効にします。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.latency.enabled" : true
  }
}
```

2. 監視ウィンドウのサイズを 1 時間に設定します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.latency.window_size" : "60m"
  }
}
```

3. レイテンシーの上位 5 件のクエリを追跡するように N を設定します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.latency.top_n_size" : 5
  }
}
```

4. レイテンシーの Top N クエリを取得します。

```json
GET /_insights/top_queries?type=latency
```

レスポンスには、直近 1 時間に実行されたクエリのうち最も遅かった 5 件の一覧が返されます。この一覧をもとに、さらに詳しく調査できます。

### 例 3: 類似したクエリをグループ化して分析しやすくする (類似度による Top N クエリ)

シナリオ: 1 つのクエリが少しずつ条件を変えて何度も実行されていて、Top N クエリの一覧がそのクエリで埋まり、リソースを多く消費する他のクエリが一覧に出てきません。そこで、クエリの構造をもとに類似したクエリをグループ化します。

手順は以下のとおりです。

1. CPU 使用量またはレイテンシーによる Top N クエリの監視を有効にします。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.cpu.enabled" : true
  }
}
```

2. 類似度によるクエリのグループ化を有効にします。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.group_by" : "similarity"
  }
}
```

3. 必要に応じて、監視するクエリグループの数を制限します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.max_groups_excluding_topn" : 100
  }
}
```

4. Top N クエリグループを取得します。

```json
GET /_insights/top_queries
```

類似したクエリをグループ化すると、結果に含まれるクエリの種類が増えるので、リソースを多く消費する他のクエリも見つけやすくなります。

### 例 4: オフライン分析のために Query Insights のデータをエクスポートする

シナリオ: オフラインで分析するために、Top N クエリのデータをローカルのインデックスにエクスポートします。

手順は以下のとおりです。

1. Top N クエリの監視を有効にします (この例ではレイテンシー)。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.latency.enabled" : true
  }
}
```

2. ローカルインデックスへのエクスポーターを設定します。

```json
PUT _cluster/settings
{
  "persistent" : {
    "search.insights.top_queries.latency.exporter.type" : "local_index",
    "search.insights.top_queries.latency.exporter.config.index" : "top_queries-YYYY.MM.dd"
  }
}
```

このリクエストを実行すると、Top N クエリのデータが日ごとにローカルのインデックスに保存されます。これにより、長期間の履歴データを使った分析ができます。

## Query Insights を使うメリット

小規模なクラスターを運用している場合でも、大規模な検索基盤を管理している場合でも、Query Insights は最適な性能を維持するのに役立ちます。Query Insights が提供する詳しい情報を活用すると、次のことができます。

- 性能を先回りして管理する: クエリの実行状況をリアルタイムで把握できるので、ユーザーに影響が出る前に潜在的な性能問題を特定して対処できます。
- データに基づいて判断する: Query Insights が提供する詳細なメトリクスを、スケーリング、リソースの割り当て、性能チューニングの判断材料にできます。
- ユーザー体験を改善する: 検索クエリの性能を最適化することで、ユーザーは常に速く、適切な検索結果を得られます。

## まとめ

Query Insights は、OpenSearch 環境の性能と信頼性の維持を担当するすべての人にとって有用なツールです。Query Insights を使うと、検索クエリがどのように実行されているかをより深く理解し、最適化のための対策を講じることができます。特定の問題をトラブルシューティングする場合にも、システム全体の効率を改善したい場合にも、Query Insights は必要な機能を提供します。今後提供予定のダッシュボード機能にもご注目ください。この機能により、検索クエリをリアルタイムで監視・分析しやすくなります。

Query Insights の詳細については、[ドキュメント](https://opensearch.org/docs/latest/observing-your-data/query-insights/index/)を参照してください。
