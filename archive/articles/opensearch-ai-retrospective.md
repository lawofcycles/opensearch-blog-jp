---
title: "[翻訳] OpenSearch の AI と機械学習: 2023 年の振り返りと今後の予定"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "machinelearning", "generativeai", "rag"]
publication_name: "opensearch"
published: true
published_at: 2024-01-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-ai-retrospective/

2023 年は生成人工知能 (生成 AI) が広く注目を集め、AI 関連の取り組みがあちこちで進みました。OpenSearch のようなベクトルデータベース技術にも注目が集まりました。ベクトルデータベースは、[ハルシネーション](https://en.wikipedia.org/wiki/Hallucination_%28artificial_intelligence%29)や会話の記憶を保持できないといった生成 AI の課題を和らげるからです。開発者は、検索拡張生成 (RAG) と OpenSearch を中心に AI チャットボットを構築しました。その過程でユーザーはベクトル検索の新しい使い方を見つけ、OpenSearch を使ったアプリケーションにセマンティック検索やマルチモーダル検索を取り入れました。そこで OpenSearch Project のメンテナーである私たちは、ベクトル検索と生成 AI のイノベーションを後押しする機能の提供に力を入れました。

本記事では、2023 年の OpenSearch の AI と機械学習 (ML) における主な進展を振り返り、2024 年のロードマップを紹介します。

## ベクトル検索の強化

2020 年 2 月、私たちはベクトルデータベースの基盤となる OpenSearch k-NN をリリースし、スケーラブルなベクトル検索アプリケーションを作れるようにしました。現在では、大規模でミッションクリティカルなベクトル検索ソリューションが OpenSearch 上で運用されています。[こちらのブログ記事](https://aws.amazon.com/blogs/big-data/amazon-opensearch-services-vector-database-capabilities-explained/)によると、「…OpenSearch は現在 10 億 5,000 万件のベクトルを管理し、Amazon Music のレコメンデーションのためにピーク時で毎秒 7,100 件のベクトルクエリを処理しています」。Amazon 社内の別のデプロイでは、「…128 次元と 1024 次元のベクトルを合計 680 億件 OpenSearch Service にインデックスし、可用性が高く高速 (1 秒未満) な検索 API を通じて、ブランドや自動化システムがリアルタイムで権利侵害を検出できるようにしています」。

2023 年は、エンジンの性能とコスト効率の改善を続けると同時に、使いやすさと開発者の生産性を高める機能で他にない価値を提供してきました。

### ベクトル検索エンジンの改善

OpenSearch 2.9 では、それまで Lucene k-NN エンジンでしか使えなかった[効率的なフィルタリング](https://opensearch.org/blog/efficient-filters-in-knn/)を FAISS エンジンにも追加しました。この機能により、FAISS のスケーラビリティを活かしつつ、より高速なフィルタ付きクエリを実行できます。効率的なフィルタリングでは、エンジンが事前フィルタリングと厳密 k-NN マッチングのどちらを使うかといった戦略を評価し、再現率とレイテンシのバランスを最適化します。

ベクトル量子化のサポートも追加し始めました。1 次元あたり 4 バイトのベクトルを扱う代わりに、量子化モデルで[1 バイト精度](https://opensearch.org/blog/byte-quantized-vectors-in-opensearch/)の次元を持つベクトルを生成し、Lucene k-NN エンジンでインデックスを作成できます。インデックスサイズとクエリレイテンシが小さくなるので、再現率への影響を最小限に抑えながら性能とコストを改善できます。OpenSearch 2.12 では、FAISS エンジンに 2 バイト精度の FP16 サポートを追加する予定です。

### 生成 AI アプリケーションを支えるオープンソースフレームワーク

今年は、LangChain や LlamaIndex のような大規模言語モデル (LLM) ベースのアプリケーションを構築するためのオープンソースフレームワークが大きく広がりました。開発者はこれらのフレームワークと OpenSearch を組み合わせて、生成 AI チャットボットや対話型の検索体験を作っています。私たちは LangChain プロジェクトとコミュニティを支援するため、OpenSearch の[ベクトルストア](https://python.langchain.com/docs/integrations/vectorstores/opensearch)や [RAG](https://python.langchain.com/docs/templates/rag-opensearch) テンプレートなどの機能をコントリビュートしました。これらの機能を使えば、[こちらのブログ](https://aws.amazon.com/blogs/machine-learning/build-a-powerful-question-answering-bot-with-amazon-sagemaker-amazon-opensearch-service-streamlit-and-langchain/)で紹介しているような RAG ベースのチャットボットを作れます。

### AI を活用した検索のイノベーション

OpenSearch アプリケーションに AI 機能を組み込むユーザーが増えるにつれ、機械学習 (ML) モデルを OpenSearch と組み合わせて管理・統合する負担が見えてきました。たとえば、ML モデルと OpenSearch の間の通信を仲介する独自のミドルウェアを作らなければなりません。OpenSearch の [k-NN インデックス](https://opensearch.org/docs/latest/search-plugins/knn/index/)でセマンティック検索アプリケーションを作る場合、まずテキストコーパスをベクトルにエンコードするために、ML モデルの一種であるテキスト埋め込みモデルを取り込みパイプラインに組み込む必要があります。次に、「OpenSearch とは何か」のような自然言語のクエリを[ベクトルクエリ](https://opensearch.org/docs/latest/search-plugins/knn/approximate-knn/)に変換してベクトル類似度検索を実行するため、ML モデルを呼び出すミドルウェアを実装する必要があります。さらに、AI の進歩に追従するには、新しい AI 技術を評価し直して組み込み直すたびにアプリケーションを変更しなければなりません。

LangChain のようなフレームワークはこうした課題の一部を軽減してきましたが、それを補ってさらに簡単にする機能を提供する余地はまだあると考えています。OpenSearch を使う開発者の要件は、多くの場合シンプルです。OpenSearch を使ったアプリケーションにベクトル検索を取り入れたいだけ、ということがよくあります。たとえば、自動化を担う生成エージェントでよく求められるような、さまざまなサービスとやり取りする複雑なワークフローの中で複数のデータストアから動的に情報を取得する機能は、そうしたアプリケーションには必要ありません。そこで私たちは、AI アプリケーションの構築を簡単にするために、OpenSearch の[ニューラル検索](https://opensearch.org/docs/latest/search-plugins/neural-search/)と [ML フレームワーク](https://opensearch.org/docs/2.11/ml-commons-plugin/integrating-ml-models/)をリリースしました。

#### ニューラル検索

OpenSearch 2.9 で一般提供 (GA) となった[ニューラル検索](https://opensearch.org/docs/latest/search-plugins/neural-search/)を使うと、ベクトルではなく人間の言葉でクエリを書いてセマンティック検索アプリケーションを作れます。セマンティック検索のパイプラインは、独自のミドルウェアではなくクラスタ上で実行できます。これらのパイプラインは、クラスタ上でホストする ML モデルや、Cohere、OpenAI、Amazon Bedrock、Amazon SageMaker などのプロバイダーが外部で管理する ML モデルと連携します。

![Flickr30k データセットでのテキスト検索とセマンティック検索の比較](/images/opensearch-ai-retrospective/9de5f0e1d7a2.gif)
*Flickr30k データセットでのテキスト検索 (左) とセマンティック検索 (右) の比較*

#### 機械学習フレームワーク

ニューラル検索を支える ML モデルは、OpenSearch の [ML フレームワーク](https://opensearch.org/docs/2.11/ml-commons-plugin/integrating-ml-models/)が統合・管理します。統合したモデルは、クラスタ上で動かす場合も外部で動かす場合も、同じ[統一 API](https://opensearch.org/docs/2.11/ml-commons-plugin/api/index/) で扱えます。これにより、モデルのバージョン管理、モデルの検索と発見、リソース単位のアクセス制御の設定など、モデルの登録からデプロイまでのライフサイクルを管理できます。

最初の [AI コネクタ](https://opensearch.org/docs/2.11/ml-commons-plugin/remote-models/connectors/#supported-connectors)群に加えて、拡張可能な ML フレームワークも作りました。コントリビューターが少ない手間で OpenSearch の AI 連携を作れるようにし、オープンなコミュニティに参加することで多くのメリットを得られるようにしたいと考えています。技術を連携させたい側は、OpenSearch と自社の技術の間の安全な RESTful プロトコルを記述する JSON ベースの[ブループリント](https://opensearch.org/docs/2.11/ml-commons-plugin/integrating-ml-models/)を定義するだけです。そのブループリントを使ってコネクタをプロビジョニングできます。この方式のおかげで、[Cohere Embed コネクタ](https://github.com/opensearch-project/ml-commons/blob/2.x/docs/remote_inference_blueprints/cohere_v3_connector_embedding_blueprint.md)のようなサードパーティ連携を Amazon OpenSearch Service (AOS) ですぐに利用できるようになりました。Cohere は自社でコネクタの新バージョンを作成でき、顧客は私たちのリリーススケジュールを待たずに AOS ですぐ使えます。これまでマネージドサービスでは、セキュリティやビジネス上のリスクからこうしたことは難しいものでした。パートナーは、オープンソースで作った連携を商用サービスで提供するまでの時間を短縮できるようになりました。

![ニーズに合わせて選べるアーキテクチャ](/images/opensearch-ai-retrospective/1141e8fe2b8d.png)
*ニーズに合わせて選べるさまざまなアーキテクチャ*

#### ニューラル検索と ML フレームワークがサポートするユースケース

当初、ニューラル検索は埋め込みベースのセマンティック検索だけをサポートしていました。テキストコーパスをベクトルにエンコードできるテキスト埋め込みモデルと連携した、すぐに使えるパイプラインを提供していました。エンコードしたベクトルを使えば、[k 近傍 (ベクトル) 検索](https://opensearch.org/docs/latest/search-plugins/knn/index/)で意味の類似度にもとづいてドキュメントを取得できます。OpenSearch 2.10 では[ハイブリッド検索](https://opensearch.org/docs/latest/search-plugins/hybrid-search/)を簡単に使えるように改善し、正規化したテキスト検索のスコアとベクトル検索のスコアを組み合わせて検索の関連性を高められるようにしました。

2.11 では多くの機能を導入しました。その 1 つが[ニューラルスパースエンコーディング](https://opensearch.org/docs/latest/search-plugins/neural-sparse-search/)にもとづくセマンティック検索のサポートです。この方式では、テキストコーパスを「スパース」ベクトル (重み付きの語の集合) にエンコードするスパースエンコーダモデルを使います。テキスト埋め込みモデルと同じく、エンコーダは意味を捉えます。ただし、ドキュメントは重み付きの語にエンコードされるので、転置インデックスを使えます。そのため、インデックスのサイズを小さく抑えられます。ニューラルスパース検索には 2 つのクエリ方式があります。1 つ目は自然言語クエリで、検索の関連性 (再現率) を高めるように設計されています。ただし、クエリの処理に大きなスパースエンコーダモデルを呼び出す必要があるため、レイテンシは高くなります。もう 1 つはキーワード型のクエリで、クエリ時にスパースエンコーダを呼び出す必要がありません。そのため低レイテンシで実行できますが、再現率は自然言語クエリより低くなります。

テキストベースの検索に加えて、テキストと画像の[マルチモーダル検索](https://opensearch.org/docs/latest/search-plugins/multimodal-search/)のサポートも追加しました。テキストと画像の入力を組み合わせて画像を検索できます。画像のメタデータを検索する従来の画像検索と違い、マルチモーダル検索では「抽象的な柄のシャツ」のように見た目の特徴を言葉で表現して検索できます。画像ごとに質の高い細かなメタデータを人手で作る必要はありません。画像で検索して見た目の似た画像を探すこともできます。柄のスタイルのように言葉で説明しにくい特徴を探すときに向いています。さらに、テキストと画像を組み合わせたクエリも使えます。たとえば、青いシャツの参考画像に似たもので、「砂漠のような色で長袖」のものを探す、といった使い方です。

![マルチモーダル検索で商品を見つけやすくする](/images/opensearch-ai-retrospective/7fe4702489a8.gif)
*マルチモーダル検索で商品を見つけやすくする*

最後に、[Aryn.ai](https://www.aryn.ai/) からのコントリビューションである[対話型検索](https://opensearch.org/docs/latest/search-plugins/conversational-search/)を実験的機能としてリリースしました。対話型検索を使うと、独自のミドルウェアを作らずに、OpenSearch のテキスト検索、ベクトル検索、ハイブリッド検索を対話形式で使えます。「OpenSearch とは何か」「生成 AI と組み合わせるにはどうすればよいか」のように、やり取りを重ねながら検索できます。対話型検索には [RAG 検索パイプライン](https://opensearch.org/docs/latest/search-plugins/conversational-search/#setting-up-the-pipeline)が含まれており、[AI コネクタ](https://github.com/opensearch-project/ml-commons/blob/2.x/docs/remote_inference_blueprints/open_ai_connector_chat_blueprint.md)を使って ChatGPT や Claude2 などの生成 LLM に情報を送ります。RAG パイプラインはクエリを受け取るとインデックスから関連するナレッジ記事を取得し、それを生成 LLM に送って対話形式の回答を生成させます。この方式では生成 LLM の回答を事実にもとづかせるので、意図しない誤情報につながる[ハルシネーション](https://en.wikipedia.org/wiki/Hallucination_%28artificial_intelligence%29)を最小限に抑えられます。会話履歴も記録して生成 LLM へのリクエストのコンテキストに含めるので、LLM は続いている会話について長期的な記憶を持てます。

## 2024 年の OpenSearch AI/ML の予定

ロードマップは今後も顧客とコミュニティの声をもとに決めていきます。検索と AI/ML の組み合わせへの関心が衰える気配はないので、この 1 年で提供した機能の改善を続けていく予定です。さらに、[OpenSearch Assistant](https://www.youtube.com/watch?v=9r0RyB_oHKk) やオブザーバビリティ向けの[異常検知](https://opensearch.org/docs/2.11/observing-your-data/ad/index/)といった各分野のアプリケーションにも、AI を活用した機能が増えていきます。

### ベクトル検索エンジンのロードマップ

ベクトル検索エンジンは引き続き優先事項です。まず、価格性能比の改善を続けます。現在、別の k-NN ライブラリやアルゴリズムの評価を進めています。今あるエンジンと k-NN インデックスタイプの選択肢に、コスト最適化や超低レイテンシなど新しい強みを加えるアルゴリズムを探しています。具体的には、コストとレイテンシのバランスが良いことがわかっているため、ディスクベースの近似最近傍探索アルゴリズムを追加する予定です。また、現在の SIMD サポートを超えてハードウェアアクセラレーションを使うアルゴリズムにより、クエリレイテンシ、インデックス構築時間、価格性能比を改善できる余地も見えています。最後に、ベクトルクエリ全般の性能を高めるため、ベクトル検索のワークロードに特化したキャッシュ手法を検討しています。

前述のとおり、2.12 では FAISS にベクトル量子化のサポートを追加する予定です。ベクトル検索のデプロイでは多くの場合メモリ消費がコストの主な要因になるため、圧縮技術にもさらに投資したいと考えています。そこで、現在の直積量子化 (product quantization) のサポートを、安定性、設定の柔軟性、使いやすさの面で改善する予定です。

クエリ機能の強化も続けます。その中には、長いドキュメントに対するベクトル検索をそのまま使えるようにする計画も含まれます。言語モデルが入力として受け付けられるテキストの量には上限があります。そのため、長いドキュメントは分割し、複数のベクトル (ベクトルチャンク) としてインデックスする必要があります。現在、顧客は独自の仕組みでベクトルチャンクを生成し、クエリ時にそれらを組み立て直して長いドキュメントを取得しています。私たちは、ドキュメントを自動的に分割し、ドキュメント全体として検索できる機能を提供して、開発者の作業を簡単にする予定です。

クエリ機能が高度になるにつれ、開発者からはクエリ結果をもっと理解できるようにしてほしいという要望が寄せられています。改善は段階的に提供する予定です。まず [explain](https://opensearch.org/docs/latest/api-reference/explain/) API を強化し、ハイブリッドクエリの実行計画を詳しく確認できるようにします。次に、ベクトルのスコアリング結果を解釈するための基本的な補助機能を提供します。たとえば、エンコードしたドキュメントと一緒にドキュメントの要約や主要なエンティティを簡単に生成できるようにし、ベクトル検索の結果を調べやすくします。最終的には、説明可能な AI の機能を検索体験に統合し、単語ごとの寄与度などを通じて、埋め込みが生成するスコアに何が影響しているかを把握できるようにしたいと考えています。

最後に、コミュニティがよく使うツールで OpenSearch を十分に使えるよう、LangChain や LlamaIndex などのオープンソースプロジェクトへのコントリビュートも必要に応じて続けます。

### 使いやすさと高い柔軟性の両立

「ニューラル検索の使い勝手」については好意的なフィードバックをいただいています。ユーザーからは、シンプルなクエリインターフェース、シンプルなアプリケーションアーキテクチャ、すぐに使えるワークフローと AI 連携という考え方が評価されています。一方で、ユーザーはフレームワークに高い柔軟性も求めています。そのため、OpenSearch を使った AI アプリケーションを作りやすくする改善は続けつつ、柔軟性を犠牲にする部分は最小限にすることを目指します。

ユーザーが求める多くの AI ユースケースとそのバリエーションに対応できる柔軟性を提供するため、設定可能で再利用できるコンポーネントを組み合わせてパイプラインを構成できるよう、フレームワークを刷新しています。たとえば、モデルを OpenSearch に統合するときにインターフェースを設定できるようにし、テキスト埋め込みモデル以外も統合できるようにしたいと考えています。また、ユーザーが独自のクエリフローを、設定可能なプロセッサの連なりとして組み立てられるようにしたいと考えています。プロセッサには、汎用 ML モデルプロセッサとして動くカスタムモデルなどがあり、フローの各ステップでクエリの入力や結果を補強します。

よくあるユースケースにすぐ取りかかれるよう、あらかじめ組み立てたフローのテンプレートを提供する予定です。テンプレートを使った後も、フローを自由に変更して発展させられます。テンプレートには、マルチモーダル検索などの特定のユースケースに必要な検索パイプラインや AI コネクタといったコンポーネントをプロビジョニングするための、OpenSearch のリソースと設定をまとめます。AI を活用した検索ソリューションに必要なバックエンドの配線作業を簡単にし、柔軟性をほとんど犠牲にせずに使いやすさを高めることを目指しています。

![OpenSearch のノーコード環境で AI フローを組み立てる](/images/opensearch-ai-retrospective/5fd13f176d91.png)
*OpenSearch のノーコード環境で AI フローを組み立てて、AI アプリをより速く構築する ([RFC](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4755))*

### 新しい AI ユースケースのサポート

フローを組み立てる方式によって、既存のユースケースとそのバリエーションに加え、多くの新しい可能性に対応できると考えています。そのユースケースの 1 つが、リランキングのワークフローの構築です。テキスト検索またはベクトル検索で結果を取得し、その結果をリランキングモデル (カスタムモデルや Cohere ReRank などのプロバイダー) に効率よく送るワークフローを組み立てられるようになります。こうしたワークフローにより、さまざまなユースケースが実現できます。たとえば、bi-encoder モデルと cross-encoder モデルを組み合わせるといった最新の手法による検索の関連性向上や、深層学習のレコメンドモデルで結果をリランキングするユーザー単位のパーソナライズです。

また、取り込みの最終段のパイプラインで汎用 ML プロセッサを使えるようになると、メタデータ抽出を自動化してインデックスを充実させる多くのユースケースが実現できます。モデルのインターフェースを設定できる取り込みプロセッサを提供する予定です。これにより、固有表現抽出モデル、コンピュータビジョンの分類器、感情分析モデル、ニューラル機械翻訳など、さまざまなモデルを簡単に統合し、取り込みとインデックスのフローの中でデータを補強できるようになります。

### 機械学習フレームワークの強化

#### ML の拡張性の強化

私たちは、技術プロバイダーがコードを書かずに AI 技術を統合できる、拡張可能な ML フレームワークを OpenSearch 向けに作りました。最初のリリースでは Amazon SageMaker と Amazon Bedrock へのコネクタを作り、Cohere とも協力しました。Cohere は自社の [Embed API](https://docs.cohere.com/reference/embed) 向けのブループリントを作成しました。これらのコネクタにより、モデルの管理方法やニューラル検索を支える仕組みを選べるようになります。OpenSearch 2.9 でのリリース以来、コミュニティから [AI コネクタ](https://opensearch.org/docs/latest/ml-commons-plugin/remote-models/connectors/)のコントリビューションが継続して寄せられていることをうれしく思っています。

```json
{
  "name": "cohere-embed-v3",
  "description": "The connector to public Cohere model service for embed",
  "version": "1",
  "protocol": "http",
  "credential": {
    "cohere_key": "<Your_API_Key>"
  },
  "parameters": {
    "model": "embed-english-v3.0",
    "input_type":"search_document",
    "truncate": "END"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.cohere.ai/v1/embed",
      "headers": {
        "Authorization": "Bearer ${credential.cohere_key}"
      },
      "request_body": "{ \"texts\": ${parameters.texts}, \"truncate\": \"${parameters.truncate}\", \"model\": \"${parameters.model}\", \"input_type\": \"${parameters.input_type}\" }",
      "pre_process_function": "connector.pre_process.cohere.embedding",
      "post_process_function": "connector.post_process.cohere.embedding"
    }
  ]
}
```

*ニューラル検索で使う Cohere Embed V3 コネクタをプロビジョニングするためのブループリント*

将来的には、推論にとどまらず、モデルの学習やデプロイといった機能も提供できるよう、AI サービスと連携するフレームワークを構想しています。OpenSearch を ML のライフサイクルに密接に組み込み、既存の ML 技術と問題なく連携できるようにしたいと考えています。エンドツーエンドの自動化を実現し、モデルを継続的に改善して、検索の関連性と予測から得られる知見を高めたいと考えています。

#### バッチ処理に最適化した推論

来年強化する予定の 1 つが、AI コネクタからバッチ処理に最適化した API やサービスと連携できるようにするフレームワークの拡張です。さまざまな ML モデルを使ってベクトル埋め込みやメタデータを生成し、取り込みパイプラインを簡単に充実させられるようにしたいと考えています。こうした取り込みパイプラインは通常バッチ処理として実行するのが最適なので、バッチワークロードで最適な価格性能比を出せるさまざまなコネクタを使えるようにしたいと考えています。その際も、好みのツールを自由に選べる柔軟性は保ちます。

#### 認定 AI コネクタ

さらに、ユーザーに提供するコネクタの品質基準を保つため、コネクタの認定プロセスを導入する予定です。認定済みのコネクタは、たとえばディストリビューションにデフォルトで同梱するなど、より利用しやすくする予定です。

認定を受けたコネクタの作成者は、追加の特典も受けられます。たとえば、Amazon OpenSearch Service の統合カタログにコネクタを掲載できる可能性があります。統合カタログを使うと、AWS の顧客はマネージドクラスタにコネクタをインストールするためのインフラストラクチャと OpenSearch リソースの作成を自動化できます。現在、コネクタをインストールするには、ドキュメントからコネクタのブループリントをコピーする必要があります。その後、OpenSearch のモデル定義や IAM ポリシーなどの OpenSearch と AWS のリソースを手作業で作成しなければなりません。統合カタログによる自動化で、顧客は AI 連携を使いやすくなります。また、認定コネクタの作成者は、市場展開の目標達成を後押しする仕組みを優先的に利用できます。

![Amazon OpenSearch Service コンソールの統合カタログ](/images/opensearch-ai-retrospective/87becabf9f88.png)
*Amazon OpenSearch Service コンソールの統合カタログ*

#### モデル管理

フレームワークの最初のリリースには、ML モデルの応答状況を監視する[管理者向け UI](https://opensearch.org/docs/2.11/ml-commons-plugin/ml-dashboard/) が含まれていました。この UI は、AI を活用したクエリの品質を保ち、ML ワークロードのトラブルシューティングをするのに役立ちます。

次は、OpenSearch Dashboards にモデルレジストリの UI を用意し、開発者、データサイエンティスト、MLOps エンジニアが統合したモデルをより簡単に管理できるようにしたいと考えています。ユーザーはこのダッシュボードから、クラスタ上でホストするモデルや外部でホストするモデルを登録・デプロイできるようになります。チームは、モデルのデプロイプロセスやバージョン管理などを統制しながら、利用できる ML モデルを簡単に共有し、保護し、見つけられるようになります。

![OpenSearch Dashboards のモデルレジストリで統合したモデルを管理する](/images/opensearch-ai-retrospective/29aea0e1e727.png)
*OpenSearch Dashboards のモデルレジストリで統合したモデルを管理する*

### 予測

最後に、[異常検知](https://opensearch.org/docs/2.11/observing-your-data/ad/index/)機能と同じように、ML の専門家でなくても OpenSearch で管理しているデータから予測を生成できるようにしたいと考えています。たとえば、運用チームが膨大な時系列メトリクスの中から傾向を自動的に検出し、先回りして監視できるようにしたいと考えています。リソースの過剰使用の予測を見えるようにして、問題を未然に防げるようにすることが目標です。ML の専門家でなくても、OpenSearch Dashboards 上で予測器 (forecaster) を設定できるようになります。予測器は、設定した OpenSearch のデータソースで継続的に学習し、予測を生成します。

![世界中のサーバー群の CPU 使用率を予測する](/images/opensearch-ai-retrospective/f6343903f81e.png)
*世界中のサーバー群の CPU 使用率を予測する ([RFC](https://github.com/opensearch-project/ux/issues/70))*

### OpenSearch の AI と機械学習の未来を一緒に作りましょう

2024 年の OpenSearch の AI と機械学習の取り組みを楽しみにしていてください。いつもどおり、ロードマップについてのフィードバックをお待ちしています。[フォーラム](https://forum.opensearch.org/t/feedback-whats-on-your-wishlist-for-opensearch-ai-and-machine-learning-capabilities-in-2024/17099)やコミュニティの[機能リクエストフォーム](https://github.com/opensearch-project/.github/issues/new/choose)からご意見をお寄せください。取り組みの優先順位を決める参考にします。

また、本記事で取り上げた 2023 年の AI/ML 機能について詳しく知りたい方は、これらのトピックについて公開した以下の技術ブログ記事を参照してください。

- [Using and building OpenSearch AI connectors](https://community.aws/content/2ZUiRDEKnIg0PiwPevVTaJ7B9qg/introduction-to-opensearch-models)
- [Efficient filtering for vector search](https://opensearch.org/blog/efficient-filters-in-knn/)
- [Byte-quantized vectors in OpenSearch](https://opensearch.org/blog/byte-quantized-vectors-in-opensearch/)
- [Improve search relevance with hybrid search, generally available in OpenSearch 2.10](https://opensearch.org/blog/hybrid-search/)
- [Improving document retrieval with sparse semantic encoders](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)
