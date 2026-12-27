---
title: "[翻訳] レシピをベクトルに: OpenSearch でハイブリッド検索アプリを構築する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "hybridsearch", "cohere", "embedding"]
publication_name: "opensearch"
published: true
published_at: 2025-05-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/recipes-to-vectors-building-a-hybrid-search-app-with-opensearch/

OpenSearch をベクトルデータベースとしても使えるのか、と考えたことはありませんか。結論から言うと、十分に使えます。モダンな検索体験を作りたい場合も、ハイブリッド検索を試したい場合も、単に埋め込みに興味がある場合も、OpenSearch を使えば従来の関連度スコアリングとセマンティックな理解を意外なほど簡単に組み合わせられます。本記事では、Kaggle で公開されている実際のレシピデータセットを使い、ベクトル検索とハイブリッド検索を実装する方法を、すべて自分で制御できる形で 1 ステップずつ説明します。

## 手を動かしながら読む

本記事のコードはすべて [GitHub](https://github.com/BigDataBoutique/opensearch-semantic-search-tutorial) で公開しています。実際に試すには以下が必要です。

- Kaggle のアカウントと API トークン
- Cohere のアカウントと API トークン
- OpenSearch 2.17 のクラスター。[AWS](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/gsg.html) で簡単に構築できます。

## データセットを選ぶ

データセットは、すでに OpenSearch に格納されていることもあれば、別のデータベースにあることも、まだ作っていないこともあるでしょう。本記事では、Kaggle で公開されている**レシピ**のデータセットを使います。扱う列は以下のとおりです。

- *Name*: 検索の主要な識別子です。セマンティック検索の対象としても面白い列です。
- *DatePublished*: フィルタリングや並べ替えに使えます。
- *AuthorName*: これも検索やフィルタリングに使える列です。
- *TotalTime*: 調理時間の長いレシピや短いレシピを絞り込むのに使えます。
- *Ingredients*: キーワード検索に向いていますが、材料をセマンティックに検索することもしたい列です。
- *RecipeCategory*: 分類やフィルタリングに使えます。

### このデータセットを選んだ理由

このデータセットには構造化データと非構造化データの両方が含まれているため、キーワード検索とセマンティック検索の例として適しています。公開日、材料、カテゴリといった列は従来のフィルタリングやキーワード検索に向いており、調理手順は長いテキストなのでセマンティック検索を試すのに使えます。もう 1 つの理由は、データがすでにきれいに整っていて、前処理がほとんど要らないことです。実際のプロジェクトでは、データがここまで整っていることは少なく、使う前に追加の作業が必要になる場合があります。どの程度のクレンジングが必要かはデータとユースケースによって変わるので、データセットを準備するときはその点を念頭に置いてください。

## 埋め込みモデルを選ぶ

データセットが決まったら、次はテキストをベクトルに変換する埋め込みモデルを選びます。この選択は検索品質とシステムのパフォーマンスの両方に影響するので、料金、対応言語、入力サイズの上限、出力ベクトルのサイズを検討することが大切です。どれを重視すべきかは、テキストの複雑さと長さによって決まります。たとえば、入力上限の大きいモデルは長いドキュメントに向いています。また、次元数の大きいベクトルは検索精度を高められますが、ストレージと処理能力をより多く必要とします。

既存のモデルが特定の分野や専門用語を十分に理解できない場合は、埋め込みモデルのファインチューニングが必要になることもあります。汎用モデルでは重要な細部を捉えきれない技術文書、医療文書、法律文書などで有効です。ただし、ファインチューニングには数千から数十万件のラベル付きデータと、追加の学習コストがかかります。ファインチューニングに着手する前に、まず事前学習済みモデルを自分のデータでベンチマークするのが無難です。

本チュートリアルでは Cohere の `embed-english-v3` モデルを使います。テキストが英語であることと、Cohere がテスト用の無料トークンを提供していて手軽に試せることが理由です。

## インデックスを準備する

OpenSearch はデータの取り込み時にマッピングを自動で推定できますが、不整合を防いでパフォーマンスを最適に保つため、通常はマッピングを事前に定義しておくのがよいでしょう。

特にセマンティック検索でベクトルフィールドを使う場合は、マッピングを明示し、いくつか特別なプロパティを含める必要があります。今回のデータセットのマッピングは以下のとおりです。

```
PUT /recipes
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "DatePublished": {
        "type": "date"
      },
      "Name": {
        "type": "text",
        "fields": {
          "keyword": { "type": "keyword" }}
      },
...
      "RecipeCategory": {
        "type": "keyword"
      },
      "RecipeInstructions": {
        "type": "text"
      },
      "embedding": {
        "type": "knn_vector",
        "dimension": 1024
      }
    }
  }
}
```

ほとんどは見慣れた内容だと思いますが、OpenSearch とセマンティック検索に固有のいくつかのフィールドを詳しく見ていきます。

### インデックス設定を理解する

まず `settings` フィールドを見てみましょう。このフィールドは、OpenSearch がインデックスをどう保存・管理するかについて、インデックス単位の設定を指定します。OpenSearch の [k-NN プラグイン](https://github.com/opensearch-project/k-NN)とセマンティック検索を有効にするのもこのフィールドです。

最も基本的な設定は以下のとおりです。

```
  "settings": {
    "index.knn": true,
  }
```

- `index.knn: true`: k-NN の実装はプラグインとして提供されています。ほとんどの環境ではプラグイン自体はデフォルトで有効ですが、インデックスで k-NN プラグインを使うにはこの設定を指定する必要があります。
- `index.knn.algo_param.ef_construction`: HNSW グラフの各ノードが持つ双方向リンクの数を制御します。目安として、値を大きくすると再現率が上がりますが、メモリ使用量も増えます。
- `index.knn.algo_param.m`: HNSW インデックスの構築時に考慮する近傍の数を定義します。目安として、値を大きくすると検索精度が上がりますが、インデックス作成が遅くなります。

:::message
訳注: OpenSearch のドキュメントでは、`ef_construction` は HNSW グラフ構築時に使う候補リスト (dynamic list) のサイズで、値を大きくするとグラフの精度が上がる代わりにインデックス作成が遅くなります。`m` は各ノードに作成する双方向リンクの数で、メモリ使用量に大きく影響します。原文ではこの 2 項目の説明が入れ替わっています。
:::

- `index.knn.algo_param.ef_search`: HNSW インデックスに対する k-NN クエリの精度を制御します。目安として、値を大きくすると精度が上がりますが、検索が遅くなります。
- `index.knn.space_type`: ベクトル間の距離の計算に使うデフォルトのベクトル空間です。よく使われるのは `l2 space` (ユークリッド距離) と `cosinesimil` (コサイン類似度) の 2 つです。目安として、セマンティック検索やレコメンデーションにはコサイン類似度が適していることが多く、画像の類似検出や顔認識などにはユークリッド距離の方が向いていることが多いです。

次に、セマンティック検索用のベクトル埋め込みを格納する `RecipeInstructions_embedding` フィールドを見てみましょう。デフォルトで指定が必須なのは以下の 2 つだけです。

- `type: "knn_vector"`: このフィールドがベクトルフィールドであることを OpenSearch に伝えます。
- `dimension: 1024`: ベクトルのサイズです。通常は使用する埋め込みモデルによって決まります。今回の `embed-english-v3` は 1,024 個の値を持つベクトルを生成します。

OpenSearch では、インデックス作成の[エンジンとメソッド、スペースタイプ](https://opensearch.org/docs/latest/field-types/supported-field-types/knn-methods-engines/)や[量子化](https://opensearch.org/docs/latest/field-types/supported-field-types/knn-memory-optimized/)を変更するオプションも多数用意されています。これらを使うとインデックスの構造とパフォーマンスを要件に合わせて調整できますが、今回のデモではデフォルト設定で十分です。

## データを準備する

### 埋め込み用テキストの構築

**埋め込み用テキストの構築** (embedding construction) とは、埋め込みモデルに渡すために、**最も意味があり情報量の多いテキスト表現**を組み立てる処理のことです。目的は、ドキュメント、レコード、エンティティの意味の核心を捉えた文字列を作ることです。それによって、ベクトル検索、検索結果の取得、分類といった後段のタスクの関連性と有効性が高まります。

よく使われる方法の 1 つが**チャンク分割**です。長いテキストを、トークン上限に収まるよう一部が重なり合う小さな断片に分割します。ただし、埋め込み用テキストの構築には、意味を最大限明確にするために**複数のフィールドを結合する、テキストに情報を補う、テキストをクレンジングして整形し直す**といった方法もあります。

ここではすべての手法を詳しくは説明しません。深く知りたい場合は [RAG Techniques リポジトリ](https://github.com/NirDiamant/RAG_Techniques/tree/main)を参照してください。チャンク分割と埋め込みの戦略について優れた資料がまとまっています。実際には、埋め込み用テキストの構築方法をいろいろ試すことで、検索品質が大きく変わることがあります。

本チュートリアルのレシピには、セマンティック検索にとって重要な情報がいくつか含まれています。レシピ名、材料の一覧、調理手順です。これらのフィールドは比較的短く、重要度も同程度なので、最適な結果を得るために 1 つの整形済みテキストにまとめ、ひとまとまりとして埋め込みます。

### 埋め込み

テキスト表現の準備ができたら、選んだ埋め込みモデルで埋め込みを生成します。この処理の目的は、前のステップで準備したテキストの意味を捉えた埋め込みベクトルを生成して各ドキュメントに付与し、インデックス作成後に検索できるようにすることです。

そのためには、埋め込みモデルのプロバイダーの API トークンか、Amazon Bedrock などの AI プラットフォームへの接続が必要です。なお、ほとんどのプロバイダーは、リアルタイムの埋め込みより[バッチでの埋め込み](https://docs.cohere.com/v2/docs/embed-jobs-api)の方を大幅に安く提供しています。

リポジトリには、`chunks.jsonl` ファイルを読み込んで処理し、新しい `embedded.jsonl` ファイルを出力するコードがあります。

出力されたチャンクを見てみましょう。

これはビリヤニのレシピの最初のチャンクです。`Text` フィールドには料理名、材料、調理手順を組み合わせた内容が入っています。私の考えでは、これはテキストの意味をよく表した表現です。

```json
{
  "RecipeInstructions": """Soak saffron in warm milk for 5 minutes and puree in blender., Add chiles, onions, ginger, garlic, cloves, peppercorns, cardamom seeds, cinnamon, coriander and cumin seeds...""",
  "AuthorName": "elly9812",
  "RecipeCategory": "Chicken Breast",
  "Ingredients": "saffron, milk, hot green chili peppers, onions, garlic, clove, peppercorns, cardamom seed, cumin seed, poppy seed, mace, cilantro, mint leaf, fresh lemon juice, plain yogurt, boneless chicken, salt, ghee, onion, tomatoes, basmati rice, long-grain rice, raisins, cashews, eggs",
  "TotalTime": 265,
  "Text": "
      Biryani
      Ingredients: saffron, milk...
      Instructions: Soak saffron in warm...
  ",
  "Name": "Biryani",
  "DatePublished": "1999-08-29T13:12:00Z"
  "embedding": ["float_", [[0.03729248, 0.031402588, … ]]]
}
```

## 取り込み

データ準備の最後のステップは、データを OpenSearch に取り込むことです。インデックスはすでに作成済みなので、あとは OpenSearch の Bulk API を使い、チャンクを埋め込みと一緒に投入するだけです。

取り込み中に、OpenSearch はデフォルト設定に基づいて HNSW グラフを生成します。取り込みが終わると、インデックスに対してベクトルベースのクエリを実行できるようになります。

取り込みスクリプトを実行して、ドキュメントを OpenSearch に取り込みます。完了したら、Dev Tools で以下のコマンドを実行してドキュメントを 1 件取得し、格納されたデータを確認できます。

```
POST /recipes/_search
{
   "size": 1,
   "query": {
       "match_all": {}
   }
}
```

格納されたドキュメントが返ってくるので、ベクトル埋め込みを含む各値を確認できます。

データの取り込みが完了したら、次はクエリを実行して、ハイブリッド検索システムを試して評価します。

## インデックスを検索する

データの処理と取り込みが終わったので、いよいよ一番面白いインデックスの検索に進みます。OpenSearch では、キーワード検索、セマンティック検索、ハイブリッド検索など、さまざまな種類の検索を実行できます。

### キーワード検索

キーワード検索は、完全一致または全文検索の関連度スコアに基づいてドキュメントを取得する従来の方法です。`category` や `ingredients` のような構造化されたフィールドに向いています。たとえば鶏肉料理が食べたい場合は、match クエリでインデックスを検索できます。

```
GET /recipes/_search
{
  "query": {
    "match": {
      "RecipeCategory": "Chicken"
    }
  }
}

-----
Coronation Chicken Salad
Greek Chicken and Rice
Chicken Teriyaki with Cashew Pineapple Rice
Chicken Noodle Soup
Macaroni and Cheese a 'la King
-----
```

### セマンティック検索

一方、麺とピーナッツを使ったアジア風の鶏肉料理のレシピを探したい場合は、単純なキーワード検索では足りません。キーワードベースの検索は完全一致に頼るため、それらの単語を明示的に含むドキュメントしか返しません。同じ概念を別の言葉で表現している関連レシピは取りこぼしてしまいます。

正確な言い回しではなく意味に基づいて関連性の高いレシピを取得するには、セマンティック検索を使う必要があります。

まず、検索クエリをデータセットと同じ埋め込みモデル (たとえば Cohere の `embed-english-v3`) に通します。得られたベクトルを OpenSearch の k-NN クエリのベクトルとして使うためです。

クエリの埋め込みが得られたら、それを **k-NN クエリ**で使います。k-NN クエリは、OpenSearch が k-NN プラグインによってサポートしている追加のクエリタイプです。

```
POST /recipes/_search
{
   "size": 5,
   "query": {
       "knn": {
           "embedding": {
               "vector": question_embedding,
               "k": 5
           }
       }
   }
}

-----
Curried Peanut Chicken Nibbles
Spicy Chicken Salad
Kung Pao Chicken
Linguine with Chicken and Peanut Sauce
Spicy Thai Noodles
-----
```

k-NN クエリのパラメーターは以下のとおりです。

- `field: "embedding"`: 埋め込みを格納しているベクトルフィールドです。
- `vector: [...]`: 検索クエリの埋め込みです。データセットと同じモデルで生成します。
- `k: 5`: ベクトルの類似度に基づいて、最も類似したレシピを 5 件取得します。

OpenSearch では、`max_distance` か `min_score` のどちらかを指定すれば `k` を省略することもできます。どちらも、セマンティック検索の対象とするドキュメント数を制御するための別の方法です。

この方法により、OpenSearch は「noodles and peanuts (麺とピーナッツ)」という単語を明示的に含まなくても、アジア料理のカテゴリに確実に当てはまるレシピを見つけられます。たとえば「Kung Pao Chicken (宮保鶏丁)」がそうです。

### ハイブリッド検索

最後に、砂糖の少ないデザートを作りたい場合を考えます。これをセマンティック検索で探すと良い結果が得られるかもしれませんが、デザート以外の低糖質の料理が紛れ込む可能性があります (*サツマイモのスープはデザートでしょうか?*)。このような場合は、ハイブリッド検索で 2 種類のクエリを組み合わせられます。

このクエリの組み立て方の例を以下に示します。

```
POST /recipes/_search 
{
 "size": 5,
 "query": {
   "bool": {
     "must": [
       {
         "knn": {
           "embedding": {
             "vector": question_embedding,
             "k": 5
           }
         }
       }
     ],
     "filter": [
       { "term": { "RecipeCategory": "Dessert" } },
     ]
   }
 }
}

------
No Fat Fruitcake
Vanilla Pudding
Low Fat Carrot Cake
Summer Dessert
Apple Pudding
------
```

この場合、OpenSearch はデザートだけに絞り込んでから、**セマンティックに**最も関連性の高い結果を探します。should クエリを使えば、デザート以外の料理を完全には除外せずに、デザートを検索結果の上位に押し上げることもできます (*結局のところ、サツマイモのスープもデザートかもしれませんから*)。

## まとめ

本記事では、OpenSearch をベクトルデータベースとして使うハンズオンのチュートリアルを紹介しました。まずデータセットと埋め込みモデルを選び、セマンティック検索用にインデックスを設定しながら、主要な設定パラメーターを確認しました。次に、検索に適した形にデータを準備して取り込みました。最後に、キーワード検索、セマンティック検索、ハイブリッド検索を実行し、OpenSearch で従来の検索手法と AI を使った検索手法を組み合わせられることを示しました。
