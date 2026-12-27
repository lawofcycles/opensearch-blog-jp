---
title: "[翻訳] Amazon Kiro CLI との連携: ログパターン分析とデータ分布分析"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "kiro", "mcp", "observability"]
publication_name: "opensearch"
published: true
published_at: 2025-11-20
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/amazon-kiro-cli-integration-log-pattern-and-data-distribution-analysis/

最近の分散システムは大量のログデータを出力するため、人手で分析するのは大変です。本記事では、Amazon Kiro CLI を OpenSearch の高度な分析ツールと連携させ、複雑なログ調査を自然言語のクエリで進める方法を紹介します。ここでは OpenSearch のエージェントツールである Log Pattern Analysis ツールと Data Distribution ツールの 2 つを Model Context Protocol (MCP) 経由で連携させます。この組み合わせにより、コマンドラインからの診断とシステムのトラブルシューティングを手早く進められることを示します。

題材には、OpenTelemetry Demo 上で決済の失敗を調査する、実運用に近いシナリオを使います。連携のセットアップ方法、必要なコンポーネントの設定、これらのツールを使ったパターンの自動認識と統計分析の進め方を順に説明します。本記事を読み終えると、会話形式のコマンドで分散システムのログから根本原因を素早く特定する方法がわかります。重大な問題の解決にかかる時間を大きく短縮できます。

## Log Pattern Analysis ツール

[Log Pattern Analysis ツール](https://docs.opensearch.org/latest/ml-commons-plugin/agents-tools/tools/log-pattern-analysis-tool/) は、複数の分析モードでログ分析を自動化する OpenSearch のエージェントツールです。ベースライン期間と問題発生期間の間でパターンの差分を分析したり、トレースとの相関を使ってログのシーケンスを分析したりします。ログデータからエラーパターンとキーワードを自動で抽出し、トラブルシューティングを早めるための知見を提供します。

## Data Distribution ツール

[Data Distribution ツール](https://docs.opensearch.org/latest/ml-commons-plugin/agents-tools/tools/data-distribution-tool/) は、データセット内のデータ分布のパターンを分析し、異なる期間の間で分布を比較する OpenSearch のエージェントツールです。単一データセットの分析と比較分析の両方に対応しており、フィールド値の分布に生じた大きな変化を見つけることで、異常、傾向、データ品質の問題の検出に役立ちます。

このツールは値の出現頻度、パーセンタイル、分布の指標などの統計サマリーを生成します。これにより、データの特性を把握し、潜在的なデータ品質の問題を見つけられます。

## Amazon Kiro CLI との連携

Amazon Kiro CLI は [MCP](https://opensearch.org/blog/introducing-mcp-in-opensearch/) を通じてこれらの OpenSearch の分析ツールと連携できます。OpenSearch MCP サーバーを設定すると、Log Pattern Analysis ツールと Data Distribution ツールの両方をコマンドラインから直接使えます。

この連携により、ログ分析やデータ分布の調査を自然言語のクエリで行えるようになり、複雑な診断作業を簡単な会話形式のコマンドで進められます。

### opensearch-mcp-server-py を使った実装

この連携は、OpenSearch 向けの Python 製 MCP サーバーを提供する [opensearch-mcp-server-py](https://github.com/opensearch-project/opensearch-mcp-server-py) プロジェクトをベースにしています。Log Pattern Analysis ツールと Data Distribution ツールを連携させるには、このプロジェクトを clone し、両ツール用の連携コードを独自に追加する必要があります。これにより、サーバーがこれらの高度な分析機能に対応するよう拡張されます。

### 連携の全体手順

Amazon Kiro CLI と OpenSearch MCP の連携は、以下の手順でセットアップします。

1. **MCP サーバーのリポジトリを clone します**。

    ```bash
    git clone https://github.com/opensearch-project/opensearch-mcp-server-py.git
    cd opensearch-mcp-server-py
    ```

2. **ツールの連携コードを追加します**。

    - MCP サーバーに Log Pattern Analysis ツールの連携を実装します。
    - MCP サーバーに Data Distribution ツールの連携を実装します。
    - 両ツールを MCP サーバーのツールレジストリに登録します。
    - 実装例の全体は、デモ [opensearch-mcp-server-py/integrate-skill-tool](https://github.com/PauiC/opensearch-mcp-server-py/tree/integrate-skill-tool) を参照してください。

3. **MCP サーバーを起動します**。

    ```bash
    OPENSEARCH_URL="<your-opensearch-cluster-endpoint>" \
    OPENSEARCH_USERNAME="<your-opensearch-username>" \
    OPENSEARCH_PASSWORD="<your-opensearch-password>" \
    python -m src.mcp_server_opensearch --transport stream --host 0.0.0.0 --port 9900
    ```

    このコマンドは MCP サーバーを localhost:9900 で起動します。この構成を使う場合は、設定ファイルの `url` フィールドに `"http://localhost:9900/mcp"` を指定します。

4. **Amazon Kiro CLI を設定します**。

    - Amazon Kiro CLI の設定ファイルを開きます。
    - 後述の「MCP の設定例」にある MCP サーバーの設定を追加します。

5. **自然言語でクエリを送信します**。

    - Amazon Kiro CLI を起動します。
    - 会話形式のコマンドで OpenSearch のデータに問い合わせます。

### MCP の設定例

Amazon Kiro CLI で OpenSearch MCP サーバーを使うには、以下の設定を追加します。

```json
{
  "mcpServers": {
    "opensearch-mcp-server": {
      "type": "http",
      "url": "<your-mcp-server-url>",
      "env": {
        "OPENSEARCH_URL": "<your-opensearch-cluster-endpoint>",
        "OPENSEARCH_USERNAME": "<your-opensearch-username>",
        "OPENSEARCH_PASSWORD": "<your-opensearch-password>"
      }
    }
  }
}
```

**設定に関する補足**:

- `url`: MCP サーバーの URL を指定します (例: `http://localhost:9900/mcp`)。
- `OPENSEARCH_URL`: OpenSearch クラスタのエンドポイントを指定します。
- `OPENSEARCH_PASSWORD`: OpenSearch のパスワードを指定します。
- `OPENSEARCH_USERNAME`: OpenSearch のユーザー名を指定します。

## 実例: OpenTelemetry Demo

連携したツールを実際にどう使うかを示すため、OpenTelemetry Demo をシナリオの題材にします。

OpenTelemetry は、アプリケーションからテレメトリデータ (メトリクス、ログ、トレース) を生成、収集、エクスポートするためのツール、API、SDK 群を提供するオブザーバビリティのフレームワークです。OpenTelemetry Demo は、カートサービス、チェックアウトサービス、決済サービス、レコメンドエンジンなど複数のマイクロサービスで構成された、現実に近い EC プラットフォームをシミュレートします。

この環境では、決済処理の失敗、カート放棄に関わるエラー、レコメンドサービスのタイムアウト、チェックアウト処理の中断といった問題がよく発生します。そのため、分散システム環境での根本原因分析を試すのに適しています。

### 決済の失敗を調査する

このシナリオでは、ユーザーからチェックアウト時に決済が失敗するという報告が上がっています。売上と顧客体験に直接影響する重大な問題です。

OpenTelemetry Demo では、決済サービスの障害や認証の問題など、さまざまな失敗の状況をシミュレートできます。この問題を解決するには、ログを分析して失敗のパターンを特定し、問題が特定の顧客セグメント、認証の問題、システムレベルの設定の問題のどれに関係しているかを判断する必要があります。

### Amazon Kiro CLI による調査の流れ

OpenSearch のツールと連携した Amazon Kiro CLI を使うと、この問題を自然言語のクエリで調査できます。以下に調査の流れを示します。

**最初のクエリ**:

```text
Users are reporting payment failures during checkout process and we need to investigate the root cause by analyzing logs from the ss4o_logs* index between 2025-08-21 3 PM and 4 PM to identify patterns in checkout service failures related to card charging issues.
```

:::message
訳注: このクエリは「チェックアウト時に決済が失敗するとユーザーから報告があった。ss4o_logs* インデックスの 2025-08-21 午後 3 時から 4 時までのログを分析し、カードの請求に関するチェックアウトサービスの失敗パターンを特定して根本原因を調査してほしい」という依頼です。
:::

**Amazon Kiro CLI の分析結果**:

```text
I'll help you investigate the payment failures by analyzing the logs from the ss4o_logs* index during the specified time period. Let me start by examining the available indices and then analyze the checkout service failures.
> 
> 🛠️  Using tool: ListIndexTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running ListIndexTool with the param:
>  ⋮  {
>  ⋮    "include_detail": false
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 2.304s
> 
> I can see there are ss4o_logs indices available. Let me check the specific index for August 21st, 2025 and examine its structure:
> 
> 🛠️  Using tool: IndexMappingTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running IndexMappingTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21"
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 1.25s
> 
> Perfect! I can see this is an OpenTelemetry logs index with rich payment-related attributes like cardType, amount, lastFourDigits, transactionId, etc. Now let me analyze the checkout service failures during the specified time period (August 21st, 3-4 PM). I'll use the LogPatternAnalysisTool to identify patterns in checkout failures:
> 
> 🛠️  Using tool: LogPatternAnalysisTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running LogPatternAnalysisTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21",
>  ⋮    "logFieldName": "body",
>  ⋮    "selectionTimeRangeStart": "2025-08-21T15:00:00Z",
>  ⋮    "selectionTimeRangeEnd": "2025-08-21T16:00:00Z",
>  ⋮    "timeField": "time"
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 0.591s
> 
> Excellent! The log pattern analysis reveals critical insights. Now let me get more detailed information about the checkout failures by searching for specific error patterns:
> 
> 🛠️  Using tool: SearchIndexTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running SearchIndexTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21",
>  ⋮    "query": {
>  ⋮      "query": {
>  ⋮        "bool": {
>  ⋮          "must": [
>  ⋮            {
>  ⋮              "range": {
>  ⋮                "time": {
>  ⋮                  "gte": "2025-08-21T15:00:00Z",
>  ⋮                  "lte": "2025-08-21T16:00:00Z"
>  ⋮                }
>  ⋮              }
>  ⋮            },
>  ⋮            {
>  ⋮              "bool": {
>  ⋮                "should": [
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "could not charge the card"
>  ⋮                    }
>  ⋮                  },
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "Payment request failed"
>  ⋮                    }
>  ⋮                  },
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "Invalid token"
>  ⋮                    }
>  ⋮                  }
>  ⋮                ]
>  ⋮              }
>  ⋮            }
>  ⋮          ]
>  ⋮        }
>  ⋮      },
>  ⋮      "aggs": {
>  ⋮        "service_breakdown": {
>  ⋮          "terms": {
>  ⋮            "field": "serviceName",
>  ⋮            "size": 10
>  ⋮          }
>  ⋮        },
>  ⋮        "card_type_failures": {
>  ⋮          "terms": {
>  ⋮            "field": "log.attributes.cardType",
>  ⋮            "size": 10
>  ⋮          }
>  ⋮        },
>  ⋮        "error_timeline": {
>  ⋮          "date_histogram": {
>  ⋮            "field": "time",
>  ⋮            "fixed_interval": "5m"
>  ⋮          }
>  ⋮        }
>  ⋮      },
>  ⋮      "size": 5
>  ⋮    }
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 1.24s
> 
> Now let me search for more specific payment-related information to understand the card charging issues:
> 
> 🛠️  Using tool: SearchIndexTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running SearchIndexTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21",
>  ⋮    "query": {
>  ⋮      "size": 10,
>  ⋮      "aggs": {
>  ⋮        "payment_errors": {
>  ⋮          "terms": {
>  ⋮            "field": "body.keyword",
>  ⋮            "size": 5
>  ⋮          }
>  ⋮        },
>  ⋮        "transaction_failures": {
>  ⋮          "terms": {
>  ⋮            "field": "log.attributes.transactionId",
>  ⋮            "size": 10
>  ⋮          }
>  ⋮        },
>  ⋮        "loyalty_levels": {
>  ⋮          "terms": {
>  ⋮            "field": "log.attributes.app@loyalty@level",
>  ⋮            "size": 5
>  ⋮          }
>  ⋮        }
>  ⋮      },
>  ⋮      "query": {
>  ⋮        "bool": {
>  ⋮          "must": [
>  ⋮            {
>  ⋮              "range": {
>  ⋮                "time": {
>  ⋮                  "lte": "2025-08-21T16:00:00Z",
>  ⋮                  "gte": "2025-08-21T15:00:00Z"
>  ⋮                }
>  ⋮              }
>  ⋮            },
>  ⋮            {
>  ⋮              "term": {
>  ⋮                "serviceName": "checkout"
>  ⋮              }
>  ⋮            },
>  ⋮            {
>  ⋮              "match": {
>  ⋮                "body": "Invalid token"
>  ⋮              }
>  ⋮            }
>  ⋮          ]
>  ⋮        }
>  ⋮      }
>  ⋮    }
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 1.24s
> 
> Let me also check for any successful transactions during this period to understand the scope of the issue:
> 
> 🛠️  Using tool: CountTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running CountTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21",
>  ⋮    "body": {
>  ⋮      "query": {
>  ⋮        "bool": {
>  ⋮          "must": [
>  ⋮            {
>  ⋮              "range": {
>  ⋮                "time": {
>  ⋮                  "gte": "2025-08-21T15:00:00Z",
>  ⋮                  "lte": "2025-08-21T16:00:00Z"
>  ⋮                }
>  ⋮              }
>  ⋮            },
>  ⋮            {
>  ⋮              "term": {
>  ⋮                "serviceName": "checkout"
>  ⋮              }
>  ⋮            },
>  ⋮            {
>  ⋮              "bool": {
>  ⋮                "should": [
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "success"
>  ⋮                    }
>  ⋮                  },
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "completed"
>  ⋮                    }
>  ⋮                  },
>  ⋮                  {
>  ⋮                    "match": {
>  ⋮                      "body": "charged successfully"
>  ⋮                    }
>  ⋮                  }
>  ⋮                ]
>  ⋮              }
>  ⋮            }
>  ⋮          ]
>  ⋮        }
>  ⋮      }
>  ⋮    }
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 0.988s
> 
> Now let me analyze the data distribution to get a comprehensive view of the failures:
> 
> 🛠️  Using tool: DataDistributionTool from mcp server opensearch-mcp-server
>  ⋮ 
>  ● Running DataDistributionTool with the param:
>  ⋮  {
>  ⋮    "index": "ss4o_logs-otel-2025.08.21",
>  ⋮    "selectionTimeRangeStart": "2025-08-21T15:00:00Z",
>  ⋮    "selectionTimeRangeEnd": "2025-08-21T16:00:00Z",
>  ⋮    "timeField": "time"
>  ⋮  }
> 
>  ⋮ 
>  ● Completed in 0.584s
> 
> Based on my comprehensive analysis of the checkout service logs from August 21st, 2025 between 3-4 PM, here are the key findings regarding payment failures:
> 
> ## Root Cause Analysis Summary
> 
> ### Primary Issue: Invalid Payment Token Errors
> • **792 total payment-related failures** during the 1-hour period
> • **189 specific "Invalid token" errors** from the checkout service
> • **63 instances** of the exact pattern: "Payment request failed. Invalid token. app.loyalty.level=gold"
> 
> ### Key Patterns Identified
> 
> 1. Payment Token Validation Failure
>    • Primary error: "could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token"
>    • All failures consistently show app.loyalty.level=gold, suggesting the issue specifically affects gold-tier loyalty customers
> 
> 2. Error Distribution Timeline
>    • Peak failure periods: 15:20-15:25 (82 failures) and 15:45-15:50 (79 failures)
>    • Consistent failure rate throughout the hour (50-80 failures per 5-minute interval)
>    • **533 successful transactions** occurred during the same period, indicating partial system functionality
> 
> 3. Service Impact Breakdown
>    • **Checkout service**: 471 failures (primary affected service)
>    • **Kafka service**: 188 failures (likely downstream effects)
>    • **Ad service**: 133 failures (secondary impact)
> 
> ### Secondary Issues
> • **19 product catalog failures**: "failed to get product #OLJCESPC7Z" indicating inventory system problems
> • Multiple trace IDs affected, suggesting widespread rather than isolated incidents
> 
> ### Recommendations
> 
> 1. Immediate Actions
>    • Investigate payment token generation/validation service for gold loyalty customers
>    • Check payment gateway integration for token handling issues
>    • Verify loyalty program integration with payment processing
> 
> 2. System Investigation
>    • Review payment service logs for token generation failures
>    • Check authentication/authorization services for gold-tier customers
>    • Examine any recent changes to loyalty program or payment processing logic
> 
> 3. Monitoring Enhancement
>    • Implement specific alerts for payment token validation failures
>    • Add loyalty-level segmentation to payment monitoring
>    • Set up proactive monitoring for checkout service error rates
> 
> The data clearly shows a systematic issue with payment token validation specifically affecting gold loyalty customers, requiring immediate attention to the payment processing pipeline.
```

### ツールの生の出力

以下に、調査で使った各ツールの JSON レスポンスの詳細を示します。分析の根拠になった具体的なパターン、統計、知見がわかります。

#### Log Pattern Analysis ツールの出力

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "result": {
            "logInsights": [
              {
                "pattern": "*** METRIC EVENT: Recording checkout.result=<*> status=failure error=could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold ***",
                "count": 63.0,
                "sampleLogs": [
                  "*** METRIC EVENT: Recording checkout.result=0, status=failure, error=could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold ***",
                  "*** METRIC EVENT: Recording checkout.result=0, status=failure, error=could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold ***"
                ]
              },
              {
                "pattern": "could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold",
                "count": 63.0,
                "sampleLogs": [
                  "could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold",
                  "could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold"
                ]
              },
              {
                "pattern": "failed to charge card: could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold",
                "count": 63.0,
                "sampleLogs": [
                  "failed to charge card: could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold",
                  "failed to charge card: could not charge the card: rpc error: code = Unknown desc = Payment request failed. Invalid token. app.loyalty.level=gold"
                ]
              },
              {
                "pattern": "*** METRIC EVENT: Recording checkout.result=<*> status=failure error=failed to prepare order: failed to get product #\"<*>Z\" ***",
                "count": 19.0,
                "sampleLogs": [
                  "*** METRIC EVENT: Recording checkout.result=0, status=failure, error=failed to prepare order: failed to get product #\"OLJCESPC7Z\" ***",
                  "*** METRIC EVENT: Recording checkout.result=0, status=failure, error=failed to prepare order: failed to get product #\"OLJCESPC7Z\" ***"
                ]
              },
              {
                "pattern": "failed to get product #\"<*>Z\"",
                "count": 19.0,
                "sampleLogs": [
                  "failed to get product #\"OLJCESPC7Z\"",
                  "failed to get product #\"OLJCESPC7Z\""
                ]
              }
            ]
          }
        }
      ]
    }
  ]
}
```

#### Data Distribution ツールの出力

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "result": {
            "singleAnalysis": [
              {
                "field": "droppedAttributesCount",
                "divergence": 1.0,
                "topChanges": [
                  {
                    "value": "0",
                    "selectionPercentage": 1.0
                  }
                ]
              },
              {
                "field": "severityNumber",
                "divergence": 0.689,
                "topChanges": [
                  {
                    "value": "9",
                    "selectionPercentage": 0.69
                  },
                  {
                    "value": "0",
                    "selectionPercentage": 0.31
                  }
                ]
              },
              {
                "field": "severityText",
                "divergence": 0.609,
                "topChanges": [
                  {
                    "value": "INFO",
                    "selectionPercentage": 0.61
                  },
                  {
                    "value": "",
                    "selectionPercentage": 0.18
                  },
                  {
                    "value": "info",
                    "selectionPercentage": 0.12
                  },
                  {
                    "value": "Information",
                    "selectionPercentage": 0.08
                  },
                  {
                    "value": "error",
                    "selectionPercentage": 0.01
                  }
                ]
              },
              {
                "field": "flags",
                "divergence": 0.594,
                "topChanges": [
                  {
                    "value": "0",
                    "selectionPercentage": 0.59
                  },
                  {
                    "value": "1",
                    "selectionPercentage": 0.41
                  }
                ]
              },
              {
                "field": "schemaUrl",
                "divergence": 0.573,
                "topChanges": [
                  {
                    "value": "",
                    "selectionPercentage": 0.57
                  },
                  {
                    "value": "https://opentelemetry.io/schemas/1.24.0",
                    "selectionPercentage": 0.25
                  },
                  {
                    "value": "https://opentelemetry.io/schemas/1.34.0",
                    "selectionPercentage": 0.18
                  }
                ]
              },
              {
                "field": "serviceName",
                "divergence": 0.223,
                "topChanges": [
                  {
                    "value": "kafka",
                    "selectionPercentage": 0.22
                  },
                  {
                    "value": "product-catalog",
                    "selectionPercentage": 0.18
                  },
                  {
                    "value": "frontend-proxy",
                    "selectionPercentage": 0.15
                  },
                  {
                    "value": "checkout",
                    "selectionPercentage": 0.13
                  },
                  {
                    "value": "load-generator",
                    "selectionPercentage": 0.11
                  },
                  {
                    "value": "cart",
                    "selectionPercentage": 0.08
                  },
                  {
                    "value": "shipping",
                    "selectionPercentage": 0.04
                  },
                  {
                    "value": "ad",
                    "selectionPercentage": 0.03
                  },
                  {
                    "value": "currency",
                    "selectionPercentage": 0.02
                  },
                  {
                    "value": "recommendation",
                    "selectionPercentage": 0.01
                  }
                ]
              }
            ]
          }
        }
      ]
    }
  ]
}
```

#### Log Pattern Analysis ツールの貢献

Log Pattern Analysis ツールは、以下の点で決済失敗の根本原因の特定に貢献しました。

**主な貢献: エラーパターンの自動認識**

Log Pattern Analysis ツールは、今回の決済失敗の調査でパターンの特定という重要な役割を担いました。

- **主要な失敗パターンの特定** (63 件):
  - 決済トークンの検証失敗に関連する 3 つのパターンを自動で特定しました。
  - 3 つのパターンはすべて、同じ根本原因 `Payment request failed. Invalid token` を指していました。
  - 失敗が `app.loyalty.level=gold` に関連していることを具体的に特定しました。
- **副次的な失敗パターンの特定** (19 件):
  - 商品カタログに関連する 2 つの失敗パターンを特定しました。
  - パターン: `failed to get product #"<*>Z"`
  - 具体的な商品 ID の例として `OLJCESPC7Z` を示しました。
- **パターンの分類と定量化**:
  - 関連するエラーメッセージを、論理的な失敗カテゴリに自動でグループ化しました。
  - 正確な出現件数の統計を示しました。
  - 検証用に、パターンごとに実際のログのサンプルを示しました。

**得られた効果**: このツールのおかげで、人手でパターンを見つける作業が不要になりました。決済トークンの検証失敗が商品カタログの問題の 3.3 倍の頻度で発生していることが自動でわかり、主要な失敗と副次的な失敗の優先順位がはっきりしました。

#### Data Distribution ツールの貢献

Data Distribution ツールは、以下の点で決済失敗の根本原因の特定に貢献しました。

**主な貢献: 統計分析と背景情報の提供**

Data Distribution ツールは、調査に必要な統計的な背景情報とフィールドの分布分析を提供しました。

- **サービスの分布分析** (divergence: 0.223):
  - `kafka`: 22% (ログ量が最も多いサービス)
  - `product-catalog`: 18% (副次的な失敗の発生源)
  - `frontend-proxy`: 15% (ユーザーに見えるエラー)
  - `checkout`: 13% (主要な失敗箇所)
  - `load-generator`: 11%
  - その他のサービス: 21%
- **重大度レベルの分析** (divergence: 0.609):
  - `INFO` レベル: 合計 81% (重大度は同じで、サービスごとに表記が異なる)
    - `INFO`: 61% (Java ベースのサービス)
    - `info`: 12% (Python ベースのサービス)
    - `Information`: 8% (.NET ベースのサービス)
  - `error` レベル: 1% (失敗が集中している)
  - 空の値: 18%
- **フィールドの異常検出**:
  - `droppedAttributesCount`: divergence = 1.0 (完全な異常)
  - `severityNumber`: divergence = 0.689 (異常度が高い)
  - `flags`: divergence = 0.594 (中程度の異常)
  - `schemaUrl`: divergence = 0.573 (中程度の異常)

**得られた効果**: このツールにより、チェックアウトサービスのログは全体の 13% にすぎないにもかかわらず、重大な失敗が最も集中していることがわかりました。重大度の分布からは error レベルのログがまれ (1%) であることがわかり、63 件の決済失敗が統計的に有意であることが裏付けられました。この定量的な背景情報があったことで、`kafka` のようにログ量は多いものの重要度の低いサービスよりも、チェックアウトサービスの調査を優先できました。

#### 2 つのツールを組み合わせる

2 つのツールを組み合わせることで、互いの結果を補い合い、調査の効果が高まりました。

- **定性分析と定量分析**: Log Pattern Analysis ツールが具体的なエラーパターンを示し、Data Distribution ツールがそれを統計的に裏付けました。
- **優先順位の判断材料**: 組み合わせた分析から、チェックアウトサービスはログ量が少ないにもかかわらず、失敗の影響が不釣り合いに大きいことがわかりました。
- **根本原因の確認**: 両ツールとも、主要な問題が決済トークンの検証で、副次的な問題が商品カタログであることを確認しました。
- **対応につながる知見**: 両ツールの結果を合わせることで、具体的なエラーメッセージと統計的な有意性がそろい、明確な改善策の提案につながりました。

この調査では、Amazon Kiro CLI が複数の OpenSearch のツールを組み合わせて使っています。データの把握には `ListIndexTool` と `IndexMappingTool`、対象を絞ったクエリには `SearchIndexTool`、フィールドのパターンの統計分析には `DataDistributionTool`、定量評価には `CountTool`、パターンの自動抽出には `LogPatternAnalysisTool` を使いました。

Log Pattern Analysis ツールは、正確な出現件数 (決済失敗 63 件、商品カタログの問題 19 件) とともにエラーパターンを特定しました。Data Distribution ツールは統計的な背景情報を示し、ログ量が少ないチェックアウトサービスの失敗が重要であることを裏付けました。2 つを組み合わせた根本原因分析により、gold ランクの顧客に影響する無効な決済トークンが主要な問題だと特定できました。分析結果には、トークンの検証、サービスの依存関係、監視の改善についての具体的な推奨事項も含まれています。

## まとめ

Amazon Kiro CLI を OpenSearch の Log Pattern Analysis ツールおよび Data Distribution ツールと連携させると、複雑なログ調査を会話形式の分析で進められます。MCP を通じてこれらのツールを自然言語のクエリから使えるようになり、診断の手間が大きく減ります。

**今回示したメリット**:

- **会話形式のインターフェース**: 複雑なログ分析を自然言語のクエリで行えます。
- **パターンの自動認識**: ログの解析やパターンの特定を人手で行う必要がありません。
- **統計による裏付け**: 定量分析で定性的な発見を裏付けられます。
- **包括的な調査**: 1 回の会話の中で複数のツールを組み合わせて使えます。
- **対応につながる結果**: 根本原因を明確に特定し、具体的な推奨事項を示します。

これらのツールを組み合わせることで、簡単な会話形式のコマンドだけで包括的な根本原因分析ができました。従来は複数のクエリを手作業で実行し、ドメインの専門知識も必要だった作業を、自動化された調査プロセスに置き換えられます。この連携により、高度なログ分析をより多くの人が使えるようになり、分散システムのトラブルシューティングで問題の解決にかかる時間を大きく短縮できます。
