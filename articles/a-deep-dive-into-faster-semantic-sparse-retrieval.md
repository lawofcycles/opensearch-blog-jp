---
title: "[翻訳] OpenSearch 2.12 で高速化したセマンティックスパース検索の詳細"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "neuralsparse", "lucene", "search", "gpu"]
publication_name: "opensearch"
published: true
published_at: 2024-06-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/a-deep-dive-into-faster-semantic-sparse-retrieval-in-os-2-12/

前回の[記事](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)では、[OpenSearch 2.11](https://opensearch.org/versions/opensearch-2-11-0.html) で一般提供を開始した、効率のよい新しいセマンティック検索の手法である neural sparse 検索を紹介しました。あわせて、2 つのスパースエンコーディングモデルを OpenSearch の[モデルハブ](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#sparse-encoding-models)と Hugging Face の[モデルハブ](https://huggingface.co/opensearch-project)で公開しました。どちらのモデルも、同じアーキテクチャの他のスパースエンコーディングモデルと比べて、関連性の高い検索結果を返します。スパース検索は Lucene の転置インデックスを使うので、少ないリソースで高品質なセマンティック検索を実現できます。

本記事では、まず [neural sparse 検索の基本](#neural-sparse-検索の基本)を説明し、その効率を定量的に示します。次に、neural sparse 検索を高速化する 2 つの方法として、[Lucene のアップグレード](#lucene-のアップグレードによるスパース検索の高速化)と [GPU による高速化](#gpu-によるモデル推論の高速化)を取り上げます。Lucene のアップグレードにより、doc-only モードと bi-encoder モードの **P99 検索レイテンシはそれぞれ 72% と 76% 短縮**しました。GPU エンドポイントを使うと、bi-encoder モードの **P99 検索レイテンシは 73% 短縮**し、neural sparse の**取り込みスループットは 234% 向上**しました。

要点は[「まとめ」の節](#まとめ)を参照してください。

## BM25 検索

neural sparse 検索の説明に入る前に、比較の基準として、従来の BM25 検索の仕組みを簡単に確認します。

OpenSearch の基本的な検索機能は、Lucene の転置インデックスの上に構築されています。Lucene の転置インデックスは、インデックス内の各タームについてポスティングリストを保持します。ポスティングリストには、そのタームを含むすべてのドキュメントが内部ドキュメント ID の順に格納されています。OpenSearch で基本的な match クエリを実行すると、クエリテキストはトークン化され、`TermQuery(termA) OR TermQuery(termB) OR TermQuery(termC) ...` のような Lucene の論理和 (OR) のタームクエリに変換されます。続いて Lucene は、以下の図のように、すべてのクエリタームのポスティングリストを検索します。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/46ad7d66bcf4.png)

Lucene は、該当したポスティングリストをマージしながら、BM25 アルゴリズムでドキュメントのスコアをその場で計算します。全体の計算量は、該当するポスティングリストの数とそれぞれの長さで決まります。Lucene にはブロック単位のスコアリング、MaxScore、WAND など多くの最適化が実装されていますが、大まかな検索の流れはこのとおりです。

## neural sparse 検索の基本

neural sparse 検索の基本的な処理の流れは、BM25 とよく似ています。ここでは、取り込み時とクエリ時のレイテンシについて、neural sparse 検索と BM25 を比較します。

### 取り込み時

取り込み時のテキストの処理方法は、neural sparse 検索と BM25 で異なります。最も大きな違いは、neural sparse 検索がニューラルモデルを使って、生のテキストをトークンとそれぞれの重みに変換する点です。このトークンと重みの組の集まりを*スパースベクトル*と呼びます。ニューラルモデルは、同義語を加えてトークンを拡張し、意味上の重要度に応じてトークンの重みを決めます。その後は BM25 と同じく、Lucene がトークンごとにポスティングリストを作成します。この処理で異なるのはフィールドの格納方法だけです。neural sparse 検索はフィールドを Lucene の [FeatureField](https://github.com/apache/lucene/blob/main/lucene/core/src/java/org/apache/lucene/document/FeatureField.java) に格納し、BM25 は OpenSearch の標準的な text フィールドを Lucene の [Field](https://github.com/apache/lucene/blob/main/lucene/core/src/java/org/apache/lucene/document/Field.java) に格納します。この格納方法の違いが検索レイテンシに与える影響はごくわずかです。以降の節で説明するように、ほとんどの場合、**取り込みスループットのボトルネックはモデル推論**です。

### クエリ時

クエリ時の検索処理は、スパースベクトルの構築と転置インデックスの検索の 2 段階からなります。neural sparse 検索には *doc-only* と *bi-encoder* の 2 つのモードがあります。

- **doc-only** モードでは、トークナイザーとあらかじめ定義したルックアップテーブルを使ってスパースベクトルを構築します。トークン化にかかる時間は 1 ミリ秒未満です。このモードではクエリのトークンを同義語で拡張しないので、すべてのトークンは元のクエリテキストに含まれる語になります。
- **bi-encoder** モードでは、取り込み時と同じようにニューラルモデルでスパースベクトルを生成します。クエリごとにモデル推論を 1 回呼び出します。スパースベクトルが得られたら、それを `FeatureQuery(termA) OR FeatureQuery(termB) OR FeatureQuery(termC) ...` のような Lucene の論理和の feature クエリに変換します。各 `FeatureQuery` は、対応するトークンのポスティングリストを走査します。**BM25 と同じく、検索の計算量は該当するポスティングリストの数とそれぞれの長さで決まります。** ただし neural sparse 検索では、ドキュメント側の拡張によってポスティングリストが長くなり、bi-encoder ではクエリ側の拡張によって調べるポスティングリストの数も増えます。すべてのドキュメントのターム頻度の分布が似ていると仮定すると、ポスティングリストの長さはドキュメント数に比例して伸びます。つまり、**転置インデックスの検索にかかる処理量は、データセットのドキュメント数に比例して増えます**。

## 転置インデックス検索の高速化

転置インデックス検索を高速化する一般的な方法は、*水平スケーリング*です。OpenSearch はインデックス内のドキュメントを複数のシャードに分散します。各シャードはそれぞれ独立した Lucene インデックスです。クエリフェーズでは、OpenSearch がシャードごとに専用の検索スレッドを割り当てます。データノードを追加してシャードを均等に分散すると、処理スレッドが増え、検索の負荷をより効率よく分散できます。スレッドあたりの処理量が減るので、BM25 と neural sparse 検索のどちらでも転置インデックスの検索が速くなります。

## neural sparse 検索と BM25 の速度比較

neural sparse 検索の内部の仕組みを確認したので、次はその速度を分析します。特に BM25 と比べた性能を定量的に評価します。

neural sparse 検索のレイテンシはドキュメント数に比例するので、この線形の関係は $y = kx + b$ と表せます。ここで $y$ はクライアント側で計測した検索レイテンシ、$x$ はドキュメント数です。$b$ は一次関数の**定数項**で、ネットワーク I/O、トークン化、モデル推論など、転置インデックスに関係しないレイテンシを表します。$k$ は一次関数の**傾き**で、この式では転置インデックスの検索にかかる計算量を表します。ドキュメント数 ($x$) を変えてクライアント側のレイテンシ ($y$) を計測すれば、[最小二乗法](https://en.wikipedia.org/wiki/Least_squares)で $k$ と $b$ を推定できます。

### ベンチマークテスト

ベンチマークテストには以下の構成を使いました。

- **r5.8xlarge 3 台**のデータノードと、**r5.12xlarge 1 台**のリーダー兼機械学習 (ML) ノードからなるクラスター
- OpenSearch バージョン 2.12

ドキュメント数が検索速度に与える影響を調べるため、MS MARCO データセットでドキュメント数を 100 万件から 800 万件まで 100 万件ずつ増やして実験しました。各実験でモデル推論時間をそろえるため、目標スループットを固定しました。

### ベンチマーク結果

以下の図に実験結果を示します。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/8f899f9235f5.png)

:::message
**注:** 本記事ではクライアント側のレイテンシを計測しました。クライアント側のレイテンシには、スパースエンコーディングモデルまたはスパーストークナイザーの推論時間、検索時間、ネットワークレイテンシが含まれます。
:::

上のグラフの結果は、理論上の予想と一致しています。BM25 と doc-only のスパース検索のどちらも、ドキュメント数が増えるにつれて処理時間が線形に増えています。転置インデックスに関係しないレイテンシ ($b$) の推定値は、BM25 が **5.4 ms**、doc-only のスパース検索が **8.7 ms** です。両者の値は近く、トークナイザーの推論による追加の処理はごくわずかだとわかります。転置インデックスの検索にかかる計算量を表すグラフの傾き ($k$) の推定値は、BM25 が 2.80 ms/100 万ドキュメント、doc-only のスパース検索が 5.15 ms/100 万ドキュメントです。このことから、MS MARCO データセットでは **neural sparse の doc-only モードの検索レイテンシは BM25 の約 1.8 倍**と言えます。つまり、BM25 と doc-only のスパース検索のレイテンシは同程度です。

bi-encoder モードでは、転置インデックスに関係しないレイテンシ ($b$) は 265.4 ms、転置インデックスの検索にかかる計算量 ($k$) は 20.58 ms/100 万ドキュメントでした。固定項 ($b$) が BM25 よりはるかに大きいのは、モデル推論があるためです。後述の[「GPU によるモデル推論の高速化」の節](#gpu-によるモデル推論の高速化)で示すように、GPU エンドポイントを使えばモデル推論を高速化できます。また、クエリ側の拡張があるため、**bi-encoder モードの検索レイテンシは doc-only モードの約 4 倍**です。

傾きの正確な値はデータの分布によって変わります。つまり、データセットが異なれば傾きも異なる可能性があります。ただし、各手法の傾きの相対的な差は小さいままと考えられます。傾きを左右する主な要因はトークンの拡張率で、これはモデルが意味的に関連する語をどれだけ見つけられるかを反映しているからです。この能力は、理想的にはデータセットによらず一定のはずです。MS MARCO データセットでの実験結果は信頼できる基準になり、他のデータセットで neural sparse 検索のレイテンシを見積もるときにも使えます。

中規模から大規模 (数百万から数千万ドキュメント) のデータセットでは、neural sparse 検索は非常に効率がよく、密ベクトル検索と比べてクライアント側のレイテンシが小さく、リソース消費も大幅に少なくなります ([こちらの記事](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)を参照してください)。doc-only モードのクライアント側の検索レイテンシは、ML 推論にかかる時間よりも短くなります。高いスループットに対応できる強力な ML サービスをホストする必要がないので、neural sparse 検索ではコストもさらに抑えられます。

一方、超大規模 (数十億ドキュメント) のデータセットでも、neural sparse 検索のレイテンシはドキュメント数に比例して増えます。この場合、低レイテンシを求めるなら密ベクトル検索のほうが適しています。密ベクトル検索で使われる近似最近傍 (ANN) アルゴリズムのレイテンシは、ドキュメント数に対して対数的にしか増えないからです。超大規模データセットでのスケーラビリティの制約を解消するため、neural sparse 検索の改善に取り組んでいます。

## Lucene のアップグレードによるスパース検索の高速化

Lucene は過去 20 年にわたり、インデックスファイルの I/O の効率化からポスティングリストのマージアルゴリズムの改善まで、中核となる性能を最適化し続けてきました。neural sparse 検索を Lucene の上に構築したことで、これらの最適化をそのまま利用できます。最適化は現在も続いており、OpenSearch 2.12 は Lucene 9.9 の最新の改善を取り込んでいます。OpenSearch 2.11 で使われている Lucene 9.7 と比べて、Lucene 9.9 は性能が大きく向上しており、これまでで最も高速なバージョンです (詳細は [Lucene のリリースノート](https://cwiki.apache.org/confluence/display/LUCENE/Release+Notes)を参照してください)。この性能向上は neural sparse 検索にも及びます。

neural sparse 検索は上位 k 件を返す論理和の Boolean クエリを使うので、**新しいバージョンの Lucene で neural sparse 検索の性能が向上します**。これを確かめるため、MS MARCO データセットで OpenSearch 2.11 と 2.12 の性能を比較しました。前述と同じクラスター構成で OpenSearch の[事前学習済みスパースエンコーディングモデル](https://opensearch.org/docs/latest/ml-commons-plugin/pretrained-models/#sparse-encoding-models)を使い、各インデックスはプライマリシャード 3 つとレプリカシャード 1 つで構成しました。条件をそろえるため、検索の前にすべてのインデックスを force merge しました。

### 100 万ドキュメントでのベンチマーク結果

以下の図に、100 万ドキュメントでの実験結果を示します。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/db72ace52e65.png)

### 880 万ドキュメントでのベンチマーク結果

以下の図に、880 万ドキュメントでの実験結果を示します。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/8ea7be897246.png)

### 結果の解説

実験からわかった要点は以下のとおりです。

1. **880 万ドキュメントでは、すべての検索手法で検索速度が大きく向上しました。** 880 万ドキュメントのデータセットでは、Lucene の最適化による性能向上がはっきり表れています。前述のとおり、クエリのレイテンシにはモデル推論の時間と転置インデックスの検索時間が含まれます。インデックス内のドキュメント数が増えると、転置インデックスの検索時間は線形に増え、モデル推論よりも応答時間を大きく左右するようになります。bi-encoder モードでは、スループットが上がったことでモデル推論の時間は増えましたが、全体のレイテンシは大きく短縮しています。
2. **880 万ドキュメントでは、neural sparse 検索のほうが BM25 よりも Lucene の最適化の恩恵を大きく受けます。** WAND や MaxScore といった Lucene の枝刈りアルゴリズムは、BM25 が使うターム頻度に比べて、neural sparse 検索が使う学習済みのスパースな重みを効率よく扱えないためです。また、neural sparse 検索では、最小競合スコア (minimum competitive score) を計算するためにクエリの句をソートする必要があります。古いバージョンの Lucene では、この処理のオーバーヘッドが大きく、性能の妨げになっていました。この問題は新しいバージョンの Lucene で[解消されています](https://github.com/apache/lucene/pull/12490)。
3. **100 万ドキュメントでは、BM25 と neural sparse 検索の doc-only モードのどちらでも、はっきりとした性能向上が見られました。** ただし、880 万ドキュメントの場合ほど大きな向上ではありません。100 万ドキュメントでは全体のレイテンシがもともと比較的低く、ネットワーク I/O やトークナイザーの推論といった固定コストが処理時間全体に占める割合が大きいためです。**bi-encoder モードでは、全体の性能向上はさらに限られます。この場合、モデル推論がクエリスループットのボトルネックになります。** モデルがリクエスト処理能力の上限に達しているため、一部の検索リクエストは推論待ちのキューに入ります。

## GPU によるモデル推論の高速化

前の節で、モデル推論がクエリスループットのボトルネックになることを確認しました。転置インデックスの性能が向上しても、モデル推論の制約を解消しなければ、1 秒あたりに処理できるクエリ数は増やせません。

モデル推論には大量の行列演算が含まれ、クラスターノードの CPU リソースに大きく依存します。GPU はまさにこの種の処理のために設計されています。GPU は SIMD (single instruction, multiple data) アーキテクチャと行列演算向けの最適化を備えているので、純粋なモデル推論の処理を CPU よりはるかに効率よくこなせます。その結果、CPU よりも低いコストで高い性能が得られます。さらに、混合精度演算やバッチ推論といった手法を使うと、GPU でのモデル推論のスループットをさらに高められます。

今回は SageMaker の GPU エンドポイントで neural sparse モデルをホストし、[SageMaker コネクター](https://github.com/zhichao-aws/neural-search/tree/neural_sparse_sagemaker/neural_sparse_sagemaker_example)でモデルに接続しました。インスタンスには **ml.g4dn.xlarge** を選びました。前の実験で使った ML ノードのインスタンス (r5.12xlarge) より**はるかに安価**だからです。Amazon SageMaker でよく使われるインスタンスをいくつか評価した結果、コストパフォーマンスの面で ml.g4dn.xlarge が今回の実験に最も適していると判断しました。100 万ドキュメントを処理したときの詳細な結果を以下の節で示します。

:::message
**注:** 本記事では、GPU エンドポイントで [TorchServe](https://pytorch.org/serve/) の自動バッチ処理をバッチサイズ 16 で使いました。TorchServe は推論リクエストをバッチにまとめ、モデルにバッチ推論を実行させます。
:::

### 検索時の GPU の利用

実験の結果、GPU を使うとモデル推論のレイテンシが大幅に短縮しました。以下の図のように、その結果としてクライアント側の検索レイテンシとスループットも大きく改善しています。この性能向上は、bi-encoder モードの neural sparse 検索を本番環境で運用するうえで欠かせません。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/86a43b597662.png)

### 取り込み時の GPU の利用

取り込みはモデル推論に大きく依存するので、取り込み時に GPU を使うと取り込みスループットが向上します。実験では、検索時と同じ GPU エンドポイントを取り込みにも使いました。クライアント 6 台から、バルクサイズ 10 で取り込みを実行しました。以下の図に実験結果を示します。

![](/images/a-deep-dive-into-faster-semantic-sparse-retrieval/7a2ea76b8293.png)

GPU エンドポイントを使うと、モデルによる取り込み処理が大きく高速化し、かなり低いコストでスループットが 3 倍になりました。検索に bi-encoder モードと doc-only モードのどちらを使う場合でも、取り込みの負荷が高いケースでは特に有用です。

## まとめ

本記事では、neural sparse 検索の性能を調べ、実験データを示しました。要点は以下のとおりです。

1. neural sparse 検索は、トークナイザーまたはモデルによる推論と、転置インデックスの検索からなります。転置インデックスの検索レイテンシはドキュメント数に比例して増えます。
2. MS MARCO データセットでの定量的な調査では、doc-only モードの転置インデックスの検索処理量は BM25 の約 1.8 倍、bi-encoder モードでは doc-only モードの約 4 倍でした。
3. OpenSearch 2.12 以降は、新しいバージョンの Lucene による性能向上の恩恵を受けます。この改善により、転置インデックス上の BM25 と neural sparse 検索のどちらも高速化します。この恩恵は BM25 より neural sparse 検索のほうが大きくなります。
4. モデル推論は、neural sparse の取り込みと bi-encoder モードの検索でスループットのボトルネックになります。GPU を使うとモデル推論を大幅に高速化でき、スループットとコストパフォーマンスが向上します。

この調査結果は、新しいクラスターで BM25 から neural sparse 検索に移行するときに、リソースを適切にスケールする判断材料になります。定量データを参考に、ユースケースに応じた処理量を見積もってください。高い取り込みスループットや、bi-encoder モードでの高いクエリスループットが必要な場合は、GPU の利用をおすすめします。neural sparse 検索の設定方法の詳細は、[Neural sparse search のドキュメント](https://opensearch.org/docs/latest/search-plugins/neural-sparse-search/)を参照してください。

## 関連資料

neural sparse 検索については、以下の記事も参照してください。

1. [Improving document retrieval with sparse semantic encoders](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders)
2. [Introducing the neural sparse two-phase algorithm](https://opensearch.org/blog/Introducing-a-neural-sparse-two-phase-algorithm)
3. [Advancing Search Quality and Inference Speed with v2 Series Neural Sparse Models](https://opensearch.org/blog/neural-sparse-v2-models)
