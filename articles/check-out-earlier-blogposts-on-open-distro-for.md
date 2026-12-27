---
title: "[翻訳] Open Distro for Elasticsearch の過去のブログ記事まとめ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2019-09-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/check-out-earlier-blogposts-on-open-distro-for-elasticsearch/

本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。

Open Distro ブログの読者の皆さん、こんにちは。

これまで AWS Open Source Blog に掲載してきた Open Distro for Elasticsearch の記事を以下にまとめました。今後は、プロジェクトの詳しい技術記事を読める場所として、Open Distro ブログをブックマークしてください。ハウツー、リリースノート、事例紹介、イベントの告知を掲載していきます。貢献したくなったら、ご自身の記事を寄稿することもできます。

## SAML と Okta を使って Open Distro for Elasticsearch の Kibana にシングルサインオン (SSO) を追加する

Jagadeesh Pusapadi、2019 年 8 月 16 日

Open Distro for Elasticsearch Security は、SAML 2.0 プロトコルの Web ブラウザ SSO プロファイルを実装しています。これにより、SAML 2.0 に準拠した任意の ID プロバイダー (IdP) とのフェデレーションアクセスを設定できます。以前の記事では、Microsoft Active Directory Federation Services (ADFS) を使った SAML ベースの SSO の設定方法を説明しました。本記事では Okta 固有の設定を説明します。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-saml-okta/)

## Elasticsearch のシャード割り当てを理解する

Vigya Sharma、Jon Handler、2019 年 8 月 13 日

Open Distro for Elasticsearch がスムーズにスケールできるのは、ワークロードを複数のマシンに分散できるからです。この分散はシャーディングによって実現しています。インデックスを作成するときに、そのインデックスのプライマリシャード数とレプリカシャード数を設定します。Elasticsearch はデータとリクエストをそれらのシャードに分散し、シャードをデータノードに分散します。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-elasticsearch-shard-allocation/)

## Open Distro for Elasticsearch 1.1.0 リリース

Alolita Sharma、Jon Handler、2019 年 8 月 7 日

Open Distro for Elasticsearch 1.1.0 のダウンロード提供を開始しました。バージョン 1.1.0 には、アップストリームのオープンソース版 Elasticsearch 7.1.1 と Kibana 7.1.1 に加えて、アラート、SQL、セキュリティ、Performance Analyzer、Kibana の各プラグインと SQL JDBC ドライバの最新の更新が含まれています。機能強化やバグ修正などの詳細は、各プラグインの GitHub リポジトリにあるリリースノートを参照してください。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-1-1-0-released/)

## Elasticsearch の rollover API でストレージを効率よく分散する

Jon Handler、2019 年 8 月 6 日

Open Distro for Elasticsearch の多くのユーザーは、一定の期間ごと (通常は 1 日に 1 つ) にインデックスを作成して、クラスタ内のデータのライフサイクルを管理しています。このパターンには多くの利点があります。Logstash などの取り込みツールは標準でインデックスのロールオーバーに対応していますし、保持期間も簡単に決められます。古いデータの削除もインデックスを削除するだけで済みます。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-rollover-storage-best-practice/)

## SAML と ADFS を使って Open Distro for Elasticsearch の Kibana にシングルサインオンを追加する

Jagadeesh Pusapadi、2019 年 8 月 2 日

Open Distro for Elasticsearch Security (Open Distro Security) は、認証とアクセス制御の機能を標準で備えています。以前の記事では、Open Distro for Elasticsearch と LDAP の連携、および JSON Web Token による認証を取り上げました。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-single-sign-on-saml-adfs/)

## Open Distro for Elasticsearch バージョン 1.0.0 を公開

Alolita Sharma、2019 年 7 月 1 日

Open Distro for Elasticsearch 1.0.0 をダウンロードして実行できるようになりました。1.0.0 リリースには、アップストリームの Elasticsearch 7.0.1 と Kibana 7.0.1、およびアラート、Performance Analyzer、SQL、セキュリティの各 Open Distro for Elasticsearch プラグインの最新版が含まれています。セキュリティとアラートの Kibana UI コンポーネントもこのリリースに含まれます。Open Distro for Elasticsearch と Kibana の Docker イメージは Docker Hub で入手できます。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-version-1-0-0-available/)

## odfe-monitor-cli で Open Distro for Elasticsearch のアラートのモニターを管理する

Mihir Soni、2019 年 6 月 12 日

Open Distro for Elasticsearch のアラート機能では、Kibana でモニターを作成します。UI を使ったモニターの設定は手早く手軽で、すぐに使い始められます。ただし、モニタリングがクラスタの主要なワークロードになっている場合は、数百から数千ものモニターを作成し、継続的に更新・調整していく必要があります。これだけの数のモニターを Kibana の UI で設定するのは時間がかかり、手間もかかります。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-alerting-monitors-command-line/)

## Open Distro for Elasticsearch でマルチテナントの Kibana アクセスを設定する

Jon Handler、2019 年 6 月 4 日

Elasticsearch は、ログデータを保存・分析して、アプリケーションのパフォーマンス、セキュリティの状況、ユーザーとアプリケーションのやり取りを把握するための定番の選択肢になりました。非常に便利なので、多くのチームが DevOps を支えるために開発サイクルの早い段階から Elasticsearch を導入しています。こうした現場主導の導入が進むと、大規模な組織では多数のクラスタとユーザーが入り乱れた状態になりがちです。

[続きを読む](https://aws.amazon.com/blogs/opensource/multi-tenant-kibana-open-distro-for-elasticsearch/)

## 新登場: Open Distro for Elasticsearch の Job Scheduler プラグイン

Alolita Sharma、Jon Handler、2019 年 5 月 29 日

Open Distro for Elasticsearch の Job Scheduler プラグインは、クラスタ上で定期的に実行する一般的なタスクを開発者が実装するためのフレームワークです。Job Scheduler の Service Provider Interface (SPI) を実装すれば、スナップショットの取得、データのライフサイクル管理、定期ジョブの実行などができます。Job Scheduler を使う場合は、Job Scheduler ライブラリが提供するインターフェースを実装したプラグインを作成します。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-job-scheduler-plugin/)

## Open Distro for Elasticsearch の Performance Analyzer の出力を Elasticsearch に保存する

Jon Handler、2019 年 5 月 25 日

Open Distro for Elasticsearch の Performance Analyzer プラグインは、Elasticsearch クラスタのメトリクスを返す REST API を提供します。これらのメトリクスを活用するには、Elasticsearch に保存して Kibana で可視化する方法があります。Open Distro for Elasticsearch の PerfTop でも可視化できますが、PerfTop は軽量さを重視したツールであり、データを保持しません。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearchs-performance-analyzer-kibana/)

## JSON Web Token (JWT) を使って Open Distro for Elasticsearch と Kibana で認証する

Neeraj Prashar、Jon Handler、2019 年 5 月 23 日

トークンベースの認証システムは Web サービスで広く使われています。セキュリティ、スケーラビリティ、ステートレス性、拡張性など、多くの利点があるためです。Amazon の Open Distro for Elasticsearch では、Security プラグインに含まれる多数のセキュリティ機能を利用できます。その 1 つが、JSON Web Token (JWT) でユーザーを認証し、シングルサインオンを実現する機能です。

[続きを読む](https://aws.amazon.com/blogs/opensource/json-web-tokens-jwt-authenticate-open-distro-for-elasticsearch-kibana/)

## 独自にビルドする: Open Distro for Elasticsearch のビルドスクリプトを公開

Alolita Sharma、2019 年 5 月 16 日

Open Distro for Elasticsearch のビルドスクリプトを使って独自の Docker イメージを作りたい場合や、RPM / Debian パッケージをビルドして独自の Open Distro for Elasticsearch スタックにカスタマイズしたい場合に向けて、Elasticsearch 用と Kibana 用のビルドスクリプトを公開しました。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-build-scripts-available/)

## Kubernetes で Open Distro for Elasticsearch を実行する

Saad Rana、2019 年 5 月 15 日

本記事では、Open Distro for Elasticsearch を本番環境に耐える構成で Kubernetes にデプロイする手順を説明します。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-on-kubernetes/)

## Open Distro for Elasticsearch で Rally を実行する

Atri Sharma、Jon Handler、2019 年 5 月 9 日

Elasticsearch クラスタのサイジングとスケーリングは難しい作業です。データを格納できるだけのストレージが必要ですが、ディスク上のデータサイズはマッピングとデータの内容によって大きく変わります。クエリと更新を処理する能力も必要ですが、CPU、JVM、ディスク、ネットワーク帯域の使用量は、実行するクエリと送信する更新の内容に大きく左右されます。

[続きを読む](https://aws.amazon.com/blogs/opensource/esrally-open-distro-for-elasticsearch/)

## Open Distro for Elasticsearch 0.9.0 を公開

Alolita Sharma、2019 年 5 月 3 日

0.9.0 リリースには、アップストリームの Elasticsearch 6.7.1 と Kibana 6.7.1、および最新の Open Distro プラグイン (アラートプラグイン、Performance Analyzer、SQL プラグイン、セキュリティプラグイン) が含まれています。Open Distro プラグインの Kibana UI コンポーネントもこのリリースに含まれます。機能強化やバグ修正などの詳細は、各プラグインの GitHub リポジトリにあるリリースノートを参照してください。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-0-9-0-now-available/)

## Open Distro for Elasticsearch と LDAP の連携

Jagadeesh Pusapadi、2019 年 4 月 19 日

Open Distro for Elasticsearch のセキュリティプラグインは、認証とアクセス制御の機能を標準で備えています。以前の記事では、Open Distro for Elasticsearch の管理者パスワードの変更方法と、独自の SSL 証明書の追加方法を紹介しました。

[続きを読む](https://aws.amazon.com/blogs/opensource/ldap-integration-for-open-distro-for-elasticsearch/)

## Open Distro for Elasticsearch バージョン 0.8.0 の Debian パッケージを公開

Allen Yin、Alolita Sharma、2019 年 4 月 17 日

Open Distro for Elasticsearch バージョン 0.8.0 を Debian および Ubuntu 環境向けにダウンロードできるようになりました。Open Distro for Elasticsearch 0.8.0 は、Apache 2.0 ライセンス版の Elasticsearch と Kibana 6.6.2 をベースにしています。.deb パッケージのダウンロードとインストールの手順は、Open Distro for Elasticsearch のダウンロードページを参照してください。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-debian-packages-available-0-8-0/)

## Open Distro for Elasticsearch の Performance Analyzer と PerfTop による軽量なデバッグ

Jon Handler、2019 年 4 月 12 日

Elasticsearch クラスタを監視したり問題をデバッグしたりする方法はいくつもあります。各種の cat API や stats API を使ってクラスタから情報を取り出すこともできますし、JVM そのものを監視・プロファイリングすることもできます。ただし、これらの方法は手間がかかり、視覚的に表示する手段もありません。cat や stats のデータを Elasticsearch に戻して Kibana で可視化することもできますが、もっと手軽な方法が欲しい場面もあります。

[続きを読む](https://aws.amazon.com/blogs/opensource/analyze-your-open-distro-for-elasticsearch-cluster-using-performance-analyzer-and-perftop/)

## 新リリース: Open Distro for Elasticsearch バージョン 0.8.0

Alolita Sharma、2019 年 4 月 10 日

Open Distro for Elasticsearch 0.8.0 をダウンロードして実行できるようになりました。主な内容は、Elasticsearch 6.6.2 と Kibana 6.6.2 への対応と、各プラグインの細かな機能強化とバグ修正です。アラートプラグインは最新の Kotlin バージョン 1.3 に更新しました。SQL プラグインでは、JDBC ドライバでのインデックスパターンを使ったクエリの問題を修正しました。

[続きを読む](https://aws.amazon.com/blogs/opensource/update-open-distro-for-elasticsearch-version-0-8-0/)

## Open Distro for Elasticsearch でセキュリティイベントのアラートを設定する

Shivang Doshi、2019 年 4 月 5 日

Open Distro for Elasticsearch の Security プラグインには、クラスタへのアクセスを追跡する監査ログを作成する機能があります。認証、ログイン失敗など、さまざまな種類の監査イベントを確認できます。以前の記事では、Open Distro for Elasticsearch でアラートを設定する基本を説明しました。

[続きを読む](https://aws.amazon.com/blogs/opensource/open-distro-for-elasticsearch-alert-security-events/)

## Open Distro for Elasticsearch でアラートを設定する

Jon Handler、2019 年 4 月 3 日

Elasticsearch の主なユースケースの 1 つはログ分析です。インフラストラクチャからログを収集し、各ログ行を JSON ドキュメントに変換して、Elasticsearch の bulk API に送信します。変換後のログ行には多数のフィールドがあり、それぞれに値が入っています。

[続きを読む](https://aws.amazon.com/blogs/opensource/iot-alerting-open-distro-for-elasticsearch/)

## Open Distro for Elasticsearch に独自の SSL 証明書を追加する

Jagadeesh Pusapadi、Jon Handler、2019 年 3 月 29 日

Open Distro for Elasticsearch のセキュリティプラグインは、認証とアクセス制御の機能を標準で備えています。すぐに使い始められるように、バイナリディストリビューションにはプラグインを試すためのパスワードと SSL 証明書が含まれています。

[続きを読む](https://aws.amazon.com/blogs/opensource/add-ssl-certificates-open-distro-for-elasticsearch/)

## Open Distro for Elasticsearch の SQL プラグインを Elasticsearch OSS でビルドして実行する

Jon Handler、2019 年 3 月 27 日

Open Distro for Elasticsearch は、SQL、Security、Alerting、Performance の 4 つのプラグインで構成されています。本記事では SQL プラグインから始めます。他のプラグインはコードベースもコンパイル方法も異なります。続報をお待ちください。

[続きを読む](https://aws.amazon.com/blogs/opensource/build-run-sql-plugin-open-distro-elasticsearch-oss/)

## Open Distro for Elasticsearch の管理者パスワードを変更する

Jon Handler、2019 年 3 月 21 日

Open Distro for Elasticsearch には高機能なセキュリティプラグインが付属しています。このプラグインには複数のユーザーとそのデフォルトパスワードがあらかじめ設定されており、当然これらのデフォルト値は変更する必要があります。事前設定済みユーザーのうち、kibanaro、logstash、readall、snapshotrestore のパスワードは Kibana の Security UI で変更できます。admin と kibanaserver のユーザーは read-only に設定されているため、設定ファイルで変更する必要があります。

[続きを読む](https://aws.amazon.com/blogs/opensource/change-passwords-open-distro-for-elasticsearch/)

## Open Distro for Elasticsearch を使い始める

Jon Handler、2019 年 3 月 19 日

2019 年 3 月 11 日、Elasticsearch に機能を追加したディストリビューションである Open Distro for Elasticsearch をリリースしました。100% オープンソース (Apache 2.0 ライセンス) で、AWS がサポートしています。

[続きを読む](https://aws.amazon.com/blogs/opensource/running-open-distro-for-elasticsearch/)

どうぞお楽しみください。
