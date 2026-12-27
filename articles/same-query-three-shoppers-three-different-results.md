---
title: "[翻訳] 同じクエリでも買い物客ごとに結果が変わる OpenSearch のエージェント検索"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "search", "ai", "llm", "agent"]
publication_name: "opensearch"
published: true
published_at: 2026-12-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/same-query-three-shoppers-three-different-results-agentic-search-with-opensearch/

:::message
**TL;DR:** Open Source Summit Europe 2026 で、OpenSearch アンバサダーがエージェント検索 (agentic search) のライブデモを披露しました。flow agent が小規模言語モデルを使い、「dress watch」のような短いクエリを買い物客に合わせて書き換えてから、通常の BM25 インデックスに対して実行します。主なトレードオフはレイテンシで、キャッシュ、簡潔なプロンプト、ファインチューニングで短縮できます。デモのコードとモデルは公開されています。
:::

中古の高級品ショップで、買い物客が「dress watch」と入力したとします。検索エンジンは何十年も前から変わらないやり方で、単語の一致を探します。返ってくるのは腕時計、ドレス、また腕時計、またドレスです。どの結果にも正しい単語は含まれています。しかし、ドレスに合わせる腕時計 (ドレスウォッチ) を探している人にとって、その多くは役に立ちません。

これは、プラハで開催された Open Source Summit Europe 2026 のライブデモの冒頭の場面です。このデモでは、OpenSearch アンバサダーの Dotan Horovits 氏と Aswath Srinivasan 氏が、エージェント検索でこの問題を解決する方法を示しました。ストアやカタログ、社内ナレッジベースの検索を運用している人なら、この問題はすでに身に覚えがあるはずです。

## 2〜3 語のクエリと多くの推測

検索ボックスに段落を書き込む人はいません。ユーザーは 2〜3 語を入力し、その意図を汲み取ってもらうことを期待します。「brown bag」はスーパーマーケットとファッションストアで意味が違います。「jumper」は小売ではパーカーを指しますが、自動車の分野では別のものを指します。エンジニアのダッシュボード上では関連性スコアが高く見えても、買い物客がスコアを目にすることはありません。買い物客にわかるのは、探していたものが見つかったかどうかだけです。

## スイッチを入れるとドレスが消える

[エージェント検索](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/index/)を有効にすると、同じクエリの結果は約 50 件から 32 件に減り、すべてが腕時計になりました。デバッグビューには、システムが検索の前に買い物客の意図と適切な商品カテゴリを判断する過程が表示されていました。これが「特化 (specialization)」の実例です。

続いて、これがなぜ重要なのかを示す場面がありました。同じクエリ、同じインデックス、同じデータで、買い物客だけを 3 人に変えたのです。

- 予算 1,500 ユーロで初めて高級品を買う人には、予算内に収まる女性用腕時計が先頭に表示されました。
- 腕時計のコレクターには、数千ユーロの男性用腕時計が表示されました。
- ファッション業界の人には、より幅広い価格帯の女性用腕時計が表示されました。

モデルは誰が検索しているかを把握しており、それに合わせて結果が変わりました。これは、特化の上に重ねた「パーソナライゼーション (personalization)」の実例です。

## 内部の仕組み

[flow agent](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/flow-agent/) は OpenSearch に標準で含まれています。flow agent はクエリを受け取ると、買い物客が入力した検索語、その買い物客について把握している情報、ビジネスルールを言語モデルに渡します。モデルはリクエストを OpenSearch のクエリに書き換え、そのクエリを通常のインデックスに対して実行します。そのため、BM25 によるテキスト検索の速度はそのまま保たれます。モデルのプロバイダーは自由に選べます。クローズドなモデルに接続することも、オープンソースのモデルを自前でホストすることもできます。

## 巨大なモデルは不要

デモでは、80 億パラメータのオープンウェイトモデル Qwen3 を約 6 GB に量子化して使いました。チームは量子化した Ministral モデルも試しており、このタスクではクローズドな Anthropic のモデルでも同等の結果が得られたと述べています。クエリの書き換えは範囲の狭い作業なので、モデルのサイズは作業に見合ったもので十分だというのが、チームの主張です。

## 課題は速度

検索の処理経路に LLM の呼び出しが入ると、その分だけ待ち時間が生じます。買い物客は待ってくれない、と登壇者ははっきり述べました。レイテンシへの対策として、登壇者は 3 つの方法を挙げています。1 つ目は、プロンプトのプレフィックスを含め、キャッシュできるものはキャッシュすることです。2 つ目は、プロンプトを簡潔に保つことです。3 つ目は、小規模なモデルをファインチューニングして、自社のクエリ形式をあらかじめ覚えさせ、必要な指示を減らすことです。学習データは、入力と出力の例をいくつか手で書き、残りはより高性能なモデルに生成させます。このコストは最初の 1 回だけです。レイテンシを短縮する方法の詳細は、AWS の Principal OpenSearch Specialist である Cedric Pelvet 氏が解説している[こちらの動画](https://www.youtube.com/watch?v=A4UZHOMa3Lk&t=838s)を参照してください。

## 今後の可能性

登壇者は、デモには含まれていない提案として、あるアイデアを示しました。稼働中の検索トラフィックからは、すでに入力と出力のペアが得られています。各結果を NDCG などの検索品質指標でスコア付けし、そのスコアを強化学習でモデルにフィードバックすれば、モデルは自社のドメインに合わせて適応を続けられます。

flow agent は選択肢の 1 つにすぎません。OpenSearch には、チャットボット向けの conversational agent に加え、調査や根本原因分析などの作業に向けた plan-execute-reflect エージェントやマルチエージェント構成も用意されています。OpenSearch の AI エージェントについては、こちらの[ブログ記事](https://opensearch.org/blog/introduction-to-ai-agents-in-opensearch-from-simple-flow-agents-to-advanced-react-multi-agent-systems/)を参照してください。

## 試してみる

デモのソースコードは公開されています。また、[OpenSearch Dashboards](https://opensearch.org/platform/opensearch-dashboards/) の AI 検索フローには、ハイブリッド検索、セマンティック検索、RAG、エージェント検索のテンプレートが用意されています。OpenSearch プロジェクトには 140 を超える GitHub リポジトリがあり、400 以上の組織から約 2,700 人のアクティブなコントリビューターが参加しています。コントリビューションは前年比で 31% 増えています。開発に取り組むのはあなた 1 人ではありません。

- [講演の全編を見る](https://www.youtube.com/watch?v=ka4Gs6qD4ds&list=PLEZoWI1cXcRY)
- [講演で使用したデモのリポジトリ](https://github.com/sharp-pixel/LaTrouvaille)
- [学習用のコード](https://github.com/sharp-pixel/LaTrouvaille/tree/main/query-understanding-training)
- [講演で学習・使用したモデル](https://huggingface.co/sharp-pixel/opensearch-agentic-dsl)
