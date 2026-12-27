---
title: "[翻訳] 新しいデータソースプラグインで OpenSearch のログを Perses から探索する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "perses", "observability", "ppl", "logs"]
publication_name: "opensearch"
published: true
published_at: 2026-10-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/explore-opensearch-logs-in-perses-with-the-new-data-source-plugin/

:::message
**TL;DR**: Perses 向けの新しい OpenSearch データソースプラグイン (Perses 0.54.0 でリリース) を使うと、Piped Processing Language (PPL) で OpenSearch のログを Perses のダッシュボードから直接クエリし、可視化できます。このプラグインは最近の Perses リリースに同梱されています。リクエストは Perses のプロキシを経由するので認証情報はサーバー側に留まり、クエリはダッシュボードの時間範囲に自動で絞り込まれます。SAP Cloud Infrastructure では、このプラグインを使うことで、Perses をオンコール担当者が見る 1 つの画面にできます。ログ、メトリクス、トレースを 1 つのダッシュボードに並べられるので、インシデント対応中に OpenSearch Dashboards へ移動する必要がありません。今後は Query DSL、SQL、DQL/Lucene への対応を予定しています。
:::

本記事では、[Perses](https://perses.dev/) 向けの [OpenSearch データソースプラグイン](https://github.com/perses/plugins/tree/main/opensearch) を紹介します。このプラグインは [Perses バージョン 0.54.0](https://github.com/perses/perses/releases/tag/v0.54.0) でリリースされ、OpenSearch に保存されたログデータを [Piped Processing Language (PPL)](https://docs.opensearch.org/latest/search-plugins/sql/ppl/index/) で Perses のダッシュボードから直接クエリし、可視化できるようにします。念のため補足すると、これは *Perses 側の* プラグインであり、OpenSearch クラスタにインストールするプラグインではありません。Perses から既存の OpenSearch クラスタに接続し、ログデータを読み取ります。

OpenSearch はログの保存先としてよく使われていますが、メトリクスやトレースのダッシュボードは別のツールで運用されていることが少なくありません。Perses は特定のベンダーに依存しないオープンなダッシュボードプロジェクトで、メトリクスとトレースを手厚くサポートしています。このプラグインを使うと、データは OpenSearch に置いたまま、OpenSearch のログを他のテレメトリと同じ画面で確認できます。

以下のダッシュボードは、想定している使い方を示したものです。サービス単位に絞り込んだビューに、メトリクス、ログ、トレースがまとめて表示されています。

![](/images/explore-opensearch-logs-in-perses-with-the-new/fdff99530802.png)

## Perses から OpenSearch のログをクエリする理由

調査の最後にたどり着くのはたいていログです。ログには、メトリクスやトレースには含まれない詳細が残っています。OpenSearch のログを Perses に取り込むと、次のことができるようになります。

- すでに使っている OpenSearch のインデックスと PPL クエリをそのまま再利用できます。
- ログデータを OpenSearch から移さずに、オープンなダッシュボード上でログをメトリクスやトレースと並べて表示できます。

## プラグインの機能

このプラグインは、Perses に **OpenSearch データソース** と **OpenSearch ログクエリ** を追加します。知っておくとよい点は以下のとおりです。

- **Perses に同梱されています。** 最近の Perses リリースにはこのプラグインが含まれているため、追加のインストールは不要です。データソースを追加すれば、すぐにクエリを書き始められます。
- **Perses のプロキシを経由します。** リクエストはブラウザから Perses サーバーに送られ、Perses サーバーがそれを OpenSearch に転送します。OpenSearch の認証情報はサーバー上に置かれ、ブラウザには渡りません。CORS の設定も不要です。
- **時間範囲で自動的に絞り込みます。** PPL クエリはダッシュボードの時間範囲に自動で制限されるので、パネルは追加の作業なしでタイムピッカーの選択に追従します。
- **フィールドの対応付けを柔軟に設定できます。** OpenSearch のインデックスでは、エクスポーターによってフィールド名が異なります。そのためプラグインは一般的なタイムスタンプフィールドとメッセージフィールドを自動で検出し、クエリごとに上書きできるようにしています。

## PPL で OpenSearch のログをクエリする

使い始めるまでの手順は 2 つです。まず、Perses で OpenSearch データソースを追加し、接続先のクラスタを指定します。プラグインは OpenSearch に同梱されている OpenSearch SQL/PPL プラグインを利用します。次に、パネルを追加して PPL クエリを書きます。

以下のアニメーションは、Perses でデータソースを設定する様子です。

![](/images/explore-opensearch-logs-in-perses-with-the-new/b9c3ea8b245a.gif)

たとえば、次のクエリは直近のエラーを表示します。

```
source=otel-logs-* | where severityText='ERROR' | sort - `@timestamp`
```

クエリエディタでは、OpenSearch データソースの選択、PPL クエリの入力、必要に応じたタイムスタンプフィールドやメッセージフィールドの上書き、該当するログ行のプレビューができます。

![](/images/explore-opensearch-logs-in-perses-with-the-new/60e4b249631f.png)

パネルはクエリを OpenSearch に対して実行し、該当するログ行を表示します。そこから先は PPL で自由に加工できます。`where` で絞り込み、`fields` で列を選び、`stats` で集計します。ここで紹介した例は OpenSearch 2.19 で動作を確認しています。

## トレースとログを関連付ける

トレース ID はログドキュメントのフィールドの 1 つにすぎないので、1 件のリクエストに絞り込むこともできます。

```
source=otel-logs-* | where traceId='<your-trace-id>'
```

同じダッシュボードにトレースパネルと OpenSearch のログパネルを置き、共通のダッシュボード変数で両方を連動させます。こうすると、あるトレースから、その原因がわかるログへ直接移動できます。

![](/images/explore-opensearch-logs-in-perses-with-the-new/0593f335832d.png)

## SAP Cloud Infrastructure での OpenSearch ログと Perses の活用

SAP Cloud Infrastructure では、Perses をメトリクス、ログ、トレースを可視化する唯一のレイヤーにすることを目指しています。データがどこにあっても、オンコール担当者が見る場所を 1 か所にするためです。

### メトリクスとログの間の隔たりを埋める

現状では、メトリクスは Perses に、ログとトレースは OpenSearch にあります。アラートが発生すると、オンコール担当者はまず一方のツールでメトリクスを確認し、次に OpenSearch Dashboards に切り替えて該当するログとトレースを探します。この切り替えは時間がかかり、インシデント対応中の認知負荷も増やします。

OpenSearch を Perses のデータソースとして使えば、このツール間の移動が不要になります。メトリクスと OpenSearch のログ、トレースが同じダッシュボードに並び、同じタイムピッカーと同じ変数で連動します。これまで 2 つの UI をまたいで行っていた突き合わせを、1 つの画面で行えます。

### オンコール調査のための 1 つのダッシュボード

メトリクスパネルには、エラー率やレイテンシの上昇といった急な変化が表示されます。画面上部の `service` 変数はすべてのパネルの対象範囲を決めます。影響を受けたサービスを選ぶと、クエリを編集しなくても、OpenSearch のログパネルとトレースパネルが失敗したリクエストに絞り込まれます。ログ行やスパンに含まれるトレース ID からはリクエスト全体へ戻れるので、次にどこを見ればよいかがわかります。

以下のアニメーションは、service 変数を変更するとダッシュボードのパネルがまとめて更新される様子です。

![](/images/explore-opensearch-logs-in-perses-with-the-new/18160cf827f8.gif)

### 今後コントリビュートを予定している機能

今回は最初のバージョンです。現時点でプラグインが扱えるのは PPL で、上で紹介したログクエリはこれで実現できます。今後は、以下のクエリ言語への対応を含め、さらに機能をコントリビュートする予定です。

- **Query DSL**: 集計と Trace Analytics のインデックス向け
- **SQL**: 表形式の結果とエクスポート向け
- **DQL/Lucene**: その場での手軽な絞り込み向け

## ダッシュボード以外の使い方: Perses MCP サーバー

[Perses MCP サーバー](https://github.com/perses/mcp-server) は、設定済みの任意のデータソースに対して Perses のプロキシ経由でクエリを実行できるようになりました。そのため AI アシスタントは、ダッシュボードのパネルと同じ方法で OpenSearch に PPL クエリを実行できます。

OpenSearch にも独自の MCP サポートがあります。[OpenSearch MCP サーバー](https://github.com/opensearch-project/opensearch-mcp-server-py) は、クラスタの操作を AI アシスタントが直接呼び出せるツールとして公開します。デフォルトで利用できるツールは `ListIndexTool`、`IndexMappingTool`、`SearchIndexTool` (Query DSL)、`CountTool`、`MsearchTool`、`ExplainTool`、`ClusterHealthTool` です。詳細は [MCP server APIs](https://docs.opensearch.org/latest/ml-commons-plugin/api/mcp-server-apis/index/) を参照してください。

## 次のステップ

最近のバージョンの Perses を起動し、OpenSearch データソースを追加して、PPL でログを表示するパネルを作ってみてください。さらに詳しく知りたい場合は、[Perses のドキュメント](https://perses.dev/) と [OpenSearch PPL リファレンス](https://docs.opensearch.org/latest/search-plugins/sql/ppl/index/) を参照してください。
