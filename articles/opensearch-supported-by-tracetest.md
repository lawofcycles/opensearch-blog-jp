---
title: "[翻訳] Tracetest のトレースストレージとして OpenSearch を使う"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "tracetest", "opentelemetry", "dataprepper", "observability"]
publication_name: "opensearch"
published: true
published_at: 2022-09-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-supported-by-tracetest/

[Tracetest](https://tracetest.io/) が OpenSearch に対応したことをお知らせします。すでに OpenSearch Trace Analytics を使っているなら、アプリケーションに一切手を加えずに、Tracetest でテレメトリーに基づくテストを書き始められます。本記事では、トレースベースのテストを今すぐ作り始める方法を説明します。

## Tracetest とは

Tracetest は、テレメトリーデータを使ってアプリケーションの振る舞いを検証できる [オープンソースプロジェクト](https://github.com/kubeshop/tracetest) です。テストの実行中にアプリケーションが生成したテレメトリーを取得し、そのテレメトリーに対してアサーションを実行します。この機能を使うと、システムのレイテンシーがしきい値に収まっているかの確認や、アプリケーションの処理フローの検証などができます。アプリケーションが他のサービスとどう連携しているかを完全には把握していない状況で、エンドツーエンドテストを書くときにも役立ちます。テストを書きながら、テストで生成されたトレースを使ってシステムの中身を調べられるからです。

## OpenSearch と組み合わせて Tracetest をインストールする

Tracetest チームは、インストールをできるだけ簡単にするための作業を進めています。現時点では、CLI を使ってサーバーをインストールし、Docker Compose または Kubernetes 上で動かせます。CLI とサーバーのインストール方法は [インストールガイド](https://tracetest.io/download) を参照してください。

先に進む前に、OpenSearch インスタンスが動いていること、そのインスタンスに接続する Data Prepper インスタンスが動いていることを確認してください。Data Prepper は、OpenTelemetry 形式のデータを OpenSearch でインデックスできる JSON に変換する OpenSearch のコンポーネントです。Tracetest には [サンプルアプリケーション](https://github.com/kubeshop/tracetest/tree/main/examples/tracetest-opensearch) があるので、Data Prepper の設定方法はそちらを参照してください。

本記事では簡単のため、Docker Compose を使って Tracetest をセットアップする方法を説明します。Tracetest インスタンスを OpenSearch インスタンスに接続するには、以下の手順で行います。

1. `tracetest version` を実行して CLI のバージョンを確認します。
   1. CLI のバージョンが **0.7.2** 以上であることを確認します。
2. **tracetest-demo** という名前のフォルダを作成します。

   ```
   mkdir ~/tracetest-demo
   ```

3. ターミナルでそのフォルダに移動します。

   ```
   cd ~/tracetest-demo
   ```

4. `tracetest server install` を実行し、以下のように進めます。
   1. **Using Docker Compose** を選択します。
   2. システムに足りない依存関係があれば、CLI にインストールさせます。
   3. Project's docker-compose file? には **Enter** キーを押します。
   4. Do you want me to create an empty docker-compose file? には **Yes** と答えます。
   5. Do you have a supported tracing backend you want to use? (Jaeger, Tempo, OpenSearch, SignalFX) には **Yes** と答えます。
   6. **OpenSearch** を選択します。
   7. アドレスには、使用するノードのアドレスを設定します。
      - コレクターは Docker コンテナ内で動くため、マシン上で動いている他のコンテナを `localhost` で参照することはできません。ローカルマシンを参照するには `host.docker.internal` (Mac) または `172.17.0.1` (Linux) を使ってください。
   8. トレースの保存に使うインデックスを設定します。
   9. Data Prepper のエンドポイントを設定します。
      - コレクターは Docker コンテナ内で動くため、マシン上で動いている他のコンテナを `localhost` で参照することはできません。ローカルマシンを参照するには `host.docker.internal` (Mac) または `172.17.0.1` (Linux) を使ってください。
   10. Do you have an OpenTelemetry Collector? には **No** と答えます。
   11. Do you want me to set up one? には **Yes** と答えます。
   12. Do you want to enable the demo app? には **Yes** と答えます。
   13. Tracetest output directory には **Enter** キーを押します。
5. CLI がターミナルに表示した `docker compose` コマンドを実行します。

   ```
   docker compose -f docker-compose.yaml -f tracetest/docker-compose.yaml up -d
   ```

これで Tracetest が起動し、OpenSearch インスタンスに接続された状態になります。

## 最初のテストを作成する

ブラウザで `http://localhost:8080` を開くと Tracetest にアクセスでき、以下のホーム画面が表示されます。

![](/images/opensearch-supported-by-tracetest/8632f4cfe389.png)

**Create Test** をクリックし、**HTTP Request** を選択して **Next** をクリックします。

![](/images/opensearch-supported-by-tracetest/eeabf3aaabeb.png)

**Choose Example** をクリックし、**Pokemon - Add** を選択して **Next** をクリックします。

![](/images/opensearch-supported-by-tracetest/ac125e66369f.png)

次の画面ではテストを起動するリクエストを確認できますが、変更する必要はありません。そのまま **Create** をクリックします。

テストの実行結果が表示されます。Pokemon デモからのレスポンスが確認できるはずです。

![](/images/opensearch-supported-by-tracetest/e594da8dc69e.png)

**Trace** をクリックすると、テスト実行時に Pokemon デモが生成したトレースが表示されます。このトレースは OpenSearch インスタンスから取得したものです。

![](/images/opensearch-supported-by-tracetest/bc7938a9515b.png)

**Test** をクリックすると、このテストのアサーションが一覧表示されます。ただし、テストを作成したばかりなので、アサーションはまだありません。動作を確かめるために 1 つ追加してみます。**POST /pokemon** スパンをクリックし、**Add Test Spec** をクリックします。

![](/images/opensearch-supported-by-tracetest/bc6615e617e2.png)

すると、トレースの中からそのスパンを選択するクエリが生成されます。このスパンの属性に基づいてアサーションを追加できます。追加したアサーションは、以降のテスト実行時に新しいトレースに対して自動的に実行されます。ここでは機能を確認するために、このスパンに 2 つのアサーションを追加します。

1 つ目は **http.status_code** **Equals** **201** を選択し、このテストを実行するたびにリクエストのステータスコードが 201 になることを検証します。2 つ目は **tracetest.span.duration** **Less than** **100ms** を選択し、以降のテストでリクエストの処理時間が 100ms 未満であることを検証します。

![](/images/opensearch-supported-by-tracetest/34977fda01f6.png)

**Save Test Spec** をクリックし、続けて **Publish** をクリックします。

これでテストを実行できます。Tracetest は、新しいトレースを使って、作成したすべてのアサーションを実行します。**Run Test** をクリックし、テストの実行が完了するまで待ちます。

![](/images/opensearch-supported-by-tracetest/af52c01e57e5.png)

Tracetest は UI だけのツールではありません。このテストは CI 環境からも実行できます。ページ上部の歯車アイコンをクリックし、**Test Definition** をクリックします。

![](/images/opensearch-supported-by-tracetest/f1301d1f9e62.png)

![](/images/opensearch-supported-by-tracetest/4adb420090a7.png)

テスト定義をコピーしてファイルに保存します。ターミナルを開いて `tracetest test run -d your-file.yaml -w` を実行し、結果が出るまで待ちます。

![](/images/opensearch-supported-by-tracetest/ab8c5ceb7a7e.png)

## まとめ

今回の連携により、OpenSearch を OpenTelemetry のトレースデータストアとして使っているチームは、Tracetest を使ってアプリケーションをテストできるようになりました。OpenSearch コミュニティと協力してこの連携をリリースできたことをうれしく思っています。今後も Tracetest の開発に合わせてこの機能を改善していきます。OpenSearch と組み合わせた Tracetest の利用で問題や質問があれば、[Discord チャンネル](https://discord.gg/5mZm6bMx) でチームに連絡するか、[Git リポジトリ](https://github.com/kubeshop/tracetest) に Issue を作成してください。
