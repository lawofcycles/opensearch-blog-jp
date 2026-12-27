---
title: "[翻訳] OpenSearch の refresh 間隔を最適化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "performance", "indexing"]
publication_name: "opensearch"
published: true
published_at: 2023-11-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/optimize-refresh-interval/

本記事では、OpenSearch インデックスの refresh 間隔の最適化と、それによって OpenSearch のパフォーマンスがどう向上するかを説明します。

## はじめに

OpenSearch でドキュメントをインデックスすると、ドキュメントはまずメモリバッファに格納されます。この段階では、ドキュメントはまだ検索できません。検索できるようにするには refresh 操作が必要です。refresh 操作は、メモリバッファ内のドキュメントを新しいセグメントに移します。セグメントは、OpenSearch がドキュメントの保存と取得に使うデータ構造です。ドキュメントがセグメントに格納されると、そのドキュメントは検索可能になります。

ドキュメントをセグメントに移して検索可能にする refresh 操作は、OpenSearch が自動で管理します。デフォルトでは、OpenSearch は過去 30 秒間に 1 回以上の検索リクエストを受けたインデックスを 1 秒ごとに refresh します。そのため、アクティブなインデックスに書き込んだドキュメントは、通常は書き込みから 1 秒以内に検索できるようになります。インデックスの refresh 頻度はデフォルトで 1 秒ですが、この設定はインデックスごとに変更できます。

## インデックスの refresh 間隔をデフォルトから変更する理由

refresh 操作は多くのリソースを消費します。データを新しいセグメントに移して検索可能にする処理には、CPU、メモリ、I/O (入出力) のリソースが必要です。そのため、refresh の回数を減らせば、そのぶんのリソースを他の処理に回せます。

ただし、refresh の頻度を下げると、新しくインデックスしたドキュメントが検索可能になるまでの待ち時間も長くなります。新しいデータをほぼリアルタイムで検索する必要があるユースケースでは、refresh の頻度を下げるのは適切ではないかもしれません。一方、データをインデックスしてから検索できるようになるまでの遅延を許容できるなら、refresh の頻度を下げることでリソースに余裕が生まれます。その結果、インデックスのスループットが上がり、インデックス処理が速くなる可能性があります。

## refresh 間隔を確認する

refresh 操作の頻度は、OpenSearch インデックスに設定された refresh 間隔で決まります。インデックスの refresh 間隔はデフォルトで 1 秒です。つまり、インデックスがアクティブであれば、1 秒ごとに refresh 操作が実行されます。過去 30 秒以内に 1 回以上の検索リクエストを受けたインデックスがアクティブとみなされます。

`sample_data` という名前のインデックスを使っているとすると、次の API コマンドを実行してこのインデックスの refresh 間隔を確認できます。

```
GET /sample_data/_settings/index.refresh_interval
```

この例では、`sample_data` インデックスの refresh 間隔は 1 秒です。

![](/images/optimize-refresh-interval/6e4f8471eed0.png)

refresh 間隔を手動で設定していない場合、この API 呼び出しは何も返さないことがあります。デフォルトの refresh 間隔は 1 秒ですが、手動で設定または変更しない限り、このプロパティは `_settings` API のレスポンスに含まれません。

## refresh 間隔を変更する

インデックスの refresh 間隔は `_settings` API で変更できます。次の例では、`sample_data` の refresh 間隔を 60 秒に設定しています。

```json
PUT /sample_data/_settings
{
    "index" : {
        "refresh_interval" : "60s"
    }
}
```

![](/images/optimize-refresh-interval/e72b71466211.png)

自動 refresh を無効にすることもできます。`"refresh_interval" : "-1"` を設定すると、自動 refresh はすべて無効になります。この場合、インデックスは手動で refresh する必要があります。

次の API 呼び出しの例は、`sample_data` インデックスの refresh を手動で実行します。

```
POST sample_data/_refresh
```

![](/images/optimize-refresh-interval/7b4ee6d847fd.png)

書き込みの多いワークロードを開始することが事前にわかっている場合は、開始前に自動 refresh を無効にし、完了後に手動で refresh を実行する方法もあります。たとえば、バッチ処理で毎日 OpenSearch に新しいデータを投入しているなら、バッチ処理の開始直前に自動 refresh を無効にしておくとよいでしょう。処理が終わったら、手動で refresh を実行します。

## まとめと関連リソース

新しいドキュメントが検索可能になるまでの速さと、refresh 操作にかかる CPU と I/O のコストとのバランスを取るようにデフォルトの refresh 間隔を変更すると、OpenSearch のパフォーマンスを向上できます。refresh 間隔を短くする (つまり refresh の頻度を上げる) と、インデックス後のドキュメントをより早く検索できるようになりますが、そのぶんリソースの使用量が増えます。

このトピックを記事ではなく動画で学びたい方は、YouTube 動画 [OpenSearch – How to change the refresh interval of an index](https://www.youtube.com/watch?v=8uyemEfgcY8) を参照してください。本記事は GitHub リポジトリ [OpenSearch_Refresh_Interval](https://github.com/ev2900/OpenSearch_Refresh_Interval) をもとにしています。
