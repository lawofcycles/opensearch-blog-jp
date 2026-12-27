---
title: "[翻訳] OpenSearch 1.2.2 へのアップデート"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "log4j", "security", "release"]
publication_name: "opensearch"
published: true
published_at: 2021-12-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/update-1-2-2/

## 2021-12-22 追記

OpenSearch 1.2.3 を公開しました。このバージョンは [CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228)、[CVE-2021-45046](https://nvd.nist.gov/vuln/detail/CVE-2021-45046)、[CVE-2021-45105](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45105) に対応しています。クラスターを 1.2.3 に更新してください。詳しくは [リリースのブログ記事](https://opensearch.org/blog/releases/2021/12/update-1-2-3/) を参照してください。

## クラスターを 1.2.2 に更新してください

前回のブログ記事でお知らせしたとおり、OpenSearch 1.2.1 のリリース直後に [CVE-2021-45046](https://nvd.nist.gov/vuln/detail/CVE-2021-45046) が公開されました。この新しい CVE では、Log4j 2.15.0 (OpenSearch 1.2.1 が使用しているバージョン) から Log4j 2.16.0 へのアップグレードを推奨しています。チームは万全を期すため、Log4j 2.16.0 を含む OpenSearch 1.2.2 をリリースします。CVE-2021-45046 に記載された問題の再現は今のところ確認されていませんが、Log4j 2.16.0 では JNDI に対してより広範な緩和策が取られています。

現在 OpenSearch 1.2.1 以前を使用している場合は、1.2.2 にアップグレードしてください。OpenSearch 1.2.2 にアップグレードできない場合は、[Log4j のセキュリティページに記載されている](https://logging.apache.org/log4j/2.x/security.html#Fixed_in_Log4j_2.16.0) 緩和策を適用してください。どちらの対応も、できるだけ早く実施してください。

[CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228) への対応としてリリースした Open Distro 1.13.3 を使用している場合は、追加の対応は必要ありません。このバージョンに入れた緩和策は CVE-2021-45046 にも対応しているためです。Data Prepper 1.0.x は 1.0.2 に、1.1.x は 1.2.0 に更新してください。~~現在、OpenSearch Output Plugin 付きの Logstash OSS では [classpath からの削除](https://discuss.elastic.co/t/apache-log4j2-remote-code-execution-rce-vulnerability-cve-2021-44228-esa-2021-31/291476#:~:text=Users%20have%20noticed%20that%20the%20newly%20released%20Logstash%206.8.21) による緩和策が必要です。チームは近日中に、Log4j 2.16.0 を含む Logstash 7.16.2 を使った新しいバージョンのディストリビューションをリリースします。~~

**更新:** チームは、Logstash 7.16.2 を使用し Log4j 2.16.0 を含む、OpenSearch Output Plugin 付き Logstash OSS の新しいバージョンをリリースしました。

OpenSearch 1.2.2 は [ダウンロードページ](https://opensearch.org/downloads.html) から入手できます。

## 質問やフィードバックはありますか?

詳しく知りたいことや具体的な質問がある場合、またはフィードバックや意見を伝えたい場合は、[OpenSearch.org](https://opensearch.org/) を訪れるか、[GitHub](https://github.com/opensearch-project/OpenSearch/issues) で issue を作成するか、[フォーラム](https://discuss.opendistrocommunity.dev/) に投稿してください。定期的に開催している [コミュニティミーティング](https://opensearch.org/events/) でも、毎回進捗を報告し、Q&A の時間を設けています。
