---
title: "[翻訳] 初めての OpenSearchCon: 最前列で書き留めたこと"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "vectorsearch", "rag", "kubernetes"]
publication_name: "opensearch"
published: true
published_at: 2025-10-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/my-first-opensearchcon-notes-from-the-front-row/

初めて OpenSearchCon に参加するのは、どんな体験なのでしょうか。

会場に入ったとき、私は緊張していました。インフラとオブザーバビリティの仕事はしてきましたが、OpenSearch のクラスタを何か月も立ち上げては使ってきたあとで、OpenSearch の世界に本格的に足を踏み入れるのはこれが初めてでした。OpenSearch の専門家に囲まれて、何もわかっていない人に見えてしまわないか。どれだけ学び、どれだけ貢献できるのか。それを確かめるのが楽しみでした。

## 点と点がつながる: グラフとベクトル

OpenSearchCon で気に入ったのは、入門的なセッションから深掘りしたセッションまで幅広くそろっていたことです。最初に聞いたのは DataStax の Sam Herman 氏による講演で、JVector の背景にある経緯が紹介されました。

https://www.youtube.com/watch?v=rA-vyscOkKY

ベクトルがデータを表現する手段であることも、ベクトル検索がグラフに依存していることも、以前から理解していました。しかし、グラフの構築そのものが、ベクトルとその近傍が近くに配置されるように最適化されているという点は、まだ結びついていませんでした。構築の段階で、接続されたノードは、あるベクトルにアクセスしたときにその近傍もすぐ近くにあり、ディスクからシーケンシャルに読み出せるように並べられます。これによってランダム I/O が最小限になり、検索が速くなります。グラフの構造が検索とインデックス作成の両方の性能を直接左右するという気づきは、私にとって根本的な部分の理解につながりました。OpenSearch のベクトル検索の設計が、データの表現、検索のロジック、システムレベルの効率をどう組み合わせているのかを、このとき初めて理解できました。

## スナップショット: 日々の業務へのヒント

スナップショットの講演は、私の日々の業務に直結していたので、強く印象に残りました。私は普段、リポジトリの設定、クラスタをまたぐバックアップの検証、性能のチューニング、長期的な耐久性の計画に取り組んでいます。

https://www.youtube.com/watch?v=ElmS0uFlAms

講演では、スナップショットのコストが高くなる理由として、データ転送 (egress) の費用、データの優先度、大規模環境での非効率性が挙げられ、Snapshot v2 のような新しい設計がそれをどう変えるのかが解説されました。タイムスタンプに基づく参照や、ノード間の調整を必要としない仕組みについて聞いて、まだ探るべきことがたくさんあると気づきました。ストレージを削減する shallow snapshot、復旧を速める searchable snapshot、そしてまだ使ったことのない API もあります。

今の環境構築が終わったら、次にどこを掘り下げればよいのか、その方向性が見えました。

## Operator: アーキテクチャを自動化に変える

Operator に関する講演も特に印象に残りました。数年前は、Operator がないという理由で OpenSearch の採用を見送る顧客もいました。今では Operator があるだけでなく、成熟したデプロイアーキテクチャの選択肢も増えています。私も ArgoCD、OpenSearch Operator、Prometheus/VictoriaMetrics を日々使い、クラスタを健全で一貫した状態に保っています。

https://www.youtube.com/watch?v=jIqcCBjJ0no

Eliatra が紹介したワークフローでは、Operator を ArgoCD、Alertmanager、Grafana と連携させていました。それを見て、すべてを 1 つの自動化可能なシステムとしてつなげられることがわかりました。すべてのアプローチを採用するわけではないにしても、日々の気づきを共有すれば、それが小さなものでも新しいアイデアにつながるのだと、これらの講演から改めて感じました。そうした熱量が、技術コミュニティを生き生きとしたものにしているのだと思います。

ほかにも以下のような講演が印象に残りました。

- OpenSearch 3.0 向けの新しい Prometheus exporter プラグイン。Prometheus ベースのモニタリングで 3.0 を安定して運用できるようになります。
- [トレーシング](https://www.youtube.com/watch?v=psRPP1HIC1Q)に関する講演。Kubernetes 上のボトルネックをサービス単位で可視化できます。
- クローズドループのオブザーバビリティを構築するためのベストプラクティス。

## ベクトルワークロードのスケーリング: 理解への橋渡しとしての数学

私にとって最も興味深く、正直に言えば最も難しかったセッションの 1 つが、ベクトルワークロードのスケーリングに関するものでした。Jon Handler 氏は、インデックス作成からベクトルのメタデータまで、各レイヤーを 1 枚ずつはがすように解説し、数学がそれらすべてをどう結びつけているのかを示しました。まるで微積分の授業を受けているようでしたが、それは良い意味でです。

https://www.youtube.com/watch?v=tjNqQ54u3Zc

ドキュメントあたりのインデックスサイズは「ベクトルの次元数 × 次元あたりのバイト数 × 2」という単純な式で求められます。この式から、ベクトルデータのコピーを **多くの場合** 2 つ保存する理由がわかりました。1 つは ANN の構造用、もう 1 つはソース用です。

講演ではさらに derived source が紹介されました。必要なときにインデックスからソースを再構築することで、この容量を半分にする巧妙な方法です。小さな数学的な気づきですが、効果は大きく、精度とスケーラビリティが切り離せないことを示しています。

この 1 つの式によって、ばらばらだった多くの知識がつながりました。OpenSearch を始めたばかりの人は、概念としては理解できても、内部で実際に何が起きているかまでは把握しにくいものです。この講演は、コンポーネントと数学がどのように検索システムを動かしているのかという舞台裏を見せてくれて、私に欠けていた橋渡しをしてくれました。数学とシステム設計は表裏一体であり、どちらも論理に根ざし、どちらもイノベーションに欠かせないということを思い出させてくれました。

## Agentic RAG と、自ら考えるツールの魅力

私は検索拡張生成 (RAG) が大好きで、その話を始めると止まりません。RAG を初めて知ったのは、OpenSearch に触れるずっと前に参加した別のカンファレンスでした。シャーロック・ホームズの小説やシェイクスピアの戯曲のような膨大な文書を大規模言語モデル (LLM) が解釈する方法を、RAG が根本から変えうることに驚いたのを覚えています。

https://www.youtube.com/watch?v=5OIb9Rpz1og

そこへ Adelean の Pietro Mele 氏と Lucian Precup 氏による講演があり、私はすっかり圧倒されました。テーマは **Agentic RAG** です。従来の RAG では、LLM は文書を検索して要約します。一方 Agentic RAG は LLM に主体性を与えます。つまり、自身を改善するために何が必要かを判断するためのツールと自律性を与えます。LLM を文書を取ってくるだけの図書館司書にするのではなく、工具を持ったビル管理人のような存在に変えます。レンチとハンマーのどちらが必要かを自分で判断し、迷わず使いこなせるようになるのです。

新しい **Model Context Protocol (MCP) インターフェース** は OpenSearch 3.0 と連携できるようになり、複数のインターフェースを使い分ける必要が減って、すべてを 1 つのわかりやすい入口から扱えます。私が最も感銘を受けたのは、講演の姿勢でした。エージェントの登録方法、処理フローの設計方法、判断を実際のアクションに落とし込む方法を説明し、概念のわかりやすさと実装を両立させていました。

ビジョンと実用性を両立させるこのバランスは、OpenSearchCon の多くの講演に共通していて、素晴らしいと感じました。

## コミュニティの一員になる: 学びとアクセスのしやすさ

OpenSearchCon は運営も見事でした。すべての講演、録画、スライド、登壇者のプロフィールがオンラインで公開されていて、タグがきちんと付けられ、検索もできました。

カンファレンスのウェブサイトが整理されていてアクセスしやすいので、カンファレンスは 3 日間で終わるイベントではなく、継続して学べる場になっていました。情報の中で迷子になることなく、いつでもコンテンツに戻って講演を見直し、自分のペースで概念をじっくり咀嚼できます。

そしてコミュニティです。廊下での会話も講演と同じくらい価値があり、アイデアを共有したり新しいつながりができたりしました。昼食は上品に盛り付けられていて、ノベルティグッズは正直に言うのが恥ずかしいくらいたくさんもらいました。

OpenSearch が生きたエコシステムであることを実感したのは、これが初めてでした。何年もハチミツを食べてきて、ようやくミツバチの巣の中がどうなっているのかを見たような感覚です。持ち帰ったのは新しい知識だけではありません。このエコシステムと、それを作り上げている人たちの一員であるという実感も深まりました。

### 参考資料

JVector: [Vector Search Beyond the Hype: Real-World Implementation and Performance Insights – Samuel Herman, Datastax](https://opensearchconna2025.sched.com/event/25GoW/vector-search-beyond-the-hype-real-world-implementation-and-performance-insights-samuel-herman-datastax)

スナップショット: [Mastering OpenSearch Snapshots: From Basics To Advanced Strategies – Ashish Singh & Chaitanya KSR, Amazon Web Services](https://opensearchconna2025.sched.com/event/25Gqw/mastering-opensearch-snapshots-from-basics-to-advanced-strategies-ashish-singh-chaitanya-ksr-amazon-web-services)

Operator: [Autoscaling Search and Analytics in Kubernetes: The OpenSearch Operator Advantage – Pawel Wlodarczyk, Eliatra](https://opensearchconna2025.sched.com/event/25GrW/autoscaling-search-and-analytics-in-kubernetes-the-opensearch-operator-advantage-pawel-wlodarczyk-eliatra)

スケーリング: [Capacity Planning, and Scaling/Optimization for Vector Workloads – Jon Handler, Amazon Web Services](https://opensearchconna2025.sched.com/event/25GqS/capacity-planning-and-scalingoptimization-for-vector-workloads-jon-handler-amazon-web-services)

Agentic RAG: [Building Next-gen Search With OpenSearch – Pietro Mele & Lucian Precup, Adelean](https://opensearchconna2025.sched.com/event/25GpI/building-next-gen-search-with-opensearch-pietro-mele-lucian-precup-adelean)

トレーシング: [Kubernetes Under the Magnifying Glass: Observability With OpenSearch – Arnab Chatterjee](https://opensearchconna2025.sched.com/event/25GrN/kubernetes-under-the-magnifying-glass-observability-with-opensearch-arnab-chatterjee-nomura)
