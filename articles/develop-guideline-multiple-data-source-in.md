---
title: "[翻訳] 開発者ガイド: OpenSearch Dashboards とプラグインで複数データソースを扱う"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "typescript", "react"]
publication_name: "opensearch"
published: true
published_at: 2024-06-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/develop-guideline-multiple-data-source-in-opensearch-and-plugins/

OpenSearch はバージョン 2.4 で複数データソースのサポートを導入しました。これにより、セルフマネージドのクラスターや Amazon OpenSearch Service のデータを探索、可視化、管理できるようになりました。バージョン 2.14 では、OpenSearch Dashboards のプラグインも複数データソースに対応しました。ユーザーは OpenSearch Dashboards 本体とそのプラグインの両方からリモートクラスターのデータにアクセスでき、扱えるデータソースの範囲が広がります。対応しているプラグインは、後述の「サポートされているプラグインと機能の一覧」を参照してください。

本記事では、OpenSearch Dashboards のプラグインを複数データソースに対応させる方法を、開発者向けに簡潔に説明します。複数データソースの考え方になじみがない場合は、プラグインとの統合に進む前に [Configuring and using multiple data sources](https://opensearch.org/docs/latest/dashboards/management/multi-data-sources/) を読んで基礎を押さえておくことをおすすめします。

## はじめに

このチュートリアルでは、OpenSearch Dashboards のプラグインに複数データソースを組み込む方法を紹介します。複数データソースを実装、設定し、実際に使い始めるまでに必要な手順と例を示します。

### ステップ 1: ローカル開発環境をセットアップする

まず、[開発者ガイド](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/DEVELOPER_GUIDE.md)に従って OpenSearch Dashboards のローカル開発環境をセットアップします。Dashboards が起動したら、次の CLI コマンドで OpenSearch Dashboards Plugin Generator を使ってプラグインを生成します。

```bash
node scripts/generate_plugin --name my_plugin_name
```

プラグインの生成に成功すると、次のようなフォルダ構成になります。

```text
⋊> ~/OpenSearch-Dashboards/plugin/my_plugin_name                                                                                                                                                                                  (base) 00:33:34
.
├── README.md
├── common
│   └── index.ts
├── opensearch_dashboards.json
├── package.json
├── public
│   ├── application.tsx
│   ├── components
│   │   └── app.tsx
│   ├── index.scss
│   ├── index.ts
│   ├── plugin.ts
│   └── types.ts
├── server
│   ├── index.ts
│   ├── plugin.ts
│   ├── routes
│   │   └── index.ts
│   └── types.ts
├── translations
│   └── ja-JP.json
└── tsconfig.json
```

OpenSearch Dashboards Plugin Generator の詳細は[ドキュメント](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/packages/osd-plugin-generator/README.md)を参照してください。複数データソースを使う前に、`data_source.enabled` 設定を有効にする必要があります。この設定はデフォルトで無効です。`opensearch_dashboards.yml` ファイルを開き、`data_source.enabled: true` を設定して保存します。

### ステップ 2: プラグインに依存関係を追加する

Dashboards プラグインの `opensearch_dashboards.json` ファイルで、次の例のように `optionalPlugins` セクションに Data Source プラグインと Data Source Management プラグインを追加します。Data Source プラグインは複数のデータソースに接続するためのクライアントを提供します。Data Source Management プラグインは、データソースメニューやデータソースセレクターといったデータソース関連のコンポーネントを使うための汎用インターフェイスを提供します。

```json
{
  "id": "blogExamplePlugin",
  "version": "1.0.0",
  "opensearchDashboardsVersion": "opensearchDashboards",
  "server": true,
  "ui": true,
  "requiredPlugins": ["navigation"],
  "optionalPlugins": ["dataSource", "dataSourceManagement"]
}
```

### ステップ 3: サーバー側のプラグインにデータソースのパラメーターを追加する

**サーバー側:** 複数データソース機能が有効になっているかを確認し、その結果に応じてプラグインの API を登録します。

Dashboards プラグインが、サーバー側プラグインで新たに提供する API に依存している場合は、その API のスキーマを登録するか、初期化時にリクエストパスをパラメーターとして渡します。独自 API のスキーマを登録するには、プラグインの初期化時に Data Source プラグインが提供するインターフェイスを使います。次のコード例を参照してください。

```ts
// server/plugin.ts
import { DataSourcePluginSetup } from '../../../src/plugins/data_source/server';

export interface pluginDependencies {
  dataSource: DataSourcePluginSetup;
}

export class BlogExamplePluginPlugin
  implements Plugin<BlogExamplePluginPluginSetup, BlogExamplePluginPluginStart> {
  private readonly logger: Logger;

  constructor(initializerContext: PluginInitializerContext) {
    this.logger = initializerContext.logger.get();
  }

  public setup(core: CoreSetup, { dataSource }: pluginDependencies) {
    const router = core.http.createRouter();

    const dataSourceEnabled = !!dataSource;
    if (dataSourceEnabled) {
        dataSource.registerCustomApiSchema(BlogExamplePluginPlugin);
    }
    // Register server side APIs. It will be introduced in the next section.
    defineRoutes(router, dataSourceEnabled);
    return {};
  }
  ....
}
```

### ステップ 4: OpenSearch クライアントと複数データソースクライアントでサーバー側の API を登録する

接続された各 OpenSearch クラスターには一意のデータソース ID (UUID) が割り当てられ、OpenSearch Dashboards はこの ID でクラスターを識別します。サーバー側の API を登録するには、次の設定のように、`dataSourceId` をオプションのクエリパラメーターとして持つ API ルートを定義します。このルートハンドラーは、指定したパスに一致する GET リクエストで呼び出されます。`dataSourceId` が指定されていれば、複数データソースクライアントを使って、その ID に対応するリモートクラスターにクエリを送ります。指定されていなければ、OpenSearch クライアントを使ってローカルクラスターにクエリを送ります。複数データソースクライアントの詳細は [Multi Data Source Client Management](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/docs/multi-datasource/client_management_design.md) を参照してください。

```ts
import { IRouter } from '../../../../src/core/server';
import { schema } from '@osd/config-schema';

export function defineRoutes(router: IRouter, dataSourceEnabled: boolean) {
  router.get(
    {
      path: `/api/blog_example_plugin/example`,
      validate: {
        query: schema.object({
          dataSourceId: schema.maybe(schema.string({ defaultValue: '' }))
        }),
      },
    },
    async (context, request, response) => {
      let resp;
      if (dataSourceEnabled && request.query.dataSourceId) {
        const dataSourceId = request.query.dataSourceId;
        const client = await context.dataSource.opensearch.getClient(dataSourceId)
        resp = await client.cat.indices();
      } else {
        resp = await context.core.opensearch.client.asCurrentUser.transport.request({
          method: 'GET',
          path: `_cat/indices`,
        });
      }
      return response.ok({
        body: resp.body,
      });
  });
}
```

### ステップ 5: public フォルダで Data Source Management プラグインを登録する

プラグインモジュールの `dataSourceManagement` オブジェクトを public フォルダ側で取り出します。

Data Source Management プラグインは、OpenSearch Dashboards プラグイン向けに汎用インターフェイスを通じて React コンポーネントを提供します。データソースの UI コンポーネントのインターフェイスを使うには、public フォルダ側でプラグインモジュールから `dataSourceManagement` オブジェクトを取り出し、メインのアプリケーションに渡します。

```ts
# public/plugin.ts
import { DataSourceManagementPluginSetup } from '../../../src/plugins/data_source_management/public';

export interface PluginSetupDependencies {
  dataSourceManagement: DataSourceManagementPluginSetup;
}

export class BlogExamplePluginPlugin
  implements Plugin<BlogExamplePluginPluginSetup, BlogExamplePluginPluginStart> {
  public setup(
    core: CoreSetup,
    { dataSourceManagement }: PluginSetupDependencies
  ): BlogExamplePluginPluginSetup {
    core.application.register({
      id: 'blogExamplePlugin',
      title: PLUGIN_NAME,
      async mount(params: AppMountParameters) {
        const { renderApp } = await import('./application');
        const [coreStart, depsStart] = await core.getStartServices();
        return renderApp(
          coreStart,
          depsStart as AppPluginStartDependencies,
          params,
          dataSourceManagement
        );
      },
    });
    .....
}
```

次に、`dataSourceManagement` プラグインが提供する UI コンポーネントのインターフェイスを使います。

`dataSourceManagement` プラグインを初期化すると、そのコンポーネントのインターフェイスを使えるようになります。次の例では、OpenSearch UI のコンボボックスをベースコンポーネントにして、データソースを選択する UI を提供しています。このコンポーネントは状態を持ち、利用可能なデータソースを取得し、ユーザーの選択をコールバック関数で返し、それに合わせて UI を更新します。

```tsx
const DataSourceSelector = dataSourceManagement.ui.DataSourceSelector;
const DataSourceSelectorComponent = (
  <DataSourceSelector
    savedObjectsClient={savedObjects.client}
    notifications={notifications.toasts}
    fullWidth={false}
    onSelectedDataSource={(ds) => setSelectedDataSources(ds)}
    disabled={false}
  />
);
```

開発者は `onSelectedDataSource` コールバック関数を使って、選択されたリモートデータソースの ID を取得できます。この関数は、データソースの選択が変わるたびに呼び出されます。`useState` フックで選択されたデータソースの ID を保持すれば、その ID を使って関連する情報を取得し、ページの他の部分を更新できます。

```tsx
const [selectedDataSources, setSelectedDataSources] = useState<string[]>([]);
```

### ステップ 6: 動作するサンプルを実行する

準備が整ったら、これまでのコンポーネントを組み合わせて、動作するサンプルプラグインを作ります。まず、`app.tsx` にデータソースセレクターを追加します。

```tsx
 # public/components/app.tsx
  const [selectedDataSources, setSelectedDataSources] = useState<string[]>([]);

  const DataSourceSelector = dataSourceManagement.ui.DataSourceSelector;
  const DataSourceSelectorComponent = (
    <DataSourceSelector
      savedObjectsClient={savedObjects.client}
      notifications={notifications.toasts}
      fullWidth={false}
      onSelectedDataSource={(ds) => setSelectedDataSources(ds)}
      disabled={false}
    />
  );
```

続いて、選択されたデータソースに応じてインデックスを取得する `onClickHandler` を追加します。

```tsx
 # public/components/app.tsx   
   const [indices, setIndices] = useState<string[]>([]);
   const onClickHandler = async () => {
     if (selectedDataSources.length === 0) {
       const resp = await http.get(`/api/blog_example_plugin/example`, { query: {} } );
       setIndices(resp);
    } else {
      const dataSourceID =selectedDataSources[0].id;
      // Use the core http service to make a response to the server API.
      const resp = await http.get(`/api/blog_example_plugin/example`, {
        query: {
          dataSourceId: dataSourceID,
        }
      });
      setIndices(resp);
    }
  };
```

最後に、ここまでの関数と React コンポーネントを組み合わせます。

```tsx
retrun (
    ...
   <EuiHorizontalRule />
   {DataSourceSelectorComponent}
   <EuiHorizontalRule />
     <EuiTextColor>
       Selected: {selectedDataSources.map((ds) => ds.label).join(', ')}
   </EuiTextColor>
   <EuiHorizontalRule />
   <EuiButton type="primary" size="s" onClick={onClickHandler}>
     <FormattedMessage id="mayTest.buttonText" defaultMessage="Get Indices" />
   </EuiButton>
   <p>
     <FormattedMessage
       id="blogTest.indicesText"
       defaultMessage="Get indices: {data}"
       values={{ data: indices ? indices : 'Unknown' }}
     />
   </p>
  ...
)
```

これで完成です。プラグインを実行し、セレクターで目的のデータソースを選択できます。以下の図に、`datasource1` を選択してリモートクラスターのインデックスを取得した様子を示します。

![](/images/develop-guideline-multiple-data-source-in/328d0e878874.png)

サンプルプラグインのコードの詳細は [blog_example_plugin](https://github.com/zhyuanqi/OpenSearch-Dashboards/tree/blog_example/examples/blog_example_plugin) リポジトリを参照してください。

## 開発、テスト、デバッグ

OpenSearch Dashboards のプラグインに複数データソースを組み込む方法を説明したので、ここからはもう少し踏み込んだ内容を紹介します。

### 複数データソースのサンプルプラグイン

各コンポーネントを直感的に試してすぐに使い始められるように、サンプルプラグインを用意しています。次の CLI コマンドで OpenSearch Dashboards を起動すると、サンプルプラグインが有効になります。

```bash
yarn start --run-examples
```

OpenSearch Dashboards が起動したらページを開き、左側のメニューを選択します。以下の図のように **Developer Examples** を開き、**Multiple Data Sources Integration** を選択します。右側にセレクターの一覧が表示され、それぞれに簡単な説明とプロパティの一覧が付いています。サンプルプラグインを自由に試してみてください。

![](/images/develop-guideline-multiple-data-source-in/ad2869063743.png)

### 保存済みオブジェクトとしてのデータソース

データソースは、OpenSearch Dashboards のシステムインデックスに saved object (保存済みオブジェクト) として永続化されます。作成時には一意の識別子として UUID が割り当てられ、リモートクラスターのバージョンや関連するプラグインといったメタデータが収集されます。こうして自動生成されたデータは、タイトル、エンドポイント、認証方式などユーザーが指定した情報と合わせて、データソースオブジェクトの属性として保存されます。現在のオブジェクトのスキーマは[関連するコード](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/src/plugins/data_source/common/data_sources/types.ts#L8)を参照してください。

## サポートされているプラグインと機能の一覧

バージョン 2.14 以降、次の OpenSearch Dashboards 外部プラグインが複数データソースに対応しています。

- Index Management
- Machine Learning
- Search Relevance
- Anomaly Detection
- Maps
- Security
- Notifications
- Query Workbench
- Trace Analytics

また、Time Series Visual Builder (TSVB)、Vega、Region Map の各可視化タイプでも複数データソースを使えるようになりました。

## よくある質問

Q: Data Source Management が提供する UI コンポーネントは、OpenSearch 本体で使われていますか?

A: データソースセレクターが、Dev Tools、チュートリアル、**Saved Object management** ページで使われています。`opensearch_dashboards.yml` ファイルで `data_source.enabled` を `true` に設定すると、このコンポーネントが表示されます。

Q: ダッシュボードは保存済みオブジェクトなので、関連付けられたデータ接続を持つのではありませんか?

A: 保存済みオブジェクトとして表現されるデータソースは、一意の保存済みオブジェクト ID で識別されます。データソースから作成された保存済みオブジェクトには、ID、名前、タイプを含む `references` セクションがあります。この参照によって、保存済みオブジェクトに関連付けられたデータソースを特定できます。インデックスパターンの参照の例を次に示します。

```json
"references": [
    {
        "id": "9dc4e190-08a0-11ef-901b-bb0301313422",
        "type": "data-source",
        "name": "dataSource"
    }
]
```

可視化の参照は少し異なります。次の例のように、可視化は関連するインデックスパターンを参照し、そのインデックスパターンの ID を使って対応するデータソースを特定します。

```json
"references": [
    {
        "name": "kibanaSavedObjectMeta.searchSourceJSON.index",
        "type": "index-pattern",
        "id": "f1613e10-08a6-11ef-901b-bb0301313422"
        }
]
```

## まとめ

本記事では、OpenSearch Dashboards のプラグインを複数データソースに対応させる手順を説明しました。[Lu Yu](https://github.com/BionIT) が開発したサンプルプラグインを使って、ぜひ複数データソースを試してみてください。1 つのダッシュボードから複数のデータソースにアクセスする利点を体験でき、自分のプラグインでもリモートクラスターのより幅広いデータを扱えるようになります。
