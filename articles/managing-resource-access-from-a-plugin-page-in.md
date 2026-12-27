---
title: "[翻訳] OpenSearch Dashboards のプラグインページからリソースへのアクセスを管理する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "security", "accesscontrol"]
publication_name: "opensearch"
published: true
published_at: 2026-10-01
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/managing-resource-access-from-a-plugin-page-in-opensearch-dashboards/

:::message
**TL;DR:** OpenSearch 3.9 では、detector、monitor、model group などのプラグインのリソースを、専用のアクセス管理ページに移動せず、そのリソースが表示されている一覧から直接共有できるようになりました。各行の共有ボタンを押すとダイアログが開き、ユーザー、ロール、バックエンドロールにアクセス権を付与したり、リソースを非公開に戻したりできます。プラグイン開発者は、プレースホルダー要素を 1 つ置くだけでこの機能を有効にできます。import は不要で、Security プラグインへの依存も発生しません。
:::

OpenSearch 3.9 から、**Resource Access Management** ページを開かなくても、リソースの一覧を表示しているプラグインのページ上でリソースを共有できるようになりました。普段見ている一覧の中で、各 detector、monitor、model group の共有状態を確認し、ページを移動せずに変更できます。

OpenSearch 3.3 で導入された [リソース共有フレームワーク](https://opensearch.org/blog/Introducing-Resource-Sharing/) は、プラグインが定義したリソースに誰がどのアクセスレベルでアクセスできるかを決めます。本記事では、このフレームワークをプラグインページ上で操作するための OpenSearch Dashboards のコントロールを紹介します。あわせてプラグイン開発者向けに、Security プラグインに依存せずにこのコントロールをプラグインへ組み込む方法を説明します。

## リソースが表示されている場所で共有する

リソース共有が有効な場合、リソースの一覧には各リソースが非公開 (Private) か共有済み (Shared) かが表示され、共有状態を変更するためのボタンも並びます。以下の画像に、Anomaly Detection の detector 一覧での表示例を示します。

![各 detector に Private または Shared の状態と共有ボタンが表示された、OpenSearch Dashboards の Access 列付き detector 一覧](/images/managing-resource-access-from-a-plugin-page-in/9fbc8f06e0ff.png)

共有アイコンを選択すると、そのリソースへのアクセスを管理するダイアログが開きます。ダイアログでは、ユーザー、ロール、バックエンドロールに対して 1 つ以上のアクセスレベルでリソースを共有したり、リソースを非公開に戻したりできます。以下の画像は、1 人のユーザーに **Read only** のアクセスレベルで共有した detector の例です。

![1 人のユーザーに Read only のアクセスレベルで共有され、Remove all sharing のオプションが表示された、anomaly detector のアクセス管理ダイアログ](/images/managing-resource-access-from-a-plugin-page-in/de485d6927f3.png)

ダイアログの操作はどのプラグインでも同じです。ただし、選択できるアクセスレベルはリソースを所有するプラグインが定義します。たとえば detector のアクセスレベルは Anomaly Detection が定義し、model group には ML Commons が定義した別のアクセスレベルが適用されます。詳しい手順は [Managing access from a plugin page](https://docs.opensearch.org/latest/dashboards/management/resource-sharing/#managing-access-from-a-plugin-page) を参照してください。

一連の操作は [短い動画](https://github.com/user-attachments/assets/d659a14c-864e-4fc4-9fb5-9ec1de2bf4a8) で確認できます。

## プラグインページから共有できるリソース

以下のプラグインで、リソース一覧からの共有に対応しています。

- **Alerting**: monitor と workflow
- **Anomaly Detection**: detector と forecaster
- **Flow Framework**: workflow
- **ML Commons**: model group
- **Notifications**: channel
- **Reporting**: report definition と report
- **Security Analytics**: detector と correlation rule

共有用のコントロールは、管理者がそのリソースタイプでリソース共有を有効にした場合にだけ表示されます。有効にしていなければ、これらの一覧の表示は変わりません。

## コントロールが Security プラグインを必要としない理由

OpenSearch において Security プラグインはオプションです。Security プラグインなしでクラスターを運用することもできますし、Security プラグインを使っているクラスターでもリソース共有を無効にしておけます。もし各プラグインが共有用のコントロールを直接 import していたら、すべてのプラグインが Security プラグインが存在しない場合の処理を個別に持つ必要があります。

そこで、プラグイン側はコントロールを置く場所に目印を付けるだけで、それ以外は何も描画しません。

```js
<div
  data-resource-share-button
  data-resource-id={detector.id}
  data-resource-type="anomaly-detector"
/>
```

Security プラグインがインストールされ、リソース共有が有効になっていると、Security プラグインがこのプレースホルダーを見つけ、それぞれに共有用のコントロールを描画します。誰がそのコントロールを使えるかを判定する権限チェックも Security プラグインが担います。リソースを所有するプラグインには、import もプラグインの依存関係も manifest への記述も必要ありません。Security プラグインのないクラスターでは、プレースホルダーは空の `div` として描画されます。これはリソース共有のバックエンドと同じ設計です。バックエンドでも、プラグインはリソースタイプを登録するだけで、アクセス制御はフレームワークが行います。

また、コントロールはそれを描画しているページからデータソースを判別します。そのため、複数のデータソースを設定したクラスターでは、ユーザーが選択したデータソースに対して共有設定が適用されます。

利用できるオプションについては、`security-dashboards-plugin` リポジトリの [リソース共有コントロールの pull request](https://github.com/opensearch-project/security-dashboards-plugin/pull/2491) を参照してください。

## 次のステップ

クラスターですでにリソース共有を使っている場合は、追加の設定なしで、本記事で挙げたプラグインページからリソースを共有できます。リソース共有を有効にする方法や、各プラグインが定義するアクセスレベルについては、以下のドキュメントを参照してください。

- [Resource access management](https://docs.opensearch.org/latest/dashboards/management/resource-sharing/): OpenSearch Dashboards での操作手順
- [Resource sharing and access control](https://docs.opensearch.org/latest/security/access-control/resources/): クラスターの設定と構成
- [Introducing resource sharing: A new access control model for OpenSearch](https://opensearch.org/blog/Introducing-Resource-Sharing/): 基盤となるフレームワークの紹介

ユーザーが共有する必要のあるリソースタイプをプラグインで扱っている場合、必要な変更はプレースホルダー要素を追加することだけです。ご意見は [OpenSearch フォーラム](https://forum.opensearch.org/) にお寄せください。
