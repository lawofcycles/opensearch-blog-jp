---
title: "[翻訳] Data Prepper 2.8.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "documentdb", "kafka"]
publication_name: "opensearch"
published: true
published_at: 2024-05-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-8-0/

## はじめに

Data Prepper 2.8.0 では、検索ユースケースでの使い勝手をさらに高めるために、Amazon DocumentDB の新しいソースを追加しました。このほかにも多くの改善が入っています。本記事では主な変更をいくつか紹介します。

## Amazon DocumentDB

[Amazon DocumentDB](https://aws.amazon.com/documentdb/) は、MongoDB 互換の高速でスケーラブルな高可用性ドキュメントデータベースです。開発者は通常、Amazon DocumentDB に対して特定のフィールドでクエリを実行し、クエリ性能を上げるために 1 つ以上のフィールドにインデックスを作成します。一方で、Amazon DocumentDB のデータを検索・分析したいというチームも多くあります。Data Prepper と OpenSearch を使えば、Amazon DocumentDB のデータを検索・分析できるようになりました。

Data Prepper の新しい `documentdb` ソースは、Amazon DocumentDB のコレクションからドキュメントを取り込み、OpenSearch にインデックスできるようにします。Amazon DocumentDB のコレクションにある既存データもインポートできます。この場合、Data Prepper はコレクションをスキャンしてドキュメントを OpenSearch にインデックスします。新しく追加されたデータについては、Data Prepper が Amazon DocumentDB のストリームを読み取り、OpenSearch クラスターのデータを Amazon DocumentDB のコレクションと同じ状態に保ちます。

この機能は変更データキャプチャ (CDC) をサポートしているので、OpenSearch のインデックスは Amazon DocumentDB の最新の状態に追従します。項目の追加、更新、削除のいずれにも対応します。データ移動の面倒な処理は Data Prepper が引き受けます。

また、この機能ではパイプライン変換 (pipeline transformation) という新しいパイプライン定義の方法を採用しています。Amazon DocumentDB のパイプラインは実際には複数のパイプラインで構成されています。しかしユーザーは 1 つのパイプラインを定義するだけでよく、Data Prepper がそれを複数のパイプラインに自動で変換します。メンテナーは今後、この仕組みを他のソースの改善にも広げていきたいと考えています。

## AWS Secrets Manager: 認証情報の自動更新

[AWS Secrets Manager](https://aws.amazon.com/secrets-manager/) のシークレットのローテーションに合わせて、Data Prepper は basic 認証の認証情報を自動で更新できるようになりました。この機能は Secrets Manager 拡張機能で設定し、以下のプラグインで利用できます。

- OpenSearch ソース/シンク
- Kafka ソース
- Amazon DocumentDB ソース

たとえば以下のパイプライン YAML ファイルでは、Data Prepper が定期的に (1 時間ごとに) ユーザー名とパスワードのシークレットの最新値を取得し、その認証情報で Kafka クライアントの接続を更新します。

```yaml
extension:
  aws:
    secrets:
      kafka-secret:
        secret_id: "kafka-credentials"
        region: "<<aws-region>>"
        sts_role_arn: "arn:aws:iam::1234567890:role/test-role"
        refresh_interval: "PT1H"
kafka-pipeline:
  source:
    kafka:
      encryption:
        type: "ssl"
      topics:
        - name: "topic_4"
          group_id: "demoGroup"
      bootstrap_servers:
        - "<<bootstrap-server>>:9092"
      authentication:
        sasl:
          plain:
            username: "${{aws_secrets:kafka-secret:username}}"
            password: "${{aws_secrets:kafka-secret:password}}"
  sink:
    ...
```

## Kafka バッファーでの大きなメッセージのサポート

[Apache Kafka](https://kafka.apache.org/) のメッセージには最大サイズがあり、このサイズを超えるメッセージを送ろうとするとエラーになります。デフォルトの最大メッセージサイズは 1 MB で、Data Prepper ではこの値を 4 MB まで変更できます。ただし、最大メッセージサイズをどう設定しても、外部のソースが現在の最大サイズより大きいメッセージを送ってくることはありえます。その場合、Data Prepper はそのメッセージを Kafka に送れません。これを防ぐため、Data Prepper は受信したメッセージを、Kafka に送る前に最大メッセージサイズよりわずかに小さいサイズのチャンクに分割します。各チャンクはそれ単体で完結したメッセージなので、すべてのチャンクが届くのを待たずにすぐ処理を始められます。現時点でこのメッセージ分割に対応しているのは、HTTP ソースが受信する JSON メッセージだけです。大きな OpenTelemetry のメトリクス、トレース、ログへの対応は今後のリリースで追加する予定です。

## その他の機能

- `s3` シンクは、イベントのデータを使ってキーのパスを決め、[Amazon Simple Storage Service (Amazon S3)](https://aws.amazon.com/s3/) のオブジェクトにイベントを書き込めるようになりました。これにより、キーのプレフィックスを日付などのメタデータで整理できます。また、[Apache Hadoop](https://hadoop.apache.org/) や [Amazon Athena](https://aws.amazon.com/athena/) などのツールで、データに対するアドホッククエリを効率よく実行できます。
- Amazon S3 から NDJSON データを読み込める `ndjson` コーデックを追加しました。このコーデックは入力の形式に寛容で、JSON オブジェクトの間に改行がなくても読み込めます。
- 新しい `write_json` プロセッサーは、イベントデータを JSON 文字列にシリアライズし、後続の処理に送れるようにします。
- `s3` シンクがバケット所有者の検証をサポートし、Amazon S3 とのやり取りをより安全に行えるようになりました。
- 新しい `typeof` 演算子で、フィールドの型を確認する条件を書けるようになりました。ルートや条件など、Data Prepper の式を使える場所であればどこでも使えます。

## 使ってみる

- Data Prepper をダウンロードするには、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページにアクセスしてください。
- Data Prepper の使い始め方については、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.9 などのリリースに向けて進行中の作業については、[Data Prepper roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下の方々に感謝します。

- [asuresh8](https://github.com/asuresh8) — Adi Suresh
- [chenqi0805](https://github.com/chenqi0805) — Qi Chen
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [dlvenable](https://github.com/dlvenable) — David Venable
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [juergen-walter](https://github.com/juergen-walter) — Jürgen Walter
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [oeyh](https://github.com/oeyh) — Hai Yan
- [srikanthjg](https://github.com/srikanthjg) — Srikanth Govindarajan
- [Utkarsh-Aga](https://github.com/Utkarsh-Aga) — Utkarsh Agarwal
