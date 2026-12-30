---
title: "[翻訳] Key Lime Interactive と実施したユーザビリティ調査: Admin Panel のワークフロー"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchdashboards", "ux", "usability"]
publication_name: "opensearch"
published: true
published_at: 2023-06-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-partners-with-key-lime-interactive-for-usability-studies-admin-panel-workflows/

ユーザーとテクノロジーのやり取りがうまくいくかどうかは、ユーザビリティに大きく左右されます。ソフトウェアにおける [ユーザビリティ](https://www.computer.org/csdl/magazine/co/2023/02/10042076/1KEtnA3u67S) とは、ユーザーが製品を理解し、使い方を覚え、実際に使えるかどうかを指します。

オープンソースソフトウェア (OSS) ではユーザビリティやユーザーエクスペリエンス (UX) の問題が考慮されていない、という [見方が一般的](https://firstmonday.org/ojs/index.php/fm/article/download/1018/939?inline=1) です。こう見られる理由には、以下のようなものがあります。

- オープンソースのコントリビューターは開発者であることが多く、エンドユーザーではない。
- ユーザビリティの専門家が OSS プロジェクトに関わることは少ない。
- OSS プロジェクトの開発者は、ユーザビリティよりも機能を重視しがちである。
- ユーザビリティの問題は、機能の問題に比べて具体的に記述したり、分担したりするのが難しい。
- ユーザビリティを考慮した設計は、コーディングより前に行う必要がある。
- OSS プロジェクトには、質の高いユーザビリティ改善に取り組むためのリソースが足りない。

こうした見方に対処するため、OpenSearch Project チームは今後の UX 改善の基準となる指標を定めました。今年の [OpenSearch Project 第 1 四半期コミュニティ調査](https://opensearch.org/blog/q1-survey-results/) では、コミュニティメンバーの 48.8% が OpenSearch で管理者のロール (Admin) を担っていると回答しました (参考文献 3)。Admin は OpenSearch のアセットとユーザーの管理を担当しており、Producer や Consumer といった、その先にいるユーザーの体験やユーザビリティの質を左右する重要な立場にあります。そこで最初のベースライン調査では、Admin にとってのユーザビリティを評価しました。[Key Lime Interactive (KLI)](https://keylimeinteractive.com/) と協力し、[パートナー、コミュニティメンバー、ユーザー 20 名 (以下、参加者) を対象としたユーザビリティ調査](https://forum.opensearch.org/t/looking-for-opensearch-usability-study-candidates/13045) を実施しました (参考文献 4)。調査では、20 名の参加者に [Admin Panel のワークフロー](https://github.com/opensearch-project/index-management-dashboards-plugin/issues) から 7 つのタスクに取り組んでもらいました。この 7 つのタスクは、インデックスやインデックスライフサイクルの作成・管理など、OpenSearch で最もよく使われるデータ管理機能を対象としています。

以下の図に、初回調査の参加者の所在地を示します。

![study participant map](/images/opensearch-partners-with-key-lime-interactive-for/8b530355b410.png)

参加者は OpenSearch バージョン 2.6 を操作しました。各タスクの結果は、成功、失敗、補助付き成功のいずれかで評価しました。参加者のインターフェース操作の成功率は比較的高い結果となりました。7 つのタスクのうち 6 つで成功率が 65% 以上、2 つで成功率が 100% でした。140 回のサブタスクの試行のうち、107 回が成功 (約 76%)、25 回が失敗 (約 18%)、8 回が補助付き成功 (約 6%) でした。全体として、今回評価したタスクについて、OpenSearch 2.6 の Admin ユーザーはインターフェースを非常に使いやすいと評価しました。

Admin が行う必要のあるタスクは他にもあります。たとえば、クラスターの設定と監視、ストレージとデータ取り込みの管理です。これらのタスクには現在ユーザーインターフェースがありませんが、KLI は今回の調査の機会を使ってこれらについてもフィードバックを集めました。参加者からは、複雑なタスクを簡単にしてほしいという意見が出ました。具体的には、インデックス管理ポリシーの作成を 2 段階の仕組みにし、1 つの画面でより多くの操作ができるように手順を整理したうえで、どこからタスクを始めて次に何をすればよいかを明確に示すことを検討すべきだという意見です。また、インデックスやテンプレートの命名でつまずかないように、オートコンプリート、ツールチップ、ドロップダウンによる入力補助を用意するとよいという意見もありました。参加者は、データの消失やダウンタイムを防ぐために、移行、セキュリティ、監視を中心として、より統一された解決策が必要だとも指摘しました。最後に、Admin 向けの通知については、通知の動作と表示位置を一貫させることを検討してほしいというフィードバックがありました。

OpenSearch の Admin は、アセットとユーザーの管理を通じて、その先にいるユーザーの体験に影響を与える重要な立場にあります。今後の調査では範囲を広げ、インフラストラクチャのセットアップやその他の管理タスクにおける Admin の体験、Producer と Consumer の体験、さらに検索と分析の違いを踏まえた個別のフローのユースケースを対象にする予定です。今回の調査結果からは、現時点で OpenSearch バージョン 2.6 の Admin Panel のワークフローは、ユーザビリティの面で比較的高い成功率を示しているといえます。

## 参考文献

1. Rajanen, M. "Open Source Usability and User Experience" in Computer, vol. 56, no. 02, pp. 106-110, 2023.
   doi: [10.1109/MC.2022.3219634](https://ieeexplore.ieee.org/document/10042076).
2. Nichols, D. M. and Twidale, M. B. "The Usability of Open Source Software,"
   https://firstmonday.org/ojs/index.php/fm/article/download/1018/939?inline=1
3. Sundar, A. "OpenSearch Project Q1 community survey results,"
   https://opensearch.org/blog/q1-survey-results/
4. Sundar, A. "Looking for OpenSearch usability study candidates!",
   https://forum.opensearch.org/t/looking-for-opensearch-usability-study-candidates/13045
