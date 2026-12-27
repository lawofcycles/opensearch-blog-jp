---
title: "[翻訳] エラーログ: AuthorizationException: User lacks permissions (アクセス拒否エラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-authorizationexception-user-lacks-permissions-the-access-denied-error/

**エラーログ:** このエラーは、ユーザーが認証 (ログイン) に成功した*後*で、許可されていない操作を実行しようとしたときに発生します。

```
[WARN ][o.o.s.p.PrivilegesInterceptor] [your-node-name] 
  SecurityException: 
    User [read_only_user] does not have the required permissions 
    [indices:data/write:bulk] for [indices:data/write:bulk[s]]
(org.opensearch.security.privileges.PrivilegesInterceptor)
```

クライアント側には、通常 `HTTP 403 Forbidden` のレスポンスが返ります。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "security_exception",
        "reason": "no permissions for [indices:data/write:bulk] and User [name=read_only_user, ...]"
      }
    ],
    "type": "security_exception",
    "reason": "no permissions for [indices:data/write:bulk] and User [name=read_only_user, ...]"
  },
  "status": 403
}
```

## なぜ発生するのか

これは**認証**ではなく**認可**の失敗です。ユーザーのログインは成功していますが、そのユーザーの**ロール**が、直前に呼び出した API に必要な権限を付与していません。

上の例では、次のことが起きています。

- ユーザー `read_only_user` はログインに成功しました。
- 続いて、このユーザーが `bulk` による書き込み操作を実行しようとしました。
- Security プラグインがユーザーのロールを確認したところ、`indices:data/write:bulk` の権限を付与するロールが見つからなかったため、`AuthorizationException` でリクエストを拒否しました。

## ベストプラクティス

1. **エラーを読む:** エラーメッセージには具体的な情報が含まれています。対象のユーザー (`read_only_user`) と、そのユーザーに不足している権限 (`indices:data/write:bulk`) がそのまま書かれています。
2. **ロールマッピングを確認する:** 最初に `roles_mapping.yml` (または OpenSearch Dashboards の該当画面) を確認します。対象ユーザーを探し、どのロールにマッピングされているかを調べます。
    - **内部ユーザー:** マッピングが `internal_users.yml` の `roles:` キーに直接書かれている場合があります。
    - **外部ユーザー (LDAP/SAML):** マッピングは `roles_mapping.yml` の `backend_roles:` キーまたは `users:` キーに書かれています。
3. **ロールを確認する:** ユーザーのロールがわかったら、`roles.yml` (または Dashboards の Roles 画面) を確認します。各ロールの `index_permissions` と `cluster_permissions` を調べます。
4. **権限を追加する:** 修正するには、該当するロールを (`roles.yml` で) 編集し、不足している権限を適切な `allowed_actions` リストに追加します。
5. **セキュリティ設定を再読み込みする:** `roles.yml` や `roles_mapping.yml` を編集した後は、`securityadmin.sh` スクリプトを実行して変更をクラスタに反映する必要があります (Dashboards の UI で変更した場合は、この処理が自動で行われます)。

## ほかにできること

「最小権限」のロールを作るのは複雑な作業です。どの権限を追加すればよいか、ロールをどう構成すればよいかわからない場合は、OpenSearch コミュニティに設定例を尋ねてください。セキュリティとテナントの設計全体について相談したい場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU)で私たちに連絡してください。
