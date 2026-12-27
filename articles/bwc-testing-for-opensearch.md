---
title: "[翻訳] OpenSearch の後方互換性テスト"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "testing", "gradle", "ci"]
publication_name: "opensearch"
published: true
published_at: 2021-11-05
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/bwc-testing-for-opensearch/

後方互換性 (Backwards Compatibility、BWC) テストは、サポート対象の BWC バージョンから現在のバージョンへ安全にアップグレードできる経路をテストして確かめるためのものです。OpenSearch のフレームワークを使うと、サポート対象のすべての BWC バージョンに対して BWC テストを実行でき、バージョン間の安全なアップグレード経路を確保できます。このフレームワークはプラグインでも使えるように拡張されたので、プラグインは独自のフレームワークを個別に作らずに BWC テストを追加できるようになりました。本記事では、OpenSearch の後方互換性テストのフレームワークを詳しく説明します。

OpenSearch 1.1.0 は、本記事で説明するフレームワークを使って、バージョン 7.10.2 と 1.0.0 との後方互換性をテストしました。

## フレームワーク

BWC テストの基本的な考え方として、このフレームワークはまずサポート対象の BWC バージョンでテストクラスターを起動し、次にノードを現在のバージョンにアップグレードして、アップグレード後のさまざまな機能をテストします。これにより、バージョン間でコードの互換性があるかをテストできます。

## テストクラスターのセットアップ

テストクラスターは [`opensearch.testclusters`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/TestClustersPlugin.java) Gradle プラグインで利用できます。クラスターは [`OpenSearchCluster`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java) のインスタンスで、ノードのリストを持ちます。各ノードは [`OpenSearchNode`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchNode.java) クラスのインスタンスで、このクラスがノードの起動、停止、再起動、アップグレード、プラグインのインストールなどのメソッドを提供します。ノードのバージョンは、`testclusters` にバージョンのリストを渡して設定します。ノードを新しいバージョンにアップグレードするには、対象の `testcluster` の [`nextNodeToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L412) メソッドを使います。クラスター内の全ノードをまとめてアップグレードする場合は [`goToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L392) メソッドを使います。

```groovy
testClusters {
    "mycluster" {
        versions = ["7.10.2", project.version]
        numberOfNodes = 4
    }
}
```

上は `testcluster` の初期化の例です。この `testcluster` は `mycluster` という名前で、ノードを 4 台持ちます。バージョンは 2 つ指定しており、ノードの起動時には 1 つ目のバージョンがデフォルトでインストールされます。その後、上で説明したメソッドを使って次のバージョンにアップグレードします。

## BWC テストの種類

OpenSearch の BWC テストはすべて `qa` モジュールにあります。BWC テストには以下の種類があります。

- **Mixed Cluster (混在クラスター):** サポート対象の BWC バージョンのノード複数台でテストクラスターを起動し、[`nextNodeToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L412) メソッドで 1 台のノードだけを現在の OpenSearch バージョンにアップグレードします。その結果、一部のノードが古いバージョンのまま残ったクラスターになります。古いクラスターと、新たにできた混在クラスターのそれぞれに対して対応するテストを実行し、混在クラスターへのアップグレード経路のテストを自動化します。
  - 場所: `qa/mixed-cluster`
  - 実行方法: `./gradlew :qa:mixed-cluster:vM.N.b#mixedClusterTest`
- **Rolling Upgrade (ローリングアップグレード):** サポート対象の BWC バージョンのノード複数台でテストクラスターを起動し、`nextNodeToNextVersion` メソッドでノードを 1 台ずつ新しい OpenSearch バージョンにアップグレードします。順番にアップグレードした結果、全ノードがアップグレード済みのクラスターになります。古いクラスターに対してテストを実行し、さらに各ノードのアップグレード後にもテストを実行します。
  - 場所: `qa/rolling-upgrade`
  - 実行方法: `./gradlew :qa:rolling-upgrade:vM.N.b#upgradedClusterTest`
- **Full Cluster Restart (クラスター全体の再起動):** サポート対象の BWC バージョンのノード複数台でテストクラスターを起動し、[`goToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L392) メソッドで全ノードをアップグレードします。再起動によって、全ノードがアップグレード済みのクラスターになります。古いクラスターとアップグレード後のクラスターのそれぞれに対して、対応するテストを実行します。
  - 場所: `qa/full-cluster-restart`
  - 実行方法: `./gradlew :qa:full-cluster-restart:vM.N.b#upgradedClusterTest`
- **Snapshot Upgrade (スナップショットのアップグレード):** 古いバージョンと新しいバージョンのテストクラスターを 1 つずつ作成し、クラスター間でスナップショットを復元できるかをテストします。各ステップでは、リポジトリとスナップショットの作成、およびスナップショットの復元をテストします。
  - 場所: `qa/repository-multi-version`
  - 実行方法: `./gradlew :qa:repository-multi-version:vM.N.b#Step4NewClusterTest`

OpenSearch の後方互換性テストは、7.10.0 から現在のプロジェクトバージョンまでの範囲のバージョンに対して実行できます。

後方互換性テストをすべて実行するには、`./gradlew bwcTest` を実行します。

特定のバージョンだけをテストすることもできます。たとえばバージョン 7.10.2 との後方互換性をテストするには、`./gradlew v7.10.2#bwcTest` を実行します。

## プラグインの BWC テスト

さまざまなアップグレード経路のテスト自動化を進める取り組みの一環として、OpenSearch の BWC フレームワークをプラグインでも使えるように拡張しました。プラグインは OpenSearch の `testclusters` プラグインを使ってテストクラスターをセットアップし、クラスターのノードにインストールするプラグインを指定できます。

```groovy
testClusters {
    "mycluster" {
        versions = ["7.10.2", project.version]
        numberOfNodes = 4
        plugin(provider(new Callable<RegularFile>(){
            @Override
            RegularFile call() throws Exception {
                return new RegularFile() {
                    @Override
                    File getAsFile() {
                        return fileTree("`src/test/resources/org/opensearch/ad/bwc/anomaly-detection`/1.13.0.0/").getSingleFile()
                    }
                }
            }
        }))
    }
}
```

上の[例](https://github.com/opensearch-project/anomaly-detection/blob/44baa818f8cdc7bc44e98781c3716b98a83b2986/build.gradle)では、テストクラスターは 4 台のノードで構成されます。各ノードはバージョン `7.10.2` で起動し、全ノードに `anomaly-detection` プラグインの BWC バージョン `1.13.0.0` がインストールされます。anomaly-detection の後方互換性テストでは、バージョン 7.10.2 にプラグイン 1.13.0.0 を入れたテストクラスターから、バージョン 1.1.0 にプラグイン 1.1.0.0 を入れたテストクラスターへのアップグレードをテストします。

プラグインの BWC テストでは、混在クラスター、ローリングアップグレード、クラスター全体の再起動によるアップグレードのシナリオをサポートしています。クラスター内のノードは、テストクラスターの以下のメソッドでアップグレードできます。ノードを 1 台ずつアップグレードするには [`upgradeNodeAndPluginToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L417) を、全ノードを同時にアップグレードするには [`upgradeAllNodesAndPluginsToNextVersion`](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/buildSrc/src/main/java/org/opensearch/gradle/testclusters/OpenSearchCluster.java#L399) を使います。各ステップに対応するテストは、上で説明したのと同じように、アップグレードのシナリオごとに実行するよう設定できます。

## まとめ

後方互換性、特にプラグインの後方互換性は、安全なアップグレード経路を確かめるのに手作業のテストが必要だったため、リリースのたびに大きな懸念事項になっていました。拡張された BWC フレームワークにより、プラグインは自前で BWC テストを実装できるようになり、手作業が不要になりました。現在、OpenSearch のすべてのプルリクエストで BWC テストが実行され、すべての変更が後方互換性の基準を満たしていることを確認しています。CI の実行例は [`anomaly-detection CI run`](https://github.com/opensearch-project/anomaly-detection/runs/4083627403) を参照してください。

BWC テストの詳細は、[OpenSearch/TESTING.md](https://github.com/opensearch-project/OpenSearch/blob/f54cc382d53f76b4edefc919cc69192dee456b33/TESTING.md#testing-backwards-compatibility) と [opensearch-plugins/TESTING.md](https://github.com/opensearch-project/opensearch-plugins/blob/b606c9e17163311ce2dee05a7a5d6f557e5fc197/TESTING.md#backwards-compatibility-testing) を参照してください。

本記事が後方互換性フレームワークを理解する助けになればと思います。私たちは OpenSearch の後方互換性テストの自動化に引き続き取り組んでいます。[opensearch-project/opensearch-build#90](https://github.com/opensearch-project/opensearch-build/issues/90) の一環として構築中のリリース自動化では、リリースプロセスの中で OpenSearch の BWC テストを実行しています。今後は、すべてのプラグインへの BWC テストの追加 ([opensearch-project/opensearch-plugins#77](https://github.com/opensearch-project/opensearch-plugins/issues/77))、プラグインの BWC テスト実行の自動化、リリースプロセスでのバンドル全体の BWC テスト実行に取り組んでいます。今後の予定は [opensearch-project/opensearch-build#90](https://github.com/opensearch-project/opensearch-build/issues/90) を参照してください。
