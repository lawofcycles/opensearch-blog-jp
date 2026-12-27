---
title: "[翻訳] はじめての OpenSearch プラグイン開発"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "plugin", "java", "gradle"]
publication_name: "opensearch"
published: true
published_at: 2021-06-03
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/my-first-steps-in-opensearch-plugins/

## いきなり飛び込まず、一歩ずつ踏み出す

個人的に、オープンソースプロジェクトにはずっとコントリビュートしてみたいと思っていました。ただ、日々の仕事と両立させる方法が見つかりませんでした。ときどき思い切って気に入ったプロジェクトを clone し、新機能の追加や Issue の対応に取りかかれそうな入り口を探してみることもありました。小さなコントリビュートを 1 つすれば、あとは自然にうまく回り出すだろうと考えていたのです。

実際には、それが通用するのは *小規模な* プロジェクトの場合でした。OpenSearch のような複雑なプロジェクトではそうはいきません。軽微なバグなら直せるかもしれませんが、中程度のバグを直したり新機能を設計したりしようとすると、どこから手を付ければよいのか見当がつかないものです。`main()` から入り口を探していくのは、[M.C. エッシャー](https://en.wikipedia.org/wiki/Relativity_(M._C._Escher)) の版画の中をさまよっているような感覚です。

しかし、プロジェクトによってはまったく別の入り口があります。それが **プラグイン可能なアーキテクチャ (Pluggable Architecture)** です。

プラグイン可能なアーキテクチャがあれば、大規模なプロジェクトのうち、論理的にまとまった一部分を実際に触って体験できます。そのおかげで、全体としては巨大なプロジェクトでも取り組みやすくなります。

本記事では、*私自身* がはじめて OpenSearch プラグインを作ったときに何を考え、どんな結論に至ったかを順に紹介します。一緒にシンプルな REST プラグインを作り、OpenSearch にインストールして動かしてみましょう。読み終えるころには、プラグイン開発が OpenSearch のコントリビューターコミュニティに参加するために必要な実践経験を積む良い出発点であり、プロジェクトに関わり始める良い出発点でもあると納得してもらえればと思います。

## OpenSearch プラグインとは

ソフトウェアのプラグインとは、本質的には、既存のコアプログラムに **機能を追加する** 独立したコンポーネントです。

![](/images/my-first-steps-in-opensearch-plugins/20a2f7694705.jpg)

通常、プラグインのコードを見ても、エントリポイント (`main()`) は *どこにも* 見当たりません。プラグインのエントリポイントは、そのプラグインが実装しているインターフェースの関数だからです。

OpenSearch プラグインも同じです。

たとえとして、カメラ本体にレンズやフラッシュを付け替える場面を考えてみてください。コアプロジェクトは *写真を撮る* 部分にあたります。光センサーや、センサーの情報を記録するソフトウェアなど、カメラに必須のものが含まれています。プラグインは、*カメラ本体に接続できるもの* にあたります。

たとえば、風景を撮るための広角レンズがあります。カメラに触れずに固定しておきたい場合や、水中で撮影したい場合もあるでしょう。その場合は、それぞれ三脚や防水ケースを取り付けます。ここで、これらのプラグインは何らかの方法でカメラ本体に接続していることに注目してください。自分でプラグインを作るには、まず 1) カメラへの接続方法と、2) その接続を通じてカメラとやり取りする方法を知る必要があります。これを **プラグインインターフェース** と呼びます。

新しい種類のメモリチップに、より多くの画像を保存できる仕組みを設計する場合、レンズのインターフェースについて知る必要はまったくありません。その代わり、カメラがメモリチップのコネクタを通じて記録ファイルをどう送受信するかについては詳しく知っておく必要があります。

つまり、プラグインインターフェースはすべてのプラグインで同じとは限りません。

このアーキテクチャの良いところは、コアプロジェクトに直接コントリビュートしなくても、コアプログラムを自分のニーズに合わせてカスタマイズできる点です (レンズを付け替える代わりに、レンズごとに新しいカメラを買わなければならない状況を想像してみてください)。

では、OpenSearch プラグインの話に戻りましょう。

一部のプラグインは、歴史的な経緯からコアプロジェクトの中に置かれています。その一例が [`repository-s3 plugin`](https://github.com/opensearch-project/OpenSearch/tree/main/plugins/repository-s3/src) で、AWS の S3 バケットをリポジトリとして使うスナップショットとリストアの機能を実装しています。

これらのプラグインは *オープンソースプロジェクトのリポジトリ内に* あります。しかし、OpenSearch プロジェクトのバイナリを作成する (`~ gradle build`) ときには、これらのプラグインは **インストールされません**。これは意図的な設計で、デフォルトのリリースアーティファクトが巨大にならないようにしています。

理想的には、OpenSearch プロジェクトは *プラグイン可能* でありつつ、プロジェクト自体にはプラグインを 1 つも含まない形が望ましいです。

前述のとおり、プラグイン可能なアーキテクチャで重要なのはプラグインインターフェースです。このインターフェースは、1) できるだけ安定していること、2) プロジェクトのバージョンをまたいで後方互換性を保つよう努めること、が求められます。そうでないと、既存のプラグインの保守が非常に難しくなります。これは公開 API の保守と似ています。

ここで、コミュニティが作成し、メインプロジェクトから完全に独立しているプラグインの話になります。プラグインを追加できることは、オープンソースコミュニティにとって次のような大きな利点があります。

1. OpenSearch への新機能の追加を、コアプロジェクトとは独立して進められます。コードの衝突がほとんど (あるいはまったく) 起きないまま、幅広い機能を開発できます。
2. OpenSearch のプラグインを書くには、コアプロジェクトのソースコードを読み込む必要があります。プラグインを作ることで、**OpenSearch コミュニティの一員になるためのスキルが身に付きます**。

OpenSearch プラグインの複雑さや機能はさまざまですが、どれにも共通する特徴があります。シンプルな REST プラグインを作りながら、その特徴を見ていきましょう。ここで作るのは、OpenSearch プロジェクトに新しい REST エンドポイントを実装し、稼働中のクラスタに HTTP リクエストを送って呼び出せるようにするプラグインです。

## シンプルな OpenSearch REST プラグインを作る

### 始める前に、以下の環境が揃っていることを確認する

> - Java 14
> - Gradle 7.0+
>   (`$JAVA_HOME` と `$PATH` への追加を忘れずに)

### プラグインの要件を決める

OpenSearch に `_plugins/hello_world` という新しいエンドポイントを追加し、次のように動作させたいとします。

```shell
➜  ~ curl -XGET 'localhost:9200/_plugins/hello_world'
        Hi! Your plugin is installed and working:)
➜  ~ curl -XPOST 'localhost:9200/_plugins/hello_world' -H 'Content-Type: application/json' -d '{"name":"Amitai"}'
        Hi Amitai! Your plugin is installed and working:)
```

まずはこれだけで十分です。これ以上欲張ると、プラグインの基本に集中できなくなります。

プラグインは、OpenSearch プロジェクトの `opensearch-plugins` リポジトリで推奨されている [プラグイン作成の規約](https://github.com/opensearch-project/opensearch-plugins/blob/main/CONVENTIONS.md) に沿って書いていきます。

まず、新しい gradle プロジェクトを作成します。次に、以下のディレクトリとファイルを追加します。これらは作業を進めながら編集していきます (このプラグインの完成版のソースコードは [こちら](https://github.com/AmiStrn/example-rest) から clone することもできます)。

```
.
|-- LICENSE.txt
|-- NOTICE.txt
|-- build.gradle
`-- src
    |-- main
    |   `-- java
    |       `-- org
    |           `-- opensearch
    |               `-- rest
    |                   `-- action
    |                       |-- HelloWorldPlugin.java
    |                       |-- HelloWorldService.java
    |                       `-- RestHelloWorldAction.java
    |-- test
    |   `-- java
    |       `-- org
    |           `-- opensearch
    |               `-- rest
    |                   `-- action
    |                       `-- HelloWorldPluginTests.java
    `-- yamlRestTest
        |-- java
        |   `-- org
        |       `-- opensearch
        |           `-- rest
        |               `-- action
        |                   `-- HelloWorldClientYamlTestSuiteIT.java
        `-- resources
            `-- rest-api-spec
                |-- api
                |   `-- _plugins.hello_world.json
                `-- test
                    `-- _plugins.hello_world
                        |-- 10_basic.yml
                        `-- 20_hello_world.yml
```

### プラグインの `build.gradle`

OpenSearch プラグインはどれも同じ全体構造を持っています。プラグイン本体は zip ファイルで、そのルートには次のものが含まれます。

- プラグインの `jar` ファイル
- `plugin-descriptor.properties`
- [任意] `bin` ディレクトリ
- [任意] `config` ディレクトリ
- [任意] `plugin-security.policy`

> プラグインが必要とするリソースは、リソース用の `jar` にまとめてパッケージされます。プラグインのクラスパスに追加されるのは、ルートにある `jar` ファイルだけだからです。

作業が終わると、`build.gradle` がこの構造を組み立ててくれます。必須の `plugin-descriptor.properties` の作成もここに含まれます。

ただし、gradle のビルドプロセスとプラグインインターフェースには OpenSearch プロジェクトのアーティファクトが必要です。そこで、プロジェクトを clone してローカルの Maven リポジトリに publish しておきます。アーティファクトはまだ公開リポジトリに publish されていないため、この手順が必要です。

この例では、[こちら](https://github.com/opensearch-project/opensearch-plugins/blob/main/README.md) に記載されているとおり、リリースバージョン `1.0.0-beta1` を使います。

```shell
➜  ~ git clone https://github.com/opensearch-project/OpenSearch.git
➜  ~ cd OpenSearch
➜  OpenSearch git:(main) git checkout 1.0.0-beta1 -b beta1-release
➜  OpenSearch git:(beta1-release) ./gradlew publishToMavenLocal -Dbuild.version_qualifier=beta1 -Dbuild.snapshot=false
```

次の内容を `build.gradle` ファイルにコピーします。

```groovy:build.gradle
apply plugin: 'java'
apply plugin: 'opensearch.opensearchplugin'
apply plugin: 'opensearch.yaml-rest-test'
opensearchplugin {
    name 'opensearch-rest-plugin'
    description 'Custom OpenSearch REST plugin for educational purposes'
    classname 'org.opensearch.rest.action.HelloWorldPlugin'
    licenseFile rootProject.file('LICENSE.txt')
    noticeFile rootProject.file('NOTICE.txt')
}
buildscript {
    repositories {
        mavenCentral()
        mavenLocal()
    }
    dependencies {
        classpath "org.opensearch.gradle:build-tools:1.0.0-beta1"
    }
}
repositories {
    mavenLocal()
}
// disabling some unnecessary validations for this plugin
testingConventions.enabled = false
loggerUsageCheck.enabled = false
validateNebulaPom.enabled = false
dependencies {
    // required for the yaml test to run
    yamlRestTestImplementation 'org.apache.logging.log4j:log4j-core:2.11.1'
}
```

`build.gradle` について、いくつか補足します。

1. `opensearchplugin` セクション
    - すべてのプラグインには `plugin-descriptor.properties` というファイルが必要です。このファイルには任意のフィールドと必須のフィールドがあり、この例では必須のものだけを含めています。指定が必要なのは、プロジェクト内のプラグインファイルの完全なクラスパス (`classname`)、プラグイン名 (`opensearch-rest-plugin`) と説明、プラグインのライセンスファイルと NOTICE ファイルの場所です。
    - このセクションを書いておくと、プラグインのビルド時に、波かっこ内で指定したプロパティを使ってこのファイルが作成されます。
2. `org.opensearch.gradle:build-tools:1.0.0-beta1`
    - この例では末尾のバージョンが `1.0.0-beta1` です。このバージョンは、プラグインをインストールする先の OpenSearch のバージョンと **一致している必要があります**。このアーティファクトはローカルの Maven リポジトリから取得します。
3. `LICENSE.txt` と `NOTICE.txt` ファイル
    - これらはコアプロジェクトのものでは **なく**、**あなたの** プラグインに関するファイルです。
    - Apache 2.0 ライセンスを使う場合のライセンスファイルと NOTICE ファイルの例を以下に示します。

`Notice.txt` の例:

```text:NOTICE.txt
This product includes software developed by The Apache Software
Foundation (https://www.apache.org/).
```

Apache 2.0 ライセンスの本文は [こちら](https://www.apache.org/licenses/LICENSE-2.0) にあります。プラグインのライセンスファイルと NOTICE ファイル (`.txt`) をプロジェクトに追加し、中身は後で編集します。

```shell
➜  opensearch-rest-plugin touch "./LICENSE.txt"
➜  opensearch-rest-plugin touch "./NOTICE.txt"
```

> **私は弁護士ではありません**。`LICENSE.txt` と `NOTICE.txt` に何を書けばよいか分からない場合は、弁護士に相談してください。

### プラグインのコードを実装する

プラグインは `/src/main/java/org/opensearch/rest/action` 配下に追加します。

> これは適当に選んだディレクトリではありません。プラグインのインストール時に、ソースコードは OpenSearch プロジェクト内のこのディレクトリにコピーされます。そのため、プラグインの種類に応じて適切なパスを選ぶ必要があります (これについては後ほど説明します)。

好きな IDE でプロジェクトを開き、`HelloWorldPlugin.java` を編集します。

```java:HelloWorldPlugin.java
/*
 * SPDX-License-Identifier: Apache-2.0
 *
 * The OpenSearch Contributors require contributions made to
 * this file be licensed under the Apache-2.0 license or a
 * compatible open source license.
 */
package org.opensearch.rest.action;
import ...
public class HelloWorldPlugin extends Plugin implements ActionPlugin {
    @Override
    public List<RestHandler> getRestHandlers(final Settings settings,
                                             final RestController restController,
                                             final ClusterSettings clusterSettings,
                                             final IndexScopedSettings indexScopedSettings,
                                             final SettingsFilter settingsFilter,
                                             final IndexNameExpressionResolver indexNameExpressionResolver,
                                             final Supplier<DiscoveryNodes> nodesInCluster) {
        return singletonList(new RestHelloWorldAction());
    }
}
```

`Plugin` を継承し、`ActionPlugin` を実装していることに注目してください。**なぜこのインターフェースを実装すればよいと分かったのでしょうか。**

ここで、プラグインを組み込む先のプロジェクトについて少し知る必要があります。

### OpenSearch のプラグインインターフェース

プラグインを作るときは、少なくとも 1 つのプラグインインターフェースを実装します。今回のシンプルな例では REST 層が必要なので、インターフェースは 1 つで足りそうです。現在使えるプラグインインターフェースは以下のとおりで、OpenSearch プロジェクトの [plugins](https://github.com/opensearch-project/OpenSearch/tree/main/server/src/main/java/org/opensearch/plugins) フォルダにあります。

- **ActionPlugin**: 簡単に言うと、アクションとは API を通じて実行できる操作のことです。このインターフェースを使うと REST API を拡張できます。
- **AnalysisPlugin**: インデックスレベルでアナライザーの機能 (tokenizer や char filter など) を拡張します。
- **ClusterPlugin**: シャードの割り当てなど、クラスタ管理の動作を拡張します。
- **DiscoveryPlugin**: OpenSearch のホスト検出 (discovery) 機能を拡張します。
- **EnginePlugin**: 別のエンジン実装を提供するためのものです。新しいインデックスの作成時に使われ、そのインデックスに対する読み書きの方法に影響します。
- **ExtensiblePlugin**: 拡張可能なプラグインに対して、自身を拡張している他のプラグインを通知するコールバックを提供します。
- **IndexStorePlugin**: (インデックスされるデータ用の) 別のディレクトリ実装を提供します。
- **IngestPlugin**: 強力なツールです。OpenSearch にドキュメントを取り込む際に適用されるカスタムの ingest processor を追加できます。
- **MapperPlugin**: カスタムの mapper を追加する場合に拡張します。
- **NetworkPlugin**: ネットワークや transport 関連のクラスを拡張するためのプラグインです。このインターフェースはノード間の transport 層で使われます。
- **PersistentTaskPlugin**: persistent task の executor を登録するためのプラグインです。
- **ReloadablePlugin**: 通常、プラグインが自身の状態を再読み込みできるようにするために実装します。
- **RepositoryPlugin**: カスタムのスナップショット/リストア用リポジトリ実装を追加するためのインターフェースです。
- **ScriptPlugin**: スクリプト機能を拡張します。
- **SearchPlugin**: 検索時の動作 (集計やスコアリングなど) を拡張するためのプラグインです。
- **SystemIndexPlugin**: システムインデックスを定義するためのプラグインです。

この中から、REST 呼び出しを追加するのに適したものを見つけたいところです。ただ、クラスの javadoc を読むだけでは、期待するほど情報が得られるとは限りません。`ActionPlugin` に付いている説明を見てみてください。

> *An additional extension point for {@link Plugin}s that extends OpenSearch’s scripting functionality.*

javadoc に頼るよりも、プロジェクト内で似た処理の流れをたどるのが、実装すべきプラグインインターフェースを知るいちばん良い方法です。OpenSearch に送る REST 呼び出しのうち、パッと思い付くいちばんシンプルなものは何でしょうか。

私にとっては `/_cat` エンドポイントです。そこで、使い慣れたこのシンプルなエンドポイントの処理の流れを理解することにしました。OpenSearch プロジェクトで `"/_cat"` を検索すると、`RestCatAction` というファイルにたどり着きました。その周辺のファイルを見てみると、命名規則やテンプレートがあることに気付くはずです。

- `Rest` + 個別の機能名 + `Action`

つまり、**今回作りたいような** 新しいエンドポイントはこのパスに置き (これが `org/opensearch/rest/action` を選んだ理由です)、`RestHelloWorldAction` のような名前にする必要があります。このファイルは後で編集します。

次に知りたかったのは、OpenSearch がこれらのルートをどのように登録しているかです。プラグインの新しいエンドポイントを正しく公開するにはどうすればよいのでしょうか。`RestCatAction` の使用箇所を検索すると、`ActionModule` にたどり着きます。このクラスには `initRestHandlers()` というメソッドがあり、まさに探していた処理をしています。REST ハンドラーの登録がここで行われているなら、プラグインの REST ハンドラーもここで登録されていると考えるのが自然です。`"plugin"` という単語で検索するだけで、`initRestHandlers()` 関数内の次のコードブロックが見つかりました。

```java
        for (ActionPlugin plugin : actionPlugins) {
            for (RestHandler handler : plugin.getRestHandlers(settings, restController, clusterSettings, indexScopedSettings,
                    settingsFilter, indexNameExpressionResolver, nodesInCluster)) {
                registerHandler.accept(handler);
            }
        }
```

見つかりました。`ActionPlugin` には `getRestHandlers()` という関数があり、`RestHandler` 型のプラグインの REST ハンドラーを返します。

まとめると、次のようになります。

- ノードの起動時に登録されるには、`ActionPlugin` インターフェースを実装する必要があります。
- プラグインは `RestHandler` 型のクラスを提供する必要があります。つまり、新しく追加したクラス (`RestHelloWorldAction`) は `RestHandler` クラスを継承する必要があります。

### プラグインのロジックを実装する

REST アクションのハンドラーの大半は `BaseRestHandler` を継承しており、`BaseRestHandler` は `RestHandler` を継承しています。それに気付いたので、`RestHelloWorldAction.java` を次のように編集しました。

```java:RestHelloWorldAction.java
/*...*/
package org.opensearch.rest.action;
import ...
public class RestHelloWorldAction extends BaseRestHandler {
    @Override
    public String getName() {
        return "rest_handler_hello_world";
    }
    @Override
    public List<Route> routes() {
        return unmodifiableList(asList(
                new Route(GET, "/_plugins/hello_world"),
                new Route(POST, "/_plugins/hello_world")));
    }
    @Override
    protected RestChannelConsumer prepareRequest(RestRequest request, NodeClient client) throws IOException {
        String name = request.hasContent()? request.contentParser().mapStrings().get("name"): "";
        return channel -> {
            try {
                channel.sendResponse(HelloWorldService.buildResponse(name));
            } catch (final Exception e) {
                channel.sendResponse(new BytesRestResponse(channel, e));
            }
        };
    }
}
```

この実装は、先ほど定義したルートを追加し、リクエストを処理するための準備をします。

受信したリクエストはまず REST 層に届き、その後イベントループによって (非同期に) 処理されます。リクエストは TCP 層で処理され、レスポンスは REST 層を経由して返されます。もちろん、これは OpenSearch でアクションがどう処理されるかをかなり単純化した説明です。

> この非同期の動作や、ノード間の通信方法についてもっと知りたい方は、ぜひコメントで教えてください。

### ロジックの分離

**ロジック** を実装するために、`HelloWorldService` という新しいクラスを追加している点に注意してください。今回のケースでは、システムがリクエストを処理できる状態になった時点ではなく、エンドポイントが呼び出された時点でロジックを処理するのは誤りです。また、このように分離しておくと、プラグインのロジックと新しいルートの統合を **別々に** テストできます。

`HelloWorldService` クラスはそのためのものです。たとえば次のように編集します。

```java:HelloWorldService.java
/*...*/
package org.opensearch.rest.action;
import ...
public class HelloWorldService {
    public static RestResponse buildResponse(String name) {
        String space = name.isEmpty()? "" : " ";
        final String message = "Hi" + space + name + "! Your plugin is installed and working:)";
        return new BytesRestResponse(RestStatus.OK, message);
    }
}
```

### テスト

OpenSearch には継承して使えるテストケースが用意されており、多数のテストで共通のクラスタ構成を使えます。その中には、OpenSearch インスタンスの一部としてプラグインをテストできるものもあります。新しいエンドポイントとの統合をテストするには、YAML テストを実装します。REST のテストには、ドキュメントでもこの種類のテストが推奨されています。

YAML REST テストを実行するには、[API 仕様の要件](https://github.com/opensearch-project/OpenSearch/blob/main/rest-api-spec/README.md) に沿った REST API 仕様を含むリソースと、アクションと期待される戻り値を記述した YAML ベースのテストを用意する必要があります。

前述のとおり、YAML REST テストのファイル構成は次のようになります。

```
-- src
    |
    `-- yamlRestTest
        |-- java
        |   `-- org
        |       `-- opensearch
        |           `-- rest
        |               `-- action
        |                   `-- HelloWorldClientYamlTestSuiteIT.java
        `-- resources
            `-- rest-api-spec
                |-- api
                |   `-- _plugins.hello_world.json
                `-- test
                    `-- _plugins.hello_world
                        |-- 10_basic.yml
                        `-- 20_hello_world.yml
```

`10_basic.yml` はプラグインが追加されたことをテストし、もう一方のテストは REST エンドポイントが期待どおりに動作するかを確認します。では、新しい REST エンドポイントの動作を記述するために `_plugins.hello_world.json` を編集します。

```json:_plugins.hello_world.json
{
  "_plugins.hello_world": {
    "stability" : "stable",
    "url": {
      "paths": [
        {
          "path": "/_plugins/hello_world",
          "methods": [
            "GET",
            "POST"
          ]
        }
      ]
    },
    "body": {
      "description": "The name to be included in the hello message"
    }
  }
}
```

続いて、YAML テスト本体です。

- `10_basic.yml`

```yaml:10_basic.yml
"Test that the plugin is loaded in OpenSearch":
  - do:
      cat.plugins:
        local: true
        h: component
  - match:
      $body: /^opensearch-rest-plugin\n$/
```

- `20_hello_world.yml`

```yaml:20_hello_world.yml
---
"Default with no name":
  - do:
      _plugins.hello_world: {}
  - match: {$body: "Hi! Your plugin is installed and working:)" }
---
"With name":
  - do:
      _plugins.hello_world:
        body:
          name: Amitai
  - match: {$body: "Hi Amitai! Your plugin is installed and working:)" }
```

残りは `HelloWorldClientYamlTestSuiteIT.java` ファイルの編集だけです。このファイルを実行すると、クライアントを使って、稼働中の OpenSearch クラスタに対して定義済みの YAML テストケースを実行します。

- `HelloWorldClientYamlTestSuiteIT.java`

```java:HelloWorldClientYamlTestSuiteIT.java
/*...*/
package org.opensearch.rest.action;
import ...
public class HelloWorldClientYamlTestSuiteIT extends OpenSearchClientYamlSuiteTestCase {
    public HelloWorldClientYamlTestSuiteIT(@Name("yaml") ClientYamlTestCandidate testCandidate) {
        super(testCandidate);
    }
    @ParametersFactory
    public static Iterable<Object[]> parameters() throws Exception {
        return OpenSearchClientYamlSuiteTestCase.createParameters();
    }
}
```

これで統合テストは完成です。最後に、アクションが実行するロジックのユニットテストを編集します。

```java:HelloWorldPluginTests.java
/*...*/
package org.opensearch.rest.action;
import ...
public class HelloWorldPluginTests extends OpenSearchTestCase {
    public void testBuildHelloWorldResponse() {
        String name = "What's in a name?";
        assertThat(HelloWorldService.buildResponse(name).content().utf8ToString(),
                equalTo("Hi " + name + "! Your plugin is installed and working:)"));
    }
}
```

テストの実行は次のコマンドだけで済みます。

```shell
➜  opensearch-rest-plugin gradle check
```

## 新しいプラグインを試す

### プラグインプロジェクトをビルドする

準備はすべて整ったので、プラグインのビルドは次のコマンドだけで済みます。

```shell
➜  opensearch-rest-plugin gradle build 
```

ビルドしたプラグインの zip は `distributions` フォルダにあります。中身を見てみましょう。

```shell
➜  opensearch-rest-plugin vim build/distributions/opensearch-rest-plugin-0.0.1-SNAPSHOT.zip
```

次のような内容が表示されるはずです。

```
plugin-descriptor.properties
opensearch-rest-plugin-0.0.1-SNAPSHOT.jar
NOTICE.txt
LICENSE.txt
```

### プラグインをインストールする

OpenSearch にプラグインをインストールするには、プロジェクトのディストリビューションが必要です。clone した OpenSearch リポジトリから作成できます。

```shell
➜  OpenSearch git:(beta1-release) ./gradlew localDistro
```

続いて、OpenSearch にプラグインをインストールします。

```shell
➜  OpenSearch git:(beta1-release) cd build/distribution/local/opensearch-1.0.0-SNAPSHOT
➜  opensearch-1.0.0-SNAPSHOT git:(beta1-release) bin/opensearch-plugin install  file:///full/path/to/opensearch-rest-plugin/build/distributions/opensearch-rest-plugin-0.0.1-SNAPSHOT.zip
```

### 新しいプラグインを入れた OpenSearch を実行する

いよいよ OpenSearch を起動して、新しいプラグインを試してみましょう。

```shell
➜  opensearch-1.0.0-SNAPSHOT git:(beta1-release) bin/opensearch
```

起動したら、ターミナルで新しいタブを開いて次のコマンドを実行します。

```shell
➜  ~ curl -XGET 'http://localhost:9200/_plugins/hello_world'
```

```
    Hi! Your plugin is installed and working:)
```

次のように実行すると、名前を追加することもできます。

```shell
➜  ~ curl -XPOST 'localhost:9200/_plugins/hello_world' -H 'Content-Type: application/json' -d '{"name":"Amitai"}'
```

```
    Hi Amitai! Your plugin is installed and working:)
```

やりました!

### プラグインをアンインストールする

プラグインに変更を加えて再インストールしたい場合は、アンインストールが必要です。同じ名前のプラグインを 2 回インストールしようとするとエラーになります。

```shell
➜  opensearch-1.0.0-SNAPSHOT git:(beta1-release) bin/OpenSearch-plugin remove opensearch-rest-plugin
```

```
    -> removing [opensearch-rest-plugin]...
```

## はじめてのプラグイン作成から学んだこと

正直に言うと、このシンプルなプラグインでも、処理の流れ全体を理解するまでの学習コストは高いものでした。最初の挑戦では、ありとあらゆることがうまくいきませんでした。大規模なプロジェクトではこれは **ごく普通のこと** だと覚えておくことが大切です。

そのうえで、作業を通じて学んだことをいくつか紹介します。

- 複雑なプラグインもシンプルなプラグインもありますが、どれも次のような考え方で作られています。
    - プラグインで実装したいロジックと似た処理の流れを持つのは、OpenSearch プロジェクトのどの部分か。これが探しているプラグインインターフェースを教えてくれます。
    - そのプラグインインターフェースはどんなメソッドを公開しているか。
    - それらのメソッドを満たすために、追加でどんなクラスを実装する必要があるか。

REST 処理に関わるプラグインを追加したことで、OpenSearch における REST 処理の基本をひととおり学べました。さらに、このプラグインを作ったことで自信がつき、この OSS プロジェクトの他の部分も探ってみようと思えるようになりました。

今回のシンプルなプラグインでは、REST 層の実装を見て、OpenSearch プロジェクトにエンドポイントを追加し、実際に呼び出してみました。今後の記事では、より複雑なプラグインを実装しながら、この素晴らしいプロジェクトの他の部分も紹介していく予定です。

本記事へのフィードバックと協力をいただいた AWS の [Sarat Vemulapalli](https://github.com/saratvemulapalli) に感謝します。

本記事は Logz.io の Amitai Stern が寄稿したもので、[Logz.io ブログ](https://logz.io/blog/opensearch-plugins) にも同時掲載されています。
