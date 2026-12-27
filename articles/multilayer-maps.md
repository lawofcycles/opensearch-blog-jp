---
title: "[翻訳] OpenSearch のマルチレイヤーマップ入門"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "maps", "geospatial"]
publication_name: "opensearch"
published: true
published_at: 2023-03-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/multilayer-maps/

[OpenSearch 2.5](https://opensearch.org/docs/2.5/dashboards/maps-plugin/) で、地理データを可視化するためのマルチレイヤーマップが追加されました。地図に複数のレイヤーを重ねると、異なるデータソースのデータをズームレベルごとに切り替えて表示できます。たとえば不動産アプリケーションを作っているとします。郡単位の販売中の住宅数を持つインデックス、市単位の販売中の住宅数を持つインデックス、個々の住宅の詳細情報を持つインデックスの 3 つがあるとしましょう。最初は郡の境界とそのデータを地図に表示し、ユーザーがズームインしたら市の境界とデータを表示します。さらにズームインしたら、価格や寝室数などの情報とともに個々の住宅を表示します。新しいマルチレイヤーマップでは、異なるデータソースからデータレイヤーをいくつも作成して、このような地図を構築できます。

マルチレイヤーマップでは以下のことができます。

- 複数のレイヤーを追加してデータを可視化する
- 異なるデータソースから得た地理データを表示・分析する
- ズームレベルごとに異なるデータを表示する
- ツールチップで追加の情報を表示する
- リアルタイムのデータセットを継続的に再読み込みして表示する

さらに [OpenSearch 2.6](https://opensearch.org/docs/latest/dashboards/visualize/maps/) では、OpenSearch Dashboards のダッシュボードパネルにマルチレイヤーマップを追加できるようになりました。他の可視化と並べて地理空間データを分析しやすくなります。

## はじめに

まずは [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で新しいマップを試してみてください。Playground は現在バージョン 2.6 で、最新の機能をすべて利用できます。

あらかじめ用意されたサンプルマップを見るには、以下の手順で行います。

1. 上部のメニューから **OpenSearch Plugins** > **Maps** に移動します。
2. **[Flights] Flights Status on Maps Destination Location** を選択します。

**Sample flight data** データセットを元にした、以下のサンプルマップが表示されます。

![](/images/multilayer-maps/2c6a552a5f05.png)

マップの構成要素を確認しておきましょう。

- **search** バー (1) では、表示するデータを検索・フィルタリングできます。
- **time filter** (2) では、表示するデータの期間を指定できます。
- **Layers** パネル (3) には、このマップに設定されたレイヤーが表示されます。サンプルマップは、**Default map** という名前の *ベースマップ* (4) と、**Cancelled Flights**、**Delayed Flights**、**Flights On Time** という 3 つの *ドキュメントレイヤー* (5) で構成されています。

## ベースマップ

*ベースマップ* (前の画像の **Default map**) は、データを描く下地になる地図です。この例では、OpenSearch が提供するデフォルトの地図をベースマップにしています (地図右下のクレジット表記を参照してください)。OpenSearch のベースマップはベクタータイル形式の地図なので、ラスタータイル形式の地図より読み込みが速く、ズームも滑らかです。ズームレベルは 0〜22 に対応しています。

カスタムマップレイヤーを追加すれば、ベースマップを複数追加したり、ベースマップを自前の地図やサードパーティの地図に変更したりできます。カスタムのベースマップを追加するには、**Layers** パネルで **Add layer** を選択し、**Custom map** を選択します。カスタムマップの詳しい設定手順は [Adding a custom map](https://opensearch.org/docs/latest/dashboards/visualize/maps/#adding-a-custom-map) を参照してください。

## データレイヤーを重ねる

前の画像のマップには、**Cancelled Flights**、**Delayed Flights**、**Flights on Time** の 3 つのレイヤーが追加されています。3 つともドキュメントレイヤーです。各レイヤーの内容を確認するには、マップ右上の **Layers** パネルでレイヤー名を選択します。

たとえば **Cancelled Flights** レイヤーを選択すると、以下の画像のようにレイヤーの設定が表示されます。

![](/images/multilayer-maps/24f1b7c43860.gif)

設定パネルでは、以下のタブを確認できます。

1. **Data** タブには、レイヤーのデータ設定が表示されます。たとえば以下のような設定です。
   - レイヤーのデータソースは `opensearch_dashboards_sample_data_flights` です。
   - レイヤーに含めるドキュメント数の上限は 1,000 件です。
   - レイヤーには `DestLocation` フィールドが表示され、以下のフィルターが適用されています。

   ```json
   {
     "query": {
       "match_phrase": {
         "Cancelled": true
       }
     }
   }
   ```

   別のフィルターを適用するには、**Add filter** を選択し、UI でフィルターを編集するか、**Edit as Query DSL** を選択します。

2. **Style** タブには、レイヤーを地図上にどう表示するかが設定されています。たとえば以下のような設定です。
   - レイヤーのデータポイントは赤で表示されます。
3. **Settings** タブには、その他の設定があります。たとえば以下のような設定です。
   - レイヤーはズームレベル 4〜22 で表示されます。
   - レイヤーの不透明度は 70% です。

## 消えた点の正体

ここで「欠航便を表す赤い点はどこにあるのか」と疑問に思ったかもしれません。

実際、サンプルマップの点はすべて緑色です。欠航便は 1 つもないのでしょうか。実は、もっと近づいて見ないと見えないのです。

**Cancelled Flights** レイヤーはズームレベル 4〜22 でしか表示されないので、欠航便のデータポイントを見るには、以下の画像のようにズームインする必要があります。

![](/images/multilayer-maps/3a6a0737cecb.png)

もう 1 つ、「ドキュメントレイヤーは 3 つしかないのに、地図上の点が 3 色より多いのはなぜか」という疑問もあるかもしれません。

この理由は、レイヤーの不透明度と重なり順にあります。

3 つのドキュメントレイヤーを順に選択して色を確認すると、各レイヤーの色は以下のとおりです。

- **Cancelled Flights**: 赤
- **Delayed Flights**: オレンジ
- **Flights On Time**: 緑

ただし、すべてのレイヤーの不透明度が 70% に設定されているので、データポイント同士が重なると、これらの色が混ざって見えます。

さらに、レイヤー名の横にあるハンドル (2 本の横線) をドラッグしてレイヤーの順序を入れ替えてみてください。以下の画像のように、データポイントの色が変わります。

![](/images/multilayer-maps/f1c4a4b0a047.gif)

**Cancelled Flights** レイヤーだけを表示するには、**Layers** パネルで、**Delayed Flights** と **Flights On Time** のレイヤー名の横にある斜線付きの目のアイコンを選択して、この 2 つのレイヤーを非表示にします。すると、以下の画像のように **Cancelled Flights** レイヤーの赤い点だけが表示されます。

![](/images/multilayer-maps/a62e862fc851.png)

## ツールチップで情報を補う

赤いデータポイントだけでは、データセットについて多くの情報は得られません。こういうときはツールチップが役に立ちます。**Cancelled Flights** レイヤーにはツールチップが設定されているので、都市にマウスカーソルを合わせると、最初の欠航便の情報が表示されます。たとえばワシントン D.C. にカーソルを合わせると、4 便が欠航したことがわかります。すべての欠航便の情報を見るには、ツールチップを選択し、ツールチップ内の矢印でページを切り替えます。

ツールチップに表示するフィールドを追加・削除・変更するには、**Cancelled Flights** ペインで **Data** タブを選択します。そのうえで、以下の画像のように **Tooltip fields** でツールチップのフィールドを追加または削除します。

![](/images/multilayer-maps/8e77d5ca96a6.png)

1 つの都市に複数のレイヤーのデータが重なっている場合、ツールチップにはすべてのレイヤーの情報が表示されます。**Delayed Flights** と **Flights On Time** レイヤーを再び表示し、もう一度ワシントン D.C. にカーソルを合わせてツールチップを選択すると、今度は 13 便が含まれています。ツールチップ内のドロップダウンリストで、見たいレイヤーを選択できます。ツールチップに表示されるフィールドはレイヤーごとに異なる場合があります。たとえば `FlightTimeMin` フィールドを表示するのは **Flights On Time** レイヤーだけです。すべてのレイヤーを表示するには、以下の画像のように **All layers** を選択します。

![](/images/multilayer-maps/770757789cec.gif)

## マップをダッシュボードに追加する

OpenSearch Dashboards 2.6 では、マップを作成するだけでなく、ダッシュボードに追加することもできます。ただし注意点として、操作は新規または既存のダッシュボードから始める必要があります。

サンプルマップをダッシュボードに追加するには、以下の手順で行います。操作の流れを以下の画像に示します。

![](/images/multilayer-maps/f838c8ca54f0.gif)

1. 上部のメニューから **OpenSearch Dashboards** > **Dashboard** に移動します。
2. **[Flights] Global Flight Dashboard** を選択します。
3. 右上の **Edit** を選択します。
4. 上部のメニューから **Add** を選択します。
5. **Types** ドロップダウンリストで **Maps** を選択します。
6. **[Flights] Flights Status on Maps Destination Location** を選択します。

**Add panels** パネルを閉じると、以下の画像のようにダッシュボードの下部にサンプルマップが表示されます。

![](/images/multilayer-maps/008e7e6600bf.png)

## 今後の予定

OpenSearch Playground で新しいマップを試したら、[OpenSearch 2.6 をダウンロード](https://opensearch.org/downloads.html)して、手元のデータセットでマップを作成してみてください。マップの機能の詳細は、OpenSearch ドキュメントの [Using maps](https://opensearch.org/docs/latest/dashboards/visualize/maps) を参照してください。

次の OpenSearch のリリースでは、地図上に境界を描く機能と、geopoint や geoshape のデータを集約する新しい種類のレイヤー (*クラスターレイヤー*) を追加する予定です。次のリリースで予定している機能の一覧は [OpenSearch Project Roadmap](https://github.com/orgs/opensearch-project/projects/206?card_filter_query=is%3Aopen+label%3Ageospatial) を参照してください。フィードバックや提案があれば、[OpenSearch community forum](https://forum.opensearch.org/) でお聞かせください。コントリビュートの方法は、[dashboards-maps リポジトリ](https://github.com/opensearch-project/dashboards-maps)と [geospatial リポジトリ](https://github.com/opensearch-project/geospatial)を参照してください。
