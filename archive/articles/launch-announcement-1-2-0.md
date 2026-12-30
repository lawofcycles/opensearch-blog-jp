---
title: "[翻訳] OpenSearch 1.2.0 リリース紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "ppl", "knn", "anomalydetection"]
publication_name: "opensearch"
published: true
published_at: 2021-11-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/launch-announcement-1-2-0/

OpenSearch ディストリビューション (OpenSearch、OpenSearch Dashboards、各種プラグインとツール) の最新バージョンでは、[多くの新機能と機能強化](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-1.2.0.md)に加えて、安定性と効率も改善しています。主な内容は以下のとおりです。

- **新しいオブザーバビリティのインターフェース**: OpenSearch Dashboards のオブザーバビリティ機能のインターフェースを新しく設計し、ログデータやトレースデータを分析・管理しやすくしました。新しいデザインにはイベントエクスプローラーが含まれます。イベントエクスプローラーは Piped Processing Language (PPL) によるクエリに対応しており、複数のインデックスにまたがるログデータを簡単に検索できます。また、PPL ベースの新しいチャートビルダーを使うと、ログのクエリ結果から可視化を作成できます。さらに、新しいインターフェースではログデータとトレースデータを関連付けて確認できます。

![](/images/launch-announcement-1-2-0/e9d207b2603c.png)

- **異常検知での特徴量の寄与度**: 入力した各特徴量の寄与率を返す API を新しく追加しました。各特徴量が異常にどの程度寄与したかがわかるので、異常の原因をより早く特定できます。
- **シャード単位のインデックス作成バックプレッシャー**: シャード単位のメモリ使用量の管理に加えて、スループットと最後に成功したリクエストを判断材料にすることで、インデックス作成時のバックプレッシャーを最適化しました。
- **SQL と PPL での `match` クエリのサポート**: [match クエリ](https://opensearch.org/docs/latest/opensearch/query-dsl/full-text/#match)は、指定したフィールドについて、与えたテキスト、数値、日付、Boolean 値に一致するドキュメントを返します。この [match](https://opensearch.org/docs/latest/opensearch/query-dsl/full-text/#match) クエリが SQL と PPL の両方で使えるようになりました。
- **k-NN の密ベクトルの効率化**: k-NN が [Faiss](https://github.com/facebookresearch/faiss) ライブラリに対応し、扱える特徴ベクトルのサイズが大きくなりました。Faiss ライブラリは密ベクトルの類似度検索とクラスタリングを効率よく実行でき、メモリに収まらない規模のベクトルデータセットも検索できます。
- **Dashboards のカスタムブランディング**: ロゴ、ファビコン、タイトルなどを設定して、OpenSearch Dashboards の外観を自社のブランドに合わせられるようになりました。

![](/images/launch-announcement-1-2-0/4160a92d2996.png)

## 今後の予定

1.2.0 のリリースに続いて、OpenSearch 1.3.0 の開発がすでに始まっています。現在取り組んでいる機能と機能強化のうち、主なものは以下のとおりです。

- リージョンマップでのカスタム GeoJSON のサポート
- アラートでの[入力タイプの追加](https://github.com/opendistro-for-elasticsearch/alerting/issues/47)
- [ドラッグ & ドロップによる可視化の作成](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/379)
- 新しい[アプリケーション分析ビュー](https://github.com/opensearch-project/trace-analytics/issues/131)

興味があれば、[プロジェクトのロードマップ](https://github.com/orgs/opensearch-project/projects/206)も参照してください。予定している機能や修正の一覧があり、関連する Issue にリンクしているので、そこからフィードバックを送れます。

## コントリビュートするには

OpenSearch へのコントリビュートを歓迎します。ほとんどの種類のコントリビュートでは、最初に Issue を作成します。解決策がすでにわかっている場合でも、解決したい問題を説明しておくと、プルリクエストをレビューする人全員が背景を理解しやすくなります。スペルミスのようなごく小さな変更であればこの手順は省略できますが、迷ったら Issue を作成してください。すぐにでも参加したい方は、Issue の [「help wanted」](https://github.com/opensearch-project/OpenSearch/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)ラベルを確認してください。

## 質問やフィードバック

詳しく知りたいこと、具体的な質問、フィードバックや意見があれば、[OpenSearch.org](https://opensearch.org/) を参照するか、[GitHub](https://github.com/opensearch-project/OpenSearch/issues) で Issue を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/)に投稿してください。定期的に開催している[コミュニティミーティング](https://opensearch.org/events/)では、毎回進捗を報告し、質疑応答の時間も設けています。

## 謝辞

OpenSearch を成功させるには優れたオープンソースコミュニティを築く必要があると考えてきましたが、そのコミュニティが着実に育っていることをうれしく思います。プロジェクト全体ですばらしいコントリビュートが集まっているだけでなく、[コミュニティパートナー](https://opensearch.org/partners/)も増え続けています (1.0.0 以降に 8 社が新たに参加しました)。また、最近公開した[導入事例ページ](https://opensearch.org/testimonials/)には、Dow Jones、Goldman Sachs、Quantiphi、Rackspace Technology、SAP、Wipro、Zoom が掲載されています。皆さんで力を合わせて 1.2.0 に到達できたことを、誇りに思ってください。
