---
title: "[翻訳] Data Prepper 1.3.0 リリース: 新しい aggregate プロセッサー"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-03-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-data-prepper-1-3-0-with-new-aggregation-processor/

Data Prepper は、トレースデータとログデータを対象としたオープンソースのデータコレクターです。後段での分析や可視化に向けて、データのフィルタリング、エンリッチメント、集約を行えます。Data Prepper 1.3.0 で追加された新機能により、ログのエンリッチメントと集約で対応できる範囲が広がりました。このリリースには、イベントのフィールドを変更するプロセッサー、別々のログイベントを 1 つに集約するプロセッサー、特定のイベントを破棄するプロセッサーなどが含まれます。

本記事では、Data Prepper 1.3.0 に含まれる新しいエンリッチメント用プロセッサーの一部を紹介します。プロセッサーの一覧と各ドキュメントへのリンクは[リリースノート](https://github.com/opensearch-project/data-prepper/blob/main/release/release-notes/data-prepper.release-notes-1.3.0.md)に記載しています。

## mutate プロセッサーと文字列プロセッサー

[mutate event プロセッサー](https://github.com/opensearch-project/data-prepper/blob/main/data-prepper-plugins/mutate-event-processors/README.md)を使うと、イベント内のエントリーの名前変更、コピー、追加、削除ができます。たとえば Add Entry プロセッサーを使えば、データの流れをデバッグするためのエントリーをデータに追加できます。

```yaml
...
processor:
  - add_entries:
    entries:
    - key: "debug"
      value: true
...
```

mutate string プロセッサーは、受信データ内の文字列を操作する機能を提供します。たとえば文字列を配列に分割したい場合は、次のプロセッサーを追加します。

```yaml
...
processor:
  - split_string:
    entries:
    - source: "message"
      delimiter: "&"
...
```

この設定では、`"a&b&c"` のような文字列を持つ `message` という名前のエントリーが `["a", "b", "c"]` に変換されます。現時点でサポートしている操作は `lowercase`、`uppercase`、`trim`、`substitute`、`split` です。

[Logstash 変換ツール](https://github.com/opensearch-project/data-prepper/blob/main/docs/logstash_migration_guide.md)も更新され、Logstash の `mutate` フィルターをこれらの新しいプロセッサーに変換できるようになりました。

## drop プロセッサーによるフィルタリング

Data Prepper は新たに [drop プロセッサー](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/drop-events-processor)に対応し、指定したログイベントを除外できるようになりました。たとえば Web リクエストのログを収集していて、成功しなかったリクエストだけを保存したいとします。この場合、レスポンスが 400 未満のリクエストを破棄するパイプラインを作れば、HTTP ステータスコードが 400 以上のものだけが残ります。次のパイプラインの例に、この設定方法を示します。

```yaml
log-pipeline:
  source:
    http:
      ssl: false
  processor:
    - grok:
        match:
          log: [ "%{COMMONAPACHELOG}" ]
    - drop:
        drop_when: "/response < 400"
  sink:
    - opensearch:
        hosts: [ "https://opensearch:9200" ]
        index: failure_logs
```

この例では、プロセッサーの 1 つが `drop` です。`drop_when` プロパティには、パイプラインからどのイベントを破棄するかを決める条件を指定します。ここでの条件は `/response < 400` です。

## 文字列からキーと値のペアを抽出する

ログデータには、キーと値のペアからなる文字列がよく含まれます。よくある例が HTTP のクエリ文字列です。たとえば Web ユーザーがページ送りのある URL にアクセスすると、HTTP ログには `page=3&q=my-search-term` のようなクエリ文字列が記録されます。検索語を使って分析したい場合は、クエリ文字列から `q` の値を取り出す必要があります。Data Prepper の新しい [key-value プロセッサー](https://github.com/opensearch-project/data-prepper/blob/main/data-prepper-plugins/key-value-processor/README.md)を使うと、こうした文字列からキーと値を柔軟に抽出できます。

次の例は、新しい `split_string` プロセッサーと `key_value` プロセッサーを使って、Apache のログ行からクエリパラメーターを取得する方法を示しています。

```yaml
processor:
  - grok:
      match:
        message: [ "%{COMMONAPACHELOG}" ]
  - split_string:
      entries:
        - source: request
          delimiter: "?"
  - key_value:
      source: "/request/1"
      field_split_characters: "&"
      value_split_characters: "="
      destination: query_params
```

## イベントにタイムスタンプを設定する

Data Prepper に新しく追加された [date プロセッサー](https://github.com/opensearch-project/data-prepper/blob/main/data-prepper-plugins/date-processor/README.md)を使うと、パイプラインの作成者がタイムスタンプを設定できます。方法は 2 つあります。1 つ目は、現在のイベント内のフィールドを日時パターンに従って解析する方法です。ログイベントにすでにタイムスタンプが含まれている場合に使います。タイムスタンプが別のタイムゾーンのものである場合に備えて、タイムゾーンも設定できます。2 つ目は、Data Prepper がイベントを受信した時刻をそのイベントのタイムスタンプとして使う方法です。タイムスタンプを含まないログデータを受信する場合に使います。

## aggregate プロセッサー

一定期間にわたって、複数のイベントのデータを集約したいという要望はよくあります。集約によって不要なログの量を減らせますし、複数行のログが別々のイベントとして届くケースにも対応できます。`aggregate` プロセッサーはステートフルなプロセッサーです。指定した [identification_keys](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/aggregate-processor#identification_keys) の値に基づいてイベントをグループにまとめ、グループごとに `remove_duplicates` や `put_all` などの [action](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/aggregate-processor#action) を実行します。action は既存のものを使うこともできますし、独自の集約を行う action を Java で実装することもできます。

aggregate プロセッサーの状態はメモリに保持されます。たとえば 4 つのイベントを 1 つにまとめるには、Data Prepper は最初の 3 つのイベントの一部を保持しておく必要があります。イベントの集約グループの状態を保持する期間は設定できます。ログの内容、使用する集約 action、利用できるメモリ量によっては、長い期間にわたって集約することもできます。

Data Prepper 1.3 では、`aggregate` プロセッサー用に `remove_duplicates` と `put_all` の 2 つの action をリリースします。独自の action も簡単に作成できます。独自 action の作成について詳しくは [aggregate の README](https://github.com/opensearch-project/data-prepper/tree/main/data-prepper-plugins/aggregate-processor#creating-new-aggregate-actions) を参照してください。Data Prepper にサポートしてほしい action があれば、[GitHub issue](https://github.com/opensearch-project/data-prepper/issues/new/choose) を作成してください。

現時点では、aggregate プロセッサーが使えるのは単一ノード構成の Data Prepper クラスターに限られます。今後のリリースで、[peer forwarder](https://github.com/opensearch-project/data-prepper/issues/700) を利用して複数ノードのクラスターでも集約できるようにする予定です。

次のパイプライン設定では、`grok` プロセッサーで `sourceIp`、`destinationIp`、`port` の各フィールドを抽出し、`aggregate` プロセッサーと `put_all` action を使って、これらのフィールドをキーに 30 秒間集約します。30 秒が経過すると、集約されたログが OpenSearch sink に送られます。

```yaml
aggregate_pipeline:  
   source:
     http:
       ssl: false
   processor:
     - grok:
         match: 
           log: ["%{IPORHOST:sourceIp} %{IPORHOST:destinationIp} %{NUMBER:port:int}"]
          
     - aggregate:
         group_duration: "30s"
         identification_keys: ["sourceIp", "destinationIp", "port"]
         action:
           put_all:
   sink:
     - opensearch:
         hosts: ["https://opensearch:9200"]
         index: aggregated_logs
```

次のログのバッチを受信したとします。

```
  { "log": "127.0.0.1 192.168.0.1 80", "status": 200 }
  { "log": "127.0.0.1 192.168.0.1 80", "bytes": 1000 }
  { "log": "127.0.0.1 192.168.0.1 80" "http_verb": "GET" }
```

grok プロセッサーが `identification_keys` を抽出し、次のログを作成します。

```
  { "sourceIp": "127.0.0.1", "destinationIp": "192.168.0.1", "port": 80, "status": 200 }
  { "sourceIp": "127.0.0.1", "destinationIp": "192.168.0.1", "port": 80, "bytes": 1000 }
  { "sourceIp": "127.0.0.1", "destinationIp": "192.168.0.1", "port": 80, "http_verb": "GET" }
```

`aggregate` プロセッサーが最初のログを受信してから 30 秒が経過するとグループが確定し、次の集約済みログが sink に送られます。

```
{ "sourceIp": "127.0.0.1", "destinationIp": "192.168.0.1", "port": 80, "status": 200, "bytes": 1000, "http_verb": "GET" }
```

## その他の改善

ここまで紹介した新機能のほかにも、Data Prepper 1.3.0 にはいくつかの改善が含まれています。

- OpenSearch のユーザーの多くは、ストレージコストを抑えるために時間ベースでインデックスをローテーションしています。ログ用のインデックスについて、インデックス名に日時パターンを使うよう Data Prepper を設定できるようになりました。また、Logstash の設定ファイルにある日時パターン付きのインデックス名も変換できます。
- パイプライン内では「Prepper」ではなく「Processor」という用語を使うようになりました。これにより、製品としての Data Prepper と、エンリッチメントや変換を行うプロセッサーを区別しやすくなります。
- Data Prepper は内部でプラグインを新しい Event モデルに移行しています。移行が完了すると、汎用のプロセッサーがトレースを含むあらゆる種類のイベントで動作するようになります。このリリースには、その一環として一部のトレース用 source と sink がイベントを扱えるようにする作業が含まれています。

## 次のリリースに向けて

このリリースにより、開発者やチームは Data Prepper でより多くのログのユースケースに対応できるようになりました。[Data Prepper 1.4](https://github.com/opensearch-project/data-prepper/milestone/5) でも重要な機能の追加を予定しています。特に次の大きな変更を紹介します。

- [コミュニティからのコントリビューション](https://github.com/opensearch-project/data-prepper/pull/1154)により、Data Prepper がメトリクスに対応し始めます。
- 種類の異なるイベントを別々の sink にルーティングしたいという要望が多く寄せられています。Data Prepper の[条件付きルーティング](https://github.com/opensearch-project/data-prepper/issues/1007)により、新しい Data Prepper の式の構文に基づいてルーティングできるようになります。

今後予定しているその他の変更は [Data Prepper のロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。ロードマップに特に関心のある機能があれば、その issue にコメントしてください。チームが優先順位を決める際の参考にします。[GitHub issue](https://github.com/opensearch-project/data-prepper/issues/new/choose) を作成して変更をリクエストすることもできます。このプロジェクトはオープンソースであり、[コミュニティからのコントリビューション](https://github.com/opensearch-project/data-prepper/blob/main/CONTRIBUTING.md)を歓迎しています。
