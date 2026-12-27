---
title: "[翻訳] Python アプリケーションに OpenSearch を組み込む: 入門チュートリアル"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "python", "docker", "flask", "search"]
publication_name: "opensearch"
published: true
published_at: 2025-12-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/power-up-your-python-apps-with-opensearch-a-complete-tutorial/

OpenSearch は、性能、スケーラビリティ、柔軟性を重視して設計されたオープンソースの検索・分析スイートです。ログ分析、アプリケーション監視、リアルタイムのデータマイニング、ビジネスインテリジェンスなどの用途で広く使われています。Python の Web アプリケーションに OpenSearch を組み込めば、OpenSearch の分散アーキテクチャと高度なクエリ機能を使って、検索インデックスと分析の機能をアプリケーションに持たせることができます。

## OpenSearch の基本概念

OpenSearch を使いこなすには、まず以下の基本概念を押さえておく必要があります。

- **クラスタ**: データの保存、インデックス作成、検索を協調して行うノード (サーバー) の集まりです。クラスタ構成にすることでスケールアウトと冗長化ができ、信頼性が上がり、負荷も分散できます。
- **ノード**: クラスタを構成する 1 台のサーバーで、データの保存、インデックス作成、検索を担います。ノードには役割を持たせることができます。たとえばクラスタマネージャーノードは cluster state を管理し、データノードはデータの保存と検索を担当し、コーディネーティングノードはリクエストのルーティングを担当します。
- **インデックス**: 似た性質を持つドキュメントをまとめたもので、データベースのテーブルに相当します。ログ、メトリクス、商品カタログなど、データセットごとにインデックスを分けて管理できます。
- **ドキュメント**: データの基本単位で、通常は JSON 形式です。ログの 1 エントリ、ユーザープロファイル、商品説明などが 1 つのドキュメントになります。
- **マッピング**: インデックスのスキーマを定義します。データ型や構造に加えて、ドキュメントの各フィールドをどう解析して保存するかを決めます。
- **シャード**: データを分散させるために、各インデックスはシャードに分割されます。シャードにはプライマリ (元のデータ) とレプリカ (冗長コピー) があります。この仕組みにより、OpenSearch は大規模なデータセットを効率よく扱えます。
- **クエリ**: OpenSearch のクエリ DSL (ドメイン固有言語) で条件を指定してデータを取得するリクエストです。全文検索、キーワード検索、範囲検索のほか、より高度なクエリも書けます。
- **転置インデックス**: 各単語 (term) を、その単語が出現するドキュメントに対応付けるデータ構造です。これにより高速で正確な検索ができます。
- **OpenSearch Dashboards**: OpenSearch と連携する可視化ツールです。データの探索、監視、分析をリアルタイムで行えます。

## Docker を使ってローカルで OpenSearch を起動する

Docker を使えば、ローカル開発や検証、デモ用の OpenSearch を手軽に立ち上げられます。

### ステップ 1: Docker をインストールする

お使いの OS に合わせて Docker Desktop をダウンロードしてインストールします。

### ステップ 2: Docker Compose の設定を用意する

`docker-compose.yml` ファイルを作成します。

```yaml:docker-compose.yml
version: '3'
services:
  opensearch-node1:
    image: opensearchproject/opensearch:latest
    container_name: opensearch-node1
    environment:
      - cluster.name=opensearch-cluster
      - node.name=opensearch-node1
      - discovery.type=single-node
      - bootstrap.memory_lock=true
      - "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m"
      - plugins.security.disabled=true
    ulimits:
      memlock:
        soft: -1
        hard: -1
    volumes:
      - opensearch-data:/usr/share/opensearch/data
    ports:
      - 9200:9200
      - 9600:9600

  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:latest
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    environment:
      - OPENSEARCH_HOSTS=http://opensearch-node1:9200
    depends_on:
      - opensearch-node1

volumes:
  opensearch-data:
```

### ステップ 3: クラスタを起動する

OpenSearch と OpenSearch Dashboards を起動します。

```bash
docker-compose up -d
```

OpenSearch には [http://localhost:9200](http://localhost:9200/)、Dashboards には [http://localhost:5601](http://localhost:5601/) でアクセスできます。

## Python の Web アプリケーションに OpenSearch を組み込む

### ステップ 1: OpenSearch Python クライアントをインストールする

公式の OpenSearch Python クライアントをインストールします (詳しくは [OpenSearch Python クライアントのドキュメント](https://opensearch-project.github.io/opensearch-py/index.html) を参照してください)。

```bash
pip install opensearch-py
```

### ステップ 2: OpenSearch に接続する

```python
from opensearchpy import OpenSearch

client = OpenSearch(
    hosts=[{'host': 'localhost', 'port': 9200}],
    http_auth=('admin', 'admin'),  # If basic auth is enabled
    use_ssl=False,
    verify_certs=False,
    ssl_show_warn=False,
)

print(client.info())
```

## 基本操作の Python コード例

ここからは、基本的な操作を行う Python のコード例を紹介します。

### インデックスを作成する

```python
index_name = 'movies'
index_body = {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {
        "properties": {
            "title": {"type": "text"},
            "director": {"type": "keyword"},
            "year": {"type": "date"}
        }
    }
}
client.indices.create(index=index_name, body=index_body, ignore=400)
```

### ドキュメントを追加する

```python
document = {
    "title": "Inception",
    "director": "Christopher Nolan",
    "year": "2010-07-16"
}
client.index(index=index_name, body=document, id=1, refresh=True)
```

### ドキュメントを検索する

```python
query = {
    "query": {
        "match": {"director": "Nolan"}
    }
}
response = client.search(index=index_name, body=query)
print(response['hits']['hits'])
```

### ドキュメントを削除する

```python
client.delete(index=index_name, id=1)
```

### インデックスを削除する

```python
client.indices.delete(index=index_name, ignore=[400, 404])
```

### 例: Flask と組み合わせる

```python
from flask import Flask, request, jsonify
from opensearchpy import OpenSearch

app = Flask(__name__)
client = OpenSearch(hosts=[{'host': 'localhost', 'port': 9200}])

@app.route('/search', methods=['GET'])
def search():
    keyword = request.args.get('q', '')
    query = {
        "query": {
            "multi_match": {
                "query": keyword,
                "fields": ["title", "director"]
            }
        }
    }
    results = client.search(index='movies', body=query)
    hits = results.get('hits', {}).get('hits', [])
    return jsonify([hit['_source'] for hit in hits])

if __name__ == '__main__':
    app.run(debug=True)
```

## まとめ

OpenSearch は機能の豊富なオープンソースの検索・分析エンジンです。高性能な分散アーキテクチャと柔軟な検索機能によって、Web アプリケーションの可能性を広げられます。スケーラブルで信頼性の高いシステムを設計するには、クラスタ、ノード、インデックス、ドキュメント、シャード、クエリといった基本概念の理解が欠かせません。Docker でローカル環境を簡単に用意でき、Python からも手軽に連携できるので、開発者は高度な検索・分析基盤をすばやく構築できます。
