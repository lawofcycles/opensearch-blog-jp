---
title: "[翻訳] パートナー紹介: Eliatra が解説する OpenSearch のセキュリティの基本概念"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "tls", "ldap"]
publication_name: "opensearch"
published: true
published_at: 2021-10-26
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/partner-highlight-eliatra-presents-opensearch-security-concepts/

[Eliatra](https://eliatra.com/) は OpenSearch のサポート、プロフェッショナルサービス、機能のカスタム開発を提供しています。私たちのチームは、Lucene や Elastic 製品といったオープンソースの検索エンジン技術に、その黎明期から携わってきました。エコシステムについての知識も豊富です。そのため、コントリビューターとしてだけでなく、フルサポートやプロフェッショナルサービスの提供者としても、AWS と OpenSearch にとって最適なパートナーだと考えています。

---

Elasticsearch には長年、セキュリティ機能が組み込まれていませんでした。その結果、セキュリティ侵害が何度も起こり、数百万件もの機密データが漏えいしました。OpenSearch では、強固で信頼性の高いセキュリティモデルを最初から利用できます。

本記事では、まず OpenSearch のセキュリティの基本概念をいくつか説明します。続編は [Eliatra のブログ](https://eliatra.com/blog/opensearch-security-part-2-basic-setup/)で公開しており、デモ用の設定と内部ユーザーデータベースを使った OpenSearch のセキュリティの基本的なセットアップを順を追って説明しています。

## OpenSearch のセキュリティの基本概念

OpenSearch のセキュリティモデルは、以下の基本概念で構成されています。

- **TLS 暗号化**により、通信中のデータを誰も盗聴・改ざんできないようにします。
- **ユーザー**は、OpenSearch クラスターに誰がアクセスできるかを定義します。どのユーザーも、クラスターを操作する前にまず*認証*を受ける必要があります。
- **ロール**は*認可*を実現するために使います。認証済みのユーザーは 1 つ以上のロールを持つことができます。ロールは、ユーザーが特定のインデックスに対してどの権限を持つかを定義します。
- **権限**は、ユーザーに何を許可するかを定義します。たとえば、データの READ アクセスは許可し、WRITE や DELETE の操作は許可しない、といった設定ができます。

こうした基本的なセキュリティ制御のほかに、OpenSearch は LDAP 認証などの高度な機能もサポートしています。これについても [Eliatra のブログ](https://eliatra.com/blog/opensearch-security-part-5-ldap-authentication/)に記事があります。

### TLS 暗号化: REST レイヤー

OpenSearch は REST レイヤーで TLS を使い、ユーザーと OpenSearch の間の通信を保護・暗号化します。これは、ブラウザから HTTPS でオンラインバンキングにアクセスするのとほぼ同じです。ブラウザとオンラインバンキングのサーバー間の通信はすべて暗号化されます。さらに、ブラウザはサーバーの TLS 証明書を検証します。TLS 証明書を検証することで、悪意のある Web サイトではなく正しい相手にデータを送っていることを確認できます。

ブラウザや curl などのツールで OpenSearch にリクエストを送るときも同じです。HTTP 通信が暗号化されるので、送信中のデータを誰も盗聴・改ざんできません。

### TLS 暗号化: トランスポートレイヤー

通信に HTTP プロトコルを使う REST レイヤーのほかに、データをやり取りする内部のレイヤーがもう 1 つあります。これが*トランスポートレイヤー*と呼ばれるものです。トランスポートレイヤーは、クラスター内のノード間でやり取りされるすべての通信 (*ノード間通信*) を担います。

OpenSearch は分散システムなので、データのインデックス作成やクエリなど、ほとんどの操作はクラスター内の複数のノードにまたがります。OpenSearch は REST レイヤーと同様にトランスポートレイヤーでも TLS を使い、通信を暗号化・保護するとともに、信頼できるノードだけがクラスターに参加できるようにします。

両方のレイヤーで TLS 暗号化を組み合わせることで、通信中のすべてのデータがエンドツーエンドで暗号化されます。

![](/images/partner-highlight-eliatra-presents-opensearch/c520b4cf4678.png)

## ユーザー、ロール、権限

### リクエストの流れ

OpenSearch はロールベースのセキュリティモデルを採用しており、さまざまな種類の認証・認可バックエンドをサポートしています。リクエストの具体的な処理内容は、Active Directory、LDAP、OIDC、SAML など、どの技術を使うかによって異なります。ただし、リクエストの大まかな流れは常に同じです。

OpenSearch に届くリクエストは、何らかのユーザー認証情報を持っている必要があります。たとえば、HTTP Basic 認証ヘッダーに入れたユーザー名とパスワード、JSON Web Token、Kerberos チケットなどです。OpenSearch はリクエストからこの情報を取り出し、*認証ドメイン*を使って検証します。認証ドメインには、内部ユーザーデータベース、LDAP サーバー、Active Directory などがあります。認証情報が有効であれば、OpenSearch は*認可ドメイン*からそのユーザーの*バックエンドロール*を取得します。バックエンドロールには、LDAP のロール、JWT のクレーム、SAML のアサーション、内部ユーザーデータベースのロールなどを使えます。このステップは省略可能です。ユーザー名とバックエンドロールの一方または両方に基づいて、ユーザーには 1 つ以上のセキュリティロールが割り当てられます。最終的にユーザーに何を許可するかは、このセキュリティロールで決まります。アクセス権限はインデックスごとに個別に設定することも、ワイルドカードや正規表現で複数のインデックスにまとめて適用することもできます。

![](/images/partner-highlight-eliatra-presents-opensearch/7daaa5d9920b.png)

### ユーザー管理

OpenSearch では、ユーザーをいくつかの方法で管理できます。最も簡単なのは、組み込みの*内部ユーザーデータベース*を使う方法でしょう。内部ユーザーデータベースは、ユーザーとハッシュ化したパスワードを、保護された OpenSearch のインデックスに直接保存します。ユーザーの作成、変更、削除は、OpenSearch の [*securityadmin*](https://opensearch.org/docs/security-plugin/configuration/security-admin/) CLI か REST API で直接行えます。

OpenSearch は、ほかにも以下のようなさまざまな認証ドメインをサポートしています。

- LDAP / Active Directory
- Kerberos
- JSON Web Token
- OIDC / SAML
- プロキシ認証
- TLS クライアント証明書

OpenSearch では、認証ドメインを*連結*したり*組み合わせ*たりすることもできます。たとえば、1 つ目の認証ドメインに LDAP、2 つ目の認証ドメインに内部ユーザーデータベースを設定できます。この場合、LDAP でのユーザー認証に失敗すると、OpenSearch は次に内部ユーザーデータベースで認証を試みます。この仕組みは柔軟性が高く、ごく基本的なユースケースから非常に複雑なユースケースまで、ほとんどに対応できます。

認証ドメインと認可ドメインは [config.yml](https://opensearch.org/docs/security-plugin/configuration/configuration/) ファイルで設定します。このファイルを変更したら、忘れずに [securityadmin](https://opensearch.org/docs/security-plugin/configuration/security-admin/) CLI で変更内容をアップロードして反映してください。

### セキュリティロールの定義

セキュリティロールは、そのロールを持つユーザーに何を許可するかを定義します。ロールでは、以下に対するアクセス権限を付与できます。

- クラスターアクション
- インデックス
- Dashboards のテナント

クラスターアクションは、特定のインデックスに紐付かず、クラスターレベルで動作するアクションです。たとえば、ヘルスチェック、クラスターの監視アクション、クラスターの管理アクションなどがあります。msearch や bulk のアクションもクラスターアクションに含まれます。

インデックスレベルの権限は、インデックス単位またはインデックスパターン単位で付与できます。たとえば、logstash で始まるすべてのインデックスに READ 権限を割り当てるには、以下のように設定します。

```yaml
my-role:
  ...
  index_permissions:
  - index_patterns:
    - "logstash-*"
    allowed_actions:
    - "READ"
```

OpenSearch には、READ、WRITE、CRUD など、あらかじめ定義された権限のセットがいくつも用意されています。これらの権限セットは[アクショングループ](https://opensearch.org/docs/security-plugin/access-control/default-action-groups/)と呼ばれ、ほとんどのユースケースはこれで対応できます。

必要であれば、[個々のアクション](https://opensearch.org/docs/security-plugin/access-control/permissions/)を指定することも、独自のアクショングループを定義して複数のロールで再利用することもできます。

セキュリティロールは [roles.yml](https://opensearch.org/docs/security-plugin/configuration/yaml/#rolesyml) ファイルで設定します。このファイルを変更したら、忘れずに [securityadmin](https://opensearch.org/docs/security-plugin/configuration/security-admin/) CLI で反映してください。

### セキュリティロールとユーザーのマッピング

ここまでで、ユーザー管理とロール管理について説明しました。残る問題は、ロールをユーザーにどう割り当てるかです。

内部ユーザーデータベースを使っている場合は、セキュリティロールをユーザーに直接割り当てられます。この場合も、securityadmin CLI か REST API を使います。以下に例を示します。

```yaml
new-user:
  hash: "..."
  opensearch_security_roles:
  - "my-role"
  - "my-other-role"  
```

この例では、ユーザー *myuser* が *my-role* と *my-other-role* の 2 つのロールを持っています。

この方法はシンプルでわかりやすいです。しかし、ユーザー数が増えてきた場合や、LDAP や Active Directory を使っている場合は、OpenSearch のユーザーマッピング機能を使うとよいでしょう。

ユーザーマッピングは、まずユーザーをグループに追加し、そのグループに 1 つ以上のセキュリティロールを割り当てる仕組みだと考えてください。間に 1 段階挟むことになりますが、その分、権限を変更するときの柔軟性が高まります。たとえば、LDAP を使っていて、DevOps 部門の全従業員が以下のグループに所属しているとします。

```
cn=devops,ou=it,dc=example,dc=com
```

このグループ名を使って、グループの全メンバーにセキュリティロールを自動的に割り当てられます。そのためには、*role_mapping.yml* 設定ファイルに以下のようなエントリを追加します。

```yaml
my-devops-security-role:
  - "cn=devops,ou=it,dc=example,dc=com"
```

これで、LDAP グループ *cn=devops,ou=it,dc=example,dc=com* のすべてのメンバーに、セキュリティロール my-devops-security-role が割り当てられます。

## 管理者用 TLS 証明書

最後に取り上げる概念は*管理者用 TLS 証明書 (admin TLS certificate)* です。ほかのセキュリティソリューションと違い、OpenSearch には無制限の権限を持つ root ユーザーという概念がありません。代わりに、OpenSearch はクライアント TLS 証明書を使います。これが管理者用 TLS 証明書と呼ばれるものです。

これは、ルート CA または中間 CA が署名した通常の TLS 証明書です。OpenSearch へのリクエストで管理者用 TLS 証明書が送られると、クラスターに対するすべての権限が付与されます。

クラスターへのフルアクセスを TLS 証明書で付与する方式は、ユーザー名とパスワードの組み合わせを使う方式よりもセキュリティレベルが高くなります。

---

本記事は Eliatra の Anton Rubin が寄稿したもので、[Eliatra のブログ](https://eliatra.com/blog/security-opensearch-concepts/)にも同時に掲載されています。
