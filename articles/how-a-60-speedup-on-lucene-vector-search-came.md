---
title: "[翻訳] Lucene のベクトル検索の 60% 高速化はアルゴリズムではなく CPU から生まれた"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "lucene", "vectorsearch", "simd", "graviton"]
publication_name: "opensearch"
published: true
published_at: 2026-07-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/how-a-60-speedup-on-lucene-vector-search-came-from-the-cpu-not-the-algorithm/

:::message
**TL;DR:** OpenSearchCon Europe 2026 で、Amazon の Shubham Chaudhary 氏が、Java の JVM の制約を避けてネイティブの SIMD 実装を導入し、Lucene のベクトル検索のレイテンシを 60% 削減した方法を紹介しました。チームは従来のようなアルゴリズムの変更には頼らず、AWS Graviton プロセッサなどの ARM CPU に向けたアーキテクチャ固有のコードを書くことで、ハードウェアのレベルで性能を最適化しました。このインフラレベルの改善は、OpenSearch の新しいバージョンでは裏側で自動的に適用されます。現在、この成果を Lucene のアップストリームに貢献し、より広い Lucene エコシステムで使えるようにする取り組みが進んでいます。
:::

https://www.youtube.com/watch?v=ssOsagjlRN0

*Amazon の Shubham Chaudhary 氏による OpenSearchCon Europe 2026 の講演をもとにした記事です。| [セッションの全編を見る →](https://www.youtube.com/watch?v=ssOsagjlRN0&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)*

ベクトル検索の高速化というと、話題はほぼ必ずアルゴリズムに向かいます。より優れた近似最近傍探索の手法、より工夫されたインデックス構造、より踏み込んだ量子化といった話です。一方で、CPU そのものが話題になることはめったにありません。最近のプロセッサは、その特性に合わせてソフトウェアを書けば、1 クロックサイクルあたりにこなせる処理量を大きく増やせます。

Shubham Chaudhary 氏の OpenSearchCon Europe 2026 のセッションは、まさにこの点を扱いました。講演タイトルは「Using Native CPU Vectorized Instructions for 60% Speedup on Lucene's KNN Vector Search」(CPU のネイティブなベクトル命令を使って Lucene の k-NN ベクトル検索を 60% 高速化する) です。この種の最適化は、ほとんどのアプリケーション開発者からは見えません。しかし、実行するすべてのベクトル検索クエリのレイテンシとスループットに、測定できるはっきりとした影響を与えます。講演はこの最適化を深く掘り下げた内容です。

## 誰も話題にしていなかったボトルネック

ベクトル検索の計算負荷が高い根本的な理由は、内積 (dot product) という 1 つの演算にあります。クエリベクトルと、インデックス内の候補ベクトルそれぞれとの類似度を計算するには、膨大な回数の浮動小数点の乗算と加算が必要です。クエリ数の多い大規模なワークロードでは、この計算の速さがそのままシステムの応答速度の上限になります。

最近の CPU には、まさにこの種の問題のために設計された SIMD (Single Instruction, Multiple Data) という機能があります。SIMD 命令は 1 回の演算で複数のデータ要素を処理します。浮動小数点数のペアを 1 組ずつ掛け算する代わりに、CPU は 8 組や 16 組をまとめて掛け算します。高速化の余地は大きいのですが、それを引き出すには、ソフトウェアがスカラー演算にフォールバックせずに実際に SIMD 命令を使う必要があります。

## Java では何が難しかったのか

Lucene のような Java ベースのシステムでまず思いつくのは、Java のネイティブアクセスの改善、具体的には Project Panama を使い、JVM を通じて SIMD の機能を利用する方法です。Chaudhary 氏のチームもこの方法を試しましたが、十分な結果は得られませんでした。Project Panama によるベクトル化は改善が進んでいるものの、オーバーヘッドと制約があり、ハードウェアが本来持つ性能を引き出しきれなかったのです。

そこでチームは JVM の外に出て、ネイティブの SIMD を直接実装することにしました。対象は ARM CPU、具体的には AWS Graviton 2 と Graviton 3 プロセッサで、アーキテクチャ固有のコードを書いています。これは小さな判断ではありません。Java の移植性の保証に頼らず、特定の CPU アーキテクチャに依存したコードを書いて保守し続けることになるからです。チームはこのトレードオフを承知の上で選びました。ARM ベースのシステムでベクトル検索のレイテンシを 60% 削減できたという結果が、その判断を正当化したからです。

## 「複数の CPU ファミリー」に対応する複雑さ

セッションの中でも技術的に特に興味深かったのは、複数の CPU ファミリーに対応するとは実際にどういうことか、という議論です。ARM と x86 では SIMD の命令セットが異なります。同じアーキテクチャでも世代によって使える機能や最適な命令の並びが違います。Graviton 3 で非常にうまくいく最適化が Graviton 2 では適切な実装ではないこともありますし、x86 ではまた事情が異なります。

Chaudhary 氏は、チームがこの複雑さにどう対処しているかを順に説明しました。その中には、実行時に検出した CPU の機能に応じて適切な実装を選ぶためのコード構成も含まれます。この種のエンジニアリングはインフラ層で行われ、アプリケーションのコードに現れることはありません。しかし、60% という数字を実際に実現しているのはこの作業です。

## OpenSearch ユーザーにとっての意味

AWS Graviton インスタンスを含む ARM ベースのインフラで OpenSearch を運用しているなら、この成果はベクトル検索のワークロードに直接役立ちます。この改善は、設定やオプトインを必要としません。Lucene に組み込まれており、Lucene のバージョンが更新されると OpenSearch にも取り込まれます。

Chaudhary 氏は、この成果を Lucene のアップストリームに貢献する取り組みの進捗にも触れました。貢献が実現すれば、より広い Java の検索エコシステム全体でこの成果を使えるようになります。そうなれば、2026 年に [OpenSearch コミュニティ](https://opensearch.org/community/)から生まれたインフラ関連の成果の中でも、特に影響の大きいものの 1 つになるでしょう。

検索性能の向上が実際にどこから生まれるのか、つまりアルゴリズムより下の層、ソフトウェアとハードウェアの接点に関心のあるエンジニアにとって、このセッションは 45 分の全編を見る価値があります。

[YouTube でセッションの全編を見る →](https://www.youtube.com/watch?v=ssOsagjlRN0&list=PLzgr9zSpws14VJOiJ-CC9cl8Hm7G2V61p)
