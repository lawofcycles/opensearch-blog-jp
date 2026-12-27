---
title: "[翻訳] OpenSearch プラグインの zip が Maven リポジトリで公開されるようになりました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "maven", "gradle", "java"]
publication_name: "opensearch"
published: true
published_at: 2022-08-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-plugin-zips-now-in-maven-repo/

OpenSearch `2.1.0` のリリースから、OpenSearch プラグインの zip は署名付きで Apache Maven のセントラル [リポジトリ](https://repo1.maven.org/maven2/org/opensearch/plugin/) に公開されるようになりました。[リリース版の zip](https://repo1.maven.org/maven2/org/opensearch/plugin/) と [スナップショット版の zip](https://aws.oss.sonatype.org/content/repositories/snapshots/org/opensearch/plugin/) の Maven リポジトリ URL を使えば、OpenSearch プラグインの zip を、他のプラグインをビルドするための依存関係として利用したり、OpenSearch クラスタ用の単体のコンポーネントとして取得したりできます。

## 背景

OpenSearch 2.1 より前は、依存関係として使うプラグインの zip を実行時に動的にダウンロードできませんでした。プラグインの zip が、バージョン管理された Maven の仕組みに含まれていなかったためです。プラグインをダウンロードする手段は、各プラグインの Java の jar を Maven 座標 (Maven coordinates) で取得する方法しかありませんでした。そのため、OpenSearch のプラグイン構成を細かく制御したいユーザーは、バージョン管理されたより信頼できるプラグインではなく、開発者のデスクトップ上でビルドしたプラグインの zip を依存関係として使わざるを得ませんでした。

さらに、プラグインを依存関係として使えるようにするために、ローカルでビルドした各 zip がプラグインのリポジトリを探しに行ってプラグインの存在を確認する必要がありました。このため、zip を使う OpenSearch のビルドプロセスに対して実行したテストは正確ではありませんでした。キャッシュの仕組みを通じてプラグインの zip を独立したコンポーネントとして使うことはできず、コミュニティにとってこうした制約は大きな課題でした。

## Maven を使うメリット

Maven により、プラグインの zip を次の方法で取得できるようになりました。

- 各プラグインの Maven 座標を使って、プラグインを直接ダウンロードする。
- Maven のセントラルリポジトリからクリック操作でダウンロードし、後でローカルの Maven リポジトリにキャッシュする。
- 同じ Maven の `groupID` である [org.opensearch.plugin](https://aws.oss.sonatype.org/content/repositories/snapshots/org/opensearch/plugin/) で、開発中の `SNAPSHOT` バージョンを取得する。

Maven 経由で OpenSearch プラグインの zip を使うと、次のメリットがあります。

- Maven のセントラルリポジトリにあるプラグインの zip には、`.asc`、`.md5`、`.sha1`、`.sha256`、`.sha512` の各拡張子の署名ファイルがすでに付いています。
- 正しい `groupID`、`artifactID`、`version` を指定すれば zip を取得できるので、`src/` 配下に zip をチェックインする必要がなくなります。
- テストや継続的インテグレーション (CI) のワークフローは、手動でダウンロードしなくても、Maven リポジトリの zip に対して直接実行できます。

## Gradle による zip の Maven への公開

OpenSearch は、カスタムの Gradle プラグイン `opensearch.pluginzip` を使ってプラグインの zip を公開しています。OpenSearch 2.1 では、OpenSearch の Gradle に対応したすべてのプラグインに、新しいタスク `publishPluginZipPublicationToZipStagingRepository` が追加されます。このタスクは、次の作業をすべてユーザーに代わって行います。

- 配布用のプラグインの zip を特定する。
- Maven 座標を設定する。
- POM ファイルを生成する。
- ユーザーが指定した POM のフィールドを反映する。
- zip を Maven リポジトリに公開する。

OpenSearch プラグインの内部の仕組みについて詳しくは、[opensearch-plugins リポジトリ](https://github.com/opensearch-project/opensearch-plugins/blob/main/BUILDING.md#opensearchpluginzip) を参照してください。

![生成したプラグインの zip を Maven に公開するワークフロー](/images/opensearch-plugin-zips-now-in-maven-repo/9e777957ad70.png)
*図 1: 生成したプラグインの zip を Maven に公開するワークフロー*

## プラグインの zip を利用する

プラグインの zip は、次の 3 通りの方法で取得できます。

**Maven CLI を使う**

Maven のセントラルリポジトリから取得する場合。

```bash
mvn org.apache.maven.plugins:maven-dependency-plugin:2.1:get -DrepoUrl=https://repo1.maven.org/maven2 -Dartifact=org.opensearch.plugin:opensearch-job-scheduler:2.1.0.0:zip
```

スナップショット用の Maven リポジトリから取得する場合。

```bash
mvn org.apache.maven.plugins:maven-dependency-plugin:2.1:get -DrepoUrl=https://aws.oss.sonatype.org/content/repositories/snapshots -Dartifact=org.opensearch.plugin:opensearch-job-scheduler:2.1.0.0-SNAPSHOT:zip
```

**Gradle プロジェクト: build.gradle ファイルを使う**

```groovy:build.gradle
dependencies {
    classpath "org.opensearch.plugin:opensearch-job-scheduler:2.1.0.0@zip"
    classpath "org.opensearch.plugin:opensearch-knn:2.1.0.0@zip"
}
```

**Maven プロジェクト: pom.xml ファイルを使う**

```xml:pom.xml
<dependencies>
        <dependency>
            <groupId>org.opensearch.plugin</groupId>
            <artifactId>opensearch-job-scheduler</artifactId>
            <version>2.1.0.0</version>
            <packaging>zip</packaging>
        </dependency>
</dependencies>
```
