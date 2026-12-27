---
title: "[翻訳] VS Code で OpenSearch Dashboards の開発を効率化する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "vscode", "jest", "eslint"]
publication_name: "opensearch"
published: true
published_at: 2024-12-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/vscode-osd-setup/

OpenSearch Dashboards (OSD) の開発は、初めて環境を構築するときも、大きな機能の開発に取りかかるときも、手間が多くて大変に感じることがあります。本記事では、OSD の開発を扱いやすく、効率よく進めるための [VS Code](https://code.visualstudio.com/) の開発ツールとワークフローを紹介します。

VS Code には IntelliSense、コード検索、Git 連携など多くの機能が標準で備わっています。本記事では、以下の設定方法を説明します。

- テスト単位で手軽に実行・デバッグできるユニットテスト
- OSD のルールに沿って保存時に自動実行される linter。コミット時に linter を実行して変更をコミットし直す手間がなくなります (ただし、一部の lint エラーは引き続き手動で修正する必要があります)
- ワンクリックでの OSD サーバーの起動とサーバーサイドのデバッグ
- 個別のプラグインと OSD Core の _両方_ を開発するためのマルチルートワークスペース

## Jest 連携の設定

OSD はテストフレームワークに [Jest](https://jestjs.io/) を使っています。OSD 本体だけでもテストスイートが 2,000 を超えるため、特定のテストを探して実行するのは面倒です。

[vscode-jest](https://marketplace.visualstudio.com/items?itemName=Orta.vscode-jest) 拡張機能を使うと、以下の画像のように VS Code に Jest を手軽に組み込めます。

![](https://opensearch.org/wp-content/uploads/2025/02/jest-integration.gif)

主な機能は以下のとおりです。

- 実行するテストを選べるグラフィカルなインターフェース。プロジェクトの全テスト、特定ディレクトリ配下のテスト、特定のテストファイル、個別のテストスイート、さらには個別のテストメソッドまで指定して実行できます。
  ![test-suites](/images/vscode-osd-setup/226109d8a7d8.png)
- テストの成功・失敗を示すアイコン
- テストファイル内にインラインで表示される `Test Run` ボタン。コマンドラインからテストを実行する必要がなくなります。
  ![inline-tests](/images/vscode-osd-setup/1cb1c7cb7754.png)
- デバッグオプション付きでテストを実行する機能
  ![debug-tests](/images/vscode-osd-setup/2acd483efe08.png)

:::message
`src/plugins*` 配下のテストをすべて実行しないでください。テストケースが 2,000 以上あるため、全テストを実行すると大量のリソースを消費します。必要なときに、特定のサブディレクトリを指定してテストを実行してください。
:::

### Jest の設定

1. `vscode-jest` 拡張機能をインストールします。
2. `Cmd` (または `Ctrl`) + `Shift` + `P` を押し、**Open Workspace Settings (JSON)** を選択してワークスペース設定を開きます。すべてのプロジェクトで共通の設定にしたい場合は、**Open User Settings (JSON)** を選択します。次の手順の設定は `OpenSearch-Dashboards` リポジトリにしか適用しないので、**Workspace Setting** として設定することを推奨します (VS Code はワークスペースのルートに `.vscode` ディレクトリを作成し、その中に `settings.json` ファイルを置きます)。
3. `settings.json` ファイルに以下の設定を追加します。

```json:settings.json
{
  "jest.jestCommandLine": "yarn test:jest",
  "jest.runMode": "on-demand"
}
```

1 行目の設定により、OSD 独自の `jest.js` スクリプトが独自の `config.js` ファイルを読み込み、引数をそのまま `jest` に渡します。2 行目の設定は、ファイルを保存するたびにテストランナーが全テストを実行するのを防ぎ、計算リソースを節約します。

ここまでの手順を終えると、**Extensions** サイドバーに **Test Explorer** (![flask icon](/images/vscode-osd-setup/19c72693dac2.png)) アイコンが表示されます。このアイコンを選択すると、検出されたすべてのテストファイルが表示されます。

## Prettier と ESLint 連携の設定

OSD リポジトリには、コミット前にスクリプト (lint やユニットテストの実行など) を実行する precommit フックの [Husky](https://typicode.github.io/husky/) が組み込まれています。それでも、linter を再実行して変更をコミットし直すのは時間がかかります。VS Code には保存時に lint を実行する機能がありますが、OSD には独自の lint ルールがあるため、そのままではうまく動かないことがあります。

VS Code の [Prettier](https://marketplace.visualstudio.com/items?itemName=esbenp.prettier-vscode) と [ESLint](https://marketplace.visualstudio.com/items?itemName=dbaeumer.vscode-eslint) のプラグインを使うと、保存時にファイルへ自動で lint をかけられます。ただし、自動修正できないルールについては引き続き手動での修正が必要です。Prettier プラグインは `.prettierrc` 設定ファイルの内容に従い、VS Code 上で Prettier のルールを適用します。ESLint はワークスペースの ESLint 設定に従ってルールを適用します。以下の画像に lint 連携の様子を示します。

![linting-integration](https://opensearch.org/wp-content/uploads/2025/02/linting-integration.gif)

### 前提条件

まず、保存時の lint を有効にします。この設定をすべてのプロジェクトで共通にするため、`Cmd` (または `Ctrl`) + `Shift` + `P` を押して **Open User Settings (JSON)** を選択し、以下を追加します。

```json:settings.json
{
  "editor.formatOnSave": true
}
```

### セットアップ

1. Prettier と ESLint の拡張機能をインストールします。
2. `Cmd` (または `Ctrl`) + `Shift` + `P` を押し、**Open Workspace Settings (JSON)** を選択します。
3. `settings.json` ファイルに以下の設定を追加します。

```json:settings.json
{
  "prettier.configPath": ".prettierrc",
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "eslint.autoFixOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
}
```

:::message
`editor.codeActionsOnSave` にすでに設定がある場合は、既存の設定に `"source.fixAll.eslint": true` を追加してください。
:::

これで、ファイルを保存すると自動で lint が実行されます。

## OSD サーバー起動タスクの設定

OSD サーバーを起動するには、通常 2 つのターミナルでコマンドを実行します。

- 1 つ目のターミナルで `yarn opensearch snapshot` を実行します。
- 数秒待ってから、2 つ目のターミナルで `yarn run start --no-base-path` を実行します。

多くの場合はこの方法で足りますが、サーバーサイドの変更をデバッグできません。そこで、一連の起動タスクを設定して、サーバーをワンクリックで起動できるようにします。タスクの流れは以下のとおりです。

1. OpenSearch サーバーを起動します。
2. Dashboards サーバーを起動します。Dashboards サーバーは OpenSearch サーバーの起動を待ってから起動する必要があります。この待ち時間は、一定時間待機する VS Code のタスクで実現します。

このタスクを VS Code の実行構成 (run configuration) にすると、以下の利点があります。

- OSD 開発サーバーをワンクリックで起動でき、CLI で毎回コマンドを打つ必要がなくなります。
- サーバーサイドのコードをデバッグできます (クライアントサイドのコード [public] は、お使いのブラウザの開発者ツールでデバッグできます)。

以下の画像に実行構成を示します。

![run-configurations](https://opensearch.org/wp-content/uploads/2025/02/run-configurations.gif)

### 前提条件

[NVM](https://github.com/nvm-sh/nvm) と Node 18.9.0 がインストールされていることを確認してください。

```bash
# Homebrew を使う場合
brew install nvm
# 通常の場合
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
# 18.9.0 をインストール
nvm install 18.9.0
```

### セットアップ

1. プロジェクトルートの `.vscode` ディレクトリに `launch.json` ファイルがなければ作成し、以下の設定を追加します。

```jsonc:launch.json
{
  "version": "0.2.0",
  "configurations": [
  /**
  * Dashboards サーバーを起動する
  * - OpenSearch サーバーが起動するよう、13 秒待ってから起動する
  */
    {
      "name": "Start Dashboards Server",
      "type": "node",
      "request": "launch",
      // または "which yarn" を実行して yarn のパスを書き換える
      "program": "~/.nvm/versions/node/v18.19.0/bin/yarn",
      "args": ["run", "start", "--no-base-path"],
      "cwd": "${workspaceFolder}",
      "runtimeExecutable": null,
      "runtimeArgs": [],
      "env": {
        "NODE_ENV": "development"
      },
      "console": "integratedTerminal",
      "internalConsoleOptions": "openOnSessionStart",
      "preLaunchTask": "13 Second Delay Command"
    },
  /**
  * OpenSearch のスナップショットサーバーを起動する
  * - こちらが最初に実行される
  * - サーバーを停止するたびにデータは保持されない。データを保持したい場合は、自前のローカル OpenSearch サーバーを起動するよう設定する
  */
    {
      "name": "Start OpenSearch Snapshot",
      "type": "node",
      "request": "launch",
      // または "which yarn" を実行して yarn のパスを書き換える
      "program": "~/.nvm/versions/node/v18.19.0/bin/yarn",
      "args": ["run", "opensearch", "snapshot"],
      "cwd": "${workspaceFolder}",
      "runtimeExecutable": null,
      "runtimeArgs": [],
      "env": {
        "NODE_ENV": "development"
      },
      "console": "integratedTerminal",
      "internalConsoleOptions": "openOnSessionStart"
    }
  ],
  "compounds": [
  /**
  * OSD を起動するための実行構成
  * 1. OpenSearch サーバーを起動する
  * 2. 13 秒待つ
  * 3. Dashboards サーバーを起動する
  */
    {
      "name": "Start Dashboards",
      "configurations": ["Start OpenSearch Snapshot", "Start Dashboards Server"],
      // Dashboards と OpenSearch のどちらかのサーバーを停止すると、両方のサーバーが停止する (サーバーを個別に停止したい場合は false にする)
      "stopAll": true
    }
  ]
}
```

2. プロジェクトルートの `.vscode` ディレクトリに `tasks.json` ファイルがなければ作成し、以下の設定を追加します。

```jsonc:tasks.json
{
  "version": "2.0.0",
  "tasks": [
  // 13 秒間スリープするだけの、出力を表示しないタスク。13 秒は OpenSearch の起動にかかる時間の上限
    {
      "label": "13 Second Delay Command",
      "type": "shell",
      "command": "sleep 13",
      "group": "none",
      "presentation": {
        "reveal": "silent",
        "panel": "new",
        "close": true
      }
    }
  ]
}
```

3. **Run and Debug** タブのドロップダウンメニューから **Start Dashboards** を選択し、再生アイコンを押します。しばらくすると OSD が起動します。

これで、`server` のコードの任意の箇所にブレークポイントを設定できます。

以下の画像のように、**CALL STACK** の中の特定のワーカーノードの下に **Debug** ツールバーが表示されます。

![debug-toolbar](/images/vscode-osd-setup/ced359cf55e5.png)

このツールバーを使って、ブレークポイントからの再開、ステップイン、次の命令の実行などを行えます。

## マルチルートワークスペースの設定

ほとんどの開発作業は OSD Core の中だけで完結します。ただし、プラグインのコードを開発する場合は、[マルチルートワークスペース機能](https://code.visualstudio.com/docs/editor/multi-root-workspaces) が便利です。プラグイン向けの Jest、lint、実行構成の設定は OSD Core とほぼ同じなので、本記事では詳しく説明しません。

要点として、開発中の OSD にプラグインを認識させるには、プラグインのプロジェクトルートを `OpenSearch-Dashboards/plugins/` ディレクトリの中に置く必要があります。以下の画像にマルチルートワークスペースの様子を示します。

![multi-root-workspaces](/images/vscode-osd-setup/b559ecbd4c6f.gif)

### セットアップ

ここでは例として、[anomaly-detection-dashboards-plugin](https://github.com/opensearch-project/anomaly-detection-dashboards-plugin) のコードを開発し、このプロジェクトを `plugins` ディレクトリにチェックアウト済みだとします。

1. `OpenSearch-Dashboards` プロジェクトフォルダの 1 つ上のディレクトリに移動し、`OpenSearch-Dashboards.code-workspace` というファイルを作成します。このファイルに以下の設定を追加します。

```jsonc:OpenSearch-Dashboards.code-workspace
{
  "folders": [
    {
      // 名前は自由に設定できる。EXPLORER タブに表示される
      "name": "OSD Core",
    // プロジェクトルートへのパス
      "path": "OpenSearch-Dashboards"
    },
    {
      "name": "Anomaly Detection Plugin",
      "path": "OpenSearch-Dashboards/plugins/anomaly-detection-dashboards-plugin"
    }
  ],
  // ワークスペース固有の設定をここに書く
  "settings": {},
  "launch": {
    // ワークスペース固有の起動構成を指定する
    "configurations": [],
    // ワークスペース固有の compound 構成を指定する
    "compounds": []
  }
}
```

2. **Open Workspace** ボタンを選択して、新しいワークスペースを開きます。

このワークスペースでは、起動構成、Jest のテストスイート、コード検索、ファイル検索など、さまざまな機能を使えます。

## まとめ

これらのツールを使っても、OSD のコードベースを深く理解する必要がなくなるわけではありません。それでも、開発ワークフローの効率化には役立ちます。サーバーの起動、デバッグ、lint などの作業を自動化すれば、設定にかける時間が減り、コードを書くことに集中できます。開発や PR の作業が効率よく進み、時間の節約と生産性の向上につながります。
