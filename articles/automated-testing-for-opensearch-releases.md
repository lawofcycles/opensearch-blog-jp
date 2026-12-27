---
title: "[翻訳] OpenSearch リリースのテスト自動化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "testing", "jenkins", "ci"]
publication_name: "opensearch"
published: true
published_at: 2021-10-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/automated-testing-for-opensearch-releases/

OpenSearch は新しいバージョンを出すたびに、複数のプラットフォーム向けに多数の[ディストリビューション](https://opensearch.org/downloads.html)をリリースしています。ディストリビューションには、すべてのプラグインを含むデフォルトのディストリビューションと、プラグインを含まない min ディストリビューションの 2 種類があります。どちらも「リリース可能」と承認されるまでに、複数のチームによる厳格なテストを経ます。テストには、動作の正しさを検証する単体テストと統合テスト、以前のバージョンからアップグレードできることを確認する後方互換性テスト、性能特性を検証するストレステストが含まれます。これらのテストに合格したディストリビューションが、リリース可能として扱われます。

この厳格なテストによって、リリースの品質には十分な信頼が置けます。ただし、これまでのテストは手作業で行われており、手順もプラグインごとにばらばらでした。各プラグインのチームがディストリビューション上でテストを実行して自分のコンポーネントを検証し、手作業で承認を出していました。デフォルトのディストリビューションには数十の OpenSearch プラグインが含まれるため、テストの所要時間は長くなっていました。さらに、継続的な統合とテストの仕組みがなかったため、バグの発見が遅れ、リリースまでの時間がいっそう延びていました。自動テストフレームワークは、リリースディストリビューションを構成するすべてのコンポーネントでテスト手順を簡素化・標準化し、これらの問題を解決します。

仕組みは次のとおりです。新しいバンドルの準備ができると、[build-workflow](https://github.com/opensearch-project/opensearch-build/blob/1.1.0/bundle-workflow/README.md#build-from-source) ([こちらの記事](https://opensearch.org/blog/technical-post/2021/10/building-opensearch-1-1-distributions/)で説明しています) が、S3 上のバンドルを一意に識別する[入力パラメータ](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/jenkins/test/orchestrator/Jenkinsfile#L7-L9)を渡して `test-orchestrator-pipeline` を起動します。[test-orchestrator-pipeline](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/jenkins/test/orchestrator/Jenkinsfile) はテストワークフローを統括する [Jenkins パイプライン](https://www.jenkins.io/doc/book/pipeline/)で、`integ-test` (統合テスト)、`bwc-test` (後方互換性テスト)、`perf-test` (性能テスト) の 3 つのテストスイートを並列に実行します。各テストスイートは、それぞれの種類のテストを実行する [Jenkins パイプライン](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/jenkins/test/testsuite/Jenkinsfile)です。

build-workflow と同じく、これらのテストワークフローもマニフェストに基づいて動作します。[integ-test](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/src/run_integ_test.py) スイートは、バンドルマニフェストファイルを読み込んで、テスト対象のバンドルの種類と構成コンポーネントを特定します。続いて、バンドルの統合テストに必要な Maven の依存関係とビルド成果物をすべて S3 から取得します (これらは build-workflow の中でビルドされたもので、テストで再利用します)。依存関係を取得したら、[テストマニフェストファイル](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/src/test_workflow/config/test_manifest.yml)に定義されたコンポーネントごとのテスト設定に従って、ディストリビューション内の各コンポーネントの統合テストを実行します。[テスト設定](https://github.com/opensearch-project/opensearch-build/blob/3d332e568de32ea6c26b63eeec2590c01d159e35/bundle-workflow/src/test_workflow/config/test_manifest.yml#L6-L8)ごとに専用のローカルクラスターを新しく立ち上げ、テストが終わるとそのクラスターを破棄します。テストワークフローの完了後、テストとクラスターのログは S3 に公開されます。[bwc-test](https://github.com/opensearch-project/opensearch-build/blob/9bcb801f0124f09e5ad25d07a08f22b1c63b6c60/src/run_bwc_test.py) スイートは、`integ-test` スイートと同じ流れで後方互換性テストを実行します。現時点で後方互換性テストに対応しているのは OpenSearch 本体と anomaly-detection プラグインだけですが、対応プラグインを増やす[取り組みが進んでいます](https://github.com/opensearch-project/opensearch-build/issues/90)。`perf-test` スイートは、専用の外部クラスター上で Rally のトラックを使って性能テストを実行します。この部分は現在[開発中](https://github.com/opensearch-project/opensearch-build/issues/126)です。すべてのテストスイートが完了すると、通知ジョブが登録済みのすべてのチャンネルに通知を送ります。図 1 に、テストワークフローの各コンポーネントがどのように連携するかを示します。図 2 は、リリース候補ビルドに対して統合テストワークフローが生成したテストレポートの例です。

**図 1**: 自動テストワークフローの全体像

![](/images/automated-testing-for-opensearch-releases/d6f045697cbe.png)

**図 2**: `integ-test` ワークフローが生成したテストレポートの例。`with-security` はセキュリティプラグインを有効にしたテスト実行、`without-security` はセキュリティプラグインを有効にしないテスト実行を表します。

![](/images/automated-testing-for-opensearch-releases/f3034cf7a1b9.png)

このテスト自動化により、テスト結果がすぐに返ってきて問題を早い段階で見つけられるので、リリースプロセスが速くなります。また、テスト手順が標準化され、すべてのコンポーネントに厳格な品質管理が適用されます。コードはすべて[オープンソース](https://github.com/opensearch-project/opensearch-build)で公開しており、開発作業はこの[プロジェクトボード](https://github.com/opensearch-project/opensearch-build/projects/3)で管理しています。このシステムをより良く、誰にとってもより使いやすいものにするために、コメントやコントリビューションをお待ちしています。
