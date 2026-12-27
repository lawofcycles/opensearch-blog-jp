---
title: "[翻訳] エラーログ: SSLHandshakeException (安全でない接続)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "tls", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-sslhandshakeexception-the-insecure-connection/

**エラーログ:** このエラーは、クライアントアプリケーション (Logstash、Filebeat、独自に開発したコードなど) がクラスタの HTTPS エンドポイントに接続しようとしたときに、そのクライアント側のログに出力されます。

```
javax.net.ssl.SSLHandshakeException: 
  PKIX path building failed: 
  sun.security.provider.certpath.SunCertPathBuilderException: 
  unable to find valid certification path to requested target
```

もっと短い形で出力されることもあります。

```
javax.net.ssl.SSLHandshakeException: Received fatal alert: certificate_unknown
```

cURL を使っている場合は次のように出力されます。

```
curl: (60) SSL certificate problem: self signed certificate
More details here: https://curl.haxx.se/libcurl/c/libcurl-errors.html
```

## なぜ発生するのか

このエラーは、**クライアント** (アプリケーションや cURL など) が **OpenSearch ノード**との間で安全な TLS (SSL) 接続を確立できないことを意味します。クライアントがサーバーの証明書を信頼できず、接続に失敗しています。

圧倒的に多い原因は、OpenSearch クラスタが**自己署名証明書** (`install_demo_configuration.sh` スクリプトや社内ツールで生成した証明書など) を使っているのに、その証明書の「発行者」を信頼するようにクライアントが設定されていないことです。

ほかには次のような原因があります。

1. **証明書の不一致:** 証明書の「Common Name」(CN) または「Subject Alternative Name」(SAN) が、クライアントの接続先のホスト名や IP アドレスと一致していません。
2. **証明書の期限切れ:** サーバーの証明書の有効期限が切れています。
3. **クライアント側のキーストア:** クライアントはトラストストア (Java キーストアなど) を使うように設定されていますが、そのトラストストアに、サーバー証明書の検証に必要なルート CA 証明書が入っていません。
4. **プロトコルの不一致:** クライアントとサーバーの間で TLS のバージョンが折り合いません (例: クライアントは TLSv1.1 で接続しようとしているが、サーバーは TLSv1.3 を要求している)。

## ベストプラクティス

1. **デモ / テスト環境の場合 (安全ではない方法):** cURL や Python スクリプトなどのツールでは、SSL の検証を無効にすれば手早く解決できます。ただし安全ではありません。
    - **cURL:** `-k` または `--insecure` フラグを付けます。
    - **クライアント:** ほとんどのクライアント (Python の `requests` ライブラリなど) には `verify=False` のようなオプションがあります。本番環境ではこの方法を使わないでください。
2. **本番環境の場合 (安全な方法):** 正しい対処は、クラスタの証明書をクライアントが信頼するように設定することです。
    - **ルート CA を探す:** ノード証明書の署名に使ったルート認証局 (CA) のファイル (例: `root-ca.pem`) を探します。
    - **クライアントを設定する:** cURL では `curl --cacert /path/to/root-ca.pem https://...` のように指定します。
    - **Java / Logstash:** `root-ca.pem` をクライアントの Java トラストストア (または新しく作成したトラストストア) にインポートし、クライアントの設定で `truststore_path` と `truststore_password` を指定します。
    - **その他のクライアント:** クライアントの「ca_certs」またはそれに相当する設定に `root-ca.pem` ファイルを指定します。
3. **証明書の SAN を確認する:** 証明書を生成するときは、クライアントがノードへの接続に使うホスト名と IP アドレスを**すべて**「Subject Alternative Name」(SAN) のリストに含めます。

## ほかにできること

TLS の設定は難しいことで知られています。ハンドシェイクの失敗が解決しない場合は、OpenSearch コミュニティフォーラムに証明書の詳細 (秘密鍵は含めないでください) とクライアントの設定を投稿して相談するとよいでしょう。安全なクラスタの構築について支援が必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
