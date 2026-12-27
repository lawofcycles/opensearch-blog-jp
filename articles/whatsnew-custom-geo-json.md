---
title: "[翻訳] 新機能: カスタム GeoJSON"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "geojson", "geospatial", "dashboards"]
publication_name: "opensearch"
published: true
published_at: 2022-09-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/whatsnew-custom-geo-json/

[OpenSearch 2.2](https://opensearch.org/blog/releases/2022/08/opensearch-2-2-is-now-available/) で、OpenSearch Dashboards のリージョンマップ可視化にカスタム GeoJSON のサポートを追加しました。カスタム GeoJSON を使うと、ユーザーは自分で用意した GeoJSON ファイルを地図として表示できます。この機能は、以前のリリースで追加された GeoShape の機能をベースにしています。本記事では以下の内容を紹介します。

- [RFC 7946](https://www.rfc-editor.org/rfc/rfc7946) で定義されている GeoJSON 形式の概要
- カスタム GeoJSON リージョンマップの作成方法の概要

[OpenSearch 2.2 のリリース](https://opensearch.org/blog/releases/2022/08/opensearch-2-2-is-now-available/)までは、OpenSearch Dashboards のリージョンマップで可視化に使えるベクターマップは限られた種類だけでした。このリリースからは [カスタム GeoJSON リージョンマップ](https://github.com/opensearch-project/geospatial/issues/122)を作成し、独自のリージョンマップをアップロードして OpenSearch Dashboards で可視化できます。これにより、各地域の政府が主張する境界線に沿った地図を使えるので、現地の規制に準拠できます。係争中の境界線を含む地図は、通常その地域の外では入手できません。

## GeoJSON 標準の概要

GeoJSON 形式は、データ構造をさまざまな幾何形状として表現します。たとえば、複数の座標からなるポリゴンや、経度と緯度の座標からなる単一のポイントがあります。ラインストリングやポリゴンなどの形状は、複数の座標からなる地図上の領域を表します。以下の例は、バレンツ海にある 1 地点の座標を表しています。

```json
{
  "type": "Feature",
  "geometry": {
    "type": "Point",
    "coordinates": [74, 40.71]
  },
  "properties": {
    "name": "Barents sea location"
  }
}
```

OpenSearch では、GeoJSON 標準で定義されている地理形状 `point`、`linestring`、`polygon`、`multipoint`、`multilinestring`、`multipolygon` を使えます。使いたい地理形状は、OpenSearch がその形状向けに提供している地理空間フィールド型で指定します。OpenSearch がサポートする地理空間形状のフィールド型の詳細は、OpenSearch ドキュメントの [Geoshape field type](https://opensearch.org/docs/latest/opensearch/supported-field-types/geo-shape/) を参照してください。

GeoJSON 形式の詳細は [geojson.org](https://geojson.org/) を参照してください。このサイトでは GeoJSON 形式の仕様である [RFC 7946](https://www.rfc-editor.org/rfc/rfc7946) の情報も提供しています。

### GeoJSON によるカスタムベクターマップが必要になる場面

標準の GeoJSON ファイルには含まれていない特定の地域の座標を、ポリゴン形状で定義したい場合があります。たとえば、米国の郡や ZIP コード単位の地域を GeoJSON ファイルで定義し、独自のカスタムベクターマップを作成できます。

## GeoJSON でカスタムベクターマップを作成する方法

リージョンマップ可視化用のカスタム GeoJSON ファイルを作成する手順は、以下の 4 つのタスクで構成されます。各タスクの詳細は、OpenSearch ドキュメントの [Region map visualizations](https://opensearch.org/docs/latest/dashboards/geojson-regionmaps/) を参照してください。

**前提条件:** カスタム GeoJSON ファイルを使うには、OpenSearch Dashboards のフロントエンドプラグイン [dashboards-maps](https://github.com/opensearch-project/dashboards-maps) と、OpenSearch のバックエンドプラグイン [geospatial](https://github.com/opensearch-project/geospatial) の 2 つをインストールする必要があります。

GeoJSON でカスタムベクターマップを作成する手順は以下の 4 ステップです。

1. 新しい地域の地理空間データ (座標や ISO コード (例: "iso2": "US") など) を含む GeoJSON ファイルを用意します。GeoJSON ファイルの例は、OpenSearch ドキュメントの [Example GeoJSON](https://opensearch.org/docs/latest/dashboards/geojson-regionmaps/#example-geojson-file) を参照してください。
2. 地図にしたい地域の地理空間データを含む JSON ファイルを OpenSearch Dashboards にアップロードします。
3. Dashboards の可視化のレイヤー設定で **Custom vector map** を選択します。
4. OpenSearch Dashboards でカスタムリージョンマップを表示します。以下の画像は、ロサンゼルス郡のリージョンマップでポリゴン座標の形状を表示した例です。

![](/images/whatsnew-custom-geo-json/ef0c0411e6f5.jpg)
*スクリーンショット*

## まとめ

[OpenSearch 2.2](https://opensearch.org/blog/releases/2022/08/opensearch-2-2-is-now-available/) では、GeoJSON 形式で独自の地図を作成し、OpenSearch Dashboards にアップロードできます。チームやコミュニティへの提案があれば、ぜひお寄せください。GitHub の [blog post:Issue](https://github.com/opensearch-project/project-website/issues/new?assignees=&labels=new+blog%2C+enhancement&template=blog_post.md&title=) テンプレートからブログ記事の提案を送ることもできます。

OpenSearch Dashboards で GeoJSON を使ったカスタムリージョンマップ可視化の詳細は、OpenSearch ドキュメントの [Region map visualizations](https://opensearch.org/docs/latest/dashboards/geojson-regionmaps/) を参照してください。この機能で問題が発生した場合は、GitHub の [issue](https://github.com/opensearch-project/OpenSearch/issues) で報告してください。
