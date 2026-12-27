---
title: "[翻訳] 現代の企業に向けてログ分析を再構想する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ppl", "observability", "log"]
publication_name: "opensearch"
published: true
published_at: 2025-10-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/reimagining-log-analytics-for-the-modern-enterprise/

データ量が爆発的に増え続ける中で、多くの組織は、コストを膨らませずにログを管理・分析し、そこから価値を引き出すにはどうすればよいかという重要な課題に直面しています。Splunk のような従来のプロプライエタリなソリューションは年々高価になっており、各チームはより持続可能なオブザーバビリティの方法を探しています。

## 増え続けるログ管理のコスト

データ量が急増するにつれて、従来のログ分析プラットフォームのライセンス料も上がっていきます。多くの組織は、コストに見合う価値が得られないまま IT 予算を圧迫するほどコストが膨らみ続ける、という苦しい状況から抜け出せずにいます。そこで登場するのが、状況を大きく変えつつあるオープンソースの代替手段、OpenSearch です。

## Piped Processing Language: 現代のログ分析の中核

Site Reliability Engineer (SRE) や DevOps チームにとって、ログ分析は単に検索して絞り込むだけの作業ではありません。深い洞察を得て、異常を検知し、システムの信頼性を維持するための作業です。[OpenSearch の Piped Processing Language (PPL)](https://github.com/opensearch-project/sql/blob/main/docs/user/ppl/index.rst) は、こうした高度な要求に応えるように設計されています。

### 基本的な検索の先へ

OpenSearch の DQL (Dashboards Query Language) でできることには限りがあります。PPL は、以下の機能によってその範囲を広げます。

- 段階的なフィルタリング
- 高度な分析機能
- [join、lookup、サブサーチ](https://opensearch.org/blog/enhanced-log-analysis-with-opensearch-ppl-introducing-lookup-join-and-subsearch/)による、より強力なデータ探索

## スムーズな移行への取り組み

ログ分析プラットフォームの乗り換えが大変な作業であることは理解しています。そのため OpenSearch では、以下の点に重点的に投資しています。

- PPL の構文を、より馴染みやすいものにする
- 不足しているコマンドや関数を追加する
- 移行プロセスを簡素化する

### Apache Calcite によるエンタープライズ水準の性能

OpenSearch 3.0 で導入された [Apache Calcite](https://calcite.apache.org/) は、ログ分析のスケーラビリティを大きく前進させるものです。OpenSearch は 1 日あたり最大 150 TB というエンタープライズ規模のデータ量を処理できるようになり、性能を確保しながら必要な分析結果を得られます。

## オブザーバビリティの操作体験を統一する

SRE や DevOps チームの一員であれば、ログ分析の操作体験がいかに分断されているかをご存じでしょう。OpenSearch Dashboards の **Discover** でデータをクエリし、ダッシュボード用の可視化を作るには **Visualize** に、アラートを作るには **Alerting** に移動します。どちらの場合も画面ごとに異なる言語を使うため、作業の流れが途切れてしまいます。現在開発中のログ向けの新しいオブザーバビリティ機能を使うと、**Discover** での PPL クエリの画面から離れることなく、クエリの実行、可視化の作成、アラートの作成 ([RFC](https://github.com/opensearch-project/alerting/issues/1880)) ができます。OpenSearch のどの画面にいるかによって複数の言語を覚え分ける必要はもうありません。ログ分析の一連の作業を、1 つの言語で通して行えます。

## はじめに

新しいオブザーバビリティ機能は簡単に有効にできます。OpenSearch 3.x で、設定ファイルに以下の主要な項目を追加するだけです。

```yaml
data_source.enabled: true
workspace.enabled: true
explore.enabled: true
uiSettings:
  overrides:
    "theme:version": v9
    "home:useNewHomePage": true
    "enhancements:enabled": true
opensearch.ignoreVersionMismatch: true
data.savedQueriesNewUI.enabled: true
```

## OpenSearch が重要な理由

OpenSearch の利点はコスト削減にとどまりません。以下のような利点もあります。

- 柔軟で強力な分析機能をチームに提供する
- エンタープライズ水準の性能を提供する
- オープンでコミュニティ主導の開発を続ける
- 複雑さを持ち込まずに分析結果を届ける

## ログ分析の今後

OpenSearch は、以下の重点的な投資を通じて、ログ分析機能を拡充していきます。

- 高度な分析シナリオに対応するため、新しいコマンドや関数を追加して PPL の機能を強化する
- ユーザーがログデータをより深く理解できるよう、可視化機能を改善する
- オブザーバビリティのワークフローを効率化するため、PPL を異常検知と統合する

私たちは、これらの機能をコミュニティと一緒に作り上げていきたいと考えています。OpenSearch のログ分析の将来を形作るうえで、皆さんの知見や貢献は欠かせません。[ロードマップ](https://github.com/orgs/opensearch-project/projects/206)を確認したり、[Slack](https://opensearch.org/slack/) の OpenSearch Observability チャンネルでの議論に参加したりして、ぜひこの取り組みに加わってください。次世代のログ分析ソリューションを一緒に作っていきましょう。
