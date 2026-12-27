---
title: "[翻訳] コンパスはどの方向を指しているのか"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "community"]
publication_name: "opensearch"
published: true
published_at: 2022-07-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/content-compass/

[前回の記事](https://opensearch.org/blog/intro/2022/05/tag-youre-it/) と同じく、今もフォーラムのスレッドにタグを付けています。目的は、どの分野のコンテンツを優先して作るべきかを見極めることです。データからはっきり分かったのは、OpenSearch と OpenSearch Dashboards 全般について、設定、トラブルシューティング、ドキュメントの資料がまだ足りていないということです (足りないと思うものがあれば、ぜひ [Issue を作成](https://github.com/opensearch-project/documentation-website/issues/new/choose) してください)。

これが分かるまでに必要だったのは、数行のコードと根気だけでした。私自身、OpenSearch Dashboards を使ってフォーラムのデータをいろいろな形で可視化するのを楽しんでいます。本記事では、その過程の一部を紹介し、皆さんにも役立ちそうな点を共有します。

## データの取り込み

私は OpenSearch をビジネスインテリジェンスの用途で使っています。インフラのさまざまなノードから絶えず流れてくるデータを扱うのではなく、定期的に受け取るデータをバッチ単位でローカルの OpenSearch インスタンスに取り込んで処理しています。

これは OpenSearch の「アドホック」な使い方と言えるかもしれません。こうした使い方をばかげていると思う人もいるかもしれませんが、私はそうは思いません。強力な検索機能を使わなくても、OpenSearch は優れた分析ツールです。主な理由は、Docker を使えば OpenSearch Dashboards 付きの OpenSearch クラスタを簡単に立ち上げられることです。

最初の課題はデータのインデックス作成でした。私は [スタンドアロンの Ruby アプリケーション](https://github.com/nateynateynate/csv2opensearch) を書きました。このアプリケーションは、1 行目にヘッダーを持つ CSV ファイルを読み込み、各行を JSON オブジェクトに変換し、Bulk API で各オブジェクトをインデックスに登録します ([opensearch-ruby](https://github.com/opensearch-project/opensearch-ruby) gem のメンテナーとコントリビューターの皆さんに感謝します)。私のプログラミングの腕前は大したものではありませんが、それでも難しい作業ではありませんでした。

ほどなくして、月次の集計に必要なデータをすべて表すオブジェクトがインデックスにそろいました。ところが、どこかがおかしいのです。以前に書いた記事が頭に浮かび、インデックスマッピングに関する大事な教訓を思い出しました。

## インデックスマッピングは重要

Stack Management でインデックスパターンを作成しようとしたところ、日時のフィールドが日時として認識されていないことに気づきました。これでは日付や時刻のフィルターを使った集計を可視化できないので、そのままにはできませんでした。最終的に使ったマッピングは次のとおりです。

```
{
  'mappings': {
    'properties': {
      'created_at': { "type": "date",
                      "format": "yyyy-MM-dd HH:mm:ss zzz" },
      'tag': { "type": "keyword" },
      'category_id': { "type": "keyword" },
      'title': { "type": "keyword" }
    }
  }
}
```

独自の日時フォーマットを作る必要がある場合のために補足すると、format フィールドは [DateTimeFormatter](https://docs.oracle.com/javase/8/docs/api/java/time/format/DateTimeFormatter.html) クラスの規則に従います。「Patterns for Formatting and Parsing」の節を参照してください。

今度はインデックスパターンを作成でき、データを確認できるようになりました。

## ポン! あなたがコンパスになりました

私たち全員がコンパスです。データの元になっているのはフォーラムのタグと参加状況で、これは文字どおりコミュニティ自身の活動そのものです。正しいマッピングでデータを読み込めたので、可視化は簡単でした。いくつか見ていきましょう。

私のお気に入りは **ヒートマップ** です。コンパスの役割を果たすものとして、とても役に立ちます。一方の軸にフォーラムの各カテゴリ、もう一方の軸に各タグを並べています。内容は簡単に読み取れました。作り始めてから完成するまで 10 分しかかかりませんでした。

![](/images/content-compass/96d9b3844d07.png)

ヒートマップと、フォーラムの実際のトピックを一覧表示するデータテーブルを組み合わせて、手始めのダッシュボードを作ったら便利だろうと考えました。そこで、数回クリックするだけでこの **データテーブル** を作りました。

![](/images/content-compass/de7d27ffb95b.png)

ヒートマップとデータテーブルを 1 つのダッシュボードにまとめると、予想以上に便利なものになりました。このダッシュボードを使えば、トピックをカテゴリとタグで簡単に絞り込めます。特定のトピックに狙いを定めるのに大いに役立つはずです。クエリを書く必要はなく、クリックしてドリルダウンするだけです。

![](/images/content-compass/5494e91badd8.png)

## 今後の予定

今後は、データの切り口を増やして分析を深めていく予定です。また、このコンパスを、コンテンツ作成に対するフィードバックと方向付けの仕組みとして取り入れていきます。フォーラムのカテゴリを見直し、構成を組み替えることでこの分析をさらに深められるかを検討する時期かもしれません。

それまでの間も、引き続き [コミュニティミーティング](https://www.meetup.com/opensearch/) に参加し、[フォーラム](https://forum.opensearch.org/) での議論にも加わってください。
