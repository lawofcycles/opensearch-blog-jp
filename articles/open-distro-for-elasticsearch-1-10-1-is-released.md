---
title: "[翻訳] Open Distro for Elasticsearch 1.10.1 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opendistro", "elasticsearch", "release"]
publication_name: "opensearch"
published: true
published_at: 2020-09-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/open-distro-for-elasticsearch-1-10-1-is-released/

:::message alert
本記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移したものです。記載されている情報は最新でない、または正確でない可能性があります。
:::

[Open Distro for Elasticsearch 1.10.1](https://opendistro.github.io/for-elasticsearch/downloads.html) をリリースしました。今回のリリースでは、いくつかの新機能に対応しました。Anomaly Detection には新しい[コマンドラインインターフェイス](https://github.com/opendistro-for-elasticsearch/anomaly-detection/tree/master/cli)と[サンプルデータ](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/272)が加わり、Alerting では[メールの通知先](https://github.com/opendistro-for-elasticsearch/alerting/pull/244)、k-NN では [warmup API](https://github.com/opendistro-for-elasticsearch/k-NN#warmup-api) が使えるようになりました。Security の Kibana プラグインも全面的に作り直しています。Open Distro for Elasticsearch 1.10.1 と Open Distro for Elasticsearch Kibana 1.10.1 は[こちら](https://opendistro.github.io/for-elasticsearch/downloads.html)からダウンロードできます。

Open Distro for Elasticsearch 1.10.1 には、オープンソース版の Elasticsearch と Kibana のバージョン 7.9.1 に加えて、Apache-2.0 ライセンスの拡張機能が含まれています。拡張機能は、アラート、異常検知、インデックス管理、パフォーマンス分析、セキュリティ、SQL、k-NN の各機能を提供します。ODBC ドライバと JDBC ドライバ、コマンドラインの SQL クライアント、コマンドラインのパフォーマンス可視化ツール (PerfTop) などの関連コンポーネントもダウンロードできます。

## 最新パッケージのダウンロード

Docker イメージは Docker Hub の [Open Distro for Elasticsearch 1.10.1](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch) と [Open Distro for Elasticsearch Kibana 1.10.1](https://hub.docker.com/r/amazon/opendistro-for-elasticsearch-kibana) から取得できます。compose ファイルでは 1.10.1 を指定するか、`latest` タグを使ってください。

RPM や DEB を使う場合は、[RPM](https://opendistro.github.io/for-elasticsearch-docs/docs/install/rpm/) と [Debian パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/deb/)でのインストール方法をドキュメントで参照してください。テストなどの用途向けに [tarball](https://opendistro.github.io/for-elasticsearch-docs/docs/install/tar/) も用意しています。

バージョン 1.10.1 に対応した [Windows パッケージ](https://opendistro.github.io/for-elasticsearch-docs/docs/install/windows/)を使うと、Windows に Elasticsearch と Kibana をインストールできます。Kubernetes を使っている場合は、[Helm チャート](https://opendistro.github.io/for-elasticsearch-docs/docs/install/helm/)で Open Distro for Elasticsearch をインストールできます。

Open Distro for Elasticsearch の security、alerting notification、job scheduler の各アーティファクトは [Maven Central](https://mvnrepository.com/artifact/com.amazon.opendistroforelasticsearch) で公開しています。

Open Distro for Elasticsearch の [PerfTop クライアント](https://www.npmjs.com/package/@aws/opendistro-for-elasticsearch-perftop)の最新版は npm で、[SQL CLI クライアント](https://pypi.org/project/odfe-sql-cli/)の最新版は [PyPI](https://pypi.org/project/odfe-sql-cli/) でダウンロードできます。[ODBC](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/odbc/) と [JDBC](https://opendistro.github.io/for-elasticsearch-docs/docs/sql/jdbc/) に対応した SQL ドライバも提供しています。

## リリースの主な内容

- Anomaly Detection が[コマンドラインインターフェイス](https://github.com/opendistro-for-elasticsearch/anomaly-detection/tree/master/cli)に対応しました。CLI から detector の作成、開始、停止、削除ができるほか、名前付きプロファイルを使って複数のクラスタを操作できます。
- Anomaly Detection に 3 種類の[サンプル detector と対応するインデックス](https://github.com/opendistro-for-elasticsearch/anomaly-detection-kibana-plugin/pull/272)が加わりました。HTTP レスポンスコード、e コマースの注文、ホストの CPU とメモリに関するログを使って、異常検知を試せます。
- Alerting が[メールの通知先](https://github.com/opendistro-for-elasticsearch/alerting/pull/244)に対応しました。Webhook を使わずに通知を送れます。
- k-NN が [warmup API](https://github.com/opendistro-for-elasticsearch/k-NN#warmup-api) に対応しました。この API を使うと、近似 k-NN 検索で使うインデックスのグラフを、検索を始める前に明示的にメモリへ読み込めます。これまではグラフをキャッシュに読み込む際の初回レイテンシを避けるためにランダムなクエリを実行する必要がありましたが、この API があればその必要はありません。
- Security の Kibana プラグインを刷新しました。セキュリティ関連の作業手順を整理して使いやすくし、監査ログとコンプライアンスログの設定も追加しています。

新機能、機能強化、バグ修正の一覧は 1.10.1 の[リリースノート](https://github.com/opendistro-for-elasticsearch/opendistro-build/blob/master/release-notes/opendistro-for-elasticsearch-release-notes-1.10.1.md)を参照してください。

## コミュニティに参加しませんか

Open Distro コミュニティには気軽に参加できる方法がたくさんあります。

[Open Distro のディスカッションフォーラム](https://discuss.opendistrocommunity.dev/)では、質問をしたり、ほかのコミュニティメンバーと知識を共有したりできます。[隔週のオンラインコミュニティミートアップ](https://www.meetup.com/Open-Distro-for-Elasticsearch-Meetup-Group)に参加すると、Elasticsearch、セキュリティ、パフォーマンス、機械学習などについて詳しく知ることができます。

Issue の登録、機能改善の要望、プラグインの提案は [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。

コード、テスト、ドキュメント、さらにはリリースパッケージのコントリビュートも [github.com/opendistro-for-elasticsearch](https://github.com/opendistro-for-elasticsearch) で受け付けています。Open Distro の活用事例を紹介したい場合は、[opendistro.github.io/for-elasticsearch/blog](https://opendistro.github.io/for-elasticsearch/blog/) にブログ記事を書いてください。興味があれば Twitter で私 ([@vrphanse](https://twitter.com/vrphanse?lang=en)) に連絡してください。

新しい Open Distro for Elasticsearch のプラグイン、クライアント、ドライバの開発にもぜひ参加してください。[Open Distro for Elasticsearch](https://github.com/orgs/opendistro-for-elasticsearch/projects/3#column-9370461) へのコード、ドキュメント、機能のコントリビュートをお待ちしています。

今後追加される機能は、コードリポジトリを watch するか、[ロードマップ](https://github.com/orgs/opendistro-for-elasticsearch/projects/3)で確認できます。

Open Distro for Elasticsearch を使い、コントリビュートし、成長を続けるコミュニティの一員でいてくださることに改めて感謝します。
