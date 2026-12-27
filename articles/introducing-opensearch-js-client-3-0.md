---
title: "[翻訳] OpenSearch JavaScript クライアント 3.0 のご紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "javascript", "typescript", "nodejs"]
publication_name: "opensearch"
published: true
published_at: 2025-01-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-opensearch-js-client-3-0/

OpenSearch JavaScript クライアント 3.0.0 をリリースしました。このバージョンでは、コードの読みやすさと一貫性が向上し、OpenSearch クラスタを操作するためのインターフェイスもより正確になりました。

新しい [API ジェネレーター](https://github.com/opensearch-project/opensearch-js/tree/main/api_generator)により、クライアントを頻繁かつ正確に更新できるようになりました。これで、クライアントは OpenSearch の最新の変更に追従し続けます。

## 自動更新による API カバレッジの改善

バージョン 3.0.0 では、バージョン 2.13.0 と比べて 100 個以上の API 関数が新たに追加されました。これらはすべて [OpenSearch API 仕様](https://github.com/opensearch-project/opensearch-api-specification)から生成されています。API 仕様は現在、OpenSearch API の約 60% をカバーしています。既存の API 関数もすべて、最新の API 仕様に合わせて更新しました。

クライアントを最新の状態に保つため、毎週クライアントを自動更新する GitHub ワークフローを追加しました。これにより、クライアントは常に最新の OpenSearch API に対応し、ユーザーは OpenSearch の最新機能をいつでもクライアントから使えます。

クライアントリポジトリのメンテナーにとっては、クライアントを API 仕様と同期させるための手作業が減ります。その分、クライアントの性能、安定性、機能の改善に注力でき、足りない API 関数については [API 仕様に不足している API を追加する](https://github.com/opensearch-project/opensearch-api-specification?tab=readme-ov-file#welcome)ことで対応できます。新しい API ジェネレーターによって、API 関数が古いままになっていることに起因する問題が減るため、メンテナーにとってもユーザーにとっても使いやすくなります。

## TypeScript サポートの強化

以前のバージョンのクライアントは、リクエストとレスポンスに手書きの型定義を使っていましたが、その型は不完全で、内容も古くなっていました。バージョン 3.0.0 では、OpenSearch API 仕様から型を直接生成することでこの問題を解消しました。

新しい型定義により、IDE や AI コーディングアシスタントが正確な入力補完の候補を出したり、型チェックを行ったりしやすくなります。TypeScript を使っている方は、開発が速くなり、バグも減ることを実感できるはずです。

## 古い機能のサポート終了

今回のメジャーアップデートでは、不要になった機能や、より良い代替手段に置き換えられた機能も削除しました。

- **HTTP メソッドの上書きの廃止:** 以前は、一部の API 関数で `method` パラメータを使って HTTP メソッドを上書きできました。現在は `method` はクエリ文字列のパラメータとして扱われるため、これを使うとエラーになる可能性があります。カスタムリクエストを送るには `client.http` 名前空間を使ってください。
- **camelCase パラメータの廃止:** API 関数は、OpenSearch API 仕様に一致するパラメータだけを受け付けるようになりました。これらのパラメータは、OpenSearch サーバーが想定しているものと一致します。
- **古い Node.js バージョンのサポート終了:** クライアントの動作には Node.js 14 以降が必要になりました。Node.js 10 や 12 を使っている場合は、最新の LTS バージョンへのアップグレードをお勧めします。

他のメジャーアップデートと同様に、これらの変更と新しい型システムには破壊的変更が含まれる場合があります。変更点と非推奨になった機能の詳しい一覧は、[UPGRADING ガイド](https://github.com/opensearch-project/opensearch-js/blob/main/UPGRADING.md)を参照してください。

## フィードバックをお寄せください

新しい OpenSearch JavaScript クライアント 3.0.0 を使ってどのようなアプリケーションが作られるのか、楽しみにしています。質問やフィードバックがあれば、[JavaScript クライアントの GitHub リポジトリ](https://github.com/opensearch-project/opensearch-js)に Issue を作成してください。皆さんの意見をもとにクライアントを改善し、OpenSearch クラスタをより扱いやすくしていきます。
