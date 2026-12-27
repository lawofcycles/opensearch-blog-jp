---
title: "[翻訳] エラーログ: FATAL Error: Request Timeout (応答しないダッシュボード)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-fatal-error-request-timeout-the-unresponsive-dashboard/

**エラーログ:** このエラーは OpenSearch のログには出力されません。OpenSearch **Dashboards** のログ (多くの場合は標準出力か `opensearch_dashboards.log` ファイル) に出力されます。

```
[error][data][opensearch] 
  Error: Request Timeout after 30000ms
  at /usr/share/opensearch-dashboards/node_modules/opensearch-js/lib/transport.js:...?
```

起動時に、次のような上位レベルのエラーが出ることもあります。

```
[fatal][root] 
  Error: [config validation of [opensearch].requestTimeout]: 
  expected value of type [number] but got [string]
```

## なぜ発生するのか

`Request Timeout after 30000ms` エラーは、OpenSearch Dashboards サーバーが OpenSearch クラスタにリクエスト (マッピングの取得、クエリの実行、クラスタのヘルスチェックなど) を送ったものの、デフォルトのタイムアウトである 30 秒以内に**応答が返ってこなかった**ことを意味します。

Dashboards 自体に問題があることはほとんどありません。このエラーは、OpenSearch **クラスタに到達できない、クラスタが停止している、またはクラスタに極端な負荷がかかっている**ことを示す症状です。

主な原因は次のとおりです。

1. **クラスタが停止している:** `opensearch_dashboards.yml` の `opensearch.hosts` に指定した OpenSearch ノードが起動していません。
2. **ネットワーク / ファイアウォールの問題:** ファイアウォールが、Dashboards サーバーから OpenSearch クラスタのポート 9200 への通信をブロックしています。
3. **SSL の設定ミス:** HTTPS を有効にしたクラスタに Dashboards が HTTP で接続しようとしている (またはその逆)、あるいは Dashboards がクラスタの自己署名証明書を信頼していません。
4. **クラスタに極端な負荷がかかっている:** クラスタが過負荷 (サーキットブレーカーを発動させるクエリや、長時間のガベージコレクションなどが原因) になっていて、Dashboards からの単純なリクエストにすら 30 秒以内に応答できません。

## ベストプラクティス

1. **`opensearch.hosts` を確認する:** `opensearch_dashboards.yml` を開き、`opensearch.hosts` の設定を見直します。URL は正しいか、`http` と `https` のどちらになっているかを確認します。
2. **Dashboards サーバーから接続を確認する:** *OpenSearch Dashboards* が動いているサーバーにログインし、そこから `curl` でクラスタへの接続を試します。Dashboards を介さずに、ネットワーク接続そのものを確認できます。

    ```bash
    # Dashboards サーバー上で実行
    curl -k "https://your-opensearch-node:9200"
    ```

3. この `curl` コマンドが応答しない、または失敗する場合、Dashboards からも接続できません。ネットワーク、ファイアウォール、またはクラスタ停止のいずれかに問題があります。
4. **Dashboards の SSL 設定を確認する:** クラスタが自己署名証明書で HTTPS を使っている場合は、`opensearch_dashboards.yml` で `opensearch.ssl.verificationMode: "none"` (安全ではないのでテスト用) か、より望ましい設定として `opensearch.ssl.certificateAuthorities: ["/path/to/root-ca.pem"]` を**必ず**設定します。
5. **クラスタのヘルスを確認する:** `curl` で接続できる場合は、クラスタのヘルス (`_cluster/health`) を確認します。ステータスが `red` になっていないか、ノードが過負荷になっていないか、長時間の GC が発生していないかを確認します。

## ほかにできること

Dashboards サーバーからの `curl` は成功するのに Dashboards の UI でタイムアウトが続く場合は、もっと複雑な問題が起きている可能性があります。OpenSearch コミュニティに相談してください。その際は `opensearch_dashboards.yml` (パスワードは伏せる) を共有してください。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
