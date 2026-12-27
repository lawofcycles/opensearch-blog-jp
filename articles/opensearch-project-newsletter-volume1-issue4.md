---
title: "[翻訳] OpenSearch Project ニュースレター Volume 1, Issue 4"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "dataprepper"]
publication_name: "opensearch"
published: true
published_at: 2023-06-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-project-newsletter-volume1-issue4/

OpenSearch Project のニュースレターをお届けします。このニュースレターは毎月配信しており、OpenSearch の最新ニュース、コミュニティから寄せられたコンテンツ、今後のイベントなどを紹介しています。ニュースレターで取り上げてほしい話題や共有したい内容があれば、[Patti Juric](mailto:pattijur@amazon.com) までご連絡ください。

![](/images/opensearch-project-newsletter-volume1-issue4/f584af726507.png)

## 最新情報

[**OpenSearchCon 2023 の参加登録が始まりました!**](https://opensearchcon2023.splashthat.com/) このカンファレンスは参加無料で、OpenSearch Project に関わるユーザー、開発者、技術者が集まり、実際の成功事例や新しい活用方法を紹介し合います。ビルダーであるとはどういうことかを、参加者とともに考え直す場でもあります。[今すぐ登録してください!](https://opensearchcon2023.splashthat.com/)

[**セッション発表の募集: あなたのアイデアを OpenSearchCon で発表しませんか**](https://opensearch.org/opensearchcon2023-cfp.html) OpenSearchCon 2023 では現在、発表の応募を受け付けています。今年は**現地開催**で、会場はワシントン州シアトルです。セッショントラックは検索、アナリティクス、オブザーバビリティ、セキュリティ、コミュニティの各分野に分かれています。応募の締め切りは 6 月 16 日なので、早めに[提案を作成](https://airtable.com/shrVZLtXJ2d1cI6pT)してください。

[**OpenSearch 2.8.0 がリリースされました**](https://opensearch.org/blog/opensearch-2.8.0-released/)。多数の新機能と機能強化に加え、実験的機能も含まれています。このリリースでは、機械学習、検索、オブザーバビリティのワークロード向けの新しいツールが加わり、インデックスとデータの管理を改善する機能強化もいくつか入っています。[2.8.0 の新機能を確認してください](https://opensearch.org/blog/opensearch-2.8.0-released/)。

[**Data Prepper 2.3.0 のダウンロードが可能になりました!**](https://opensearch.org/blog/Announcing-Data-Prepper-2.3.0/) このリリースには、関数、算術演算、文字列操作を含む複雑な式を Data Prepper で処理しやすくする機能強化とメンテナンス更新が含まれています。[今すぐ使い始めてください。](https://opensearch.org/downloads.html#data-prepper)

[**OpenSearch 1.3.10**](https://opensearch.org/versions/opensearch-1-3-10.html) がリリースされました。バグ修正、インフラストラクチャの改善、メンテナンス更新が含まれています。詳細は[リリースノート](https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-1.3.10.md)を参照してください。

[**検索可能なスナップショット (searchable snapshots) が利用可能になりました。**](https://opensearch.org/blog/searchable-snapshots/) 検索可能なスナップショットを使うと、リモートリポジトリにスナップショットとして保存されたインデックスを、事前にローカルストレージへ復元することなくリアルタイムで検索できます。試すには [OpenSearch 2.8 をダウンロード](https://opensearch.org/downloads.html)してください。詳しくは OpenSearch ドキュメントの[検索可能なスナップショット](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot/)を参照してください。

[**コミュニティアンケートに回答して OpenSearch タンブラーをもらおう**](https://amazonmr.au1.qualtrics.com/jfe/form/SV_1BxJNrtCo4LbweW)。OpenSearch Project では、コミュニティメンバーへの理解を深めるため、四半期ごとにアンケートを実施しています。2023 年第 2 四半期は、ユーザージャーニーを把握し数値化するための UX 健全性指標のデータを集めています。ご協力いただける方には、お礼として OpenSearch のマグをお贈りします。[こちらのリンクからアンケートに回答](https://amazonmr.au1.qualtrics.com/jfe/form/SV_1BxJNrtCo4LbweW)するか、[OpenSearch.org](https://opensearch.org/) からアクセスしてください。

[**基調講演: OpenSearch: One Tool, Five Minutes, Countless Applications**](https://www.youtube.com/watch?v=5X7N5HP4dO0&list=PLbzoR-pLrL6p2Q8Al7R4vnL330as8xSZi&index=12)。5 月 10 日に Open Source Summit North America で行われた 5 分間の基調講演です。OpenSearch のプリンシパルプロダクトマネージャーである Dagney Braun が登壇し、成長を続ける OpenSearch コミュニティを紹介するとともに、2023 年以降のプロジェクトの優先事項を説明しています。[こちらから視聴できます](https://www.youtube.com/watch?v=5X7N5HP4dO0&list=PLbzoR-pLrL6p2Q8Al7R4vnL330as8xSZi&index=12)。

## コミュニティのブログ

[**OpenSearch vs Solr: Which One Is Better to Use?**](https://sematext.com/blog/opensearch-vs-solr/) OpenSearch パートナーの Sematext が、OpenSearch と Solr の共通点と相違点を解説しています。

[**Reduce compute costs and increase throughput with segment replication, generally available in OpenSearch 2.7**](https://opensearch.org/blog/segment-replication/) OpenSearch 2.7 で一般提供が始まったセグメントレプリケーションについて、ドキュメントレプリケーションとのトレードオフ、インジェストのベンチマーク結果、OpenSearch インデックスでセグメントレプリケーションを有効にする方法を紹介しています。

[**Announcing Data Prepper 2.2.0**](https://opensearch.org/blog/Announcing-Data-Prepper-2.2.0/) Amazon S3 向けの新機能や新しい list-to-map プロセッサなど、Data Prepper の最新機能を紹介しています。

[**Discontinuing the custom Logstash distribution**](https://opensearch.org/blog/Discontinuing-custom-Logstash-distribution/) OpenSearch Project が、OpenSearch 向けの既存の Logstash プラグインのメンテナンスは続けつつ、独自の Logstash ディストリビューションの提供を終了する理由を説明しています。

## 注目の Issue

- [[PROPOSAL] Make the OpenSearch LTR Plugin a part of the OpenSearch official plugin ecosystem](https://github.com/opensearch-project/opensearch-plugins/issues/217)
- [[Search pipeline] Add script processor](https://github.com/opensearch-project/OpenSearch/pull/7607)
- [[META] Navigation changes for administrative features](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4133)

## Good First Issue

- [Grok tags_on_timeout parameter for timing out on pattern matching](https://github.com/opensearch-project/data-prepper/issues/2802)
- [Replace Lodash library by JS methods](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4196)
- [Add data test subjects to table components for easier testing](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4172)
- [Separate Display Name From `username_attribute`](https://github.com/opensearch-project/security-dashboards-plugin/issues/1440)
- [OUI Compliance audit of the `vis_type_tagcloud` plugin](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/4100)
- [Missing JavaDoc checker to support * for ignoring group of files](https://github.com/opensearch-project/OpenSearch/issues/7264)
- [Replace dependency management with pipenv](https://github.com/opensearch-project/opensearch-py/issues/392/)

## 今後のイベントとミーティング

[**Berlin Buzzwords**](https://2023.berlinbuzzwords.de/) **6 月 18 日〜20 日**。Berlin Buzzwords は、オープンソースツールを中心に検索技術を取り上げる年次カンファレンスです。OpenSearch Project はブースを出展するほか、OpenSearch の検索機能を紹介するセッションも行います。会場で OpenSearch とつながりましょう。

[**OpenSearchCon 2023**](https://opensearchcon2023.splashthat.com/) 2 回目となる OpenSearch の年次カンファレンスがシアトルで開催されます。カンファレンストラックは検索、オブザーバビリティ、セキュリティアナリティクス、コミュニティの各セッションで構成されます。会場の Sheraton Grand Seattle で OpenSearch コミュニティに参加できるよう、予定を空けておいてください。[発表の募集](https://opensearch.org/blog/call-for-presentations-bring-your-ideas-to-opensearchcon-2023/)もぜひ確認してください。[**参加登録はこちら!**](https://opensearchcon2023.splashthat.com/)

OpenSearch Project の開発チームによるコミュニティミーティング、計画ミーティング、トリアージミーティング、オフィスアワーの予定は、[**イベントページ**](https://opensearch.org/events/)で確認できます。

最新のミーティングやローカルのユーザーグループに参加するには、[Meetup](https://www.meetup.com/pro/opensearchproject/) グループに登録してください。#OpenSearch の最新ニュースは [Twitter](https://twitter.com/OpenSearchProj) と [LinkedIn](https://www.linkedin.com/company/opensearch-project/) で発信しています。質問や OpenSearch コミュニティとの交流には[フォーラム](https://forum.opensearch.org/)を利用してください。パブリックな [Slack](https://opensearch.org/slack.html) では、アイデア出しやコードレビューなど、コミュニティとの自由な共同作業の場を設けています。月刊ニュースレターに掲載するコンテンツは[こちらから投稿](https://github.com/opensearch-project/project-website/issues/new?assignees=&labels=newsletter%2C+untriaged&template=newsletter.md&title=)できます。
