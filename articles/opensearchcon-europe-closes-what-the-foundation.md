---
title: "[翻訳] OpenSearchCon Europe 閉幕: OpenSearch Software Foundation の次の一手"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opensearchcon", "event", "oss"]
publication_name: "opensearch"
published: true
published_at: 2026-04-17
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearchcon-europe-closes-what-the-foundation-is-building-next/

企業はこれまで、本番環境で本当に頼れるオープンソースのインフラストラクチャを求めてきました。本日プラハで開催された OpenSearchCon Europe で、OpenSearch Software Foundation はその声に応えました。

朝の基調講演の冒頭で、OpenSearch Software Foundation の Executive Director である **Bianca Lewis** は、会場にいる企業のチームなら誰もが思い当たる話題から始めました。プロジェクトのダウンロード数は 15 億に達し、コントリビュートしている企業は 500 社を超え、コミュニティは今も成長を続けています。しかし、勢いだけで進めるには限界があります。より難しいのは、組織が最も重要なワークロードで OpenSearch を標準として採用できるかどうかという問題です。そうしたワークロードではダウンタイムは許されず、コンプライアンスの要件は譲れません。サポートもフォーラムのスレッド以上のものが必要です。

Foundation がプラハに来たのは、この差を埋めるためでした。

OpenSearch Software Foundation は [長期サポート (LTS) プログラム](https://opensearch.org/long-term-support) を正式に開始しました。これにより、企業による OpenSearch 導入のあり方が大きく変わります。Bianca は、多くのチームが直面している現実を説明しました。チームはオープンソースの上に構築したいと考えています。しかし本番環境では、安定したバージョン、セキュリティに対する責任の所在、トレーニングを受けたチーム、認定されたサポートが求められます。これらの要件のために、チームはこれまでプロプライエタリな製品と、それに伴うロックインを選ばざるを得ませんでした。LTS プログラムは、企業に何かを諦めさせることなく、この問題を解決するために作られています。

ここでは詳細が重要です。LTS に指定されたバージョンには、最低 18 か月のサポート期間が設けられます。最初の対象は OpenSearch 2.1.9 と 3.6 です。Foundation は約 150 ある OpenSearch のリポジトリをすべてスキャンしてソフトウェア部品表 (SBOM) を作成します。これにより、セキュリティチームとコンプライアンスチームは、必要とする出所の証明資料を入手できます。深刻度が中および高の脆弱性は、公開から 60 日以内に対処することが義務付けられています。LTS の利用者は、パッチが公開される前にセキュリティ情報を受け取れます。すべての修正はアップストリームに還元されるので、改善はコミュニティ全体に行き渡り、コードベースも 1 つに保たれます。

最初に認定された LTS ベンダーは BigData Boutique、Eliatra、Resolve Technology の 3 社です。各社は認定プロセスを経ています。そのため企業は、1 つの道しか選べない状況ではなく、認定を受けた複数のベンダーを比較検討できます。

Bianca は、Foundation のトレーニングと認定制度の見直しも発表しました。これまでのように毎年同じ内容で再認定を受けるのではなく、オブザーバビリティ、セキュリティ、検索の関連性 (search relevance) といった分野の専門認定を取得できるようになります。専門認定を取得すると基本認定も自動的に更新されます。これにより、技術者の専門知識はその時点で止まらず、プラットフォームの進化に合わせて更新されていきます。

基調講演全体を通したメッセージは明確でした。オープンソースは企業の AI インフラストラクチャの土台としてふさわしく、LTS プログラムによって導入をためらう最後の理由がなくなります。OpenSearch を選ぶ価値である柔軟性とコミュニティに、本番ワークロードが必要とする安定性と責任の所在が加わりました。この組み合わせこそ OpenSearch Software Foundation が目指して取り組んできたものであり、ここ OpenSearchCon EU でそれが正式に形になりました。

LTS プログラムの詳細やベンダー認定については、[opensearch.org/long-term-support](https://opensearch.org/long-term-support) を参照してください。

**OpenSearchCon EU の [1 日目のハイライト記事はこちら](https://opensearch.org/blog/opensearchcon-europe-is-underway-here-is-what-you-missed-this-morning/) です。**

![Bianca Lewis (OpenSearchCon EU 2026 2 日目)](/images/opensearchcon-europe-closes-what-the-foundation/8143d29bc212.jpg)

![OpenSearchCon EU 2026 での LTS の発表](/images/opensearchcon-europe-closes-what-the-foundation/1cfa0dcdce41.jpg)
