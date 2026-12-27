---
title: "[翻訳] セルフマネージドの Dashboards を Amazon OpenSearch Service に接続するガイド"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "aws", "docker", "saml"]
publication_name: "opensearch"
published: true
published_at: 2024-05-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/a-comprehensive-guide-to-setup-and-connect-self-managed-dashboards-with-amazon-opensearch-domain/

## リリースのお知らせ 🚀

本記事の内容に進む前にお知らせです。Amazon OpenSearch Service は、本記事と同じ目的のために設計された次世代の OpenSearch UI である [Centralized OpenSearch Dashboards](https://aws.amazon.com/blogs/big-data/amazon-opensearch-service-launches-the-next-generation-opensearch-ui) をリリースしました。

---

[OpenSearch](https://opensearch.org/) は、検索、分析、セキュリティモニタリング、オブザーバビリティのアプリケーション向けの、スケーラブルで柔軟かつ拡張性の高いオープンソースのソフトウェアスイートで、Apache 2.0 ライセンスで提供されています。[OpenSearch Dashboards](https://opensearch.org/docs/latest/dashboards/) は、大量のデータを分析、可視化できる柔軟なデータ可視化・探索プラットフォームです。オープンソースのソフトウェアで、インタラクティブなダッシュボード、チャート、グラフを作成できる使いやすいインターフェイスを備えており、ユーザーはデータから有用な知見を得られます。

[Amazon OpenSearch Service](https://aws.amazon.com/opensearch-service/) の Blue/Green デプロイでは、本番環境を複製してドメイン更新用のスタンバイ環境を作ります。更新が完了すると、ユーザーのアクセス先は新しい環境に切り替わります。Blue 環境は現在の本番構成、Green 環境はスタンバイ構成を指します。アップグレード処理が完了すると、OpenSearch Service は環境を切り替え、Green 環境を新しい本番環境に昇格させます。このときデータは失われません。ただし現在のコードの構成上、Blue/Green デプロイの初期段階では Dashboards へのアクセスが中断します。その間 Dashboards はダウンタイムとなり、ユーザーはデータの可視化や探索ができなくなります。

Blue/Green デプロイ中もダッシュボードや可視化に継続してアクセスするための回避策として、セルフマネージドの Dashboards インスタンスを構築し、マネージドサービスのドメインに接続する方法があります。セルフマネージドの Dashboards インスタンスを使えば、Blue/Green デプロイの間もダッシュボードや可視化にアクセスし続けられるため、ダウンタイムを最小限に抑え、業務への影響を軽減できます。

このソリューションは現在、次の 3 種類の認証方式に対応しています。

- 認証なし
- HTTP 基本認証
- SAML 認証

**重要:** セルフマネージドの OpenSearch Dashboards は最新バージョンを選んでください。バージョンは [Docker イメージのリポジトリ](https://hub.docker.com/r/opensearchproject/opensearch-dashboards/tags)で確認できます。また、`opensearch_dashboards.yml` ファイルに `opensearch.ignoreVersionMismatch: true` を追加してください。この設定でバージョンチェックが無効になり、Dashboards はマネージドサービスのドメインのバージョンにかかわらず接続できるようになるため、Blue/Green デプロイ中の互換性の問題を防げます。なお、OpenSearch Dashboards がこのバージョンチェック無効化の機能に対応しているのはバージョン 2.14.0 以降です。

## Amazon EC2 上の Docker コンテナでセルフマネージドの Dashboards を構築する: 認証なし

### 前提条件

認証方式を何も有効にしておらず、次のドメインアクセスポリシーを設定した AWS マネージドの OpenSearch ドメインが必要です。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "*"
      },
      "Action": "es:*",
      "Resource": "arn:aws:es:ap-south-1:765423874566:domain/no-security/*"
    }
  ]
}
```

**注意:** マネージドの OpenSearch Service ドメインに接続するには、セルフマネージドの Dashboards から Security プラグインをアンインストールする必要があります。アンインストールしないと、Dashboards の Security プラグインはセキュリティが有効なドメインを前提として動作するため、接続に失敗します。

### Security プラグインを削除してセルフマネージドの Dashboards インスタンスを起動する

- `opensearch_dashboards.yml` から Security プラグインの設定をすべて削除します。または、次のサンプルファイルを Dockerfile と同じフォルダに配置します。

```yaml:opensearch_dashboards.yml
server.name: opensearch-dashboards
server.host: "0.0.0.0"
opensearch.hosts: http://localhost:9200
```

- 次のような Dockerfile を新しく作成します。

```dockerfile:Dockerfile
FROM opensearchproject/opensearch-dashboards:2.5.0
RUN /usr/share/opensearch-dashboards/bin/opensearch-dashboards-plugin remove securityDashboards
COPY --chown=opensearch-dashboards:opensearch-dashboards opensearch_dashboards.yml /usr/share/opensearch-dashboards/config/
```

- **`docker build --tag=opensearch-dashboards-no-security .`** コマンドを実行して、Security プラグインを削除した Docker イメージを新しくビルドします。
- **`docker images`** コマンドを実行して、新しいイメージが作成されたことを確認します。
- 次のサンプルの **`docker-compose.yml`** ファイルで、Dashboards のイメージ名を **`opensearchproject/opensearch-dashboards:2.5.0`** から **`opensearch-dashboards-no-security`** に変更し、ユーザー名とパスワードのフィールドを削除します。

```yaml:docker-compose.yml
version: '3'
services:
  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:2.5.0
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    expose:
      - "5601"
    environment:
      OPENSEARCH_HOSTS: '["https://success-2-ce6hkjt5gh.ap-south-1.es.amazonaws.com"]'
      OPENSEARCH_USERNAME: 'xxx'
      OPENSEARCH_PASSWORD: 'xxxx'
    networks:
      - opensearch-net
networks:
  opensearch-net:
```

- 新しくできた **`docker-compose-no-security.yml`** ファイルは次のようになります。**`docker-compose up`** コマンドを実行して、新しいイメージでコンテナを起動します。起動後は、Amazon Elastic Compute Cloud (Amazon EC2) のエンドポイントのポート **`5601`** に接続すると、セルフマネージドの Dashboards インスタンスにアクセスできます。保存済みオブジェクトはすべて、そのまま表示して操作できます。

```yaml:docker-compose-no-security.yml
version: '3'
services:
  opensearch-dashboards:
    image: opensearch-dashboards-no-security
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    expose:
      - "5601"
    environment:
      OPENSEARCH_HOSTS: '["https://success-2-ce6hkjt5gh.ap-south-1.es.amazonaws.com"]'
    networks:
      - opensearch-net
networks:
  opensearch-net:
```

## Amazon ECS と EC2 上の Docker コンテナでセルフマネージドの Dashboards インスタンスを構築する: HTTP 基本認証

### 前提条件

AWS マネージドの OpenSearch ドメインで、HTTP 基本認証を使うきめ細かなアクセスコントロール (FGAC) を有効にし、内部ユーザーデータベースにプライマリユーザーを作成しておく必要があります。詳しくは[こちらのチュートリアル](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/fgac-http-auth.html)を参照してください。

### Amazon ECS でセルフマネージドの Dashboards インスタンスを起動する

- Dashboards の Docker イメージを使って、AWS Fargate 上の Amazon Elastic Container Service (Amazon ECS) でタスクを作成します。
- タスクを作成する際、**`container definition`** の **`port mapping`** にコンテナポート **`5601`** と **`9200`** を追加します。
- **`environment variables`** に、[こちらのドキュメント](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/dashboards.html#dashboards-local)に記載されている必須のキーと値を追加して、マネージドサービスのドメインに接続できるようにします。**注:** 次に示す Amazon ECS タスク定義のサンプル **`task.json`** ファイルに、タスク作成時に設定が必要な環境変数を示します。

```json:task.json
{
...
            "portMappings": [
                {
                    "name": "dash-5601-tcp",
                    "containerPort": 5601,
                    "hostPort": 5601,
                    "protocol": "tcp",
                    "appProtocol": "http"
                },
                {
                    "name": "dash-9200-tcp",
                    "containerPort": 9200,
                    "hostPort": 9200,
                    "protocol": "tcp",
                    "appProtocol": "http"
                }
            ],
            "essential": true,
            "environment": [
                {
                    "name": "OPENSEARCH_USERNAME",
                    "value": "xxx"
                },
                {
                    "name": "OPENSEARCH_HOSTS",
                    "value": "https://success-2-ce6hkjt5gh.ap-south-1.es.amazonaws.com"
                },
                {
                    "name": "OPENSEARCH_PASSWORD",
                    "value": "xxxx"
                }
            ],
...
}
```

- 作成したタスクを使って、OpenSearch Service ドメインが稼働しているのと同じ Virtual Private Cloud (VPC) とサブネットにサービスを作成します。
- AWS Fargate 上の Amazon ECS で実行中のタスクのパブリックエンドポイントに接続すると、セルフマネージドの Dashboards インスタンスにアクセスできます。保存済みオブジェクトはすべて、FGAC の設定に従って表示、操作できます。

### EC2 上のコンテナでセルフマネージドの Dashboards インスタンスを起動する

- マネージドの OpenSearch Service ドメインと同じ VPC とサブネットに EC2 インスタンスをデプロイします。
- インスタンスに Docker/Kubernetes と、その依存関係をセットアップします。
- 次の **`docker-compose.yml`** ファイルを使って、セルフマネージドの Dashboards コンテナを起動します。コンテナが起動すると、保存済みオブジェクトにすべてアクセスして操作できます。

```yaml:docker-compose.yml
version: '3'
services:
  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:2.5.0
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    expose:
      - "5601"
    environment:
      OPENSEARCH_HOSTS: '["https://success-2-ce6hkjt5gh.ap-south-1.es.amazonaws.com"]'
      OPENSEARCH_USERNAME: 'xxx'
      OPENSEARCH_PASSWORD: 'xxxx'
    networks:
      - opensearch-net
networks:
  opensearch-net:
```

- TLS を有効にするには、[こちら](https://opensearch.org/docs/latest/install-and-configure/install-dashboards/tls/)に記載されている属性を環境変数として追加します。

**ヒント:** セルフマネージドの Dashboards インスタンスを **`Amazon Elastic Container Service (Amazon ECS) on AWS Fargate`** にデプロイすると、パブリック IP アドレスが割り当てられます。これはセルフマネージドで構築する大きな利点の 1 つです。リバースプロキシを用意しなくても、セルフマネージドの Dashboards インスタンスにインターネット経由でアクセスできます。OpenSearch ドメインは VPC 内に置いたまま、セルフマネージドの Dashboards インスタンスだけを公開できるので、追加のインフラコンポーネントを構成する手間がかかりません。セットアップが簡単になり、セキュリティを損なうことも追加のネットワーク設定をすることもなく、インターネット上のどこからでも Dashboards インスタンスにアクセスできます。

## EC2 上のコンテナでセルフマネージドの Dashboards インスタンスを構築する: SAML 認証

### 前提条件

SAML 認証を有効にした AWS マネージドの OpenSearch ドメインが必要です。詳しくは [SAML authentication for OpenSearch Dashboards](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/saml.html) を参照してください。

### EC2 上のコンテナでセルフマネージドの Dashboards インスタンスを起動する

- マネージドの OpenSearch Service ドメインが稼働しているのと同じ VPC 内に EC2 インスタンスを作成し、セルフマネージドの Dashboards インスタンスを構成して、そのエンドポイントを控えておきます。
- `IDP` 側で、セルフマネージドの Dashboards のエンドポイントを指定した新しいアプリケーションを作成します。これにより、新しい ID プロバイダー (IdP) のメタデータが生成されます。
- 新しく作成したアプリケーションの IdP メタデータをコピーし、AWS マネジメントコンソールでマネージドサービスのドメインの **Security Configuration** タブを開き、**`Configure identity provider (IdP)`** セクションにある IdP メタデータのテキストボックスに貼り付けます。IdP メタデータ XML のサンプルを次に示します。

```xml
<?xml version="1.0" encoding="UTF-8"?><md:EntityDescriptor entityID="http://www.okta.com/exk5o8mj6eLo2an697" xmlns:md="urn:oasis:names:tc:SAML:2.0:metadata"><md:IDPSSODescriptor WantAuthnRequestsSigned="false" protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol"><md:KeyDescriptor use="signing"><ds:KeyInfo xmlns:ds="http://www.w3.org/2000/09/xmldsig#"><ds:X509Data><ds:X509Certificate>MIIDqjCCApKgAwIBAgIGAYhxRsHXMA0GCSqGSIb3DQEBCwUAMIGVMQswCQYDVQQGEwJVUzETMBEG
A1UECAwKQ2FsaWZvcm5pYTEWMBQGA1UEBwwNU2FuIEZyYW5jaXNjbzENMAsGA1UECgwET2t0YTEU
MBIGA1UECwwLU1NPUHJvdmlkZXIxFjAUBgNVBAMMDXRyaWFsLTg4MDM5MzMxHDAaBgkqhkiG9w0B
CQEWDWluZm9Ab2t0YS5jb20wHhcNMjMwNTMxMTAwNjIyWhcNMzMwNTMxMTAwNzIyWjCBlTELMAkG
A1UEBhMCVVMxEzARBgNVBAgMCkNhbGlmb3JuaWExFjAUBgNVBAcMDVNhbiBGcmFuY2lzY28xDTAL
MRwwGgYJKoZIhvcNAQkBFg1pbmZvQG9rdGEuY29tMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIB
CgKCAQEA5rt3ZEdTWryMFfGh2CV2am6iO7MFlNj6DsDwWmcpmUtDpR6SxVXT71gYWiphXUzVuYmk
N3r1LzzLC5NaQuTFY7Dps2HlcR9MFbf8ne2v7wXyZG1fora+v8Iv+nUvQ6xzG/ITOciyF1bsIDaH
Ja4n2+qg7Yp462izzAHD9D+e7GYpq84wrtCN4f/MueSFAFBMMg4P8nklDDbaeObOYTAfT9gZhvY0
o5WxDfwfq8zds9dYV0YGTzUVQruLF9VpPIS/6QCOmVmbw6IP8nIIQZjwHBwCHCK3/ArLcYPIL28S
qA0i/ueP3VQWZcljAL3WRW0hUrupOW+sK5nIdF0Ac1OZYQIDAQABMA0GCSqGSIb3DQEBCwUAA4IB
AQBOJM5K86/mJx0zlM1dYmP/PbyUpA+QDSi7aNaYJ06tGomIWHyA8wyw0+dMy7S2ZzSm/buXUv/w
Bgn+nueNrZY5+cOLLW8DSayGG0lZanTgtiCqA7JuKgzwxXmpsld1d7JgQ+EshCNLvF8c3iR47/+R
/rTp7aZ/jn3c+BBynqTQX/2aYWVizQyAPeZjWPZbTjy1kunUTdv6rhLEP+HizH8HN7tCPf1l4HZS
OzAwZlwvGWNaT3kaLtjdLmFjlDV5PUMiQdBf6DKihH8fdQjty/vbswxqfMGj0aSppxzXn0XG1kwH
IK5Y04uMGfRjcE+cPA/vPCKPxh/sgB0n6GaJCIDI</ds:X509Certificate></ds:X509Data></ds:KeyInfo></md:KeyDescriptor><md:NameIDFormat>urn:oasis:names:tc:SAML:1.1:nameid-format:unspecified</md:NameIDFormat><md:NameIDFormat>urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress</md:NameIDFormat><md:SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST" Location="https://trial-8803933.okta.com/app/trial-8803933_2325vpc_1/exk5o8zomj6eLo2an697/sso/saml"/><md:SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect" Location="https://trial-8803933.okta.com/app/trial-8803933_2325vpc_1/exk5o8zomj6eLo2an697/sso/saml"/></md:IDPSSODescriptor></md:EntityDescriptor>
```

- セキュリティ設定ファイル内の Dashboards の URL を、セルフマネージドの Dashboards のエンドポイントに置き換えます。この変更により、ユーザーは IdP で認証された後、マネージドの Dashboards インスタンスではなくセルフマネージドの Dashboards インスタンスにリダイレクトされます。

**重要:** ユーザーはセキュリティ設定ファイルを変更する権限を持っていないため、AWS サポートにサポートケースを起票し、Dashboards の URL をセルフマネージドの Dashboards のエンドポイントに変更するよう依頼する必要があります。AWS サポートが対応を完了したら、**`_opendistro/_security/api/securityconfig`** API を呼び出して新しいエンドポイントを確認し、セキュリティ設定ファイルの **`kibana_url`** が変更されていることを確かめます。

**注意事項:** `kibana_url` を変更した後にセキュリティ設定ファイルを変更すると (基本認証や SAML に関する変更など)、バックエンドのセキュリティ設定の更新が始まります。この更新によって、`kibana_url` はカスタムドメインのエンドポイントに戻ります。マネージドサービスのコントロールプレーンのコンポーネントは、この処理を PATCH security config API で行います。そのため、セキュリティ設定には一切変更を加えないことを強く推奨します。

- EC2 インスタンスに Docker とその依存関係をインストールします。
- 次の **`docker-compose.yml`** ファイルを使って、セルフマネージドの Dashboards インスタンスを起動します。

```yaml:docker-compose.yml
version: '3'
services:
  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:2.9.0
    container_name: opensearch-dashboards
    ports:
      - 5601:5601
    expose:
      - "5601"
    environment:
      OPENSEARCH_HOSTS: '["https://success-2-ce6hkjt5gh.ap-south-1.es.amazonaws.com"]'
      OPENSEARCH_USERNAME: 'xxx'
      OPENSEARCH_PASSWORD: 'xxxx'
    networks:
      - opensearch-net
networks:
  opensearch-net:
```

- コンテナが起動したら、**`docker exec -it <CONTAINER ID> bash`** コマンドでコンテナに入り、**`opensearch_dashboards.yml`** ファイルに SAML 固有の属性を追加します。変更後、**`docker restart <CONTAINER ID>`** でコンテナを再起動します。参考として、次のサンプルの **`opensearch_dashboards.yml`** ファイルを参照してください。詳しくは [OpenSearch Dashboards configuration](https://opensearch.org/docs/latest/security/authentication-backends/saml/#opensearch-dashboards-configuration) を参照してください。

```yaml:opensearch_dashboards.yml
opensearch.hosts: [https://localhost:9200]
opensearch.ssl.verificationMode: none
opensearch.username: kibanaserver
opensearch.password: kibanaserver
opensearch.requestHeadersWhitelist: [authorization, securitytenant]
opensearch_security.multitenancy.enabled: true
opensearch_security.multitenancy.tenants.preferred: [Private, Global]
opensearch_security.readonly_mode.roles: [kibana_read_only]
# Use this setting if you are running opensearch-dashboards without https
opensearch_security.cookie.secure: false
server.host: '0.0.0.0'
opensearch_security.auth.type: "saml"
server.xsrf.whitelist: ["/_opendistro/_security/saml/acs", "/_opendistro/_security/saml/logout"]
```

- コンテナを再起動した後、EC2 のエンドポイントのポート `5601` に接続すると、セルフマネージドの Dashboards インスタンスにアクセスできます。保存済みオブジェクトはすべて、FGAC の設定と SAML 認証に従って表示、操作できます。

**注意:** エンドポイントをセルフマネージドの Dashboards に切り替えた後、マネージドサービスの Dashboards のエンドポイントに戻したい場合は、同じ手順を繰り返す必要があります。つまり、セキュリティ設定ファイルの `kibana_url` をマネージドサービスの Dashboards のエンドポイントに戻します。

**注:** EC2 インスタンス上の Docker で動かす場合、セルフマネージドの Dashboards インスタンスにはインターネット経由でアクセスできません。アクセスできるのは同じ VPC 内からだけです。

## まとめ

アップグレード中にセルフマネージドの Dashboards を使う回避策により、ダウンタイムと業務への影響を最小限に抑えられます。この回避策は複数の認証方式にも対応しています。詳しくは次のセクションのリソースを参照してください。

## 参考資料

- https://docs.aws.amazon.com/opensearch-service/latest/developerguide/saml.html
- https://opensearch.org/docs/latest/security/authentication-backends/saml/
- https://www.youtube.com/watch?v=TgnHBz4i63M
- https://www.youtube.com/watch?v=liJO_jOiIF8
- https://opster.com/guides/opensearch/opensearch-security/how-to-set-up-single-sign-on-using-saml/
- https://opensearch.org/docs/latest/security/configuration/disable/
