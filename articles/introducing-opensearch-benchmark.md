---
title: "[翻訳] OpenSearch Benchmark の紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "benchmark", "performance", "oss"]
publication_name: "opensearch"
published: true
published_at: 2021-12-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-opensearch-benchmark/

OpenSearch Benchmark を紹介します。OpenSearch Benchmark は [Rally](https://esrally.readthedocs.io/en/stable/) をフォークした、コミュニティ主導のオープンソースプロジェクトです。このプロジェクトの目的は、OpenSearch 向けに使いやすく信頼できるパフォーマンステストのフレームワークを提供することです。OpenSearch Benchmark は OpenSearch と Amazon OpenSearch Service の両方に対応することを目指しています。現在はアルファ版で、Apache License, Version 2.0 (ALv2) のもとでメンテナンスされます。

## OpenSearch コミュニティにとってなぜ重要なのか

OpenSearch のユーザーは、設定やホストの種類、クラスタ構成を変えたときに自分のワークロードの性能がどう変わるかを知りたい場面がよくあります。OpenSearch Benchmark を使うと、OpenSearch クラスタのリソース使用量を最適化して運用コストを下げられます。また、パフォーマンステストの仕組みがあれば定期的にベンチマークを実行できるので、性能の劣化を見つけたり、性能を改善したりするのに役立ちます。

## 興味を持った方へ

成長中の OpenSearch Benchmark コミュニティにぜひ参加してください。[OpenSearch Benchmark](https://github.com/opensearch-project/opensearch-benchmark/blob/main/README.md#installing-benchmark) をインストールし、[OpenSearch Benchmark の GitHub リポジトリ](https://github.com/opensearch-project/opensearch-benchmark)でソースコードを確認できます。進行中の議論にもぜひ加わってください。バグ報告や機能要望などの変更を依頼したい場合は、[こちら](https://github.com/opensearch-project/opensearch-benchmark/issues/new/choose)から issue を作成してください。

プロジェクトへのコントリビュートに興味がある方も大歓迎です。[help wanted](https://github.com/opensearch-project/opensearch-benchmark/issues?q=is%3Aopen+is%3Aissue+label%3A%22help+wanted%22) タグの付いた issue をすでに用意しているので、すぐに取りかかれます。
