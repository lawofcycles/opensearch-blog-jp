---
title: "[翻訳] 新機能: OpenSearch Reporting CLI"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dashboards", "reporting", "cli"]
publication_name: "opensearch"
published: true
published_at: 2023-02-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/whatsnew-reporting-cli/

OpenSearch Project は Reporting CLI をリリースしました。Reporting CLI を使うと、OpenSearch Dashboards にログインしなくても外部からレポートを生成できます。プログラムからレポートを生成し、普段使っているメッセージングシステムに連携できるので、レポートのスケジュール実行やメールでの配信も手間なく行えます。

本記事では、Reporting CLI の使い方として次の例を紹介します。

- e コマースのダッシュボードからデータ可視化を含む PDF を生成し、cron で指定した時刻にレポートを実行するようスケジュールする。
- メールや通知を使って、レポート生成をワークフローに組み込む。
- Dashboards の **Discover** アプリケーションにある表形式のデータから CSV レポートを生成する。

## Reporting CLI とは

Reporting CLI は Reporting プラグインとは別にインストールするパッケージです。OpenSearch Dashboards の **Discover** の URL を指定すると、PDF または PNG 形式のレポートを生成します。生成したレポートはローカルにダウンロードすることも、プログラムから後段のメッセージングシステムに送信することもできます。Reporting CLI で CSV レポートをメール送信することもできますが、その場合は Reporting プラグインが必要です。

## Reporting CLI でできること

Reporting CLI を使うと、レポートの生成とメッセージングシステムへの配信を自動化して手間を減らせます。レポートのデータにアクセスするための認証方式も複数用意されています。

Slack や SES のメールシステムなど、複数のメッセージングシステムを通じて組織内にレポートを配布する方法を柔軟に選びたい場合は、Reporting CLI で Dashboards の **Discover** のレポートをスケジュールして配信できます。

AWS サービスのイベントをきっかけにレポートを生成したい場合は、[AWS Lambda](https://aws.amazon.com/lambda/) でトリガーを設定できます。

## 例: ダッシュボードから PDF を生成する

e コマースの売上ダッシュボードから、すべてのデータ可視化を含む PDF レポートを生成し、cron で特定の日時に実行するようスケジュールできます。以下の図にその例を示します。

![](/images/whatsnew-reporting-cli/c63b6b430ea8.png)

## 例: 詳細オプションで Reporting CLI をワークフローに組み込む

Reporting CLI の詳細オプションを指定すると、エンジニアや開発者は生成したレポートをメッセージングシステムに連携できます。デフォルトの設定では Reporting CLI はレポートをローカルにダウンロードしますが、次のオプションを使えばレポートを相手に送信できます。

- **メール**: [Amazon Simple Email Service (Amazon SES)](https://aws.amazon.com/ses/) または Oracle Cloud Infrastructure (OCI) Email Delivery を使って、関係者にレポートを送信します。
- **通知を使ったレポートのスケジュール**: [Amazon Simple Notification Service (Amazon SNS)](https://aws.amazon.com/sns/) または Oracle Notification Service (ONS) を使ってレポートをトリガーし、Slack、PagerDuty、ServiceNow にメッセージを送信します。

## 例: 表形式のデータから CSV レポートを生成する

**Discover** のビューに表形式のデータがある場合は、そのデータをすべて含む CSV レポートを生成して関係者に送信できます。以下の図にその例を示します。OpenSearch Dashboards へのログインと Reporting プラグインが必要になるのは、このケースだけです。

![](/images/whatsnew-reporting-cli/303e9c7a81d4.png)

## まとめ

ぜひ Reporting CLI を試して、感想をお寄せください。Reporting CLI をワークフローにどのように組み込んでいるか、[OpenSearch コミュニティフォーラム](https://forum.opensearch.org/)で教えてください。この機能で問題が発生した場合は、[GitHub issue](https://github.com/opensearch-project/reporting-cli/issues) を作成してお知らせください。

Reporting CLI を使い始めるには、OpenSearch ドキュメントの [Creating reports with the Reporting CLI](https://opensearch.org/docs/latest/dashboards/reporting-cli/rep-cli-index/) を参照してください。
