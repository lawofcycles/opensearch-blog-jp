---
title: "[翻訳] 混沌から明快へ: 統一 API 仕様で OpenSearch のクライアントとドキュメントを刷新する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "openapi", "api"]
publication_name: "opensearch"
published: true
published_at: 2025-02-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/revolutionizing-opensearch-clients-and-documentation-with-a-unified-api-specification/

2024 年 2 月、私たちは OpenSearch API Specification リポジトリを OpenAPI Specification ベースに作り直すことにしました。この変更には大きなメリットがありましたが、実装の過程ではいくつかの課題にも直面しました。特に問題になったのは、OpenAPI Specification は複数ファイルへの分割をサポートしているものの、標準のモジュール化機能だけでは OpenSearch の膨大な API 定義を管理しやすい単位に整理しきれなかったことです。こうした初期の障害はありましたが、この 1 年で以下のように課題を解決してきました。

- OpenSearch API には 1,021 のルートがあり、1 つの OpenAPI YAML ファイルに記述するのは現実的ではありません。そこで、API を *namespace* ファイルと *schema* ファイルに分けるモジュール構成を採用しました。各 namespace は OpenSearch API の 1 つの領域に対応しており、仕様の管理と更新がしやすくなります。この構成は OpenAPI Specification の標準的な書き方ではないため、既存の OpenAPI Specification ツールの大半で扱える 1 つの OpenAPI Specification ファイルにまとめるマージツールを開発しました。
- OpenSearch API は、OpenAPI Specification の標準に沿わない独自の慣習をいくつも取り入れて開発されてきました。これに対応するため、`x-operation-group` などの拡張を作りました。`x-operation-group` は、同じ処理をする複数のオペレーションをまとめ、クライアント側で 1 つの API 関数として扱えるようにする拡張です。OpenAPI Specification と独自拡張の両方に準拠していることを保証するため、仕様の一貫性をチェックする独自の OpenAPI Specification linter も作りました。
- 正しいクライアントを生成するには仕様を大規模にテストする必要があり、これが大きな課題でした。既存の OpenAPI Specification 向けテストフレームワークは特定の言語に依存したものが多く、必要な柔軟性がありませんでした。そこで、YAML で書いたテストを使うデータ駆動のテストフレームワークを開発しました。プログラミングの経験や使える言語に関係なく、誰でもテストを書けます。このフレームワークにより、複数の OpenSearch バージョンにわたって仕様が正確であることを自信を持って示せるようになりました。

## 主な成果

これらの取り組みにより、OpenSearch API の仕様はモジュール化され、保守もテストもしやすいものになりました。OpenSearch のコントリビューターの協力を得て、この 1 年で以下のマイルストーンを達成しました。

- OpenSearch のコア API を**すべてカバー**しました。
- Index Management、Security、ML Commons を含むプラグイン API の **60% をカバー**しました。2025 年末までにすべてをカバーする予定です。
- 仕様に含まれるすべての API について、OpenSearch 1.x と 2.x を対象に**テストカバレッジ 100%** を達成しました。

## 仕様を使った OpenSearch クライアントの改善

これまで、OpenSearch クライアントの保守は手間がかかり、ミスも起きやすい作業でした。過去 2 年間に OpenSearch のクライアントリポジトリで作成された GitHub Issue の半数以上は、API 関数が欠けている、あるいは古くなっていることに関するものでした。OpenSearch には新機能や新しい API が次々に追加され、メンテナーが仕様に反映するペースが追いつきませんでした。仕様を常に更新し続けなければならないため、パフォーマンス改善などクライアント開発の他の重要な課題に取り組む余裕もありませんでした。

統一された OpenSearch API 仕様ができたことで、API 関数を仕様から直接生成し始めました。この方法なら手作業での更新が不要になり、一貫性が高まり、すべてのクライアントがサーバーの最新機能に追従できます。

主な成果は以下のとおりです。

- [PHP](https://github.com/opensearch-project/opensearch-php/pull/203)、[.NET](https://github.com/opensearch-project/opensearch-net/pull/228)、[Python](https://github.com/opensearch-project/opensearch-py/pull/721) クライアントの従来の API ジェネレーターを更新し、OpenAPI 仕様を読み込んで解析できるようにしました。
- 12 月に JavaScript クライアントの新しいメジャーバージョンをリリースしました。このバージョンの API 関数はすべて仕様から生成しています。各 API 関数のリクエスト型とレスポンス型も一式そろえました。これは TypeScript ユーザーから最も要望の多かった機能です。詳しくは[こちらの記事](https://opensearch.org/blog/Introducing-OpenSearch-JS-Client-3.0/)を参照してください。
- [Ruby クライアントを全面的に作り直し](https://github.com/opensearch-project/opensearch-ruby/pull/261)、OpenSearch API 仕様を API 実装の元データとして使えるようにしました。新たに生成した API 関数は、手書きしていた以前の関数よりも一貫性が高く、挙動を予測しやすくなっています。たとえば、すべての入力引数は、処理を行う前に新しいハッシュにコピーされるようになりました。手書きの関数ではこの処理が抜けていました。生成した API 関数を搭載した Ruby クライアントの新しいメジャーバージョンは現在ベータテスト中で、数か月以内にリリースする予定です。
- Java クライアントを全面的に刷新しました。Java クライアントは記述量が最も多く、機能も最も豊富な高レベルクライアントで、リクエストとレスポンスのオブジェクトが厳密に型付けされています。このクライアントでは[数十万行に及ぶ従来のコード](https://github.com/opensearch-project/opensearch-java/pulls?q=sort%3Aupdated-desc+is%3Apr+is%3Amerged+%5EGenerate+author%3AXtansia)を置き換えました。また、このクライアント向けの API ジェネレーターを作る過程で仕様の誤りが多数見つかり、すでに修正済みです。

API ジェネレーターの導入によって、クライアントの開発プロセスは大きく変わりました。API 関数を手作業で更新する代わりに、クライアントのパフォーマンス、安定性、使いやすさの改善に集中できるようになりました。OpenSearch API 仕様を唯一の参照元とすることで、すべてのクライアントが互いに同期した状態を保てます。開発者が OpenSearch やそのプラグインに新しい API を追加するときは仕様を更新するだけでよく、その機能はすぐにすべての OpenSearch クライアントで使えるようになります。同様に、あるクライアントで API のバグが見つかった場合も、仕様を修正すればすべてのクライアントで問題が解消されます。生成した API 関数は、以前の手書きの関数と比べて、機能面でも挙動面でもはるかに一貫しています。

今後は、仕様が完成していることで、他のプログラミング言語向けの新しいクライアントもすばやく開発できるようになります。

## 仕様からのドキュメント生成

クライアントと同じく、OpenSearch のドキュメントも OpenSearch サーバーとプラグインの急速な開発に追いつくのに苦労していました。各 API のパラメーター、リクエスト、レスポンスの説明を手作業で書いて更新する作業は時間がかかり、ミスも起きやすいものでした。ドキュメントがクライアントやサーバーの実際の挙動と食い違うこともあり、ユーザーの混乱を招いていました。こうした食い違いはユーザー体験を損ない、新しいアプリケーションが OpenSearch を採用する際の障壁にもなっていました。

この問題に対処するため、OpenSearch API 仕様からドキュメントの構成要素を直接生成し始めました。たとえば、[パスパラメーターとクエリパラメーターの表は仕様から生成するようになり](https://github.com/opensearch-project/documentation-website/pull/8692)、手書きの表を置き換えました。この作業を通じて、仕様の誤りも見つかり修正できました。

近いうちに、以下の要素も仕様から生成する予定です。

- リクエストボディとレスポンスボディのフィールドとその説明
- 仕様リポジトリのテストから作るリクエストとレスポンスの例
- クライアントの各言語での使用例

これらの変更により、ドキュメントはサーバーやクライアントと一致した正確な内容に保たれます。開発者にとって使いやすくなり、OpenSearch を採用する際の障壁も下がります。

## 謝辞

この 1 年、OpenSearch API 仕様が進化し改善されていくのを見届けられたことは、私たちにとって大きな喜びでした。現在、この仕様は OpenSearch のクライアント、ドキュメント、サーバーにとって正式な参照元となっており、すべての構成要素の一貫性を保っています。OpenSearch API 仕様を基盤として、OpenSearch Project がこれからどのように成長していくのかを楽しみにしています。

この成果は、コントリビューターの皆さんの献身なしには達成できませんでした。皆さんからのフィードバック、提案、コントリビューションは、プロジェクトにとってかけがえのないものです。特に、OpenSearch API 仕様に多大な貢献をしてくださった以下の方々に感謝します。

- [Niyazbek Torekeldi](https://github.com/Tokesh): 仕様に欠けていた API を OpenSearch API 仕様に追加し、仕様の誤りを数多く修正してくれました。仕様のテストカバレッジ 100% の達成にも協力してくれました。
- [Andriy Redko](https://github.com/reta): OpenSearch Project に数多く貢献してくれました。特に、仕様リポジトリに関する多くの議論で専門知識を共有してくれました。

## 今後の予定

これからも皆さんと一緒にこの取り組みを進めていきたいと考えています。フィードバックや提案があれば、[OpenSearch API Specification リポジトリ](https://github.com/opensearch-project/opensearch-api-specification/issues)に Issue を作成してください。皆さんのコントリビューションが OpenSearch の未来をつくります。
