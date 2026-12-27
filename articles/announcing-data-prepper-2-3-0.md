---
title: "[翻訳] Data Prepper 2.3.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2023-06-06
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-3-0/

Data Prepper 2.3.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは、関数、算術演算、文字列演算を含む複雑な式を Data Prepper で処理できるようにする変更を多数加えました。

## Data Prepper の式の機能拡張

Data Prepper 2.3 では、式の中で関数を使えるようになりました。使える関数の一覧は [Expression syntax](https://opensearch.org/docs/latest/data-prepper/pipelines/expression-syntax/) のドキュメントにあります。

Data Prepper 2.3 の式は、[条件式](#条件式)、[算術式](#算術式)、[文字列式](#文字列式)の 3 種類です。

### 条件式

条件式は評価結果がブール型になる式で、今回から式の中に関数を書けるようになりました。たとえば `length(/message) > 20` は、イベントの message フィールドの長さが 20 より大きければ true、そうでなければ false になります。

### 算術式

算術式は評価結果が整数型または浮動小数点型になる式です。`+,-,*,/` などの基本的な算術演算子を使え、オペランドには関数、JSON ポインター、リテラルを指定できます。たとえば以下の式は、イベントの `message` フィールドの長さにイベントメタデータの `integerField` の値を足し、そこから 1 を引きます。

```
length(/message) + getMetadata("integerField") - 1
```

### 文字列式

文字列式は評価結果が文字列型になる式です。文字列連結演算子を使え、オペランドには関数、JSON ポインター、リテラルを指定できます。たとえば以下の式は、イベントの文字列型フィールド `message1` と `message2` を連結し、その後ろに "suffix" を付け加えます。

```
/message1 + /message2 + "suffix"
```

## イベントのタグ付け

Data Prepper 2.3 では、`grok` プロセッサーでイベントにタグを付けられるようになりました。タグ付けは任意で、以下のように設定します。

```yaml
processor:
   - grok:
        match:
          message: <pattern>
        tags_on_match_failure: ["grok_match_fail", "another_tag"]
```

付いたタグは、各プロセッサーやルーティングの条件式で `hasTags()` 関数を使って確認でき、取り込みを条件によって切り替えられます。たとえば、タグ `grok_match_fail` が付いているかを確認する条件式は `hasTags("grok_match_fail")` です。

## `add_entries` プロセッサーの機能拡張

`add_entries` プロセッサーは、値を式で指定できるようになり、イベントメタデータのキーも設定できるようになりました。

### 式による値の指定

[`add_entries`](https://opensearch.org/docs/latest/data-prepper/pipelines/configuration/processors/add-entries/) プロセッサーで、式の評価結果を値として追加できるようになりました。式の戻り値の型はブール型、整数型、浮動小数点型、文字列型のいずれかです。以下は `value_expression` オプションを使った `add_entries` プロセッサーの設定例です。

```yaml
processor:
   - add_entries:
       entries:
         - key: "request_len"
           value_expression: "length(/request)"
```

この設定は、キーが `request_len` で、値が request フィールドの長さであるエントリーを追加します。値の式には、サポートされている式のどれでも使えます。詳細は [Supported operators](https://github.com/opensearch-project/data-prepper/blob/main/docs/expression_syntax.md) を参照してください。

### イベントメタデータのキーの設定

`add_entries` プロセッサーは、イベント本体ではなくイベントのメタデータにエントリーを追加することもできます。以下はメタデータにエントリーを追加する `add_entries` プロセッサーの設定例です。

```yaml
processor:
   - add_entries:
       entries:
         - metadata_key: "request_len"
           value_expression: "length(/request)"
```

この設定は、イベントメタデータに、キーが `request_len` で値が request フィールドの長さである属性を追加します。値は、entries フィールドの value、format、`value_expression` のいずれかのオプションで設定できます。

## Amazon S3 シンク

Data Prepper で、Amazon Simple Storage Service (Amazon S3) シンクに改行区切り JSON (ndjson) 形式でデータを保存できるようになりました。Amazon S3 は、大量のデータを高い信頼性と低いコストで保存する手段として広く使われています。

Amazon S3 にデータを取り込めるようになったことで、データパイプラインの選択肢が広がります。たとえば以下のような使い方ができます。

- ノイズの多いデータや重要度の低いデータを OpenSearch ではなく Amazon S3 に振り分けて、OpenSearch クラスターの負荷を下げられます。これにより、コンピューティングとストレージのコストを節約できます。
- 正規化したデータを Amazon S3 に取り込んで手元に置いておけば、将来の処理に使えます。

## テールサンプリング

Data Prepper 2.3.0 では、シンクに送るイベントの数を制限するテールサンプリングに対応しました。OpenTelemetry が提供するテールサンプリングと同様の機能です。[OpenTelemetry](https://opentelemetry.io/) のテールサンプリングについては、ブログ記事 ["Tail Sampling with OpenTelemetry: Why it's useful, how to do it, and what to consider"](https://opentelemetry.io/blog/2022/tail-sampling/) を参照してください。

Data Prepper のテールサンプリングは、`aggregate` プロセッサーのアクションとして提供されます。イベントは `group_duration` の時間を過ぎても `aggregate` プロセッサーに保持され、直近の `wait_period` の間にイベントを 1 件も受信しなくなるまで保持され続けます。

たとえば以下の設定では、エラーを含むトレースはすべてシンクに送り、エラーでないイベントはユーザーが指定した `percent` の確率でサンプリングします。

```yaml
trace-normal-pipeline:
  source:
    otel_trace_source:
      ssl: false
  processor:
    - trace_peer_forwarder:
  processor:
    - aggregate:
        identification_keys: ["traceId"]
        action:
          tail_sampler:
            percent: 20
            wait_period: "15s"
            error_condition: "/traceGroupFields/statusCode == 2"
        group_duration: "30s"
 sink:
    - opensearch
         hosts: ["https://opensearch:9200"]
         insecure: true
         username: "admin"
         password: "admin"
         index: sampled-traces
```

## Obfuscate プロセッサー

Data Prepper 2.3.0 では、指定したフィールドの値をマスク文字に置き換えて機密データを難読化できるようになりました。たとえば以下の設定は、`source` フィールドで指定したキーの値のうち、パターンに一致する部分を難読化します。パターンを指定しない場合は、`source` フィールドで指定したキーの値全体を難読化します。

```yaml
processor:
  - obfuscate:
      source: "log"
      target: "new_log"
      patterns:
        - "[A-Za-z0-9+_.-]+@([\\w-]+\\.)+[\\w-]{2,4}"
      action:
        mask:
          mask_character: "#"
          mask_character_length: 6
  - obfuscate:
      source: "phone"
```

## 使ってみる

- Data Prepper のダウンロードは、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページを参照してください。
- Data Prepper の使い方は、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.4 で進めている作業については、[Data Prepper のロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。

## コントリビューターへの感謝

以下のコミュニティメンバーがこのリリースに貢献してくれました。ありがとうございます。

- [ajeeshakd](https://github.com/ajeeshakd) – Ajeesh Gopalakrishnakurup
- [ashoktelukuntla](https://github.com/ashoktelukuntla) – Ashok Telukuntla
- [asifsmohammed](https://github.com/asifsmohammed) – Asif Sohail Mohammed
- [chenqi0805](https://github.com/chenqi0805) – Qi Chen
- [cmanning09](https://github.com/cmanning09) – Christopher Manning
- [daixba](https://github.com/daixba) – Aiden Dai
- [deepaksahu562](https://github.com/deepaksahu562) – Deepak Sahu
- [dlvenable](https://github.com/dlvenable) – David Venable
- [engechas](https://github.com/engechas) – Chase Engelbrecht
- [graytaylor0](https://github.com/graytaylor0) – Taylor Gray
- [kkondaka](https://github.com/kkondaka) – Krishna Kondaka
- [oeyh](https://github.com/oeyh) – Hai Yan
- [rajeshLovesToCode](https://github.com/rajeshLovesToCode) – Rajesh
- [tmonty12](https://github.com/tmonty12) – Thomas Montfort
- [udaych20](https://github.com/udaych20) – Uday Chintala
- [umayr-codes](https://github.com/umayr-codes) – Umair Husain
- [wanghd89](https://github.com/wanghd89)
