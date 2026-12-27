---
title: "[翻訳] 受賞者発表: OpenSearch Agent Skills Hackathon の結果"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ai", "agent", "hackathon"]
publication_name: "opensearch"
published: true
published_at: 2026-09-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/and-the-winners-are-announcing-the-results-of-the-opensearch-agent-skills-hackathon/

**TL;DR:** OpenSearch Project 初のハッカソンが終了しました。4 週間にわたって、参加者は検索、ログ分析、コンプライアンス、運用業務のための agent skill を開発しました。Project のメンテナー、コラボレーター、OpenSearch Ambassador からなる審査員が 5 つの基準で応募作品を評価し、3 つの受賞作品を選びました。受賞した skill には共通の考え方があります。どれも自分の結果を検証し、クラスタには書き込まず、実際の評価の仕組みを備えています。

7 月に [OpenSearch Agent Skills Hackathon を開始](https://opensearch.org/blog/code-that-ships-the-opensearch-agent-skills-hackathon/)したとき、私たちはコミュニティに課題を出しました。OpenSearch ユーザーが実際に抱える問題を解決する [agent skill](https://opensearch.org/blog/unpacked-at-open-source-summit-na-2026-inside-opensearchs-massive-leap-into-the-agentic-era/) を、公式の Project に含められるだけの完成度で作ることです。ハッカソンの期間は 7 月 15 日から 8 月 17 日までで、米国在住者であれば個人でも 2 人のチームでも参加できました。応募作品には、Apache 2.0 ライセンスで公開された動作するコード、わかりやすい README、5 分間のデモ動画が求められました。

審査員は OpenSearch Project のメンテナー、コラボレーター、Ambassador から選ばれ、重み付けした 5 つの観点で各作品を評価しました。観点は、技術的な革新性 (25%)、コミュニティにとっての独創性と有用性 (25%)、運用面の完成度 (20%)、ベンダー中立性と移植性 (15%)、ドキュメントと導入支援 (15%) です。評価基準の全文は[ハッカソンの評価ページ](https://opensearch.org/hackathon-closed/)で公開しています。

上位の作品に共通していたのは、厳密さへのこだわりです。受賞作品は単に動くだけではありません。動くことを自ら示し、推論の過程を見えるようにし、本番環境で運用者が求める制約を守っています。

## 1 位: unclosed、自らの前提から検証するログの根本原因分析

**受賞者:** Ciki Zeng

**GitHub:** [@simpleciki](https://github.com/simpleciki)

**Issue:** [#92](https://github.com/opensearch-project/opensearch-agent-skills/issues/92)

**コード:** [simpleciki/unclosed](https://github.com/simpleciki/unclosed)

**デモ動画:** [YouTube で見る](https://www.youtube.com/watch?v=0bWovQ8BgIU)

レイテンシの急上昇を切り分けたことがある人なら、よくあるパターンを知っているはずです。エージェントが相関するものを見つけ、それを原因として報告し、そこで調査を終えてしまうのです。unclosed は、このパターンを信頼できないものにしている 3 つの具体的な失敗に対処し、この進め方を見直します。1 つ目は、異常そのものが見かけ上のものである可能性です。2 つ目は、原因の探索範囲が狭すぎる可能性です。3 つ目は、導いた説明が手元の証拠と照らし合わせて検証されていない可能性です。skill は、それぞれに対応する確認を通過しない限り先へ進みません。

**前提の監査:** 原因を探す前に、観測された異常が実在するかを確認します。`@timestamp` をずらすバックフィルは、レイテンシの急上昇とまったく同じように見えることがあります。この手順を省いたエージェントは、実在しない異常を追いかけることになります。

**仮説ツリー:** 1 本の筋だけを追って、最初に見つかったもっともらしい相関で止まることはしません。unclosed は仮説を明示的なツリーとして探索し、追わないと判断した枝も含めてすべての枝を記録します。

**説明が閉じているかの確認:** 400 ms の性能劣化のうち 8 ms しか説明できない原因候補は、説明になっていません。skill は、その導出で差を本当に説明しきれるかを必ず計算で確かめます。

この skill は「この異常の原因は X です」とユーザーに伝えることはありません。成果物は探索の記録そのものです。すべてを後から検証できる記録を残すことで、推論の過程を見えるようにしています。クラスタに対しては read-only で動作し、主に OpenSearch PPL を使い、どのディストリビューションでも動きます。プロジェクトにはラベル付きのテストコーパスが含まれており、最も重要なケースも収録されています。急上昇は実際に起きているのに、原因を特定できないケースです。

審査員は、この skill が確信ありげな推測を 1 つ返すのではなく、本当の意味で多段階の根本原因分析を行う点を評価しました。証拠の連鎖がすべてつながらない限り、unclosed は原因を名指ししません。この種のツールでは珍しい規律です。テストと運用ツールはすべての応募作品の中で最も充実しており、pull request 自体にも深いエンジニアリングの力量が表れていました。

## 2 位: GDPR Forget-Me Agent Skill

**受賞者:** Jeff Zemerick

**GitHub:** [@jzonthemtn](https://github.com/jzonthemtn)

**Issue:** [#84](https://github.com/opensearch-project/opensearch-agent-skills/issues/84)

**コード:** [philterd/opensearch-agent-skill-right-to-be-forgotten](https://github.com/philterd/opensearch-agent-skill-right-to-be-forgotten)

**デモ動画:** [YouTube で見る](https://www.youtube.com/watch?v=L-GNAxupT7w)

GDPR の「忘れられる権利」は一見単純に思えますが、キーワード検索では見つからないデータまで考えると簡単ではありません。GDPR 前文第 26 項 (Recital 26) では、間接的な言及によって特定できる場合も、その人は識別可能とされます。提出された issue では、例として「3 月末に退職した、インシデント #4091 の対応中にオンコールだった唯一のシニアフロントエンドエンジニア」を挙げています。名前も社員 ID も含まれていませんが、これも見つけ出して消去できなければならない個人データです。

GDPR Forget-Me Agent Skill はこの抜けを埋めます。名前、メールアドレス、電話番号、IP アドレスといった直接的な識別子による検索に加えて、BM25 とニューラルベクトル検索を組み合わせたハイブリッド検索を使い、名前は出てこないものの人物が描写されているレコードを見つけます。そのうえで候補ごとに推論して確信度をスコア化し、墨消しすべき識別箇所を正確に抜き出します。

安全性の設計には、この領域のデータの機微さが反映されています。

**read-only の徹底:** すべての操作は、レビュー可能な curl スクリプトとして出力されます。対象のドキュメントは (index, `_id`) で厳密に指定し、広い範囲を対象にするクエリは使いません。skill がクラスタに書き込むことはありません。

**リーガルホールドへの配慮:** リーガルホールド中と指定されたインデックスについては、処理そのものを拒否します。

**ハッシュチェーンによる監査証跡:** 実行のたびに消去証明書を作成し、GDPR 第 5 条第 2 項と第 30 条が求める証拠を残します。

**ベンダー中立性:** 埋め込みモデルは ML Commons を通じてクラスタ内でローカルに実行されるため、テキストがデプロイ環境の外に出ることはありません。モデルが使えない場合は BM25 だけで検索します。どの OpenSearch ディストリビューションでも動作します。

プロジェクトには、合成データによる評価コーパスと、Enron のメールデータセットを使って正解データを作る手法が含まれています。この手法には、コーパス自体に正解が含まれてしまわないように設計したマスキング手順も含まれます。

審査員は、この skill が BM25 と k-NN 検索を組み合わせ、ランク融合によってドキュメント検索を最適化するハイブリッド検索を使っていることを確認しました。SHA-256 のハッシュチェーンによる監査証跡は改ざん検知を備えており、ライブラリ、スクリプト、テストの間でファイル数はすべて正確に一致していました。CI が GitHub Actions 上で Python 3.11 と 3.12 に対して実行されていることも確認され、リーガルホールドの制御が意図どおりに動作することも検証されました。

## 3 位: slow-query-doctor、遅いクエリを診断して修正による改善を実証する

**受賞者:** Gorav Soni

**GitHub:** [@goravsoni](https://github.com/goravsoni)

**Issue:** [#122](https://github.com/opensearch-project/opensearch-agent-skills/issues/122)

**コード:** [goravsoni/slow-query-doctor](https://github.com/goravsoni/slow-query-doctor)

**デモ動画:** [YouTube で見る](https://www.youtube.com/watch?v=5OSK5IRhntk)

性能トラブルシューティングの助言は簡単に見つかりますが、検証済みの性能改善を手に入れるのは簡単ではありません。slow-query-doctor は、OpenSearch で最もよくある悩みの 1 つについて、この差を埋めます。特定の検索クエリがなぜ遅いのかを突き止めるという悩みです。

skill は Profile API を使ってクエリをプロファイリングし、クエリフェーズ、集計、フェッチのどこで実際に時間がかかっているかを特定します。さらにクエリ本文を調べて、ドキュメントに記載されているレイテンシ悪化の典型的なパターンを探します。たとえば、先頭のワイルドカード、`script_score` によるスコアリング、`from`/`size` による深いページネーションなどです。ノードレベルの API が使える場合は、search スレッドプールでのリクエスト拒否や、サーキットブレーカーの作動も確認します。

この skill の特徴は検証の仕組みです。検索クエリを実行してもクラスタの状態は変わらないため、skill は元のクエリと書き換えたクエリの両方を実行し、実際の前後のレイテンシを報告します。改善幅は主張ではなく計測値です。`eager_global_ordinals`、force merge、レプリカ数の変更など、実際に状態を変える操作は、運用者が実行するランブックとして提示します。skill 自身はこれらを実行しません。

プロジェクトには、多数のユニットテスト、Docker 上で動く 4 つのライブシナリオ、ルーティングとルール順守の挙動を対象にした 11 件の LLM-as-judge 評価が含まれています。ライブシナリオでは、インデックスにデータを投入し、遅いとわかっているクエリをプロファイリングします。セルフマネージド、Docker、Kubernetes、マネージドサービスを問わず、OpenSearch 1.x 以降のどのディストリビューションでも動作するように作られています。Python 標準ライブラリと curl 以外の依存関係はありません。

審査員は、この skill が OpenSearch Profile API を実用的な診断ツールに仕立てている点を高く評価しました。ドキュメントに記載されたレイテンシ悪化のパターンを指摘するだけでなく、クエリのどこで実際に時間がかかっているかを確かめます。書き換えを提案するときは両方のバージョンを実行し、推測ではなく実際の前後の実行時間を報告します。

## 共通する考え方

受賞作品を振り返ると、OpenSearch コミュニティがエージェント向けのツールでどこへ向かっているかを示すパターンが見えてきます。3 つの skill には次の共通点があります。

**主張ではなく証明する:** どの skill も最初の答えをそのまま信用せず、自分で検証を行います。

**クラスタに書き込まない:** 状態を変える操作はすべて人がレビューできる形で出力し、黙って実行することはありません。

**実際の評価を備えている:** テストコーパス、ラベル付きデータセット、ライブシナリオ、LLM-as-judge の評価環境を用意しています。ユニットテストだけでなく、skill がどう動作し、どこで失敗するかを示す証拠があります。

**どこでも動く:** OpenSearch の API だけを使い、プロプライエタリな依存関係を持たず、Apache 2.0 ライセンスで公開されています。

これらの特徴は審査基準で指定したものではありません。別々のチームが別々の問題に取り組む中で、同じテーマが自然に現れたのは興味深いことです。OpenSearch コミュニティは、エージェント向けのツールに規律を持って慎重に取り組んでいます。説明責任を果たせて、透明性があり、本番環境で信頼できるように設計されたエージェントを優先しているのです。

## 今後の予定

ハッカソンで選ばれた skill は、公式の [OpenSearch Agent Skills リポジトリ](https://github.com/opensearch-project/opensearch-agent-skills)にコントリビュートされる可能性があります。そうなれば、これらのプロジェクトは世界中の開発者コミュニティの目に触れることになります。

受賞者は、2026 年 9 月 22〜24 日にカリフォルニア州サンノゼで開催される [OpenSearchCon North America](https://events.linuxfoundation.org/opensearchcon-north-america/) で、自分の skill をライブで発表するよう招待されています。

今回は OpenSearch Project にとって初めてのハッカソンで、当初から繰り返し開催できる枠組みを作ることを目指していました。今回の対象は米国の参加者に限りましたが、今後は世界中の開発者が参加できるイベントを企画したいと考えています。今回参加できなかった方も、OpenSearch 向けの agent skill 開発には引き続き参加できます。まずは作り始めてみてください。Slack の [#hackathon](https://opensearch.slack.com/archives/C0B1L73S4QZ) チャンネルで議論に加わり、[OpenSearch Agent Skills](https://opensearch.org/agent-skills/) を実際に試してみてください。今後の情報は [opensearch.org](https://opensearch.org) で確認できます。

受賞者の皆さん、おめでとうございます。応募してくださった皆さん、丁寧に審査してくださった審査員の皆さん、そしてこの初めてのハッカソンを成功に導いてくれた OpenSearch コミュニティに感謝します。
