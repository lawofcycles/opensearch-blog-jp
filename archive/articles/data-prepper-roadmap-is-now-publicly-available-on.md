---
title: "[翻訳] Data Prepper のロードマップを GitHub で公開しました"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability", "log", "roadmap"]
publication_name: "opensearch"
published: true
published_at: 2021-09-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-prepper-roadmap-is-now-publicly-available-on-github/

*本記事は 2022 年 11 月 17 日に技術的な正確性を期すため更新されています。*

Data Prepper の [ロードマップ](https://github.com/orgs/opensearch-project/projects/221) を公開しました。Data Prepper は OpenSearch Project のコンポーネントで、大規模なデータを受け取り、フィルタリング、変換、エンリッチ、ルーティングを行います。トレース分析機能の中核となるコンポーネントでもあり、開発者は分散トレースデータを使って分散アプリケーションのパフォーマンス問題を見つけて修正できます。ロードマップには、[Fluent Bit](https://fluentbit.io/) や [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) などのテレメトリデータ収集エージェントから、Data Prepper がログやメトリクスを取り込めるようにする計画を記載しています。Data Prepper は、ログとトレースのデータパイプラインにおけるデータ取り込みを一手に担うコンポーネントです。トレースデータのような複雑なイベントのステートフルな処理、集計による変換、ログからのメトリクス算出といった処理をスケールさせながら実行できます。

## Data Prepper の概要

Data Prepper は OpenSearch Project のデータ取り込みコンポーネントで、ドキュメントを OpenSearch に保存してインデックスを作成する前に前処理を行います。前処理の内容は **パイプライン** として設定します。パイプラインには ***source***、***buffer***、一連の ***processor***、***sink*** を指定します (図 1)。データパイプラインを設定すると、source、sink、buffer のプロパティの管理と、パイプラインを設定したすべての Data Prepper インスタンス間での状態の維持は Data Prepper が行います。1 つの Data Prepper インスタンスには 1 つ以上のパイプラインを設定できます。パイプライン定義では少なくとも ***source*** と ***sink*** の設定が必須です。buffer を設定しなければデフォルトの buffer を使い、processor を設定しなければ processor なしで動作します。

![](/images/data-prepper-roadmap-is-now-publicly-available-on/8810087dc39e.png)
*図 1: Data Prepper のパイプラインと構成要素*

- **Source** はパイプラインの入力コンポーネントで、パイプラインがレコードを受け取る方法を定義します。source は HTTP/HTTPS でレコードを受信するか、Fluent Bit、Beats、OpenTelemetry Collector、Kafka、Amazon SQS、Amazon CloudWatch などの外部エンドポイントから読み取ってレコードを取り込みます。
- **Buffer** はデータの一時的な保存場所で、インメモリ型とディスク型のどちらかを選べます。デフォルトの buffer はインメモリのキューで、初期リリースではこれが唯一の選択肢です。
- **Sink** はパイプラインの出力コンポーネントで、パイプラインがレコードを送る 1 つ以上の送信先を定義します。送信先には OpenSearch、Amazon S3、別のパイプラインなどを指定できます。別のパイプラインを sink にすると、複数の Data Prepper パイプラインを連結できます。
- **Processor** は中間の処理ユニットで、sink に送る前にレコードをフィルタリング、変換、エンリッチして目的の形式に整えます。processor はパイプラインの任意のコンポーネントで、定義しない場合はレコードが source で定義された形式のまま送られます。processor は複数指定でき、パイプライン定義に書いた順に実行されます。たとえば、ドキュメントからフィールドを削除する processor の後に、フィールド名を変更する processor を置くといった構成が可能です。

Data Prepper は、図 2 に示すトレース分析のデータ処理に対応しています。source としての OpenTelemetry Collector、トレースデータを処理する raw-trace processor、サービスマップを作成する service-map processor が含まれます。

![](/images/data-prepper-roadmap-is-now-publicly-available-on/045bd59ee3c3.png)
*図 2: トレース分析のデータ処理パイプライン*

## ロードマップ

Data Prepper の [ロードマップ](https://github.com/orgs/opensearch-project/projects/221) は、GitHub の OpenSearch Project にある Data Prepper リポジトリで公開しています。新機能、機能改善、バグ修正の計画を確認できるので、ぜひフィードバックをお寄せください。2021 年後半は、複数のソースからのログを Data Prepper で収集し、OpenSearch Dashboards で取り込み、表示、分析できるようにすることに注力します。[Data Prepper 1.2 リリース](https://opensearch.org/blog/technical-post/2021/12/Introducing-Data-Prepper-1.2.0-with-Log-Pipelines/) では、Fluent Bit から OpenSearch や Amazon OpenSearch Service にログを送信し、Grok でログを加工できるようになります。加工したログは OTEL Collector から送られてくるトレースと関連付けられるので、OpenSearch Dashboards でサービスの問題をより深く調査できます。Data Prepper 1.2 リリースで予定している主な機能は以下のとおりです。

- HTTP source プラグイン (Fluent Bit への対応)
- Grok processor
- Grok 向けの Logstash テンプレートのサポート
- processor 作成のサンプルコードとチュートリアル

OpenSearch Data Prepper の [公開ロードマップ](https://github.com/orgs/opensearch-project/projects/221) にないものを追加したい場合は、ぜひコントリビュートしてください。新しい processor や source プラグインを開発し、ロードマップにある processor と source プラグインの開発を加速してくれるコントリビューターを募集しています。この公開ロードマップは、[OpenSearch の公開ロードマップ](https://opensearch.org/blog/update/2021/05/opensearch-roadmap-announcement/) を紹介した記事と同じ方針で運用します。以下の点は改めて強調しておきます。

1. 日付とマイルストーンは意図を示すもので、確約ではありません。新しくわかったことや予期しない問題があれば日付は変わる可能性があります。ロードマップによって変更が見えやすくなるので、誰でも変更に合わせて計画を立てられます。
2. 関連する GitHub リポジトリで機能の [feature request](https://github.com/opensearch-project/data-prepper/issues/new/choose) を作成し、その要望をコミュニティに広めることができます。メンテナーやコミュニティの誰かがその機能を引き受けて取り組むかもしれません。開発が進めば、メンテナーがその機能をロードマップに載せる手助けをします。
3. 機能を自分で開発することもできます。その場合は、関連するリポジトリで [feature request](https://github.com/opensearch-project/data-prepper/issues/new/choose) を使って GitHub Issue として提案を作成し、自分で開発する意思を伝えてください。進め方はメンテナーが一緒に検討します。詳しくは [OpenSearch FAQ 1.19](https://opensearch.org/faq#q1.19) を参照してください。
4. コントリビュートしたいけれど、どこから始めればよいかわからない場合もあるでしょう。Data Prepper のメンテナーは [good first issue](https://github.com/opensearch-project/data-prepper/labels/good%20first%20issue) を選んでいます。新しいコントリビューターでも取り組めると考えている Issue です。取り組みたい Issue があれば、その Issue にコメントしてください。

Data Prepper のコード、サンプル、ドキュメントは [Data Prepper の GitHub リポジトリ](https://github.com/opensearch-project/data-prepper) で確認できます。また、[フォーラムのカテゴリ](https://discuss.opendistrocommunity.dev/t/about-the-data-prepper-category/7038) でフィードバックをお寄せいただくこともできます。
