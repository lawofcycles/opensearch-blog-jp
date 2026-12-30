---
title: "[翻訳] OpenSearch の自動ビルドシステムを公開しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "jenkins", "cicd", "awscdk"]
publication_name: "opensearch"
published: true
published_at: 2022-10-24
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/public-jenkins/

OpenSearch Project は [OpenSearch 2.3.0](https://opensearch.org/blog/releases/2022/09/opensearch-2-3-is-ready-for-download/) のリリースにあわせて、公開ディストリビューションのライフサイクル全体を支えるビルド、テスト、リリースの自動化基盤を稼働させました。PR のマージごとに実行される OpenSearch の Gradle check ワークフローも、この公開基盤に移行しています。コミュニティのメンバーは [ビルド基盤](https://build.ci.opensearch.org/) にアクセスしてログを確認できるので、自分のワークフローが今どういう状態にあるかを把握したり、必要に応じて実行状況を監視したりできます。

このビルドシステムは継続的インテグレーションと継続的デプロイ (CI/CD) のシステムとして動作します。ディストリビューションのビルドを生成し、ビルドごとに統合テスト、後方互換性テスト、パフォーマンステストを自動で実行します。さらに、成果物を Docker、Amazon Simple Storage Service (Amazon S3)、Amazon CloudFront、Maven などの配布先チャネルへ自動で公開します。プラグイン開発者は、ディストリビューションの入力マニフェストファイルにコンポーネントを追加すれば、自分のプラグインの成果物を OpenSearch ディストリビューションに組み込めます。組み込むプラグインについては、GitHub リポジトリの URL、ビルド対象のブランチ、プラグインが対応するプラットフォーム、そのコンポーネントに対して実行するチェック (バージョンチェックや依存関係チェックなど) といった情報を記述する必要があります。マニフェストへのプラグインの追加方法は [例](https://github.com/opensearch-project/opensearch-build/blob/main/manifests/1.3.0/opensearch-1.3.0.yml#L29-L34) を参照してください。ビルドプロセス全体は、このファイルの情報をもとに成果物のビルド、組み立て、テストを行い、対応する配布先に公開します。

ビルドシステムは AWS Cloud Development Kit (AWS CDK) を使った Infrastructure as Code (IaC) でデプロイしています。ビルド基盤は [opensearch-ci](https://github.com/opensearch-project/opensearch-ci) リポジトリをソースとしており、完全に再現できます。この基盤を再現する手順は [opensearch-ci](https://github.com/opensearch-project/opensearch-ci) リポジトリの [readme.md](https://github.com/opensearch-project/opensearch-ci/blob/main/README.md) に記載しています。外部のコントリビューターも、今後の機能強化、バグ修正、新機能について [この](https://github.com/opensearch-project/opensearch-ci) GitHub リポジトリに pull request を作成することで、ビルドのエコシステムに貢献できます。

## 背景

これまでは、テストとビルドの基盤を構築するのは手間のかかる作業で、変更や更新のたびに多くの手作業と開発工数が必要でした。また、成果物のビルドとリリースに使う基盤には再現性がなく、ビルドプロセスの中身がほとんど見えないため、各チームはビルドの状況を追うのに苦労していました。その結果、リリースのたびに、成果物のビルド、テスト、デバッグのやり方が開発チームごとに食い違っていました。

手作業のプロセスのもとでは、開発チームが手作業のビルド手順をなぞる自動ビルドの仕組みを自前で作り、所有し、保守する必要もありました。新しいシステムは、OpenSearch ディストリビューションのビルドに使う DevOps スタックの作成、管理、保守、監視に関わる手作業をすべて自動化し、再現性を高めるとともに、開発とリリースのスピードを上げます。

### OpenSearch の CI/CD 基盤の設計

図 1 に CI システムのアーキテクチャの概要を示します。

![](/images/public-jenkins/1734160d4ca1.png)
*図 1: Jenkins 基盤の概要*

### Jenkins ワークフローの概要

すべてのワークフローは [GitHub リポジトリ](https://github.com/opensearch-project/opensearch-build/tree/main/jenkins) にあるソース管理されたコードで管理しています。

- [Distribution-build-opensearch](https://build.ci.opensearch.org/job/distribution-build-opensearch/): OpenSearch とその関連プラグインの成果物を、ワンクリックで clone、ビルド、組み立て、保存するための一体型パイプラインです。現在は Linux の tarball と Linux の RPM の成果物に対応しています。MacOS の tarball と Windows の zip にも対応を進めています。
- [Distribution-build-opensearch-dashboards](https://build.ci.opensearch.org/job/distribution-build-opensearch-dashboards/): OpenSearch Dashboards とその関連プラグインの成果物を、ワンクリックで clone、ビルド、組み立て、保存するための一体型パイプラインです。現在は Linux の tarball と Linux の RPM の成果物に対応しています。MacOS の tarball と Windows の zip にも対応を進めています。
- [Check-for-build](https://build.ci.opensearch.org/job/check-for-build/): opensearch-project の各リポジトリの最新の変更やコミットを定期的に確認し、上記の distribution-build ワークフローを起動します。
- [Integ-test](https://build.ci.opensearch.org/job/integ-test/): OpenSearch プラグインの統合テストを起動して実行します。
- [Integ-test-opensearch-dashboards](https://build.ci.opensearch.org/job/integ-test-opensearch-dashboards/): OpenSearch Dashboards プラグインの統合テストを起動して実行します。
- [Distribution-promote-artifacts](https://build.ci.opensearch.org/job/distribution-promote-artifacts/): OpenSearch と OpenSearch Dashboards の成果物 (Linux の tarball と Linux の RPM を含む) を staging から取得して署名し、production に push するワンクリックのワークフローです。
- [Docker-build](https://build.ci.opensearch.org/job/docker-build/): CI ランナー用の Docker イメージと、OpenSearch、OpenSearch Dashboards などの Docker イメージの両方をビルドするワークフローです。
- [Docker-copy](https://build.ci.opensearch.org/job/docker-copy/): リポジトリ間で Docker イメージをコピーするワークフローで、[Docker-promotion](https://build.ci.opensearch.org/job/docker-promotion/) ワークフローの土台になっています。
- [Docker-promotion](https://build.ci.opensearch.org/job/docker-promotion/): staging のレジストリにある Docker イメージを、production の Docker Hub と Amazon Elastic Container Registry (Amazon ECR) の両方に昇格させるワークフローです。
- [Whitesource-scan](https://build.ci.opensearch.org/job/whitesource-scan/): whitesource/Mend のツールチェーンを使って CVE スキャンを毎日起動するワークフローです。
- [Gradle-check](https://build.ci.opensearch.org/job/gradle-check/): OpenSearch リポジトリの PR チェックを担う、処理の重い Gradle check ワークフローです。

## メリット

ビルド、テスト、リリースの各ステップを手作業で実行すると時間がかかります。各ビルドの実行、監視、結果報告に多くの手間がかかり、人為的なミスも起きます。毎時ビルドや nightly ビルドのように頻繁にビルドする場合、このやり方は続けられず、規模も広げられません。今回強化したディストリビューション生成システムは、ディストリビューションの成果物のビルド、テスト、公開に必要なステップを自動化し、決まった間隔で実行することで、こうした課題を解消します。自動化によって、問題や不足、阻害要因が早い段階で見つかるだけでなく、ビルドを短い間隔で生成できるので開発のスピードも上がります。ディストリビューションのビルド生成にかかる手作業が少なくなるため、リソースの取り合いも減ります。これにより、メジャー、マイナー、パッチの各バージョンを、すばやく、頻繁に、予定どおりにリリースできます。

ビルド、テスト、リリースの基盤が公開されたことで、コミュニティは OpenSearch と OpenSearch Dashboards のディストリビューションをビルドする基盤とワークフローにアクセスし、内容を確認し、貢献できるようになりました。***anonymous*** ロールのユーザーとして、OpenSearch と OpenSearch Dashboards のワークフローに関するすべてのジョブ、ログ、パッケージ化された成果物、Gradle check を閲覧できます。

## まとめ

このプロジェクトの主な目的は、OpenSearch のビルド基盤の再現性と透明性を高めることです。OpenSearch Project が使っているビルド、リリース、テストの基盤は、IaC で基盤を再現する [readme.md](https://github.com/opensearch-project/opensearch-ci/blob/main/README.md) の手順に従えば簡単に再現できます。コントリビューターは [opensearch-ci](https://github.com/opensearch-project/opensearch-ci) リポジトリに pull request を送ることで、この基盤に貢献できるようになりました。また、この基盤上にデプロイされたビルド、リリース、テストのワークフローにも、[opensearch-build](https://github.com/opensearch-project/opensearch-build) リポジトリに pull request を送ることで貢献できます。詳しくは [Getting Started ページ](https://github.com/opensearch-project/opensearch-ci#getting-started) を参照してください。問題を見つけた場合や質問がある場合は、GitHub で [issue](https://github.com/opensearch-project/opensearch-ci/issues) を作成するか、[フォーラム](https://forum.opensearch.org/c/build/12) で質問してください。
