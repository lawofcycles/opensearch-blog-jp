---
title: "[翻訳] OpenSearch 2.0.0 のリリース候補版を公開、テストとフィードバックを募集"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "lucene", "alerting"]
publication_name: "opensearch"
published: true
published_at: 2022-05-03
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/release-candidate-2-0-available/

OpenSearch と OpenSearch Dashboards のバージョン 2.0.0 のリリース候補版 (RC1) を公開しました。テストと検証に利用できます。リリース候補版の時点で機能はすべて揃っており、自動テストも通過していますが、正式版 (GA: General Availability) のリリース日まではバグ修正を続けて取り込みます。

OpenSearch Project コミュニティの皆さんにお願いしたいのは、リリース候補版をテスト環境にデプロイし、見つけた問題を [Issue](https://github.com/opensearch-project/OpenSearch/issues) で報告していただくことです。皆さんのテストとフィードバックが、このリリース候補版をできる限り良い製品に仕上げる助けになります。ぜひ実際に触ってみて、感想を聞かせてください。

OpenSearch 2.0.0 RC1 には、Lucene 9 への対応やドキュメントレベルのアラート (Document Level Alerting) など、多くの新機能と機能強化が含まれています。OpenSearch 2.0.0 RC1 または OpenSearch Dashboards 2.0.0 RC1 をインストールまたはアップグレードする前に、[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-2.0.0-rc1.md)を確認してください。[OpenSearch のドキュメント](https://opensearch.org/docs/2.0/)へのフィードバックも歓迎します。足りない内容や改善できる内容を見つけたら、[PR](https://github.com/opensearch-project/documentation-website/pulls) を送るか [Issue](https://github.com/opensearch-project/documentation-website/issues) を作成してください。

リリース候補版は[こちら](https://opensearch.org/versions/opensearch-2-0-0-rc1.html)からダウンロードできます。改めてお伝えしますが、このリリース候補版はテストと検証のためだけに提供しています。本番環境では使用しないでください。

最後に、2.0.0 RC1 のリリース日が遅れたため、コミュニティからのフィードバックを受け付ける期間を確保する目的で、2.0 の GA 版のリリースを 5 月 24 日に予定しています。2.0 リリースの最新状況は[こちら](https://github.com/opensearch-project/opensearch-build/issues/1650)で確認できます。

ありがとうございました。テストをよろしくお願いします。
