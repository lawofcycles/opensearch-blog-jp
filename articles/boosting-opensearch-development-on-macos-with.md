---
title: "[翻訳] Apple シリコン搭載の Mac で OpenSearch の開発ワークフローを効率化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "macos", "applesilicon", "opensearchdashboards"]
publication_name: "opensearch"
published: true
published_at: 2024-10-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/boosting-opensearch-development-on-macos-with-apple-silicon/

OpenSearch は Apache 2.0 ライセンスのオープンソースプロジェクトで、世界中のユーザーからなる活発なコミュニティに支えられています。オープンであり続け、成長していくという方針のもと、OpenSearch は先日、[Linux Foundation](https://www.linuxfoundation.org/) のもとでコミュニティ主導で運営される、新設の [OpenSearch Software Foundation](https://foundation.opensearch.org/) に参加しました。この移行をきっかけに、対応するプラットフォームとアーキテクチャを広げ、特に macOS ARM64 マシンを使う開発者の開発環境を改善できるようになりました。これまでは、OpenSearch クラスターを立ち上げて統合テストを実行するには Linux 環境か Docker コンテナが必要で、そのぶん手順が複雑になり、手間もかかっていました。現在は Linux 環境や Docker コンテナを用意せずに、OpenSearch のプラグインを macOS 上で直接実行・テストできるので、作業の流れが単純になり、開発にかかる時間も短くなります。

macOS ARM64 マシン向けにビルドした OpenSearch core のスナップショット tarball を公開しました。これらのマシン、特に Apple シリコンを搭載した最新の Mac で開発している方は、ぜひ試してみてください。

本記事では、新しいスナップショットの入手方法と、それを使って OpenSearch と OpenSearch Dashboards の開発ワークフローを効率化する方法を説明します。

## 前提条件

本記事で紹介する成果物は、[Apple シリコンを搭載した Mac](https://support.apple.com/en-us/116943) (ARM64 アーキテクチャ) で使用できます。Intel プロセッサを搭載した旧モデルでは、[macOS X64 ホスト向けの OpenSearch core スナップショット](https://github.com/opensearch-project/opensearch-build/issues/2216)を使用できます。

## 成果物をダウンロードして OpenSearch クラスターを起動する

tarball は以下のリンクからダウンロードできます。

- [1.3.19 のスナップショット](https://artifacts.opensearch.org/snapshots/core/opensearch/1.3.19-SNAPSHOT/opensearch-min-1.3.19-SNAPSHOT-darwin-arm64-latest.tar.gz)
- [2.16.0 のスナップショット](https://artifacts.opensearch.org/snapshots/core/opensearch/2.16.0-SNAPSHOT/opensearch-min-2.16.0-SNAPSHOT-darwin-arm64-latest.tar.gz)
- [3.0.0 のスナップショット](https://artifacts.opensearch.org/snapshots/core/opensearch/3.0.0-SNAPSHOT/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz)

パイプラインは、新しいバージョンの成果物ができるたびに公開するよう設定しています。

クラスターを起動するには、以下のコマンドを実行します。

```bash
# 3.0.0 の core スナップショットをダウンロード
wget https://artifacts.opensearch.org/snapshots/core/opensearch/3.0.0-SNAPSHOT/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz

# tarball を展開
tar -xzvf opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz

# クラスターを起動
cd opensearch-3.0.0-SNAPSHOT
./bin/opensearch
```

クラスターが起動したら、試しに API を呼び出して、クラスターが動作していることを確認します。

```bash
curl http://localhost:9200
```

以下のようなレスポンスが返ります。

```json
{
  "name" : "macos-arm64-host",
  "cluster_name" : "opensearch",
  "cluster_uuid" : "hOcgbBtrTU-yy48nSvRj5Q",
  "version" : {
    "distribution" : "opensearch",
    "number" : "3.0.0-SNAPSHOT",
    "build_type" : "tar",
    "build_hash" : "3db252541cc843eb405c6dbb7c42712d3d612146",
    "build_date" : "2024-08-12T01:52:54.244207Z",
    "build_snapshot" : true,
    "lucene_version" : "9.12.0",
    "minimum_wire_compatibility_version" : "2.17.0",
    "minimum_index_compatibility_version" : "2.0.0"
  },
  "tagline" : "The OpenSearch Project: https://opensearch.org/"
}
```

## OpenSearch プラグインの統合テストを実行する

OpenSearch プラグインの統合テストは以下の手順で実行します。この例では、M1 MacBook で [OpenSearch Alerting プラグイン](https://github.com/opensearch-project/alerting)のテストを実行します。

alerting リポジトリをクローンし、リポジトリのルートに移動します。

```bash
git clone https://github.com/opensearch-project/alerting.git
cd alerting
```

まず、macOS ARM64 向けの core スナップショットがない古いバージョンの OpenSearch (この例では 2.14.0) で統合テストを実行してみます。

```bash
# 2.14 をチェックアウト
git checkout 2.14

# 統合テストを実行
./gradlew integTest
```

テストは以下のエラーで失敗します。

```text
> Task :alerting:integTest FAILED

FAILURE: Build failed with an exception.

* What went wrong:
Execution failed for task ':alerting:integTest'.
> Could not resolve all files for configuration ':alerting:opensearch_distro_extracted_testclusters-alerting-integTest-0-2.14.0-SNAPSHOT-'.
   > Could not resolve opensearch-distribution-snapshot:opensearch:2.14.0-SNAPSHOT.
     Required by:
         project :alerting
      > Could not resolve opensearch-distribution-snapshot:opensearch:2.14.0-SNAPSHOT.
         > Could not get resource 'https://artifacts.opensearch.org/snapshots/core/opensearch/2.14.0-SNAPSHOT/opensearch-min-2.14.0-SNAPSHOT-darwin-arm64-latest.tar.gz'.
            > Could not HEAD 'https://artifacts.opensearch.org/snapshots/core/opensearch/2.14.0-SNAPSHOT/opensearch-min-2.14.0-SNAPSHOT-darwin-arm64-latest.tar.gz'. Received status code 403 from server: Forbidden

* Try:
> Run with --stacktrace option to get the stack trace.
> Run with --info or --debug option to get more log output.
> Run with --scan to get full insights.
> Get more help at https://help.gradle.org.

Deprecated Gradle features were used in this build, making it incompatible with Gradle 9.0.

You can use '--warning-mode all' to show the individual deprecation warnings and determine if they come from your own scripts or plugins.

For more on this, please refer to https://docs.gradle.org/8.5/userguide/command_line_interface.html#sec:command_line_warnings in the Gradle documentation.

BUILD FAILED in 1m 31s
14 actionable tasks: 13 executed, 1 up-to-date
```

次に、macOS ARM64 向けのスナップショットがある 2.16.0 に切り替えて、もう一度実行します。

```bash
# 2.16 をチェックアウト
git checkout 2.16

# 統合テストを実行
./gradlew integTest
```

今度は統合テストが実行されます。

```text
> Task :alerting:integTest
<===========--> 88% EXECUTING [1m 15s]
> :alerting:compileTestKotlin
> :alerting-sample-remote-monitor-plugin:integTest 
  > Resolve files of :alerting-sample-remote-monitor-plugin:opensearch_distro_extracted_testclusters-alerting-sample-remote-monitor-plugin-integTest-0-2.16.0-SNAPSHOT- 
  > opensearch-min-2.16.0-SNAPSHOT-darwin-arm64-latest.tar.gz > 80.4 MiB/225.8 MiB downloaded

......

> Task :alerting:integTest
Picked up JAVA_TOOL_OPTIONS: -Dlog4j2.formatMsgNoLookups=true
<============-> 97% EXECUTING [20m 52s]
> :alerting:integTest > 429 tests completed, 81 skipped
> :alerting:integTest > Executing test org...DestinationMigrationUtilServiceIT

> Task :alerting:integTest
Picked up JAVA_TOOL_OPTIONS: -Dlog4j2.formatMsgNoLookups=true

Deprecated Gradle features were used in this build, making it incompatible with Gradle 9.0.

You can use '--warning-mode all' to show the individual deprecation warnings and determine if they come from your own scripts or plugins.

For more on this, please refer to https://docs.gradle.org/8.5/userguide/command_line_interface.html#sec:command_line_warnings in the Gradle documentation.

BUILD SUCCESSFUL in 22m 48s
28 actionable tasks: 25 executed, 3 up-to-date
```

:::message
新しい成果物を使った統合テストは、OpenSearch 1.3.19 (1.3 ブランチに切り替えた場合) と 3.0.0 以降 (main ブランチに切り替えた場合) でも実行できます。
:::

## OpenSearch Dashboards の開発を簡単にする

OpenSearch Dashboards を開発している方にとって、今回のリリースは大きな利点があります。OpenSearch Dashboards はバックエンドとして OpenSearch のインスタンスが起動している必要があります。今回の対応により、以下のコマンドでクラスターを簡単に用意できるようになりました。

```bash
# OpenSearch-Dashboards リポジトリをクローン
git clone https://github.com/opensearch-project/OpenSearch-Dashboards.git
cd OpenSearch-Dashboards

# ブートストラップ
yarn osd bootstrap

# バックエンドの OpenSearch を起動
yarn opensearch snapshot
```

出力から、OpenSearch の最新の 3.0.0 スナップショットがインストールされ、起動したことを確認できます。

```text
yarn run v1.22.22
$ scripts/use_node scripts/opensearch snapshot
 info Installing from snapshot
   │ info version: 3.0.0
   │ info install path: /peterzhuamazon/OpenSearch-Dashboards/.opensearch/3.0.0
   │ info license: oss
   │ info Verifying snapshot URL at https://artifacts.opensearch.org/snapshots/core/opensearch/3.0.0-SNAPSHOT/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz
   │ info downloading artifact from https://artifacts.opensearch.org/snapshots/core/opensearch/3.0.0-SNAPSHOT/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz
   │ info downloading artifact checksum from https://artifacts.opensearch.org/snapshots/core/opensearch/3.0.0-SNAPSHOT/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz.sha512
   │ info checksum verified
   │ info extracting /peterzhuamazon/OpenSearch-Dashboards/.opensearch/cache/opensearch-min-3.0.0-SNAPSHOT-darwin-arm64-latest.tar.gz
   │ info extracted to /peterzhuamazon/OpenSearch-Dashboards/.opensearch/3.0.0
   │ info created /peterzhuamazon/OpenSearch-Dashboards/.opensearch/3.0.0/OPENSEARCH_TMPDIR
 info Starting
   │ debg bin/opensearch

......

   │ info [o.o.c.c.CoordinationState] [macos-arm64-host] cluster UUID set to [B-bhWFUBTK27hoGxCjdhkA]
   │ info [o.o.c.s.ClusterApplierService] [macos-arm64-host] cluster-manager node changed {previous [], current [{macos-arm64-host}{jdix95csSJqLMZCCj6Lt8w}{thqCYSs6QE6mGMwIwuONHQ}{127.0.0.1}{127.0.0.1:9300}{dimr}{shard_indexing_pressure_enabled=true}]}, term: 1, version: 1, reason: Publication{term=1, version=1}
   │ info [o.o.d.PeerFinder] [macos-arm64-host] setting findPeersInterval to [1s] as node commission status = [true] for local node [{macos-arm64-host}{jdix95csSJqLMZCCj6Lt8w}{thqCYSs6QE6mGMwIwuONHQ}{127.0.0.1}{127.0.0.1:9300}{dimr}{shard_indexing_pressure_enabled=true}]
   │ info [o.o.c.r.a.AllocationService] [macos-arm64-host] Falling back to single shard assignment since batch mode disable or multiple custom allocators set
   │ info [o.o.c.r.a.AllocationService] [macos-arm64-host] Falling back to single shard assignment since batch mode disable or multiple custom allocators set
   │ info [o.o.h.AbstractHttpServerTransport] [macos-arm64-host] publish_address {127.0.0.1:9200}, bound_addresses {[::1]:9200}, {127.0.0.1:9200}
   │ info [o.o.n.Node] [macos-arm64-host] started

......
```

これで OpenSearch がバックグラウンドで動作するので、macOS ARM64 ホスト上で OpenSearch Dashboards の開発を始められます。

## 次のステップ

macOS ARM64 マシンで開発している方は、ぜひこの成果物を試してフィードバックをお寄せください。質問があれば、[公開 Slack チャンネル](https://opensearch.org/slack.html)や [GitHub リポジトリ](https://github.com/opensearch-project)に気軽に参加してください。
