---
title: "[翻訳] OpenSearch におけるバックポートの自動化"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "github", "githubactions", "ci"]
publication_name: "opensearch"
published: true
published_at: 2022-03-04
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/auto-backport-in-opensearch/

OpenSearch では、リリースブランチを main ブランチと分けて管理し、いつでもリリースできる状態を保つために、バックポートを日常的に行っています。本記事では、チームがこれまで OpenSearch でバックポートを手作業でどう進めてきたか、そしてその作業を効率化して複数のリポジトリで使えるようにするために、どのように自動化に取り組んだかを紹介します。

## 背景

[バックポート](https://github.com/opensearch-project/.github/blob/main/RELEASING.md#backporting) とは、セマンティックバージョニングに従って、main ブランチの特定のコミットをリリースブランチに cherry-pick する作業です。以前の OpenSearch では、開発者がコミットを main ブランチからリリースブランチへ自分で cherry-pick してバックポートしていました。この方法は手間がかかるうえ、リリース前にバックポートが漏れる原因にもなります。

この手間を減らすため、チームはバックポートの一連の作業を自動化する独自機能を備えた [backport](https://github.com/opensearch-project/OpenSearch/blob/main/.github/workflows/backport.yml) GitHub Action を作りました。

## 課題と得られた知見

backport GitHub Action は、元のプルリクエスト (PR) に所定のラベルが付いていると、バックポート用の PR を自動で作成します。元の PR がマージされると、GitHub Action は新しいブランチを作成し、そこに元のコミットを cherry-pick してからブランチを push し、バックポート PR を作成します。

本記事では、自動バックポートを導入する過程で直面した課題と、それらを段階的に解決していった方法を紹介します。

1. 当初、バックポートのワークフローには、`GITHUB_TOKEN` を使ってバックポート用ブランチから PR を作成する権限がありませんでした。`GITHUB_TOKEN` は、ワークフロー内で別途指定しない限り、すべてのスコープで読み取り権限しか持たないためです。この問題は、ワークフローファイルに [`permissions`](https://docs.github.com/en/actions/security-guides/automatic-token-authentication#permissions-for-the-github_token) キーを追加し、必要なスコープ (今回は `pull-requests` に関するもの) を与えることで解決しました。ただし、この権限設定は `pull_request` イベントで実行される場合には適用されません。`pull_request` イベントで書き込み権限を得られるのは PR がソースリポジトリ内のブランチから作成された場合だけで、別のリポジトリからの PR には書き込み権限が与えられないためです。このケースには [`pull_request_target`](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#pull_request_target) イベントを使えます。

2. 元になった [backport](https://github.com/tibdex/backport) GitHub Action は、`backport-${pullRequestNumber}-to-${base}` という形式の名前でバックポート用ブランチを作成していました。この名前はリポジトリの他のブランチ保護ルールと衝突していました。GitHub Action のブランチ名をカスタマイズする機能を使うと、リポジトリ上で独自の名前を持つブランチにも正しい権限を維持できます。たとえば、ブランチ名のプレフィックスとして `backport/backport-${pullRequestNumber}` を渡すと、ワークフローは自動バックポート用に `backport/backport-${pullRequestNumber}-to-${base}` という名前のブランチを作成します。

3. バックポート用に自動生成された PR でも、通常の PR と同じく、必要な継続的インテグレーション (CI) のワークフローをすべて実行する必要があります。CI を実行すれば、バックポート PR がリリースブランチ上で問題なく動くかを検証でき、互換性のない変更のマージを防げます。しかし、GitHub の[ドキュメント](https://docs.github.com/en/actions/using-workflows/triggering-a-workflow#triggering-a-workflow-from-a-workflow)によると、ワークフロー内で `GITHUB_TOKEN` を使って行った操作は、新しいワークフローの実行をトリガーできません。つまり、backport GitHub Action が元の PR に対して実行され、そのワークフローからバックポート PR を作成しても、他のワークフローはトリガーされません。この問題は、必要な権限を持つシンプルな GitHub App を作成し、`GITHUB_TOKEN` の代わりにその GitHub App にバックポート PR を作成させることで解決しました。

4. バックポートのワークフローが作成したブランチは、リポジトリ上に作られます。バックポート PR がマージされた後もこれらのブランチは残り続けるため、リポジトリから手作業で削除する必要がありました。バックポート PR のマージ後にそのソースブランチを自動で削除する機能を組み込めば、一連の作業をすべて自動化できます。リポジトリ上のブランチを整理された状態に保てるうえ、バックポートのワークフローが自分で作ったブランチを自分で片付けられるようになります。リリースブランチに設定した[自動削除](https://github.com/opensearch-project/OpenSearch/blob/main/.github/workflows/delete_backport_branch.yml)ワークフローが、PR のマージ後に自動バックポート用のブランチを削除します。

## 現在の機能

これらの知見を踏まえた、現在の自動バックポートの仕組みは以下のとおりです。

1. 自動バックポートは、[PR](https://github.com/opensearch-project/OpenSearch/pull/2094) に `backport <release-branch>` という形式のバックポートラベルを付けることでトリガーされます。ラベルが付いた PR がマージされると、自動バックポートのワークフローが実行され、[バックポート PR](https://github.com/opensearch-project/OpenSearch/pull/2106) が作成されます。

2. バックポート PR の作成には GitHub App を使います。これにより、バックポート PR でも CI ワークフローがトリガーされます。

3. バックポート PR がマージされると、その PR のバックポート用ブランチは自動で削除されます。

![](/images/auto-backport-in-opensearch/31a6087e061f.png)

## おわりに

このような自動化の仕組みは、プロジェクトが手間をかけずに、より早くリリースへたどり着く助けになります。本記事では、チームがバックポートの自動化をどのように進めてきたかを紹介し、そこで得た知見をコミュニティと共有したいと考えました。同じような自動化に取り組むほかのオープンソースプロジェクトの参考になればと思います。この種の自動化についてのフィードバックやご意見をいつでもお待ちしています。
