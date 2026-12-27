---
title: "[翻訳] OpenSearch Dashboards プラグイン入門"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "plugin", "typescript"]
publication_name: "opensearch"
published: true
published_at: 2022-01-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/dashboards-plugins-intro/

OpenSearch の動作はプラグインを土台にしており、これは OpenSearch Dashboards でも同じです。実際、OpenSearch Dashboards の画面に表示されるもののほとんどはプラグインとして作られています。本記事は、OpenSearch のプラグインの仕組みを解説した記事の続編として、OpenSearch Dashboards のプラグインの仕組みを説明します。

## プラグインとは

OpenSearch Dashboards のプラグインを理解するには、まず OpenSearch Dashboards がどのような要素で構成されているかを押さえておく必要があります。

![OpenSearch Dashboards の構成](/images/dashboards-plugins-intro/a8cf7538ad2e.png)

OpenSearch Dashboards は主に 3 つのコンポーネントで構成されています。

1. Core: アプリケーションのライフサイクルと主要なサービスすべてを管理するメインのランタイムです。
2. Packages: アプリケーション全体 (Core とプラグインの両方) から import して使える静的なユーティリティ群です。
3. Plugins: OpenSearch Dashboards のその他の主要な機能はすべてプラグインです。

プラグインは、OpenSearch Dashboards のコア機能を拡張・カスタマイズする手段です。Dashboards のリポジトリに含める必要はありませんが、実際には多くのプラグインがリポジトリ内にあり、Dashboards の中核となるアプリケーションやサービスの一部を担っています。

プラグインはクラスとして実装し、[Dashboards のプラグイン API](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/src/core/CONVENTIONS.md#plugin-structure) を通じて読み込まれます。読み込まれたプラグインは [ライフサイクルメソッド](#ライフサイクルメソッド) を介してコアシステムと連携します。プラグインは、クライアントサイドのコード (public)、サーバーサイドのコード (server)、またはその両方で構成できます。また、クライアントとサーバーのどちらからでも、他のプラグインやコアとやり取りできます。プラグインには必ずマニフェストファイルも必要です。マニフェストファイルには必須とオプションのプロパティを記述し、コアシステムはそれを使ってプラグインを正しく読み込み、初期化します。

プラグインは通常、次の 2 つの部分で構成されます。

- マニフェストファイル (`opensearch_dashboards.json`)
- [Plugin](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/src/core/public/plugins/plugin.ts#L45-L54) クラスのインスタンスを実装するプラグイン定義

サーバーサイドとクライアントサイドの両方のコードを持つプラグインでは、それぞれでクラスを個別に定義します。どちらもインターフェースは同じです。典型的なプラグインのフォルダ構成は次のとおりです。

```text
my_plugin/
├── opensearch_dashboards.json
├── public
│   ├── applications
│   │   ├── my_app
│   │   │   └── index.ts
│   │   └── index.ts
│   ├── services
│   │   ├── my_service
│   │   │   └── index.ts
│   │   └── index.ts
│   ├── index.ts
│   └── plugin.ts
└── server
    ├── routes
    │   └── index.ts
    ├── collectors
    │   └── register.ts
    ├── saved_objects
    │   ├── index.ts
    │   └── my_type.ts
    ├── services
    │   ├── my_service
    │   │   └── index.ts
    │   └── index.ts
    ├── index.ts
    └── plugin.ts
```

プラグインの構成の詳細は、[core 配下の Conventions の README](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/src/core/CONVENTIONS.md#plugin-structure) を参照してください。

### マニフェストファイル

マニフェストファイルには、プラグイン名、バージョン、依存する他のプラグインなど、プラグインの必須プロパティとオプションのプロパティを記述します。

マニフェストファイルの形式は [`PluginManifest`](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/src/core/server/plugins/types.ts#L126-L196) インターフェースで定義されています。

```json:opensearch_dashboards.json
{
  "id": "plugin_id",
  "version": "1.0.0",
  "opensearchDashboardsVersion": "opensearchDashboards",
  "server": true,
  "ui": true,
  "requiredPlugins": ["data", "savedObjects"],
  "optionalPlugins": []
}
```

### プラグイン定義

マニフェスト以外のプラグインのロジックは、すべて `Plugin` インターフェースを実装した 1 つのクラスを通じて公開します。こうすることで、他のプラグインやコアシステムは、明確に定義された API を使ってプラグインの機能を見つけ、利用できます。

#### ライフサイクルメソッド

すべてのプラグインは 3 つのライフサイクルメソッドを持ち、コアシステムはプラグインのライフサイクルの各段階でこれらを呼び出します。

- Setup: プラグインが登録され、初期化されるときに呼び出されます。
- Start: プラグインの「実行中」のロジックを置く場所です。外部のイベントを待ち受ける必要がある場合 (処理対象のポーリングやポートでの待ち受けなど) にだけ使います。
- Stop: ランタイムの後片付けに使います。

```ts
// my_plugin/public/index.ts

import { PluginInitializer } from '../../src/core/public';
import { MyPlugin, MyPluginSetup, MyPluginStart } from './plugin';

export const plugin: PluginInitializer<MyPluginSetup, MyPluginStart> = () => new MyPlugin();
export {
  MyPluginSetup,
  MyPluginStart
}


// my_plugin/public/plugin.ts

import { CoreSetup, CoreStart, Plugin } from '../../src/core/public';
import { OtherPluginSetup, OtherPluginStart } from '../other_plugin';
import { ThirdPluginSetup, ThirdPluginStart } from '../third_plugin';

export interface MyPluginSetup {
  registerThing(...);
}

export interface MyPluginStart {
  getThing(): Thing;
}

export interface MyPluginSetupDeps {
  otherPlugin: OtherPluginSetup;
  thirdPlugin?: ThirdPluginSetup;  // Optional dependency
}

export interface MyPluginStartDeps {
  otherPlugin: OtherPluginStart;
  thirdPlugin?: ThirdPluginStart;  // Optional dependency
}

export class MyPlugin implements Plugin<
  // All of these types are optional. If your plugin does not expose anything
  // or depend on other plugins, these can be omitted.
  MyPluginSetup,
  MyPluginStart,
  MyPluginSetupDeps,
  MyPluginStartDeps,
> {

  public setup(core: CoreSetup, plugins: MyPluginSetupDeps) {
    // should return a value that matches `MyPluginSetup`
  }

  public start(core: CoreStart, plugins: MyPluginStartDeps) {
    // should return a value that matches `MyPluginStart`
  }

  public stop() { ... }
}
```

## プラグインが動く仕組み

ここまででプラグインの構成要素を説明したので、次はそれらがどう動くかを見ていきます。OpenSearch Dashboards でプラグインを検出し、初期化して実行する処理は、コアシステム内の [plugin service](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/src/core/server/plugins/plugins_service.ts) が担当します。この処理は `yarn start` で OpenSearch Dashboards を起動したときに始まり、コアは次の処理を行います。

- 設定ファイル `opensearch_dashboards.yml` を読み込みます。
- プラグインを検出し、依存関係ツリーを構築します。対象は [コアプラグイン](https://github.com/opensearch-project/OpenSearch-Dashboards/tree/1.2/src/plugins) (OpenSearch Dashboards に同梱され、プロジェクトのソースに含まれるプラグイン) と外部プラグインの両方です。
- プラグイン固有の設定があれば読み込みます。
- public 側のコードがまだビルドされていないプラグインでは、そのプラグインの `osd:bootstrap` スクリプトを実行します。
- 読み込んだ各プラグインの setup を完了し、プラグインを start します。

各プラグインのライフサイクルもコアシステムが管理します。

## プラグインの使い方

コアシステムがプラグインをどのようにセットアップし、扱っているかを細部まで理解しようとすると、少しややこしくなります。幸い、プラグインを使って開発するのに内部の仕組みを深く理解する必要はありません。便利なパッケージがいくつか用意されているので、プラグインの作成、読み込み、配布はずっと簡単になります。

### プラグインの作成

プラグインを作成するには、[`@osd/plugin-generator`](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/packages/osd-plugin-generator/README.md) パッケージを使ってプラグインのテンプレートを生成できます。ターミナルで次のコマンドを実行します。

```bash
node scripts/generate_plugin.js my_plugin_name # replace "my_plugin_name" with your desired plugin name
```

生成したいプラグインについていくつか質問されたあと、適切なプラグインディレクトリに、そのまま実行できるプラグインのテンプレートが作成されます。

### プラグインの読み込み

OpenSearch Dashboards のインスタンスにプラグインを読み込むには、コアシステムがプラグイン検出フェーズで探索するパスのいずれかにプラグインを配置する必要があります。プラグインを検出するデフォルトのパスは次の 3 つです。

- `./src/plugins`
- `./plugins`
- `../opensearch-dashboards-extra`

これらのパスのいずれかにプラグインを置けば、コアシステムがそのプラグインを検出します。デフォルトのパスは `@osd-config` パッケージの [env](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/packages/osd-config/src/env.ts#L133-L138) クラスで定義されており、検出は plugin service の [discover メソッド](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2/src/core/server/plugins/discovery/plugins_discovery.ts#L65) が行います。別の方法として、設定パラメータ `additionalPluginPaths` を追加して、他のプラグインのパスを明示的に指定することもできます。ただし、この方法は推奨されておらず、本番環境では警告が出ます。

### プラグインのビルドと配布

プラグインの配布用アーカイブをビルドするには、次のコマンドを実行します。

```bash
yarn build
```

生成したプラグインには、開発中に使えるスクリプトがいくつか付いています。これらのスクリプトの詳細は、新しく生成した各プラグインの `README.md` ファイルに記載されており、[OpenSearch Dashboards plugin helpers](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/1.2.0/packages/osd-plugin-helpers/README.md) が提供するスクリプトを呼び出せるようになっています。プラグインの配布用アーカイブをビルドするスクリプトもこの中に含まれています。

### サンプルプラグイン

特定の課題を推奨される方法で解決しているサンプルプラグインを見るのも参考になります。OpenSearch Dashboards にはサンプルプラグインがいくつか同梱されています。これらを見ると、プラグインの仕組みや、OpenSearch Dashboards が提供するコアプラグインの種類と使い方を理解しやすくなります。起動時に `--run-examples` フラグを追加すると、これらのプラグインが読み込まれます。`--run-examples` フラグを指定すると、プラグイン検出に使うパスの一覧に examples フォルダも追加されます。

```bash
yarn start --run-examples
```

サンプルとそのドキュメントは [examples](https://github.com/opensearch-project/OpenSearch-Dashboards/tree/1.2/examples) フォルダにあります。

## おわりに

本記事で OpenSearch Dashboards のプラグインの仕組みへの理解が深まり、プラグインを扱うハードルが下がることを願っています。フィードバックや、プラグインアーキテクチャに追加してほしい機能があれば、筆者またはチームまでお知らせください。
