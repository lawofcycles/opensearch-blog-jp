---
title: "[翻訳] OpenSearch Project の 2023 年まとめ: 1 年間の振り返り"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "community", "retrospective"]
publication_name: "opensearch"
published: true
published_at: 2024-02-14
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearchs-2023-wrapped/

![](/images/opensearchs-2023-wrapped/a00f32a425e7.png)

皆さんのおかげで、OpenSearch Project にとって 2023 年は本当に特別な 1 年になりました。2023 年に皆さんと一緒に成し遂げたことを振り返ってみましょう。2023 年にリリースした機械学習 (ML) 機能の詳細に興味がある方は、[こちらの記事](https://opensearch.org/blog/opensearch-ai-retrospective/)を参照してください。

昨年は OpenSearch のメジャーバージョンを 7 つリリースしました。対象分野は検索や分析からオブザーバビリティまで多岐にわたります。[パフォーマンス](https://opensearch.org/blog/opensearch-performance-improvements/)の面でも大きく前進しました。その推移を以下に示します。

![](/images/opensearchs-2023-wrapped/c17277f6070a.png)

## 縁の下の力持ち

2023 年にリリースした機能を見る前に、OpenSearch を陰で支えてくれた人たちに感謝を伝えたいと思います。彼らは表に出ないところでたゆまず働いていますが、その貢献に見合った評価を必ずしも受けていません。

まずは OpenSearch のユーザーエクスペリエンス (UX) に取り組んでいる人たちです。この 1 年で、OpenSearch の UI フレームワークである [OUI](https://oui.opensearch.org/) に多くの作業が行われました。OUI を使うと、OpenSearch の UX を OpenSearch 標準の方法でカスタマイズ・拡張できます。この作業によって、OpenSearch でダークモードとカスタムテーマが使えるようになりました。OUI には [GitHub](https://github.com/opensearch-project/oui) から直接コントリビュートすることもできます。UX グループは OUI のほかにも、Discover 画面の使い勝手の改善やドラッグ & ドロップで作れる可視化など、多くの取り組みを進めています。手を貸してほしい分野の 1 つがオートコンプリートです。コントリビュートに興味がある方は [こちらの Issue](https://github.com/opensearch-project/OpenSearch-Dashboards/issues/1176) を参照してください。

> 「新しいユーザーをエキスパートに育てられるような、わかりやすいワークフローを作ることに注力する必要があります」 (Kevin Garcia、OpenSearch UX マネージャー)

ドキュメントは多くの意見が寄せられる分野で、急速に変わり続けています。この 1 年だけでドキュメントサイトには 446,682 行が追加され、サイトの規模はほぼ 2 倍になりました。追加の大部分は、OpenSearch に入った最新の機能を記述するためのものです。ML から検索関連のユーティリティまで、新機能が大量に登場しました。これらは OpenSearch 独自の機能なので、漏れなくドキュメント化するよう注意を払ってきました。それでも作業に終わりはありません。不足している、または誤っていると思うドキュメントを見つけたら、[documentation-website](https://github.com/opensearch-project/documentation-website) で Issue を作成するか、修正をコントリビュートしてください。

オープンソースプロジェクトで見過ごされがちなのがビルドシステムです。この 1 年で、OpenSearch のビルドとリリースの方法は大きく変わりました。年初の時点では、リリース作業には 3 時間近くかかり、ほとんどが手作業でした。現在はこの作業が自動化され、リリース成果物を 30 分以内に生成できます。さらに、OpenSearch のリリースを担当するチームはプロセス全体を[こちら](https://github.com/opensearch-project/opensearch-build/blob/main/RELEASE_PROCESS_OPENSEARCH.md)に細部まで文書化しており、そのおかげでリリースミーティングを公開の場で行えるようになりました。加えて、OpenSearch のパフォーマンスを追跡する[ナイトリーベンチマーク](https://opensearch.org/benchmarks)も導入し、気づかないうちに性能劣化が入り込むのを防いでいます。このベンチマークは開発中のプロジェクトに対して毎晩実行されるため、ビルドチームはビルドを壊しているプラグインを特定して除外する[プロセスを作りました](https://github.com/opensearch-project/opensearch-devops/issues/114)。このワークフローは、該当プラグインのリポジトリに Issue を作成して、ビルドが壊れていることをプラグイン側に通知します。

## OpenSearch の運用

2023 年の初めに、OpenSearch の設定を OpenSearch Dashboards から行えるようにするプロジェクトを始めました。最初は小さく、インデックステンプレートの作成と、インデックスの open、close、shrink、reindex、split といったよくある管理操作から対応しました。その後も作業は続き、スナップショット、ストリーム管理、変換ジョブ (transform) など、さらに多くの操作に対応しています。

2023 年にリリースした [2.7](https://opensearch.org/blog/get-started-opensearch-2-7-0/) で、[セグメントレプリケーション](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/)を導入しました。この新しいレプリケーション方式では、個々のドキュメントではなく Lucene のセグメントをコピーしてレプリケーションを行います。大量のデータを取り込み、ドキュメントをほぼリアルタイムで更新する必要がないユーザーでは、これにより CPU 使用率が大きく下がりました。

レプリケーション方式の更新とあわせて、OpenSearch のストレージ層にもいくつか大きな変更が入りました。OpenSearch [2.7](https://opensearch.org/blog/get-started-opensearch-2-7-0/) では検索可能スナップショット (searchable snapshots) をリリースしました。これにより、スナップショットを取得済みでリモートのデータストアにしか存在しないインデックスを検索できるようになりました。クエリのためだけにインデックスへ再ロードする手順を用意する必要はありません。2.9 でリリースした Zstandard 圧縮により、圧縮の度合いを調整できるようになりました。管理者は、圧縮率を優先するか圧縮速度を優先するかを細かく決められます。また、Zstandard はこれまでの圧縮アルゴリズムよりもはるかに安定しています。最後に、OpenSearch のストレージロードマップを公開しました。データの保存方法に関して計画中の作業とリリース済みの作業をここで確認できます。

## 検索

2023 年を通じて、OpenSearch を検索データベースとして使う人の体験を大きく改善しました。まず 2.8 で検索パイプラインを実験的機能として追加し、2.9 で一般提供 (GA) に移行しました。検索パイプラインを使うと、検索の関連性を調整するエンジニアは検索処理のステップを OpenSearch 内にまとめられます。そのため開発者は、関連性の高い検索体験を作るための実装の詳細を気にせずに OpenSearch を利用できます。

検索パイプラインのリリースを補う新機能もいくつかあります。ハイブリッド検索と正規化プロセッサを使うと、異なる方法で取得した 2 つの結果セットを組み合わせるステップをパイプラインに追加できます。実験的機能の会話メモリ (conversational memory) と検索拡張生成 (RAG) のプロセッサを使えば、自分のデータを対象にしたチャット体験全体を構築できます。

ベクトル検索の分野でも、この 1 年で大きな更新がありました。まず、2.9 で GA になった ML フレームワークでは、PyTorch や ONNX ベースの独自のテキスト埋め込みモデルをデプロイできます。ML フレームワークとあわせて ML 拡張フレームワークも導入し、SageMaker、Bedrock、OpenAI、Cohere といった一般的な埋め込みプラットフォームと OpenSearch を接続できるようにしました。これにより、テキストの埋め込み処理を OpenSearch 側に移せるので、ベクトル検索をさらに簡単に使えるようになります。さらに、スパース検索やマルチモーダル検索といったベクトル検索の新機能もいくつか追加しました。ML 分野で追加した機能の詳細は、[振り返り記事](https://opensearch.org/blog/opensearch-ai-retrospective/)を参照してください。

## オブザーバビリティ

この 1 年で特に力を入れて取り組んできた機能の 1 つが、ユーザーとデータの関わり方を文字どおり一変させました。新しい OpenSearch Assistant は、データに関する質問を受け取り、それをクエリや可視化に変換します。2.11 でリリースしたこのアシスタントは、データとの関わり方を見直すロードマップの第一歩です。以下の動画で動作を確認できます。使い始め方は[こちらの記事](https://opensearch.org/blog/get-started-opensearch-2-11/)を参照してください。

https://www.youtube.com/watch?v=VTiJtGI2Sr4

また、オブザーバビリティデータの取り込みを簡単にするため、OpenSearch 2.6 で Simple Schema for Observability をリリースしました。このスキーマを使うと、NGINX などの既知のソースから正規化したログデータを取り込み、すぐに使えるダッシュボード、保存済みクエリ、インデックステンプレートを利用できます。2023 年を通じてほかにもいくつかのインテグレーションを追加し、それが[インテグレーションダッシュボード](https://opensearch.org/docs/latest/integrations/)の開発につながりました。

## セキュリティ分析

OpenSearch 2.6 で一般提供になった OpenSearch Security Analytics は、セキュリティ監視と脅威検出の面で大きく進化しました。2,000 件以上の Sigma セキュリティルールがあらかじめ同梱され、Windows、Netflow、DNS、AWS CloudTrail など幅広いログソースに対応しています。この包括的なツール群は、さまざまな環境でセキュリティ脅威を効率よく検出・監視し、運用の安定性を保つうえで欠かせません。

また、Open Cybersecurity Schema Framework (OCSF) に準拠した新しいログ取り込みスキーマを導入し、Amazon Route 53、AWS CloudTrail、Amazon Virtual Private Cloud (Amazon VPC) のログと連携できるようにしました。大きなトピックは、Security Analytics の相関エンジンの一般提供です。このエンジンでは、独自の相関ルールを作成し、多様なログソースから視覚的なナレッジグラフを生成できます。これにより、セキュリティ脅威をすばやく特定して対応できます。相関エンジンの GA は、Security Analytics の強化と、カスタムログタイプのサポートを求める声をはじめとするコミュニティのフィードバックへの対応に、私たちが取り組んでいることを示すものです。

## 2024 年に向けて

2023 年がこれだけ充実した年だったので、2024 年にも多くの楽しみな機会が待っています。昨年は検索や分析からオブザーバビリティまで幅広い分野でメジャーバージョンを 7 つリリースし、OpenSearch Project は大きく成長しました。ここまで来られたのは素晴らしいコミュニティのおかげです。UX の改善、拡大を続けるドキュメントへのコントリビュート、最新機能の活用など、どのような形でも構いません。2024 年を昨年と同じく実りある年にするため、皆さんの力を貸してください。これからも一緒に協力し、新しいものを生み出し、OpenSearch Project を前に進めていきましょう。最後に、今後登場する予定の機能については[プロジェクトロードマップ](https://github.com/orgs/opensearch-project/projects/206)を参照してください。
