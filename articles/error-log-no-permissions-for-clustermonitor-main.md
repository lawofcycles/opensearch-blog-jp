---
title: "[翻訳] エラーログ: no permissions for [cluster:monitor/main] (ダッシュボードの締め出し)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-no-permissions-for-clustermonitor-main-the-dashboards-lockout/

**エラーログ:** ユーザーが OpenSearch Dashboards にログインすると、UI が表示されずに、全画面のエラーまたは次のようなポップアップが表示されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "security_exception",
        "reason": "no permissions for [cluster:monitor/main] and User [name=new_user, roles=[], ...]"
      }
    ],
    "type": "security_exception",
    "reason": "no permissions for [cluster:monitor/main] and User [name=new_user, roles=[], ...]"
  },
  "status": 403
}
```

## なぜ発生するのか

これは **Security プラグイン**の認可エラーで、非常によく見かけます。このユーザー (この例では `new_user`) は*認証* (ログイン) には成功していますが、OpenSearch Dashboards を使うのに**最低限必要な権限**を持っていません。

Dashboards はメインページを読み込むだけでも、OpenSearch に対して複数の API を呼び出します。たとえば `cluster:monitor/main` (クラスタのヘルスや情報の確認) を呼び出すほか、バージョン情報の取得や保存済みオブジェクトの読み込みのための API も呼び出します。

このエラーは、ユーザーにマッピングされたロールが、こうした基本的な権限を*1 つも*付与していないことを表しています。つまり、このユーザーは認証済みではあるものの、権限をまったく持っていません。

## ベストプラクティス

1. **デフォルトのロールを割り当てる:** Dashboards にログインする必要があるユーザーには、基本的なアクセス権を与えるロールを少なくとも 1 つマッピングします。Security プラグインには、この用途にちょうど合う読み取り専用の組み込みロールが用意されています。
2. **組み込みロールを使う:**
    - **`opensearch_dashboards_user`:** *まさに*この用途のために設計されたロールです。Dashboards を使い、保存済みオブジェクトのインデックス `.opensearch_dashboards` を読み取るのに必要な最小限の権限を付与します。
    - **`readall`:** より広い範囲を対象とする読み取り専用のロールです。
3. **ロールマッピングを修正する:**
    - **Dashboards > Security > Role Mappings** を開きます。
    - 対象ユーザーのロールマッピングを探します (例: ユーザーが `ldap_users` という backend role に属しているなら、そのマッピングを編集します)。
    - マッピングされた「Roles」の一覧に `opensearch_dashboards_user` を追加します。
    - (`roles_mapping.yml` を使っている場合は、そのファイルに追加してから `securityadmin.sh` を実行します。)
4. **カスタムロールを作成する (上級者向け):** 独自の「ベース」ロールを作ることもできます。その場合は、`cluster:monitor/main` と `cluster:admin/opensearch/version` の権限、および `.opensearch_dashboards*` インデックスに対する読み書きの権限を必ず含めてください。ただし、組み込みの `opensearch_dashboards_user` ロールを使う方がはるかに簡単です。

## ほかにできること

`backend_roles` と `roles` の違いがわからなくなっていませんか。Security のロールとマッピングは複雑なテーマです。OpenSearch コミュニティに設定例を尋ねるか、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で私たちにユーザー権限の設計について相談してください。
