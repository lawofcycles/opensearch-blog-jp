---
title: "[翻訳] OpenSearch 2.12.0 のセキュリティ強化: デフォルト admin パスワードの廃止"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security"]
publication_name: "opensearch"
published: true
published_at: 2024-02-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/replacing-default-admin-credentials/

OpenSearch は、データ管理と検索の分野で幅広い機能と柔軟なプラットフォームを世界中のユーザーに提供しています。OpenSearch 2.12.0 では、Security プラグインのデモ設定ツールを使って "admin" ユーザーを初期設定する手順が変わりました。

## デフォルトの admin 認証情報の見直し

OpenSearch 2.11.1 までは、新しいユーザーがすぐにセットアップを始められるように、Security プラグインのデモ設定ファイルにデフォルトの "admin" パスワードが含まれていました。この方法は手軽でしたが、セキュリティ上のリスクも抱えていました。デモツール、ドキュメント、コンソール出力では、デフォルトパスワードのままデモ環境を本番に移行しないよう何度も警告していました。それでも同じ問題は繰り返し起きていました。admin ユーザーはクラスタ全体にアクセスできる権限を持つため、デフォルトパスワードを変更しないまま運用するとクラスタが攻撃を受けやすい状態になります。そこで、admin ユーザーのデフォルトパスワードを廃止することにしました。

## admin ユーザーへの強力なパスワードの必須化

[OpenSearch 2.12.0](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.12.0.md) の主な変更点の 1 つとして、Security プラグインのデモ設定でセットアップする際に、admin ユーザーに強力なカスタムパスワードを設定することが必須になりました。この変更は、最初のセットアップの時点からセキュリティを高めることを目的としています。対象は 2.12.0 以降の admin ユーザーだけです。

## ディストリビューションごとのカスタム admin パスワードの設定

カスタム admin パスワードの設定方法は、ディストリビューションによって少し異なります。

- **Tarball ディストリビューション:**
  - *これまで*: `./opensearch-tar-install` を実行してセットアップしていました。
  - *2.12.0 以降*: `./opensearch-tar-install` を実行する前に、環境変数 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` に強力なパスワードを設定する必要があります。たとえば次のように実行します。

```bash
$ export OPENSEARCH_INITIAL_ADMIN_PASSWORD=yourStrongPassword123!
$ ./opensearch-tar-install
```

- **Docker でのセットアップ:**
  - まず、`docker-compose.yml` ファイルと同じディレクトリに `.env` ファイルを作成します。
  - このファイルに、強力なパスワードを値とする `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 変数を追加します。たとえば次のように実行します。

```bash
$ touch .env
$ echo OPENSEARCH_INITIAL_ADMIN_PASSWORD=yourStrongPassword123! >> .env
$ docker-compose up -d
```

## セットアップが安全に行われたことの確認

クラスタがカスタム admin パスワードで安全に設定されたことを確認するには、admin の認証情報を付けて curl リクエストを実行します。ローカルのクラスタであれば、コマンドは次のとおりです。

```bash
$ curl https://localhost:9200 -ku admin:yourStrongPassword123!
```

正常なレスポンスが返れば、クラスタが稼働しており、admin ユーザーでアクセスできる状態です。

## OpenSearch のセキュリティの向上

OpenSearch 2.12.0 のこのアップデートは、セキュリティ向上に向けた意図的な一歩です。デフォルトの admin パスワードを廃止し、admin ユーザーに強力なカスタムパスワードを設定させることで、安全なセットアップを確保します。

データとシステムをより確実に保護するために、すべてのユーザーにこのアップデートの適用をおすすめします。

## 詳細情報

OpenSearch の Security のデモ設定のセットアップと管理について詳しくは、[こちらのガイド](https://opensearch.org/docs/latest/security/configuration/demo-configuration/)を参照してください。
