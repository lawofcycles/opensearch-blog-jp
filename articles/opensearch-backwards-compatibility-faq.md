---
title: "[翻訳] OpenSearch 1.0 の後方互換性に関する FAQ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "elasticsearch", "opendistro", "upgrade"]
publication_name: "opensearch"
published: true
published_at: 2021-06-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-backwards-compatibility-faq/

[OpenSearch を発表した記事](https://aws.amazon.com/blogs/opensource/introducing-opensearch/)で、私たちは次のように述べました。

> Amazon OpenSearch Service の API は既存のサービスの API と後方互換性を保ち、お客様が現在のクライアントコードやアプリケーションを更新する必要がないようにします。また、これまでの Elasticsearch のバージョンと同様に、既存の Elasticsearch 6.x および 7.x のマネージドクラスタから OpenSearch へ無理なくアップグレードできる手段を提供します。

本記事では、この発言の意味と、互換性全般について、より詳しく説明します。

**Elasticsearch OSS と Kibana OSS、または Open Distro for Elasticsearch (ODFE) から OpenSearch と OpenSearch Dashboards へのアップグレードは、Elasticsearch OSS と Kibana OSS のバージョン間のアップグレードと同じように行えます。**

**具体的には以下のとおりです。**

- **OpenSearch は、Elasticsearch OSS 6.8.0 から Elasticsearch OSS 7.10.2 までの各バージョンから OpenSearch 1.0 への、ローリングアップグレードと再起動を伴うアップグレードをサポートします。**
- **OpenSearch Dashboards は、Kibana OSS 6.8.0 から Kibana OSS 7.10.2 までの各バージョンから OpenSearch Dashboards 1.0 への、再起動を伴うアップグレードをサポートします。**
- **ODFE の 1.x 系のすべてのバージョンも、同様に OpenSearch と OpenSearch Dashboards 1.0 へのアップグレードをサポートします。**

また、[OpenSearch FAQ にアップグレードの節](https://opensearch.org/faq/#c3)を追加し、[OpenSearch のドキュメントも更新中](https://github.com/opensearch-project/documentation-website/issues/39)です。ほかに質問があれば[フォーラム](https://discuss.opendistrocommunity.dev/)に投稿してください。後方互換性に関するバグを見つけたら、[GitHub issues](https://github.com/opensearch-project/OpenSearch/issues) に登録してください。

最後に、英語の綴りについて補足します。*backward**s** compatibility* と *backward compatibility* はどちらも正しい綴りですが、私たちは *backwards* を使います。GitHub のラベルを *backwards-compatibility* という名前で作成済みで、すべてを変更し直したくないためです。
