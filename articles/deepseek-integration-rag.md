---
title: "[翻訳] ゼロから始める RAG: OpenSearch ベクトルデータベースと DeepSeek の統合クイックガイド"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "deepseek", "rag", "vectorsearch", "python"]
publication_name: "opensearch"
published: true
published_at: 2025-01-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/deepseek-integration-rag/

OpenSearch は [DeepSeek と統合](https://opensearch.org/blog/OpenSearch-Now-Supports-DeepSeek-Chat-Models/)され、高性能かつコスト効率の高い AI 機能を利用できるようになりました。本記事では、OpenSearch と DeepSeek モデルを使って検索拡張生成 (RAG) システムをわずか 5 分で構築する手順を紹介します。この組み合わせを使うと、正確な情報検索を備えた AI アプリケーションを効率よく構築できます。

## OpenSearch と DeepSeek による RAG

以下の図に、DeepSeek モデルを使った OpenSearch の RAG ワークフローを示します。

![OpenSearch における RAG ワークフロー](/images/deepseek-integration-rag/a93f90a803be.png)

RAG は以下の手順で構築します。

## 前提条件

- Python 3.8 以降
- Docker (OpenSearch の実行に使用)
- RAG システムの基本的な理解

## ステップ 1: OpenSearch をセットアップする

まず、Docker で OpenSearch を起動します。

```bash
sudo docker run -d --name opensearch \
    -p 9200:9200 -p 9600:9600 \
    -e "discovery.type=single-node" \
    -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=StrongPassword123!" \
    -e "plugins.security.disabled=true" \
    opensearchproject/opensearch-knn:latest
```

## ステップ 2: 必要なパッケージをインストールする

必要なパッケージをインストールするには、次のコマンドを実行します。

```bash
pip install opensearch-py transformers torch sentence-transformers
```

これらのパッケージが RAG システムの土台になります。

- `opensearch-py`: OpenSearch の公式 Python クライアント
- `transformers`: Transformer モデルを扱うための Hugging Face のライブラリ
- `torch`: 深層学習の演算に使う PyTorch ライブラリ
- `sentence-transformers`: 埋め込みの作成に使用

## ステップ 3: OpenSearch クライアントを初期化してインデックスを作成する

ここでは OpenSearch への安全な接続を作成し、インデックスを初期化します。Basic 認証と SSL を使いますが、簡単にするために証明書の検証は無効にしています。本番環境では、SSL 証明書を適切に設定し、強固な認証を使う必要があります。

```python
from opensearchpy import OpenSearch, RequestsHttpConnection

# Step 1: OpenSearch Client Initialization with Error Handling

def get_opensearch_client():
    try:
        client = OpenSearch(
            hosts=[{"host": "localhost", "port": 9200}],
            http_compress=True,
            http_auth=("admin", "StrongPassword123!"),
            use_ssl=True,
            verify_certs=False,
            ssl_assert_hostname=False,
            ssl_show_warn=False,
            connection_class=RequestsHttpConnection
        )
        logger.info("✅ Connected to OpenSearch")
        return client
    except Exception as e:
        logger.error(f" Failed to connect to OpenSearch: {e}")
        exit(1)

client = get_opensearch_client()

# Step 2: Determine Embedding Model Dimension

embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embedding_dim = embedding_model.get_sentence_embedding_dimension()

# Step 3: Create OpenSearch Index with k-NN Enabled
index_name = "documents"

index_body = {
    "settings": {
        "index": {
            "knn": True,  # Enable k-NN search
            "number_of_shards": 1,
            "number_of_replicas": 1
        }
    },
    "mappings": {
        "properties": {
            "text": {"type": "text"},
            "embedding": {
                "type": "knn_vector",
                "dimension": embedding_dim,
                "method": {
                    "name": "hnsw",
                    "engine": "faiss",
                    "space_type": "innerproduct"
                }
            }
        }
    }
}

# Delete and recreate index if exists

if client.indices.exists(index=index_name):
    client.indices.delete(index=index_name)
client.indices.create(index=index_name, body=index_body)
```

## ステップ 4: DeepSeek モデルをセットアップする

このステップでは、以下の 2 つの主要なコンポーネントを初期化します。

- ドキュメントの埋め込みを作成する SentenceTransformer モデル。
- 応答を生成する DeepSeek モデル。MiniLM-L6-v2 モデルは、埋め込みの処理性能と精度のバランスが取れています。

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from sentence_transformers import SentenceTransformer
tokenizer = AutoTokenizer.from_pretrained("deepseek-ai/deepseek-coder-6.7b-base")
model = AutoModelForCausalLM.from_pretrained("deepseek-ai/deepseek-coder-6.7b-base")
```

## ステップ 5: RAG パイプラインを作成する

RAG パイプラインは、以下の 2 つの主要な関数で構成されます。

- `index_document`: テキストを埋め込みに変換し、OpenSearch に保存します。
- `query_documents`: k-NN による類似度検索を実行し、関連するドキュメントを探します。この例では k-NN 検索で類似度の高い上位 3 件のドキュメントを返しますが、この件数は必要に応じて調整できます。

```python
# Step 5: Normalize Embeddings for Inner Product

def normalize_vector(vector):
    return vector / np.linalg.norm(vector)

# Step 6: Function to Index Documents
def index_document(text, doc_id=None, metadata=None):
    embedding = embedding_model.encode(text)
    embedding = normalize_vector(embedding).tolist()  # Normalize for IP space

    doc = {
        "text": text,
        "embedding": embedding,
        "metadata": metadata or {}
    }

    try:
        client.index(index=index_name, id=doc_id, body=doc)
        logger.info(f"📄 Indexed document: {text}")
    except Exception as e:
        logger.error(f" Failed to index document {text}: {e}")

# Step 7: Function to Query Documents using k-NN
def query_documents(question, k=3):
    question_embedding = embedding_model.encode(question)
    question_embedding = normalize_vector(question_embedding).tolist()

    search_query = {
        "size": k,
        "query": {
            "knn": {
                "embedding": {
                    "vector": question_embedding,
                    "k": k
                }
            }
        }
    }

    try:
        response = client.search(index=index_name, body=search_query)
        return response["hits"]["hits"]
    except Exception as e:
        logger.error(f" Query failed: {e}")
        return []
```

## 使用例

この例では、以下の一連のワークフローを実行します。

- サンプルドキュメントをインデックスする
- システムに質問を投げる
- 関連するコンテキストを取得する
- DeepSeek で応答を生成する

```python
# Step 8: Generate AI Response using DeepSeek

def generate_response(question):
    results = query_documents(question)

    if not results:
        return " No relevant documents found."

    context = " ".join([hit["_source"]["text"] for hit in results])
    prompt = f"Context: {context}\nQuestion: {question}\nAnswer:"

    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=200)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)
# Step 9: Index Multiple Documents

documents = [ ("OpenSearch is a powerful search engine.", "1"),
("DeepSeek is an advanced language model.", "2"),
("Elasticsearch is a distributed search and analytics engine.", "3"),
("Vector databases are optimized for handling vector-based queries.", "4"),
("Machine learning models use embeddings to represent data efficiently.", "5"),
("Large language models like GPT-4 can generate human-like text.", "6"),
("FAISS is a library for fast nearest neighbor search.", "7"),
("HNSW is a graph-based approach for approximate nearest neighbors.", "8"),
("Cosine similarity measures the angular distance between vectors.", "9"),
("Inner product is commonly used for ranking similarity in embeddings.", "10")
]

for text, doc_id in documents:
     index_document(text, doc_id=doc_id)
queries = [
    "What is OpenSearch?",
    "How does FAISS work?",
    "Explain cosine similarity.",
    "What is a vector database?",
    "Tell me about large language models."
]

for query in queries:
    response = generate_response(query)
    logger.info(f"\n📝 **Question:** {query}")
    logger.info(f"📢 **Answer:** {response}")
```

## 試してみる

以下は、ここまでの手順をすべて含み、1 回の実行で完結するスクリプトです。このスクリプトを `deepseek_rag.py` という名前で保存します。

```python:deepseek_rag.py
import time
import logging
import numpy as np
from opensearchpy import OpenSearch, RequestsHttpConnection
from transformers import AutoTokenizer, AutoModelForCausalLM
from sentence_transformers import SentenceTransformer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Step 1: OpenSearch Client Initialization
def get_opensearch_client():
    try:
        client = OpenSearch(
            hosts=[{"host": "localhost", "port": 9200}],
            http_compress=True,
            http_auth=("admin", "StrongPassword123!"),
            use_ssl=True,
            verify_certs=False,
            ssl_assert_hostname=False,
            ssl_show_warn=False,
            connection_class=RequestsHttpConnection
        )
        logger.info("✅ Connected to OpenSearch")
        return client
    except Exception as e:
        logger.error(f" Failed to connect to OpenSearch: {e}")
        exit(1)

client = get_opensearch_client()

# Step 2: Determine Embedding Model Dimension
embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embedding_dim = embedding_model.get_sentence_embedding_dimension()
logger.info(f"✅ Embedding Dimension: {embedding_dim}")

# Step 3: Create OpenSearch Index with k-NN Enabled
index_name = "documents"

index_body = {
    "settings": {
        "index": {
            "knn": True,
            "number_of_shards": 1,
            "number_of_replicas": 1
        }
    },
    "mappings": {
        "properties": {
            "text": {"type": "text"},
            "embedding": {
                "type": "knn_vector",
                "dimension": embedding_dim,
                "method": {
                    "name": "hnsw",
                    "engine": "faiss",
                    "space_type": "ip"
                }
            }
        }
    }
}

if client.indices.exists(index=index_name):
    client.indices.delete(index=index_name)
client.indices.create(index=index_name, body=index_body)
logger.info(f"✅ Created index: {index_name} with k-NN enabled and dimension {embedding_dim}")

# Step 4: Load DeepSeek Model
logger.info("🔄 Loading DeepSeek model...")
tokenizer = AutoTokenizer.from_pretrained("deepseek-ai/deepseek-coder-6.7b-base")
model = AutoModelForCausalLM.from_pretrained("deepseek-ai/deepseek-coder-6.7b-base")
logger.info("✅ DeepSeek model loaded!")

# Step 5: Normalize Embeddings
def normalize_vector(vector):
    return vector / np.linalg.norm(vector)

# Step 6: Function to Index Documents
def index_document(text, doc_id=None, metadata=None):
    embedding = embedding_model.encode(text)
    embedding = normalize_vector(embedding).tolist()

    doc = {
        "text": text,
        "embedding": embedding,
        "metadata": metadata or {}
    }

    try:
        client.index(index=index_name, id=doc_id, body=doc)
        logger.info(f"📄 Indexed document: {text}")
    except Exception as e:
        logger.error(f" Failed to index document {text}: {e}")

# Step 7: Function to Query Documents
def query_documents(question, k=3):
    question_embedding = embedding_model.encode(question)
    question_embedding = normalize_vector(question_embedding).tolist()

    search_query = {
        "size": k,
        "query": {
            "knn": {
                "embedding": {
                    "vector": question_embedding,
                    "k": k
                }
            }
        }
    }

    try:
        response = client.search(index=index_name, body=search_query)
        return response["hits"]["hits"]
    except Exception as e:
        logger.error(f" Query failed: {e}")
        return []

# Step 8: Generate AI Response using DeepSeek
def generate_response(question):
    results = query_documents(question)

    if not results:
        return " No relevant documents found."

    context = " ".join([hit["_source"]["text"] for hit in results])
    prompt = f"Context: {context}\nQuestion: {question}\nAnswer:"

    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=200)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# Step 9: Index Multiple Documents
documents = [
    ("OpenSearch is a powerful search engine.", "1"),
    ("DeepSeek is an advanced language model.", "2"),
    ("OpenSearch is a distributed search and analytics engine.", "3"),
    ("Vector databases are optimized for handling vector-based queries.", "4"),
    ("Machine learning models use embeddings to represent data efficiently.", "5"),
    ("Large language models like GPT-4 can generate human-like text.", "6"),
    ("FAISS is a library for fast nearest neighbor search.", "7"),
    ("HNSW is a graph-based approach for approximate nearest neighbors.", "8"),
    ("Cosine similarity measures the angular distance between vectors.", "9"),
    ("Inner product is commonly used for ranking similarity in embeddings.", "10")
]

for text, doc_id in documents:
    index_document(text, doc_id=doc_id)

logger.info("✅ All documents indexed!")

# Step 10: Run Multiple Queries
time.sleep(2)  # Small delay for indexing

queries = [
    "What is OpenSearch?",
    "How does FAISS work?",
    "Explain cosine similarity.",
    "What is a vector database?",
    "Tell me about large language models."
]

for query in queries:
    response = generate_response(query)
    logger.info(f"\n📝 **Question:** {query}")
    logger.info(f"📢 **Answer:** {response}")
```

スクリプトを実行する前に、OpenSearch を起動します。

```bash
sudo docker run -d --name opensearch \
    -p 9200:9200 -p 9600:9600 \
    -e "discovery.type=single-node" \
    -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=StrongPassword123!" \
    -e "plugins.security.disabled=true" \
    opensearchproject/opensearch-knn:latest
```

次に、`deepseek_rag.py` スクリプトを実行します。

```bash
python deepseek_rag.py
```

## DeepSeek との会話の応答

以下は、この RAG システムを使って DeepSeek と会話したときの質問と回答です。

```text
Q:- What is a vector database?
A:- A vector database is a database that stores and indexes data in a
vector format.

Q:- What is OpenSearch?
A:- OpenSearch is a powerful search engine.

Q:- What is FAISS?
A:- FAISS is a library for fast nearest neighbor search.

Q:- How does FAISS work?
A:- FAISS is a library for fast nearest neighbor search.
It is used to find the nearest neighbors of a given vector in a large dataset.
The library uses a tree-based data structure to efficiently
search for the nearest neighbors.

Q:- Explain HNSW
A:- HNSW is a graph-based approach for approximate nearest neighbors.
It is used for ranking similarity in embeddings.

Q:- Explain the difference between cosine similarity and inner product.
A:-Cosine similarity measures the angle between two vectors,
while inner product is the dot product of two vectors.
```

## まとめ

このシンプルな RAG 実装は、OpenSearch のベクトル検索機能と DeepSeek の高度な言語理解を組み合わせたものです。基本的な構成ではありますが、より複雑なアプリケーションを構築するための土台として使えます。

この実装の主な利点は以下のとおりです。

- OpenSearch による高速で効率的なベクトル検索
- DeepSeek による高品質な言語理解
- 大規模なデータセットにも対応できるスケーラブルなアーキテクチャ
- 拡張やカスタマイズのしやすさ

この実装は、より高度な RAG システムを開発するための出発点になります。本番環境では、適切なエラー処理やコネクションプーリングを組み込み、必要に応じてより洗練された検索戦略を実装することが重要です。
