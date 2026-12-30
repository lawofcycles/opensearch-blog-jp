---
title: "[翻訳] ユーザーからコントリビューター、そしてメンテナーへ: OpenSearch の検索関連性プラグインに関わった道のり"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "oss", "search", "community"]
publication_name: "opensearch"
published: true
published_at: 2026-06-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/from-user-to-contributor-to-maintainer-my-journey-with-opensearch-search-relevance/

2 年前の私は、Cloudera で OpenSearch を使う一ユーザーでした。クエリを実行し、設定をチューニングし、ときには納得のいかない検索結果に頭を抱えていました。今は OpenSearch の検索関連性 (search relevance) プラグイン ([dashboards-search-relevance](https://github.com/opensearch-project/dashboards-search-relevance) と [search-relevance](https://github.com/opensearch-project/search-relevance)) のメンテナーを務めています。本記事では、そこに至るまでの経緯と、その過程で学んだことを書きます。

## きっかけはコードではなく好奇心だった

最初にお伝えしておきたいことがあります。私がメンテナーになるまでの道のりは、プルリクエストから始まったわけではありません。始まりは感謝の気持ちでした。

私は Cloudera で 2 年以上 OpenSearch を使っており、この製品が心から気に入っています。OpenSearch は私たちにとって大きな意味がありました。それまで別の製品に支払っていた 100 万ドル規模のサブスクリプションを、OpenSearch で置き換えることができたからです。

![](/images/from-user-to-contributor-to-maintainer-my-journey/4cd10c101ca6.png)

そうした成果を自分の目で見て、OpenSearch を作ってきたコミュニティに恩返しをしたいと思うようになりました。そこでコードベースを調べ始め、コミュニティの人たちとつながりを作り始めました。もっと深く関わる方法を探していたときに [OpenSearch の Meetup ページ](https://www.meetup.com/opensearch/events/)を見つけ、毎週 Search Triage のミーティングが開かれていることを知りました。参加してみたのですが、振り返ると、すべてが本当に始まったのはこのミーティングだったと思います。

そのミーティングでは、検索関連性について、つまりユーザーが検索結果をどう評価するのか、ツールでその作業をどう改善できるのかが議論されていました。それを聞いているうちに、ふと気づいたことがありました。検索関連性は単なる機能領域ではなく、技を磨いていく分野だったのです。Eric Pugh のような人たちと話すうちに、私はこの分野が本当に好きになっていきました。OpenSearch コミュニティについて言っておきたいのは、誰も私を部外者のように扱わなかったことです。質問すれば答えてくれましたし、取り組める issue を教えてくれました。続けて参加するよう励ましてもくれました。

私は毎週欠かさず参加し続けました。そのうちに、ただ聞いているだけの立場ではなくなっていきました。自分の意見を持つようになり、このプラグインがこの先どうなるのかを気にかけるようになったのです。

## 最初のプルリクエスト

Triage ミーティングと GitHub の issue に十分な時間をかけたので、コードベースのことはわかってきました。そこで、そろそろコードでコントリビュートしようと決めました。

![](/images/from-user-to-contributor-to-maintainer-my-journey/9ed31271536c.png)

バックエンドへの最初の PR は、私の普段の作業スタイルに深く関係するものでした。私はふだんデバッガを使って作業します。コードを理解するにはそれが一番だからです。search-relevance プロジェクトをローカルにセットアップしたとき、ある問題に遭遇しました。[Java Debug Wire Protocol (JDWP) の設定が重複していた](https://github.com/opensearch-project/search-relevance/pull/296)ため、デバッガを接続した状態で統合テストを実行すると、JVM Tool Interface (JVM TI) エージェントの読み込みに失敗していたのです。2 つのファイルで計 2 行を修正すると、手元では動くようになりました。ローカルの変更として持っておくだけにして、そのままデバッグを続けることもできました。それでも、これはコントリビューションになるかもしれない、同じ問題に遭遇した人が他にもいるかもしれない、と考えたのです。正直なところ、こんな小さな変更がマージされるとは思っていませんでしたが、マージされました。

このとき学んだのは、コミュニティの役に立つものはすべて重要だということです。他の誰かが同じ問題で困らずに済むなら、小さすぎるコントリビューションはありません。

フロントエンド側の最初のコントリビューションは、[Query Set で GUID によるフィルタリングをサポートする](https://github.com/opensearch-project/dashboards-search-relevance/pull/687)小さな機能でした。ユーザーが一意の識別子で絞り込めるようにするものです。これも大きな変更ではありませんでしたが、Dashboards プラグインの書き方のパターン、レビューの流れ、コントリビュートの進め方を知ることができました。

初期のこうした PR から、大事なことを学びました。コントリビューションの大きさは、コントリビュートするという行為そのものほどには重要ではないということです。どれほど小さな PR でも、プロジェクトを大切に思っていることを示すものになります。

## 勢いをつける: バグ修正から機能開発へ

最初のいくつかのコントリビューションを終えるころには、コードベースを理解し、関わっている人たちのことも知っていました。Triage ミーティングで得た背景知識もありました。そこで、もっと大きな作業を引き受けるようになりました。

この期間に、私はフロントエンドとバックエンドの両方のリポジトリにコントリビュートしました。特に誇りに思っているものをいくつか紹介します。

**バックエンド ([search-relevance](https://github.com/opensearch-project/search-relevance))**

- ハイブリッド検索 (キーワード検索とベクトル検索の結果を組み合わせる検索) で使う重み生成ロジックの[浮動小数点精度のバグ](https://github.com/opensearch-project/search-relevance/pull/308)を修正しました。このバグにより、誤った検索品質メトリクスが出力されていました。
- 選択画面に評価 (judgment) が未完了のレーティンググループが表示される問題に対応するため、[List Judgments API にステータスによるフィルタリング](https://github.com/opensearch-project/search-relevance/pull/304)を追加しました。この修正には、judgment オブジェクトのライフサイクル全体を理解する必要がありました。
- [メトリクス計算に judgment のしきい値](https://github.com/opensearch-project/search-relevance/pull/394)を導入し、検索品質の測り方をユーザーがより細かく制御できるようにしました。
- 評価に使える[検索品質メトリクスの種類を増やしました](https://github.com/opensearch-project/search-relevance/pull/397)。
- [実験 (experiment) に名前と説明を付けられる](https://github.com/opensearch-project/search-relevance/pull/408)機能を作りました。実験の中核となるワークフローに手を入れる変更でした。

**フロントエンド ([dashboards-search-relevance](https://github.com/opensearch-project/dashboards-search-relevance))**

- [クエリ入力欄をリサイズ可能にしました](https://github.com/opensearch-project/dashboards-search-relevance/pull/791)。UX を大きく見直す変更で、比較画面がずっと使いやすくなりました。
- ユーザーから要望のあった、[UI から Query Set を手動で作成する機能](https://github.com/opensearch-project/dashboards-search-relevance/pull/754)を作りました。
- [Single Query Comparison の UI で Search Configuration を再利用できる](https://github.com/opensearch-project/dashboards-search-relevance/pull/727)機能を作り、それまでばらばらだったワークフローの各部分をつなげました。
- [Judgment の詳細ページの UX を改善](https://github.com/opensearch-project/dashboards-search-relevance/pull/713)し、ユーザーが judgment データを扱いやすくしました。
- ユーザーに影響が出ていた、[judgment のレーティング削除に関する長く残っていたバグ](https://github.com/opensearch-project/dashboards-search-relevance/pull/751)を修正しました。修正にあたっては状態管理の一部を設計し直しました。

この一覧からもある程度の経緯は読み取れます。しかし、本当に伝えたいのはプルリクエストとプルリクエストの間にあった出来事です。

## コード以外の仕事: git log に残らない作業

オープンソースには、私が深く共感している原則があります。OpenSearch の世界に入って、コミュニティの健全さはコードの品質と同じくらい重要だと理解しました。OpenSearch の設立理念には、このプロジェクトはコミュニティのためのものであり、コミュニティによって作られるものだと明確に書かれています。

私はこの考えを胸に刻みました。コードを書く以外に私が行ったコントリビューションを紹介します。

**issue を起票してロードマップづくりに関わる。** dashboards-search-relevance と search-relevance の両リポジトリに、いくつもの issue を起票しました。製品を使う中や Triage での議論の中で見つけたバグの報告、機能のリクエスト、改善の提案です。[#766](https://github.com/opensearch-project/dashboards-search-relevance/issues/766)、[#747](https://github.com/opensearch-project/dashboards-search-relevance/issues/747)、[#753](https://github.com/opensearch-project/dashboards-search-relevance/issues/753) などは、私自身や他の人が取り組む PR につながりました。明確で範囲のはっきりした issue を起票することは、それ自体がコントリビューションです。メンテナーは優先順位を付けやすくなり、他のコントリビューターは取り組む対象を見つけられます。

**放置された issue をクローズする。** [#58](https://github.com/opensearch-project/dashboards-search-relevance/issues/58)、[#103](https://github.com/opensearch-project/dashboards-search-relevance/issues/103)、[#494](https://github.com/opensearch-project/dashboards-search-relevance/issues/494)、[#528](https://github.com/opensearch-project/dashboards-search-relevance/issues/528)、[#608](https://github.com/opensearch-project/dashboards-search-relevance/issues/608)、[#706](https://github.com/opensearch-project/dashboards-search-relevance/issues/706) といった古い issue のトリアージとクローズを手伝いました。まだ対応が必要かどうかを確認したり、背景情報を補足したり、すでに解決済みであることを確かめたりしました。こうした整理作業は地味ですが欠かせません。issue トラッカーが整理されていることは、プロジェクトが健全であることの表れです。

**他の人のコードをレビューする。** [#723](https://github.com/opensearch-project/dashboards-search-relevance/pull/723)、[#672](https://github.com/opensearch-project/dashboards-search-relevance/pull/672)、[#400](https://github.com/opensearch-project/search-relevance/pull/400)、[#360](https://github.com/opensearch-project/search-relevance/pull/360) などの PR をレビューしました。コードレビューは最も多くを学べる場です。他の人が問題をどう解決するのかを知り、エッジケースに気づき、他のコントリビューターとの信頼関係を築くことができます。

**RFC を書く。** [search-relevance プロジェクトの RFC](https://github.com/opensearch-project/search-relevance/issues/402) を書きました。実装のコードを 1 行も書く前に設計の変更を提案し、コミュニティからフィードバックを募りました。

## メンテナーになることについて学んだこと

メンテナーは、自分から応募してなる昇進のようなものではありません。すでにその役割を果たしていることを認めてもらうものです。メンテナーの話が出たころには、私は長い間コードをレビューし、issue を起票し、バグをトリアージし、機能をコントリビュートし、Triage ミーティングに毎回参加していました。肩書きは、すでに事実になっていたことを正式なものにしただけでした。

OpenSearch のプラグインでも他のオープンソースプロジェクトでも、メンテナーを目指している人に伝えたいことがあります。

**まず製品を使う。** 私はオープンソースのコードを 1 行も書く前に、Cloudera で 2 年間 OpenSearch を実際に使っていました。実務で使った経験があったので、ユーザーにとって何が重要か、どのバグがつらいか、どの機能が状況を変えるかを感覚的に判断できました。製品を理解する前に、コードのコントリビュートを急がないでください。

**コードベースではなくコミュニティから始める。** Triage ミーティングに参加して、話を聞き、質問し、優先順位を理解してください。そうすれば、いざ PR を出すときに当て推量ではなく、プロジェクトの方向性に沿ったものになります。

**自分の状況に合った issue を選ぶ。** 私のバックエンドへの最初の PR は JVM のデバッグ設定に関するものでした。コードを深く理解するためにデバッガを使うのが好きなので、その問題に遭遇したのです。フロントエンドへの初期の PR は、小さなフィルタリング機能でした。自分の普段の習慣から自然にたどり着くところから始めて、そこから範囲を広げてください。

**誰にも称賛されない作業をする。** issue を起票し、放置された issue をクローズし、PR をレビューし、RFC を書き、ドキュメントを更新してください。こうしたコントリビューションは GitHub のアクティビティグラフには表れませんが、どんな機能追加の PR よりも早くメンテナーとの信頼関係を築けます。

**根気よく続ける。** 私は初めて Triage ミーティングに参加してから、およそ 1 年かけてメンテナーになりました。近道はありません。参加し続け、継続的にコントリビュートすれば、後はついてきます。

## 今後の予定

私は最近、OpenSearch の検索関連性プラグイン ([dashboards-search-relevance](https://github.com/opensearch-project/dashboards-search-relevance) と [search-relevance](https://github.com/opensearch-project/search-relevance)) のメンテナーになりました。ただ、肩書きが変わっても、思ったほど変化はありません。PR をレビューし、issue を起票し、Triage ミーティングに参加し、OpenSearch を使うすべての人にとって検索関連性のツールがより良くなるようにコードを書く、という同じ作業を続けています。

それに加えて、OpenSearch のコアの検索機能にもコントリビューションを広げたいと考えています。そこには探求しがいのある奥深さがあり、エンジンをさらに深いレベルで理解したいと思っています。正直に言えば、途中で別のプラグインに惹かれたら、その好奇心にも従うつもりです。それがこれほど大きなプロジェクトの良いところです。学ぶことは常にありますし、人手を必要としているコードベースの一角もいつもどこかにあります。

私が一番楽しみにしているのは、他の人が同じ道をたどる手助けをすることです。本記事を読んで、自分も OpenSearch にコントリビュートできるだろうかと考えているなら、答えは「できる」です。コミュニティは新しい人を歓迎していますし、メンテナーは協力的で、プロジェクトは本当の意味でオープンです。許可は要りません。始めるだけでいいのです。

[OpenSearch Slack](https://opensearch.org/slack.html) で声をかけたり、[Triage ミーティング](https://www.meetup.com/opensearch/events/)に参加したり、[good first issue](https://github.com/opensearch-project/dashboards-search-relevance/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) に取り組んだりしてみてください。そこでお会いしましょう。

Prithvi S は Cloudera の Staff Software Engineer で、OpenSearch の [dashboards-search-relevance](https://github.com/opensearch-project/dashboards-search-relevance) プラグインと [search-relevance](https://github.com/opensearch-project/search-relevance) プラグインのメンテナーです。[GitHub](https://github.com/iprithv) でも活動しています。
