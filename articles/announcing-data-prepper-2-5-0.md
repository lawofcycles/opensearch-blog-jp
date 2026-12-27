---
title: "[翻訳] Data Prepper 2.5.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper"]
publication_name: "opensearch"
published: true
published_at: 2023-10-11
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-5-0/

Data Prepper 2.5.0 がダウンロードできるようになりました。このリリースでは、新しい OpenSearch ソース、新しい dissect プロセッサーと translate プロセッサーが加わり、既存の key-value プロセッサーにも機能が追加されました。

## OpenSearch ソース

OpenSearch ソースは、OpenSearch クラスターのデータ移行とレプリケーション向けに作られています。こうした作業には[スナップショット](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/index/)を使うのが一般的です。しかし、OpenSearch 内や OpenSearch と Elasticsearch の間でバージョンが異なると、スナップショットに互換性がないことがよくあります。Data Prepper の [OpenSearch シンクプラグイン](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sinks/opensearch/)と組み合わせると、1 つ以上の移行元クラスターから 1 つ以上の移行先クラスターへ、すべてのインデックス、または特定のインデックスだけを移行できるようになりました。OpenSearch ソースは、移行元クラスターに処理対象の新しいインデックスができると継続的に検出します。また、設定した間隔でインデックスを再処理するようスケジュールして、新しいドキュメントを取り込むこともできます。

この機能を使えば、古い Elasticsearch 7.x クラスターを最新の OpenSearch にアップグレードできます。OpenSearch 2.x クラスターから、ネイティブのスナップショットに対応していない [Amazon OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless.html) のコレクションへ移行することもできます。さらに、Serverless のコレクションを移行元クラスターに指定して、Serverless のコレクション同士でインデックスをレプリケーション・移行することもできます。

詳細については、[OpenSearch ソースのドキュメント](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/sources/opensearch/)を参照してください。

## Translate プロセッサー

Data Prepper 2.5.0 では、新しく translate プロセッサーが加わりました。このプロセッサーは、ユーザーが設定したマッピングに従って、受信したイベント内の値を別の値に変換 (translate) します。たとえば、404 のような HTTP ステータスコードを「Not Found」に変換して読みやすくできます。マッピングのキーには、正規表現、数値の範囲、カンマ区切りの値を指定できます。マッピングは、パイプライン設定に直接書くことも、ローカルマシン上のファイルやリモートの Amazon Simple Storage Service (Amazon S3) バケット上のファイルで定義することもできます。

## Dissect プロセッサー

Data Prepper には、さまざまな種類や構造のデータを解析するためのツールがそろっています。[`csv` プロセッサー](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/processors/csv/)、[`parse_json` プロセッサー](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/processors/parse-json/)、[`key_value` プロセッサー](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/processors/key-value/)、[`Grok` プロセッサー](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/processors/grok/)などです。Data Prepper 2.5.0 では、ここに `dissect` プロセッサーが加わりました。`dissect` プロセッサーは、あらかじめ定義したパターンを使ってログメッセージから個々のフィールドを抽出します。フィールドを抽出する点では `Grok` プロセッサーと似ています。ただし、どのログ行も区切り文字で区切られた同じフィールドの組で構成されている場合は、`dissect` プロセッサーの方が高速で、正規表現も不要なので簡単に使えます。

## その他の改善

Data Prepper 2.5.0 には、ほかにも多くの改善が含まれています。そのうちいくつかを紹介します。

- OpenSearch シンクは、既存の create アクションと index アクションに加えて、bulk 操作の update、upsert、delete アクションに対応しました。条件を指定して、どの場合にどの種類のアクションを実行するかを決めることもできます。
- `key_value` プロセッサーは、解析した値をイベントのルートに書き込めるようになりました。また、解析に失敗したときにメタデータにタグを追加できるようになりました。

## コントリビューターへの感謝

- [asifsmohammed](https://github.com/asifsmohammed) – Asif Sohail Mohammed
- [chenqi0805](https://github.com/chenqi0805) – Qi Chen
- [daixba](https://github.com/daixba) – Aiden Dai
- [dlvenable](https://github.com/dlvenable) – David Venable
- [gaiksaya](https://github.com/gaiksaya) – Sayali Gaikawad
- [graytaylor0](https://github.com/graytaylor0) – Taylor Gray
- [JonahCalvo](https://github.com/JonahCalvo) – Jonah Calvo
- [KarstenSchnitter](https://github.com/KarstenSchnitter) – Karsten Schnitter
- [kkondaka](https://github.com/kkondaka) – Krishna Kondaka
- [oeyh](https://github.com/oeyh) – Hai Yan
- [rajeshLovesToCode](https://github.com/rajeshLovesToCode)
- [shenkw1](https://github.com/shenkw1) – Katherine Shen
- [vishalboin](https://github.com/vishalboin) – Vishal Boinapalli
