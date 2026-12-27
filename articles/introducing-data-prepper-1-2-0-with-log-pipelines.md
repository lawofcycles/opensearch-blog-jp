---
title: "[翻訳] Data Prepper 1.2.0 リリース: ログパイプラインに対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "fluentbit", "logstash", "observability"]
publication_name: "opensearch"
published: true
published_at: 2021-12-15
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-data-prepper-1-2-0-with-log-pipelines/

開発チームは Data Prepper と OpenSearch の [Trace Analytics](https://opensearch.org/docs/latest/observability-plugins/trace/index/) を使って、自分たちのアプリケーションの動作を把握しています。これからは、Data Prepper と OpenSearch をログ分析にも使えるようになります。Data Prepper 1.2.0 はすでに公開されており、今日からログの取り込みに利用できます。このリリースでは、[Fluent Bit](https://fluentbit.io/) から OpenSearch へのログ収集、Logstash 設定ファイルのサポート、その他の改善が加わりました。

## ログの取り込み

### ログの課題

OpenSearch はログデータの検索に適したツールで、すでに多くの開発者がログ分析に使っています。最近のアプリケーションは分散構成になっていて、複数のサービスが別々のサーバーで動いていることも珍しくありません。開発者は、顧客から報告された問題に素早く対応し、アプリケーションのパフォーマンス、可用性、セキュリティを改善するために、ログデータを 1 か所に集めて分析したいと考えています。

ただし、ログデータを OpenSearch に取り込むのは簡単ではありません。アプリケーションログは一般に非構造化データです。人が読めるテキストの行ではあっても、大規模な検索や分析には向いていません。特定の時間帯に発生した遅い HTTP リクエストを探すといった、重要なイベントの検索を可能にするには、OpenSearch 上でログデータを構造化しておく必要があります。

### 解決策

Data Prepper は、[FluentBit](https://fluentbit.io/) を使った OpenSearch へのログ取り込みに対応しました。FluentBit は Apache ライセンスで提供されている、広く使われているログフォワーダーです。アプリケーションと同じ環境で動作し、ログファイルを読み取って HTTP で送信先に転送します。Data Prepper は新しい [http source プラグイン](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/http-source)でこのログ行を受け取り、1 行ずつ個別の OpenSearch ドキュメントとして保存します。

以下の図に、FluentBit、Data Prepper、OpenSearch を使ったログ取り込みの基本的なアーキテクチャを示します。

![](/images/introducing-data-prepper-1-2-0-with-log-pipelines/4662e1e051e5.png)

このリリースでは、`grok` prepper を使ってログデータを構造化する方法も提供しています。パイプラインの作成者は、既知のログ形式に合わせて [`grok` prepper を設定](https://github.com/opensearch-project/data-prepper/tree/1.2.0/data-prepper-plugins/grok-prepper)できます。Data Prepper は、ログ行のうち指定された部分を抽出し、送信先の OpenSearch ドキュメントの特定のフィールドに格納します。`grok` prepper はパターンを使って、受け取ったログデータの一部を抽出します。定義済みのパターンが多数用意されているほか、正規表現を使って独自のパターンを作成することもできます。Data Prepper がサポートする定義済みパターンのうち、よく使われるものをいくつか紹介します。

- `INT`: 整数値
- `UUID`: UUID
- `IP`: IPv4 または IPv6 の IP アドレス
- `IPORHOST`: IP アドレスまたはホスト名
- `MONTH`: グレゴリオ暦の月名。完全な形 (January) と省略形 (Jan) のどちらにも一致する
- `LOGLEVEL`: ERROR、WARN、DEBUG などの一般的なログレベル

ログを取り込むように Data Prepper を設定するには、`http` source、`grok` prepper、`opensearch` sink を組み合わせたパイプラインを作成します。以下の図に、このパイプラインでのデータの流れを示します。

![](/images/introducing-data-prepper-1-2-0-with-log-pipelines/b2de591fcbad.png)

### 例

ここでは Apache HTTP のログを例に、この仕組みを説明します。Apache HTTP は広く使われている Web サーバーで、HTTP リクエストを [Common Log Format](https://httpd.apache.org/docs/2.4/logs.html#accesslog) で記録します。

以下は Common Log Format のログ行の例です。

```
127.0.0.1 - admin [30/Nov/2021:11:34:28 -0500] "GET /hello/server HTTP/1.1" 200 4592
```

この行には、開発者が OpenSearch ドキュメントのフィールドとして持たせたい情報が含まれています。パイプラインの作成者は `grok` prepper を使って、ログ行の各部分を個別のフィールドに抽出します。

これらのフィールドを抽出するには、以下の設定で grok prepper を作成します。

```yaml
- grok:
    match:
      log: [ "%{IPORHOST:clientip} %{USER:ident} %{USER:auth} \[%{HTTPDATE:timestamp}\] "(?:%{WORD:verb} %{NOTSPACE:request}(?: HTTP/%{NUMBER:httpversion})?|%{DATA:rawrequest})" %{NUMBER:response} (?:%{NUMBER:bytes}|-)" ]
```

この設定により、OpenSearch ドキュメントに新しいフィールドが追加されます。以下の表に、上の例のログ行から追加されるフィールドの一部を示します。

| ドキュメントのフィールド名 | 意味 | 上の例のログ行から得られる値 |
|---|---|---|
| clientip | リクエスト元の IP アドレス | 127.0.0.1 |
| auth | リクエスト元のユーザー名 | admin |
| timestamp | リクエストのタイムスタンプ | 30/Nov/2021:11:34:28 -0500 |
| verb | HTTP メソッド | GET |
| request | リクエストパス | /hello/server |
| httpversion | 使用された HTTP のバージョン | HTTP/1.1 |
| response | レスポンスの HTTP ステータスコード | 200 |
| bytes | レスポンスのサイズ (バイト) | 4592 |

Apache の Common Log Format はよく使われる形式なので、Data Prepper には同じ抽出を行うための短縮パターンが用意されています。Apache のログからデータを抽出するには、以下のように grok を設定します。

```yaml
  - grok:
      match:
        log: [ "%{COMMONAPACHELOG}" ]
```

ログの取り込みを始めるには、[Log Analytics ガイド](https://github.com/opensearch-project/data-prepper/blob/1.2.0/docs/log_analytics.md)を読み、[デモ一式](https://github.com/opensearch-project/data-prepper/blob/1.2.0/examples/log-ingestion/log_ingestion_demo_guide.md)を試してみてください。

## Logstash 設定ファイルとの互換性

すでに Logstash でログを取り込んでいるチームもあるでしょう。Data Prepper 1.2.0 は、既存の Logstash 設定ファイルを解析して、同等のパイプラインを作成します。現時点で対応しているのはシンプルな Logstash 設定だけですが、拡張しやすい設計になっています。今後のバージョンでは、より複雑な Logstash 設定ファイルにも対応範囲を広げる予定です。移行を始める際は、Data Prepper の [Logstash 移行ガイド](https://github.com/opensearch-project/data-prepper/blob/main/docs/logstash_migration_guide.md)を参照してください。

## その他の改善

Data Prepper 1.2.0 には、ほかにも注目すべき改善がいくつかあります。

- **Data Prepper のデフォルト設定:** Data Prepper にデフォルトの設定ファイルが用意され、すぐに使い始められるようになりました。この設定では、デモ用の証明書を使った SSL でコア API を起動し、デフォルトのユーザー名とパスワードでコア API を保護します。
- **認証の設定:** 既存の [OTel Trace Source プラグイン](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/otel-trace-source)は、[OpenTelemetry Protocol](https://github.com/open-telemetry/oteps/blob/main/text/0035-opentelemetry-protocol.md) のトレースデータを受け付けます。既存の OTel Trace Source プラグインと新しい HTTP source プラグインの両方で、認証方式を設定できるようになりました。HTTP Basic 認証のユーザー名とパスワードを設定することも、独自の認証を実装したプラグインを作成することもできます。
- **プラグインフレームワーク:** 新しいプラグインフレームワークでは、より柔軟な方法でプラグインを作成できるようになり、プラグイン作成者にとって開発しやすくなりました。今後、コミュニティ主導のプラグインを増やしていくための準備も兼ねています。
- **OpenSearch へのプロキシ接続のサポート:** ネットワーク構成上必要な場合に、プロキシ経由で Data Prepper を OpenSearch クラスターに接続できるようになりました。
- **Log4j の修正:** このリリースでは Log4j 2.16.0 を使用しており、[CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228) と [CVE-2021-45046](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2021-45046) が修正されています。また、同様の攻撃に対するセキュリティ強化として JNDI を無効にしています。

## 今後の予定

Data Prepper 1.2.0 のリリースを終え、チームはすでに [Data Prepper 1.3.0](https://github.com/opensearch-project/data-prepper/milestone/2) の開発に取りかかっています。次のリリースでは、ログデータをエンリッチする方法を増やすことに重点を置きます。優先する機能は、現在のコミュニティのニーズをもとに決めています。

Data Prepper にどんな機能が欲しいですか。[プロジェクトのロードマップ](https://github.com/orgs/opensearch-project/projects/221)には、いくつかの方法で意見を反映できます。まず、必要だと思う GitHub の Issue にコメントするか、賛成票を投じてください。次に、欲しい機能がロードマップに見当たらない場合は、[機能リクエストを作成](https://github.com/opensearch-project/data-prepper/issues/new/choose)してください。最後に、Data Prepper はオープンソースであり、[コントリビューションを歓迎しています](https://github.com/opensearch-project/data-prepper/blob/main/CONTRIBUTING.md)。欲しい機能を自分で開発することもできます。取り組みたい Issue があれば意思表示してください。Data Prepper のメンテナーが作業を始める手助けをします。
