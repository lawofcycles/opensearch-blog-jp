---
title: "[翻訳] 人にも AI エージェントにも読みやすい OpenSearch ドキュメントへ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "documentation", "ai", "search"]
publication_name: "opensearch"
published: true
published_at: 2026-12-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/so-you-and-your-agent-want-better-opensearch-documentation/

:::message
**TL;DR**: docs.opensearch.org の OpenSearch ドキュメントを、人と AI エージェントの両方が読みやすいように刷新しました。すべてのページに **View as Markdown** リンクがあり、ページの内容をエージェントに渡せます。インストールガイド、言語クライアント、Data Prepper、Logstash のドキュメントは実際のクラスタで動作を確認しました。キーワード検索のクエリを調整した結果、検索結果が 0 件になる割合は 15% から 6% 未満に下がりました。ベクトル検索や Data Prepper など主要な領域ごとに、新しい入門ガイドを用意しています。ドキュメントに貢献するときは、OpenSearch Content Style Guide に従い、Vale でチェックし、サンプルコードを動かして確認してください。
:::

しばらく OpenSearch のドキュメントを読んでいなかった方は、多くの部分が変わっていることに気づくはずです。[docs.opensearch.org](https://docs.opensearch.org/latest/) を開くと、読みやすく、目的のページにたどり着きやすいデザインに一新されています。見出しと本文には新しいフォントを採用し、上部のメニューからドキュメントのセクション間を移動できるようにしました。API セクションのコードサンプルは複数言語をタブで切り替えて表示するので、ページを離れずに自分の使う言語の例を確認できます。各ページの **View as Markdown** リンクを開くとページの内容が Markdown で表示され、それを AI エージェントのコンテキストに追加できます。また、要望の多かったダークモードにも対応しました。以下の画像にダークモードの表示例を示します。

![ダークモードで表示した Analyze API のページ。上部メニュー、左側のナビゲーション、ページ操作メニュー、On this page メニューが表示されている](/images/so-you-and-your-agent-want-better-opensearch/fbc6b44ed370.png)

ただし、最も重要な変更は見た目ではありません。OpenSearchCon Europe 2024 では、参加者から OpenSearch ドキュメントで困った点について[フィードバック](https://opensearch.org/blog/so-you-want-better-opensearch-documentation/)をいただきました。それ以降の作業の大半は、ドキュメントの内容そのものの改善に充ててきました。同じ期間に、ドキュメントの読み方や貢献の仕方も変わりました。いまは AI エージェントに質問への回答やページの下書きを頼むこともあるでしょう。そのため、ドキュメントはエージェントにとっても人にとっても、漏れがなく、正確で、一貫している必要があります。

本記事では、ドキュメントで何が変わったのか、そしてドキュメントの改善を続けるためにどのような協力をお願いしたいのかを紹介します。

## ドキュメントで変わったこと

2024 年以降、私たちは内容の改善と、記述が足りていない部分の補完に力を入れてきました。たとえば、新設した [Scripting](https://docs.opensearch.org/latest/scripting/) セクションでは Painless スクリプト、Lucene expressions、スクリプトのセキュリティを説明しています。[Aggregations](https://docs.opensearch.org/latest/aggregations/) セクションには、サポートしているすべての集計を記載しました。[Query DSL](https://docs.opensearch.org/latest/query-dsl/) セクションでは、記載が漏れていたパラメータを追加し、誤っていた例を修正しました。このほか、内容の構成を見直し、サイト内検索を改善し、最新バージョンの OpenSearch で試した結果に基づいて手順を更新しました。

### 学ぶ順番に沿った構成

[以前の記事](https://opensearch.org/blog/so-you-want-better-opensearch-documentation/)では、[Diátaxis](https://diataxis.fr/) が定める 4 種類のコンテンツタイプに照らしてドキュメントを評価することを提案しました。現在のドキュメントには 4 種類すべてがそろっています。チュートリアル (例: [Analyze your data](https://docs.opensearch.org/latest/getting-started/analyze-data/))、ハウツーガイド (例: [Hybrid search](https://docs.opensearch.org/latest/vector-search/ai-search/hybrid-search/index/))、解説 (例: [Introduction to OpenSearch](https://docs.opensearch.org/latest/getting-started/intro/))、リファレンス (例: [API reference](https://docs.opensearch.org/latest/api-reference/)) です。

これらのコンテンツタイプはドキュメントを分類する枠組みとしては役立ちますが、実際に機能を学ぶときに 4 つの段階を別々に踏むことはありません。たいていは、まず短い説明を読み、次に手順を追い、最後に関連するリファレンスの詳細を確認します。そこで、ほとんどの機能ページはこの順番で情報を並べる構成にしました。たとえば [Highlight query matches](https://docs.opensearch.org/latest/search-plugins/searching-data/highlight/) のページでは、まずハイライターがテキストをどう分割してスコアを付けるかを説明し、次にハイライターの選び方を案内し、最後にハイライトのオプションをすべて列挙しています。

左側のナビゲーションは、OpenSearch を触るときの一般的な順番に並べました。入門から始まり、クラスタのインストールとセキュリティ設定、データの追加、データのクエリ、AI 機能の追加と続き、最後に OpenSearch Dashboards でのデータの可視化と監視が来ます。

また、読者が探しそうなセクションにページを移動し、関連するトピックを近くにまとめました。たとえば、OpenSearch 内部でのリクエストの流れを追跡する[分散トレーシング](https://docs.opensearch.org/latest/tuning-your-cluster/monitoring/telemetry/distributed-tracing/)のページは、**Monitoring your cluster** > **Telemetry** に移し、[Query Insights](https://docs.opensearch.org/latest/tuning-your-cluster/monitoring/query-insights/) と並べました。

### 検索結果の関連性の向上

検索エンジンでのドキュメントの表示と、サイト内検索の両方を見直しました。

検索エンジンには古いバージョンのドキュメントをインデックスさせないようにしたので、検索エンジンの結果からは各ページの最新版にリンクします。また、Google の AI による回答でも、OpenSearch のドキュメントやブログ記事が引用されるようになりました。

ドキュメントサイトの検索を改善するにあたって、まずクエリを調整しました。そのうえで、セマンティック検索やハイブリッド検索に切り替えると結果が良くなるかを検証しました。セマンティック検索が最も力を発揮するのは自然言語の質問なので、検証の前に読者の検索語の長さを分析しました。以下の表に、2025 年 5 月から 2026 年 5 月までにドキュメントサイトで実行された 111,178 件の検索について、検索語の単語数の内訳を示します。

| 検索語の長さ | 検索全体に占める割合 |
| :--- | ---: |
| 1 語 | 77.5% |
| 2 語 | 16.0% |
| 3 語以上 | 6.5% |

検索の大半は 1〜2 語で、質問の形になっていたものは 1% 未満でした。この結果から、セマンティック検索やハイブリッド検索に切り替えても結果は良くならないと予想しました。

この仮説を確かめるため、読者が実際に入力した 282 件の検索をそれぞれの方式で実行しました。セマンティック検索の結果は、調整済みのキーワード検索より関連性が低くなりました。ハイブリッド検索の結果の関連性はキーワード検索とほぼ同じでした。上位 10 件の結果の質を測る正規化減損累積利得 (NDCG@10) で比べると、ハイブリッド検索とキーワード検索のスコアの差は 0.02 以内でした。

予想どおり、セマンティック検索とハイブリッド検索は結果を返すまでの時間も長くなりました。どちらの方式も、検索のたびに機械学習モデルでクエリをベクトル埋め込みに変換する処理が先に入るためです。サイト内検索は入力に合わせてその場で結果を返すので、`connect to opensearch from python` と入力していく途中で送られる各クエリのレイテンシをローカルのクラスタで測定しました。以下の表に、検索方式ごとの平均レイテンシを示します。

| 検索方式 | 平均レイテンシ |
| :--- | ---: |
| キーワード | 2 ms |
| セマンティック | 14 ms |
| ハイブリッド | 16 ms |

これらの結果を踏まえて、キーワード検索を使い続けることにしました。クエリの調整でどれだけ結果が良くなったかを測るため、`bool query` や `terms aggregation` のように、ドキュメントの各セクションから 1〜2 件ずつ選んだ典型的な検索 30 件で、調整後のクエリと元のクエリを比較しました。最も関連性の高いページが上位 3 件に入った検索は、元のクエリでは 22 件でしたが、調整後は 28 件になりました。上位 5 件まで広げると 30 件すべてで入っています。検索結果が 0 件になる割合も、2024 年の 15% から 2026 年には 6% 未満に下がりました。現在も結果が 0 件になる検索の多くは、他の製品や無関係な話題など、ドキュメントで扱っていないトピックに関するものです。

検索結果には、ページのタイトル全体と、ナビゲーション上でのページの位置を表示するようにしました。これにより、検索結果が探しているトピックに当てはまるかを判断しやすくなりました。

### OpenSearch の主要な領域ごとの入門ガイド

OpenSearch や特定の領域に初めて触れる方は、新しく用意した入門ガイドのいずれかに沿って進めると、基本をすぐに身につけられます。メインの [Getting started with OpenSearch](https://docs.opensearch.org/latest/getting-started/) ガイドは、OpenSearch と OpenSearch Dashboards のインストールから、データのインデックス作成と検索までを一続きでたどれる構成です。最後は、サンプルのフライトデータセットを使った新しいチュートリアルで締めくくります。その後は [OpenSearch Dashboards の入門ガイド](https://docs.opensearch.org/latest/dashboards/getting-started/)に進めます。このガイドでは、初回のログインから可視化やダッシュボードの作成までを扱います。

他の主要な領域にも、それぞれ入門ガイドがあります。

- [ベクトル検索](https://docs.opensearch.org/latest/vector-search/getting-started/): ベクトルインデックスを作成し、最初の類似検索を実行します。
- [Data Prepper](https://docs.opensearch.org/latest/data-prepper/getting-started/): Data Prepper をインストールし、パイプラインを実行して、Apache のログを OpenSearch に取り込みます。このガイドは、Data Prepper 1.x の内容のままだったページを置き換えるものです。
- [オブザーバビリティ](https://docs.opensearch.org/latest/observing-your-data/ingesting-observability-data/): ログを取り込み、クエリを実行し、パネルを作成します。
- [Security プラグイン](https://docs.opensearch.org/latest/security/getting-started/): クラスタのセキュリティ設定の最初の手順を進めます。

### 実際のクラスタで確認した手順

ページを自分で読む場合でも、AI エージェントに読ませる場合でも、例が動かなければ意味がありません。私たちはサイト全体のドキュメントを見直し、説明をソースコードと突き合わせ、最新バージョンの OpenSearch で例を実行して確認しました。主な取り組みを紹介します。

- **[インストールガイド](https://docs.opensearch.org/latest/install-and-configure/)**: Docker、tarball、RPM、Debian、Windows、Helm、Ansible、Kubernetes Operator の各インストールガイドを手順どおりに 1 ステップずつ実行し、うまくいかなかった手順をすべて修正しました。
- **[言語クライアントのガイド](https://docs.opensearch.org/latest/clients/)**: Java、Python、JavaScript、Go、Ruby、PHP、Rust、.NET の 8 つのクライアントすべてについて、ガイドを書き直して動作を確認しました。各ガイドは現行のクライアントリリースに対応し、すべての言語で同じ例を使っています。そのため、クライアント同士を比べたり、別のクライアントに乗り換えたりしやすくなっています。
- **[Data Prepper](https://docs.opensearch.org/latest/data-prepper/)**: Data Prepper の source、processor、sink、buffer の各ページをすべてソースコードと照合しました。36 のプラグインページで記載が漏れていた 326 個の設定を追加し、新たに記載した設定はそれぞれ稼働中の Data Prepper パイプラインで試しました。あわせて、設定名、デフォルト値、例の誤りを修正しました。
- **[OpenSearch Dashboards](https://docs.opensearch.org/latest/dashboards/)**: 手順とスクリーンショットを現在の UI に合わせて更新しました。また、OpenSearch Dashboards 本体に含まれる 275 個のドキュメントへのリンクを調べたところ、246 個が古くなっていました。そのうち 241 個を upstream で修正したので、新しい OpenSearch Dashboards リリースのヘルプリンクからは正しいドキュメントページが開きます。
- **[Logstash](https://docs.opensearch.org/latest/tools/logstash/)**: ドキュメントを書き直し、OpenSearch 3.9.0、Logstash OSS 8.19.23、Amazon OpenSearch Service のドメインですべての例を試しました。インストール手順は、提供が終了したイメージではなく tarball と Docker を使う内容に変えました。
- **[ローリングアップグレードのラボ](https://docs.opensearch.org/latest/migrate-or-upgrade/rolling-upgrade/rolling-upgrade-lab/)**: 以前のラボは 1.3.7 のクラスタを 2.5.0 にアップグレードする内容で、その手順は 3.x には当てはまりませんでした。更新後のラボでは 2.19.6 のクラスタを 3.9.0 にアップグレードします。

### スタイルのルールと、それを守るためのチェック

ドキュメントには数百人のコミュニティメンバーが貢献しています。書き手が異なるページでも表記をそろえられるように、[OpenSearch Content Style Guide](https://style-guide.opensearch.org/) を公開しました。このスタイルガイドは、ドキュメント、ブログ記事、UI テキスト、エラーメッセージの書き方を扱っています。たとえば、文法、句読点、大文字小文字の使い分けのルールは [Writing Guide](https://style-guide.opensearch.org/WRITING_GUIDE.html) で確認できます。コールアウト、表、コードブロックの記法は [Markdown Formatting Guide](https://style-guide.opensearch.org/MARKDOWN_FORMATTING_GUIDE.html) に、API リファレンスページの構成は [API Style Guide](https://style-guide.opensearch.org/API_STYLE_GUIDE.html) にまとまっています。スタイルガイドは検索できるので、ある用語の正しい書き方をすぐに調べられます。

また、すべての pull request をスタイルガイドに照らしてチェックする Vale のルールも拡充しました。新しく追加したルールの 1 つは、表を導入する文がピリオドではなくコロンで終わっている場合に警告を出します。

## 協力のお願い

本記事で紹介した変更の多くは、読者からのフィードバックがきっかけでした。ページの情報が誤っている、わかりにくい、足りないといった場合は、ページにあるフィードバックフォームを使うか、`documentation-website` リポジトリで [issue を作成](https://github.com/opensearch-project/documentation-website/issues/new/choose)してください。pull request を作成して、修正を直接提出することもできます。詳しくは[コントリビューションガイドライン](https://github.com/opensearch-project/documentation-website/blob/main/CONTRIBUTING.md)を参照してください。

ドキュメントを検証したとき、最も多かった誤りの原因は、コードの変更がドキュメントの更新を伴わずにマージされていたことでした。開発者の方は、ユーザーに影響するコード変更のたびにドキュメントの pull request も作成し、ドキュメントを最新の状態に保つことに協力してください。

以下のヒントを押さえておくと、ドキュメントの pull request のレビューが早く進みます。

### ページの下書き

書き始める前に、その内容がブログ記事向きか、ドキュメント向きかを決めてください。判断に迷う場合は、Blog Style Guide の [Blog post or documentation?](https://style-guide.opensearch.org/BLOG_STYLE_GUIDE.html#blog-post-or-documentation) を参照してください。読者が数か月後にタスクをこなすために探し出す必要がある内容は、ドキュメントに書くべきものです。

ドキュメントを自分で書く場合も、AI エージェントと一緒に書く場合も、以下のリソースが役立ちます。

- [公開されているスタイルガイド](https://style-guide.opensearch.org/)を読むか、エージェントに [Markdown のソースファイル](https://github.com/opensearch-project/documentation-website/tree/main/style-guide)を渡します。
- API テンプレートや手順テンプレートなど、[ページテンプレート](https://github.com/opensearch-project/documentation-website/tree/main/templates)のいずれかをもとに書き始めます。
- ローカルで suggestion レベルを指定して Vale を実行します (`vale --minAlertLevel=suggestion path/to/file.md`)。suggestion レベルのルールは、口語表現、句動詞など、ドキュメントにふさわしくない書き方を指摘します。これらを直すと、ドキュメントが読みやすくなり、他の言語にも翻訳しやすくなります。pull request のチェックではエラーと警告しか報告されないので、これらの suggestion は自分で Vale を実行したときにしか表示されません。

ページをナビゲーションのどこに置くかを把握している必要はありません。配置について疑問があれば、issue や pull request に書き添えてください。ドキュメントのレビューの際に、レビュアーがページの配置を決めます。

### 提出前のテスト

pull request を作成する前に、コードとドキュメントをテストしてください。

- すべての例を稼働中のクラスタで実行します。
- ドキュメントサイトをローカルでビルドし、ページが正しく表示されることを確認します。サイトのレンダリング処理を書き直した結果、ビルド時間は約 7 分から 4 分未満に短くなりました。ビルドを待つ間に飲んでいたコーヒーの時間がなくなって、少し寂しく感じるかもしれません。

## コントリビューターの皆さんへの感謝

この 2 年間、ドキュメントリポジトリには毎年 200 人を超えるコミュニティメンバーが貢献してくれました。OpenSearch を使っている最中に見つけた誤りを 1 行で直すものから、数千行に及ぶ新しいドキュメントまで、さまざまな提出がありました。ドキュメントの改善に協力してくださった皆さん、ありがとうございます。

皆さんからの次の貢献を楽しみにしています。質問があれば、[OpenSearch Slack ワークスペース](https://opensearch.org/slack/)の [#documentation](https://opensearch.slack.com/archives/C052GAV1MQF) チャンネルに参加してください。
