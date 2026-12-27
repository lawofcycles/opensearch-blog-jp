---
title: "[翻訳] Python、Go、Node.js 向けの OpenSearch クライアント"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "python", "go", "nodejs", "javascript"]
publication_name: "opensearch"
published: true
published_at: 2021-09-30
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-py-js-go/

先月、[OpenSearch 専用のクライアントをリリースする予定をプロジェクトから発表しました](https://opensearch.org/blog/community/2021/08/community-clients/)。本日、その最初のクライアント群が本番環境で使える状態になりました。[opensearch-py は PyPI から](https://pypi.org/project/opensearch-py/)取得でき、[opensearch-js は npm から](https://www.npmjs.com/package/@opensearch-project/opensearch)インストールできます。[opensearch-go](https://github.com/opensearch-project/opensearch-go) もすぐに使い始められます。

ここでは、各クライアントライブラリの使い始め方を簡単に紹介します。詳しい情報は各リポジトリの README ファイルを参照してください。

## Python

opensearch-py は [pip](https://packaging.python.org/key_projects/#pip) でインストールできます。

```
$ pip install opensearch-py
```

インストール後は、コードに次のように import します。

```python
from opensearchpy import OpenSearch
```

## Node.js

Node.js では、JavaScript クライアントを [npm](https://www.npmjs.com/package/@opensearch-project/opensearch) でインストールします。

```
$ npm i @opensearch-project/opensearch
```

スクリプトからは、モジュールを require して使います。

```javascript
const { Client } = require('@opensearch-project/opensearch')
```

## Golang

opensearch-go は `go get` で依存関係としてインストールできます。

```
$ go get github.com/opensearch-project/opensearch-go@1.0
```

Go の実装は用途ごとにパッケージが分かれています。OpenSearch API は `opensearchapi`、トランスポートと接続は `opensearchtransport`、ヘルパー関数は `opensearchutil` に含まれます。

```go
import (
    ...
    opensearch "github.com/opensearch-project/opensearch-go"
    opensearchapi "github.com/opensearch-project/opensearch-go/opensearchapi"
    opensearchtransport "github.com/opensearch-project/opensearch-go/opensearchtransport"
    opensearchutil "github.com/opensearch-project/opensearch-go/opensearchutil"
    ...
)
```

## これらのクライアントの位置付け

[opensearch-py](https://github.com/opensearch-project/opensearch-py)、[opensearch-js](https://github.com/opensearch-project/opensearch-js)、[opensearch-go](https://github.com/opensearch-project/opensearch-go) は、それぞれ [elasticsearch-py](https://github.com/elastic/elasticsearch-py)、[elasticsearch-js](https://github.com/elastic/elasticsearch-js)、[go-elasticsearch](https://github.com/elastic/go-elasticsearch) から派生したもので、OpenSearch とオープンソース版の Elasticsearch の両方で動作します。どのクライアントも派生元のプロジェクトの構文をほぼそのまま踏襲しているので、既存のコードを移行するときは名前を置き換えるだけで済むはずです。

## 今後の予定

プロジェクトチームは [Java](https://github.com/opensearch-project/opensearch-java) クライアントの開発を公開の場で進めています。.NET、Ruby、Rust、Perl、PHP の各クライアントと、Hadoop および HDFS のコネクタについても、近いうちに公開リポジトリを用意する予定です。また、Python の DSL クエリビルダーライブラリも OpenSearch 対応の対象に挙がっています。

## 参加するには

OpenSearch はコミュニティ主導のプロジェクトであり、皆さんからの意見をいつでも歓迎しています。GitHub で Issue や Pull Request を作成するか、[フォーラムのクライアントカテゴリに投稿](https://discuss.opendistrocommunity.dev/c/clients/60)してください。これらのクライアントが皆さん自身や皆さんの業務にとって重要であれば、メンテナーになることも検討してください。メンテナーになれば、今後の方向性や実装に直接関わることができます。一緒に優れたクライアント群を作っていきましょう。

### 謝辞

opensearch-py、opensearch-js、opensearch-go には以下の方々が貢献してくれました。[rushiagr](https://github.com/rushiagr)、[axeoman](https://github.com/axeoman)、[vchrombie](https://github.com/vchrombie)、[deztructor](https://github.com/deztructor)、[VijayanB](https://github.com/VijayanB)、[peternied](https://github.com/peternied)、[peterzhuamazon](https://github.com/peterzhuamazon)、[ananzh](https://github.com/ananzh)、[boktorbb-amzn](https://github.com/boktorbb)、[hansott](https://github.com/hansott)、[henvic](https://github.com/henvic)。
