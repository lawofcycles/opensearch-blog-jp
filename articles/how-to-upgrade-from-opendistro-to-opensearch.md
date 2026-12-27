---
title: "[翻訳] Open Distro から OpenSearch へのアップグレード方法"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "opendistro", "elasticsearch", "upgrade"]
publication_name: "opensearch"
published: true
published_at: 2021-07-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/how-to-upgrade-from-opendistro-to-opensearch/

OpenSearch と OpenSearch Dashboards の一般提供 (GA) が近づいてきたので、Open Distro for Elasticsearch (以下 Open Distro) 1.13 から OpenSearch 1.0 へアップグレードする方法と、その準備の手順を紹介します。Elasticsearch クラスタのアップグレードを経験済みの方が多いと思いますが、本記事ではアップグレードの流れをあらためて確認し、Open Distro から OpenSearch へのアップグレードに固有の注意点も説明します。

## アップグレードの準備

Open Distro for Elasticsearch のクラスタを OpenSearch にアップグレードする場合、事前にいくつか準備しておくことがあります。前もって準備しておけば、OpenSearch の新機能や改善された使い勝手を無駄なく使い始められます。

まず、実際のアップグレードに進む前にスナップショットを取得することをおすすめします。Open Distro はすべてのバージョンでクラスタのスナップショット取得に対応しています。スナップショットは、後述のスナップショットアップグレードでは特に重要です。スナップショットは以下のコマンドで取得します。

```
# Kibana の Dev Tools から実行する場合
PUT /_snapshot/my_backup/opendistro_backup?wait_for_completion=true
# curl で実行する場合 (クラスタが 9200 番ポートで動いている前提)
curl -XPUT "localhost:9200/_snapshot/my_backup/opendistro_backup?wait_for_completion=true"
# curl で実行する場合 (クラスタが 9200 番ポートで動いていて、セキュリティが有効な前提)
curl -XPUT -k -u 'admin:admin' 'https://localhost:9200/_snapshot/my_backup/opendistro_backup?wait_for_completion=true'
```

**注意**: 本記事では以降、簡単のために Kibana / OpenSearch Dashboards の Dev Tools 用の形式でコマンドを示します。ただし、どのコマンドも上記のどの形式でも実行できます。

次に、既存クラスタのバージョンを確認し、バージョン互換性に沿った推奨アップグレードパス (下表) に従います。Open Distro 1.x はどのバージョンも OpenSearch にアップグレードできますが、先に Open Distro 1.13.2 へのアップグレードが必要な場合があります。Open Distro の各プラグインは、対応する OpenSearch のプラグインへアップグレードできます。

**Open Distro 1.x から OpenSearch へのアップグレード対応状況**

| Open Distro | ES | 推奨アップグレードパス |
|---|---|---|
| 1.0 | 7.0.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.1 | 7.1.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.2 | 7.2.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.3 | 7.3.2 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.4 | 7.4.2 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.5 | 7.5.2 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.6 | 7.6.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.7 | 7.6.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.8 | 7.7.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.9 | 7.8.0 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.10.0 | 7.9.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.11.0 | 7.9.1 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.12.0 | 7.10.0 | Open Distro 1.13 へリスタートアップグレード / ローリングアップグレード |
| 1.13.2 | 7.10.2 | OpenSearch 1.0 へリスタートアップグレード / ローリングアップグレード |

最後に、アップグレードの準備ができたら、[OpenSearch のダウンロードページ](https://opensearch.org/downloads.html) から最新版の OpenSearch をダウンロードします。インストール手順はドキュメントサイトの [インストールと設定のガイド](https://opensearch.org/docs/opensearch/install/index/) を参照してください。

## アップグレードの種類

スナップショットを取得し、既存クラスタの推奨アップグレードパスを確認したら、アップグレード本体に進みます。本記事では 3 種類のアップグレード手順を説明します。

1. **スナップショットアップグレード**: 現在のクラスタのスナップショットを取得し、新しいクラスタを立ち上げて、そのスナップショットから復元します。進め方によっては、ダウンタイムが発生する場合と発生しない場合があります。
2. **リスタートアップグレード**: クラスタ全体を停止してアップグレードし、再び起動します。ダウンタイムが発生します。
3. **ローリングアップグレード**: クラスタのノードを 1 台ずつ停止し、順にアップグレードしてから再び起動します。ダウンタイムは発生しません。

## 方法 1: スナップショットアップグレード

Open Distro から OpenSearch にアップグレードする 1 つ目の方法では、データ (インデックス) の [スナップショット](https://opensearch.org/docs/opensearch/snapshot-restore/) を取得し、[OpenSearch クラスタを作成](https://opensearch.org/docs/opensearch/install/) して、新しいクラスタでスナップショットを復元します。その後、クライアントの接続先を新しいホストに切り替えます。この方法では 2 つのクラスタを並行して動かすことになりますが、現在の Open Distro クラスタに手を加える前に、OpenSearch クラスタが要件どおりに動作することを確認できます。

1. 既存クラスタが green で正常な状態であることを確認します。詳しくは後述の [「検証」セクション](#検証) を参照してください。
2. Open Distro でスナップショットを取得します。

```
PUT /_snapshot/my_backup/opendistro_backup?wait_for_completion=true
```

3. OpenSearch で新しいクラスタを立ち上げます。
4. 手順 2 で取得したスナップショットから復元します。

```
POST /_snapshot/my_backup/opendistro_backup/_restore
```

5. 復元後、OpenSearch で各インデックスの検索とドキュメントの書き込みができることを確認します。

以上で、スナップショットアップグレードは完了です。

## 方法 2: リスタートアップグレード

もう 1 つの方法は、クラスタ全体を再起動しながら OpenSearch にアップグレードするものです。この方法ではダウンタイムが発生するため、新しいクラスタが起動するまでクライアントからのトラフィックを止めておく必要があります。

1. 既存クラスタが green で正常な状態であることを確認します。詳しくは後述の [「検証」セクション](#検証) を参照してください。
2. シャードの割り当てを無効にします。アップグレード中はクラスタを停止するので、シャードが移動しないようにします。

```
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.enable": "primaries"
  }
}
```

3. インデックス作成を止めて、flush を実行します。クラスタを停止するので、インデックス作成と検索を止めておきます。`_flush` を実行すると情報がインデックスに永続的に書き込まれ、アップグレード中のデータ損失を防げます。

```
POST /_flush
```

4. すべてのノードを停止します。

```
# systemd で Elasticsearch を実行している場合
sudo systemctl stop elasticsearch.service
# SysV init で Elasticsearch を実行している場合
sudo -i service elasticsearch stop
# Elasticsearch をデーモンとして実行している場合
kill $(cat pid)
```

5. すべてのノードをアップグレードします (OpenSearch をインストールします)。
   1. zip を新しいディレクトリに展開します。
   2. Elasticsearch のデータディレクトリを OpenSearch にコピーするか、`config/opensearch.yml` の `path.data` でそのディレクトリを指定します。
   3. `config/opensearch.yml` の `path.logs` で、ログを保存するディレクトリを指定します。
6. 既存クラスタが引き続き green で正常な状態であることを確認します。
7. アップグレードした各ノードを起動します。クラスタに専用のマスターノードがある場合は、マスターノードを先に起動し、データノードを起動する前にマスターが選出されていることを確認します。クラスタの状態は以下のコマンドで監視できます。

```
GET _cluster/health
```

8. シャードの割り当てを再び有効にします。

```
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.enable": null
  }
}
```

9. Open Distro で登録したデータを、OpenSearch で検索でき、新しいドキュメントも書き込めることを確認します。

これで、リスタートアップグレードによるクラスタのアップグレードは完了です。

## 方法 3: ローリングアップグレード

最後の方法では、アップグレード中もクラスタを稼働させたまま、既存クラスタをノード単位で OpenSearch 1.0.0 にアップグレードします。ローリングアップグレード中の検索はサポートされていますが、インデックス作成は推奨されない点に注意してください。

1. 既存クラスタが green で正常な状態であることを確認します。詳しくは後述の [「検証」セクション](#検証) を参照してください。
2. シャードの割り当てを無効にします。アップグレード中はクラスタを停止するので、シャードが移動しないようにします。

```
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.enable": "primaries"
  }
}
```

3. インデックス作成を止めて、flush を実行します。クラスタを停止するので、インデックス作成と検索を止めておきます。`_flush` を実行すると情報がインデックスに永続的に書き込まれ、アップグレード中のデータ損失を防げます。

```
POST /_flush
```

4. ノードを 1 台停止します。データノードを先に、マスターノードを後に停止します。

```
# systemd で Elasticsearch を実行している場合
sudo systemctl stop elasticsearch.service
# SysV init で Elasticsearch を実行している場合
sudo -i service elasticsearch stop
# Elasticsearch をデーモンとして実行している場合
kill $(cat pid)
```

5. 停止したノードをアップグレードします (OpenSearch をインストールします)。
   1. zip を新しいディレクトリに展開します。
   2. Elasticsearch のデータディレクトリを OpenSearch にコピーするか、`config/opensearch.yml` の `path.data` でそのディレクトリを指定します。
   3. `config/opensearch.yml` の `path.logs` で、ログを保存するディレクトリを指定します。
6. 既存クラスタが引き続き green で正常な状態であることを確認します。
7. ノードが復旧するまで待ちます。次のノードをアップグレードする前に、クラスタがシャードの割り当てを終えて `green` になるまで待ちます。

```
GET _cat/health?v=true
```

8. シャードの割り当てを再び有効にします。すべてのデータノードのアップグレードが終わったら、シャードの割り当てを再び有効にできます。

```
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.enable": null
  }
}
```

9. Open Distro で登録したデータを、OpenSearch で検索でき、新しいドキュメントも書き込めることを確認します。
10. すべてのノードのアップグレードが終わるまで、手順 4〜7 を繰り返します (データノードが先、マスターノードが後です)。
    1. **注意**: 古いマスターノードは新しいデータノードと通信できますが、新しいマスターノードは古いデータノードと通信できません。

これで、ローリングアップグレードによる OpenSearch へのアップグレードは完了です。

## 検証

Open Distro for Elasticsearch のプラグインをもとにした OpenSearch のプラグインは OpenSearch 1.0 に同梱されており、機能面では以前のプラグインと後方互換性があります。

クラスタの状態、インデックス、設定などがすべて OpenSearch に移行され、正しく動作していることを確認します。確認方法はいろいろありますが、たとえば以下の API で確認できます。

```
# クラスタの状態を取得する
GET _cluster/health
# クラスタ内のノードを取得する
GET _cat/nodes
# ノードの状態を取得する
GET _cat/health?v=true
```

どのソフトウェアでも、アップグレードはコミュニティとユーザーにとって重要な作業です。困ったときは、いつもどおり Issue を作成し、`backwards-compatibility` と `1.0.0` のラベルを付けてください。Issue の作成先は以下のとおりです。

1. OpenSearch 本体: [OpenSearch の Issue](https://github.com/opensearch-project/OpenSearch/issues)
2. 個別のプラグイン: 各プラグインのリポジトリ
3. プラグイン全般: [OpenSearch プラグインの Issue](https://github.com/opensearch-project/opensearch-plugins/issues)

何らかの理由でアップグレードをロールバックする必要がある場合、最も簡単なのは Open Distro クラスタを立ち上げ、事前に取得したスナップショットから復元する方法です。上記のスナップショットアップグレードと同じ手順で進められます。

## 推奨事項

ここまでで主要な内容は説明しました。最後に、アップグレードを進めやすくするための推奨事項を紹介します。

1. スナップショットアップグレード: 複数のクラスタを立ち上げられ、アップグレード後にユーザーの接続先を新しいエンドポイントに切り替えられるなら、最も安全な方法です。初心者にはこの方法をおすすめします。
2. リスタートアップグレード: クラスタ全体を停止するため、難易度は中程度です。すべてが正しく動作するかの確認は最後にまとめて行います。中級者にはこの方法をおすすめします。
3. ローリングアップグレード: 最も複雑な方法ですが、ダウンタイムが発生せず、各手順でクラスタの状態を確認できます。この方法ではノードを 1 台ずつ停止してアップグレードします。上級者にはこの方法をおすすめします。

## OpenSearch Dashboards のアップグレード

OpenSearch Dashboards は、Kibana OSS と同じく現時点ではローリングアップグレードに対応しておらず、リスタートアップグレードが必要です。OpenSearch Dashboards にアップグレードするには、Open Distro の Kibana インスタンスをすべて停止し、新しい OpenSearch Dashboards インスタンスをデプロイして、トラフィックをそちらに向けます。

## 今後について

OpenSearch では、ほとんどのマイナーバージョン・メジャーバージョンでローリングアップグレードを使えます。そのため、今後のアップグレードでは通常サービスを止めずに済みます。

アップグレードの詳細は [アップグレードに関する FAQ](https://opensearch.org/faq/#c3) を参照してください。後方互換性に関する質問は [後方互換性 FAQ のブログ記事](https://opensearch.org/blog/technical-posts/2021/06/opensearch-backwards-compatibility-faq/) を参照してください。入門ガイドを探しているなら、Gedalyah による [Install and Configure OpenSearch](https://logz.io/blog/opensearch-tutorial-installation-configuration/) がおすすめです。

本記事がアップグレードの参考になれば幸いです。次回は Elasticsearch OSS から OpenSearch へのアップグレードについての記事を予定しています。新しいトピックについてのご意見やご要望があれば、遠慮なく Issue を作成するか、[フォーラムに投稿](https://discuss.opendistrocommunity.dev/) してください。

スムーズなアップグレードを実現してくれた OpenSearch チームに感謝します。
