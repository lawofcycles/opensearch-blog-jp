---
title: "[翻訳] OpenSearch の自動更新に対応した新しい IP2Geo プロセッサー"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "geospatial", "ingestpipeline"]
publication_name: "opensearch"
published: true
published_at: 2023-10-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/new-ip2geo-processor-with-automatic-update/

複数の地域にまたがってサービスを運用していると、地域ごとの負荷の傾向を把握したくなる場面がよくあります。異常やサイバー攻撃の分析にも、アクセス元の地域情報が役立ちます。OpenSearch 2.10 から、IP2Geo プロセッサーを使うとアクセス元を都市単位まで絞り込めるようになりました。さらに IP2Geo プロセッサーは IP アドレスと地理情報の対応データ (以下、IP-to-Geo マッピングデータ) をバックグラウンドで定期的に更新するので、IP アドレスを常に最新の位置情報に変換できます。

## IP2Geo プロセッサーの概要

![](/images/new-ip2geo-processor-with-automatic-update/a57b366f98c8.jpg)

IP2Geo プロセッサーを設定して有効にするには、データソースという別のリソースも用意する必要があります。データソースは IP-to-Geo マッピングデータを表すリソースで、マッピングデータのダウンロード元のエンドポイントと、データベースの更新間隔を持ちます。ダウンロードしたデータはシステムインデックスに保存されます。データソースを作成したら、そのデータソースを指定して IP2Geo プロセッサーを作成できます。IP2Geo プロセッサーは内部で IP アドレスに対応する位置情報を検索し、元のドキュメントに追加します。この検索があるため、すべての ingest ノードをデータノードにしておくことが重要です。そうすればすべての ingest ノードに IP-to-Geo マッピングデータが置かれ、検索をローカルで実行できるので、取り込みのレイテンシーを抑えられます。

## 受信したリクエストに国名を追加する方法

始める前に、OpenSearch クラスターに job-scheduler プラグインと geospatial プラグインがインストールされていることを確認してください。

ここからは、データソースと IP2Geo プロセッサーの作成方法を見ていきます。OpenSearch は以下の 3 つの公開エンドポイントを提供しています。

- https://geoip.maps.opensearch.org/v1/geolite2-country/manifest.json
- https://geoip.maps.opensearch.org/v1/geolite2-city/manifest.json
- https://geoip.maps.opensearch.org/v1/geolite2-asn/manifest.json

元のデータは MaxMind が提供しており、MaxMind による更新は多くても週 2 回です。エンドポイントごとに提供するデータベースの種類が異なります。各データベースから取得できるデータの種類は https://dev.maxmind.com/geoip/docs/databases で確認できます。ここでは、IP アドレスが属する国名を取得できるように、country エンドポイントを使ってデータソースを作成します。

```
PUT /_plugins/geospatial/ip2geo/datasource/county-datasource
{
  "endpoint": "https://geoip.maps.opensearch.org/v1/geolite2-country/manifest.json",
  "update_interval_in_days": 3
}
```

:::message
訳注: 原文ではこのリクエストのデータソース名が `county-datasource` になっていますが、以降の手順では `country-datasource` を参照しています。手順どおりに試す場合は、ここでも `country-datasource` を指定してください。
:::

データソースは作成直後にはまだ使えません。外部のエンドポイントから IP-to-Geo マッピングデータをダウンロードし、システムインデックスに保存するまで時間がかかるためです。データソースの現在の状態は、データソース取得 API で確認できます。

```
GET /_plugins/geospatial/ip2geo/datasource/country-datasource
```

```json
{
    "datasources": [
        {
            "name": "country-datasource",
            "state": "CREATING",
            "endpoint": "https://geoip.maps.opensearch.org/v1/geolite2-country/manifest.json",
            "update_interval_in_days": 3,
            "next_update_at_in_epoch_millis": 1694276644994,
            "database": {
            },
            "update_stats": {
            }
        }
    ]
}
```

データソースの作成が完了すると、状態が `AVAILABLE` に変わり、ドキュメントに追加できるフィールドの一覧が表示されます。

```json
{
    "datasources": [
        {
            "name": "country-datasource",
            "state": "AVAILABLE",
            "endpoint": "https://geoip.maps.opensearch.org/v1/geolite2-country/manifest.json",
            "update_interval_in_days": 3,
            "next_update_at_in_epoch_millis": 1694276644994,
            "database": {
                "provider": "maxmind",
                "sha256_hash": "maqhCkz/+pRH6D14Ux6uVDYaul7k1TDnKm3ppulgToY=",
                "updated_at_in_epoch_millis": 1693944024000,
                "valid_for_in_days": 30,
                "fields": [
                    "continent_name",
                    "country_name",
                    "country_iso_code"
                ]
            },
            "update_stats": {
                "last_succeeded_at_in_epoch_millis": 1694017472128,
                "last_processing_time_in_millis": 27060
            }
        }
    ]
}
```

次に、IP2Geo プロセッサーを作成します。

```
PUT /_ingest/pipeline/my-processor
{
    "description":"convert ip to country",
    "processors":[
        {
            "ip2geo":{
                "datasource": "country-datasource",
                "field":"ip",
                "properties":["country_name"]
            }
        }
    ]
}
```

プロセッサーを作成したら、期待どおりに動作するかを確認できます。

```
GET /_ingest/pipeline/my-processor/_simulate
{
    "docs":[
        {
            "_source":{
                "ip":"2001:2000::"
            }
        }
    ]
}
```

結果から、IP アドレス「2001:2000::」が現時点ではスウェーデンに属していることがわかります。

```json
{
    "docs": [
        {
            "doc": {
                "_index": "_index",
                "_id": "_id",
                "_source": {
                    "ip2geo": {
                        "country_name": "Sweden"
                    },
                    "ip": "2001:2000::"
                },
                "_ingest": {
                    "timestamp": "2023-09-06T16:28:49.59204Z"
                }
            }
        }
    ]
}
```

あとは他のプロセッサーと同じように、このプロセッサーを使って取り込み時にドキュメントへ国名を追加できます。

```
PUT /my-index/_doc/1?pipeline=my-processor
{
    "ip":"2001:2000::"
}
```

## まとめ

OpenSearch 2.10 では、IP2Geo プロセッサーを作成して IP アドレスを位置情報に変換できます。本記事で紹介したのは IP2Geo プロセッサーの使い方の一例です。追加した位置情報と OpenSearch のマルチレイヤーマップの仕組みを組み合わせれば、分析結果をわかりやすい可視化で示せます。地理情報は異常検知アルゴリズムの追加データとしても使えます。IP2Geo プロセッサーの活用事例があれば、ぜひ教えてください。GitHub の blog post Issue テンプレートを使って、ブログ記事の提案を送ってください。

IP2Geo プロセッサーの詳細は、IP2Geo プロセッサーのドキュメントと、対応する [RFC](https://github.com/opensearch-project/OpenSearch/issues/5856) を参照してください。問題を見つけた場合や質問がある場合は、[GitHub](https://github.com/opensearch-project/geospatial/issues/new/choose) で Issue を作成するか、コミュニティ[フォーラム](https://forum.opensearch.org/)で質問してください。
