---
title: "[翻訳] エンタープライズ検索を変える OpenSearch Vector Engine"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "hybridsearch", "rag", "knn"]
publication_name: "opensearch"
published: true
published_at: 2026-02-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/revolutionizing-enterprise-search-opensearch-vector-engine-unleashed/

エンタープライズ検索システムは、長年キーワードベースの検索手法を土台にしてきました。しかし、組織が生み出すデータセットが大規模かつ多様になるにつれ、こうしたシステムでは、厳密な一致を求めるクエリ、同義語、文脈上の意味のいずれに対しても関連性の高い結果を返すことが難しくなっています。OpenSearch は Elasticsearch からフォークされたオープンソースの検索・分析スイートで、現在は Linux Foundation の一部です。OpenSearch は [OpenSearch Vector Engine](https://opensearch.org/platform/vector-engine/) によって検索のあり方を変える機能を提供しており、セマンティック検索、ハイブリッド検索、AI を活用した検索を実現できます。本記事では、OpenSearch のベクトル機能を使ってエンタープライズ検索をモダナイズするための技術的な基礎、実践的な活用方法、戦略上のメリットを、コード例、デプロイ戦略、実際のユースケースを交えて解説します。

## ベクトル検索の基礎: キーワードの先へ

従来のキーワードマッチングでは、検索エンジンは転置インデックスと BM25 などのアルゴリズムによる字句解析を使い、キーワードの出現頻度や位置に基づいてドキュメントをランク付けします。この方法は有効ですが、検索の意図を汲み取ること、意味の類似度を測ること、画像や音声などのマルチモーダルなデータを扱うことは苦手です。

OpenSearch は k 近傍法 (k-NN) によるベクトル検索の拡張機能でこうした弱点を補います。この拡張機能を使うと、BERT (Bidirectional Encoder Representations from Transformers)、Sentence Transformers、特定ドメイン向けの埋め込みモデルなどの深層学習モデルが生成する高次元のベクトル表現をインデックス化し、検索できます。

埋め込みは意味をエンコードしたものなので、単語の完全一致ではなく文脈上の近さに基づいてドキュメントやレコードを取得できます。たとえば「クラウドインフラストラクチャの最適化 (optimizing cloud infrastructure)」と「クラウドシステムのパフォーマンス改善 (improving cloud system performance)」は、字面は異なりますが、ベクトル空間上では互いに近い位置に集まります。

## ベクトル対応インデックスの設定

OpenSearch でベクトル対応インデックスを設定するには、ベクトルフィールドとその次元数、検索の設定を指定するカスタムマッピングを定義します。以下は、Transformer モデルが生成する一般的な 768 次元のテキスト埋め込みに合わせた設定の例です。

```json
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "text_embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "method": {
          "name": "hnsw",
          "space_type": "cosinesimil",
          "engine": "faiss"
        }
      },
      "title": { "type": "text" },
      "content": { "type": "text" },
      "metadata": { "type": "keyword" }
    }
  }
}
```

Hierarchical Navigable Small World (HNSW) グラフアルゴリズムは近似最近傍探索を高速化します。数百万件のベクトルを持つエンタープライズのデータセットでスケーラビリティを確保するうえで、HNSW は欠かせません。

## 埋め込み生成パイプライン

組織は埋め込みを効率よく生成・処理する仕組みを整備しており、多くの場合、Apache Kafka、Apache Spark、独自のバッチジョブなどのデータ処理フレームワークに機械学習モデルを組み込んでいます。オフラインの前処理でテキスト、画像、音声から埋め込みを抽出し、ドキュメント ID、タイムスタンプ、カテゴリタグなどのメタデータと一緒に OpenSearch へ大量にインデックスします。

OpenSearch は Python や Java のクライアントに加えて、推論や処理のための API も提供しています。以下の Python コードは、Hugging Face Transformers と `opensearch-py` クライアントを使って埋め込みを生成し、ドキュメントをインデックスする例です。

```python
from transformers import AutoTokenizer, AutoModel
import torch
from opensearchpy import OpenSearch

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
model = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
client = OpenSearch(hosts=[{'host': 'localhost', 'port': 9200}])

def get_embedding(text):
    inputs = tokenizer(text, return_tensors='pt', truncation=True)
    outputs = model(**inputs)
    embeddings = outputs.last_hidden_state.mean(dim=1)
    return embeddings.detach().numpy()[0]

docs = [
    {"id": "1", "title": "Cloud Optimization", "content": "Techniques to optimize cloud infrastructure"},
    {"id": "2", "title": "Kubernetes Scaling", "content": "Best practices for scaling Kubernetes workloads"}
]

for doc in docs:
    embedding = get_embedding(doc['content']).tolist()
    client.index(index="enterprise_docs", id=doc['id'], body={
        "title": doc['title'],
        "content": doc['content'],
        "text_embedding": embedding,
        "metadata": "tech-doc"
    })
```

## ハイブリッド検索: テキスト検索とセマンティック検索の長所を組み合わせる

ベクトル検索は意図や意味を捉えるのに優れていますが、完全一致やフィルタリングでは依然としてテキスト検索に分があります。OpenSearch は両者を組み合わせたハイブリッド検索をサポートしており、エンタープライズ検索の再現率と適合率を改善できます。

ハイブリッド検索では、テキスト検索のクエリとベクトル検索のクエリを同時に発行し、スコアを正規化したうえで、Reciprocal Rank Fusion (RRF) や加重平均などの手法で統合します。たとえば、同じインデックスに対して BM25 と k-NN を組み合わせるクエリは次のようになります。

```json
POST /enterprise_docs/_search
{
  "query": {
    "hybrid": {
      "queries": [
        { "match": { "content": "cloud infrastructure optimization" }},
        { "knn": { "text_embedding": { "vector": [0.15, 0.32, ...], "k": 10 }}}
      ],
      "normalization": "min_max",
      "combination": "rrf"
    }
  }
}
```

ハイブリッド検索のパイプラインでは、ベクトルによるランク付けの前にテキスト検索のフィルターをかけて探索範囲を絞り込むことがよくあります。こうすると、大規模なデプロイ環境でもレイテンシーと関連性が改善します。ハイブリッドモデルを導入した企業からは、検索の適合率やユーザー満足度の指標が 15〜25% 向上したという報告があります。

## エンタープライズ検索のユースケース

- **ナレッジマネジメント**: 製品マニュアル、人事規程、技術文書を整理し、文脈を踏まえてすばやく取得できるようにします。
- **カスタマーサポート**: 検索拡張生成 (RAG) アーキテクチャでインテリジェントなチャットボットを構築します。チャットボットはベクトル検索で根拠となる規程の該当箇所や過去のチケット情報を正確に取得します。
- **EC**: 画像とテキストの埋め込みを使ってカタログ検索を強化し、自然言語のクエリや同義語に対応したり、レコメンドシステムを構築したりします。
- **セキュリティ分析**: ログデータと脅威インテリジェンスを相関分析し、インシデントを早期に検出します。

## OpenSearch による RAG

RAG は OpenSearch のベクトル検索と大規模言語モデル (LLM) を組み合わせ、AI を活用したアプリケーションで文脈に即した正確かつ最新の回答を生成する手法です。OpenSearch は検索レイヤーとして意味的に関連するドキュメントや文章の断片を取得し、それらを GPT や独自の Transformer モデルなどの生成モデルに根拠となるコンテキストとして渡します。

## RAG ソリューションのアーキテクチャ

RAG では、まずクエリを埋め込みに変換して OpenSearch に渡します。OpenSearch はベクトル検索で関連性の高い上位 k 件のドキュメントを取得します。取得したドキュメントが LLM に事実に基づくコンテキストを与えるので、回答の正確性が高まり、ハルシネーションを抑えられます。

## Python クライアントとの連携例

```python
from transformers import AutoTokenizer, AutoModel
from opensearchpy import OpenSearch

tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
model = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
client = OpenSearch(hosts=[{'host': 'localhost', 'port': 9200}])

def embed_query(query):
    inputs = tokenizer(query, return_tensors='pt', truncation=True)
    outputs = model(**inputs)
    embedding = outputs.last_hidden_state.mean(dim=1).detach().numpy()[0]
    return embedding.tolist()

def search_open_search(embedding, k=5):
    response = client.search(
        index='enterprise_docs',
        body={
            "size": k,
            "query": {
                "knn": {
                    "text_embedding": {
                        "vector": embedding,
                        "k": k
                    }
                }
            }
        }
    )
    return [hit['_source'] for hit in response['hits']['hits']]

query = "Best practices for cloud system scaling"
embedding = embed_query(query)
results = search_open_search(embedding)

for doc in results:
    print(doc['title'], ":", doc['content'])
```

## OpenSearch Vector Engine の本番運用

ここからは、本番運用に向けたポイントを詳しく説明します。

## デプロイとスケーラビリティ

本番環境のデプロイでは、以下を活用する必要があります。

- **シャーディングとレプリケーション**: インデックスとシャードを管理し、パフォーマンスと耐障害性を高めます。
- **セキュリティ**: ロールベースのアクセス制御 (RBAC)、通信の暗号化、監査ログを使います。
- **マネージドサービス**: Amazon OpenSearch Service では、サーバーレスのベクトル検索機能、オートスケーリング、AWS Graviton プロセッサーによるコスト最適化を利用できます。
- **モニタリング**: OpenSearch のダッシュボードやプラグインを使って、クエリの応答時間、インデックスの健全性、ベクトル関連のメトリクスを監視できます。

## Kubernetes と DevOps との統合

Helm チャートや Terraform による Infrastructure as Code を使うと、コンテナ環境で再現性がありスケールしやすいインストールを実現できます。

以下は Helm の設定例です。

```yaml
opensearch:
  cluster:
    name: enterprise-search-cluster
  security:
    enabled: true
  plugins:
    - opensearch-knn
```

## 今後の予定

[OpenSearch のロードマップ](https://github.com/orgs/opensearch-project/projects/206/views/20)では、パーソナライズされた対話型検索のための AI 機能、画像や音声を含むマルチモーダル検索の強化、ユーザーとの長いやり取りにわたってコンテキストを保持するセッションメモリモジュールの統合が挙げられています。これらの機能強化により、複雑なビジネス要件に合わせて、ユーザーごとにパーソナライズされたリアルタイムの検索体験を提供できるようになります。

## まとめ

[OpenSearch Vector Engine](https://opensearch.org/platform/vector-engine/) を使えば、組織は従来のキーワード検索の限界を超え、膨大で多様なデータを対象に、スケーラブルで AI を活用したハイブリッドなセマンティック検索を提供できます。ナレッジマネジメントから AI を活用した RAG アプリケーションまで、組織は精度、ユーザー体験、運用効率の向上というメリットを得られます。いま OpenSearch のベクトル技術を導入すれば、次世代のエンタープライズ検索の最前線に立つことができます。
