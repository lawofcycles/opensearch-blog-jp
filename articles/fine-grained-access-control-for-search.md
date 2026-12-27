---
title: "[翻訳] 検索アプリケーションでのきめ細かなアクセスコントロールの活用"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "opendistro"]
publication_name: "opensearch"
published: true
published_at: 2020-10-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/fine-grained-access-control-for-search/

:::message alert
この記事は、OpenSearch の前身プロジェクトである *Open Distro for Elasticsearch* のブログから移行したものです。記事の情報は最新ではない、または正確ではない可能性があります。
:::

Open Distro for Elasticsearch には、充実したアクセスコントロール機能が標準で組み込まれています。アクセスコントロールは機密情報へのアクセスを防ぐためのものですが、Open Distro for Elasticsearch を検索基盤とするアプリケーションを作るときにも役立ちます。本記事ではこの使い方を少し掘り下げます。

![](/images/fine-grained-access-control-for-search/6df1cbd269d5.png)

アプリケーションが標準的な HTTP エンドポイントでエンドユーザーにデータを提供しているとします。ユーザーが Web ページを開くと、クライアント側の JavaScript が特定の種類のデータを求めてアプリケーションのエンドポイントに HTTP リクエストを送ります。データがクライアント側の JavaScript に返され、ブラウザがそれを画面に描画します。サーバー側のコードは HTTP のルートとパラメータを少し処理し、その内容に基づいて Elasticsearch にリクエストを送り、返ってきた結果をクライアント側の JavaScript で扱いやすい形に加工します。ごく一般的な構成です。

アプリケーションがある程度複雑になると、似たようなコードが繰り返し現れることに気づくでしょう。HTTP リクエストを受け取り、処理し、Elasticsearch に問い合わせ、結果を返すという、細かい違いがあるだけのほぼ同じメソッドを何度も書くことになります。書いていて退屈なだけでなく、コードベースが大きくなり保守も難しくなります。では、ここに *アクセスコントロール* はどう関わるのでしょうか。

リクエストの種類ごとに使う Open Distro for Elasticsearch のユーザーを変えると、返されるデータを変えられます。ここでは商品を表すドキュメントを例にします。このドキュメントには、価格、色、素材、説明といった公開用のフィールドだけでなく、原価、仕入先、販売実績といった非公開のフィールドも含まれます。従業員は専用のログインを経由してすべての情報を見る必要があり、顧客には公開情報だけを見せたいとします。もちろん、それぞれに対してよく似たサーバーコードを書き、Query DSL の `_source` を変え、大量のロジックを作り直すこともできます。一方で、この処理を Open Distro に任せれば、どのフィールドを見せるかを一元的に管理できるようになります。

次の例を見てみましょう。Kibana の Dev Tools (`<yourhost>:<yourport>/app/dev_tools#/console`) で以下のクエリを実行し、`ecommerce-items` インデックスに商品を 1 件追加します。

```
PUT ecommerce-items/_doc/brown-mug
{
    "title": "Brown Mug",
    "description": "This mug features a large handle and a marbled, brown ceramic design.",
    "price" : 5.99,
    "private" : {
        "cost" : 1,
        "supplier" : "Mug World"
     }
}
```

どのような場合でも、顧客には `private` オブジェクトの中身を一切見せたくありません。これを Open Distro に組み込まれたアクセスコントロール機能で実現します。

## ユーザーとロールの作成

まず Kibana でユーザーを作成します。このユーザーはアプリケーションが公開情報を返すときに使うので、名前は `public-item-user` とします。サイドメニューから **Security** を選び、サブメニューの **Internal users** をクリックします。次に **Create internal user** ボタンをクリックすると、`<yourhost>:<yourport>/app/opendistro_security#/users/create` に移動します。

「Credentials」の見出しの下で、ユーザー名に `public-item-user` を入力し、パスワードを確認用と合わせて 2 回入力します。最後に **Create** ボタンをクリックします。この時点でユーザーは作成されましたが、Open Distro では何の操作もできません。使えるようにするには、ロールを作成して割り当てる必要があります。

サイドメニューから再び **Security** を選び、サブメニューの **Roles** を開いて **Create role** ボタンをクリックします。`<yourhost>:<yourport>/app/opendistro_security#/roles/create` に移動するはずです。「Name」の見出しの下にある「Name」テキストボックスに `public-item-viewer` を入力します。続いて「Index Permissions」の見出しの下で、「Index」フィールドに `ecommerce-items` を、「Index Permissions」フィールドに `indices:data/read/search` を追加します。最後に「Field level security」の見出しの下にある「Exclude」フィールドに `private` を入力します。ここまで終わったら、画面の一番下にある **Create** ボタンをクリックします。

先に進む前に、なぜこの場面で `indices:data/read/search` が適切な権限なのかを確認しておきます。この権限を持つロールのユーザーは、ドキュメントを検索できますが、変更はできません。「Index Permissions」ボックスの候補をスクロールすると、`crud` や `search` といった項目があることに気づくかもしれません。これらはパーミッショングループです。パーミッショングループは、よく使う権限をまとめて簡単に指定できるようにしたものです。ここでパーミッショングループを使うこともできますが、その場合は必要以上に多くの権限を与えることになります。そのため、ここではできることがごく限られた、範囲の狭い権限を使います (この点は後で改めて説明します)。

この時点で、ユーザー `public-item-user` とロール `public-item-viewer` はできましたが、両者はまだ結び付いていません。Open Distro では、この結び付けを *マッピング* と呼びます。ロールをユーザーにマッピングするには、再び **Security** に戻って **Roles** を選び、作成したロール (`public-item-viewer`) を探してクリックします (検索ボックスを使う必要があるかもしれません)。`<yourhost>:<yourport>/app/opendistro_security#/roles/view/public-item-viewer` に移動するはずです。次に **Mapped Users** タブを開きます。一覧は空なので、**Map users** をクリックします。URL は `<yourhost>:<yourport>/app/opendistro_security#/roles/edit/public-item-viewer/mapuser` になります。「Internal users」の見出しの下にある「Internal users」フィールドで `public-item-user` を選び、**Map** をクリックします。

これで、ユーザー `public-item-user` はロール `public-item-viewer` が持つすべての権限を持つようになりました。ブラウザのプライベートウィンドウ (シークレットウィンドウ) で Kibana を開いて試してみましょう。こうすると 2 つのユーザーで同時にログインできます。Dev Tools (`<yourhost>:<yourport>/app/dev_tools#/console`) を開き、以下のクエリを入力します。

```
GET /ecommerce-items/_search
{
  "query": {
    "match" : {
      "title": "brown"
    }
  }
}
```

結果は次のようになります。

```
{
    ...,
    "hits" : [
        {
        "_index" : "ecommerce-items",
        "_type" : "_doc",
        "_id" : "brown-mug",
        "_score" : 0.13353139,
        "_source" : {
            "title" : "Brown Mug",
                "description" : "This mug features a large handle and a marbled, brown ceramic design.",
                "price" : 5.99
            }
        }
    ]
}
```

`private` オブジェクトが消えていることがわかります。作成したユーザーとロールによって、このデータが結果から除外されました。

もう 1 点補足します。ここで設定したロールは、この特定のインデックスに *だけ* アクセスできるようにしてあります。つまり、何らかのミスや偶然でこれらのユーザーの認証情報が漏れたり、アプリケーションのバグで別のインデックスを指定できてしまったりしても、被害を防げます。クエリの実行時にアクセスコントロールが拒否するので、Open Distro が管理する他のインデックスの情報が漏えいするおそれはありません。これは最小権限の原則を実装したものと考えることができます。

アプリケーションの従業員向けセクションのルートを用意するには、すべての情報を見る権限を持つ `private-item-viewer` というロールを作成します。手順は上と同じですが、「Field level security」セクションで `private` を除外する手順だけを省きます。次に `private-item-user` というユーザーを作成し、ロール `private-item-viewer` を割り当てます。従業員向けのバックエンドへのリクエストはすべてこのユーザーで実行するので、従業員は `private` オブジェクト内のすべてのフィールドにアクセスできます。

## アプリケーション、ユーザーとロール、検索の全体像

アプリケーション側では、ルートごとに異なる情報を返すための最小限の抽象化を用意するだけで済みます。非公開情報を見る必要がある従業員向けの認証付きルートでは、クエリの組み立て、リクエスト、シリアライズとデシリアライズ、描画のコードをすべて公開用ルートと共通にできます。後でデータが変わり、ドキュメントの別の部分を含めたり除外したりしたくなっても、コードを修正する必要はありません。ロールを変更すれば、アプリケーションは指定したフィールドだけを返すようになります。

![](/images/fine-grained-access-control-for-search/1a636683eb0d.png)

## まとめ

Open Distro for Elasticsearch のアクセスコントロール機能を使うと、同じインデックスから状況に応じて異なるデータを返すアプリケーションを、より少ないコードで実装できます。ここで紹介したパターンでは、データの可視性を管理する責任がアプリケーションから検索エンジンに移ります。これによりアプリケーションをシンプルに保てるうえ、データレベルのアクセスをコードを書かずに一元管理できます。

このパターンは他の多くの場面にも応用できます。たとえば、2 つのグループのどちらにとっても機密性の高い部分を含むドキュメントがあり、どちらのグループにもドキュメント全体は見せられないとします。さらに、セキュリティやコンプライアンス上の理由でドキュメント全体を見る必要がある別のグループもいるとします。この場合も同じクエリのまま、ユーザー、ロール、権限を組み合わせる同じパターンで、グループごとに見えるデータを変えられます。ただ、この話はまた別の機会にします。
