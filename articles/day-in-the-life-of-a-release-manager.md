---
title: "[翻訳] リリースマネージャーの一日"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "release", "github", "community"]
publication_name: "opensearch"
published: true
published_at: 2022-08-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/day-in-the-life-of-a-release-manager/

OpenSearch のバージョンリリースは、特にそれを取りまとめる立場になると、気が重く感じられるものです。何をすればよいのか曖昧な書き方のタスクを片付けなければならず、締め切りも守らなければなりません。自分の作業を終えるだけでは済まず、ほかの全員の作業が終わっているかも確認する必要があります。私は初めてこの役目を担うにあたり、今後のリリースマネージャーが私と同じ失敗をしないよう、そのプロセスを記録しておくことにしました。

すべては 1 枚の GIF から始まりました。マネージャーがチームの Slack で、私たちのプラグインのリリースマネージャーを引き受けてくれる人はいないかと尋ねました。私はすぐに、映画『ハンガー・ゲーム』でカットニスが自ら志願して代表になる場面を思い浮かべました。その GIF を送りたいところでしたが、送れば自分の仕事が増えます。初めてのリリースであるうえに、今回は大きな機能も含まれていたので、こなせる量なのか同僚に聞いてみました。同僚によると、リリースマネージャーの仕事はコードフリーズの後に始まるので、個人のコントリビューターとしての担当とリリースマネージャーとしての担当が重なることはないとのことでした。やることは、各プラグインについてタスクリストを完了させ、全体のリリースマネージャーに報告するだけです。私はすぐに納得し、GIF を送信しました。

それから 2 週間ほど何の連絡もありませんでしたが、機能フリーズの数日前に最初のミッションが与えられました。すべてのプラグインを、1.3 ブランチを指定して 1.3 のリリースマニフェストに追加することです。実際の最初のミッションは、リリースマニフェストとは何かを調べることでした。

リリースマニフェストとは何でしょうか。私は手早く Google 検索し、その[結果](https://dzone.com/articles/release-snapshots-smart#:~:text=A%20release%20manifest%20contains%20the,signatures%20from%20sender%20and%20receiver.)を読みました。

*リリースマニフェストには、デプロイ対象となるバージョン付きの成果物一式、構成設定、承認の記録が含まれます。つまり、何を、どのように、どこへデプロイし、誰が承認したかを記したものです。発送した箱、商品の価格と内容、送り先、送り主と受取人の署名を記載した配送伝票に似ています。*

OpenSearch のリリースマニフェストは、[opensearch-build](https://github.com/opensearch-project/opensearch-build) というリポジトリの中の、その名もずばり [manifests](https://github.com/opensearch-project/opensearch-build/tree/main/manifests) というフォルダにありました。私は今回のリリースと過去のリリースに関するドキュメントを、見つかる限りすべて読み始めました。

[リポジトリ](https://github.com/opensearch-project/opensearch-build)をフォークしてブランチをチェックアウトし、チームのプラグインをマニフェストに追加して[プルリクエスト](https://github.com/opensearch-project/opensearch-build/issues/889#issuecomment-1036510660) (PR) を作成しました。

リリースの 2 週間前には、各リポジトリにチェックリスト付きの [GitHub Issue](https://github.com/opensearch-project/observability/issues/503) が作成されます (このバージョンのリリースで実際に作成されたチェックリストを以下に示します)。私は Issue を自分にアサインし、完了したタスクにいくつかチェックを入れました。今思えば、タスクにチェックを入れてもそのタスクが実際に完了したことにはならないのは当たり前です。しかし私がそれに気づいたのは、ある朝起きたら継続的インテグレーション (CI) のビルドが失敗し続けていたときでした。

![](/images/day-in-the-life-of-a-release-manager/e484d5fce8dc.png)

チームメイトのおかげで、問題の原因はすぐに特定できました。dashboards-visualizations の main ブランチのバージョンが 1.3 に上がっていなかったのです。3 つのリポジトリでバージョンを上げた記憶が、都合よく 4 つ目のリポジトリまで含むものにすり替わっていました。私は恥ずかしさのあまり、チェックリストの 4 つ目と 5 つ目のチェックマークをにらみつけました。

*失敗その 1: 完了していない項目にチェックを入れた。*

コードフリーズの日が近づくと、ほかのリリースマネージャーたちが、ブランチを切ってマニフェストを更新しておくようにと話しているのが聞こえてきました。私の担当するリポジトリでは、それぞれのリポジトリオーナーと連絡を取り、1.3 ブランチを切る準備がいつ整うかを把握しておくことを意味します (ブランチを切るとは、1.3 という名前の新しいブランチを作成することです。このブランチがそのリリース時点の状態を示します)。作業の受け付けが締め切られた時点で、私は 1.3 ブランチを切り、マニフェストが main ではなく 1.3 を参照するように[更新](https://github.com/opensearch-project/opensearch-build/commit/aa7590659cb8107102879f66274182b907aec347)しました。

OpenSearch のリリース日が近づき、私は最初のリリースタスクである[ドキュメント](https://github.com/opensearch-project/documentation-website)の作成に取りかかりました。これは [documentation-website](https://github.com/opensearch-project/documentation-website) リポジトリを更新する作業です。ドキュメントと並行して、リリースノートも集める必要があります (このバージョンのリリースで実際に作成されたチェックリストを以下に示します)。

![](/images/day-in-the-life-of-a-release-manager/cc7ce99a3870.png)

ここで、当時の私と同じように、リリースノートとは何で、どこに保存されているのかと疑問に思った方もいるでしょう。

*リリースノートは、新しいリリースに含まれるコミットを分類した一覧です。たいていはリポジトリ内の release-notes というフォルダ ([例](https://github.com/opensearch-project/observability/tree/main/release-notes)) に保存されています。*

幸い、私のチームには、ラベル付きでマージされた PR をもとにリリースノートの下書きを自動で作成する[スクリプト](https://github.com/opensearch-project/observability/blob/main/.github/draft-release-notes-config.yml)がありました。あいにく、[observability](https://github.com/opensearch-project/observability) の PR にはどれもラベルが付いていなかったので、PR を手作業で分類することになりました。私はすべてのリポジトリに、今回のリリース用の新しいリリースノートファイルを作成しました。

*自分へのメモ: 今後のリリースに向けて、PR がマージされる前にラベルが付いていることを確認する仕組みを用意すること。*

リリースノートを追加する PR をマージした後、すべてのチェックリストでその項目にチェックを入れました。このとき私は、失敗その 1 を再び犯していることに気づいていませんでした。その日の午後、全体のリリースマネージャーから、担当リポジトリの 1 つにリリースノートがないという連絡を受けました。そのリリースで変更がなかったリポジトリにもリリースノートが必要だということを、私はここで知りました。

*失敗その 2: 変更のないリポジトリにリリースノートを追加しなかった。*

私は急いで短いリリースノートを追加し、1.3 ブランチにバックポートしました。

*バックポートとは、main ブランチにコミットを追加したうえで、以前に切ったブランチの先頭にもそのコミットを push することです。ほとんどのリポジトリには、PR を[自動でバックポート](https://github.com/opensearch-project/observability/blob/main/DEVELOPER_GUIDE.md#backports)するスクリプトが用意されています。*

私はドキュメントの作成に戻りました。ほどなくしてリリースが公開され、[リリースタグ](https://github.com/opensearch-project/observability/tags)が自動で作成されました。リリースマネージャーとしての私の仕事は、そこであっけなく終わりました。最後のミッションは、今後初めてリリースマネージャーを務める人が苦労せず、私と同じ失敗をしないようにすることです。
