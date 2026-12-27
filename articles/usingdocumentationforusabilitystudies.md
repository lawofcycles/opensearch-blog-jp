---
title: "[翻訳] ドキュメントを活用したユーザビリティスタディの進め方"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ux", "figma", "usability"]
publication_name: "opensearch"
published: true
published_at: 2024-04-01
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/usingdocumentationforusabilitystudies/

その製品は使いやすいでしょうか。ユーザーは迷わずに操作できているでしょうか。UX の選択肢を直感的に理解できているでしょうか。こうした点を評価するために行うのがユーザビリティスタディです。本記事では、ユーザビリティスタディを実施するときのベストプラクティスと、そのために必要なツールを紹介します。あわせて、ユーザビリティスタディを組み立てるときに使える [Figma テンプレート](https://www.figma.com/community/file/1354537053014589491/opensearch-uxr-usability-study-kit)も公開しています。

## ユーザビリティスタディが必要になるのはいつか

ユーザーテストは、ソフトウェア開発の過程で立てた仮説を検証できるため、デザイン上の判断を下すうえで大いに役立ちます。デザイナーが使えるテストの種類は多くありますが、ユーザーの行動や操作の流れを評価できるのがユーザビリティスタディです。ユーザビリティスタディは、ひとつのワークフローを一通り設計し終え、ユーザーが実際に操作できる状態になってから実施するのが最適です。操作できる対象は、クリックして動かせるプロトタイプ (開発前) でも、稼働中のエンドポイントでもかまいません。ユーザビリティスタディでは、[ペルソナに関する知見とユーザーが行うタスク](https://opensearch.org/blog/personas-framework/)をもとに作成したワークフローを検証します。ペルソナの調査は通常、デザインや UX の開発に先立って行います。ペルソナ調査に Figma テンプレートを使う方法については、[こちらの記事](https://opensearch.org/blog/OpenSearch-Personas-Creating-Figma-Templates-to-Represent-Person-Framework/)を参照してください。

## スタディの計画

スタディを計画するには、まず参加者を選びます。参加者は、そのエクスペリエンスを設計するときに想定した実際のユーザー像やペルソナに近い人であるべきです。次に、参加者が対象として適切かを確認するための質問や、参加者のユースケースに沿った質問を作ります。タスクの質問を作るときは、参加者に操作手順を指示しないようにします。代わりに、タスクの最終的な目的を意識して質問を組み立てます。たとえば「メニューバーの **File** を探して **Open file** をクリックしてください」と伝えるのではなく、「ファイルを開くとしたらどう操作するか、画面を動かして見せてください」という形で質問します。

以下の画像に示す **Tasks** ページは、各タスクの詳細を順番に記録するためのものです。

![](/images/usingdocumentationforusabilitystudies/ab53b23d06c6.png)

OpenSearch のユーザビリティスタディをもとにした「Tasks」の例を以下に示します。

![](/images/usingdocumentationforusabilitystudies/3a7b5a8fde44.png)

参加者への説明では、考えていることを声に出して話してもらうよう必ず伝えてください。ユーザーの行動を評価するうえで、これは欠かせません。参加者がタスクに取り組んだ後は、そのときの体験についてフォローアップの質問をします。たとえば UX の改善点や、参加者自身がタスクを達成できたと思っているかどうかを尋ねます。ユーザビリティスタディにかかる時間を考えると、1 回のスタディに含めるタスクは、複雑なものなら 4〜6 個、単純なものなら 8〜10 個が目安です。最後に、体験全体やソフトウェア全体についての質問をします。以下の画像は、参加者募集メールを含むユーザビリティスタディの計画テンプレートです。

![](/images/usingdocumentationforusabilitystudies/02895f29e99a.png)

## ユーザビリティスタディを始めるのに必要なもの

[UserZoom](https://www.usertesting.com/platform/userzoom) (現在は UserTesting) や [Lookback](https://www.lookback.com/) などのツールを使うと、画面のキャプチャ、音声や表情の録画、タスク後のアンケートを手軽に組み込めます。これらのツールには、製品開発のデザインテストの段階に取り入れられるさまざまなテスト手法も用意されています。ただし、ユーザビリティスタディは Zoom などの一般的なビデオ会議ソフトウェアを使って手作業でも実施できます。専用のツールを使わない場合は、すべての通話を録画し、ユーザーに画面を共有してもらい、掘り下げる質問をするようにしてください。ソフトウェアの指示だけで進められるようにスタディを自動化したものを「非モデレート型 (unmoderated)」スタディと呼びます。一方、実施者がその場にいないと進められないものを「モデレート型 (moderated)」スタディと呼びます。モデレート型のスタディはデータ収集の段階で時間がかかりますが、デザインを少しずつ繰り返し改善していく予定なら、ラピッドプロトタイピングの手法として有効です。

## サンプルに関する考慮事項

スタディを実施するときは、サンプル (参加者の集団) をどう選ぶかが重要です。募集する参加者の条件は、ペルソナの定義をもとに決めます。大規模なサンプルが必要な場合や、基本的なユーザビリティの問題を確認したい場合は、有償のサンプル提供サービスの利用を検討してください。参加者がスタディの対象として適格かどうかは、スクリーナー (事前の選別質問) で判断します。ごく限られたユーザー層向けのエクスペリエンスであれば、B2B の営業部門やサービスパートナーを通じて参加者を募るのが理にかなっています。

以下の画像に示す **Questionnaire** ページでは、スタディで使うスクリーニングの質問とタスクの質問をまとめて整理できます。

![](/images/usingdocumentationforusabilitystudies/2bc62d89ea77.png)

## 結果の報告

スタディを実施して利用データを得たら、そのデータを分析して結果を報告します。報告すべき最も重要なデータは、ユーザーが各タスクを達成できたかどうかです。以下の画像のように、この情報を色分けした表にまとめると分かりやすくなります。

![](/images/usingdocumentationforusabilitystudies/e13a76d3e051.png)

表に加えて、よくできた報告書には、繰り返し見られた操作パターン、操作の流れの中で見られた想定外の動き、アイコンやその他のデザインパターンをユーザーがどう解釈したかといった詳細も記載されています。ユーザーがつまずいた箇所や、タスクの達成に苦労している様子を映した動画を報告書に埋め込むと、報告を受ける人にとってユーザーエクスペリエンス調査がより身近なものになります。

以下の画像のように、Figma を使って参加者ごとのタスク達成状況やタスクにかかった時間を視覚的に示すこともできます。

![](/images/usingdocumentationforusabilitystudies/695ad7dea1cc.png)

![](/images/usingdocumentationforusabilitystudies/e27353579e8b.png)

## ユーザビリティスタディの自動化

UX を改善しようとしている対象のユーザーの操作の流れが予測できるものであれば、スタディを自動化するのが合理的な場合があります。同じスタディの設定と同じ必須タスクを使い回すことを検討してください。変更が必要なのは、バックエンドのエンドポイントか、クリックして動かせるプロトタイプへのリンクだけです。

## ユーザビリティスタディのツールキット

ここまで紹介した例は、[ユーザビリティスタディのツールキット](https://www.figma.com/community/file/1354537053014589491)としてオープンソースコミュニティに公開しています。このツールキットには、質問票のテンプレートや参加者の回答を記録するタスクボードなど、ユーザビリティスタディの計画と実施に必要な基本的なコンポーネントが含まれています。素材を Figma にまとめておくと、関係者にスタディの内容を説明する作業が楽になります。ツールキットは [OpenSearch Project のコミュニティ Figma ページ](https://www.figma.com/@OpenSearch)から入手できます。

![](/images/usingdocumentationforusabilitystudies/ff6e48cbd652.png)

以下の画像に、ツールキットの使い方を示します。

![](/images/usingdocumentationforusabilitystudies/36e996ffe8b6.png)

また、以下の動画でツールキットを順に紹介しています。

https://www.youtube.com/watch?v=06o1yActr7M

## 参考文献

Sundar, A. (2023, Aug 04). *Using community insights to create a persona framework to improve search experiences.* https://opensearch.org/blog/personas-framework/

Sundar, A. and Canas, C. (2023, Sept 22). *OpenSearch search personas: Creating Figma templates to represent a persona framework.* https://opensearch.org/blog/OpenSearch-Personas-Creating-Figma-Templates-to-Represent-Person-Framework/
