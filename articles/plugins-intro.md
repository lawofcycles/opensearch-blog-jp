---
title: "[翻訳] OpenSearch プラグイン入門"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "plugin", "java", "security"]
publication_name: "opensearch"
published: true
published_at: 2021-12-02
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/plugins-intro/

OpenSearch では、プラグインを使ってコア機能を独自に拡張できます。たとえば、プラグインでカスタムのマッピングタイプやエンジンスクリプトを追加できます。本記事では、OpenSearch でプラグインがどのように読み込まれ、インストールされ、実行されるのかを詳しく見ていきます。

## プラグイン方式のアーキテクチャ

OpenSearch はモジュール化されたアーキテクチャを採用しているため、450 万行におよぶ大規模なコードベースでも開発を進めやすくなっています。OpenSearch パートナーである [Logz.io](https://logz.io/) の[ブログ記事](https://logz.io/blog/opensearch-plugins/)では、プラグイン方式のアーキテクチャがなぜ重要なのか、プラグインをどう開発するのかが解説されています。

プラグインのアーキテクチャは、特定の課題を解決したり、汎用的な機能を拡張したりできるように設計されています。たとえば [Anomaly Detection](https://github.com/opensearch-project/anomaly-detection) は、取り込まれた時系列データを読み取って異常を検出します。別の例として、汎用的なジョブのスケジューリングと実行を担う [Job Scheduler](https://github.com/opensearch-project/job-scheduler) プラグインがあります。

プラグインにはさまざまな種類があり、一般的には次のように分類されます。

- Analysis: クラスタ内にあるデータの分析に使います。
- Discovery: さまざまなプラットフォーム上のノードを簡単に識別するために使います。
- Ingest: データ取り込み時の前処理・後処理に使います。
- Mappers: データフィールドの拡張や作成に使います。
- Snapshot/Restore: スナップショットの作成とデータの復元に使います。

これらのプラグインを開発できるように、コードベースには特定の範囲の課題ごとに明確に定義された[インターフェース](https://github.com/opensearch-project/OpenSearch/tree/main/server/src/main/java/org/opensearch/plugins)が用意されています。

## 拡張ポイント

このアーキテクチャでは、プラグインが OpenSearch のコードベース内のさまざまな箇所にフックできるように設計されています。プラグインは、この拡張ポイントを通じて必要な通知やイベントを受け取ります。デフォルトの拡張ポイントの一覧は `Plugin.java` ファイルに定義されています。

拡張ポイントを使うと、プラグインは OpenSearch のクラスタとデータのライフサイクルで発生するさまざまなイベントにフックできます。デフォルトの拡張ポイントは [Plugin.java](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/plugins/Plugin.java#L90) 抽象クラスで定義されています。

- `getFeature`: 独自の機能を実装し、cluster state API に応答します。
- `createGuiceModules`: [Guice](https://github.com/google/guice) を使ったノードレベルの依存性注入モジュールを実装します。
- `getGuiceServiceClasses`: ノードの状態が変化したときに自動的に呼び出されるノードレベルのサービスを返します。
- `createComponents`: 独自に実装したコンポーネントを返します。このコンポーネントのライフサイクルは OpenSearch が管理します。
- `additionalSettings`: ノードレベルの設定を追加で実装します。
- `getNamedWriteables`: プラグインが transport のメッセージングで使う独自のパーサーを返します。
- `getNamedXContent`: プラグインが NamedObject 用に使う独自のパーサーを返します。
- `onIndexModule`: インデックスレベルの拡張ポイントで、インデックスの作成前に呼び出されます。
- `getSettings`: クラスタレベルの設定を追加で実装します。
- `getSettingsFilter`: クラスタレベルの設定フィルターを追加で実装します。
- `getSettingUpgraders`: 設定のアップグレード処理を実装します。
- `getIndexTemplateMetadataUpgrader`: 起動時にインデックステンプレートのメタデータを変更するための拡張です。
- `getExecutorBuilders`: 処理の実行に使う独自のスレッドプールを実装します。
- `getBootstrapChecks`: OpenSearch ノードの初期化時に実行するブートストラップチェックを追加します。
- `getRoles`: `DiscoveryNodeRole` を追加で実装します。
- `getAdditionalIndexSettingProviders`: 新しく作成されるインデックスに対して、インデックスレベルの設定を追加で実装します。

独自のプラグインインターフェースで、プラグインがフックできる新しい拡張ポイントを定義することもできます。たとえば [Engine Plugin](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/plugins/EnginePlugin.java) インターフェースを使うと、コアエンジンに別の実装を提供できます。このインターフェースは[ノードのブートストラップ](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/node/Node.java#L577)時に独自の `engineFactory` を読み込むためのフックを公開しており、プラグインが上書きを選んだ場合は [Index Service](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/indices/IndicesService.java#L763) がデフォルトのエンジンをその実装で置き換えます。

## プラグインの仕組み

OpenSearch のディストリビューションでプラグインを使ったことがある方もいるでしょう。プラグインは OpenSearch の起動時にインストールされ、読み込まれます。

### プラグインのインストール

OpenSearch のディストリビューションには、プラグインをインストールするための `./bin/opensearch-plugin` というツールが付属しています。[PluginCli](https://github.com/opensearch-project/OpenSearch/blob/main/distribution/tools/plugin-cli/src/main/java/org/opensearch/plugins/PluginCli.java) は、各プラグインに同梱されている `plugin-descriptor.properties` ファイルを読み込んで検証します。たとえば OpenSearch の security プラグインは、多数のパラメータを記述した [plugin-descriptor.properties](https://github.com/opensearch-project/security/blob/1.0/plugin-descriptor.properties) ファイルを定義しています。ツールはこのファイルをもとに、プラグインが互換性のある OpenSearch のバージョンを対象にしているか、依存関係がそろっているかを確認します。

ツールは、追加のセキュリティ権限を必要とするプラグインが定義する `plugin-security.policy` ファイルも検証します。たとえば OpenSearch の security プラグインは、ファイルの読み書き、クラスローディング、ネットワーク通信など、必要な多くの権限を [plugin-security.policy](https://github.com/opensearch-project/security/blob/main/plugin-security.policy) ファイルで定義しています。これらの権限は Java Security Manager で管理されます (詳しくは本記事の後半で説明します)。ツールはプラグインの検証が済むと、すべての jar を `plugins` ディレクトリにコピーします。OpenSearch の Minimum ディストリビューションには、デフォルトではプラグインが一切含まれていません。OpenSearch のコードベースに含まれている[ネイティブプラグイン](https://github.com/opensearch-project/OpenSearch/tree/main/plugins)も同様です。

### プラグインの読み込み

プラグインは OpenSearch と同じプロセス内で動作します。OpenSearch のプロセスはブートストラップ時に [Node.java](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/node/Node.java#L392) から [PluginService](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/plugins/PluginsService.java#L125) を初期化します。すべてのプラグインは、PluginService のブートストラップ中に [loadPlugin](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/plugins/PluginsService.java#L763:20) でクラスロードされます。PluginService は `plugins` ディレクトリを確認し、`opensearch-plugin` インストールツールが配置したプラグインの jar とその依存関係をクラスパスに読み込みます。

```shell
~/opensearch-1.1.0/plugins$ ls
opensearch-alerting  opensearch-asynchronous-search opensearch-index-management opensearch-knn opensearch-performance-analyzer opensearch-security
opensearch-anomaly-detection opensearch-cross-cluster-replication opensearch-job-scheduler opensearch-notebooks opensearch-reports-scheduler opensearch-sql
```

プラグインはノードのブートストラップ時にクラスロードされ、その際に拡張ポイント (プラグインインターフェースで定義されたもの) がデータ構造を初期化します。プラグインをノードのブートストラップ時に読み込むこの設計のため、プラグインを動作中に読み込んだり、ホットスワップしたりすることはできません。新しいプラグインを読み込むには、クラスタ内の各ノードを再起動する必要があります。

### プラグインとモジュールの違い

お気づきかもしれませんが、OpenSearch では[プラグイン](https://github.com/opensearch-project/OpenSearch/tree/main/plugins)と[モジュール](https://github.com/opensearch-project/OpenSearch/tree/main/modules)を区別しています。主な違いは、モジュールが OpenSearch ノードで[自動的に読み込まれ](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/plugins/PluginsService.java#L163)、`opensearch-min` アーティファクトに同梱されている点です。一方、プラグインは自動では同梱されず、手動でインストールする必要があります。

```shell
~/opensearch-1.1.0/modules$ ls
aggs-matrix-stats geo ingest-geoip lang-expression lang-painless opensearch-dashboards percolator reindex transport-netty4
analysis-common ingest-common ingest-user-agent lang-mustache mapper-extras parent-join rank-eval repository-url
```

モジュールも実体はプラグインで、プラグインインターフェースを実装しています。論理的な違いはデフォルトで読み込まれるかどうかだけで、この点がモジュールを特別なものにしています。コアの拡張可能な機能は、拡張性を確保するためにすべてモジュールとして作られています。

## Java Security Manager

Java アプリケーションは、リモートクラスタ上の脆弱性や DDoS 攻撃の影響を受けやすいという問題があります。これを防ぐために、JVM をサンドボックスモードで実行し、たとえばローカルのハードディスクやネットワークへのアクセスを禁止できます。こうした制御はすべて Security Manager が担います。

### OpenSearch での Security Manager の使われ方

- OpenSearch にはいくつかのプラグインが同梱されています。各プラグインは独自のセキュリティポリシーファイルを定義でき、このファイルは OpenSearch がプラグインをインストールするときに一緒にインストールされます。
- Security Manager は [Opensearch.java](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/bootstrap/OpenSearch.java#L91) で初期化されます。セキュリティポリシーを必要とするプラグインは、[plugin-security.policy](https://github.com/opensearch-project/anomaly-detection/blob/main/src/main/plugin-metadata/plugin-security.policy) という独自のポリシーファイルを持っています。
- [getPolicy()](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/bootstrap/OpenSearchPolicy.java#L77-L79) メソッドがプラグインに必要な初期のデフォルトポリシーを割り当て、[setPolicy()](https://github.com/opensearch-project/OpenSearch/blob/1.2/server/src/main/java/org/opensearch/bootstrap/Security.java#L134) メソッドが `plugin-security.policy` に記述されたプラグイン独自のポリシーを割り当てます。
- プラグイン独自の各セキュリティポリシーファイルは署名されており、OpenSearch とプラグインの間で署名された鍵である codebase を持ちます。
- 各セキュリティポリシーは、プラグインの `build.gradle` ファイルで Gradle プラグイン [opensearch.opensearchplugin](https://github.com/opensearch-project/anomaly-detection/blob/1.2/build.gradle#L94) を使って関連付けられます。

```groovy:build.gradle
opensearchplugin {
  description 'The HDFS repository plugin adds support for Hadoop Distributed File-System (HDFS) repositories.'
  classname 'org.opensearch.repositories.hdfs.HdfsPlugin'
}
```

![](/images/plugins-intro/1b076719d3f1.jpg)

セキュリティポリシーにはユーザーごとのポリシーという考え方があります。これは特定の 1 台のコンピュータにアプリケーションを手動でデプロイして設定する場合には便利ですが、一般的なケースでは使いにくいものです。

### OpenSearch で Security Manager を使う利点

- すべての権限を持った状態での OpenSearch クラスタへのアクセスを防ぎます。侵入者は、新しいクラスを追加したり、private メンバーを変更したり、ClassLoader にアクセスしたりできてしまいます。Security Manager はサンドボックス環境を作ることでこれを防ぎます。
- `exitVM` 権限は一部の特別なクラスにだけ許可されています。それ以外のクラスが VM を終了しようとすると、プロセスが強制終了されてクラスタから離脱します。このメソッドは RuntimePermission を引数に [checkPermission](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/bootstrap/OpenSearch.java#L94) を呼び出し、SecurityException をスローします。
- Security Manager のポリシーを使うと、`plugin-security.policy` を通じてプラグインをインストールできます。このファイルには、プラグインの実行に必要な動的な設定と依存関係が含まれます。
- プラグインは OpenSearch クラスタの `AllPermission` を要求できます。Security Manager は `AllPermission` を扱い、ブートストラップの一環として必ずこれをチェックします。
- プラグインは `plugin-security.policy` ファイルを作成し、OpenSearch クラスタ上での実行に必要な動的な設定と権限を記述できます。

## おわりに

本記事が、OpenSearch の中でプラグインがどのように動作するのかを理解する助けになれば幸いです。ぜひ実際に手を動かして、OpenSearch の新しいプラグインを開発してみてください。今後はプラグインアーキテクチャの制約を解消することを検討しており、[OpenSearch#1422](https://github.com/opensearch-project/OpenSearch/issues/1422) でフィードバックを募集しています。

近日中に、OpenSearch Dashboards のプラグイン入門を扱う続編の記事を公開する予定です。
