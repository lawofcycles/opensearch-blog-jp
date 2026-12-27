---
title: "[翻訳] OpenSearch 全体でインクルーシブな言葉遣いを採用します"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "inclusivelanguage", "java", "plugin"]
publication_name: "opensearch"
published: true
published_at: 2022-10-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/adopting-inclusive-language-across-opensearch/

OpenSearch Project では、API、ドキュメント、ソースコードを含むプロジェクト全体から、特定の人を排除するような言葉を取り除く作業を進めています。具体的には、インクルーシブではない用語である「master」と「blacklist/whitelist」を、プロジェクト全体でインクルーシブな言葉に置き換えます。

| 非推奨の用語 | 代わりに使う用語 |
|---|---|
| master | cluster manager |
| blacklist | deny list |
| whitelist | allow list |

## この変更を行う理由

インクルーシブな言葉遣いをすれば、性別、性的指向、年齢、人種、能力などを理由に人を排除せずに済みます。偏見を含まない言葉を使うことで、より公平なコミュニティを作ることを目指しています。

インクルーシブな言葉を使うと、多様性を後押しする環境が生まれ、コミュニティのすべてのメンバーが歓迎され、尊重され、安心して参加できるようになります。

## ユーザーへの影響

インデックス作成と検索の API にはほとんど変更がないため、多くのユーザーには影響がありません。ただし、OpenSearch 3.0 でこれらの用語が削除されるのに備えて、すべてのユーザーは OpenSearch 2.x での使い方を点検し、必要な更新を事前に済ませておいてください。

### OpenSearch のユーザー

OpenSearch は、非推奨の REST API や設定が使われるたびに警告を出します。更新の基本的な手順は、非推奨の API やクラスタ設定を使っている箇所をすべて洗い出し、新しい代替に置き換えることです。どの用語にも 1 対 1 で対応する置き換え先があります。たとえば、パラメータ `master_timeout` はそのまま `cluster_manager_timeout` に置き換えられます。REST API と設定の非推奨化と置き換え先はすべて OpenSearch 2.0 で利用できるようになっているので、ユーザーは今すぐ更新を済ませられます。

バージョン 3.0 へのアップグレード時に更新が必要になる代表的な REST API と設定を以下に示します。

- ノードロール `master` -> `cluster_manager`
- REST API エンドポイント `GET _cat/master` -> `GET _cat/cluster_manager`
- クラスタ設定 `cluster.initial_master_nodes` -> `cluster.initial_cluster_manager_nodes`

今回の用語変更の影響を受けるその他の REST API と設定は、3.0 のリリース時に OpenSearch のドキュメントに掲載されます。

### プラグイン開発者

OpenSearch サーバーはプラグイン API を提供しており、外部の開発者は Java でカスタムプラグインを実装して機能を追加できます。プラグイン開発者も、基本的にはユーザーと同じ手順で、OpenSearch 2.x の非推奨の Java API を使っている箇所を洗い出して新しい代替に置き換えれば対応できます。

ただし、OpenSearch サーバーでは、プラグイン向けの拡張ポイントと、論理的には内部用だが public になっている Java クラスとの境界が、これまで厳密に区別されてきませんでした。そのため影響を受けうる API の範囲がかなり広く、Java のクラス拡張の制約もあって、「非推奨にしてから代替に置き換える」という 2 段階の方法ではすべてのケースに対応できません。たとえば、戻り値の型にだけ該当用語を含む既存のメソッドは、置き換え後の型を返すメソッドを同じシグネチャで並べて定義できません。このようなケースでは、プラグイン開発者が OpenSearch 3.0 にアップグレードするとコンパイルエラーが発生します。どのケースでも、修正は名前を置き換えるだけで済みます。

たとえば、次の行はコンパイルエラーになります。

```java
import org.opensearch.action.support.master.AcknowledgedResponse
```

このエラーは、行を次のように書き換えれば解消できます。

```java
import org.opensearch.action.support.clustermanager.AcknowledgedResponse
```

OpenSearch 3.0 へのアップグレード時に更新が必要なその他の API を以下に示します。

- `org.opensearch.action.support.master.AcknowledgedRequest` -> `org.opensearch.action.support.clustermanager.AcknowledgedRequest`
- `org.opensearch.action.support.master.AcknowledgedRequestBuilder` -> `org.opensearch.action.support.clustermanager.AcknowledgedRequestBuilder`
- `org.opensearch.action.support.master.AcknowledgedResponse` -> `org.opensearch.action.support.clustermanager.AcknowledgedResponse`
- `Map<ScriptContext<?>, List<Whitelist>> getContextWhitelists()` -> `Map<ScriptContext<?>, List<Allowlist>> getContextAllowlists()`
- `org.opensearch.painless.spi.Whitelist` -> `org.opensearch.painless.spi.Allowlist`
- `org.opensearch.painless.spi.WhitelistLoader` -> `org.opensearch.painless.spi.AllowlistLoader`

## 参加するには

インクルーシブな言葉遣いに関するガイドラインと、コミュニティ、ドキュメント、フォーラム、各プロジェクトで変化を進めるために何ができるかについては、ブログ記事 [From the editor's desk: OpenSearch and inclusion](https://opensearch.org/blog/community/2022/08/New-series-From-the-editors-desk/) を参照してください。企業やオープンソースコミュニティと連携して、人を傷つけ排除するような言葉を取り除く活動を行っている [Inclusive Naming Initiative](https://inclusivenaming.org/) の情報も参考になります。
