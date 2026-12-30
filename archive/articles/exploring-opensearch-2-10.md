---
title: "[翻訳] OpenSearch 2.10 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "hybridsearch", "security", "machinelearning", "rag"]
publication_name: "opensearch"
published: true
published_at: 2023-09-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/exploring-opensearch-2-10/

OpenSearch 2.10 が [ダウンロード](https://opensearch.org/downloads.html) できるようになりました。本リリースには、検索、セキュリティ、機械学習アプリケーション向けの新しいツール、ストレージの耐久性を高める選択肢の拡充、OpenSearch Dashboards でのデータ分析と可視化の改善などが含まれます。会話型検索アプリケーションの組み込みサポートをはじめとする、新しい実験的機能も加わりました。新機能の全体は [リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.10.0.md) を参照してください。OpenSearch の可視化ツールは、これまでと同様に [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試せます。

## remote-backed storage による耐久性の向上

OpenSearch 2.10 で [remote-backed storage](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/remote-store/index/) が一般提供 (GA) となりました。データを耐久性のある形でバックアップする手段として、スナップショットやレプリカに代わる、本番環境で使える選択肢です。remote-backed storage を使うと、すべてのトランザクションをインデックス単位で、任意のクラウドストレージサービス上の耐久性のあるリモートストレージに自動でバックアップできます。現在は Amazon Simple Storage Service (Amazon S3)、Azure Blob Storage、Google Cloud Storage、Oracle Cloud Infrastructure (OCI) Object Storage を使って、OpenSearch クラスターに remote-backed storage を構成できます。

remote-backed storage は OpenSearch の [セグメントレプリケーション](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/) と完全に統合されており、ストレージと計算リソースの消費を抑えながら、性能と耐久性を高められます。レプリケーションのソースとして remote-backed storage を選べるので、インジェスト時の計算リソースをさらに削減できます。また本リリースから、セグメントレプリケーションと remote-backed storage を使うインデックスで [異なるバージョンの Lucene の混在](https://opensearch.org/docs/latest/api-reference/cluster-api/cluster-settings/) がサポートされます。これはローリングアップグレードでバージョンを上げる際に必要になります。

## 検索の関連性の向上

OpenSearch 2.9 で [ニューラル検索](https://opensearch.org/docs/latest/search-plugins/neural-search/) と [検索パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/index/) が一般提供となりました。本リリースでは、これらのツールに [normalization processor](https://opensearch.org/docs/latest/search-plugins/search-pipelines/normalization-processor) と [ハイブリッドクエリ](https://opensearch.org/docs/latest/query-dsl/compound/hybrid) の機能が加わりました。テキスト検索クエリの関連性スコアと、自然言語にもとづく k-NN ベクトル検索クエリの関連性スコアを組み合わせることで、検索の関連性を高められるようになりました。テキスト検索とセマンティック検索のクエリは、それぞれ異なるスケールの関連性スコアを返します。本リリースではこの関連性スコアを正規化できるようになったため、OpenSearch でハイブリッド検索アプリケーションを作りやすくなりました。OpenSearch 2.10 では関連性スコアの正規化と組み合わせの方法を指定できるので、検索に携わる開発者は、関連性が最も高くなるようにハイブリッド検索の結果をチューニングしやすくなります。スコアの組み合わせと正規化の詳細や、それがセマンティック検索にもたらす利点については、ブログ記事 [The ABCs of semantic search in OpenSearch](https://opensearch.org/blog/semantic-science-benchmarks) を参照してください。OpenSearch でセマンティック検索を実装するチュートリアルは、[最近更新したドキュメント](https://opensearch.org/docs/latest/ml-commons-plugin/semantic-search/) を参照してください。

## カスタムログタイプで Security Analytics が扱えるログを拡大

OpenSearch Security Analytics は、リリース以来、広く使われているセキュリティログのソースへの対応を増やしてきました。本リリースでは、コミュニティからのフィードバックに応えて [カスタムログタイプ](https://opensearch.org/docs/latest/security-analytics/sec-analytics-config/custom-log-type/) を追加しました。新しい CRUD API で独自のログタイプを定義し、ほかのログと同じように扱えます。たとえば、ディテクターの作成、カスタムルールの作成、マッピングの追加などに使えます。

## OpenSearch Dashboards の新しい UI

可視化とダッシュボードの操作性を刷新する取り組みの一環として、バージョン 2.10 で [新しいビジュアルテーマ](https://opensearch.org/docs/latest/dashboards/quickstart/) をリリースしました。このテーマではタイポグラフィ、配色、操作要素を見直し、Dashboards を使いやすくして、ユーザーが画面を理解する負担を減らしています。これらの変更は、ライトモードとダークモードのデザインを含む新しい「Next (preview)」テーマに適用されます。外観の設定は [Advanced settings](https://opensearch.org/docs/latest/dashboards/management/advanced-settings/) で変更できます。バージョン 2.11 からはダークモードをデフォルトにする予定なので、特にその前に [フォーラム](https://forum.opensearch.org/t/feedback-on-dark-mode-experience/15725) でフィードバックをお寄せください。新しい UI は [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試せます。

![](/images/exploring-opensearch-2-10/a9a5c3d8d68d.png)

## 新しい Discover でデータから知見を得る

本リリースでは、Dashboards の [Discover](https://opensearch.org/docs/latest/dashboards/discover/index-discover/) ツールに、使い勝手の改善とバックエンドの大きな更新が入りました。これらの改善は、より直感的で一貫性のあるツールを目指す取り組みの一環です。Discover は新しいバージョンと従来のバージョンのどちらでも使えます。新しいバージョンは OpenSearch 2.11 からデフォルトになる見込みなので、ツール内のフィードバック用リンクからご意見をお寄せください。新しい Discover は [OpenSearch Playground](https://playground.opensearch.org/app/home#/) で試せます。

![](/images/exploring-opensearch-2-10/f99ca453fe62.png)

## GeoIP データを最新に保つ

本リリースでは、データに地理情報を付加する新しい方法も加わりました。新しい [IP2Geo processor](https://opensearch.org/docs/latest/api-reference/ingest-apis/processors/ip2geo/) を使うと、OpenSearch は IPv4 または IPv6 アドレスの地理的な位置情報を取得し、インジェスト時に受信データへ付加できます。必要に応じて、後からデータに付加することもできます。これまで OpenSearch は静的なデータベースから IP の地理情報を取得していたため、情報が古くなることがありました。このプロセッサーは [MaxMind](https://www.maxmind.com/en/home) が提供する外部データベースから最新の IP 地理情報を取得します。

## 新しい実験的機能

OpenSearch 2.10 には、一般提供の前に新しいツールを試せるよう、新しい実験的機能が含まれています。実験的機能は本番環境で使わないでください。

## 組み込みのツールキットで会話型検索アプリケーションを作る

OpenSearch 2.10 では、ML Commons プラグインに含まれる実験的なツールキットとして、[会話型検索](https://opensearch.org/docs/latest/ml-commons-plugin/conversational-search) アプリケーションのサポートが加わりました。これらのツールは、OpenSearch が備える [ベクトルデータベース](https://opensearch.org/platform/search/vector-database.html) の機能と、2.9 で提供された [検索パイプライン](https://opensearch.org/docs/latest/search-plugins/search-pipelines/index/) の機能の上に構築されています。会話型検索と会話メモリを実現する新しい API に加えて、会話メモリと大規模言語モデル (LLM) を使って質問に回答するための [検索パイプラインとの連携](https://opensearch.org/docs/latest/api-reference/search) も含まれます。開発者はこれらの新しい API を使って、ナレッジベース検索、情報提供型のチャットボット、検索拡張生成 (RAG) のワークフローを使うその他の生成 AI アプリケーションなど、会話型検索アプリケーションを作れます。詳細の確認やフィードバックの投稿は [GitHub issue](https://github.com/opensearch-project/ml-commons/issues/1150) を参照してください。この機能を開発してくださった [Austin Lee](https://github.com/austintlee) さん、[Henry Lindeman](https://github.com/HenryL27) さん、[Aryn.ai](https://www.aryn.ai/) チームの皆さんに感謝します。

## concurrent segment search による検索性能の向上

デフォルトでは、OpenSearch は各シャードのすべてのセグメントに対して検索リクエストを順番に実行します。実験的機能の concurrent segment search を使うと、シャード単位でインデックスのセグメントを並列にクエリできます。これにより、集計や広い範囲指定を含む実行時間の長いリクエストなど、多くの種類の検索クエリでレイテンシーを改善できます。concurrent segment search を有効にする方法は、インストール形態によっていくつかあります。詳しくは [ドキュメント](https://opensearch.org/docs/latest/search-plugins/concurrent-segment-search/) を参照してください。この機能へのフィードバックは、関連する [GitHub issue](https://github.com/opensearch-project/OpenSearch/issues/2587) にお寄せください。

## OpenSearch 2.10 を始める

OpenSearch の最新バージョンは [こちら](https://opensearch.org/downloads.html) から入手できます。今回紹介した機能やその他の多くの新機能の詳細は、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.10.0.md)、[ドキュメントのリリースノート](https://github.com/opensearch-project/documentation-website/blob/main/release-notes/opensearch-documentation-release-notes-2.10.0.md/)、[ドキュメント](https://opensearch.org/docs/latest/) を参照してください。最新の OpenSearch Dashboards は [OpenSearch Playground](https://playground.opensearch.org/app/home) で試せます。本リリースへのフィードバックは [コミュニティフォーラム](https://forum.opensearch.org/) でお待ちしています。
