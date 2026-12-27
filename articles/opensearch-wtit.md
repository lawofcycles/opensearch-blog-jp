---
title: "[翻訳] パートナー紹介: WorldTech IT による F5 と NGINX 向けの OpenSearch 活用"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "f5", "nginx", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-06-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/wtit/

[WorldTech IT](https://wtit.com/) は、ユーザーとして、コントリビューターとして、そして **OpenSearch の公式パートナー**として OpenSearch コミュニティに参加しました。WorldTech IT は、[AWS](https://wtit.com/migrate-f5-big-ip-to-aws/) と [F5](https://wtit.com/f5-products/) や [NGINX](https://wtit.com/nginx-professional-services/) のソリューションを組み合わせる[プロフェッショナルサービス](https://wtit.com/f5-services/f5-professional-services-load-balancer-support/)と[マネージドサービス](https://wtit.com/f5-services/f5-managed-services/)の分野をリードしており、自社の [Cloud.Red](https://wtit.com/cloud-red/) プラットフォームで OpenSearch を使っています。OpenSearch をどう使い、どう広めているかを紹介する前に、F5 と NGINX がどこで関わってくるのかを説明します。

## WorldTech IT について

WorldTech IT は最上位の [F5 Guardian Partner](https://wtit.com/f5-guardian-partners/) として、F5 と NGINX の長所を活かしたアプリケーションデリバリーのソリューション設計を専門にしています。主な対象分野は、トラフィックの最適化、高可用性、自動化、IAM、セキュリティです。[オンプレミスからクラウドへの移行](https://wtit.com/migrate-f5-big-ip-to-aws/)、[ヘルスチェック](https://wtit.com/f5-services/f5-professional-services-load-balancer-support/)、[カスタム SaaS ソリューション](https://wtit.com/migrate-f5-big-ip-to-aws/)、[Always-On プログラム](https://wtit.com/f5-services/f5-managed-services/f5-always-on-service/)まで、F5 の専門エンジニアからなるチームが対応します。F5 技術に関する経験、エンジニアの層の厚さ、F5 技術への特化の度合いは、他のどのコンサルティング会社よりも上だと自負しています。

お客様は F5 BIG-IP の監視とアラートのためのプラットフォームを必要としていました。競合製品では要件を満たせなかったため、[Cloud.Red](https://wtit.com/cloud-red/) を開発しました。Cloud.Red は監視とアラートに加えて、オブザーバビリティの機能と、日々の運用作業やライフサイクル管理を行うツールも備えるようになりました。すべての F5 デバイスのバックアップを定期的に取得し、クラウドストレージに保存したいという要望にも、大規模な環境で全デバイスに SSO を使って 1 つの画面からアクセスしたいという要望にも、[Cloud.Red](https://wtit.com/cloud-red/) は対応できます。これ以外の機能も含めて、大規模な環境の管理を実現します。

## F5 と NGINX での OpenSearch の使い方

[Cloud.Red](https://wtit.com/cloud-red/) を実現するうえで、OpenSearch は欠かせない存在でした。OpenSearch は、ロールベースのアクセス制御 (セキュリティ)、オブザーバビリティのツール、アラート、異常検出など幅広い機能を提供します。OpenSearch は Cloud.Red の基盤の 1 つで、ログ、ステータス、統計情報を収集し、お客様の F5 BIG-IP システムの健全性を把握しやすくしています。

今後 NGINX 製品向けの機能を展開し、アプリケーション分析とセキュリティ分析にさらに踏み込んでいくなかでも、OpenSearch は [Cloud.Red](https://wtit.com/cloud-red/) プラットフォームの中核コンポーネントであり続けます。

## オープンソースとコミュニティ

WorldTech IT は、Open Distro の初期のバージョンから OpenSearch コミュニティに関わってきました。プロジェクトの立ち上げ当初から、制限の少ないライセンスで必要不可欠な機能を提供している点を高く評価しています。そのおかげで、他のソフトウェアスタックにあるような制約に縛られずに、テスト、構築、デプロイを進められました。

早い時期から、OpenSearch の新しいビルドのテストに参加し、コミュニティの一員として協力してきました。[フォーラム](https://forum.opensearch.org/)、[GitHub](https://github.com/opensearch-project/)、[コミュニティミーティング](https://opensearch.org/events/)など、プロジェクトに協力する手段が多く用意されていることにも感謝しています。

[Calyptia](https://calyptia.com/) のようなパートナーを含む、より広いコミュニティにも感謝しています。WorldTech IT は [Calyptia](https://calyptia.com/) と協力して、OpenSearch 向けの [Fluent Bit](https://fluentbit.io/) と [Fluentd](https://www.fluentd.org/) のテストと改善に取り組みました。この協力は現在も続いており、従来のツールから OpenSearch のエコシステムとの互換性が高いツールへの移行を後押ししています。

## WorldTech IT との協業

OpenSearch のプロジェクトでの協業に関心がある方や、F5 と NGINX の専門知識を求めている方は、[WorldTech IT のサイトからお問い合わせ](https://wtit.com/contact-us/)いただくか、[OpenSearch パートナーポータル](https://opensearch.org/partners/)からご連絡ください。
