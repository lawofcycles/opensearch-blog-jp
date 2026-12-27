---
title: "[翻訳] OpenSearch へのデータ取り込みに使うエージェントのアンケート結果"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "beats", "logstash", "fluentbit", "survey"]
publication_name: "opensearch"
published: true
published_at: 2022-08-23
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/agent-ingestion-usage-in-opensearch-survey-results/

まず、アンケートに回答してくださった皆さんに心から感謝します。データ取り込みパイプラインでエージェントをどのように使っているかがわかると、コミュニティにとって価値の大きいユースケースから優先して取り組めます。

2022 年 7 月に実施したアンケートには、合計 67 名から回答がありました。結果は以下のとおりです。

- 回答者の約 54% が、クライアント側の取り込みパイプラインで現在も [Beats](https://www.elastic.co/beats/) を使っていると答えました (2021 年 6 月の約 66% から減少しています)。
  - Beats を現在も使っている回答者の内訳は以下のとおりです。
    - 約 52% は Beats から移行する予定がありません。
    - 約 23% は今後 12 か月以内に移行する予定です。
    - 約 25% は、移行に必要な機能やソリューションが揃うのを待っています。
- 回答者の約 46% は、クライアント側の取り込みパイプラインで Beats を使っていません。
  - 21% が [Fluent Bit](https://fluentbit.io/) を使っています。
  - 14% が [Fluentd](https://www.fluentd.org/) を使っています。
  - [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) を使っている回答者はいませんでした (0%)。
  - 約 64% は「その他」を選びました。内容は自作のソリューション、[Logstash](https://www.elastic.co/guide/en/logstash/current/introduction.html)、その他のソリューションでした。

アンケートでは、各自の環境でよく使われているエージェントとモジュールについても質問しました。以下は、クライアント側の取り込み環境で Beats のエージェントを使っている回答者の結果です。

| エージェント/モジュール | 利用者数 |
|---|---|
| [Filebeat の Logstash モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-logstash.html) | 19 |
| [Metricbeat の system モジュール](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-module-system.html) | 16 |
| [Filebeat の Apache モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-apache.html) | 16 |
| [Winlogbeat の security モジュール](https://www.elastic.co/guide/en/beats/winlogbeat/current/winlogbeat-module-security.html) | 15 |
| [Auditbeat の auditd モジュール](https://www.elastic.co/guide/en/beats/auditbeat/master/auditbeat-module-auditd.html) | 11 |
| [Filebeat の *SQL モジュール (SQL 系のログすべて)](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-modules-overview.html) | 10 |
| [Filebeat の Netflow モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-netflow.html) | 10 |
| [Filebeat の Nginx モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-nginx.html) | 10 |
| [Auditbeat の file integrity モジュール](https://www.elastic.co/guide/en/beats/auditbeat/master/auditbeat-module-file_integrity.html) | 8 |
| [Auditbeat の system モジュール](https://www.elastic.co/guide/en/beats/auditbeat/master/auditbeat-module-system.html) | 8 |
| [Metricbeat の http モジュール](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-module-http.html) | 6 |
| [Metricbeat の Kafka モジュール](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-module-kafka.html) | 6 |
| [Metricbeat の *SQL モジュール (SQL 系のログすべて)](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-modules.html) | 6 |
| [Filebeat の Cisco モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-cisco.html) | 6 |
| [Filebeat の Kafka モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-kafka.html) | 6 |
| [Heartbeat](https://www.elastic.co/guide/en/beats/heartbeat/current/heartbeat-overview.html) | 6 |
| [Metricbeat の Nginx モジュール](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-module-nginx.html) | 5 |
| [Filebeat の IIS モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-iis.html) | 5 |
| [Packetbeat](https://www.elastic.co/guide/en/beats/packetbeat/current/packetbeat-overview.html) | 4 |
| [Metricbeat の IIS モジュール](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-module-iis.html) | 3 |
| [Functionbeat](https://www.elastic.co/guide/en/beats/functionbeat/current/functionbeat-overview.html) | 3 |
| [Journalbeat](https://www.elastic.co/guide/en/beats/journalbeat/current/journalbeat-overview.html) | 2 |
| [Filebeat の HAProxy モジュール](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-haproxy.html) | 1 |
| [Fortinet](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-fortinet.html) | 1 |
| [Checkpoint](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-module-checkpoint.html) | 1 |

## アンケートからわかったこと

今回の回答によって、Beats の利用状況がどう推移しているかをコミュニティとして把握できるようになりました。Beats を使っているコミュニティメンバーは昨年は 66% でしたが、今年は 54% に減りました。コミュニティで予定されている移行が想定どおりに進めば、2023 年には Beats の利用率は 42% まで下がる見込みです。Beats を現在も使っている回答者の間でよく使われているエージェントは、[Filebeat](https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-overview.html)、[Metricbeat](https://www.elastic.co/guide/en/beats/metricbeat/current/metricbeat-overview.html)、[Winlogbeat](https://www.elastic.co/guide/en/beats/winlogbeat/current/_winlogbeat_overview.html)、[Auditbeat](https://www.elastic.co/guide/en/beats/auditbeat/current/auditbeat-overview.html) です。

コミュニティの約 28% は、Beats から Logstash を経由し、[OpenSearch Output プラグイン](https://github.com/opensearch-project/logstash-output-opensearch)で OpenSearch にデータを送る構成をやめる予定がありません。この構成を使い続ける場合、Logstash 8.0 では Elastic Common Schema (ECS) の互換モードがデフォルトで有効になっている点に注意してください。ECS 互換性に関するエラーが発生した場合は、[パイプラインで ECS を無効化](https://www.elastic.co/guide/en/logstash/current/ecs-ls.html)してください。
