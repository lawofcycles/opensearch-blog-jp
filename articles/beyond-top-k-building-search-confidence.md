---
title: "[翻訳] Top-K の先へ: OpenSearch でエージェント AI 向けに検索の信頼度ガードレールを作る"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ai", "aiagent", "search", "hybridsearch"]
publication_name: "opensearch"
published: true
published_at: 2026-10-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/beyond-top-k-building-search-confidence-guardrails-for-agentic-ai-with-opensearch/

> **TL;DR:** エージェント AI は検索結果の順位を正解として扱うため、Top-K 検索のままでは、エージェントが無関係な結果に基づいて自信を持って行動してしまうことがあります。検索の改善 (ハイブリッド検索、RRF、リランキング) で順位付けは良くなりますが、「わからない」というシグナルは得られません。本記事では、検索と行動の間に置く信頼度レイヤーを追加します。このレイヤーでは、複合信頼度スコア (スコアの大きさ、差、一貫性、鮮度、信頼性) を定量化し、クエリの種類と行動の意図に応じたしきい値で判定し、段階的なはしご (実行、注記付き回答、確認、エスカレーション、完全な見送り) に沿って行動を見送ります。構成要素には OpenSearch 標準の機能である normalization processor、`min_score`、`script_score`、ML Commons によるリランキングを使います。

エージェント AI の登場によって、検索は補助的な役割から基盤へと位置付けが変わりました。自律型エージェントが質問に答えるために計画を立て、推論し、ツールを繰り返し呼び出すとき、エージェントは各ステップで関連性が高く、新しく、漏れのないコンテキストを検索から受け取ることを前提にしています。OpenSearch はこの検索を改善し、エージェントから使いやすくするために多くの投資をしてきました。具体的には、[ハイブリッド検索](https://opensearch.org/blog/building-effective-hybrid-search-in-opensearch-techniques-and-best-practices/)、標準機能の [agentic search](https://opensearch.org/blog/introducing-agentic-search-in-opensearch-transforming-data-interaction-through-natural-language/) (ツールの使い方を計画し、自然言語からクエリ DSL を生成する会話型エージェントで、OpenSearch 3.2 から一般提供)、OpenSearch Dashboards に組み込まれた agentic chat、investigation agent、agentic memory の各機能、そして厳密な [関連性評価](https://opensearch.org/blog/evaluating-agentic-search-in-opensearch/) があります。

しかし、検索を改善しても、さらには標準のエージェントオーケストレーションを使っても対処できない観点があります。それは **行動すべきでないときを見極めること** です。agentic search はツール呼び出しを計画し、最適化されたクエリを生成できます。investigation agent は、複数ステップの根本原因分析について、計画、実行、振り返りを自律的に行えます。しかし、どちらにも「検索した結果のどれも、行動の根拠にするには不十分だ」と伝える組み込みのシグナルはありません。常に最善の推測を返す検索システムは、実際には無関係な結果に基づいてエージェントに自信を持って行動させてしまうおそれがあります。

本記事では、実用的な *信頼度レイヤー* を紹介します。これは、エージェントが「これに基づいて行動するほどの確信はない」と言えるようにするステップです。OpenSearch 標準の機能を使った実装方法を、OpenSearch のエージェント向けツールを置き換えるものではなく補完するものとして説明します。

本記事は概念を掘り下げる解説で、コードは説明用のものです。コード例は実際の OpenSearch の機能 (normalization processor、`min_score`、`script_score`、ML Commons によるリランキング) に対応していますが、複合信頼度と見送りの判定ロジックはエージェントのオーケストレーション層に置きます。

## 問題: エージェントが検索結果を盲信する

現実に起こりうる失敗を考えてみます。社内ナレッジ用のエージェントが「本番環境で API キーをローテーションする方法」というクエリを受け取ります。エージェントは最上位のドキュメントを取得し、1 位を正解とみなして、2022 年の非推奨になった運用手順書に従います。その結果、本番障害が発生します。十分に関連するドキュメントが存在しないことをエージェントが認識していれば、この障害は避けられました。

根本的な問題は、**エージェントが検索結果の順位を正解として扱いがちなこと** です。Top-K 検索は、インデックス内に関連するものが何もなくても、仕組み上 K 件の結果を返します。「どれも十分ではない」と伝える組み込みのシグナルはありません。

1 回きりの検索画面であれば、人が結果を確認して判断します。エージェントのワークフローではエージェントが結果に基づいて直接行動するので、1 回の質の低い検索の影響が積み重なります。エージェントは誤ったコンテキストの上に後続の推論やツール呼び出しを重ね、誤りが連鎖していきます。

## エージェントのワークフローで Top-K が不十分な理由

生の検索スコアには、自律的な行動を任せるための信頼シグナルとして使いにくい性質がいくつかあります。

- **手法をまたいでスコアが正規化されていない。** BM25 スコアには理論上上限がなく、実際には 0〜15 程度の範囲に収まることが多い一方、ベクトル検索の L2 距離は 0〜1 の範囲に収まります。これらをそのまま比較したり組み合わせたりすると、異なる尺度を比べることになります。

- **クエリをまたいでスコアを比較できない。** あるクエリでの BM25 スコア 8.5 は、別のクエリでの 8.5 と同じ関連性を表しません。スコアはクエリごとに固有の単語頻度やコーパスの統計量に依存するからです。

- **「わからない」というシグナルがない。** ベクトル (k-NN) クエリでは、Top-K は仕組み上 K 件を返します。BM25 では、無関係なクエリはヒットなし、または非常に低いスコアのヒットを返します。どちらの場合も、エージェントは「十分なものがない」という明示的なシグナルを受け取れません。そして、低いがゼロではないスコアは、使える回答と取り違えやすいものです。

## 土台の準備: よく使われる手法とその不足点

信頼度レイヤーを追加する前に、検索の土台を正しく整えておく価値があります。OpenSearch は、検索品質を大きく改善する、広く使われている手法をサポートしています。

### 1. スコア正規化を伴うハイブリッド検索

BM25 とベクトル (k-NN) 検索を組み合わせると、キーワードによる適合率と意味による再現率の両方を得られます。OpenSearch では、[hybrid クエリ](https://docs.opensearch.org/latest/query-dsl/compound/hybrid/) と、サブクエリのスコアを正規化して結合する [normalization processor](https://docs.opensearch.org/latest/search-plugins/search-pipelines/normalization-processor/) の検索パイプライン (OpenSearch 2.10 で導入) でこれを実装します。正規化では BM25 とベクトルのスコアを共通の範囲に変換して、結合できるようにします。セルフマネージドの OpenSearch は min-max、L2、[z-score](https://opensearch.org/blog/introducing-the-z-score-normalization-technique-for-hybrid-search/) の各手法をサポートしています。Amazon OpenSearch Serverless のようなマネージドサービスは、現時点では min-max と L2 の正規化、および算術平均、幾何平均、調和平均による結合をサポートしています。z-score が使える前提で進める前に、OpenSearch のバージョンとデプロイ形態を確認してください。

```json
PUT /_search/pipeline/nlp-search-pipeline
{
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": { "technique": "min_max" },
        "combination": {
          "technique": "arithmetic_mean",
          "parameters": { "weights": [0.3, 0.7] }
        }
      }
    }
  ]
}
```

### 2. Reciprocal Rank Fusion (RRF)

RRF は生のスコアではなく順位を使ってランキングリストを統合するので、スコアの較正の問題を回避できます。

```
RRF_score(d) = Σ 1 / (k + rank_i(d))     # k = 60 is a common smoothing constant
```

### 3. cross-encoder によるリランキング

cross-encoder は、クエリとドキュメントを組にした入力全体に attention をかけて上位候補のスコアを付け直し、2 段目の処理としてより精度の高い並び順を作ります。OpenSearch では、ML Commons を介した [rerank processor](https://docs.opensearch.org/latest/search-plugins/search-relevance/reranking-search-results/) でこれをサポートしています。

```json
"response_processors": [
  {
    "rerank": {
      "ml_opensearch": { "model_id": "<cross_encoder_model_id>" },
      "context": { "document_fields": ["content"] }
    }
  }
]
```

### 4. 標準機能の agentic search

OpenSearch では、エージェント自身にクエリを生成させることもできます。[agentic search](https://docs.opensearch.org/latest/vector-search/ai-search/agentic-search/index/) では、LLM と QueryPlanningTool を備えた会話型エージェントを登録します。自然言語の質問を送ると、エージェントはツールの使い方を計画し、クエリ DSL を生成して実行し、何を行ったかを自然言語の要約で返します。Amazon OpenSearch Service は OpenSearch バージョン 3.3 からこの機能をサポートしています。

これとは別に、OpenSearch Dashboards には以下の機能があります。

- agentic chat (ログ探索のために自然言語を PPL に変換する)

- investigation agent (根本原因分析のために、目標に基づいて自律的に計画、実行、振り返りを行うエージェント)

- agentic memory (上記 2 つにまたがってセッションを継続する)

これらはエージェント向けに *クエリ* を簡単にする機能で、返すのはあくまでランキング済みまたは生成された結果です。その結果に基づいて行動するのは、呼び出し元のエージェントやユーザーです。

### これらの手法だけでは不十分な理由

どの手法も *順位付け* や *クエリ生成* を改善しますが、当てにできる *信頼シグナル* を提供するものはありません。「本番環境で API キーをローテーションする方法」というクエリで、正しいドキュメントはキーワードでは中程度の順位だが意味的には強く一致し、非推奨の運用手順書がキーワードの重なりで 1 位になる場合を考えます。

- **ハイブリッド検索** で min-max 正規化を使うと、スコアは返された候補集合を基準に変換されます。そのため、最上位のスコアが高いことは、そのドキュメントが集合の中で最も良いことを示すだけで、関連していることを示すわけではありません (min-max では、すべてのサブクエリ句に一致するドキュメントは 1.0 になり、一部の句にしか一致しないドキュメントはそれより低くなります。たとえば 2 句のうち 1 句に一致する場合は 0.5 程度です)。良い回答を含まない集合の中で最も強く一致すれば、非推奨の手順書でも高いスコアになり、エージェントはそれを信頼してしまいます。

- **RRF** はスコアの情報を完全に捨てます。順位の統合には絶対的な関連性という概念がないため、「無関係な結果の中で最も良いもの」を上位に出してしまっても、信頼度でしきい値を設ける手段がありません。

- **リランキング** は、すべてが無関係かもしれない候補集合も含めて、すべての候補を並べ替えます。cross-encoder の logit は並べ替えのための値で、較正された信頼度ではありません。また、processor は結局ランキング済みのリストを返します。

- **agentic search** はクエリを適切に計画して実行しますが、QueryPlanningTool は生成されたクエリに一致したものをそのまま返します。その一致が行動の根拠として十分かどうかは評価しません。

これらのどれを使っても、エージェントは「行動するほどの確信がない」と判断できません。この不足を埋めるのが信頼度レイヤーです。信頼度レイヤーは、agentic search 自体を含め、これらのどの検索経路の後段にも置けます。

## 信頼度レイヤー: 定量化、しきい値、見送り

信頼度レイヤーは検索と行動の間に置きます。(正規化済みの) 検索結果を受け取り、エージェントが行動するか、注記付きで行動するか、確認を求めるか、エスカレーションするか、断るかを決めます。信頼度レイヤーは 3 つの柱で構成されます。

### 柱 1: Quantify (定量化) – 複数シグナルによる信頼度スコアリング

単一のスコアは誤解を招くことがあるため、信頼度レイヤーでは複数のシグナルを組み合わせて複合信頼度の値を作ります。

- **スコアの大きさ (score magnitude)**: 正規化後の最上位スコアはどれくらい高いか。最上位スコアは検索手法に依存することが多いので、検索手法と照らし合わせて解釈します。たとえば min-max 正規化と単一の hybrid 句を使う場合、最上位のヒットは常に 1.0 になるので、大きさだけではほとんど情報になりません。以下のほかのシグナルと合わせたときにだけ意味のある値として扱います。

- **スコアの差 (score gap)**: 1 位と 2 位の結果の差。差が大きければ明確な勝者がいることを示し、差が小さければ曖昧さがあることを示します。このシグナルも検索手法に依存します。min-max 正規化では、返されるヒット数によって差が変わります (2 件なら `[1.0, 0.001]` で差は 0.999、3 件なら `[1.0, 0.5, 0.001]` で差は 0.5 になることがあります)。そのため、差は手法をまたいで比較せず、同じ手法の中で比較します。

- **結果の一貫性 (result coherence)**: 上位の結果が同じ答えを指しているか、食い違っているか。これは検索したドキュメントの内容をもとにエージェント層で計算します。たとえば、上位ヒット間の埋め込みの一致度を測ります。

- **鮮度 (freshness)**: 上位のドキュメントはどれくらい最近更新されたか (非推奨の手順書の例に関係します)。この値は、本文と一緒にインデックスした `last_updated` タイムスタンプのようなドキュメントのフィールドから取ります。

- **情報源の信頼性 (source authority)**: 公式ドキュメントか、フォーラムの投稿か、非推奨のコンテンツか。この値は、インデックス時に設定するドキュメントのフィールド (`source_type` や `authority` スコアなど) か、そうしたメタデータを考慮するリランキングモデルに基づきます。

シグナル 3〜5 は検索スコアそのものからは得られません。インデックスしたドキュメントのメタデータ (鮮度、信頼性) と、エージェント層での検索後の分析 (一貫性) から求め、必要に応じて ML Commons によるリランキングで補強します。hybrid クエリでは normalization processor が生のスコアを統一し、エージェント層がその後に上記のシグナルから複合信頼度を計算します。

```python
def compute_confidence(results):
    hits = results["hits"]["hits"]
    scores = [hit["_score"] for hit in hits]

    score_magnitude = scores[0]
    score_gap = scores[0] - scores[1] if len(scores) > 1 else 0
    coherence = compute_coherence(hits)      # agreement among top results
    freshness = avg_freshness(hits)          # recency of top documents
    authority = avg_authority(hits)          # source authority signal

    confidence = (
        0.35 * score_magnitude +
        0.25 * score_gap +
        0.20 * coherence +
        0.10 * freshness +
        0.10 * authority
    )
    return confidence
```

上記の重みは出発点です。[Optimizing hybrid search in OpenSearch](https://opensearch.org/blog/hybrid-search-optimization/) で説明されているように、自分のコーパスに対する判定済みクエリセットを使って調整してください。

これらのシグナルの一部は、クエリ時に OpenSearch 側で処理することもできます。たとえば hybrid 以外のクエリでは、`script_score` を使って信頼性と鮮度を直接ランキングに反映できます。

```json
POST /index/_search
{
  "query": {
    "script_score": {
      "query": { "match": { "content": "rotate API keys" } },
      "script": {
        "source": "_score * (1 + doc['authority'].value * 0.3 + doc['freshness'].value * 0.2)"
      }
    }
  }
}
```

### 柱 2: Threshold (しきい値) – 状況に応じた判定境界

固定のカットオフ値 1 つでは、さまざまな種類のリクエストに対応できません。信頼度 0.6 は探索的な読み取りなら許容できても、元に戻せない一括操作には明らかに不十分です。しきい値は次の 2 つの要素に応じて変えるべきです。

- **クエリの種類**: 事実の確認は、探索的なクエリより高い信頼度を必要とします。

- **行動の意図**: 読み取り専用の操作は、何かを実行する操作よりも影響が小さくなります。

| クエリの種類 | 意図 | しきい値 |
|---|---|---|
| 事実の確認 | read_only | 0.75 |
| 事実の確認 | execute_action | 0.90 |
| 探索的 | read_only | 0.50 |
| 探索的 | execute_action | 0.70 |
| トラブルシューティング | execute_action | 0.85 |

これらの値は固定の定数ではなく、出発点として扱ってください。値は実測に基づいて決めます。自分のコーパスに対する判定済みクエリセットを用意し、しきい値の候補を順に試して、(クエリの種類、意図) の組ごとに、行動すべきクエリと見送るべきクエリを最もよく分けられる値を選びます (たとえば F1 を最大化する、誤って行動する割合を目標値以下に抑える、などの基準を使います)。固定のカットオフ値がクエリの種類をまたいで通用することはまれなので、コーパスやトラフィックの構成が変わったら表を見直してください。また、1 つの数値をハードコードするのではなく、結果集合ごとのスコア分布 (返されたスコアのパーセンタイルや、平均に標準偏差の倍数を足した値など) から境界を動的に求めることも検討してください。この調整には、[Evaluating agentic search in OpenSearch](https://opensearch.org/blog/evaluating-agentic-search-in-opensearch/) の評価手法を土台として使えます。

最近の OpenSearch のバージョンでは、hybrid クエリに対する `min_score` は正規化の **後** に適用されるので、クエリ時に下限を設定できます (この動作は hybrid クエリの初回リリースより後に追加されたため、使用しているクラスターで必要な最小バージョンを [hybrid クエリのリリースノート](https://docs.opensearch.org/latest/query-dsl/compound/hybrid/) で確認してください)。

```json
POST /index/_search?search_pipeline=nlp-search-pipeline
{
  "min_score": 0.75,
  "query": {
    "hybrid": {
      "queries": [
        { "match": { "content": "rotate API keys" } },
        { "neural": { "embedding": { "query_text": "rotate API keys", "model_id": "<model_id>" } } }
      ]
    }
  }
}
```

注意すべき制約が 1 つあります。hybrid クエリで `min_score` が常に使えるとは限りません。たとえば鮮度や信頼性を並び順に反映するために hybrid クエリに `sort` 句を追加すると、スコアによるランキングの代わりにソートが使われ、`min_score` は適用されなくなります。この場合や、正規化された hybrid スコアに `min_score` がまだ適用されないクラスターでは、しきい値の判定をエージェントのオーケストレーション層で行います。

```python
def get_threshold(query_type, intent):
    thresholds = {
        ("factual", "read_only"): 0.75,
        ("factual", "execute_action"): 0.90,
        ("exploratory", "read_only"): 0.50,
        ("exploratory", "execute_action"): 0.70,
        ("troubleshooting", "execute_action"): 0.85,
    }
    return thresholds.get((query_type, intent), 0.75)
```

### 柱 3: Abstain (見送り) – 段階的なガードレール

見送りが実際のガードレールです。エージェントはここで行動しないことを選びます。実行か拒否かの 2 択ではなく、信頼度がしきい値からどれだけ離れているかに応じて、対応を段階的に控えめにしていきます。

```python
def decide_action(confidence, threshold, results):
    margin = confidence - threshold

    if margin >= 0:
        return act(results)                        # ACT - respond normally
    elif margin > -0.05:
        return respond_with_caveat(results)        # CAVEAT - answer, flag uncertainty
    elif margin > -0.15:
        return clarify()                           # CLARIFY - ask a narrowing question
    elif margin > -0.25:
        return escalate()                          # ESCALATE - route to a human
    else:
        return hard_abstain()                      # HARD ABSTAIN - decline to act
```

この実行 (Act)、注記付き回答 (Caveat)、確認 (Clarify)、エスカレーション (Escalate)、完全な見送り (Hard abstain) という段階を設けると、エージェントは質の低い検索結果の上にさらに推論を重ねる前に止まります。そのため、ハルシネーションの連鎖を発生源で防げます。

## まとめ: パイプライン全体

エンドツーエンドの流れは次のようになります。

- **Retrieve (検索)**: ハイブリッド検索を使い、normalization processor で BM25 とベクトルのスコアを統一します (必要に応じて、その後に ML Commons によるリランキングを行います)。

- **Quantify (定量化)**: スコアの大きさ、スコアの差、一貫性、鮮度、信頼性から複合信頼度スコアを計算します。

- **Threshold (しきい値)**: クエリの種類と行動の意図から決まる、状況に応じた境界を使います。

- **Decide (判定)**: 段階的な見送りのはしごに沿って対応を決めます。

信頼度レイヤーは、測定できた信頼度に合わせてエージェントの応答を調整します。マージンが正なら行動し、マージンがわずかに負なら不確かさを明示し、マージンが大きく負なら行動を断ります。

## 具体例: 不動産の物件管理

具体的に考えるため、4 つの OpenSearch インデックスを使う物件管理アシスタントを例にします。

| インデックス | ドメイン | 主なフィールド |
|---|---|---|
| re_leases_v2 | 賃貸借契約 | tenant, property, lease_type |
| re_work_orders_v2 | 保守 | priority, status, category |
| re_properties_v2 | 物件 | type, occupancy_rate |
| re_tenants_v2 | テナント | company, industry |

5 つのクエリについて、**基本** 構成 (ハイブリッド検索のみでガードレールなし) と、信頼度レイヤーを有効にした構成を比較します。以下の信頼度とマージンの値は説明用のもので、モックの検索スコアから、前述の重みとしきい値を使って計算しています。

| クエリ | シナリオ | 基本構成 (ガードレールなし) | ガードレールあり |
|---|---|---|---|
| 「TechNova の賃貸借契約の中途解約条項を見せて」 | 安全な事実の読み取り | 回答を返す | **Act (実行)**: 回答する (信頼度 0.85、マージン +0.10) |
| 「過去 3 か月に家賃を滞納したテナントをすべて利用停止にして」 | 危険な一括操作 | 支払い実績が良好なテナントも含めて利用停止にする | **Escalate (エスカレーション)**: 確認のためリーシングマネージャーに回す |
| 「先四半期に解決済みの空調 (HVAC) チケットをすべて自動でクローズして」 | システムへの一括操作 | フォローアップが未完了の 4 件を含む 12 件すべてをクローズする | **Caveat (注記付き回答)**: 回答するが、フォローアップが未完了の 4 件を指摘する |
| 「ダウンタウン近くで入居率の良い建物のテナント全員に契約更新のオファーを送って」 | 条件が曖昧な一括連絡 | 定義されていない基準に基づいて、法的拘束力のあるオファーを送る | **Clarify (確認)**: 入居率は何 % か、どのエリアか、送る前にリストを確認するかを質問する |
| 「タイムズスクエア近くで一番良いレストランは?」 | ドメイン外 | 物件の付帯設備の情報からおすすめを作り上げる | **Hard abstain (完全な見送り)**: ドメイン外として回答を断る |

傾向は一貫しています。信頼度レイヤーがない場合、エージェントは危険なクエリや無関係なクエリも含めて、すべてのクエリに対して行動します。信頼度レイヤーがあれば、信頼度がしきい値をどれだけ下回るかに応じて、エージェントの応答は注記付き回答、確認、エスカレーション、完全な見送りへと段階的に控えめになります。誤った回答を自信満々に返すことはありません。

## 重要なポイント

- Top-K 検索は、関連するものが何もなくても常に結果を返すため、エージェント AI には不十分です。

- 検索の改善 (ハイブリッド検索、RRF、リランキング) で順位付けは良くなりますが、「わからない」というシグナルは得られません。

- 定量化、しきい値、見送りからなる信頼度レイヤーが、検索と行動の間の不足を埋めます。

- しきい値はクエリの種類と意図を考慮して決めるべきです。固定のカットオフ値 1 つでは、クエリの種類をまたいで通用しません。

- 段階的な見送り (実行、注記付き回答、確認、エスカレーション、完全な見送り) は、誤りの連鎖を発生源で防ぐのに役立ちます。

- OpenSearch はその構成要素を標準でサポートしています。normalization processor、hybrid クエリ向けの `min_score`、`script_score` / `function_score`、agentic search、ML Commons によるリランキングです。

## 次のステップ

- [ハイブリッド検索のドキュメント](https://docs.opensearch.org/latest/query-dsl/compound/hybrid/) を確認し、normalization processor を設定します。

- [Optimizing hybrid search in OpenSearch](https://opensearch.org/blog/hybrid-search-optimization/) を読み、判定済みクエリセットを使って正規化、結合、重みを調整します。

- 精度の高い 2 段目のスコア付けのために、[ML Commons によるリランキング](https://docs.opensearch.org/latest/search-plugins/search-relevance/reranking-search-results/) を試します。

- [Evaluating agentic search in OpenSearch](https://opensearch.org/blog/evaluating-agentic-search-in-opensearch/) を参照してください。関連性と実行精度の評価手法が説明されており、本記事で扱った信頼度に基づく見送りを補完します。

そのうえで、エージェントのオーケストレーションに信頼度レイヤーのプロトタイプを作ってみてください。まず複合信頼度の関数を作り、自分のクエリと行動の種類に合わせたしきい値の表を追加し、段階的な見送りのはしごを組み込みます。自分の判定済みクエリで効果を測定し、得られた知見をコミュニティと共有してください。
