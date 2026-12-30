---
title: "[翻訳] Index Management UI の機能強化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "indexmanagement"]
publication_name: "opensearch"
published: true
published_at: 2023-03-03
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/admin-panels-for-index-operations/

OpenSearch のインデックス、エイリアス、テンプレートを API だけで管理するのは手間がかかります。操作ごとに制約があるうえ、インデックスへのエイリアスの追加や、名前を指定したインデックステンプレートのシミュレーションのように、複数のリソースを関連付ける作業も必要になるからです。OpenSearch Dashboards v2.5 では Index Management UI が強化され、こうしたクラスタ操作を大幅に簡単に行えるようになりました。

## ネストしたツリーを編集できるインデックスマッピングのビジュアルエディタ

インデックスマッピングは何層にもネストしたプロパティを持つため、JSON だけで組み立てるのは大変です。この作業を簡単にするため、以下の画像のように、ネストしたプロパティを編集できるビジュアルエディタを用意しました。操作ボタンを選択してプロパティを追加し、JSON エディタに切り替えると、マッピングが実際にどうなるかを確認できます。

![](/images/admin-panels-for-index-operations/c805b3bc34cc.png)

## インデックス名からインデックスをシミュレーションする

既存のテンプレートが適用されたとき、インデックスが最終的にどのような設定になるかを事前に把握するのは困難です。この問題を解決するため、以下の画像のように、インデックス名を変更するたびに OpenSearch がその名前とテンプレートの照合を試みるようにしました。OpenSearch はユーザーが手動で入力した内容と、一致したテンプレートの内容をマージします。画面に表示された内容が、そのまま作成されるインデックスになります。

![](/images/admin-panels-for-index-operations/179ddb52d124.png)

## JSON エディタと diff モードによる設定の編集

新しい Index Management UI には、ビジュアルエディタと JSON エディタがあります。ビジュアルエディタで扱えないフィールドを設定したいときは、JSON エディタを使います。さらに、以下の画像のように、エディタには `diff` モードも用意しました。既存のインデックスを変更前の状態と比較して差分を確認できるので、設定ミスを防げます。

![](/images/admin-panels-for-index-operations/038493dec044.png)

### ワンクリックでインデックスのエイリアスを管理する

あるインデックスにどのエイリアスが付いているかは API で簡単に調べられますが、あるエイリアスがいくつのインデックスを指しているかを API で確認するのは手間がかかります。**Aliases** ページでは、インデックスをエイリアスごとにグループ化して表示するので、この情報をすぐに確認できます。Index Management UI を使うと、エイリアスへのインデックスの追加や切り離しも簡単になります。エイリアスアクションは自動で生成されるため、エイリアス配下のインデックスを追加・削除するためのエイリアスアクションを自分で組み立てる必要はありません。インデックス名を手入力することによるミスも防げます。

![](/images/admin-panels-for-index-operations/da4d55c404ef.png)

## reindex 操作の流れを簡単にする

以下の画像のように、ドロップダウンメニューから移行元と移行先のインデックス、エイリアス、データストリームを選択できます。また、移行先インデックスを作成する画面も追加しました。この画面では移行元の設定とマッピングをそのまま取り込めます。

![](/images/admin-panels-for-index-operations/c7c77e3db9ea.png)

## インデックスの Shrink 操作

**Shrink index** 操作は、既存のインデックスのプライマリシャード数を減らして、新しいインデックスを作成する操作です。

インデックスを Shrink するには、**Indices** ページでインデックスを選択し、**Actions** メニューから **Shrink** アクションを選択します。以下の画像のような Shrink index ページが開きます。

![](/images/admin-panels-for-index-operations/1120b581d807.jpg)

一度に Shrink できるインデックスは 1 つだけで、データストリームのインデックスは Shrink できません。**Indices** ページで複数のインデックスを選択した場合や、データストリームのバッキングインデックスを選択した場合は、**Shrink** オプションが無効になります。

インデックスを Shrink する前に、インデックスが以下のどちらの状態にも該当しないことを確認してください。

- インデックスのヘルスステータスが red である
- インデックスのプライマリシャードが 1 つしかない

インデックスがどちらかの状態に該当する場合、以下の画像のように **Shrink index** ページにエラーメッセージが表示され、**Shrink** ボタンが無効になります。

![](/images/admin-panels-for-index-operations/a262846afabd.jpg)

![](/images/admin-panels-for-index-operations/8910bfb53556.jpg)

**Shrink index** 操作を実行するには、いくつかの前提条件を満たす必要があります。移行元インデックスが条件を満たしていない場合は、**Shrink index** ページにエラーメッセージが表示されます。

まず、移行元インデックスで書き込み操作をブロックする必要があります。つまり、移行元インデックスの `index.blocks.write` 設定を `true` にします。書き込みがブロックされていない場合は、以下の画像のように **Block write operations** ボタンを選択すると、`index.blocks.write` 設定が `true` になります。

![](/images/admin-panels-for-index-operations/51e3ff606f93.jpg)

移行元インデックスはオープン状態である必要もあります。移行元インデックスがクローズされていると、Shrink 操作は失敗します。以下の画像のように、**Open** ボタンを選択するとインデックスをオープンできます。オープンの完了までには時間がかかることがあり、その間インデックスのヘルスステータスは red になります。

![](/images/admin-panels-for-index-operations/783e3713a226.jpg)

さらに、移行元インデックスのすべてのシャードについて、それぞれのコピーが 1 つずつ同じノード上に存在している必要があります。各シャードのコピーを 1 つのノードに手動で移動するか、シャード割り当てフィルタを使って移動します。ただし、クラスタのデータノードが 1 つだけの場合や、移行元インデックスのレプリカ数がデータノード数から 1 を引いた値と等しい場合は、この作業は不要です。これらの場合は、移行元インデックスのすべてのシャードのコピーが必ず同じノード上に存在するからです。すべてのシャードのコピーが同じノード上にない場合は、移行元インデックスの `index.routing.allocation.require._name` 設定を更新すると、シャードを自動的に 1 つのノードへ移動できます。

この設定は、以下の画像のように移行元インデックスの詳細ページで更新できます。

![](/images/admin-panels-for-index-operations/a7bd7dfe3319.jpg)

または、`Dev Tools` で以下のリクエストを送信します。

```json
PUT test-1/_settings
{
"index.routing.allocation.require._name":"node1"
}
```

すべての前提条件を満たしたら、**Shrink index** ページの入力フォームに必要事項を入力します。以下の画像のように、Shrink 後の新しいインデックスの名前、プライマリシャード数、レプリカ数を指定します。新しいエイリアスを指定したり、既存のエイリアスを選択したりして、新しいインデックスに付けることもできます。

![](/images/admin-panels-for-index-operations/a7741e366b7b.jpg)

指定した設定はすべて、**Advanced settings** セクションの JSON エディタにも表示されます。JSON エディタでは、新しいインデックスに追加のインデックス設定を指定することもできます。たとえば、以下の画像のように `index.routing.allocation.require._name` と `index.blocks.write` の両方を `null` に設定できます。こうすると、移行元インデックスからコピーされた割り当て要件と書き込みブロックが解除されます。

![](/images/admin-panels-for-index-operations/354fc7122c1d.jpg)

新しいインデックスの設定をすべて指定したら、**Shrink** ボタンを選択して Shrink 操作を開始します。以下の画像のように、Shrink 操作が正常に開始されたことを示す通知が表示されます。

![](/images/admin-panels-for-index-operations/ef048d1e70d3.jpg)

Shrink 操作が完了すると、以下の画像のように、移行元インデックスの Shrink が正常に完了したことを示す新しい通知が表示されます。完了までには数分から数時間かかることがあります。

![](/images/admin-panels-for-index-operations/23c1cab0213b.jpg)

## インデックスのオープンとクローズ

データストリームのバッキングインデックスを除き、複数のインデックスを選択してまとめてオープン・クローズできます。

古いインデックスを読み取りや検索に使わなくなったものの、削除はしたくない場合は、**Close** 操作でインデックスをクローズできます。クローズしたインデックスはデータを保持したまま、クラスタにわずかなオーバーヘッドしかかけません。また、既存のインデックスに新しいアナライザーを追加するときは、インデックスをクローズしてからアナライザーを定義し、その後インデックスをオープンする必要があります。クローズしたインデックスは読み取りも書き込みもできなくなるため、以下の画像のように、操作の確認として「close」という単語を入力する必要があります。

![](/images/admin-panels-for-index-operations/61472008e933.jpg)

以下の画像のように、すでにオープンしているインデックスが含まれていても、複数のインデックスを選択してオープンできます。

![](/images/admin-panels-for-index-operations/b14683254ffb.jpg)

## インデックスの Split

インデックスの Split を選択すると、そのインデックスの状態がチェックされます。インデックスを Split できない状態であれば、Split の準備として実行できる操作が表示されます。また、Split 後に指定できるシャード数の一覧も表示されるので、シャード数を手動で計算する必要はありません。そのうえで、レプリカ数を指定し、新しいインデックスを既存のエイリアスに関連付けるか、新しいエイリアスを使うかを選べます。以下の画像のように、JSON エディタで追加のインデックス設定を指定することもできます。

![](/images/admin-panels-for-index-operations/845f1fc15a52.jpg)

![](/images/admin-panels-for-index-operations/b7653c46c67b.jpg)

## 今後の予定

新しいインデックス管理機能は [OpenSearch Playground](https://playground.opensearch.org/app/opensearch_index_management_dashboards#/indices) で試せます。今後は、データストリームやメトリクスの監視などに対応した Index Management UI の機能も追加でリリースする予定です。フィードバックや提案があれば、[OpenSearch フォーラム](https://forum.opensearch.org/) にお寄せください。

## 参考資料

- ブログ記事 [OpenSearch 2.5 is live!](https://opensearch.org/blog/opensearch-2-5-is-live/)
