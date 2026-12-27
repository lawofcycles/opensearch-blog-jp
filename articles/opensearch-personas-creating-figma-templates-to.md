---
title: "[翻訳] OpenSearch の検索ペルソナ: ペルソナフレームワークを表現する Figma テンプレート"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "figma", "ux", "persona", "design"]
publication_name: "opensearch"
published: true
published_at: 2023-09-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-personas-creating-figma-templates-to-represent-person-framework/

オープンソースプロジェクトはデザインが洗練されていない、という見方は広く浸透しています。オープンソースソフトウェアのデザイナーが直面する課題は、GitHub を使うのにコーディングのスキルが必要だということだけではありません。[オープンソースソフトウェアは共同作業で作られるものですが、デザイナーが共同作業やコントリビュートに加わるには多くの障壁があります](https://uxdesign.cc/dear-designers-please-help-a5436907be8b)。そもそもデザイナーがプロジェクトの存在を知らないこともあります。また、プロジェクトにコントリビュートするために必要な資料を見つけにくい場合もあります。さらに GitHub は使い方がわかりにくいことで知られており、デザイナーが意味のある形でコントリビュートする妨げになっています。オープンソースソフトウェアの世界はほとんどが開発者中心で、プロダクトデザインのような領域への支援はあまりありません。

OpenSearch で提供する機能群について一貫したユーザー体験を作るには、まずユーザーが *誰* なのかを定義する必要があります。中心となるペルソナを明確に定義しておくと、ユーザージャーニーを定義しやすくなり、デザインチームはそれを土台にユーザーフローを作れます。[OpenSearch Project はワークショップを開催し、OpenSearch のためのペルソナフレームワークを作りました](https://opensearch.org/blog/personas-framework/)。また、今後 OpenSearch を継続的に改善していく基盤としてロールベースのアプローチを採用し、検索、オブザーバビリティ、セキュリティ分析のそれぞれについて中心となるペルソナフレームワークを整理しました。

OpenSearch Project は、コミュニティ向けに Figma ライブラリを作成しました。このライブラリには、ペルソナデッキ、カスタマージャーニーマップ、フロー図を作るための素材が入っており、ユーザーリサーチの結果をチームに説明する資料として使えます。本記事では、このライブラリの使い方を説明します。ライブラリのウェルカムページには、ライブラリの概要と使い方が書かれています。このコンポーネントライブラリはローカルファイルとして使うことも、チームで共有することもできます。ほかにも、コンポーネントとコンポーネントプロパティの選び方と使い方、用途に合わせたコンポーネントのカスタマイズ方法を説明しています。

![](/images/opensearch-personas-creating-figma-templates-to/6466f167a80a.jpg)

![](/images/opensearch-personas-creating-figma-templates-to/f082023fd472.jpg)

ステッカーシートには、コンポーネントの一覧といくつかのバリアントがまとめられています。また、チームの要件に合わせて自分たちのジャーニーマップをどうレイアウトすればよいかイメージできるように、ジャーニーマップのサンプルも用意しました。

![](/images/opensearch-personas-creating-figma-templates-to/3273b079da57.jpg)

![](/images/opensearch-personas-creating-figma-templates-to/70e50ec26469.png)

以下はジャーニーマップのテンプレートと、そのバリエーションの 1 つ (ダークモード) の例です。

![](/images/opensearch-personas-creating-figma-templates-to/7695caf82316.png)

![](/images/opensearch-personas-creating-figma-templates-to/bcf7a96a80a2.png)

ここからは、自分でユーザージャーニーマップを作る手順を説明します。左側のパネルに **Assets** というタブがあり、このタブにコンポーネントが一覧表示されます。カテゴリは persona と task flow の 2 つです。persona カテゴリにはペルソナ専用のコンポーネントがすべて入っています。task flow カテゴリには、タスクフロー図やジャーニーマップを作るのに必要なものがすべて入っています。コンポーネントはリスト表示とグリッド表示を切り替えられます。コンポーネントにカーソルを合わせると、バリアントがいくつあるかが表示されます。選択すると、そのコンポーネントの詳細を確認できます。

まず、ペルソナの特性カードを選択します。このカードは複雑さの度合いに応じた階層構造になっており、中身を埋めるにはユーザーリサーチのデータが必要です。右側のレイヤーはユーザーが選択した特性に対応しており、表示と非表示を切り替えられます。また、ペルソナの名前、役割、説明などのテキストフィールドを個別に選択し、ユーザーリサーチの結果に基づいて編集できます。さらに、ネストされたコンポーネントも編集できるので、ユーザーサンプルから見えてきた複雑な事情もカードに反映できます。

![](/images/opensearch-personas-creating-figma-templates-to/53e35fc8dfdc.png)

次に、ペルソナをもとにジャーニーマップを少しずつ作っていきます。Figma テンプレートには、ユーザーのフェーズ、ステージ、ユーザーがやろうとしていること、感じていること、考えていること、使っているツール、ペインポイント、改善の機会、そのフェーズをやり遂げるのに必要な労力、その時点で関わるステークホルダーに対応したコンポーネントが用意されています。テンプレートは、ジャーニーマップを 1 ステップずつ組み立てられるように設計されています。フェーズごとに複製することも、特定のコンポーネントを個別に作ることもできます。各フェーズを組み立て終えたら、必要に応じてコンポーネントの配置を揃えます。最後にフレームを選択して、テーマ (ダークモードや、あらかじめ定義しておけるカラーテンプレートなど) を選べます。OpenSearch Project では現在、検索、オブザーバビリティ、セキュリティのユースケースについて中心となるペルソナを作成しています。私たちはこれらのテンプレートを使ってユーザーとジャーニーを定義していく予定です。皆さんがユーザーや体験を定義するときにも、ぜひ使ってみてください。

## Figma テンプレートでペルソナデッキとジャーニーマップを作る方法

https://www.youtube.com/watch?v=HJLKkmau4wM

Figma で公開している OpenSearch Project のその他のリソースは https://www.figma.com/@opensearch を参照してください。

## 参考文献

- Canas, C. "OpenSearch journey map library," https://www.figma.com/community/file/1286714057330439309/opensearch-uxr-journey-map-library
- Kaushik, C. "Dear designers, please contribute to open source," https://uxdesign.cc/dear-designers-please-help-a5436907be8b
- Sundar, A. "[Using community insights to crate a persona framework to improve search experiences](https://opensearch.org/blog/personas-framework/)."
