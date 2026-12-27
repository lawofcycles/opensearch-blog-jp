---
title: "[翻訳] パートナー紹介: Titaniam Arcus で OpenSearch のデプロイをさらに安全にする"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "security", "encryption"]
publication_name: "opensearch"
published: true
published_at: 2021-08-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/partner-highlight-titaniam/

ここ数年、[数多くのセキュリティ侵害](https://en.wikipedia.org/wiki/List_of_data_breaches)がニュースで報じられてきました。自分たちが作るソフトウェアやサービスを安全に保ちたいと考える人にとって、こうした事件は常に気がかりなものです。OpenSearch には標準でセキュリティプラグインが付属しており、開発者は OpenSearch を安全な構成でデプロイできます。標準で使える[機能](https://opensearch.org/docs/security-plugin/index/)には以下があります。

- REST API、ノード間通信、OpenSearch Dashboards の [TLS](https://opensearch.org/docs/security-plugin/configuration/tls/)
- Active Directory、LDAP、SAML、OpenID などに対応した[組み込みの認証](https://opensearch.org/docs/security-plugin/configuration/concepts/)
- インデックスレベル、ドキュメントレベル、フィールドレベルのセキュリティを備えた[ロールベースのアクセス制御](https://opensearch.org/docs/security-plugin/access-control/index/)
- [監査ログ](https://opensearch.org/docs/security-plugin/audit-logs/index/)
- [OpenSearch Dashboards のマルチテナンシー](https://opensearch.org/docs/security-plugin/access-control/multi-tenancy/)

本記事では、[Titaniam](https://www.titaniamlabs.com/) の [Titaniam Arcus プラグイン](https://www.titaniamlabs.com/titaniam-protect-arcus-for-elasticsearch/)を使って OpenSearch のセキュリティをさらに強化する方法を紹介します。

## 使用中データの暗号化の価値

暗号化は、セキュリティ対策の中でも欠かせないデータ保護の手段です。大切なデータがネットワークを流れるときも保存されているときも安全だと安心していられるのは、暗号化のおかげです。しかし従来、データを暗号化できる範囲は保存中のデータ (ファイルシステム) と転送中のデータ (TLS) に限られていました。データを実際に使うとき、たとえばインデックス作成、検索、分析を行うとき (つまり ***data-in-use***、使用中データの状態) には、データは平文で処理されます。現在の攻撃者は、盗んだ認証情報を悪用して、アプリケーションと同じ経路でデータにアクセスできます。この攻撃経路に対しては、保存中のデータの暗号化も転送中のデータの暗号化も役に立ちません。

この問題が最も深刻なのがエンタープライズ検索の分野です。大量のデータを検索・分析するには、そのデータを平文のままインデックスに登録して保持する必要があります。検索・分析のソリューションは、データを狙うランサムウェアや恐喝目的の攻撃者の標的になりがちです。攻撃者は設定に不備のあるクラスターを探したり、管理者の認証情報を盗んだりして侵入します。侵入するとデータを持ち出し、それを使って被害者や、被害者の顧客・取引先を恐喝します。ダークウェブでデータを流出させたり、他のサイバー犯罪者に売ったりすることもあります。

## Titaniam Arcus はこの問題をどう解決するか

OpenSearch 向けの Titaniam Arcus プラグインを使うと、機密データを常に [FIPS 140-2 認定の暗号化形式](https://csrc.nist.gov/publications/detail/fips/140/2/final)で保持したまま、インデックスに登録して検索できます。仕組みは以下のとおりです。

- 機密データはすべて、インデックスに登録する前に前処理されて暗号化されます。
- Arcus はクエリを途中で受け取り、データを一切復号せずに暗号化された状態のまま実行できる形に書き換えます。
  - Titaniam Arcus は、term、prefix、wildcard、match、match-phrase、match-phrase-prefix、range、term (CIDR) など、ほとんどの種類のクエリに対応しています。
- クエリの結果は、標準で暗号化された形のまま返されます。以下はクエリ結果の例です。

![](/images/partner-highlight-titaniam/80e17dc103d1.png)
*図 1. 暗号化された形で結果を返す Titaniam Arcus for OpenSearch*

- Titaniam Arcus はここまでの処理を、データ投入と検索の性能に大きな影響を与えずに行います。性能への影響は、通常はデータ投入時で最大 10% 程度、検索時で 2〜3% です。

---

*つまり、攻撃者が OpenSearch 環境に侵入できたとしても、持ち出したデータは暗号化されていて攻撃者には使い物になりません。*

では、Titaniam Arcus を有効にした OpenSearch から、正規のユーザーはどうやって平文のデータを取り出すのでしょうか。平文を取り出す方法は、許可リストへの直接登録や、あらかじめ連携済みのプロキシまたは変換サービスを経由する方法など、いくつか用意されており、いずれも管理された手順で行います。平文の取り出しに関する設定はすべてフィールド単位で細かく定義でき、フィールドごとに異なる動作を設定できます。

![](/images/partner-highlight-titaniam/0285f9f76df0.png)
*図 2. Arcus から返された結果を変換する Titaniam Panther*

Titaniam Arcus には充実した鍵管理の基盤があり、インデックスごとの鍵、キーストアとの連携、鍵のローテーション、フィールド単位の鍵導出、主要な鍵管理サービス (key vault) との連携を備えています。SaaS 事業者やマネージドサービスプロバイダーであれば、Titaniam の *インデックスごとのキーストア* 機能を使って、顧客に *BYOK (Bring Your Own Key)* 機能を提供できます。

## 詳しく知りたい方へ

詳細は、Titaniam Labs の [OpenSearch Arcus のページ](https://titaniam.io/partners/aws-opensearch-security/)を参照してください。
