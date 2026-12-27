---
title: "[翻訳] マルチモーダル検索: 意味と見た目の両方を理解する検索"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "multimodal", "vectorsearch", "machinelearning", "bedrock"]
publication_name: "opensearch"
published: true
published_at: 2024-04-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/multimodal-semantic-search/

大規模言語モデル (LLM) をはじめとする ML モデルは進化を続けています。こうしたモデルが画像も理解できるようになったらどうなるかを想像してみてください。LLM はチャットボットやテキストデータの扱い方を大きく変えました。画像を理解する能力も同じように、企業の IT システムに眠っている大量の画像を ML モデルで読み解いて分類できるようにし、ビジネスを大きく変える可能性があります。

## ベクトルエンベディングとは

ディープラーニングモデルの用途として特に有力なのが、エンベディング空間の構築です。エンベディングを生成するとき、モデルは画像、テキスト、音声、動画といった対象を多次元のベクトルに対応付けます。このベクトルには、対象の意味と見た目の特徴が表現されます。たとえば画像エンベディングモデルは画像を多次元ベクトルに変換するので、そのベクトルを使って類似画像検索ができます。類似画像検索では、画像を 1 枚与えて、見た目や文脈が近い別の画像を探します。以下の図では、2 枚の犬の画像は互いに近いベクトルに対応付けられ、人や車の画像を表すベクトルからは離れています。

![](/images/multimodal-semantic-search/7828bfa5a52b.png)

## マルチモーダルモデルはどのようにエンベディングを生成するか

マルチモーダルモデルがエンベディングを生成する仕組みを詳しく見ていきます。初期のマルチモーダルモデルの 1 つである OpenAI の CLIP を例にします。CLIP は 2 タワー構成のアーキテクチャで、画像エンベディングモデル (一般に画像エンコーダーと呼ばれます) とテキストエンベディングモデル (テキストエンコーダーと呼ばれます) で構成されています。CLIP の学習には、画像とそれに対応するテキストキャプションの組 (画像とテキストのペア) を使います。画像エンコーダーとテキストエンコーダーがそれぞれ画像とテキストを別々のエンベディングに変換し、テキストのエンベディングと画像のエンベディングの間で類似度スコアを計算します。学習の目的は、対応する画像とテキストのペアの類似度スコアを最大にし、対応しないペアのスコアを最小にすることです。

学習の過程で、画像とテキストのエンベディングは共通のエンベディング空間に配置されます。この空間では、似た画像とテキストの説明は互いに近くに、似ていないものは遠くに位置します。つまりモデルにとっては、画像とテキストの説明の間に本質的な違いはありません。

## 3 種類のマルチモーダル検索

共通のエンベディング空間があると、次の検索ができるようになります。

1. テキストから画像を検索する。テキストのクエリに基づいて画像を取得します。
2. 画像からテキストを検索する。画像のクエリに基づいてテキストのコンテンツを取得します。
3. 画像から画像を検索する。指定した画像に最も似た画像を取得します。

これらの検索方法は組み合わせることもできます。たとえば、画像から画像を探す検索にテキストを加えて、(画像 + テキスト) から画像を探す検索にできます。具体例で説明します。

### 最初の検索: テキストから画像を探す

ある種類の服を探しているとします。まず「shirt with abstract pattern (抽象柄のシャツ)」というテキストクエリで検索すると、モデルはテキストから画像を探す検索で商品カタログから結果を返します。モデルは「abstract」が柄の説明だと理解し、以下の画像のように抽象柄の商品を正しく見つけます。

![](/images/multimodal-semantic-search/3a28aed5d235.png)

### 結果を絞り込む: 画像から画像を探す

先ほどのようなクエリでは、結果がばらつきすぎることがあります。主な理由は、色の系統などの多くの特徴について、クエリ自体が十分に具体的でないことです。思い描いているシャツに近づける最も簡単な方法は、結果の中から 1 つを選んで画像から画像を探す検索を行うことです。すると以下の画像のように、モデルは選んだ商品とスタイルの似た商品を返します。

![](/images/multimodal-semantic-search/d4a2a0f047c5.png)

画像から画像を探す検索では、ずっと的を絞った結果が返ります。この例では、結果のほとんどが青系の半袖トップスです。

### 2 つの検索を組み合わせる: (画像 + テキスト) から画像を探す

仕上げとして、画像検索とテキスト検索を組み合わせて結果をさらに絞り込むこともできます。スタイルを合わせたい画像を選び、その画像検索に「desert color pattern and long sleeves (砂漠のような色合いの柄で長袖)」というテキストクエリを加えます。以下の画像に、この組み合わせクエリの結果を示します。

![](/images/multimodal-semantic-search/834b6c2c6850.png)

## 従来はどのように組み合わせ検索を実装していたか

現在、組み合わせ検索の一般的な実装では、まず人が画像を目で確認し、構造化テキストの形でメタデータを付与します。その後の検索はテキストからテキストを探す方式で行い、クエリと手入力したメタデータのテキストフィールドに頼ります。

しかし、この方法にはいくつか欠点があります。手入力の過程での見落としや誤りによって、メタデータに一部の特徴が欠けることがあります。画像が更新されれば、手作業をすべてやり直す必要があります。さらに、メタデータを管理するシステムにも継続的な保守が必要です。

マルチモーダルモデルを使えば、こうした手作業は必要ありません。モデルは事前に明示的な学習をしなくてもマルチモーダル検索を行えます。これはゼロショット学習によって実現されています。

## OpenSearch の新しいマルチモーダル検索

これまで OpenSearch ユーザーがマルチモーダル検索アプリケーションを構築するには、CLIP などのモデルで作成したベクトルエンベディングを OpenSearch の k-NN インデックスに登録していました。私たちは、クエリのインターフェイスをもっと簡単にすれば構築の手間を減らせると考えました。新しいインターフェイスでは、ベクトルベースの k-NN クエリを書く代わりに、テキストや画像でクエリを実行できます。以前は、マルチモーダルモデルを組み込み、テキストや画像の入力を k-NN クエリに変換するパイプラインを自分で構築して運用する必要がありました。新しいインターフェイスにより、こうした中間層を構築・保守する必要がなくなります。

セマンティック検索の機能を提供する新しいインターフェイスは、OpenSearch 2.9 で [neural search](https://opensearch.org/docs/latest/search-plugins/neural-search/) の一部として初めてリリースしました。現在は、neural search でテキストと画像を使ったマルチモーダル検索も使えます。クラスタ上でサポートするマルチモーダルパイプラインは、マルチモーダルモデルのプロバイダーへの AI コネクタを通じて動作します。マルチモーダル検索を使いやすくするため、Amazon Bedrock の [Titan Multimodal Embeddings](https://github.com/opensearch-project/ml-commons/blob/2.x/docs/remote_inference_blueprints/bedrock_connector_titan_multimodal_embedding_blueprint.md) モデル用のコネクタを用意しました。

最初のリリースは Amazon Bedrock の Multimodal Embeddings API を前提に設計しました。そのため、他のマルチモーダルエンベディングプロバイダーが生成するエンベディングを使う場合は、いくつかの設計上の制約に従う必要があります。たとえば、マルチモーダル API はテキストと画像を扱えるように設計されている必要があります。OpenSearch は画像データを Base64 エンコードされた [binary](https://opensearch.org/docs/latest/field-types/supported-field-types/binary/) として渡します。また、API は単一のベクトルエンベディングを生成でき、そのベクトルをテキストと画像のどちらのモダリティから生成したエンベディングでも検索できる必要があります。

一部のマルチモーダルモデルがこれらの制約の範囲では動作しないことは認識しています。ただし、フレームワークを作り直して現在の制約を取り除き、より汎用的なカスタムモデルの組み込みをサポートする、より大きな計画があります。この計画は最近の[ブログ記事](https://opensearch.org/blog/opensearch-ai-retrospective/)で公開しました。それでも neural search のマルチモーダル対応を早めに提供することにしたのは、今年後半まで待つよりも、ユーザーが今すぐ得られるものが多いと考えたからです。製品のビジョンと戦略は今後もオープンです。AI 技術のプロバイダーが OpenSearch と簡単に連携できるよう、機械学習の[拡張フレームワーク](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/blueprints/)を用意しています。Amazon Bedrock の Titan Multimodal Embeddings のサポートから始めたのは、OpenSearch ユーザーに価値を少しずつでも早く届けるためです。

## Titan Multimodal Embeddings モデルの紹介

re:Invent 2023 で AWS は新しい Titan モデルである Titan Multimodal Embeddings を発表しました。このモデルは OpenSearch の[マルチモーダル検索](https://opensearch.org/docs/latest/search-plugins/neural-multimodal-search/)と連携します。Titan Multimodal Embeddings モデルは AWS が一から自社開発したもので、画像からテキスト、テキストから画像、(画像 + テキスト) からテキストを探すユースケースで、1024 次元のエンベディングにより追加設定なしで最先端のマルチモーダル検索性能を提供します。Titan は 384 次元と 256 次元のエンベディングサイズもサポートしています。OpenSearch と組み合わせる場合、小さいエンベディングを使うと精度がわずかに下がる代わりに検索が速くなります。

他のマルチモーダルエンベディングモデルと同様に、Titan モデルも画像エンコーダーとテキストエンコーダーからなる 2 タワー構成のアーキテクチャです。Titan マルチモーダルモデルは、各画像に対応するテキストキャプション (最大 128 トークン) を持つ画像とテキストのペアで学習しています。そのため、以下の図のように画像とテキストを共通のエンベディング空間に配置できます。

![](/images/multimodal-semantic-search/a226fd4a060b.png)

CLIP などの既存モデルと比べた Titan Multimodal Embeddings モデルの大きな利点は、学習データの品質です。マルチモーダルモデルの学習には大量の画像とテキストのペアを使います。このような大規模データセットでよく問題になるのがデータのノイズで、その主な原因はテキストと画像の不一致です。たとえば Amazon のマーケットプレイスの商品画像は、出品者が書いた説明と完全には一致しないことがあります。マルチモーダルモデルでは、このノイズが性能の低下につながります。これに対して Titan Multimodal Embeddings モデルは、学習の初期段階で、丁寧に選別され画像とテキストがよく対応したペアを使うことで、学習データのノイズを大きく減らしています。最先端のモデルと比べて、Titan Multimodal Embeddings モデルはより高い精度とより速い処理を実現しています。

## OpenSearch でマルチモーダル検索を使う方法

OpenSearch でマルチモーダル検索を試すには、データを取り込み、マルチモーダルモデルからテキストと画像のエンベディングを取得する必要があります。手順は大きく 2 つです。

1. モデルをセットアップする。サードパーティのプラットフォームでホストされているモデルのセットアップ手順は、[Connecting to externally hosted models](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/index/) を参照してください。
2. モデルを検索に使う。マルチモーダル検索のセットアップ手順は、[Multimodal search](https://opensearch.org/docs/latest/search-plugins/multimodal-search/) を参照してください。

### モデルのセットアップ

まずマルチモーダルモデルを選び、そのモデルへのコネクタをセットアップします。コネクタの作成方法は [Connectors](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/) を参照してください。OpenSearch には、Cohere のモデル、OpenAI ChatGPT、Amazon Titan Multimodal Embeddings モデルなど、いくつかのモデル向けのコネクタが用意されています。詳細は [Supported connectors](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/#supported-connectors) を参照してください。

### モデルを検索に使う

次に、ベクトルエンベディングを取得するため、`text_image_embedding` [ingest プロセッサ](https://opensearch.org/docs/latest/ingest-pipelines/processors/text-image-embedding/)を使った ingest パイプラインを作成します。

```json
PUT /_ingest/pipeline/nlp-pipeline-text-image
{
    "description": "An example of ingest pipeline for text and image embeddings",
    "processors": [
        {
            "text_image_embedding": {
                "model_id": "1234567890",
                "embedding": "vector_embedding",
                "field_map": {
                    "image": "image_field",
                    "text":  "text_field"
                }
            }
        }
    ]
}
```

`model_id` には、前の手順で作成したマルチモーダルモデルの ID を指定します。

OpenSearch は、画像とテキストの情報を合わせた単一のベクトルエンベディングを作成します。

マルチモーダル検索を実行するには、`neural` クエリを使います。

```json
GET /my-index/_search
{
    "query": {
        "neural": {
            "vector_embedding": {
                "query_text": "table lamp",
                "query_image": "base64_for_image_abcdef12345678",
                "model_id": "1234567890",
                "k": 100
            }
        }
    }
}
```

テキスト、画像、テキストと画像のエンベディングは組み合わせて使えます。たとえば、画像だけからエンベディングを作成しておき、検索リクエストではテキストと画像の両方を送ることもできます。逆に、データのエンベディングをテキストと画像の両方の情報から作成していても、テキストだけ、または画像だけで検索できます。

マルチモーダル検索は OpenSearch 2.11 でリリースされました。マルチモーダル検索の詳細と例は [Multimodal search](https://opensearch.org/docs/latest/search-plugins/neural-multimodal-search/) を参照してください。

## Titan Multimodal Embeddings モデルを使うときのベストプラクティス

Titan Multimodal Embeddings モデルは、次の 3 種類の入力からエンベディングを生成します。

- テキスト (文字列)
- 画像 (Base64 文字列)
- 画像とテキストの組み合わせ

生成したエンベディングは、データベースに保存することも、データベースを検索するクエリに使うこともできます。

### 単純なクエリから複雑なクエリまで

画像をインデックスに登録しておけば、どのようなテキストクエリでもデータベースから関連する画像を取得できます。たとえば次のようなクエリです。

- さまざまな属性を持つ 1 つの対象を含む単純なクエリ: `cat`、`dog`、`red-colored hat`、`winter clothes`
- 複数の対象を含む複合クエリ: `a white cat on a leather sofa`、`two people with red umbrellas`
- 完全な文の形のクエリ: `Two people are walking a dog on a Paris street`

Titan Multimodal Embeddings モデルのテキストエンコーダーは、生成型の大規模言語モデル (LLM) ではない点に注意してください。クエリから推論して結論を導くことはできません。たとえば、Titan Multimodal Embeddings で `clothes similar to Princess Diana’s fashion style in the 80s` (80 年代のダイアナ妃のファッションに似た服) を検索しても、よい結果は得にくくなります。この制約を補うには、LLM を使ってクエリを `Floral shirts, Yellow overalls, Neck scarves, Dusters, Flowy skirts, Collared shirts, Sweaters` のような単純な語に分解する方法があります。そうすれば、Titan マルチモーダルモデルで似た服を的確に取得できます。

### テキストのトークン長の制限を回避する

`Titan Multimodal Embeddings` は主に、テキスト、画像、画像 + テキストのクエリで画像データベースを検索する用途を想定しています。最大 128 トークンのテキスト長を扱え、この点では同種のモデルの中で最高水準ですが、純粋なテキストエンベディングモデルとしての利用は想定していません。長い段落や文書をインデックスに登録することが主なユースケースであれば、テキスト専用のエンベディングモデルの方が適しています。

ユースケースによっては、テキストクエリが 128 トークンを超えることがあります。デフォルトでは、Titan マルチモーダルモデルはテキストを適切な長さに切り詰め、切り詰めたテキストのエンベディングを出力します。この単純な方法では、十分な性能が出ないことがあります。クエリに長いテキストが頻繁に含まれる場合は、トークン数の制限を回避する方法として次の 2 つを推奨します。

1. [Natural Language Toolkit (NLTK)](https://www.nltk.org/) などのツールを使い、ステミングやレンマ化といったテキストの前処理を行う。
2. LLM でテキストクエリを要約する。

### ユースケースごとにモデルをファインチューニングする

モデルの性能は、他の検索システムの評価と同じように、ゴールデンセットのクエリ (検索ユースケースを最もよく代表するクエリの集合) でテストして評価できます。取得した結果の関連性に基づいて、Titan Multimodal Embeddings が精度の要件を満たすかを判断できます。ユースケースに対して、追加設定なしの状態の性能に満足できない場合は、[Titan Multimodal Embeddings をファインチューニング](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-multiemb-models.html#titanmm-finetuning)できます。

画像とテキストのペアが 1000 組程度あれば、医療画像や航空写真のような特殊な分野でのモデルの性能を大きく改善できます。前述のとおり、学習データの画像とテキストの対応の良さはファインチューニングの効果に影響します。そのため、ファインチューニングの前に、画像とテキストのペアが同じ意味内容を正確に表していることを必ず確認してください。

最良の学習データを集めるには、まずゴールデンセットのクエリから始めます。各クエリについて、データベースから最もよく一致する画像を探します。その画像が Titan の上位の検索結果に含まれているかどうかは問いません。その画像とクエリが画像とテキストのペアになり、これを Titan のファインチューニング API に入力すれば、自動で、またはハイパーパラメータを指定してモデルをチューニングできます。その後、ファインチューニングしたモデルの性能を評価し、精度の要件を満たしていることを確認します。

Titan モデルをファインチューニングしても、画像のエンベディングは変わりません。画像データベースを構築済みであれば、画像をインデックスに再登録することなく、ファインチューニングしたモデルを既存のデータベースにそのままデプロイして性能を改善できます。

## 今後の予定

マルチモーダルなセマンティック検索には、改善の余地が多くあります。

- **エンベディングを作成できるコンテンツの種類を増やす**: 動画や音声などのコンテンツの種類を追加すると、検索体験が豊かになり、さまざまな分野でメタデータの手作業による作成を自動化できます。
- **リモートストレージから画像を取得する**: Base64 エンコードした画像そのものに加えて、URL も指定できるようにします。OpenSearch がその URL から画像をダウンロードし、その場でエンコードします。画像がすでにリモートのシステムに保存されている場合、ローカルのディスク容量を節約できます。
- **データの取り込みで複数のフィールドとエンベディングを使う**: 現在の方式では、テキストと画像のフィールドを 1 組しかサポートしていません。複数の組を処理するには、複数の ingest プロセッサを連結して設定する必要があります。ワークフローの改善として、1 つのプロセッサで複数のテキストと画像のフィールドの組を扱えるようにすることを検討しています。
- **モデルのフィールドを設定可能にする**: マルチモーダル検索の実行時に、検索の開始時点でモデルを固定するのではなく、OpenSearch にリクエストを送ってモデルをその場で変更できるようにします。

## 参考資料

詳細は以下のドキュメントを参照してください。

- *Multimodal search* [https://opensearch.org/docs/latest/search-plugins/neural-multimodal-search/](https://opensearch.org/docs/latest/search-plugins/neural-multimodal-search/)
- *Connecting to remote models* [https://opensearch.org/docs/latest/ml-commons-plugin/extensibility/index/](https://opensearch.org/docs/latest/ml-commons-plugin/extensibility/index/)
- *Using and building AI connectors* [https://community.aws/content/2ZUiRDEKnIg0PiwPevVTaJ7B9qg/introduction-to-opensearch-models](https://community.aws/content/2ZUiRDEKnIg0PiwPevVTaJ7B9qg/introduction-to-opensearch-models)
