---
title: "[翻訳] OpenSearch クライアントライブラリをコミュニティで引き継ぐ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "oss", "community"]
publication_name: "opensearch"
published: true
published_at: 2021-08-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/community-clients/

*注: 本記事は新しいクライアントの現状を反映するため、2021 年 12 月に更新されています。*

ソフトウェアプロジェクトでは、アプリケーションとの連携を容易にするために言語ごとのクライアントライブラリを提供することがよくあります。OpenSearch はオープンソース版の Elasticsearch 7.10.2 とワイヤー互換になるよう作られているため、誰でも既存のクライアント、コネクター、ツールを、デプロイ環境にほとんど手を加えずに利用できます。

バージョン 7.14 以降、[Elastic が保守しているクライアント](https://www.elastic.co/guide/en/elasticsearch/client/index.html)のうち複数のものに、OpenSearch クラスターやオープンソース版 Elasticsearch 7 を実行しているクラスターへの接続を拒否する[新しいロジック](https://github.com/elastic/elasticsearch-py/pull/1623)が入りました。対象には、Elastic が提供する [Apache ライセンスのディストリビューション](https://www.elastic.co/downloads/past-releases/elasticsearch-oss-7-10-2)や、[Open Distro for Elasticsearch](https://opendistro.github.io/for-elasticsearch/) のようなコミュニティのディストリビューションも含まれます。

オープンソース版 Elasticsearch、Open Distro、OpenSearch を使っている方は、アプリケーションが動かなくなるおそれがあるため、当面はこれらのクライアントライブラリをバージョン 7.14 にアップグレードしないでください。オープンソース版 Elasticsearch、Open Distro、OpenSearch で動作することをテスト済みのクライアントライブラリの推奨バージョンは、[こちらのドキュメント](https://opensearch.org/docs/clients/index/)を参照してください。

OpenSearch プロジェクトは今後数週間のうちに、アプリケーションを OpenSearch または Elasticsearch バージョン 7 の任意のクラスターに接続するための新しいオープンソースのクライアントを追加します。これらのクライアントは、Elastic が保守する各クライアントのうち、製品チェックが追加される前の最後の互換バージョンをもとに作成します。対象のクライアントは以下のとおりです。

1. [elasticsearch-py](https://github.com/elastic/elasticsearch-py) → [opensearch-py](https://github.com/opensearch-project/opensearch-py)
2. [elasticsearch-java](https://github.com/elastic/elasticsearch-java) → [opensearch-java](https://github.com/opensearch-project/opensearch-java)
3. [elasticsearch-net](https://github.com/elastic/elasticsearch-net)
4. [go-elasticsearch](https://github.com/elastic/go-elasticsearch) → [opensearch-go](https://github.com/opensearch-project/opensearch-go)
5. [elasticsearch-js](https://github.com/elastic/elasticsearch-js) → [opensearch-js](https://github.com/opensearch-project/opensearch-js)
6. [elasticsearch-ruby](https://github.com/elastic/elasticsearch-ruby) → [opensearch-ruby](https://github.com/opensearch-project/opensearch-ruby)
7. [eland](https://github.com/elastic/eland)
8. [elasticsearch-php](https://github.com/elastic/elasticsearch-php) → [opensearch-php](https://github.com/opensearch-project/opensearch-php)
9. [elasticsearch-rs](https://github.com/elastic/elasticsearch-rs) → [opensearch-rs](https://github.com/opensearch-project/opensearch-rs)
10. [elasticsearch-perl](https://github.com/elastic/elasticsearch-perl)
11. [elasticsearch-specification](https://github.com/elastic/elasticsearch-specification)
12. [elasticsearch-hadoop](https://github.com/elastic/elasticsearch-hadoop)

このリストにないクライアントライブラリで、コントリビュートや保守をしたいものがあれば、[フォーラム](https://discuss.opendistrocommunity.dev/c/clients/60)にリクエストを投稿してください。

OpenSearch の 6 番目の[開発原則](https://opensearch.org/#principles)には「優れたオープンソースソフトウェアは、多様なコントリビューターのコミュニティによって共に作られる」とあります。そこで、これらのクライアントライブラリそれぞれについて共同メンテナーを募集しています。

[メンテナー](https://github.com/opensearch-project/.github/blob/main/MAINTAINERS.md#maintainer-responsibilities)は、コミュニティで積極的に活動し、その活動が周囲から見えているメンバーで、リポジトリに対する [maintain レベルの権限](https://docs.github.com/en/organizations/managing-access-to-your-organizations-repositories/repository-permission-levels-for-an-organization)を持ちます。メンテナーはその権限を使ってコミュニティに貢献し、担当するリポジトリのソフトウェアを発展させます。OpenSearch プロジェクトのメンテナーになる方には、プロジェクトとリポジトリのミッションを推し進め、プロジェクトの[行動規範](https://opensearch.org/codeofconduct.html)を守ることに同意していただきます。引き受けるかどうかはあなた次第です。

この役割を引き受けても、一人で抱え込むことはありません。AWS も各ライブラリを支援するエンジニアを出します。また、将来メンテナーが退任した場合でも、AWS が活動を継続できるようにします。クライアントライブラリのメンテナーに関心がある方は、各リポジトリにボランティアを募集する Issue がオープンされているので、そちらを確認してください。

フォークしたクライアントの開発と保守にすでに手を挙げてくださった以下の方々に、心から感謝します。

- [madhusudhankonda](https://github.com/madhusudhankonda)
- [robcowart](https://github.com/robcowart)
- [svencowart](https://github.com/svencowart)
- [robsears](https://github.com/robsears)
- [deztructor](https://github.com/deztructor)
- [axeoman](https://github.com/axeoman)
- [paulborgermans](https://github.com/paulborgermans)
- [Shyim](https://github.com/shyim)
