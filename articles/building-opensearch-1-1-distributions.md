---
title: "[翻訳] OpenSearch 1.1 ディストリビューションのビルド自動化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "jenkins", "ci", "build"]
publication_name: "opensearch"
published: true
published_at: 2021-10-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/building-opensearch-1-1-distributions/

Open Distro for Elasticsearch は、オープンソースの Elasticsearch と十数個のオープンソースプラグインをまとめたパッケージでした。Open Distro のリリースプロセスでは、まず Elasticsearch OSS の安定版を選び、すべてのプラグインのバージョン番号を上げてから開発サイクルに入っていました。プラグインのバージョンは `-SNAPSHOT` から `-beta`、`-rc` を経て、最終的にリリース版になります。

この方法は [OpenSearch のフォーク](https://aws.amazon.com/blogs/opensource/introducing-opensearch/)までは問題なく機能していました。フォークにあたり、OpenSearch はローンチ時点で 2 つのディストリビューションを提供することになりました。1 つは十数個のプラグインを含むフルディストリビューションで、もう 1 つはプラグインを含まない最小構成のディストリビューションです。ほとんどのユーザーは、すべてが揃っていて十分にテストされたディストリビューションを求めるか、各パーツを好みに合わせて自分で組み合わせるかのどちらかだったので、この方針は理にかなっていました。

OpenSearch 1.0 のフルディストリビューションは Open Distro と似ていましたが、大きな違いが 1 つありました。Elasticsearch OSS をフォークした OpenSearch 本体を、プラグインと並行して開発していた点です。その結果、OpenSearch と OpenSearch Dashboards の完全なディストリビューションは、実質的に複数の GitHub リポジトリにまたがる 2 つのモノリスになりました。OpenSearch を例に取ると、[OpenSearch](https://github.com/opensearch-project/OpenSearch)、[common-utils](https://github.com/opensearch-project/common-utils)、[job-scheduler](https://github.com/opensearch-project/job-scheduler) などの依存関係を安定させたまま、すべての構成要素を同時に開発することはできませんでした。

[OpenSearch 1.1](https://opensearch.org/versions/opensearch-1-1-0.html) からは、ディストリビューション全体をソースから一貫してビルドしています。ビルド全体は[この Jenkinsfile](https://github.com/opensearch-project/opensearch-build/tree/1.1.0/bundle-workflow/Jenkinsfile) が制御し、[マニフェストベースのワークフロー](https://github.com/opensearch-project/opensearch-build/blob/main/README.md#building-and-testing-an-opensearch-distribution)を呼び出します。x64 と arm64 の CPU アーキテクチャ向けに、リリースビルドとスナップショットビルドをそれぞれ以下の手順で実行します。

1. GitHub にコミットされた[入力マニフェスト](https://github.com/opensearch-project/opensearch-build/blob/opensearch-1.1.0/manifests/1.1.0/opensearch-1.1.0.yml)をもとに、すべてのコンポーネントをソースからビルドし、ビルドマニフェストを生成します。
   ```
   bundle-workflow/build.sh manifests/1.1.0/opensearch-1.1.0.yml
   ```
2. [前の手順で生成したビルドマニフェスト](https://ci.opensearch.org/ci/dbc/builds/1.1.0/405/x64/manifest.yml)を使って、ディストリビューションを組み立てます。
   ```
   bundle-workflow/assemble.sh artifacts/manifest.yml
   ```

成果物は [ci.opensearch.org に公開します](https://github.com/opensearch-project/opensearch-build/tree/1.1.0/bundle-workflow/Jenkinsfile#L129)。例として、OpenSearch 1.1 にあたるビルド #405 の [x64 ビルドマニフェスト](https://ci.opensearch.org/ci/dbc/builds/1.1.0/405/x64/manifest.yml)と[ディストリビューションマニフェスト](https://ci.opensearch.org/ci/dbc/bundles/1.1.0/405/x64/manifest.yml)があります。後者を見ると、[opensearch-1.1.0-linux-x64.tar.gz](https://ci.opensearch.org/ci/dbc/bundles/1.1.0/405/x64/opensearch-1.1.0-linux-x64.tar.gz) と [opensearch-min-1.1.0-linux-x64.tar.gz](https://ci.opensearch.org/ci/dbc/builds/1.1.0/405/x64/bundle/opensearch-min-1.1.0-linux-x64.tar.gz) へのリンクが含まれています。これらは日次 CI の出力で、署名もテストもされていないため、本番環境では使わないでください。

これと並行して、スナップショットワークフローが `-SNAPSHOT` の Maven 成果物を[ビルド](https://github.com/opensearch-project/opensearch-build/blob/1.1.0/bundle-workflow/Jenkinsfile#L47)し、[aws.oss.sonatype.org](https://aws.oss.sonatype.org/content/repositories/snapshots/org/opensearch/) に[公開](https://github.com/opensearch-project/opensearch-build/blob/1.1.0/publish/publish-snapshot.sh)します。

ビルドのたびに[テストワークフロー](https://github.com/opensearch-project/opensearch-build/tree/1.1.0/bundle-workflow/README.md#test-the-bundle)を実行します。テストワークフローは統合テスト、後方互換性テスト、性能テストで構成されています。[テストオーケストレーターパイプライン](https://github.com/opensearch-project/opensearch-build/blob/1.1.0/bundle-workflow/src/test_workflow/README.md)については、今後の記事で取り上げる予定です。

テストに合格した成果物は、署名したうえでリリースに昇格させます。署名ステップでは、ビルドステップで作成したマニフェストファイルを読み込み、そこに含まれるすべてのコンポーネントの成果物に[署名](https://github.com/opensearch-project/opensearch-build/tree/1.1.0/bundle-workflow#sign-artifacts)します。パッケージは opensearch.org に手作業でアップロードし、Maven 成果物は[ステージングを経て](https://github.com/opensearch-project/opensearch-build/blob/1.1.0/publish/stage-maven-release.sh) [Maven Central](https://repo1.maven.org/maven2/org/opensearch/) に昇格させます。

OpenSearch 1.1 の完全なディストリビューションのビルド手順を手元で再現するための簡単なチートシートを以下に示します。一部のコンポーネントをコンパイルするには、`maven` や `cmake` などの追加ツールが必要です。

```bash
git clone https://github.com/opensearch-project/opensearch-build
cd opensearch-build
git checkout 1.1.0
./bundle-workflow/build.sh manifests/opensearch-1.1.0.yml
./bundle-workflow/assemble.sh manifests/opensearch-1.1.0.yml
```

この仕組みは 1.2 で OpenSearch Dashboards にも使う予定です。詳細は [opensearch-build#158](https://github.com/opensearch-project/opensearch-build/issues/158) を参照してください。

署名プロセスは当面、既存の署名システムを使い続けます。ジョブもすべて非公開の Jenkins 環境で実行しています。これは純粋に歴史的な経緯によるものです。AWS の OpenSearch チームは、AWS が調達・管理する高価なハードウェアを大量に使っています (例えば、私は開発に c5.18xlarge インスタンスを使っています)。現在、Jenkins インスタンスの公開、その CDK 構成のオープンソース化、残りのツールすべてのオープンソース化を進めています。

ここで説明したビルドプロセスは、個々のコンポーネントの開発と並行して動いています。変わり続ける依存関係に合わせてコードを書くのは常に難しく、私たちはこれらのシステムの長期的なあり方を検討し始めています。モノリスを分解したり、プラグインが互換性マトリクスを宣言できるようにしたりと、やりたいことは他にもたくさんあります。それまでの間、[opensearch-build のスクリプト](https://github.com/opensearch-project/opensearch-build/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)へのコントリビューションを通じて Python のスキルを磨きたい方を歓迎します。また、OpenSearch と OpenSearch Dashboards を各 OS 固有の配布の仕組みに対応させる作業にも協力者を募集しています。例えば [Windows](https://github.com/opensearch-project/opensearch-build/issues/33) 対応は、[コミュニティによる FreeBSD への移植](https://github.com/opensearch-project/opensearch-build/issues/101)と同じような形で進められるとありがたいです。
