---
title: "[翻訳] エラーログ: NodeNotConnectedException / NoNodeAvailableException"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "network", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-nodenotconnectedexception-nonodeavailableexception-the-unreachable-cluster/

**エラーログ:** これらのエラーは通常、OpenSearch と通信しようとする**クライアントアプリケーション**のログに出力されます。クライアントアプリケーションには、Logstash、クライアントライブラリを使った独自のアプリケーション、接続できなかった場合の cURL などがあります。

```
 [ERROR] [org.opensearch.client.transport.TransportClientNodesService] [your-app] NoNodeAvailableException[None of the configured nodes are available: [{#transport#-1}{your-ip-or-hostname}{your-ip-or-hostname:9300}]]
```

または次のように出力されます。

```
 [ERROR] [org.opensearch.client.RestClient] [your-app] Request failed: Connection refused
```

## なぜ発生するのか

`NodeNotConnectedException` や `NoNodeAvailableException` (古いクライアントや特定のライブラリでよく見られます) は、クライアントアプリケーションが、接続先として設定されたどの OpenSearch ノードとも接続を確立できないことを意味します。クラスタ内のノードが cluster manager を見つけられない状況とは別の問題です。このエラーは、外部のクライアントがクラスタのどこにも到達できないときに発生します。

主な原因は次のとおりです。

1. **OpenSearch クラスタが停止している:** 最も単純な原因です。クライアントの接続先となる OpenSearch ノードがすべて実際に停止しています。
2. **クライアントの設定の誤り:** クライアントアプリケーションの設定 (例: `opensearch.hosts, opensearch.port`) で、OpenSearch クラスタの IP アドレス、ホスト名、ポートが誤っています。
3. **クライアントからクラスタへのネットワーク接続:** ファイアウォール、セキュリティグループ、ネットワーク ACL が、正しいポート (通常は HTTP/REST API なら 9200、Transport API なら 9300) でのクライアントから OpenSearch クラスタへのアクセスを遮断しています。
4. **DNS の名前解決の失敗:** クライアントにホスト名を設定している場合、クライアントがそのホスト名を IP アドレスに解決できないと接続に失敗します。
5. **ネットワークの飽和や過負荷:** 「connection refused」エラーの原因としてはまれですが、ネットワークの極端な輻輳や OpenSearch ノードの過負荷によって、最初の接続を確立できないことがあります。
6. **TLS/SSL の問題:** OpenSearch で HTTPS/TLS を有効にしているのにクライアントが平文の HTTP で接続しようとしている場合や、クライアントがクラスタの SSL 証明書を信頼していない場合は、接続が拒否されたり失敗したりします。

## ベストプラクティス

1. **クラスタの状態を確認する:** まず、OpenSearch クラスタが稼働していて正常な状態であることを確認します。OpenSearch ノードのいずれかから直接 `curl -XGET https://<host>:9200/_cluster/health` を実行するか (HTTPS かどうかとポートは環境に合わせて変更します)、クラウドプロバイダーのモニタリングを確認します。
2. **クライアントの設定を確認する:** クライアントアプリケーションに設定した IP アドレス、ホスト名、ポートを再確認します。OpenSearch クラスタの `network.host` と `http.port/transport.port` の設定と一致している必要があります。
3. **ネットワーク接続を確認する (クライアント側):**
    - クライアントアプリケーションが動いているマシンから `ping [opensearch_node_ip]` を実行し、基本的な到達性を確認します。
    - `telnet <opensearch_node_ip> 9200` (Transport クライアントの場合は 9300) を実行し、OpenSearch のポートに接続できるかを確認します。すぐに「Connection refused」と表示される場合は、ファイアウォールが遮断しているか、OpenSearch のプロセスがそのポートで listen していません。
    - クライアントと OpenSearch サーバーの両方で、ファイアウォールのルールとセキュリティグループを確認します。
4. **OpenSearch のログを確認する:** OpenSearch ノードのログに、ノードが正常に起動していないことや、クライアントの IP アドレスからの接続を拒否していることを示すメッセージがないかを確認します。
5. **SSL/TLS の設定を確認する:** HTTPS を使っている場合は、クライアントが SSL/TLS を使うように設定されていること、そして OpenSearch クラスタが提示する証明書をクライアントが信頼していることを確認します。

## ほかにできること

アプリケーションが OpenSearch クラスタに接続できない場合は、ネットワークの問題でデータの流れを止めたままにせず、OpenSearch コミュニティに相談してください。[OpenSearch Slack チャンネル](http://opensearch.slack.com) で、活発な OpenSearch コミュニティから助言やサポートを得られます。
