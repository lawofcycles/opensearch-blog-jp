---
title: "[翻訳] Data Prepper 1.2.1 のパフォーマンステスト"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "logstash", "performance"]
publication_name: "opensearch"
published: true
published_at: 2022-02-01
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-prepper-1-2-1-performance-testing/

[Data Prepper 1.2](https://www.opensearch.org/blog/technical-post/2021/12/Introducing-Data-Prepper-1.2.0-with-Log-Pipelines/) でログパイプラインをリリースしたのに続き、Data Prepper チームは Data Prepper のパフォーマンステストスイートの結果を公開します。このテストスイートの目的は、広く使われているログ取り込みアプリケーションとの互換性を保ちながら、実際の利用場面を想定した一連のシナリオを任意の環境で再現できるツールを作ることです。以下で取り上げるパフォーマンステストの結果はすべて、テスト環境と設定を揃えています。例外は、同じオプションがすべてのアプリケーションで提供されていない場合だけです。詳しくは「テストの制約」の節を参照してください。

## 要点: Data Prepper 1.2.1 と Logstash 7.13.2 の比較結果

- Data Prepper 1.2.1 は、Logstash 7.13.2 と比べて持続スループットが 88% 高い結果になりました
- Data Prepper 1.2.1 は、Logstash 7.13.2 と比べて平均応答レイテンシーが 46% 低い結果になりました。ここでいう応答レイテンシーは、クライアントがリクエストを送ってから、Data Prepper または Logstash の応答がそのクライアントに返ってくるまでの時間です

![](/images/data-prepper-1-2-1-performance-testing/e5f115996654.png)

テスト期間を通して、Data Prepper は Logstash より高いスループットを安定して維持しました。

![](/images/data-prepper-1-2-1-performance-testing/8eaf1b897327.png)

Logstash のピークレイテンシーは 7,382 ms でした。
Data Prepper のピークレイテンシーは 5,276 ms でした。

| | Data Prepper 1.2.1 | Logstash 7.13.2 |
|---|---|---|
| スループット | 3.73 MB/s | 1.98 MB/s |
| 平均応答時間 *(ミリ秒)* | 53 ms | 99 ms |
| 30 分間のテストで処理したログの総数 | 68,166,000 | 36,206,800 |

30 分間のテスト時間内に、Data Prepper 1.2.1 は Logstash 7.13.2 より 88% 多くのログを処理しました。

## パフォーマンステストの構成

## Data Prepper の環境

![](/images/data-prepper-1-2-1-performance-testing/abc6a64d1220.png)

## Logstash の環境

![](/images/data-prepper-1-2-1-performance-testing/8dbad4b64a2a.png)

最新リリースの Data Prepper 1.2.1 と Logstash 7.13.2 のパフォーマンスを比較しました。テストでは 10 個のクライアントをシミュレートし、各クライアントができるだけ高い頻度でリクエストを送るよう設定しました。1 回のリクエストは 19.2 KB で、200 件のログをまとめたバッチを含みます。テストは 30 分間実行し、レイテンシーとスループットを計測しました。

## アプリケーションの設定

| プロパティ | Data Prepper | Logstash |
|---|---|---|
| HTTP Source のスレッド数 | 4 | 4 |
| 最大接続数 | 2,000 | n/a * |
| リクエストタイムアウト | 10,000 | n/a * |
| バッファサイズ | 2,000,000 | n/a * |
| バッチサイズ | 5,000 | 5,000 |
| ワーカースレッド数 | 12 | 12 |
| SSL | 無効 | 無効 |

\[\*\] 最大接続数、リクエストタイムアウト、バッファサイズは Logstash 7.13.2 では設定できません。

## Data Prepper のスケーリング

このシミュレーションでは、クライアント数を 1 時間かけて 1 から 60 まで段階的に増やし、同時接続するクライアントの数がパフォーマンスにどう影響するかを計測しました。

![](/images/data-prepper-1-2-1-performance-testing/a17ecba19290.png)

クライアント数が増えても Data Prepper のスループットは一定で、平均 10,473 MB/分を処理しました。

## テストの制約

Data Prepper 1.2.1 と Logstash 7.13.2 では提供している機能が異なるため、このパフォーマンステストスイートは両者に共通する機能を対象にしています。Data Prepper に Processor や Source が追加されるのに合わせて、テストケースも追加していきます。Data Prepper チームは今後もパフォーマンスベンチマークの結果をコミュニティに共有していきます。

## 今後のパフォーマンステストのシナリオと改善の候補

![](/images/data-prepper-1-2-1-performance-testing/dce07b0145ea.png)

実際の運用環境では、送信元のアプリケーションが生成するログの量に Data Prepper の処理が追いつかないと、Data Prepper がボトルネックになり、送信元のアプリケーションにバックプレッシャーがかかります。今後、バックプレッシャーを再現してその影響を計測できるよう、パフォーマンステストを拡張する予定です。

今回の最初のパフォーマンステストでは、[http source](https://github.com/opensearch-project/data-prepper/tree/1.2.0/data-prepper-plugins/http-source)、[grok processor](https://github.com/opensearch-project/data-prepper/tree/1.2.0/data-prepper-plugins/grok-prepper)、[OpenSearch sink](https://github.com/opensearch-project/data-prepper/tree/1.2.0/data-prepper-plugins/opensearch) を組み合わせた一般的なシナリオに範囲を絞りました。今後のリリースで Data Prepper に新機能が追加されるのに合わせて、主要な機能をカバーするパフォーマンステストのシミュレーションを追加していきます。

## Data Prepper のパフォーマンステストの実行方法

パフォーマンステストスイートのソースコードは [GitHub](https://github.com/opensearch-project/data-prepper/tree/main/performance-test) で公開しています。テストスイート全体を実行するには `./gradlew --rerun-tasks gatlingRun -Dhost=<target url>` を実行します。すべてのテストが完了すると、`./build/reports/gatling/<simulation-name>-<unix-timestamp>/index.html` に HTML レポートが作成されます。パフォーマンステストと [Gatling](https://gatling.io/) の実行方法の詳細は、リポジトリの [README](https://github.com/opensearch-project/data-prepper/blob/main/performance-test/README.md) を参照してください。

## まとめ

同一のハードウェアで比較したところ、今回シミュレーションしたシナリオでは Data Prepper 1.2.1 のスループットが 88% 高く、レイテンシーも低い結果になりました。パフォーマンスが重要なシナリオで、テスト結果を見てみたいものがあれば、[機能リクエスト](https://github.com/opensearch-project/data-prepper/issues/new?assignees=&labels=untriaged&template=feature_request.md&title=)の作成を検討してください。Data Prepper を自分で試してみたい場合は、[入門ガイド](https://github.com/opensearch-project/data-prepper/blob/main/docs/getting_started.md)を参照してください。

表 [1]: AWS 環境の詳細

| 名前 | EC2 インスタンスタイプ | インスタンス数 | vCPU | メモリ (GiB) | JVM メモリ上限 (GiB) |
|---|---|---|---|---|---|
| Data Prepper | m5.xlarge | 1 | 4 | 16 | 4 |
| Data Prepper 用 Prometheus + Grafana | m5.xlarge | 1 | 4 | 16 | |
| Data Prepper 用 OpenSearch クラスタ | i3.xlarge | 3 | 4 | 30.5 | |
| Logstash | m5.xlarge | 1 | 4 | 16 | 4 |
| Logstash 用 Prometheus + Grafana | m5.xlarge | 1 | 4 | 16 | |
| Logstash 用 OpenSearch クラスタ | i3.xlarge | 3 | 4 | 30.5 | |
| Gatling | m5.2xlarge | 1 | 8 | 32 | |

## 最新のパフォーマンステスト結果

最新の結果は [Latest Performance Test Results](https://github.com/opensearch-project/data-prepper/blob/main/docs/latest_performance_test_results.md) を参照してください。
