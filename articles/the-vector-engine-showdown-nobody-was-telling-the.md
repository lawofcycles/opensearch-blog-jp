---
title: "[翻訳] 誰も本当のことを語っていなかったベクトルエンジン対決"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "lucene", "faiss", "jvector"]
publication_name: "opensearch"
published: true
published_at: 2026-06-26
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/the-vector-engine-showdown-nobody-was-telling-the-truth-about/

:::message
**TL;DR:** OpenSearchCon Europe 2026 で、Zeta Alpha の Fernando Rejon Barrera 氏は一般的なベクトル検索ベンチマークに異を唱え、Lucene の HNSW、Faiss、jVector を本番環境に近いワークロードで評価しました。その結果、性能差は単純な速度ではなく、インデックスの内部的な構築処理、メモリ管理、並行処理の扱いから生じていることがわかりました。どのエンジンも一律に優れているわけではありません。アーキテクトは、システムの複雑さ、フィルタの選択性、マージ戦略といった個別の条件に基づいてエンジンを選ぶ必要があります。
:::

https://www.youtube.com/watch?v=Ef2wHLDilpE

*OpenSearchCon Europe 2026 における Fernando Rejon Barrera 氏 (Zeta Alpha) の講演に基づく記事です。| [セッション全編を見る →](https://www.youtube.com/watch?v=Ef2wHLDilpE&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)*

ベクトル検索エンジンにはどれもベンチマークのページがあり、どのページにも見栄えのよい数字が並んでいます。しかし、実際の本番データセットと実際のアクセスパターンに Boolean フィルタ、ファセット、ハイブリッドクエリを組み合わせたときに何が起きるかを教えてくれるページは、ほとんどありません。

[Zeta Alpha](https://opensearch.org/solutions-providers/zeta-alpha/) の研究者である Fernando Rejon Barrera 氏は、まさにこの空白を埋めるためにプラハへやって来ました。OpenSearchCon Europe 2026 での氏のセッション「Beyond Benchmarks: Real-World AI Search Performance in OpenSearch」を見ると、これまで信じてきたベンダーの比較チャートを疑いの目で見直したくなります。

## 3 つのエンジンを公正に比較する

現在、OpenSearch のユーザーには[ベクトル検索](https://opensearch.org/platform/vector-search/)の実質的な選択肢が 3 つあります。Lucene 組み込みの HNSW 実装、Faiss エンジンとの統合、そしてオープンソースのベクトル検索プラグインである jVector です。3 つとも説得力のあるベンチマーク結果を公開しており、高いスケーラビリティをうたっています。しかし Rejon Barrera 氏が指摘したように、既存の比較の多くは近似最近傍探索 (ANN) 単体の性能に焦点を当てています。本番システムで実際に実行される処理はそれとは異なります。

このセッションでは、同一のデータセットと同一のクエリを使い、フィルタの選択性を制御したうえで、本番環境の実態に近い条件で 3 つのエンジンをテストしました。Boolean フィルタを加えるとレイテンシはどう変わるのか。集計を導入すると再現率はどう変化するのか。ハイブリッド検索ではどの時点でスループットが崩れるのか。本番システム向けにエンジンを選ぶときに本当に重要なのはこうした問いであり、ほとんどのベンチマークはこれに答えていません。

## 性能差はどこから生じるのか

結果からは有益なことがわかりました。エンジン間の性能差は、多くの人が予想する場所からは生じていなかったのです。目立つレイテンシの数値も 1 つの指標ではありますが、Rejon Barrera 氏は差が実際にどこにあるのかを分解して示しました。差は OpenSearch のインデックス構築の挙動、メモリの使い方、並行処理の扱い、マージ戦略の中にあります。こうした根本原因を理解すると、エンジン選定の考え方が根本から変わります。

問題は、キャッシュが温まった状態で素直なクエリを投げたときにどのエンジンが最速か、ということだけではありません。実際のユーザーが実際の検索パターンの複雑さをそのまま持ち込んだときに、どのエンジンの性能低下が最も緩やかか、そして問題が起きたときにどのエンジンが調整の手段を提供してくれるかが問われます。

## アーキテクチャの判断にとっての意味

このセッションでは勝者を決めませんでしたが、それが正しい結論です。どのエンジンにも、既定の選択として適切になる状況があります。Lucene の HNSW は Lucene と深く統合されており、Lucene のマージ処理とセグメント管理の恩恵を受けます。Faiss は特定のワークロードで異なる性能特性を示します。jVector は別のアプローチを取っており、特定のユースケースに適しています。

Rejon Barrera 氏が参加者に示したのは、順位表よりも価値のあるものでした。ベンダーやコミュニティのベンチマークを批判的に読み解くための枠組みと、人工的な理想条件ではなく実際の本番システムを反映したベクトル検索の評価を設計するための方法論です。OpenSearch でのベクトル検索についてアーキテクチャの判断を下そうとしているなら、このセッションの 32 分を見ておくことで、高くつく判断ミスを避けられるかもしれません。

ベクトル検索の分野で見栄えのためだけに行われるベンチマークは、実務者の役に立たない。この大きな論点を、コミュニティはもっとはっきりと受け止める必要があります。この講演は、その議論を始める出発点としてふさわしい内容です。

[YouTube でセッション全編を見る →](https://www.youtube.com/watch?v=Ef2wHLDilpE&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)
