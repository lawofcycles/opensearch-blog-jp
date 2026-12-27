---
title: "[翻訳] Fluent Bit と OpenSearch で作るシンプルな NGINX ダッシュボード"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "fluentbit", "nginx", "observability"]
publication_name: "opensearch"
published: true
published_at: 2023-03-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/nginx-dashboards-with-fluent-bit/

Fluent Bit は、Cloud Native Computing Foundation (CNCF) の Fluentd プロジェクト傘下にある卒業済み (graduated) のサブプロジェクトです。Fluent Bit は Kafka、Syslog、Loki、そしてもちろん OpenSearch など、よく使われる数百のツールと連携できます。

現在でもログを OpenSearch に送ること自体はできますが、ログの形式やスキーマが決まっていないため、ダッシュボードやアラートを共有するのに手間がかかります。本記事では、Fluent Bit、新しいシンプルなスキーマ、OpenSearch を NGINX と組み合わせ、ダッシュボードとアラートを共有しやすくする新しいワークフローを紹介します。

## Simple Schema for Observability

OpenSearch 2.6 では、共通で統一されたオブザーバビリティ用のスキーマとして Simple Schema for Observability が導入されました。

Observability は、PPL/SQL/DQL を使って OpenSearch に保存されたデータを探索・クエリし、データに基づくイベントを可視化するためのプラグインとアプリケーションの集まりです。このスキーマがあることで、Observability のツールはデータを取り込み、自動的に抽出・集計してカスタムダッシュボードを作成できます。その結果、システム全体を俯瞰して把握しやすくなります。

Simple Schema for Observability は、Amazon Elastic Container Service ([Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_cwe_events.html)) のログの構成方法と、メタデータを含む [OpenTelemetry](https://opentelemetry.io/docs/) の情報をもとに設計されています。

## Simple Schema for Observability と Fluent Bit をつなぐ

Fluent Bit が生ログを取り込むと、ログは JSON のバイナリ表現である MessagePack に自動で変換されます。この自動変換により、転送途中のメッセージをパースしたり変更したりする処理が簡単になります。

また、Fluent Bit には NGINX、Apache の Web ログ、Kubernetes など、よく使われるアプリケーション向けのパーサーが最初から用意されています。これらのパーサーはログファイルに構造を与えますが、他のログスキーマやフォーマットほど詳細な構造は持っていません。

Fluent Bit では、Lua というプログラミング言語で書いたフィルターを使って、より高度な変換も行えます。

[Lua フィルター](https://docs.fluentbit.io/manual/pipeline/filters/lua)を使うと、データの変更、追加、API を介したエンリッチメント、計算、さらにはマスキングまで、データの変換方法を非常に柔軟に決められます。Fluent Bit と新しい Simple Schema for Observability をつなぐために、私たちは Lua スクリプトを用意しました。このスクリプトを設定ファイルに貼り付けると、NGINX から取り込んだログに対して実行されます。

以下は、仮想マシン (VM) またはスタンドアロン環境向けの `fluent-bit.conf` ファイルの例です。

```ini:fluent-bit.conf
[INPUT]
    name tail
    read_from_head true
    exit_on_eof true
    path /tmp/data.log
    parser nginx

[Filter]
    Name    lua
    Match   *
    code    function cb_filter(a,b,c)local d={}local e=os.date("!%Y-%m-%dT%H:%M:%S.000Z")d["observerTime"]=e;d["body"]=c.remote.." "..c.host.." "..c.user.." ["..os.date("%d/%b/%Y:%H:%M:%S %z").."] \""..c.method.." "..c.path.." HTTP/1.1\" "..c.code.." "..c.size.." \""..c.referer.."\" \""..c.agent.."\""d["trace_id"]="102981ABCD2901"d["span_id"]="abcdef1010"d["attributes"]={}d["attributes"]["data_stream"]={}d["attributes"]["data_stream"]["dataset"]="nginx.access"d["attributes"]["data_stream"]["namespace"]="production"d["attributes"]["data_stream"]["type"]="logs"d["event"]={}d["event"]["category"]={"web"}d["event"]["name"]="access"d["event"]["domain"]="nginx.access"d["event"]["kind"]="event"d["event"]["result"]="success"d["event"]["type"]={"access"}d["http"]={}d["http"]["request"]={}d["http"]["request"]["method"]=c.method;d["http"]["response"]={}d["http"]["response"]["bytes"]=tonumber(c.size)d["http"]["response"]["status_code"]=c.code;d["http"]["flavor"]="1.1"d["http"]["url"]=c.path;d["communication"]={}d["communication"]["source"]={}d["communication"]["source"]["address"]="127.0.0.1"d["communication"]["source"]["ip"]=c.remote;return 1,b,d end
    call    cb_filter

[OUTPUT]
    format json
    name stdout
    match *
```

## OpenSearch にダッシュボードをインポートする

Fluent Bit と組み合わせた NGINX ダッシュボードの使用例は、以下のリソースを参照してください。

- 事前に読み込んだデータの例は、[こちらの README ファイル](https://github.com/opensearch-project/observability/blob/e18cf354fd7720a6d5df6a6de5d53e51a9d43127/integrations/nginx/samples/preloaded/README.md)の内容を参照してください。
- NGINX > Fluent Bit > OpenSearch の流れで実際にデータを送るワークフローの例は、[こちらの README ファイル](https://github.com/opensearch-project/observability/blob/9267012051fabfc2a971493bddde60448bc48ecf/integrations/nginx/test/README.md)の内容を参照してください。
- OpenSearch [Playground](https://observability.playground.opensearch.org/app/dashboards#/view/96847220-5261-44d0-89b4-65f3a659f13a) のデモでは、NGINX > Fluent Bit > OpenSearch の経路で事前に読み込んだ Simple Schema 形式のログデータストリームを使っています。

## まとめと今後の予定

本記事では、OpenSearch の新しい Simple Schema for Observability の概要を説明し、[Fluent Bit](https://fluentbit.io/) を使ってこのスキーマを利用する方法を紹介しました。また、[WorldTechIT](https://wtit.com/) が提供した NGINX ダッシュボードを修正してインポートし、エージェントからダッシュボードまでの一連の流れを示しました。さらに詳しく知りたい方や、実際に動作を試したい方は、[Docker Compose ファイル](https://github.com/opensearch-project/observability/blob/e18cf354fd7720a6d5df6a6de5d53e51a9d43127/integrations/nginx/test/README.md)をダウンロードし、[GitHub Discussions](https://github.com/fluent/fluent-bit/discussions) でフィードバックをお寄せください。
