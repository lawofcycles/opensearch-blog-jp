---
title: "[翻訳] OpenSearch Dashboards で複数の認証方式を併用可能に"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dashboards", "security", "saml", "oidc"]
publication_name: "opensearch"
published: true
published_at: 2022-11-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/multiple-authentication/

OpenSearch Dashboards で、複数の認証方式を同時に使えるようになりました。今回の Dashboards セキュリティプラグインの機能強化により、Dashboards のログインの操作がまとまり、使いやすくなります。ログイン画面には基本認証 (ユーザー名とパスワード) と、OpenID Connect (OIDC) や SAML による複数のシングルサインオン (SSO) プロバイダーが並び、ユーザーは好きな方法を選んでログインできます。

## メリット

これまで Dashboards のログインで使える認証方式は 1 つだけでした。ユーザーは基本認証 (ユーザー名とパスワード) か、外部の SAML/OIDC ID プロバイダー (IdP) 1 つによる SSO のどちらかを使う必要がありました。**OpenSearch 2.4.0** からは、Dashboards のセキュリティ管理者が複数の認証方式を有効にできます。この機能を有効にすると、主に以下のメリットがあります。

- 基本認証 (ユーザー名とパスワード) と SSO の両方でログインできる
- どの認証方式を使っても、ログインとログアウトの操作が共通になる
- Dashboards のセキュリティ管理者が、ログイン画面に表示する選択肢を自由に設定できる
- 複数の IdP で ID 基盤を冗長化し、高可用性を確保できる
- 外部 IdP に関する問題の切り分けがしやすくなる

## ユースケース

これまで Dashboards のユーザー ID の管理をサードパーティのエンタープライズ向け IdP に任せていた場合、管理者、セキュリティ担当、特権アカウントには OpenSearch を内部 IdP として使い、一般の Dashboards ユーザーアカウントの認証情報は外部のエンタープライズ向け IdP 1 つで管理する、といった構成が取れるようになりました。冗長化が必要な大企業であれば、エンタープライズ向けの OIDC IdP と SAML IdP のように、複数のエンタープライズ向け IdP を有効にすることもできます。

さらに、用途に応じて複数の外部 IdP を追加することもできます。たとえば、管理者とセキュリティ担当のアカウントの認証情報は内部 IdP としての OpenSearch で管理し、特権アカウントとアナリストのアカウントはエンタープライズ向け IdP で、特定のデータだけを閲覧できる読み取り専用アカウントはソーシャル系の IdP で管理する、という使い分けが可能です。

この機能で実現できそうなユースケースが他にもあれば、ぜひ教えてください。フィードバックは [OpenSearch Forum](https://forum.opensearch.org/t/feedback-multiple-authentication-options-for-opensearch-dashboards/11508) にお寄せください。

## 使い方

OpenSearch Dashboards の管理者は、opensearch_dashboards.yml を編集することで、認証方式を 1 つだけ有効にするか複数有効にするかを必要に応じて切り替えられます。統合されたログイン画面の表示内容もこのファイルで設定します。複数認証の設定に必要な項目については、[**Multiple Authentication Options**](https://opensearch.org/docs/latest/security-plugin/configuration/multi-auth/) を参照してください。設定を済ませると、ログイン画面は自動的に更新されます。以下は、基本認証と SSO の両方を有効にしたときのログイン画面の例です。

![](/images/multiple-authentication/d403b3900107.png)

## 仕組み

Dashboards は起動時に `opensearch-dashboards.yml` からセキュリティ設定を読み込みます。このとき Dashboards クライアントは、複数認証の機能フラグと認証タイプの設定を評価し、単一認証モードと複数認証モードのどちらが有効かを判定します。

- **単一認証モード**と判定した場合、Dashboards は **opensearch_security.auth.type** 設定で定義された認証タイプに対応する認証ハンドラーを 1 つだけクライアントに登録します。Dashboards ユーザーがログインすると、すべてのリクエストはその認証タイプ専用の IdP に送られ、本人確認と認証が行われます。
- **複数認証モード**と判定した場合、Dashboards は **opensearch_security.auth.type** 設定で定義された複数の認証タイプそれぞれに必要な認証ハンドラーを評価し、それらをまとめた複合認証ハンドラーを作成します。Dashboards はこの複合認証ハンドラーをクライアントに登録します。複合認証ハンドラーは、ログインリクエストに含まれる認証タイプに応じて、認証リクエストを対応する IdP のエンドポイントに振り分けます。

以下の図に、OpenSearch Dashboards の複数認証機能の概要を示します。

![](/images/multiple-authentication/74983cfbbb36.png)

## はじめに

この機能の設定方法と詳細については、OpenSearch の[ドキュメント](https://opensearch.org/docs/latest/security-plugin/configuration/multi-auth/)を参照してください。フィードバックは [OpenSearch Forum](https://forum.opensearch.org/t/feedback-multiple-authentication-options-for-opensearch-dashboards/11508) にお寄せください。この機能へのコントリビュートに興味がある方は、OpenSearch Dashboards の[リポジトリ](https://github.com/opensearch-project/security-dashboards-plugin)で詳細を確認してください。
