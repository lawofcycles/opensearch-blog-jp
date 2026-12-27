---
title: "[翻訳] 重要: OpenSearch 1.2.1 へのアップデート"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "log4j", "security", "release"]
publication_name: "opensearch"
published: true
published_at: 2021-12-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/update-to-1-2-1/

## 2021 年 12 月 22 日追記

[CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228)、[CVE-2021-45046](https://nvd.nist.gov/vuln/detail/CVE-2021-45046)、[CVE-2021-45105](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45105) に対応した OpenSearch 1.2.3 をリリースしました。クラスタを 1.2.3 にアップデートしてください。詳細は[リリースのブログ記事](https://opensearch.org/blog/releases/2021/12/update-1-2-3/)を参照してください。

## 2021 年 12 月 14 日追記

Log4j 2.15.0 に影響する新しい脆弱性 [CVE-2021-45046](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45046) が本日公開されました。OpenSearch 1.2.1 にはこのバージョンの Log4j が含まれています。前回の脆弱性と同じく、チームではこの問題も、この問題を引き起こすと考えられるパターンも再現できていません。ただし、万全を期すため、アドバイザリーの推奨どおり、この CVE の影響を受けない Log4j 2.16.0 を使った OpenSearch の新バージョンを近日中にリリースします。あわせて、OpenSearch Output プラグインを同梱したオープンソース版 Logstash (Logstash OSS) について、[CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228) と [CVE-2021-45046](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45046) の両方を解消したバージョンをリリースします。Open Distro 1.13.3 は [CVE-2021-45046](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45046) の影響を受けません。Open Distro 1.13.3 で行った `JndiLookup` の緩和策が、今回の脆弱性と最初の脆弱性の両方に対処しているためです。

## 要約: クラスタを 1.2.1 にアップグレードしてください

[最近公開された](https://www.lunasec.io/docs/blog/log4j-zero-day/)セキュリティ上の問題 ([CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228)) は、広く使われている [Apache Log4j](https://logging.apache.org/log4j/2.x/) ライブラリの複数のバージョンに影響します。OpenSearch プロジェクトのソフトウェアの一部には、この CVE で挙げられているバージョンの Log4j が含まれています。本記事の執筆時点で、この問題に記載されたリモートコード実行 (RCE) を OpenSearch で再現できる例はチームでは見つかっていません。しかし深刻度が高いため、すべてのユーザーが緩和策を講じる必要があります。アドバイザリーの推奨に従い、Log4j をバージョン 2.15.0 に更新した OpenSearch 1.2.1 をリリースしました。1.2.1 にアップグレードできない場合の追加の緩和策は、[Log4j のウェブサイト](https://logging.apache.org/log4j/2.x/)に記載されています。このパッチリリースでは、OpenSearch の Docker ディストリビューションに関する [CVE-2021-4352](https://alas.aws.amazon.com/AL2/ALAS-2021-1722.html) にも対処しています。

OpenSearch 1.2.1 はフルディストリビューションとミニマルディストリビューションの両方で提供しています。バージョン 1.2.1 は[ダウンロードページ](https://opensearch.org/versions/opensearch-1-2-0.html)と Docker Hub から入手できます。

プロジェクト内のほかのソフトウェアにも、この CVE で挙げられているバージョンの Log4j を含むものがあり、以下のバージョンで修正または緩和しました。

- [Open Distro for Elasticsearch 1.13.3](https://opendistro.github.io/for-elasticsearch/downloads.html)
- [OpenSearch 向け Data Prepper 1.1.1](https://opensearch.org/downloads.html#data-prepper) と [Open Distro 向け Data Prepper 1.0.1](https://opendistro.github.io/for-elasticsearch/downloads.html#ingest)
- [OpenSearch Output プラグインを同梱した Logstash OSS](https://discuss.elastic.co/t/apache-log4j2-remote-code-execution-rce-vulnerability-cve-2021-44228-esa-2021-31/291476)

## 質問やフィードバックはありますか?

さらに詳しく知りたい方、具体的な質問がある方、フィードバックや意見を伝えたい方は、[OpenSearch.org](https://opensearch.org/) にアクセスするか、[GitHub](https://github.com/opensearch-project/OpenSearch/issues) で issue を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/)に投稿してください。定期的に開催している[コミュニティミーティング](https://opensearch.org/events/)でも、毎回進捗を報告し、質疑応答の時間を設けています。
