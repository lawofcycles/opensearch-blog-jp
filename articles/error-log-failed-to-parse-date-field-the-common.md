---
title: "[翻訳] エラーログ: failed to parse date field (よくあるマッピングエラー)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "mapping", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-21
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-failed-to-parse-date-field-the-common-mapping-error/

**エラーログ:** これは `MapperParsingException` ([シリーズ第 6 回](https://opensearch.org/blog/error-logs/error-log-mapper_parsing_exception-the-wrong-data-type-error/)) の一種で、特に発生頻度の高いエラーです。bulk リクエストの失敗として返されます。

```json
{
  "error": {
    "root_cause": [
      {
        "type": "mapper_parsing_exception",
        "reason": "failed to parse field [@timestamp] of type [date]...
                   Preview of field's value: '03/Nov/2025:10:30:00 +0000'"
      }
    ],
    "type": "mapper_parsing_exception",
    "reason": "failed to parse field [@timestamp] ...",
    "caused_by": {
      "type": "illegal_argument_exception",
      "reason": "failed to parse date field [03/Nov/2025:10:30:00 +0000]...
                 Cannot parse '03/Nov/2025:10:30:00 +0000':
                 Value 'Nov' at index 3 is not supported for 'MONTH_OF_YEAR'"
    }
  },
  "status": 400
}
```

## なぜ発生するのか

このエラーは、`date` フィールドに**文字列**の値を送ったものの、その文字列の形式が、OpenSearch に受け付けるよう設定されているどの形式とも**一致しなかった**ことを意味します。

OpenSearch の `date` フィールドは、デフォルトでは **ISO 8601** (例: `2025-11-03T10:30:00Z`) のような標準的な形式か、エポックミリ秒を受け付けるように設定されています。

上の例では、ログが Common Log Format の日付 (`03/Nov/2025...`) を送っており、デフォルトのパーサーはこの形式を解釈できません。パーサーは `Nov` を (`MONTH_OF_YEAR` の) 数値として読み取ろうとして失敗しています。

## ベストプラクティス

1. **送信元で形式をそろえる (最善の方法):** *最も望ましい*のは、取り込み側のクライアント (Logstash、Filebeat、アプリケーション) を修正することです。JSON を送信する前に独自形式の日付文字列をパースし、標準の ISO 8601 形式に変換します。こうすればデータの形式がそろい、どこでもそのまま扱えるようになります。
2. **インジェストパイプラインを使う:** クライアントを修正できない場合は、`date` プロセッサーを含む OpenSearch の**インジェストパイプライン**を使います。インジェストパイプラインはドキュメントがインデックスされる*前*にドキュメントを受け取り、標準外の日付をパースして正しい形式に変換します。
3. **マッピングに形式を追加する (OpenSearch 側で対処する方法):** 独自の形式を受け付けるよう、OpenSearch に明示的に指定できます。この設定は、データを送信する*前*にインデックスのマッピングで定義しておく必要があります。

```json
PUT /_index_template/my_logs_template
{
  "index_patterns": ["my-logs-*"],
  "template": {
    "mappings": {
      "properties": {
        "@timestamp": {
          "type": "date",
          "format": "strict_date_optional_time||epoch_millis||dd/MMM/yyyy:HH:mm:ss Z"
        }
      }
    }
  }
}
```

`||` は「OR」の意味です。この例では、受け付ける形式の一覧に独自形式の `dd/MMM/yyyy:HH:mm:ss Z` を追加しています。

## ほかにできること

日付のパースは多くの人が悩まされる問題ですが、`date` プロセッサーとマッピングの独自形式を使えばたいていのケースに対応できます。適切な形式文字列がわからない場合は、OpenSearch コミュニティに質問するか、Java の `DateTimeFormatter` のドキュメントを参照してください。直接サポートが必要な場合は、[OpenSearch Slack の #General チャンネル](https://opensearch.slack.com/archives/C051JEH8MNU) で問い合わせてください。
