---
title: "[翻訳] OpenSearch の Contribution Ladder ポリシー: コントリビューターからメンテナーへの道筋"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "oss", "community"]
publication_name: "opensearch"
published: true
published_at: 2026-10-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/climbing-the-ladder-understanding-opensearchs-contribution-ladder-policy/

**TL;DR:** OpenSearch の Contribution Ladder ポリシーは、初めてのコントリビューターがメンテナーになるまでの道筋を、実績に基づく透明な形で示したものです。Public、Member、Maintainer の 3 つのロールを定め、それぞれの責任と権限を明確にしているので、誰でも次の段階に進む方法を確認できます。

OpenSearch Project が成長するにつれ、活気があり誰にでも開かれたコミュニティを維持するには、コードだけでは足りなくなってきました。コミュニティメンバーが成長し、リーダーシップを取り、プロジェクトの将来を形作っていくための道筋をはっきり示す必要があります。プロジェクト発足当初から、ロールは Public と Maintainer の 2 つしかなく、その中間を埋める何かが必要だと感じていました。

OpenSearch Project は、この道のりを [**Contribution Ladder** ポリシー](https://github.com/opensearch-project/technical-steering/blob/main/policies/CONTRIBUTION_LADDER.md)として正式に定め、[Technical Steering リポジトリ](https://github.com/opensearch-project/technical-steering)で公開しています。初めてのプルリクエストを出そうとしている人にも、メンテナーを目指している人にも、Contribution Ladder はすべての開発者に向けて、実績に基づく透明な道筋を示します。

本記事では、Contribution Ladder とは何か、なぜ重要なのか、そしてどう登っていけばよいのかを説明します。

## Contribution Ladder が重要な理由

多くのオープンソースのエコシステムでは、気軽に参加するコントリビューターからプロジェクトのメンテナーになるまでの道筋が見えにくくなりがちです。「マージ権限はどうすればもらえるのか」「メンテナーになるには何が必要なのか」といった疑問は、答えが示されないまま残されることがよくあります。

OpenSearch の Contribution Ladder ポリシーは、次の 3 点を定めることでこの問題に対処します。

1. **役割と期待の明確化。** コミュニティの各ロールについて、責任と要件を明文化します。
2. **成長の道筋。** 段階をはっきり示すことで、コントリビューターは関与と影響力をどう広げていけばよいかがわかります。
3. **オーナーシップの分散。** ガバナンスを組織的に拡大し、メンテナーの役割を分担することで、中心となるメンテナーが燃え尽きるのを防ぎます。

## ロール: 初めてのコントリビューターからリーダーまで

このポリシーは段階的なロールを定め、各段階の責任、権限、要件を示しています。

### Public

- **概要:** GitHub アカウントを持つ人なら誰でも当てはまる最初の段階です。正式な承認やオンボーディングを経ずに、Issue の作成とコメント、プルリクエストの提出とレビュー、コミュニティミーティングやフォーラムでの議論への参加ができます。
- **要件:** プロジェクトの[行動規範 (Code of Conduct)](https://github.com/opensearch-project/.github/blob/main/CODE_OF_CONDUCT.md) とコントリビューションガイドラインに従うこと。

### Member

- **概要:** 継続的に活発な貢献をしているコントリビューターで、opensearch-project GitHub organization に正式に追加されます。Issue 管理のツールと、より上位のリポジトリ権限が与えられます。
- **要件:** 1 つ以上のリポジトリで、継続的かつ建設的に参加していること (コード、ドキュメント、Issue のトリアージ、レビューなど)。加えて、その人の成果とコミュニティでの振る舞いを保証する既存のリポジトリメンテナーが推薦者になる必要があります。
- **権限:** organization のメンバーシップ、トリアージレベルの権限 (ラベルの管理、Issue の割り当て、重複のマーク)、プロジェクトの Issue に直接アサインされる資格。

### Maintainer

- **概要:** リポジトリごとに任命される信頼されたリーダーです。技術戦略を定め、開発の方向を決め、プルリクエストをコードベースにマージする際の最終承認を担います。
- **要件:** そのリポジトリの基準に見合う、厚みのある継続的な貢献の実績と長期的なコミットメントがあること。そのうえで、RESPONSIBILITIES.md に記載された正式な推薦プロセスを経ます (*Member* であることが一般的な前段階ですが、必須ではありません)。
- **権限:** 承認とマージの全権限、リポジトリの MAINTAINERS.md ファイルへの記載、リポジトリの技術戦略に関する意思決定権。

## はじめの一歩

はしごを登り始める準備はできましたか。今日から OpenSearch に貢献するには、次の方法があります。

1. **Issue を探す。** [OpenSearch の GitHub organization](https://github.com/opensearch-project) 全体で、good first issue や help wanted のラベルが付いた Issue を探してください。
2. **オープンな PR をレビューする。** 進行中のプルリクエストに参加して、建設的なフィードバックを送ったり、ローカルでテストを実行したりしてください。
3. **会話に参加する。** OpenSearch の[フォーラム](https://forum.opensearch.org/)、[Slack](https://opensearch.org/slack/)、トリアージや TAG の[ミーティング](https://zoom-lfx.platform.linuxfoundation.org/meetings/opensearch-foundation?view=month)で開発者と交流してください。
4. **ポリシーを確認する。** メンテナーロールの推薦と投票の具体的なプロセスについては、[CONTRIBUTION_LADDER.md](https://github.com/opensearch-project/technical-steering/blob/main/policies/CONTRIBUTION_LADDER.md) の全文を参照してください。

*今年、あなたは OpenSearch にどのように貢献しようと考えていますか？*
