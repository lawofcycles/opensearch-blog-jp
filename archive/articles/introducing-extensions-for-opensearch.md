---
title: "[翻訳] OpenSearch のエクステンションの紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "plugin", "java", "anomalydetection"]
publication_name: "opensearch"
published: true
published_at: 2023-07-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-extensions-for-opensearch/

*エクステンション (extensions)* は OpenSearch 2.9 で追加された実験的な機能です。エクステンションを使うと、クラスタの可用性に影響を与えずに OpenSearch の機能を拡張し、ワークロードを独立してスケールさせられます。本記事では、エクステンションを紹介し、プラグインと比較します。また、高カーディナリティの異常検知を行う機械学習アルゴリズムを 36 ノードのクラスタで実行し、データノード 1 台あたりのコストを 33% 削減できたことを示します。性能はプラグインと同等で、追加のコストはエクステンション用ノード 1 台分だけです。

## これまでの方法: プラグイン

OpenSearch は Elasticsearch 7.10 からフォークしたもので、Elasticsearch ではプラグインを通じて機能を拡張していました。これまでは、OpenSearch の機能を拡張する最善の方法はプラグインでした。プラグインの仕組みは [以前の記事](https://opensearch.org/blog/plugins-intro/) で解説しています。OpenSearch プロジェクトは現在 17 個のプラグインをメンテナンスしており、この 2 年間で大規模な開発と運用を通じて多くのことを学びました。その中で、既存のプラグインアーキテクチャのボトルネックに何度も直面しました。

プラグインは OpenSearch の起動時にクラスローダーでメモリに読み込まれるため、OpenSearch のプロセス内で動作します。このことから、アーキテクチャ上の問題が 3 つ生じます。

1. プラグインには OpenSearch との厳密なバージョン互換性が求められます。OpenSearch core のパッチバージョンが変わるたびに、プラグインを再コンパイルして再リリースする必要があります。
2. プラグインは分離されていないため、OpenSearch クラスタに致命的な影響を与えることがあり、独立してスケールさせることもできません。
3. すべてのコンポーネントの依存関係をまとめて管理する必要があるため、20 個以上のプラグインを 1 つの製品ディストリビューションに含めるのは困難です。

## 新しい方法: エクステンション

エクステンションはプラグインと異なり、独立したプロセスとして、またはリモートノード上で動作し、OpenSearch から分離されています。OpenSearch core とのやり取りには、整理された明確なインターフェースを使います。これらのインターフェースはバージョン管理されており (セマンティックバージョニングに従います)、マイナーバージョンやパッチバージョンをまたいで動作します。将来的には、OpenSearch の複数のメジャーバージョンと互換性を持たせることも可能です。

以下の図にエクステンションのアーキテクチャを示します。詳細は [エクステンションの設計ドキュメント](https://opensearch-project.github.io/opensearch-sdk-java/DESIGN.html) を参照してください。

![](/images/introducing-extensions-for-opensearch/b4de0a435ce0.png)

## 実験版 SDK のリリース

[拡張性 (extensibility) のロードマップ](https://opensearch.org/blog/technical-roadmap-opensearch-extensibility/) の最初のステップは、プラグインよりも簡単に OpenSearch を拡張できる SDK をリリースすることです。本日、OpenSearch 2.9 以降で動作する Java 版の SDK、[opensearch-sdk-java](https://github.com/opensearch-project/opensearch-sdk-java) をリリースします。実験的なエクステンション機能を有効にする方法は [Developer Guide](https://github.com/opensearch-project/opensearch-sdk-java/blob/main/DEVELOPER_GUIDE.md#enable-the-extensions-feature-flag) を参照してください。

エクステンションのインターフェースは OpenSearch のマイナーバージョン間とパッチバージョン間で互換性があります。そのため、次のバージョンの OpenSearch 2.10 にアップグレードするときに、エクステンションを再コンパイル、再デプロイ、再インストールする必要はありません。現時点の API では、エクステンションから REST インターフェースを公開できます。また、OpenSearch クラスタのデータを操作するためのクライアントライブラリも同梱しています。

SDK の最初のバージョン v0.1.0 は、Maven の [`org.opensearch.sdk`](https://aws.oss.sonatype.org/content/repositories/releases/org/opensearch/sdk) で入手できます。最初のエクステンションを作るときは、まず [開発者向けドキュメント](https://opensearch-project.github.io/opensearch-sdk-java/) から始めてください。

## 最初のエクステンションをどう作ったか

最初にエクステンションへ移行するプラグインとして、Anomaly Detection プラグインを選びました。Anomaly Detection は処理が複雑で、性能要件も厳しいからです。

厳密には、Anomaly Detection は最初のエクステンションではありません。新しい分野を探るときの常として、まず [「Hello World」のサンプル](https://github.com/opensearch-project/opensearch-sdk-java/blob/main/src/main/java/org/opensearch/sdk/sample/helloworld/HelloWorldExtension.java) を作りました。このサンプルで、エクステンションを簡単に始められることと、実際のアプリケーションのような複雑さを抜きにした基本的なインターフェースの使い方を示しました。そのうえで、本番環境で使える本格的なプラグインの移行に、自分たちで取り組むことにしました。

ほとんどのプラグインは、ユーザーデータや cluster state を取得するために OpenSearch へリクエストを送ります。エクステンションでも同じことをするには REST クライアントが必要でした。最初に選んだのは [OpenSearch Java client](https://github.com/opensearch-project/opensearch-java) です。このクライアントは仕様から自動生成された信頼性の高いクライアントで、理想的な選択肢に見えました。特に、将来 SDK を他のプログラミング言語に移植する計画があり、どの言語にも同様のクライアントがあるため、好都合でした。新しくエクステンションを開発する場合は、今でもこのクライアントを推奨しています。しかし、実験版のリリースに向けた作業では、Anomaly Detection が既存の NodeClient API に強く依存していたため、書き直すコードが多くなりすぎました。

Java high-level REST client は現在 OpenSearch core に含まれており、NodeClient API とほぼ同じインターフェースを持っています。ただし、非推奨化が提案されています。初期の移行作業ではこのクライアントを使い、OpenSearch 3.0 または 4.0 で削除されるまでクライアントを切り替えないことにしました。これにより作業量を最小限に抑え、少数のラッパークラスを追加するだけですべての API を短期間で移行できました。

作業量を抑えようとした結果、非効率な処理もいくつか実装してしまいました。Anomaly Detection プラグインは OpenSearch の cluster state オブジェクトを頻繁に使っていました。OpenSearch core の中では cluster state が常に最新に保たれているので、情報を効率よく取得するのに役立っていました。しかしエクステンションの環境では、たとえばインデックスやエイリアスが存在するかを確認するためだけに cluster state 全体を [何度も](https://github.com/opensearch-project/opensearch-sdk-java/issues/674) 取得することになり、リソースを無駄に消費して多くの API タイムアウトを引き起こしました (最初のプロトタイプでは、detector の作成に 13 秒近くかかることがよくありました)。この問題を解決するため、[既存の設定](https://github.com/opensearch-project/opensearch-sdk-java/pull/818) を使い、[Index API](https://github.com/opensearch-project/anomaly-detection/pull/919) と [Cluster API](https://github.com/opensearch-project/anomaly-detection/pull/921) を対象を絞って呼び出すように変更しました。これにより、起動にかかる時間を 1 秒未満に短縮しました。

実装の詳細や、プラグイン版とエクステンション版の Anomaly Detection の違いは、[エクステンション版 Anomaly Detection のコード](https://github.com/opensearch-project/anomaly-detection/tree/feature/extensions) を参照してください。

## 性能テスト

[エクステンションとして動作する高カーディナリティ異常検知 (HCAD) のベンチマーク](https://github.com/opensearch-project/opensearch-sdk-java/issues/652) を取るため、[こちらの記事](https://opensearch.org/blog/one-million-enitities-in-one-minute/) で説明されている構成を再現しました。ただし、r5.2xlarge のデータノード 36 台を、r5.2xlarge のデータノード 28 台と Anomaly Detection エクステンションを実行する r5.16xlarge インスタンス 1 台に置き換えています。合計のコストは元の構成と同じです。1,000 個のエンティティについて過去の 1,000 期間を分析し、100 万件の結果を生成しました。

```json
GET /_extensions/_ad/detectors/results/_search
{
  "query": {
    "range": {
      "execution_start_time": {
        "gte": 1687456200000,
        "lte": 1687456260000
      }
    }
  },
  "track_total_hits": true
}
```

```json
{
    ...
    "hits": {
        "total": {
            "value": 1000000,
            "relation": "eq"
        },
        ...
    ...
}
```

プラグインは、クラスタの性能を安定させるためにこの分析の処理レートを制限しています。いくつか調整を加えたところ (同時に実行する detector のタスク数を 10 から 96 に増やし、バッチタスクの分割実行の間隔を 5 秒から 3 秒に短縮しました)、エクステンション版の Anomaly Detection はこの分析を 55 秒で完了しました。ただし、これは厳密に同じ条件での比較ではありません。前述の記事のテストでは、小さなモデル 100 万個に対してそれぞれ 1 つの時間区間を処理し、100 万件の結果を生成していました (エクステンションでリアルタイムの異常検知に対応する実装が、まだ間に合っていませんでした)。それでも、エクステンションがそのような環境で動作できるようになれば、1 台または少数のノードで 100 万個のモデルをサポートできると考えています。

エクステンションはリモートノード上で動作したため、想定どおり API 呼び出しのレイテンシは増加しました。たとえば、detector の開始と停止の呼び出しは 50〜100ms から 200〜300ms になりました。これらの呼び出しは Anomaly Detection のセットアップに使う補助的な CRUD 操作です。以下の図に、エクステンションとプラグインのレイテンシの比較を示します。詳細は [Anomaly Detection エクステンションの性能テスト](https://github.com/opensearch-project/opensearch-sdk-java/issues/725#issuecomment-1597874382) を参照してください。

![](/images/introducing-extensions-for-opensearch/0c3327a9b748.png)

## 性能の改善

Anomaly Detection をプラグインからエクステンションに移行しても、エンドユーザーから見た性能は既存と同等であることを確認できました。さらに、以下の 3 つの方法で性能を改善できると考えています。

### 1. より安価なクラスタを使う

Anomaly Detection をエクステンションとして書き直したことで、同じ性能基準を満たしたままクラスタのコストを削減できることがわかりました。Anomaly Detection がデータノード上で動作しなくなったため、メモリ最適化の r5.2xlarge ノードをすべて汎用の c5.2xlarge ノードに置き換えられました。その結果、エクステンション用ノード 1 台分のコストは増えるものの、過去データの分析ではデータノード 1 台あたりのコストを 33% 削減できました。

さらに、データの検索と結果のインデックス作成を最適化するために、データノードの数も減らせました。元の性能ベンチマークでは、ほとんどのデータノードが結果のインデックス作成以外にはほとんど使われていませんでした。そこで、c5.2xlarge のデータノード 24 台と r5.16xlarge のエクステンション用ノード 1 台だけのクラスタをテストしたところ、さらに 33% 削減できました。クラスタに求められる他のリソース要件にもよりますが、実験と調整を重ねれば、さらに最適な組み合わせが見つかると考えています。

### 2. インデックス作成のスループットを上げる

この実験はまだ行っていませんが、シャード数を増やすなど、Anomaly Detection とは切り離してクラスタ側を調整すれば、Anomaly Detection の結果をインデックスに書き込むときのスループットを上げられると考えています。

### 3. 過去データの結果の生成レートを上げる

Anomaly Detection の過去データ向け HCAD は、クラスタのリソースを使い切らないように、3 つの制限を設けています。過去の期間の結果を生成するレートを制限し、Anomaly Detection が使えるメモリをヒープの半分までに抑え、検知に使う同時スレッド数の上限を 10 にしています。エクステンションであれば、CPU や RAM を追加する、クラスタの他の部分とは独立して SSD のスワップ領域を用意する、エクステンション用ノードを水平にスケールする、といった方法でこれらの制限を引き上げられます。

## まとめ

エクステンションでは、実行するタスクに合わせてすべてのリソースを適切なサイズにできるので、コストを抑えながら性能を高められます。今回のテストでは、過去データの異常検知のためにクラスタ全体をメモリ最適化のサーバーにする必要がなかったため、データノード 1 台あたりのコストを 33% 削減できました。

プラグインとしての Anomaly Detection は、CPU とメモリを OpenSearch の I/O 処理と共有するため、クラスタの安定性を保つには自身のリソース消費を制限しなければなりません。たとえば Anomaly Detection プラグインの HCAD のテストでは、モデルが使えるのはヒープの半分までに制限されており、そのヒープ自体もノードのメモリの半分でした。Anomaly Detection をエクステンションとして動かすシナリオでは、ヒープをサーバーのメモリの大部分まで拡大し、Anomaly Detection のタスク専用の 64 vCPU をすべて使い切ることができました。

既存のプラグインのうち、メモリや CPU がボトルネックになるものは、どれも同様にこのモデルの恩恵を受けられます。ML Commons、k-NN、Reporting などがその例です。また、この新しい仕組みを使えば、リランキング、データ変換、ビッグデータ処理、動画のインデックス作成など、リソースを多く消費する新しいエクステンションも実装できます。

## 今後の予定

ここまでの拡張性の取り組みの進捗と、初期の性能ベンチマークの結果に大変満足しています。今後、短期的には Extensibility プロジェクトで得た知見を活かし、OpenSearch の機械学習 (ML) 関連の機能で拡張性を実現することに注力します。目標は、仕様ベースのアプリケーションフレームワークを提供することです。このフレームワークを使うと、ユーザーは OpenSearch 上でコードを書かずに ML を活用したアプリケーションを作成できます。最終的には、OpenSearch を使った ML アプリケーションのテスト、構築、デプロイを、ワンクリックで簡単に行えるようにすることを目指しています。また、この実験的な機能と SDK を一般提供 (GA) としてリリースすると決める前に、皆さんのフィードバックをいただきたいと考えています。[エクステンションのドキュメント](https://opensearch-project.github.io/opensearch-sdk-java/) を読んだうえで実験的なエクステンションを実装し、[OpenSearch フォーラム](https://forum.opensearch.org/) への投稿や [`opensearch-sdk-java` リポジトリ](https://github.com/opensearch-project/opensearch-sdk-java/) での issue 作成でフィードバックをお寄せください。皆さんの声をお待ちしています。
