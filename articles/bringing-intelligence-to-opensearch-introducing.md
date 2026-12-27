---
title: "[翻訳] OpenSearch agent server の紹介: 専門エージェントを連携させるマルチエージェント基盤"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ai", "agent", "llm", "mcp"]
publication_name: "opensearch"
published: true
published_at: 2026-06-10
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/bringing-intelligence-to-opensearch-introducing-the-opensearch-agent-server/

実際の OpenSearch 環境には、さまざまなユーザーがいます。ログを検索する開発者もいれば、メトリクスを分析するアナリスト、検索を改善するエンジニア、知見を得たいビジネスユーザーもいます。これらの異なる作業を 1 つの汎用アシスタントでまかなおうとすると、どの分野でも踏み込んだ支援ができません。作業ごとに適した専門のアシスタントを割り当てられたらどうでしょうか。

OpenSearch 3.6 で実験的機能としてリリースされた **OpenSearch agent server** は、OpenSearch の中で連携して動く専門の AI エージェントを構築するためのマルチエージェントオーケストレーション基盤です。agent server は、それぞれ固有の専門分野とツールを持つエージェントを作るための基盤を提供し、エージェント同士はインテリジェントなルーティング層を介して連携します。

幅広い質問にはデフォルトエージェントが汎用アシスタントとして答え、検索の関連性チューニングのような特定の分野は専門エージェントが担当します。最初に提供される専門エージェントは Automated Relevance Tuning (ART) エージェントです。詳細は [Introducing OpenSearch Relevance Agent](https://opensearch.org/blog/introducing-opensearch-relevance-agent-ai-powered-search-tuning/) を参照してください。

本記事では、agent server のアーキテクチャと主な機能、そして独自のエージェントを作り始める方法を説明します。

## TL;DR

OpenSearch agent server は、質問を専門の AI エージェントに振り分けるマルチエージェントオーケストレーション基盤です (OpenSearch 3.6 では実験的機能)。

- タスクを最も適した専門エージェントに振り分ける
- MCP サーバー、オーケストレーション、AG-UI ストリーミングの上に構築されている
- 最初の専門エージェントは Automated Relevance Tuning (ART) エージェント
- Amazon Bedrock の LLM 連携と OBO トークンによるセキュリティを備える
- インストール: `pip install opensearch-agent-server`

## アーキテクチャと基本概念

agent server は、以下の図に示す 3 つの基盤コンポーネントで構成されています。スタンドアロンの Model Context Protocol (MCP) サーバー、マルチエージェントのオーケストレーション層、リアルタイムストリーミング用の Agent-User Interface (AG-UI) プロトコルの 3 つです。

![](/images/bringing-intelligence-to-opensearch-introducing/32ea17ba1b13.jpg)

### OpenSearch MCP サーバー

土台となる層は、スタンドアロンの [OpenSearch MCP サーバー](https://github.com/opensearch-project/opensearch-mcp-server-py)です。このサーバーは OpenSearch クラスタに接続し、検索、集計、インデックス管理の操作を、すべてのエージェントから使える再利用可能なツールとして公開します。

### マルチエージェントオーケストレーション

オーケストレーション層は、受け取ったリクエストをコンテキストと意図に基づいて適切なエージェントに振り分けます。各エージェントは起動時に自身の機能を登録し、ルーターはリクエストを最も適した専門エージェントに割り当てます。どの専門エージェントにも該当しないリクエストは、デフォルトエージェントが一般的な OpenSearch の質問として処理します。このようにコンテキストに応じて振り分けることで、ユーザーは常に、その質問に最も適したエージェントから回答を受け取れます。

### AG-UI プロトコル

[AG-UI プロトコル](https://github.com/ag-ui-protocol/ag-ui)は、OpenSearch Dashboards とエージェントの間でリアルタイムのストリーミング応答をやり取りします。これにより、ユーザーは応答全体の完成を待たずに結果を順次受け取れるので、待ち時間の少ない対話ができます。

すべてのエージェントが同じ MCP サーバーを共有するため、新しいエージェントを作るたびに OpenSearch の操作を実装し直す必要はありません。

## agent server の機能

agent server には、本番環境での利用に向けた以下の機能が組み込まれています。

### 柔軟な LLM 連携

agent server は Amazon Bedrock を通じた大規模言語モデル (LLM) との連携に対応しており、高性能な基盤モデルをエージェントの推論に使えます。今後、ほかのモデルプロバイダーにも対応する予定です。

### on-behalf-of トークンの受け渡しによるセキュリティ

セキュリティは、OpenSearch Dashboards から on-behalf-of (OBO) トークンを受け渡す仕組みで確保します。この機能を有効にすると、agent server は認証済みユーザーの ID を OBO トークンで受け取ります。その結果、OpenSearch に対するすべての操作はサービスアカウントの権限ではなく、そのユーザーの権限で実行されます。リクエストが複数のコンポーネントを経由しても、アクセス制御は正しく保たれます。

### 本番環境に耐える障害対策

この基盤には、LLM や OpenSearch とのやり取りを安定させるための指数バックオフ付きリトライ処理が組み込まれています。さらに、構造化されたオブザーバビリティ用のログを出力するので、本番環境でエージェントの動作を追跡し、問題を診断できます。

### MCP

MCP は、エージェントと OpenSearch の間の標準化されたインターフェースです。MCP はクラスタの操作を組み合わせ可能なツールとして公開し、エージェントは低レベルの処理を実装し直すことなく、これらのツールを組み合わせて使えます。新しいエージェントは、明確に定義された安全な抽象化層を通じて、OpenSearch の機能をすぐにすべて利用できます。

## はじめに

agent server を使い始めるには、以下の手順で行います。

### 前提条件

サーバーを実行する前に、以下のツールをインストールし、Amazon Bedrock の認証情報を設定します。

- Java 21 以上
- Node.js 20.x
- Python 3.12 以上
- [`uv`](https://astral.sh/uv)
- LLM 推論用の Amazon Bedrock 認証情報
- OpenSearch 3.6 以上 (MCP サーバーの接続先クラスタ)
- OpenSearch Dashboards 3.6 以上 (チャット UI と AG-UI 連携に必要)

環境変数のテンプレートをコピーし、Bedrock の設定を追加します。

```bash
cp .env.example .env
```

`.env` ファイルに以下を追加します。

```bash:.env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
BEDROCK_INFERENCE_PROFILE_ARN=arn:aws:bedrock:...
```

`.env.example` のそれ以外のデフォルト値は、ローカル開発向けに設定済みです。

### クイックスタートの実行

クイックスタートスクリプトを使うと、1 つのコマンドで開発環境一式を構築できます。このスクリプトは、ストリーミング用プラグインを入れた OpenSearch、OpenSearch Dashboards、MCP サーバー、agent server をセットアップし、サンプルデータを投入します。

```bash
./scripts/quickstart.sh
```

### PyPI からのインストール

すでに OpenSearch クラスタが稼働していて、クイックスタートによる環境一式の構築が不要な場合は、PyPI から agent server を直接インストールして実行できます。

```bash
pip install opensearch-agent-server
```

環境変数を設定します。

```bash
export OPENSEARCH_URL=https://localhost:9200
export OPENSEARCH_USERNAME=admin
export OPENSEARCH_PASSWORD=admin
export AG_UI_AUTH_ENABLED=false
```

agent server と MCP サーバーを 1 つのプロセスでまとめて起動します。

```bash
opensearch-agent-server --with-mcp
```

このコマンドは、OpenSearch MCP サーバー (ポート 3001) と agent server (ポート 8001) の両方を起動します。両方のサーバーを停止するには `Ctrl/Cmd+C` を押します。両方のサービスが動いていることは、以下のコマンドで確認できます。

```bash
curl http://localhost:8001/health    # {"status": "ok"}
curl http://localhost:8001/agents    # list registered agents
```

MCP サーバーのポートや設定の変更など、ほかのオプションについては [OpenSearch agent server の README](https://github.com/opensearch-project/opensearch-agent-server#pypi-installation) を参照してください。

### OpenSearch Dashboards の設定

OpenSearch Dashboards でチャットアシスタントを使えるようにするには、`OpenSearch-Dashboards/config/opensearch_dashboards.yml` に以下を追加します。

```yaml:opensearch_dashboards.yml
# Enable new UI header (required for chat button to appear)
uiSettings:
  overrides:
    "home:useNewHomePage": true
# Send page context (app ID, filters, queries) to the agent
contextProvider:
  enabled: true
# Connect Dashboards to the Agent Server
chat:
  enabled: true
  agUiUrl: "http://localhost:8001/runs"
```

認証付きの MCP ツール呼び出しのための OBO トークン転送や、その他の任意設定を含む完全な例は [opensearch_dashboards.example.yml](https://github.com/opensearch-project/opensearch-agent-server/blob/main/opensearch_dashboards.example.yml) を参照してください。

設定を反映するために、OpenSearch Dashboards を起動 (または再起動) します。

```bash
./bin/opensearch-dashboards
```

Dashboards が起動すると、画面右上のヘッダーにチャットアイコンが表示されます。

### 最初の対話

スクリプトの実行が完了したら、OpenSearch Dashboards ([http://localhost:5601](http://localhost:5601/)) にアクセスし、右上のチャット画面を開きます。そのうえで、エージェントを試してみましょう。

1. **デフォルトエージェントを試す**: 「How is my cluster health?」(クラスタの状態はどうですか) のような質問をします。デフォルトエージェントは MCP サーバーを使ってクラスタに問い合わせ、結果をリアルタイムにストリーミングで返します。
2. **ART エージェントを試す**: **Search Relevance** のページに移動すると、同じチャット画面からの質問が自動的に ART エージェントに振り分けられます。「What are my most popular queries?」(よく使われているクエリは何ですか) と聞いてみてください。この質問に答えるために、検索の関連性向けの別のツールが使われることがわかります。

## 今後の予定

現在、まったく新しい種類のエージェントやユースケースを可能にする、以下の機能強化に取り組んでいます。

- **Agentic memory**: エージェントが会話をまたいでコンテキストを保持し、過去のやり取りから学習できるようにします。
- **マルチモーダル対応**: テキストに加えて、画像やドキュメントなどのリッチなデータを扱うエージェントを作れるようにします。

## 参加するには

OpenSearch agent server はオープンソースのプロジェクトで、コミュニティからのコントリビューションを歓迎しています。[OpenSearch agent server のリポジトリ](https://github.com/opensearch-project/opensearch-agent-server)でコードを読んだり、オープンな issue からコントリビュートできる分野を探したり、新しいエージェントや基盤の改善のアイデアを共有したりできます。自分のユースケース向けにカスタムエージェントを作る場合も、オーケストレーション層を改善する場合も、新しい機能を追加する場合も、あなたのコントリビューションが OpenSearch におけるインテリジェントな対話の今後を形作ります。

## 参考資料

詳細は以下の資料を参照してください。

- [OpenSearch agent server の GitHub リポジトリ](https://github.com/opensearch-project/opensearch-agent-server)
- [OpenSearch MCP Server](https://github.com/opensearch-project/opensearch-mcp-server-py)
- [OpenSearch MCP Server のドキュメント](https://docs.opensearch.org/latest/ai-agent-integrations/mcp-server/index/)
