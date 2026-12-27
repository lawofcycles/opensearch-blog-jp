---
title: "[翻訳] Data Prepper 2.2.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2023-04-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-2-0/

Data Prepper 2.2.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは、Data Prepper の信頼性を高め、データを確実に届けるための変更を多数加えました。

## OpenSearch 向けの S3 ベースのデッドレターキュー

Data Prepper 2.2.0 より前は、`opensearch` シンクは処理に失敗したイベントをローカルファイルにしか書き出せませんでした。そのため、失敗したイベントを取り出すにはクラウドのインスタンスやマシンにログインする必要があり、エクスポートするための仕組みも別に用意しなければなりませんでした。

今回から、`opensearch` シンクは失敗したイベントのドキュメントを Amazon Simple Storage Service (Amazon S3) のオブジェクトに直接書き込めるようになりました。このオブジェクトは、ローカルファイルに代わるデッドレターキュー (DLQ) として使えます。失敗したイベントをローカルに取りに行かなくても、失敗の原因を分析できます。さらに、サーバーレス環境で Data Prepper を動かしている場合は、失敗したイベントをサーバーレスのマシン上に永続化して管理する必要がなくなります。

## S3 ソースのエンドツーエンドの確認応答

Data Prepper の `s3` ソースが、エンドツーエンドの確認応答 (end-to-end acknowledgments) に対応しました。

これまでの `s3` ソースは、すべてのイベントを Data Prepper のバッファーに書き込んだ時点で、Amazon Simple Queue Service (Amazon SQS) に対してイベントの受け渡し完了を通知していました。そのため、Data Prepper が OpenSearch への書き込みに失敗した場合でも SQS メッセージは処理済みとして扱われ、Data Prepper がそのオブジェクトを読み直すことはありませんでした。

エンドツーエンドの確認応答を使うと、`s3` ソースはすべてのイベントが OpenSearch のインデックスか `opensearch` シンクの DLQ に送られるまで、処理完了を通知しません。`s3` ソースが確認応答を受け取らなかった場合、SQS メッセージは SQS キューに残り、再処理されます。

Data Prepper 2.2.0 では、`s3` への確認応答が非同期で行われるため、エンドツーエンドの確認応答に対応しているのは `s3` ソースだけです。ただし、エンドツーエンドの確認応答は他のソースでも使えるように設計しています。この機能を他のソースでも使いたい場合は、[GitHub で Issue を作成](https://github.com/opensearch-project/data-prepper/issues/new/choose)してください。

## Amazon OpenSearch Serverless への書き込み

Data Prepper から [Amazon OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-overview.html) のコレクションにイベントを書き込めるようになりました。Amazon OpenSearch Serverless のユーザーは、Data Prepper を使ってログデータを取り込めます。

## その他の機能

- オブジェクトのリストをマップに変換する `list_to_map` プロセッサーを追加しました。
- `add_entries` プロセッサーでフォーマット文字列を使えるようにしました。
- `s3` ソースで、[Amazon S3 Select](https://docs.aws.amazon.com/AmazonS3/latest/userguide/selecting-content-from-objects.html) を使って S3 オブジェクトを読み込めるようにしました。この機能を使うと、Data Prepper で Parquet ファイルを読み込んだり、データが Data Prepper に届く前に S3 Select の段階で絞り込んだりできます。

## 使ってみる

- Data Prepper のダウンロードは、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページを参照してください。
- Data Prepper の使い方は、[Getting started with Data Prepper](https://opensearch.org/docs/2.6/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.3 で進めている作業については、[Data Prepper のロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。

## コントリビューターへの感謝

以下の方々がこのリリースに貢献してくれました。ありがとうございます。

- [ashoktelukuntla](https://github.com/ashoktelukuntla) – Ashok Telukuntla
- [asifsmohammed](https://github.com/asifsmohammed) – Asif Sohail Mohammed
- [chenqi0805](https://github.com/chenqi0805) – Qi Chen
- [cmanning09](https://github.com/cmanning09) – Christopher Manning
- [dlvenable](https://github.com/dlvenable) – David Venable
- [engechas](https://github.com/engechas) – Chase Engelbrecht
- [graytaylor0](https://github.com/graytaylor0) – Taylor Gray
- [kkondaka](https://github.com/kkondaka) – Krishna Kondaka
- [KrishnanandSingh](https://github.com/KrishnanandSingh) – Krishnanand Singh
- [livekn](https://github.com/livekn) – Toby Lam
- [oeyh](https://github.com/oeyh) – Hai Yan
- [roshan-dongre](https://github.com/roshan-dongre) – Roshan Dongre
- [udaych20](https://github.com/udaych20) – Uday Chintala
