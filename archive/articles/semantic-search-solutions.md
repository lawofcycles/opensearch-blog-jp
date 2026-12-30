---
title: "[翻訳] OpenSearch でセマンティック検索エンジンを構築する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "semanticsearch", "machinelearning", "transformer", "vectorsearch"]
publication_name: "opensearch"
published: true
published_at: 2023-02-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/semantic-search-solutions/

セマンティック検索を使うと、検索エンジンがクエリの意味を理解できるようになります。キーワードだけを考慮する従来の検索と違い、セマンティック検索はキーワードが検索の文脈の中で持つ意味も考慮します。そのため、ディープニューラルネットワーク (DNN) に基づくセマンティック検索エンジンは、自然言語のクエリに人間に近い形で答えられます。本記事では、セマンティック検索の概要と、OpenSearch でセマンティック検索を実装する方法を説明します。セマンティック検索になじみがない方は、このまま読み進めて基本的な概念を確認してください。OpenSearch で事前学習済みモデルやカスタムモデルを使ったセマンティック検索ソリューションを構築する方法だけを知りたい方は、後半の「OpenSearch でのセマンティック検索ソリューション」セクションまで読み飛ばしてください。

## セマンティック検索とキーワード検索の違い

キャプション付きの公開画像のデータセットを考えてみてください。このデータセットに対して [**Wild West**](https://en.wikipedia.org/wiki/American_frontier) (西部開拓時代) というクエリを投げたら、何が返ってくるべきでしょうか。人間であれば、カウボーイ、荒馬 (bronco)、ロデオの画像が返ってくると期待するはずです。これらの結果には **wild** という語も **west** という語も含まれていませんが、関連性があるのは明らかです。しかし、[BM25](https://en.wikipedia.org/wiki/Okapi_BM25) のようなキーワードベースの検索システムは、共通する語がないというまさにその理由で、カウボーイの画像を返しません。キーワードの類似度では測れない関連性があることは明らかです。人間は関連性をもっと広い意味で捉えており、そこには意味の理解、文脈の把握、世の中の一般的な知識が含まれます。セマンティック検索では、これと同じことができるシステムを構築したいと考えています。

キーワード検索とセマンティック検索を比較するため、以下の画像に **Wild West** の検索結果を示します。左が BM25、右が [DNN](https://en.wikipedia.org/wiki/Deep_learning) による結果です。

![](/images/semantic-search-solutions/ed18b7daaa10.jpg)

左のキーワード検索では、**West** Virginia University や **wild** animal が上位に出ています。右の結果では、どのキャプションにも **wild** や **west** という語は含まれていませんが、キャプション内の別の語がクエリにより近い一致の根拠になっています。

## エンベディング空間での検索

DNN は、画像、動画、文のいずれであっても、すべてをベクトルとして扱います。画像生成、画像分類、Web 検索など、DNN が行う処理はどれもベクトルに対する何らかの演算として表現できます。これらのベクトルは非常に高次元 (1,000 次元程度) の空間に存在し、ベクトルの正確な位置と向きがベクトルエンベディングを決めます。ニューラルネットワークは、似ているもの同士を近くに、似ていないもの同士を遠くに配置するようにベクトルエンベディングを生成、つまり「学習」します。以下の画像では、**Wild West** と **Broncos** という語が近いベクトルに対応しており、どちらも **Basketball** のベクトルからは遠く離れています。これは期待どおりの結果です。

![](/images/semantic-search-solutions/f3452167f064.jpg)

Web 検索の場合、ニューラルネットワークはデータベース内のすべてのドキュメントについてベクトルエンベディングを生成します。検索時には、ネットワークがクエリのベクトルを生成し、[k-NN](https://opensearch.org/docs/latest/search-plugins/knn/index/) などの近似最近傍探索を使って、クエリベクトルに最も近いドキュメントベクトルをすべて見つけます。似たテキストのベクトルは互いに近くに配置されるので、最近傍探索は類似ドキュメントの検索と同じ意味になります。

大きなニューラルネットワークほど表現力の高いエンベディングを学習するため、検索の品質はニューラルネットワークのアーキテクチャとサイズに大きく左右されます。そうした大規模なニューラルネットワークの例が *Transformer* です。

## Transformer

[*Transformer*](https://en.wikipedia.org/wiki/Transformer_%28machine_learning_model%29) は、さまざまなタスクで高い性能を示す最先端のニューラルネットワークです。Transformer は、数百万冊の書籍、Wikipedia のページ、Web ページなどを含む大量のデータで学習します。この学習によって、世の中の知識や自然言語の理解を必要とするタスクで性能が上がります。たとえば Transformer は、多くのテキストドキュメントで **cowboy** という語が **Wild West** という語の近くに出現しやすいことを学習し、その結果として両者のベクトルを近くに配置します。こうした Transformer をさらに `(クエリ, 関連する文章)` のペアからなるデータで追加学習 (*ファインチューニング*) すると、関連する文章を検索結果の上位に順位付けするよう学習します。このようにファインチューニングされた Transformer アーキテクチャはいくつか公開されており、そのまま Web 検索に使えます。

ただし、特定の種類のデータで学習した Transformer は、学習したドメイン以外のデータでは性能が下がります。これは機械学習アルゴリズムに共通する問題です。解決策の 1 つは、できるだけ多くのドメインのデータで Transformer を学習させることです。原理的には、十分に大きなネットワークを膨大なデータで学習させれば、すべてを「学習」してくれると期待できます。しかし実際には、さまざまなドメインのデータを入手できないことのほうが多いという問題があります。たとえば、医療、金融、e コマースの分野で `(クエリ, 関連する文章)` のペアを公開データとして入手できる組織はほとんどありません。私たちはこの問題に対し、合成クエリ生成という手法を使った解決策を提供しています。

本記事の残りでは、OpenSearch でセマンティック検索ソリューションを構築する方法を説明します。

## OpenSearch でのセマンティック検索ソリューション

OpenSearch でセマンティック検索エンジンを構築するときに使えるモデルは 2 種類あります。

- **事前学習済みモデル**: 公開リポジトリからダウンロードしてすぐに使えるモデルです。
- **チューニング済みモデル**: 合成クエリ生成を使ったカスタムモデルです。

どちらを選んでも、高性能な検索エンジンを簡単に実装できます。ただし、それぞれにトレードオフがあります。事前学習済みモデルのほうが手軽に使えますが、チューニング済みモデルのほうが性能は高くなります。

### オプション 1: 事前学習済みモデルを使ったセマンティック検索

すぐに使える事前学習済みモデルは、セットアップの手間が少なく、学習にかかる時間と労力も省けます。OpenSearch で事前学習済みモデルを使ったソリューションを構築する手順は以下のとおりです。

1. **モデルを選びます**。HuggingFace で公開されている [TAS-B](https://huggingface.co/sentence-transformers/msmarco-distilbert-base-tas-b) モデルをお勧めします。このモデルは、すべてのドキュメントを 768 次元のベクトルに変換します。[MS Marco](https://huggingface.co/datasets/ms_marco) データセットで学習しており、MS Marco 以外のドメインに属するデータセットでも優れた性能を示しています [[BEIR 2021](https://arxiv.org/abs/2104.08663)]。
2. **モデルが高性能な環境に適した形式になっていることを確認します**。TAS-B モデルをはじめとする主要なモデルは、[すでに適切な形式に変換されたものをダウンロード](https://opensearch-project.github.io/opensearch-py-ml/reference/pre_trained_models.html)できます。別のモデルを使う場合は、モデルをダウンロードしてから [Demo Notebook to trace Sentence Transformers model](https://opensearch-project.github.io/opensearch-py-ml/examples/demo_tracing_model_torchscript_onnx.html) の手順に従い、[TorchScript](https://pytorch.org/docs/stable/jit.html) や [ONNX](https://onnx.ai/) などの高性能な環境に適した形式に変換します。
3. **モデルを OpenSearch クラスターにアップロードします**。[model-serving framework](https://opensearch.org/docs/latest/ml-commons-plugin/model-serving-framework/) を使ってモデルを OpenSearch クラスターにアップロードします。クラスター上でこのモデルが、データセット内のドキュメントのベクトルインデックスを作成します。
4. **このモデルを使って検索します**。OpenSearch の [Neural Search プラグイン](https://opensearch.org/docs/2.5/neural-search-plugin/index/)を使って、クエリ時に k-NN 検索を作成します。k-NN 検索の作成方法は、[Similar document search with OpenSearch](https://opensearch.org/blog/similar-document-search) の記事の手順を参照してください。

セマンティック検索の性能に関心のある方に向けて、今後の記事で、詳細なベンチマーク結果を公開する予定です。その記事には、クエリのレイテンシー、インジェストのレイテンシー、クエリのスループットなどのベンチマークデータを含めます。

### オプション 2: チューニング済みモデルを使ったセマンティック検索

カスタムソリューションを構築するには、対象ドメインの `(クエリ, 関連する文章)` のペアからなるデータセットを用意し、そのドメインで高い性能が出るようにモデルを学習させるのが理想です。しかし OpenSearch の利用シーンでは、文章はあってもクエリがないことがよくあります。合成クエリ生成は、人工的なクエリを自動で生成することでこの問題を回避する手法です。たとえば、以下の画像の左にある文章を与えると、合成クエリ生成器は右に示すような質問を自動で生成します。

![](/images/semantic-search-solutions/f3fb37e10d64.png)

このような `(クエリ, 文章)` のペアを複数使って、TAS-B のような中規模の Transformer モデルを学習させます。私たちはこの手法を使って、文章からクエリを生成できる大規模な機械学習モデルを学習させ、公開しました。

**性能**

私たちは、この手法の性能を測定するためにいくつかのテストを行いました。9 種類の難易度の高いデータセットについて合成クエリを生成し、生成したクエリを含むデータセットで TAS-B モデルを学習させました。このソリューションを BM25 と組み合わせると、BM25 単体と比べて検索の関連性が 15% 向上しました ([nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain) で測定)。また、文章 1 件あたりに生成する合成クエリの数が検索性能に大きく影響し、クエリが多いほど性能が高くなることもわかりました。さらに、合成クエリ生成モデルのサイズも後段の性能に影響することがわかりました。モデルが大きいほど良い合成クエリが生成され、その結果としてより良い TAS-B モデルができます。

**試してみる**

合成クエリ生成モデルを試すには、[Demo Notebook for Sentence Transformer Model Training, Saving and Uploading to OpenSearch](https://opensearch-project.github.io/opensearch-py-ml/examples/demo_transformer_model_train_save_upload_to_openSearch.html) のエンドツーエンドのガイドに従ってください。このノートブックを実行すると、手元のコーパスに合わせてチューニングしたカスタム TAS-B モデルが作成されます。その後、[Similar document search with OpenSearch](https://opensearch.org/blog/similar-document-search) の記事の手順に従ってモデルを OpenSearch クラスターにアップロードし、クエリ時に使用できます。

## 今後の予定

セマンティック検索についてのご意見やご提案は、[OpenSearch フォーラム](https://forum.opensearch.org/)にお寄せください。

今後数か月のうちに、ベンチマーク調査の記事、カスタムソリューションをセットアップするためのエンドツーエンドのガイド、新しいモデルや改良されたニューラル検索アルゴリズムについての記事を公開する予定です。

## 参考文献

- Attention is all you need, Vaswani et al. https://doi.org/10.48550/arxiv.1706.03762
- Language Models are Unsupervised Multitask Learners, Radford et al. https://d4mucfpksywv.cloudfront.net/better-language-models/language-models.pdf
- Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks, Reimers et al. https://www.sbert.net/index.html
- Efficiently Teaching an Effective Dense Retriever with Balanced Topic Aware Sampling, Hofstätter et al. https://doi.org/10.48550/arXiv.2104.06967
- Synthetic QA Corpora Generation with Roundtrip Consistency, Alberti et al. https://aclanthology.org/P19-1620/
- Embedding-based Zero-shot Retrieval through Query Generation, Liang et al. https://doi.org/10.48550/arXiv.2009.10270
