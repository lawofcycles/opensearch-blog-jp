---
title: "[翻訳] OpenSearch のセマンティック検索の基礎: アーキテクチャ、ベンチマーク、組み合わせ戦略"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "semanticsearch", "machinelearning", "neuralsearch", "benchmark"]
publication_name: "opensearch"
published: true
published_at: 2023-03-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/semantic-science-benchmarks/

以前の[ブログ記事](https://opensearch.org/blog/semantic-search-solutions/)では、OpenSearch でセマンティック検索エンジンを構築するさまざまな方法を紹介しました。本記事では、その背後にある理論をさらに掘り下げます。キーワードベースの検索とニューラル検索を組み合わせる利点、アーキテクチャとモデルの選択肢、ベンチマークテストとその結果を説明します。

- [セクション 1](#セクション-1%3A-概要) では、提案するソリューションの概要と主な結果をまとめます。
- [セクション 2](#セクション-2%3A-ファインチューニング済み-transformer-の作成) では、ソリューションを作成し、自分のドキュメントコーパスに合わせてファインチューニングする手順を説明します。
- [セクション 3](#セクション-3%3A-組み合わせの方法) と[セクション 4](#セクション-4%3A-正規化とその他の組み合わせ方法) では、組み合わせ戦略と正規化の方法の違いが検索の関連性にどう影響するかを説明します。
- [セクション 5](#セクション-5%3A-長所と制約) では、実験から得られた結論を示します。
- [付録](#付録)では、ベンチマークに使ったテストデータセットについて補足します。

## セクション 1: 概要

検索エンジンは、**キーワード** による検索と **自然言語** による検索の両方でうまく機能する必要があります。

BM25 は、クエリに **キーワード** が含まれる場合に関連性の高い検索結果を返すのが得意です。キーワードベースの検索は非常に高速で安定していますが、キーワードでは自然言語の意味を表しきれないため、本質的な弱点があります。

Transformer のような大規模ニューラルネットワークは、クエリの理解に **自然言語** の理解 (同義語の扱いなど) が必要な場合に高い性能を発揮します。ただし、最大規模の Transformer モデルであっても、学習データの分布に含まれないデータでは性能が下がります。

2 つの検索手法は互いの弱点を補い合うので、両者を組み合わせたソリューションを検討するのは自然な流れです。また、ほとんどのドキュメントコーパスには、キーワードの一致が必要なドキュメントと意味の理解が必要なドキュメントの両方が含まれています。たとえば、EC サイトの靴のデータセットは、`“12 US Men”` のような非常に具体的なキーワードでも、`“fashionable comfortable running shoes”` (おしゃれで履き心地のよいランニングシューズ) のような自然言語のフレーズでも検索できる必要があります。

### ベンチマークの評価指標とテストデータセット

ソリューションをベンチマークするには、検索の関連性を測る **評価指標** と **テストデータセット** を選ぶ必要があります。

**評価指標** には、情報検索で広く使われている [nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain) を選びました。

**テストデータセット** には、ドメイン、クエリ長、ドキュメント長、コーパスサイズが幅広く異なる 10 個のデータセットを選びました。各テストデータセットには、クエリ、ドキュメント、関連性判定のリストが含まれます。関連性判定は人間の専門家がアノテーションしたもので (詳細は[付録](#付録)を参照してください)、通常は 2 値のラベル (関連ありが `1`、関連なしが `0`) で表されます。10 個のうち 9 個は、検索エンジンのベンチマークによく使われるテストデータセット集である [BEIR](https://arxiv.org/abs/2104.08663) チャレンジのものです。残りの 1 個は、商品検索向けの [Amazon ESCI](https://github.com/amazon-science/esci-data) チャレンジのデータセットです。これら 10 個のデータセットは、EC、COVID-19 の統計、個人の資産管理、量子物理学など、複数のドメインにまたがります。

### ゼロショットの条件

ほとんどの検索システムは学習データとは異なるデータセットに対して運用されます。そのため、ソリューションのベンチマークは、モデルが一度も見たことのないデータ、つまり *ゼロショット* の条件で行う必要がありました。今回のモデルは、10 個のテストデータセットとは分布が重ならないデータだけで学習しています。これは、train / dev / test に分割してモデルを学習する方法とは異なる点に注意してください。そちらの方法では、モデルを train 分割で学習し、取り分けておいた dev 分割と test 分割で評価します。今回の実験では、テストデータセットは学習データとは異なる分布から取られています。

### 結果のまとめ

以前の[ブログ記事](https://opensearch.org/blog/semantic-search-solutions/)では、事前学習済み Transformer + BM25 と、ファインチューニング済み Transformer + BM25 の 2 つのセマンティック検索ソリューションを提案しました。以降のセクションでは、Transformer と BM25 の組み合わせ方を詳しく説明します。次の表は、事前学習済みとファインチューニング済みの Transformer (TAS-B) をそれぞれ BM25 と組み合わせた場合の、10 個のテストデータセットにおける nDCG@10 のベンチマーク結果をまとめたものです。組み合わせ戦略 (調和平均、算術平均、幾何平均) の定義は[セクション 3](#セクション-3%3A-組み合わせの方法) を参照してください。

| | BM25 | 事前学習済み Transformer + BM25 (調和平均) | ファインチューニング済み Transformer + BM25 (算術平均) | ファインチューニング済み Transformer + BM25 (幾何平均) |
|---|---|---|---|---|
| NFCorpus | 0.343 | 0.346 | **0.369** | 0.367 |
| Trec-Covid | 0.688 | 0.731 | 0.752 | **0.79** |
| ArguAna | 0.472 | 0.482 | **0.527** | 0.526 |
| FiQA | 0.254 | 0.281 | **0.364** | 0.350 |
| Scifact | 0.691 | 0.673 | **0.728** | 0.727 |
| DBPedia | 0.313 | **0.395** | 0.373 | 0.392 |
| Quora | 0.789 | 0.847 | **0.874** | 0.872 |
| Scidocs | 0.165 | 0.173 | **0.184** | **0.184** |
| CQADupStack | 0.325 | 0.333 | 0.3673 | **0.377** |
| Amazon ESCI | 0.081 | 0.088 | **0.091** | **0.091** |
| **BM25 に対する平均的な性能向上** | **N/A** | **6.42%** | **14.14%** | **14.93%** |

ファインチューニング済み Transformer の作成方法は[セクション 2](#セクション-2%3A-ファインチューニング済み-transformer-の作成) で説明します。結果の詳細に関心がある場合は、[セクション 3](#セクション-3%3A-組み合わせの方法) と[セクション 4](#セクション-4%3A-正規化とその他の組み合わせ方法) に進んでください。

## セクション 2: ファインチューニング済み Transformer の作成

ファインチューニングしたソリューションを理解するには、まず事前学習済みのソリューションとその長所・制約を把握する必要があります。事前学習済みのソリューションは、最先端のニューラル検索モデル (neural retriever) と BM25 を組み合わせたものです。最良の結果を得るために、ニューラル検索モデルと BM25 を組み合わせるさまざまな方法を実験で比較しました。

ニューラル検索モデルは、まずコーパス内の全ドキュメントのベクトルインデックスを作成し、実行時に k-NN クエリで検索します。このモデルは、ラベル付きの `(query, passage)` ペアを読み込んで、関連するドキュメント同士を近くに、関連しないドキュメントを遠くに配置するよう学習しています。ゼロショットの条件では、学習データはテストデータセットとは異なる点を思い出してください。[TAS-B](https://huggingface.co/sentence-transformers/msmarco-distilbert-base-tas-b) は [MS Marco](https://huggingface.co/datasets/ms_marco) データセットで学習した、広く使われている最先端のモデルで、ゼロショットでも一定以上の性能を示すことがわかっています [2]。[DistilBert](https://huggingface.co/docs/transformers/model_doc/distilbert) のチェックポイントを使っており、パラメータ数は 6,600 万、埋め込みの次元数は 768 です。

[MPNet](https://huggingface.co/docs/transformers/model_doc/mpnet) など、同等以上の性能を示すモデルもほかにあります。しかし、これらのモデルは一部のテストデータセットを含む大量のデータで学習しているため、ゼロショットの性能としてベンチマークするのは困難です。

ゼロショットの条件で取り組む理由の 1 つは、対象ドメインの教師データが手に入らないことが多い点です。正確に言うと、対象ドメインのパッセージはあっても、クエリや `(query, relevant passage)` ペアは手に入りません。もしそうしたデータがあれば、それを使って Transformer モデルをファインチューニングするのが理想的です。ファインチューニングした Transformer は、事前学習済みの Transformer よりも確実に高い性能を示します [2]。

一方、ドメイン固有のデータがない場合でも、大規模言語モデル (LLM) を使ってパッセージから人工的なクエリを作成できます。このセクションの残りでは、合成クエリを生成し、それを使って自分のコーパスに合わせてファインチューニングしたモデルを作る方法を説明します。前述の表のとおり、ファインチューニング済みモデルは事前学習済みモデルよりも高い性能を示します。

ファインチューニング済みモデルの作成は、次の 3 つのステップで構成されます。

1. クエリ生成用の LLM を入手する。
2. クエリ生成モデルを使って、コーパスから合成クエリを作成する。
3. 合成コーパスで小さなモデル (TAS-B など) を学習する。

[Demo Notebook for Sentence Transformer Model Training, Saving and Uploading to OpenSearch](https://opensearch-project.github.io/opensearch-py-ml/examples/demo_transformer_model_train_save_upload_to_openSearch.html) を使うと、選んだコーパスに対してこれらのステップをすべて自動で実行できます。

***今後、より良い合成クエリを生成し、後段の検索性能を高められる、より新しく強力なクエリ生成用 LLM をリリースする予定です。***

### 2.1. クエリ生成モデルの入手

自由形式のテキスト生成に使える LLM は数多く公開されています。しかし、クエリを生成するよう学習されたモデルはほとんどありません。私たちの知る限り、クエリ生成用の GPT 型 (つまりデコーダーのみの) LLM は公開されていません。

そこで、15 億パラメータの GPT2-XL モデルを合成クエリ生成用にファインチューニングしてリリースしました。このモデルは[ダウンロード](https://artifacts.opensearch.org/models/ml-models/amazon/gpt/GPT2_xl_sqg/1.0.0/GPT2_xl_sqg.zip)できます。デモノートブックはこのモデルを自動でダウンロードします。このモデルは、MS Marco と [Natural Questions](https://huggingface.co/datasets/natural_questions) (NQ) のデータセットでファインチューニングしています。どちらも情報検索の分野で有名な高品質のデータセットで、人間が作成したクエリと、各クエリに答える対応パッセージまたはドキュメントで構成されています。各 `(query, passage)` ペアから、次の学習サンプルを作成しました。

`<startoftext> passage <QRY> query <endoftext>`

上の式で山かっこに囲まれた特殊トークンは、それぞれテキストの開始、クエリの開始、テキストの終了を表します。損失関数には[自己回帰型](https://s3-us-west-2.amazonaws.com/openai-assets/research-covers/language-unsupervised/language_understanding_paper.pdf)の[交差エントロピー](https://pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)損失を使います。つまり、モデルはそれまでの単語から次の単語を予測するように学習します。オプティマイザーには [AdamW](https://pytorch.org/docs/stable/generated/torch.optim.AdamW.html) を使い、学習率は 2e-5、スケジュールはウォームアップ 5,500 ステップの[線形スケジュール](https://huggingface.co/docs/transformers/main_classes/optimizer_schedules#transformers.get_linear_schedule_with_warmup)としました。学習は 8 基の Tesla V100 GPU で、バッチサイズ 24、4 エポック行いました。

NQ からは、長い回答を持ち、表を含まないサンプルだけを使いました。その結果、約 11 万件の `(passage, query)` ペアが得られ、パッセージ長の中央値は 104 単語でした。MS Marco からは train 分割と validation 分割を使い、55 万 9,000 件の `(passage, query)` ペアを得ました。パッセージ長の中央値は 52 単語です。

### 2.2. 合成コーパスの作成

モデルをダウンロードしたあと、デモノートブックはそのモデルを使って合成データを生成します。

ノートブックは GPU を搭載したマシンで実行することを推奨します。今回は 16 GB の GPU を 8 基搭載した p3.x16large EC2 インスタンスを使いました。

100 万件のドキュメントに対してドキュメントあたり 16 件のクエリを生成するのにかかる時間は、合計で約 48 時間です。生成時間はドキュメント数に比例して増えますが、バッチサイズを大きくすると短縮できます。

生成フェーズでは、デフォルトの temperature 1、top-p 0.95、top-k 50 でトークンをサンプリングしました。モデルから見ると、トークンは文を構成する最小単位です。トークンは単語に似ていますが、1 つの単語が複数のトークンに分割されることがあります。単語をトークンに分割すると、語彙のサイズが大きくなりすぎるのを防げます。たとえば、ある言語に "internet"、"international"、"net"、"national" の 4 つの単語しかないとします。この場合、これらの単語を "inter"、"national"、"net" の 3 つのトークンに分割すると、必要な領域を減らせます。

これらのハイパーパラメータとテキスト生成への影響については、[Hugging Face のブログ記事](https://huggingface.co/blog/how-to-generate)を参照してください。直感的には、temperature、top-k、top-p の値を大きくするほど、多様なサンプルが得られます。生成するクエリの最大長は 25 トークンとしました。また、`repetition_penalty` を 1.2 に設定し、トークンの繰り返しがないクエリをモデルが作成するよう促しました。クエリの生成後、ノートブックは公開されている [Detoxify](https://pypi.org/project/detoxify/) パッケージを使ったクエリフィルタリングモデルを自動で適用し、有害なクエリを取り除きます。

### 2.3. 合成コーパスによる TAS-B のファインチューニング

前のステップで作成した合成コーパスを使って、事前学習済みの検索用の小さな言語モデルをファインチューニングします。デモノートブックは事前学習済みの TAS-B モデルをダウンロードし、残りのステップを自動で実行します。モデルは、関連するクエリとパッセージの内積を最大化し、同時にクエリと関連しないパッセージの内積を最小化するよう学習します。この手法は文献では *対照学習 (contrastive learning)* と呼ばれています。

対照学習は、バッチ内ネガティブ (in-batch negatives) と対称な損失を使って実装しました。損失はバッチ $B$ ごとに定義されます。ここで *バッチ* とは、クエリとパッセージのペアの部分集合です。$p$ をパッセージのベクトル表現、$q$ をクエリのベクトル表現とします。$Q$ をバッチ $B$ 内のクエリの集合とし、$Q = \{q_1, q_2, \dots, q_{|B|}\}$ とします。同様に $P$ をパッセージの集合とし、$P = \{p_1, p_2, \dots, p_{|B|}\}$ とします。バッチ $B$ に対する損失 $\mathcal L$ は次の式で表されます。

$$
\mathcal L = C(Q, P) + C(P, Q) \tag{1}
$$

ここで、

$$
C(Q, P) = -\sum_{i=1}^{|B|} \log \left(\frac{sim(q_i, p_i)}{sim(q_i, p_i) + \sum_{j \neq i}^{|B|} sim(q_i, p_j)}\right) \tag{2}
$$

および

$$
sim(q, p) = \exp(q^T \cdot p) \tag{3}
$$

です。

全体の損失は、すべてのバッチの損失の合計です。

多くのモデルはコサイン類似度ではなく内積の類似度で学習しているため、クエリとパッセージのベクトルが正規化されているとは限らない点に注意してください。あるバッチに対する損失は、$C(Q,P)$ と $C(P,Q)$ の 2 つの項で構成されます。式 (2) の $C(Q,P)$ は、$i$ と $j$ についての和の順序を入れ替えられないため、$Q$ と $P$ について対称ではありません。式 (1) で 2 つの項を足し合わせることで、損失が対称になります。

損失は、式 (2) の対数の引数が 1 に近づくほど小さくなります。つまり、$C(Q,P)$ を最小化することは、$sim(q_i, p_i)$ を最大化し、$i \neq j$ のときの $sim(q_i, p_j)$ を最小化することと同じです。ここでは、データをランダムにシャッフルすれば、バッチ $B$ 内のクエリ $q_i$ とパッセージ $p_j$ は $i \neq j$ のとき互いに無関係であると仮定しています。この目的を達成するため、モデルは関連するクエリとパッセージのペア $(q_i, p_i)$ を近くに、関連しないペア $(q_i, p_j)$ を遠くに配置するよう学習します。この手法は *バッチ内ネガティブサンプリング (in-batch negative sampling)* と呼ばれ、密ベクトル検索モデル (dense retriever) の学習に広く使われています [7]。

モデルの学習には AdamW オプティマイザーを使い、学習率 2e-5、ウォームアップ 1 万ステップの線形スケジュールを使うスケジューラーで 10 エポック学習しました。バッチサイズを大きくするとバッチ内ネガティブが増え、より良いモデルが得られます。一方で、バッチサイズを大きくすると GPU のメモリ不足が起きることもあるため、GPU のメモリ量に応じて選ぶ必要があります。また、パッセージあたりの合成クエリ数を増やすと、より良いファインチューニング済みモデルが得られることもわかりました。ただし、合成クエリの数を増やすと生成時間と学習時間が長くなり、ある時点からは増やしても効果が頭打ちになります。今回の実験では、ドキュメントあたり平均 24 件のクエリを作成しました。

## セクション 3: 組み合わせの方法

Transformer と BM25 の組み合わせには、算術平均、幾何平均、調和平均の 3 つの方法を主に使いました。いずれの組み合わせ方法でも、BM25 では上位 9,999 件、[ニューラルクエリ](https://opensearch.org/docs/latest/search-plugins/neural-search/)では上位 250 件のドキュメントを取得しました。それぞれのスコアの集合は L2 ノルムで正規化しました。正確には、スコアのリスト $b=[b_1, b_2, \dots]$ を次の式で正規化しました。

$$
\tilde{b_i} = \frac{b_i}{{\lVert b \rVert}_2}
$$

BM25 のスコアのリスト $b$ とニューラル検索のスコアのリスト $n$ から、組み合わせたスコア $s$ を次のように計算できます。

$$
s_i = \left\{
\begin{array}{ll}
\frac{\tilde{b_i}+\tilde{n_i}}{2}, & arithmetic\ mean \\
\sqrt{\tilde{b_i}\tilde{n_i}}, & geometric\ mean \\
\frac{2\tilde{b_i}\tilde{n_i}}{\tilde{b_i}+\tilde{n_i}}, & harmonic\ mean
\end{array}
\right.
$$

上から順に算術平均 (arithmetic mean)、幾何平均 (geometric mean)、調和平均 (harmonic mean) です。

ファインチューニング済みモデルは、クエリ生成モデルが作成した合成クエリで 10 エポック学習しています。NFCorpus、ArguAna、FiQA などの小さなデータセットではパッセージあたり 32 件のクエリを作成し、大きなデータセットではパッセージあたりのクエリ数を減らしました。具体的には、CQADupStack ではパッセージあたり 26 件、Amazon ESCI では 16 件のクエリを作成しました。

次の表に、10 個のテストデータセットでこれらのスコアを組み合わせた結果を示します。

| | BM25 | TAS-B | TAS-B + L2 ノルム (算術平均) | TAS-B + L2 ノルム (調和平均) | TAS-B + L2 ノルム (幾何平均) | ファインチューニング済み | ファインチューニング済み + L2 ノルム (算術平均) | ファインチューニング済み + L2 ノルム (調和平均) | ファインチューニング済み + L2 ノルム (幾何平均) |
|---|---|---|---|---|---|---|---|---|---|
| NFCorpus | 0.343 | 0.319 | 0.346 | 0.35 | 0.348 | 0.301 | 0.37 | 0.365 | **0.367** |
| Trec-Covid | 0.688 | 0.481 | 0.732 | 0.731 | 0.735 | 0.577 | 0.752 | 0.788 | **0.79** |
| ArguAna | 0.473 | 0.427 | 0.485 | 0.482 | 0.484 | 0.492 | **0.527** | 0.511 | 0.526 |
| FiQA | 0.254 | 0.3 | 0.289 | 0.281 | 0.282 | 0.314 | **0.364** | 0.326 | 0.35 |
| Scifact | 0.691 | 0.643 | 0.686 | 0.691 | 0.687 | 0.623 | **0.728** | 0.722 | 0.728 |
| DBPedia | 0.32 | 0.384 | 0.341 | **0.395** | 0.359 | 0.342 | 0.373 | 0.392 | 0.392 |
| Quora | 0.789 | 0.835 | 0.836 | 0.847 | 0.841 | 0.855 | **0.874** | 0.87 | 0.872 |
| Scidocs | 0.165 | 0.149 | 0.17 | 0.17 | 0.17 | 0.154 | **0.184** | 0.181 | **0.184** |
| CQADupStack | 0.325 | 0.314 | 0.343 | 0.337 | 0.34 | 0.357 | 0.367 | 0.352 | **0.377** |
| Amazon ESCI | 0.081 | 0.071 | 0.085 | 0.088 | 0.087 | 0.074 | **0.091** | 0.09 | **0.091** |
| **BM25 に対する平均変化率 (%)** | N/A | -3.52 | 4.89 | 6.7 | 5.49 | -0.08 | 14.14 | 12.37 | **14.91** |

全体として、ファインチューニング済みモデルを算術平均または幾何平均で組み合わせると、従来のキーワード検索 (BM25) に比べて nDCG@10 が 15% 近く向上します。

事前学習済みの TAS-B モデルでは調和平均の組み合わせが、ファインチューニングしたカスタムモデルでは算術平均と幾何平均の組み合わせが最も良い結果になりました。なお、あるクエリに対して、密ベクトル検索の結果にだけ含まれ、BM25 の結果には含まれないドキュメントが存在する場合があります。その場合は、そのドキュメントの BM25 スコアを 0 とみなします。逆に、BM25 の結果にだけ含まれるドキュメントについては、ニューラルクエリのスコアを 0 とみなします。

## セクション 4: 正規化とその他の組み合わせ方法

BM25 とニューラル検索のスコアはスケールが異なるため、両者を正規化する方法は 1 つに決まりません。このセクションでは、正規化が nDCG@10 に与える影響を実験で示し、最も有用で安定した方法を見極める手がかりにします。

### 4.1. 正規化なしと L2 正規化の比較

次の表のとおり、min-max 正規化を適用した場合と、正規化をまったく適用しない場合の結果を比較しました。

| | BM25 | TAS-B 調和平均 (正規化あり) | TAS-B 調和平均 (正規化なし) | ファインチューニング済み 算術平均 (正規化あり) | ファインチューニング済み 算術平均 (正規化なし) |
|---|---|---|---|---|---|
| NFCorpus | 0.343 | 0.35 | 0.345 | **0.37** | 0.353 |
| Trec-Covid | 0.688 | 0.731 | 0.73 | **0.752** | 0.666 |
| ArguAna | 0.472 | 0.482 | 0.483 | **0.527** | 0.519 |
| FiQA | 0.254 | 0.281 | 0.274 | **0.364** | 0.326 |
| Scifact | 0.691 | 0.691 | 0.681 | **0.728** | 0.665 |
| DBPedia | 0.32 | **0.395** | 0.338 | 0.373 | 0.363 |
| Quora | 0.789 | 0.847 | 0.82 | **0.874** | 0.864 |
| Scidocs | 0.165 | 0.17 | 0.168 | **0.184** | 0.165 |
| CQADupStack | 0.325 | 0.337 | 0.333 | **0.367** | 0.331 |
| Amazon ESCI | 0.081 | 0.088 | 0.083 | **0.091** | 0.079 |
| **BM25 に対する平均変化率 (%)** | N/A | 6.72 | 3.17 | **14.16** | 5.66 |

すべてのケースで、スコアを組み合わせる前に正規化したほうが良い結果になりました。これは、BM25 と密ベクトルモデルのスコアのスケールが通常は異なるためと考えられます。スコアを正規化しないと、組み合わせの段階で BM25 が密ベクトルモデルを圧倒したり、その逆が起きたりする可能性があります。BM25 と密ベクトルモデルはどちらも優れた検索モデルで、互いの弱点を補い合います。スコアを正規化すると 2 つの検索モデルの尺度がそろうので、より良い結果が得られます。

### 4.2. 正規化方法の比較

さまざまな正規化方法を調べました。L2 に加えて、sklearn の [minmax scaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MinMaxScaler.html) も試しました。minmax scaler は次の式でスコアを正規化します。

$$
\tilde{b_i} = \frac{{b_i}-min(b)}{max(b) - min(b)}
$$

結果を次の表に示します。

| | BM25 | TAS-B 調和平均 (min-max 正規化) | TAS-B 調和平均 (L2 正規化) | ファインチューニング済み 算術平均 (min-max 正規化) | ファインチューニング済み 算術平均 (L2 正規化) |
|---|---|---|---|---|---|
| NFCorpus | 0.343 | 0.357 | 0.35 | 0.365 | **0.37** |
| Trec-Covid | 0.688 | 0.737 | 0.731 | **0.727** | **0.727** |
| FiQA | 0.254 | 0.32 | 0.281 | 0.359 | **0.364** |
| ArguAna | 0.472 | 0.476 | 0.482 | **0.531** | 0.527 |
| Scifact | 0.691 | 0.688 | 0.691 | 0.722 | **0.728** |
| Scidocs | 0.165 | 0.168 | 0.17 | 0.182 | **0.184** |
| Quora | 0.789 | 0.861 | 0.847 | **0.877** | 0.874 |
| Amazon ESCI | 0.081 | 0.087 | 0.088 | **0.091** | **0.091** |
| **BM25 に対する平均変化率 (%)** | N/A | 6.99 | 5.01 | 13.03 | **13.56** |

事前学習済みモデルの調和平均の組み合わせでは、平均すると min-max 正規化のほうが L2 正規化より良い結果になりました。一方、ファインチューニング済みモデルの算術平均の組み合わせでは、2 つの正規化方法の間に明確な差は見られませんでした。

### 4.3. スコアの別の組み合わせ方

スコアの組み合わせ方法をいくつか試しました。その 1 つが線形結合で、スコアを次の式で計算します。

$$
{s_i} = \tilde{b_i} + f \cdot \tilde{n_i}
$$

ここで $f$ は 0.1 から 1,024 までの 2 のべき乗の値を取る浮動小数点数で、$b_i$ と $n_i$ はそれぞれ min-max 正規化した BM25 のスコアとニューラル検索のスコアです。ファインチューニング済みモデルでは $f$ = 1 が最も良い結果になりました。これは算術平均による組み合わせと同じです。事前学習済みモデルでは $f$ = 8 のほうが良い結果になりました。詳細は[線形結合の実験結果](#線形結合の実験結果)を参照してください。

### 4.4. その他の比較

ニューラル検索モデルで内積の代わりに[コサイン類似度](https://pytorch.org/docs/stable/generated/torch.nn.CosineSimilarity.html)を使うことも試しましたが、結果は悪くなりました。TAS-B がコサイン類似度ではなく内積の類似度で学習されているためと考えられます。

ほかのニューラルモデルとしては [ANCE](https://huggingface.co/sentence-transformers/msmarco-roberta-base-ance-firstp) モデルを試しましたが、TAS-B より大幅に悪い結果になりました。[MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) と [MPNet](https://huggingface.co/sentence-transformers/all-mpnet-base-v2) は、どちらも 10 億件の文ペアのデータでチューニングされており、ゼロショットの条件で評価できないため、ベンチマークしていません。ただし、合成データでファインチューニングしたあとに非公開のテストデータセットで評価したところ、TAS-B とほぼ同等の性能でした。

## セクション 5: 長所と制約

Transformer を検索に組み込む方法には、**クロスエンコーダー** として使う方法と **ニューラル検索モデル** として使う方法の 2 つがあります。

**クロスエンコーダー** はキーワード検索の後段で動作し、リランカーと考えることができます。BM25 があるクエリに対して上位 $N$ 件の結果を取得したあと、クロスエンコーダーがクエリ $q$ をもとにこの $N$ 件をリランキングします。この方法は一般に、ニューラル検索モデルだけを使う場合より良い結果になります。ただし、Transformer が `(query, document)` ペアごとに 1 つずつ、合計 $N$ 個のスコアを計算する必要があるため、計算コストが高くなります (レイテンシーが大きくなります)。また、クロスエンコーダーの結果は、BM25 による検索結果の品質に左右されます。

これに対して **ニューラル検索モデル** は、クエリのベクトルを作成する計算を 1 回行うだけで済みます。実際の検索は、このクエリベクトルの上位 $N$ 件の近傍を見つけることで行います。これは [k-NN](https://opensearch.org/docs/latest/search-plugins/knn/index/) で実装されている非常に高速な処理です。ニューラル検索モデルはキーワード検索の結果に依存するのではなく、キーワード検索と組み合わせて使う点に注意してください。実際、今回の実験では、ニューラル検索モデルと BM25 を組み合わせたほうがクロスエンコーダーより良い結果になりました。また、クロスエンコーダーはリランカーとして動作するため、第 1 段階の検索に依存します。第 1 段階の検索に、本記事で説明した BM25 と密ベクトル検索モデルの組み合わせを使うと、クロスエンコーダーの結果も大きく改善します。

本記事では、BM25 とニューラル検索モデルをどのように、どのような場合に組み合わせるべきかを考える手がかりになる実験をいくつか紹介しました。データセットはそれぞれ異なるため、ここで使った構成が読者のデータセットにとって最適とは限らない点に注意してください。それでも、ほとんどのデータセットに当てはまる **全体的な結論** がいくつかあると考えています。

1. ニューラル検索モデルと BM25 を組み合わせると、ニューラル検索モデルや BM25 を単独で使うより良い結果になります。
2. ニューラル検索モデルと BM25 の組み合わせは、クロスエンコーダーと同等以上の結果を、わずかなコストとレイテンシーで得られます。
3. キーワードを多く含むデータセットでは、BM25 のほうがニューラル検索モデルよりはるかに良い結果になります。たとえば、工場の部品番号を含むデータセットがこれに当たります。
4. 自然言語を多く含むデータセットでは、ニューラル検索モデルのほうが BM25 よりはるかに良い結果になります。たとえば、コミュニティフォーラムのデータがこれに当たります。
5. 自然言語とキーワードの両方を含むデータセットでは、BM25 とニューラル検索モデルを組み合わせたほうが良い結果になります。たとえば、自然言語 (商品説明) と数値 (商品の丈、サイズ、重量) の両方で商品を説明している衣料品サイトのデータを含むデータセットがこれに当たります。
6. 最適な組み合わせ方法はデータセットによって異なります。一般に、事前学習済みモデルでは調和平均が、ファインチューニング済みモデルでは算術平均と幾何平均が最も良い結果になりました。
7. TAS-B などの小さな Transformer モデルの多くは、コンテキスト長が 512 トークン (約 350 単語) で、それを超える単語はすべて無視します。ドキュメントが長く、冒頭の数百単語がその内容を代表していない場合は、ドキュメントを複数のセクションに分割すると効果的です。なお、セクションごとに個別のベクトルが作られるため、その分インデックスのサイズは大きくなります。

## 付録

この付録では、ベンチマークに使ったテストデータセットの詳細を説明します。主なデータソースは BEIR チャレンジと Amazon ESCI のデータセットです。

### BEIR データセット

BEIR チャレンジのデータセットは、[NeurIPS で発表された 2021 年の論文](https://arxiv.org/abs/2104.08663)で紹介されました。Yahoo Answers の個人的な相談から、量子物理学に関する Stack Exchange の質問まで、さまざまなドメインにまたがる 18 個のテストデータセットで構成されています。評価形式もデータセットごとに異なり、ファクトチェック、質問応答、ニュース検索などがあります。今回は BEIR チャレンジの 19 個のデータセットのうち 9 個を使いました。MS Marco と NQ のデータセットは、クエリ生成モデルの学習に使ったためゼロショットにならないので、使っていません。登録なしでは公開されていないデータセット (BioASQ、Signal-1M、Trec-News、Robust04) でもベンチマークしていません。今後は、fever、climate-fever、HotpotQA などの大規模な (それぞれ 500 万件超のドキュメントを含む) データセットでもベンチマークする予定です。

### Amazon ESCI データセット

[Amazon ESCI](https://github.com/amazon-science/esci-data) は Amazon のショッピングクエリのデータセットです。難しい検索クエリを含んでおり、クエリと商品のセマンティックなマッチングの研究を促進する目的で公開されました。今回は英語のクエリとドキュメントに限定しました。取り組んだのはクエリと商品のランキングのタスクで、ユーザーが指定したクエリと一致した商品のリストが与えられたときに、商品を関連性の高い順に並べることが目標です。`Task 1 (Query-Product Ranking)` を product_locale = US で使い、関連性の評価値を E = 100、S = 10、C = 1、I = 0 に設定しました。[Reddy らによる Amazon ESCI の論文](https://arxiv.org/abs/2206.06588)では、関連性の評価値は E = 1、S = 0.1、C = 0.01、I = 0 です。そのため、今回の nDCG スコアを Amazon の論文のスコアと直接比較することはできません。ただし、モデル間の改善率 (前述の表に示したもの) の比較には意味があります。

### クエリとパッセージの例

次の表に、各データセットのクエリとパッセージの例を示します。

| データセット | クエリの例 | パッセージの例 |
|---|---|---|
| DBPedia | Szechwan dish food cuisine | `Mapo doufu (or \"mapo tofu\") is a popular Chinese dish from China's Sichuan province. It consists of tofu set in a spicy chili- and bean-based sauce, typically a thin, oily, and ....` |
| FiQA | “Business day” and “due date” for bills | `I don't believe Saturday is a business day either. When I deposit a check at a bank's drive-in after 4pm Friday, the receipt tells me it will credit as if I deposited on Monday. If a business' computer doesn't adjust their billing to have a weekday due date ...` |
| CQADupStack | Why does Simplify[b-a] give -a+b and not b-a? | `` `Simplify[b - a]` results in `-a + b`. I prefer `b - a`, which is a bit simpler (3 symbols instead of 4). Can I make _Mathematica_ to think the same way? I believe one needs ... `` |
| NFCorpus | How Doctors Responded to Being Named a Leading Killer | `By the end of graduate medical training, novice internists (collectively known as the housestaff) were initiated into the experience of either having done something to a patient which had a deleterious consequence or else having witnessed colleagues do the same. When these events occurred ...` |
| Scifact | β-sheet opening occurs during pleurotolysin pore formation. | `Membrane attack complex/perforin-like (MACPF) proteins comprise the largest superfamily of pore-forming proteins, playing crucial roles in immunity and pathogenesis. Soluble monomers assemble into large transmembrane ...` |
| Trec-Covid | what is the origin of COVID-19 | `Although primary genomic analysis has revealed that severe acute respiratory syndrome coronavirus (SARS CoV) is a new type of coronavirus, the different protein trees published in previous reports have provided ....` |
| ArguAna | Poaching is becoming more advanced A stronger, militarised approach is needed as poaching is becoming … | `Tougher protection of Africa\u2019s nature reserves will only result in more bloodshed. Every time the military upgrade their weaponry, tactics and logistic, the poachers improve their own methods to counter ...` |
| Quora | Is heaven a really nice place? | `What do you think heaven will be like?` |
| Scidocs | CFD Analysis of Convective Heat Transfer Coefficient on External Surfaces of Buildings | `This paper provides an overview of the application of CFD in building performance simulation for the outdoor environment, focused on four topics...` |
| Amazon ESCI | #1 black natural hair dye without ammonia or peroxide | `6N - Sagebrush BrownNaturcolor Haircolor Hair Dye - Sagebrush Brown, 4 Fl Oz (6N)contains no ammonia, resorcinol or parabens\navailable in 31 colors, each color ...` |

### データセットの統計

次の表に、各データセットのパッセージとクエリの統計を示します。

| データセット | クエリ長の平均 | クエリ長の中央値 | パッセージ長の平均 | パッセージ長の中央値 | パッセージ数 | テストクエリ数 |
|---|---|---|---|---|---|---|
| Quora | 9.531 | 9 | 11.46 | 10 | 522931 | 10000 |
| FiQA | 10.94 | 10 | 132.9 | 90 | 57638 | 648 |
| CQADupStack | 8.53 | 8 | 126.59 | 68 | 457199 | 13145 |
| NFCorpus | 3.29 | 2 | 22.098 | 224 | 3633 | 323 |
| Scifact | 12.51 | 12 | 201.81 | 192 | 300 | 5183 |
| Trec-Covid | 10.6 | 10 | 148.64 | 155 | 171332 | 50 |
| ArguAna | 193.55 | 174 | 164.19 | 147 | 8674 | 1406 |
| Scidocs | 9.44 | 9 | 167.24 | 151 | 25657 | 1000 |
| Amazon ESCI | 3.89 | 4 | 179.87 | 137 | 482105 | 8956 |

### 線形結合の実験結果

次の表に、さまざまな線形結合 $s_i = \tilde{b_i} + f \cdot \tilde{n_i}$ の実験結果を示します。

| | BM25 | TASB (係数 0.1) | TASB (係数 1、算術平均) | TASB (係数 2) | TASB (係数 8) | TASB (係数 128) | TASB (係数 1024) | ファインチューニング済み (係数 0.1) | ファインチューニング済み (係数 1、算術平均) | ファインチューニング済み (係数 2) | ファインチューニング済み (係数 8) | ファインチューニング済み (係数 128) | ファインチューニング済み (係数 1024) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFCorpus | 0.343 | 0.329 | 0.346 | 0.334 | 0.343 | 0.335 | 0.324 | 0.336 | 0.369 | 0.34 | 0.322 | 0.304 | 0.301 |
| FiQA | 0.254 | 0.273 | 0.289 | 0.3 | 0.327 | 0.303 | 0.3 | 0.311 | 0.364 | 0.352 | 0.329 | 0.314 | 0.314 |
| ArguAna | 0.472 | 0.476 | 0.485 | 0.49 | 0.485 | 0.437 | 0.428 | 0.497 | 0.527 | 0.516 | 0.494 | 0.48 | 0.479 |
| Amazon ESCI | 0.081 | 0.082 | 0.085 | 0.087 | 0.087 | 0.075 | 0.071 | 0.085 | 0.091 | 0.089 | 0.0819 | 0.075 | 0.074 |
| Scifact | 0.691 | 0.681 | 0.686 | 0.693 | 0.7 | 0.672 | 0.65 | 0.706 | 0.728 | 0.728 | 0.671 | 0.628 | 0.623 |
| Scidocs | 0.165 | 0.168 | 0.17 | 0.172 | 0.176 | 0.154 | 0.15 | 0.175 | 0.184 | 0.179 | 0.163 | 0.155 | 0.154 |
| trec-covid | 0.688 | 0.729 | 0.732 | 0.74 | 0.718 | 0.514 | 0.486 | 0.744 | 0.752 | 0.665 | 0.542 | 0.501 | 0.503 |
| Quora | 0.789 | 0.816 | 0.836 | 0.849 | 0.867 | 0.843 | 0.836 | 0.829 | 0.874 | 0.881 | 0.874 | 0.857 | 0.855 |
| **平均的な性能** | N/A | 1.9 | 4.63 | 5.8 | 7.64 | -3.22 | -5.94 | 6.51 | 13.98 | 9.88 | 1.83 | -3.4 | -3.85 |

## 参考文献

1. Hofstätter, Sebastian, et al. “Efficiently Teaching an Effective Dense Retriever with Balanced Topic Aware Sampling.” ArXiv.org, 26 May 2021, https://arxiv.org/abs/2104.06967.
2. Thakur, Nandan, et al. “BEIR: A Heterogenous Benchmark for Zero-Shot Evaluation of Information Retrieval Models.” ArXiv.org, 21 Oct. 2021, https://arxiv.org/abs/2104.08663.
3. Reddy, Chandan K., et al. “Shopping Queries Dataset: A Large-Scale ESCI Benchmark for Improving Product Search.” ArXiv.org, 14 June 2022, https://arxiv.org/abs/2206.06588.
4. Alberti, Chris, et al. “Synthetic QA Corpora Generation with Roundtrip Consistency.” ACL Anthology, https://aclanthology.org/P19-1620/.
5. Liang, Davis, et al. “Embedding-Based Zero-Shot Retrieval through Query Generation.” ArXiv.org, 22 Sept. 2020, https://arxiv.org/abs/2009.10270.
6. Bajaj, Payal, et al. “MS Marco: A Human Generated Machine Reading Comprehension Dataset.” ArXiv.org, 31 Oct. 2018, https://arxiv.org/abs/1611.09268.
7. Karpukhin, Vladimir, et al. “Dense Passage Retrieval for Open-Domain Question Answering - Arxiv.” ArXiv.org, 30 Sept. 2020, https://arxiv.org/pdf/2004.04906.pdf.
