---
title: "[翻訳] すべてのテレメトリを 1 つの画面で扱う OpenSearch Observability Stack"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "opentelemetry", "apm", "oss"]
publication_name: "opensearch"
published: true
published_at: 2026-07-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/single-pane-of-glass-for-all-your-telemetry-the-opensearch-observability-stack/

:::message
**TL;DR:** OpenSearch Observability Stack をデプロイすると、メトリクス、トレース、ログを 1 つのストアにまとめて保存し、相互に関連付けて扱える OpenTelemetry ネイティブのプラットフォームが手に入ります。本記事では、意図的に障害を起こしたマイクロサービスを題材に、根本原因分析を最初から最後まで実施します。Services ページでエラーの急増を見つけ、トレースのウォーターフォールをたどり、障害の内容が書かれたログ行にたどり着くまで、UI から一度も離れずに調査を進めます。
:::

インシデントの始まりはいつも同じです。何かがおかしいのに、シグナルがあちこちに散らばっています。エラー率はあるツールに、遅いトレースは (そもそも取得できていればですが) 別のチームが管理する場所にあり、原因を説明するログ行はさらに別の場所にあります。タブを行き来してタイムスタンプを突き合わせている間も、インシデントは続いています。

[OpenSearch Observability Stack](https://github.com/opensearch-project/observability-stack) は、この分断をなくすために作られました。AI エージェントを含むすべてのサービスのメトリクス、トレース、ログを 1 か所に保存し、相互に関連付けたまま扱える OpenTelemetry ネイティブのプラットフォームです。シリーズ第 1 回となる本記事では、スタック全体をデプロイし、1 つのサービスを意図的に失敗させた実際のマイクロサービスアプリケーションを動かします。そして、**Services** ページで見つけたエラーの急増から、根本原因が書かれたログ行まで、UI を離れずに障害を追跡します。

## スタックのセットアップ

スタックは手元のマシンで動きます。次のコマンド 1 つで、すべてのコンポーネントを取得して起動できます。

```bash
curl -fsSL https://raw.githubusercontent.com/opensearch-project/observability-stack/main/install.sh | bash
```

インストーラーは前提条件を確認し、スタックを構成したうえで、設定済みの 5 つのオープンソースコンポーネントを起動します。

- **OpenTelemetry Collector** は OpenTelemetry Protocol (OTLP) のトレース、ログ、メトリクスを受け取り、後段に転送します。
- **Data Prepper** はトレースのスパンを処理し、**サービスマップ**を構築して、Rate、Errors、Duration (RED) メトリクスを算出します。
- **OpenSearch** はトレースとログをインデックス化して保存します。
- **Prometheus** は時系列メトリクスを保存します。メトリクスは PromQL でクエリできます。
- **OpenSearch Dashboards** は Application Performance Monitoring (APM) の各ビュー (サービス、サービスマップ、トレース、ログ) を提供する UI です。

インストーラーの実行が終わったら、[http://localhost:5601](http://localhost:5601/) で OpenSearch Dashboards を開きます。認証情報はインストール先のルートにある `.env` ファイルに保存されています。これは開発用の構成なので、外部からのトラフィックを受け付ける前にセキュリティを設定してください。詳しくは [本番運用に向けた注意事項](https://github.com/opensearch-project/observability-stack#production-readiness) を参照してください。

調査対象として現実的なインシデントを用意するために、[**OpenTelemetry Demo**](https://opentelemetry.io/docs/demo/) を有効にします。これはコミュニティが提供する「Astronomy Shop」で、10 個以上のマイクロサービスと負荷生成ツールが組み込まれています。最も簡単に有効にする方法は、インストーラーが OpenTelemetry Demo を追加するか尋ねたときに `Y` と答えることです。

```
Include OpenTelemetry Demo? (requires ~2GB additional memory) (Y/n): Y
```

スタックをすでにインストール済みの場合は、インストール先のルートにある `.env` の 1 行でデモの有効・無効を切り替えられます。

```
INCLUDE_COMPOSE_OTEL_DEMO=docker-compose.otel-demo.yml
```

この行を追加したら、`docker compose down && docker compose up -d` を実行してスタックを再起動します。

デモには、現実的な障害を注入する [**feature flag**](https://opentelemetry.io/docs/demo/feature-flags/) が用意されています。現実に近いインシデントを再現するために **`adFailure`** を有効にします。このフラグを有効にすると、**ad** サービスが gRPC の `UNAVAILABLE` を返すようになります。サイト信頼性エンジニア (SRE) が障害中のサービスについてアラートを受け取り、手元のテレメトリだけを使って根本原因を調査する状況を想定しています。

## 症状から根本原因へ

調査は標準的な根本原因分析 (RCA) の手順で進めます。まずメトリクスで「*何か* がおかしい」ことと、おおよそ「*どこ* がおかしいか」を把握します。次にトレースで失敗したリクエストに絞り込み、最後にログで裏付けを取ります。各ステップは 1 画面で完結し、次のステップの画面へ直接移動できます。

### ステップ 1: Services ページでエラーの急増を見つける

**APM** の下にある **Services** ページを開きます。このページはサービスカタログで、テレメトリを送信しているすべてのサービスが、レイテンシー、スループット、失敗率とともに一覧表示されます。これらの値は Data Prepper が RED メトリクスとして算出したものです。以下の画像のように、まず **Top services by fault rate** パネルを確認します。詳しくは [Services のドキュメント](https://observability.opensearch.org/docs/apm/services/) を参照してください。

![OpenSearch Dashboards の Services ページ。Top services by fault rate パネルには fault rate 8.98% の ad サービスと、fault 9% の ad から frontend への依存パスが表示されている。Service Catalog の ad の行には上昇傾向の失敗率スパークラインが表示されている。](/images/single-pane-of-glass-for-all-your-telemetry-the/972a5114f0d6.png)

fault rate のパネルでは **ad** が上位にあり、**ad → frontend** の依存パスで失敗が発生しています。**Service Catalog** の **ad** の行にある失敗率のスパークラインも右肩上がりです。メトリクスから、障害が起きているサービスを特定できました。

### ステップ 2: トポロジー上で障害を確認し、RED メトリクスを読む

このサービスがシステム全体の中でどうつながっているかを確認するために、**ad** の行にある **View service map** を選択します。以下の画像のように、**ad** を中心にした **Application Map** が開きます。このトポロジーは Data Prepper がトレースデータから自動生成するので、設定は不要です。詳しくは [サービスマップのドキュメント](https://observability.opensearch.org/docs/apm/service-map/) を参照してください。

![ad サービスを中心にした Application Map。ad ノードのヘルスインジケーターには、2.6K リクエスト中 9.1% の fault を示す赤い fault セグメントがあり、frontend とエッジでつながっている。右側の View insights フライアウトには RED メトリクスが表示されている。Total Faults は 235 で、Requests、Latency、エラーの急増がはっきり見える Faults (5xx) のチャートが並んでいる。](/images/single-pane-of-glass-for-all-your-telemetry-the/9550fa1e0ddf.png)

**ad** ノードはもう緑ではありません。ヘルスインジケーターには赤い **fault セグメント** が表示されています。**frontend → ad** のエッジを見ると影響範囲が具体的にわかります。ストアフロントが、障害中のサービスに依存しているからです。**ad** ノードを選択して **View insights** を選ぶと、フライアウトに **ad** の RED メトリクスが表示されます。数千件のリクエストのうち数百件が fault になっており、**Faults (5xx)** のチャートは障害が始まった時点からちょうど跳ね上がっています。これで、障害の発生箇所を 1 つのサービスと、その下流の依存関係にまで絞り込めました。

### ステップ 3: サービスのフライアウトで失敗したスパンを調べる

サービスが *なぜ* 失敗しているのかを知るために、トレースを調べます。同じフライアウトの **Correlated spans** タブを開くと、以下の画像のように、マップを離れずに **ad** ノードの直近のスパンを確認できます。

![ad サービスのフライアウトの Correlated spans タブ。直近の oteldemo.AdService/GetAds スパンが一覧表示され、いくつかの SERVER スパンに赤い ERROR ステータスが付いている。Explore Traces ボタンも表示されている。](/images/single-pane-of-glass-for-all-your-telemetry-the/eabdf927abdd.png)

関連スパンを見ると、リクエスト単位でも障害が確認できます。`oteldemo.AdService/GetAds` の **SERVER** スパンが **ERROR** ステータスを返しています。ここで「メトリクス上 ad が不調である」という事実が、「失敗したのはこのリクエストである」という具体的な情報につながります。

### ステップ 4: トレース分析で失敗したスパンを探す

さらに調べるために、**Application Performance** の下にある **Traces** ([**Explore Traces**](https://observability.opensearch.org/docs/investigate/discover-traces/) ページ) を開きます。このページにはスパンのテーブルがあり、その上部に RED メトリクスとして **Request count** のヒストグラム、はっきりと急増している **Error count** のヒストグラム、**Avg latency** が並びます。1 行の Piped Processing Language (PPL) クエリ `source = otel-v1-apm-span* | where resource.attributes.service.name = 'ad' and status.code = 2` で障害中のサービスに絞り込むと、以下の画像のように、エラーを返した `oteldemo.AdService/GetAds` のスパンだけが残ります。

![ad サービスのエラースパンに絞り込んだ Explore Traces のスパンテーブル。上部に Request count と Error count のヒストグラムがあり、Error count のバーが急増している。下のテーブルには oteldemo.AdService/GetAds スパンが並び、いずれも Status code が 2、Service が ad である。](/images/single-pane-of-glass-for-all-your-telemetry-the/390ea01b6c23.png)

どの行も、**ad** サービスで失敗した `GetAds` の呼び出しです。

### ステップ 5: トレースのウォーターフォールとスパンのエラーを読む

いずれかのエラースパンの **SpanID** を選択すると、トレースの詳細ビューが開きます。以下の画像のように、左側にはリクエスト内のすべての処理を並べたガントチャート形式の **Timeline** が、右側には選択したスパンの **Span details** パネルが表示されます。

![Explore Traces のトレース詳細ビュー。Timeline のウォーターフォールには frontend の GET、GET /api/data、grpc.oteldemo.AdService/GetAds、ad サービス自身の oteldemo.AdService/GetAds スパンが順に並び、いずれにもエラーアイコンが付いている。右側の Span details パネルには ad の GetAds スパンが表示され、Span status は Error、Errors タブには 2 のバッジが付いている。](/images/single-pane-of-glass-for-all-your-telemetry-the/e4a5c14d64c7.png)

ウォーターフォールには、影響を受けた呼び出しの連鎖全体が 1 画面に表示されます。**frontend** の `GET` → `GET /api/data` → `grpc.oteldemo.AdService/GetAds` → **ad** サービス自身の `oteldemo.AdService/GetAds` スパンという経路で、経路上のすべてのスパンにエラーマーカーが付いています。障害はツリーの最下部にある **ad** で発生し、顧客が直接利用するリクエストまで伝わっています。スパンが記録した内容を読むために、以下の画像のように **Span details** パネルの **Errors** タブを開きます。

![失敗した ad の GetAds スパンの Span details の Errors タブ。スパンのエラーステータス、statusCode 2、例外メッセージが UNAVAILABLE の Error イベントと、その記録時刻が表示されている。](/images/single-pane-of-glass-for-all-your-telemetry-the/80fcf2d0061a.png)

このエラーはダッシュボードの平均値から推測したものではなく、リクエストそのものに記録されています。呼び出しが失敗した瞬間に、メッセージ **`UNAVAILABLE`** と `statusCode: 2` を持つ例外が記録されました。これで、どのサービスが失敗しているか、どの処理が影響を受けているか、どのエラーが返されたかがわかりました。

### ステップ 6: サービスのログで裏付けを取る

サービス自身のログでエラーを確認するために、**Span details** パネルの **Logs** タブを開きます。このタブには **Related logs for span** として、このスパンにスパン ID で関連付けられた **ad** サービス自身のログ行が表示されます。一番上の行はすでに **WARN** です。ログ行全体を読み、検索範囲を広げるために **View in Discover Logs** を選択します。

[**Explore Logs**](https://observability.opensearch.org/docs/investigate/discover-logs/) ページが開き、同じトレース ID とスパン ID であらかじめ絞り込まれています。そのため、追加のクエリを書かなくても該当するログ行が表示されます。以下の画像のように、ログエントリを展開してレコード全体を読みます。

![スパンのトレース ID とスパン ID で絞り込まれた Explore Logs ページ。展開された WARN ドキュメントには本文全体として、oteldemo.AdService が出力した GetAds Failed with status Status code=UNAVAILABLE, description=null, cause=null が表示されている。](/images/single-pane-of-glass-for-all-your-telemetry-the/6aa4b3709d7f.png)

展開したドキュメントには、`oteldemo.AdService` が出力したエラー `GetAds Failed with status Status{code=UNAVAILABLE, description=null, cause=null}` が記載されています。ここから PPL で検索範囲を広げれば、このエラーが発生したすべての箇所を確認できます。コンテキストを切り替えずにトレースからログへ移れるのは、OpenTelemetry ネイティブの単一プラットフォームならではの利点です。

これで根本原因を特定できました。**ad** サービスが `GetAds` の呼び出しに対して gRPC の `UNAVAILABLE` エラーを返しており、ストアフロントがそのエラーを顧客向けの障害として伝えています。メトリクスからトレース、ログへと続く調査の流れを一通りたどりました。**Services** ページで障害中のサービスを特定し、**Explore Traces** で該当するエラースパンを切り出し、**Explore Logs** でサービス自身の出力から障害を確認しました。

## 統合されたオブザーバビリティプラットフォームの利点

この手順では、OpenSearch Observability Stack の以下の機能を紹介しました。

- **シグナルの統合**: メトリクス、トレース、ログは OpenTelemetry ネイティブの 1 つのストアに保存されます。そのため、調査のたびに別々のツール間でタイムスタンプを突き合わせる必要がありません。
- **問題の迅速な特定**: **Services** の fault rate パネルと自動生成されるトポロジーマップにより、仮説を立てる前の段階で不調なサービスを特定できます。
- **画面内での関連付け**: サービスのフライアウトにある **View insights** タブと **Correlated spans** タブ、スパンの **Logs** タブを順に選択するだけで、RED メトリクスから失敗したスパン、ログ行へと移動できます。
- **リクエスト単位での根本原因の把握**: **Explore Traces** のウォーターフォールには影響を受けたすべての呼び出しが表示され、スパンにはダッシュボードの平均値ではなく具体的なエラー (`UNAVAILABLE`) が表示されます。
- **再現可能な障害**: OpenTelemetry Demo の feature flag を使うと既知の障害を注入できるので、実際の運用で行う RCA の手順をそのまま練習できます。
- **1 つのプラットフォームで完結**: サービスカタログ、トポロジーマップ、RED メトリクス、トレースのウォーターフォール、スパン単位のエラー、関連付けられたログが、[OpenSearch Observability Stack](https://github.com/opensearch-project/observability-stack) という 1 つのプラットフォームで利用できます。別々のツールを組み合わせる必要も、コンテキストを切り替える必要も、タイムスタンプを突き合わせる必要もありません。一度デプロイすれば、すべてのシグナルが最初から関連付けられています。

## 今後の予定

OpenSearch Observability Stack をさらに試すには、以下を検討してください。

- **実際に試す**: インストーラーを実行し、OpenTelemetry Demo の追加で `Y` と答え、`adFailure` フラグを有効にして本記事の手順をたどってみてください。その後は `paymentFailure` や `cartFailure` の調査にも挑戦してみてください。
- **自分のサービスを計装する**: 任意の OpenTelemetry SDK の送信先を `http://localhost:4317` (gRPC) または `http://localhost:4318` (HTTP) に設定すると、そのサービスも同じサービスマップとトレースのビューに表示されます。[計装のサンプル](https://github.com/opensearch-project/observability-stack/tree/main/examples) を参照してください。
- **シリーズの続編**: 今後の記事では、PPL によるログクエリ、サービスマップ、トレース分析、AI エージェントのオブザーバビリティなどを取り上げる予定です。

詳しくは [OpenSearch Observability Stack のドキュメント](https://github.com/opensearch-project/observability-stack#readme) を参照してください。
