---
title: "[翻訳] クラスタメトリクスモニターでクラスタを監視する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "alerting", "monitoring"]
publication_name: "opensearch"
published: true
published_at: 2023-09-07
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/cluster-metrics-monitors-blog/

OpenSearch 1.3 で、Alerting プラグインにクラスタメトリクスモニターを追加しました。クラスタメトリクスモニターを使うと、よく使われる CAT API や cluster API をローカルクラスタに対して実行し、それらの API が返すメトリクスに基づいてアラートを生成できます。クラスタメトリクスモニターから呼び出せる API は以下のとおりです。

1. [_cluster/health](https://opensearch.org/docs/2.9/api-reference/cluster-health/)
2. [_cluster/stats](https://opensearch.org/docs/2.9/api-reference/cluster-stats/)
3. [_cluster/settings](https://opensearch.org/docs/2.9/api-reference/cluster-settings/)
4. [_nodes/stats](https://opensearch.org/docs/2.9/opensearch/popular-api/#get-node-statistics)
5. [_cat/indices](https://opensearch.org/docs/latest/opensearch/rest-api/cat/cat-indices/) (v2.9.0 で追加)
6. [_cat/pending_tasks](https://opensearch.org/docs/2.9/api-reference/cat/cat-pending-tasks/)
7. [_cat/recovery](https://opensearch.org/docs/2.9/api-reference/cat/cat-recovery/)
8. [_cat/shards](https://opensearch.org/docs/latest/opensearch/rest-api/cat/cat-shards/) (v2.9.0 で追加)
9. [_cat/snapshots](https://opensearch.org/docs/2.9/api-reference/cat/cat-snapshots/)
10. [_cat/tasks](https://opensearch.org/docs/2.9/api-reference/cat/cat-tasks/)

本記事では、このモニタータイプのよくあるユースケースとして [CPU 使用率の監視](#クラスタの-cpu-使用率を監視する) と [JVM メモリプレッシャーの監視](#クラスタの-jvm-メモリプレッシャーを監視する) の 2 つを順に説明します。あわせて、新たにサポートされた `_cat/indices` API と `_cat/shards` API のユースケースも紹介します。

## クラスタの CPU 使用率を監視する

`_cluster/stats` API を呼び出すクラスタメトリクスモニターを作成すると、クラスタの CPU 使用率が一定のしきい値に達したときにアラートを受け取れます。CPU 使用率が 60% 以上になったときにアラートを生成するには、以下の手順で行います。

1. 上部のメニューから **OpenSearch Plugins** > **Alerting** を選択します。
2. **Monitors** タブで **Create monitor** を選択します。
3. **Per cluster metrics monitor** オプションを選択します。ここでは説明のため、**Schedule** の設定をデフォルト値のままにして、このモニターを 1 分ごとに実行します。
4. **Query** > **Request type** で **Cluster stats** を選択します。レスポンスのプレビューから、このクラスタの現在の CPU 使用率が 0% であることがわかります。

![](/images/cluster-metrics-monitors-blog/fc9a41ba72be.png)

5. CPU 使用率と目的のしきい値を比較するトリガー条件を設定します。

```
ctx.results[0].nodes.process.cpu.percent >= 60
```

この例では、クラスタの現在の CPU 使用率が `0%` なので、トリガー条件のレスポンスは `false` になります。

![Configuring a trigger](/images/cluster-metrics-monitors-blog/f6153c530f5d.png)

6. 必要に応じて通知アクションを設定します。この例では説明のためにダミーのチャネルを使っています。

   ![Configuring notifications](/images/cluster-metrics-monitors-blog/f6153c530f5d.png)

   この例のように、通知メッセージに `ctx.results.0.nodes.process.cpu.percent` を含めると CPU 使用率を出力できます。

```
The current CPU usage for the cluster is {{ctx.results.0.nodes.process.cpu.percent}}%`.

Monitor {{ctx.monitor.name}} just entered alert status. Please investigate the issue.
- Trigger: {{ctx.trigger.name}}
- Severity: {{ctx.trigger.severity}}
- Period start: {{ctx.periodStart}}
- Period end: {{ctx.periodEnd}}
```

7. **Create** を選択すると、モニターが作成されます。

## クラスタの JVM メモリプレッシャーを監視する

`_cluster/stats` API を使って、クラスタの JVM メモリプレッシャーが一定のしきい値に達したときにアラートを受け取ることもできます。ここでは、JVM メモリプレッシャーが 75% 以上になったときにアラートを生成するとします。`_cluster/stats` API はヒープの使用率を返さず、`heap_used_in_bytes` と `heap_max_in_bytes` を返します。そのため、この例ではトリガー条件の書き方について CPU の例より少し踏み込んだ理解が必要です。

1. 上部のメニューから **OpenSearch Plugins** > **Alerting** を選択します。
2. **Monitors** タブで **Create monitor** を選択します。
3. **Per cluster metrics monitor** オプションを選択します。ここでは説明のため、**Schedule** の設定をデフォルト値のままにして、このモニターを 1 分ごとに実行します。
4. **Query** > **Request type** で **Cluster stats** を選択します。レスポンスのプレビューから、現在の `heap_max_in_bytes` が `536870912`、`heap_used_in_bytes` が `96278576` であることがわかります。使用量は最大値の約 17.93% です。

![](/images/cluster-metrics-monitors-blog/a77514f3eddc.png)

5. JVM メモリプレッシャーの割合を計算し、目的のしきい値と比較するトリガー条件を設定します。

```
ctx.results[0].nodes.jvm.mem.heap_used_in_bytes / ctx.results[0].nodes.jvm.mem.heap_max_in_bytes >= 0.75
```

6. 必要に応じて通知アクションを設定します。この例では説明のためにダミーのチャネルを使っています。

   ![Configuring notifications](/images/cluster-metrics-monitors-blog/4b7515c82399.png)

   現時点の Mustache テンプレートでは計算ができません。ただし、現在の `heap_used_in_bytes` と `heap_max_in_bytes` をメッセージに出力することはできます。

```
JVM memory pressure breached 75%.
{{ctx.results.0.nodes.jvm.mem.heap_used_in_bytes}} bytes used of {{ctx.results.0.nodes.jvm.mem.heap_max_in_bytes}} total bytes available.

Monitor {{ctx.monitor.name}} just entered alert status. Please investigate the issue.
- Trigger: {{ctx.trigger.name}}
- Severity: {{ctx.trigger.severity}}
- Period start: {{ctx.periodStart}}
- Period end: {{ctx.periodEnd}}
```

7. **Create** を選択すると、モニターが作成されます。

## `_cat/indices` と `_cat/shards` のレスポンスを監視する

OpenSearch 2.9 のリリースで、クラスタメトリクスモニターから `_cat/indices` API と `_cat/shards` API を呼び出せるようになりました。これらの API は、それぞれインデックスの一覧とシャードの一覧を返します。以下に、API が返した一覧を順に調べ、目的の条件に一致する要素があるかを確認するトリガー条件の例を示します。

### `_cat/indices`

このトリガー条件の例は、API のレスポンスに `red` のインデックスが含まれているときにアラートを生成します。

![](/images/cluster-metrics-monitors-blog/f9980f118dd4.png)

トリガー条件は以下のように設定します。

```
for (int i = 0; i < ctx.results[0].indices.size(); ++i)
  if (ctx.results[0].indices[i].health == "red") return true
```

**Action** で、トリガー条件を満たしたときに送信するメッセージを設定できます。

![](/images/cluster-metrics-monitors-blog/481419335f00.png)

以下の Mustache テンプレートを使うと、API 呼び出しが返したインデックス一覧の各要素を、それぞれの情報とともに出力できます。

```
Some indices are "red."
{{#ctx.results.0.indices}}
- {{index}}     health: {{health}}
{{/ctx.results.0.indices}}

Monitor {{ctx.monitor.name}} just entered alert status. Please investigate the issue.
  - Trigger: {{ctx.trigger.name}}
  - Severity: {{ctx.trigger.severity}}
  - Period start: {{ctx.periodStart}}
  - Period end: {{ctx.periodEnd}}
```

現時点の Mustache テンプレートは条件文をサポートしていません。そのため、`health` の値が `red` のインデックスだけを出力するようにテンプレートを設定することはできず、返されたすべてのインデックスが出力されます。

### `_cat/shards`

このトリガー条件の例は、API のレスポンスに `UNASSIGNED` のシャードが含まれているときにアラートを生成します。

![](/images/cluster-metrics-monitors-blog/c96acb8fe4c0.png)

トリガー条件は以下のように設定します。

```
for (int i = 0; i < ctx.results[0].shards.size(); ++i)
  if (ctx.results[0].shards[i].state == "UNASSIGNED") return true
```

**Action** で、トリガー条件を満たしたときに送信するメッセージを設定できます。

![](/images/cluster-metrics-monitors-blog/172eb7f66d1c.png)

以下の Mustache テンプレートを使うと、API 呼び出しが返したシャード一覧の各要素を、それぞれの情報とともに出力できます。

```
Some shards are "UNASSIGNED."
{{#ctx.results.0.shards}}
- {{index}}     shard #{{shard}} ({{primaryOrReplica}}) state: {{state}}
{{/ctx.results.0.shards}}

Monitor {{ctx.monitor.name}} just entered alert status. Please investigate the issue.
  - Trigger: {{ctx.trigger.name}}
  - Severity: {{ctx.trigger.severity}}
  - Period start: {{ctx.periodStart}}
  - Period end: {{ctx.periodEnd}}
```

現時点の Mustache テンプレートは条件文をサポートしていません。そのため、`state` の値が `UNASSIGNED` のシャードだけを出力するようにテンプレートを設定することはできず、返されたすべてのシャードが出力されます。

---

## 次のステップ

クラスタメトリクスモニターと Alerting プラグインの詳細は、[クラスタメトリクスモニターのドキュメント](https://opensearch.org/docs/latest/observing-your-data/alerting/monitors/#create-cluster-metrics-monitor) を参照してください。

クラスタメトリクスモニターについてのフィードバックや機能改善の要望があれば、GitHub リポジトリに [Issue](https://github.com/opensearch-project/alerting/issues/new/choose) を作成してください。
