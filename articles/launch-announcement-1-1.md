---
title: "[翻訳] OpenSearch 1.1.0 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "lucene", "anomalydetection", "alerting"]
publication_name: "opensearch"
published: true
published_at: 2021-10-05
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/launch-announcement-1-1/

OpenSearch、OpenSearch Dashboards、OpenSearch Project の各種プラグインの 1.1.0 をリリースしました。本日から[ダウンロード](https://opensearch.org/versions/opensearch-1-1-0.html)できます。

## OpenSearch 1.1.0 の内容

本リリースには数十の新機能と数百の改善が含まれています ([リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-1.1.0.md))。その中から主な新機能を紹介します。

- **Cross-Cluster Replication (CCR)**: OpenSearch クラスタを異なるサーバー、データセンター、さらには異なるリージョンにまたがって配置し、障害に強い構成を組めるようになります。CCR は、逐次一貫性 (sequential consistency) を保ちながら、低レイテンシでインデックスをレプリケーションします。
- **Lucene 8.9 へのアップグレード**: Lucene 8.9 では [BKD](https://lucene.apache.org/core/8_2_0/core/org/apache/lucene/util/bkd/package-summary.html#package.description) インデックス構築時のソートが改善され、インデックスの構築が 35 倍速くなる場合があります。小さなセグメントでは、ソート済みフィールドと term vector のマージも速くなります。8.8 で入った Boolean クエリの性能劣化も修正されています。詳細は [Lucene 8.9 の変更履歴](https://lucene.apache.org/core/8_9_0/changes/Changes.html)を参照してください。
- **CLI の OpenSearch アップグレードツール**: 互換性のあるバージョンの Elasticsearch から OpenSearch にアップグレードするときは、いくつかの作業を手動で行う必要があります。ディストリビューションに含まれる `opensearch-upgrade` ツールは、既存の設定を読み込んで新しくインストールした OpenSearch に適用し、これらの作業を自動化します。詳しくは [readme](https://github.com/opensearch-project/opensearch-cli/blob/main/README.md) を参照してください。
- **異常検知の機能強化**: 1 つの detector の中で、リアルタイムの異常検知と過去データに対する異常検知を同じワークフローで扱えるようになりました。異常検知ジョブの作成から実行までに必要な手順を、1 つのワークフローを順に進めるだけで完了できます。また、異常検知が使う [Random Cut Forest (RCF) アルゴリズム](https://opensearch.org/blog/feature/2021/08/streaming-analytics/)を新しいバージョンに更新し、カーディナリティの高いデータに対する異常検知も改善しました。
- **バケット単位のアラート**: 一意なフィールド値でグループ化した集計結果に対して評価するアラートポリシーを設定できます。たとえば、多数のホストからヘルスログを取り込んでいるインデックスがある場合、いずれかのホストで CPU やメモリなどのメトリクスが指定したしきい値を超えたときにアラートを出すモニターを設定できます。

## 今後の予定

1.1.0 のリリースに続いて、OpenSearch の開発はすでに先へ進んでいます。今後予定している主な機能と機能強化は以下のとおりです。

- OpenSearch のインデックス作成の信頼性を高めるため、[シャード単位のバックプレッシャーの仕組み](https://github.com/opensearch-project/OpenSearch/issues/478)を追加します。
- トレースデータやログデータの分析に役立つ[オブザーバビリティ機能](https://github.com/opensearch-project/trace-analytics/issues/63)を複数追加します。
- OpenSearch の k-NN プラグインが、性能が向上した新しい [FAISS](https://github.com/facebookresearch/faiss) アルゴリズムに対応します。
- 異常検知で、個々の異常にどのシグナルが寄与したかを確認できるようにします。

開発中のその他の機能は[プロジェクトのロードマップ](https://github.com/orgs/opensearch-project/projects/206)を参照してください。

## コントリビュートするには

OpenSearch のコミュニティは成長を続けており、新しいユーザーやメンバーからのコントリビュートを歓迎します。ほとんどの種類のコントリビュートでは、最初に Issue を作成します ([OpenSearch](https://github.com/opensearch-project/OpenSearch/issues)、[OpenSearch Dashboards](https://github.com/opensearch-project/OpenSearch-Dashboards/issues))。解決策がすでにわかっている場合でも、解決したい問題を説明しておくと、プルリクエストをレビューする人全員が背景を理解しやすくなります。スペルミスのようなごく小さな変更であればこの手順は省略できますが、迷ったら Issue を作成してください。すぐにでも参加したい方は、Issue の [「help wanted」](https://github.com/opensearch-project/OpenSearch/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)ラベルを確認してください。

## 質問やフィードバック

詳しく知りたいこと、具体的な質問、フィードバックや意見があれば、[OpenSearch.org](https://opensearch.org/) を参照するか、[GitHub](https://github.com/opensearch-project/OpenSearch/issues) で Issue を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/)に投稿してください。定期的に開催している[コミュニティミーティング](https://opensearch.org/events/)では、毎回進捗を報告し、質疑応答の時間も設けています。

## 謝辞

OpenSearch を成功させるには優れたオープンソースコミュニティを築く必要があると考えてきましたが、そのコミュニティが着実に育っていることをうれしく思います。プロジェクト全体ですばらしいコントリビュートが集まっているだけでなく、[コミュニティパートナー](https://opensearch.org/partners/)も増え続けています (1.0.0 以降に 5 社が新たに参加しました)。皆さんで力を合わせて 1.1.0 に到達できたことを、誇りに思ってください。

引き続きご支援をよろしくお願いします。
