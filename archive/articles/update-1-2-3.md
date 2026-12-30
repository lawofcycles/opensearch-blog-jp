---
title: "[翻訳] OpenSearch 1.2.3 へのアップデート"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "log4j", "security", "release"]
publication_name: "opensearch"
published: true
published_at: 2021-12-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/update-1-2-3/

## クラスタを 1.2.3 にアップデートしてください

OpenSearch 1.2.2 のリリース後に、Log4j の [CVE-2021-45105](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45105) が公開されました。この CVE では Log4j 2.17.0 へのアップグレードが推奨されています。CVE-2021-45105 に記載された問題が OpenSearch で再現した事例は確認されていませんが、Log4j をバージョン 2.17.0 に更新した OpenSearch 1.2.3 をリリースしました。

OpenSearch 以外にも、Log4j 2.17.0 への更新を含む以下の成果物をリリースしました。

- Data Prepper 1.2.1。Log4j をバージョン 2.17.0 に更新しています。
- opensearch-output プラグインを同梱したオープンソース版 Logstash 7.16.2。Logstash のメンテナーによる [CVE-2021-45105](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45105) の修正を含んでいます。

[OpenSearch 1.2.3 とその他の更新済み成果物はダウンロードページ](https://opensearch.org/downloads.html)から入手できます。

## 質問やフィードバックはありますか?

さらに詳しく知りたい方、具体的な質問がある方、フィードバックや意見を伝えたい方は、[OpenSearch.org](https://opensearch.org/) にアクセスするか、[GitHub](https://github.com/opensearch-project/OpenSearch/issues) で issue を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/)に投稿してください。定期的に開催している[コミュニティミーティング](https://opensearch.org/events/)でも、毎回進捗を報告し、質疑応答の時間を設けています。
