---
title: "[翻訳] OpenSearch と Metarank による Learning to Rank"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "metarank", "ltr", "search", "machinelearning"]
publication_name: "opensearch"
published: true
published_at: 2022-10-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/ltr-with-opensearch-and-metarank/

[Metarank](https://github.com/metarank/metarank) はオープンソースの二次ランカー (secondary ranker) です。検索結果を [LambdaMART](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/MSR-TR-2010-82.pdf) の Learning to Rank (LTR) モデルで並べ替えることで、より高度な検索結果を返せます。本記事では、ランキングに LTR を使うと何がよいのか、どのような場面で役立つのか、そして Metarank が OpenSearch の上で LTR をどう実装しているかを説明します。

## Lucene と OpenSearch におけるランキング

OpenSearch は [Apache Lucene](https://lucene.apache.org/) プロジェクトと近い関係にあり、検索結果の並べ方も従来型の手法を採っています。

- 検索 (retrieval) ステージでは、Lucene が各シャード内の転置インデックスから、クエリにマッチするすべてのドキュメントを集めて結果セットを作ります。
- シャードごとのスコアリング (scoring) ステージでは、[BM25](https://en.wikipedia.org/wiki/Okapi_BM25) のスコアリング関数で各ドキュメントにスコアを付け、その順に並べます。
- 収集 (collection) ステージでは、シャードごとのスコア付きドキュメントのリストをマージし、マッチした上位 N 件のドキュメントからなる最終的な結果を作ります。

BM25 はテキストの関連性を測る手法として強力なベースラインですが、考慮するのはクエリ中の語の出現頻度と、インデックス内のドキュメント集合に関する基本的な統計情報だけです。以下の図に、BM25 の式を構成する要素を直感的に理解しやすい形で示します。この図はエディンバラ大学の講義 [Text Technologies for Data Science (TTSDS) の第 17〜18 回](https://www.youtube.com/watch?v=XFIKE34HafY) から引用したものです。

![](/images/ltr-with-opensearch-and-metarank/e031e9146b27.png)

BM25 のスコアリング関数は通常、結果セット内のすべてのドキュメントに適用できます。そのため、結果セットが大きくても、この関数の計算が CPU のボトルネックになることはまずありません。

しかし、EC サイトのような一般的なユースケースでは、語の出現頻度やインデックスの統計情報だけが関連性を決めるわけではありません。たとえば、訪問者の行動から暗黙的に得られる情報や商品のメタデータを使えば関連性を改善できる可能性があります。ただし、そのためにはこうしたメタデータ由来の要素をスコアリング関数に組み込む必要があります。

OpenSearch では、`script_score` クエリを使って独自のスコアリング関数を定義できます。

```json
GET /_search
{
  "query": {
    "script_score": {
      "query": {
        "match": { "message": "socks" }
      },
      "script": {
        "source": "doc['click_count'].value * _score"
      }
    }
  }
}
```

上の例では、BM25 のスコアと、各ドキュメントが獲得したクリック数を保存したフィールド `click_count` の値を掛け合わせています。この方法では、次のことができます。

- 保存済みフィールドにある商品のメタデータ (商品の価格など) をランキングに使えます。
- モバイルとデスクトップの訪問者で別々の重みを使うなど、外部のランキング要素をスコアリング関数に取り込めます。

一方で、`script_score` を使う方法には重要な欠点がいくつかあります。

- スコアリング関数はマッチしたドキュメントごとに呼び出されるため、**関数の中で複雑な計算はできません**。
- 共通のスコアリング式は存在しないため、**スコアリング関数を自分で考え出す必要があります**。
- スコアリング式には通常いくつかの定数や重みが含まれるため、*パラメータに最適な値を選ぶ必要があります*。
- ランキング式で使う特徴量の値は、インデックスに保存するか、検索とは別の場所から提供する必要があります。前者では**頻繁にインデックス全体を再作成する必要があり**、後者では**検索とは別に独自の [Feature Store](https://www.featurestore.org/what-is-a-feature-store) を用意する必要があります**。

## 二次リランキング

ランキングには別のアプローチもあります。二次リランキング、あるいは多段リランキングと呼ばれる方法です。二次ランキングでは、検索と複数回のリランキングをそれぞれ独立したステップに分けます。

- 第 1 段のインデックスは、追加のランキングを一切行わずに結果をすべて取得します。
- 第 2 段では、BM25 のような高速なランカーが最初のスコアリングを行い、マッチしたドキュメントを関連性の高い上位 N 件に絞り込みます。この段では [再現率 (recall)](https://en.wikipedia.org/wiki/Precision_and_recall) を重視します。
- 最後に第 3 段では、処理の重いランカーが上位 N 件の候補だけを並べ替えて最終的なランキングを作ります。この段では [適合率 (precision)](https://en.wikipedia.org/wiki/Precision_and_recall) を重視します。

このアプローチは業界で広く使われています。amazon.com で多段ランキングがどのように実装されているかについては、[Berlin Buzzwords 2019: Michael Sokolov & Mike McCandless – E-Commerce search at scale on Apache Lucene](https://www.youtube.com/watch?v=EkkzSLstSAE&t=2191s) の講演がよくまとまっています。

![](/images/ltr-with-opensearch-and-metarank/ef0809d09812.png)

多段ランキングにもトレードオフがあります。

- **処理対象は上位 N 件の候補だけです**。第 1 段のランカーがあるドキュメントのスコアを低く見積もり、そのドキュメントが上位 N 件に入らなかった場合、最終的なランキングにも現れない可能性があります。
- これまで多段ランキングを実現するオープンソースのソリューションがなかったため、**多段システムを自前で構築せざるを得なかった**かもしれません。

ただし、最後のリランキングは検索アプリケーションの外で、しかも上位 N 件のドキュメントに対してだけ行います。そのため、[LambdaMART](https://softwaredoug.com/blog/2021/11/28/how-lammbamart-works.html) のような複雑な [LTR](https://en.wikipedia.org/wiki/Learning_to_rank) アルゴリズムを実装できます。

## Metarank

[Metarank](https://github.com/metarank/metarank) はオープンソースの二次リランカーで、次の特徴があります。

- 組み込みの特徴量エンジニアリングパイプラインの上に [LambdaMART](https://docs.metarank.ai/reference/overview/supported-ranking-models) を実装しています。[BPR](https://arxiv.org/ftp/arxiv/papers/1205/1205.2618.pdf) や [BERT4Rec](https://arxiv.org/abs/1904.06690) など、ほかのランキングモデルの実装もロードマップに入っています。
- レート、カウンター、時間窓、UA/Referer/GeoIP パーサーなどのランキング要素を定義する [YAML の DSL](https://docs.metarank.ai/reference/overview/feature-extractors) を備えています。

二次リランカーなので、候補をどのように検索するかには依存しません。Metarank は検索エンジンに組み込むのではなく、アプリケーション側に組み込みます。

Metarank は、過去のクリックスルーイベントをもとにランキングを予測します。これらのイベントを分析・集約して [暗黙的な判定 (implicit judgments)](https://softwaredoug.com/blog/2021/02/21/what-is-a-judgment-list.html) のセットを作り、それを機械学習 (ML) モデルの学習に使います。最後にリアルタイムの推論ステージで、モデルが過去の訪問者の行動に基づいて最適なランキングを予測します。

![](/images/ltr-with-opensearch-and-metarank/4da8303255c7.png)

### 過去のイベントを準備する

Metarank は過去のクリックスルーイベントを ML の学習データセットとして使い、次のような情報を参照します。

1. 訪問者や商品に固有の情報 (商品の価格、タグ、CRM の訪問者プロファイルなど) のうち、何が更新されたか。

```json
  {
    "event": "item",
    "id": "81f46c34-a4bb-469c-8708-f8127cd67d27",
    "item": "product1",
    "timestamp": "1599391467000",
    "fields": [
          {"name": "title", "value": "Nice jeans"},
          {"name": "price", "value": 25.0},
          {"name": "color", "value": ["blue", "black"]},
          {"name": "availability", "value": true}
    ]
  }
```

2. **インプレッション (Impression)**: 訪問者が商品一覧をいつ、どのように閲覧したか。たとえば、インプレッションを使って検索結果、コレクション、レコメンドウィジェットの関連性を測ります。

```json
  {
    "event": "ranking",
    "id": "81f46c34-a4bb-469c-8708-f8127cd67d27",
    "timestamp": "1599391467000",
    "user": "user1",
    "session": "session1",
    "fields": [
        {"name": "query", "value": "socks"}
    ],
    "items": [
          {"id": "item3", "relevancy":  2.0},
          {"id": "item1", "relevancy":  1.0},
          {"id": "item2", "relevancy":  0.5} 
    ]
  }
```

3. **インタラクション (Interaction)**: 訪問者が一覧の商品に対してどのような操作をしたか。たとえば、クリック、カートへの追加、マウスホバーなどです。

```json
  {
    "event": "interaction",
    "id": "0f4c0036-04fb-4409-b2c6-7163a59f6b7d",
    "impression": "81f46c34-a4bb-469c-8708-f8127cd67d27",
    "timestamp": "1599391467000",
    "user": "user1",
    "session": "session1",
    "type": "purchase",
    "item": "item1",
    "fields": [
          {"name": "count", "value": 1},
          {"name": "shipping", "value": "DHL"}
    ],
  }	
```

### イベントをランキング要素に変換する

Metarank は豊富な DSL を備えており、フィードバックイベントを実際の数値のランキング要素に変換できます。[商品メタデータの数値フィールドをそのまま使う](https://docs.metarank.ai/reference/overview/feature-extractors/scalar) といった単純なケースだけでなく、複雑な ML の特徴量も扱えます。

カーディナリティの低い文字列フィールドに対して、one-hot エンコーディングやラベルエンコーディングを行えます。

```yaml
- name: genre
  type: string
  scope: item
  source: item.genre
  values:
  - comedy
  - drama
  - action
```

`User-Agent` フィールドからモバイル、デスクトップ、タブレットのカテゴリを抽出し、one-hot エンコーディングすることもできます。

```yaml
- name: platform
  type: ua
  field: platform
  source: ranking.ua
```

特定の商品に対するインタラクションイベントを、スライディングウィンドウで数えることもできます。

```yaml
- name: item_click_count
  type: window_count
  interaction: click
  scope: item
  bucket_size: 24h         // make a counter for each 24h rolling window
  windows: [7, 14, 30, 60] // on each refresh, aggregate to 1-2-4-8 week counts
  refresh: 1h
```

商品ごとのレートを求めることもできます。

```yaml
- name: CTR
  type: rate
  top: click      // divide number of clicks
  bottom: impression // to number of examine events
  scope: item
  bucket: 24h     // aggregate over 24-hour buckets
  periods: [7, 14, 30, 60] // sum buckets for multiple time ranges
```

特徴量抽出器はほかにも多数あります。ほかの例は [Metarank のドキュメント](https://docs.metarank.ai/) を、より詳しい手順は [クイックスタートガイド](https://docs.metarank.ai/introduction/quickstart) を参照してください。

これらの特徴量抽出器はイベントを数値の特徴量に変換し、暗黙的な判定のセットを作ります。このセットを後で ML モデルの学習に使います。

![](/images/ltr-with-opensearch-and-metarank/33df8da89c95.png)

## リクエストを送信する

検索アプリケーションに OpenSearch と Metarank による LTR を組み込むには、現在の構成にいくつか追加が必要です。

- 訪問者の*フィードバックイベント*をまだ収集していない場合は、収集を始めます。自前で実装してもよいですし、[Snowplow Analytics](https://docs.metarank.ai/reference/integrations-overview/snowplow) のような既存のオープンソースのテレメトリコレクターを使うこともできます。
- Metarank は**状態ストアとして Redis を使います**。Redis ノードのサイズは通常、ML の特徴量の設定とユーザー数によって決まります。ユースケースに応じたおおよその見積もりには [Metarank の RAM 使用量ベンチマーク](https://blog.metarank.ai/metarank-ram-usage-benchmark-391c7018aaa) を参照してください。
- OpenSearch から上位 N 件の候補を含むレスポンスを受け取ったら、Metarank に追加のリクエストを送ってリランキングを行います。

![](/images/ltr-with-opensearch-and-metarank/b0de315706d6.png)

リランキングのリクエストの形式は、上で示したランキングイベントと同じです。

```json
{
  "event": "ranking",
  "id": "id1",
  "items": [
    {"id":"72998"},  {"id":"67197"},  {"id":"77561"},  {"id":"68358"},
    {"id":"72378"},  {"id":"85131"},  {"id":"94864"},  {"id":"68791"},
    {"id":"109487"}, {"id":"59315"},  {"id":"120466"}, {"id":"90405"},
    {"id":"117529"}, {"id":"130490"}, {"id":"92420"},  {"id":"122882"},
    {"id":"113345"}, {"id":"2571"},   {"id":"122900"}, {"id":"88744"},
    {"id":"95875"},  {"id":"60069"},  {"id":"2021"},   {"id":"135567"},
    {"id":"122902"}, {"id":"104243"}, {"id":"112852"}, {"id":"102880"},
    {"id":"96610"},  {"id":"741"},    {"id":"166528"}, {"id":"164179"},
    {"id":"71057"},  {"id":"3527"},   {"id":"6365"},   {"id":"6934"},
    {"id":"114935"}, {"id":"8810"},   {"id":"173291"}, {"id":"1580"},
    {"id":"1917"},   {"id":"135569"}, {"id":"106920"}, {"id":"1240"},
    {"id":"85056"},  {"id":"780"},    {"id":"1527"},   {"id":"5459"},
    {"id":"8644"},   {"id":"60684"},  {"id":"7254"},   {"id":"44191"},
    {"id":"97752"},  {"id":"2628"},   {"id":"541"},    {"id":"106002"},
    {"id":"2012"},   {"id":"79357"},  {"id":"6283"},   {"id":"113741"},
    {"id":"27660"},  {"id":"34048"},  {"id":"1882"},   {"id":"1748"},
    {"id":"34319"},  {"id":"1097"},   {"id":"115713"}, {"id":"2916"}
  ],
  "user": "alice",
  "session": "alice1",
  "timestamp": 1661345221008
}
```

Metarank は、リクエストされたものと同じ商品のセットを別の順序に並べて返します。

```json
{
 "items": [
  {"item": "1580",   "score": 3.345952033996582},
  {"item": "5459",   "score": 2.873959541320801},
  {"item": "8644",   "score": 2.500633478164673},
  {"item": "56174",  "score": 2.2979140281677246},
  {"item": "2571",   "score": 2.0133864879608154},
  {"item": "1270",   "score": 1.807900071144104},
  {"item": "109487", "score": 1.7143194675445557},
  {"item": "589",    "score": 1.706472396850586},
  {"item": "780",    "score": 1.7030035257339478},
  {"item": "1527",   "score": 1.6445566415786743},
  {"item": "60069",  "score": 1.6372750997543335},
  {"item": "1917",   "score": 1.6299139261245728}
 ]
}
```

## リランキングのレイテンシー

二次リランキングの主な欠点は、レイテンシーが増えることです。最初の検索リクエストに加えて、ランカーへのネットワーク呼び出しが 1 回増えます。Metarank も例外ではなく、レイテンシーは次の要素で決まります。

- **状態のエンコード形式**: Metarank は集約したユーザーと商品の状態を JSON 形式で Redis に保存できます。ただし JSON 形式は [独自のバイナリ形式](https://docs.metarank.ai/reference/overview/persistence#state-encoding-formats) と比べてメモリを多く使い、エンコードとデコードもはるかに遅くなります。
- **Metarank と Redis の間のネットワークレイテンシー**: Metarank は、リランキング対象の全商品の特徴量を 1 回の大きなバッチリクエストでまとめて取得します。ネットワーク呼び出しが何度も発生することはなく、オーバーヘッドは一定です。
- **リクエストのサイズ**: リランキングを依頼する商品が多いほど、読み込むデータも多くなります。
- **使用する特徴量の数**: 設定で定義する商品ごとの特徴量が多いほど、リクエスト処理中に読み込むデータも多くなります。

[RankLens データセット](https://github.com/metarank/ranklens) を使ってレイテンシーのベンチマークを作れば、リクエストのサイズに応じた典型的なリクエスト処理時間を測定できます。

![](/images/ltr-with-opensearch-and-metarank/22d3c9cb50a6.png)

したがって、導入を計画する際は、Metarank の分として 20〜30ms のレイテンシーを見込んでおいてください。

## OpenSearch Remote Ranker Plugin の RFC

OpenSearch Project のメンテナーは現在、より優れた柔軟なリランキングフレームワークを実現する新しいアプローチについて議論しています。議論の場は [[RFC] OpenSearch Remote Ranker Plugin (semantic)](https://github.com/opensearch-project/search-relevance/issues/4) です。

主な方針として、OpenSearch Project は次のことを行います。

- **共通のランキング API を定義し**、リランキングの処理を OpenSearch 内部で行います。アプリケーションから複数のバックエンドにクエリを送る必要はなくなります。
- *この共通 API を複数のランカーに実装します*。ランカーは稼働中に差し替えられ、差し替えの際にアプリケーションのコードを変更する必要はありません。

元の RFC から引用します。

> OpenSearch Semantic Ranker は、検索時にセマンティック検索の機能を持つ外部サービスを呼び出して検索結果をリランキングし、精度と関連性を高めるプラグインです。このプラグインにより、OpenSearch のユーザーは自分で選んだサービスに手軽に接続し、アプリケーションの検索結果を改善できるようになります。

このプラグインは OpenSearch のクエリの流れを変更し、次の処理を行います。

1. OpenSearch インデックスの各シャードから、**BM25 でスコア付けした上位 N 件のドキュメントを取得します**。
2. **ドキュメントの結果を前処理し**、外部の「リランキング」サービスに送れる形に整えます。
3. セマンティック検索モデルを使って結果をリランキングする**外部サービスを呼び出します**。
4. **シャードごとの結果を集めて**、最終的な上位 N 件のランキングを作ります。

![](/images/ltr-with-opensearch-and-metarank/9a401c557bf0.png)

Metarank の開発者はすでにこの提案について OpenSearch チームと協力しており、**Remote Ranker Plugin API** がリリースされたらサポートする予定です。
