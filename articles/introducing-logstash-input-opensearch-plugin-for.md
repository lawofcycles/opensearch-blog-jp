---
title: "[翻訳] OpenSearch 向け logstash-input-opensearch プラグインの紹介"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "logstash"]
publication_name: "opensearch"
published: true
published_at: 2022-05-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/introducing-logstash-input-opensearch-plugin-for-opensearch/

## 概要

OpenSearch Project チームは、[logstash-output-opensearch](https://github.com/opensearch-project/logstash-output-opensearch) プラグインに続いて、logstash-input-opensearch プラグインを [GitHub](https://github.com/opensearch-project/logstash-input-opensearch) と [RubyGems](https://rubygems.org/gems/logstash-input-opensearch/versions/1.0.0) で公開しました。

本記事では、Logstash の新しい input プラグインを紹介します。OpenSearch からデータを読み込み、変換を加えて、再び OpenSearch にインデックスする例を通して、このプラグインが OpenSearch とどう連携するかを説明します。このユースケースは、OpenSearch のメジャーバージョン間で移行したい場合 (例: 1.3 → 2.0) に役立ちます。

## Logstash プラグインとは

Logstash のプラグインを理解するには、Logstash の処理がどのステージで構成されているかを知っておく必要があります。

![](/images/introducing-logstash-input-opensearch-plugin-for/ba66d75263d6.png)

1. **Input** は Logstash にデータを取り込むステージです。input は 1 つ以上設定できます (例: S3、Kinesis、Kafka)。
2. **Filter** は input ステージから受け取ったイベントを処理する部品です。filter は必須ではなく、0 個以上設定できます (例: Mutate、GeoIP)。
3. **Output** は Logstash の最後のステージで、filter で処理したデータを送る先を 1 つ以上設定できます (例: OpenSearch)。

## logstash-input-opensearch プラグインの仕組み

プラグインは Logstash の設定ファイルで設定します。設定ファイルには **Input**、**Filter**、**Output** のセクションがあります。設定を済ませると (後述)、Logstash は OpenSearch クラスタにリクエストを送り、input セクションで指定したクエリに従ってデータを読み込みます。OpenSearch から読み込んだデータは、必要に応じて次の **Filter** ステージに渡し、IP アドレスに対応する位置情報を付与するといった変換を行えます。今回の例では **Filter** プラグインは使いません。その次が Output プラグインです。設定ファイルの output セクションで、データを同じ OpenSearch クラスタに戻すことも、必要であれば別のクラスタに送ることもできます。

### Logstash とプラグインのセットアップ

#### Logstash のインストール

[OSS 版の Logstash](https://opensearch.org/artifacts) をインストール済みであれば、この手順は飛ばしてかまいません。まだの場合は以下の手順で行います。

1. `logstash-oss-with-opensearch-output-plugin` をダウンロードします (この例では macos-x64 向けのディストリビューションを使います)。その他のディストリビューションは[こちら](https://opensearch.org/artifacts)のアーティファクトを参照してください。

```bash
wget https://artifacts.opensearch.org/logstash/logstash-oss-with-opensearch-output-plugin-7.16.3-macos-x64.tar.gz
```

2. ダウンロードした tar ファイルを展開します。

```bash
tar - zxvf logstash-oss-with-opensearch-output-plugin-7.16.3-macos-x64.tar.gz
 cd logstash-7.16.3/
```

3. logstash-input-opensearch プラグインをインストールします。

```bash
./bin/logstash-plugin install --preserve logstash-input-opensearch
```

インストールが完了すると、以下のメッセージが表示されます。

```
Validating logstash-input-opensearch
Installing logstash-input-opensearch
Installation successful
```

### プラグインを実際に動かしてみる

冒頭で説明したとおり、Logstash の処理は 3 つのステージで構成されており、これらのステージは設定ファイルにまとめて記述します。ここでは、OpenSearch のインデックス my_index からデータを検索し、別のインデックス my_index_new に書き込む設定を作成します。新しいファイルを作成して以下の内容を追加し、OpenSearch の HOST、PORT、USERNAME、PASSWORD、INDEX を自分の OpenSearch クラスタの URL と認証情報に置き換えてから、**logstash-input-opensearch.conf** という名前で保存します。

```
input {
  opensearch {
    hosts =>  ["https://HOST:PORT"]
    user  =>  "USERNAME"
    password  =>  "PASSWORD"
    index =>  "my_index"
    query =>  '{ "query": { "match_all": {}} }'
  }
}

output {
  opensearch {
    hosts =>  ["https://HOST:PORT"]
    user  =>  "USERNAME"
    password  =>  "PASSWORD"
    index => "my_index_new"
    ssl => true
    ecs_compatibility => "disabled"
  }
}
```

上の設定では `match_all` クエリが実行され、データは 1 回だけ読み込まれます。

`schedule` 設定を使うと、cron 構文で定期的に取り込みを実行できます。

例: `schedule => "* * * * *"` を上の設定に追加すると、データを 1 分ごとに読み込みます。

### Logstash の起動

以下のコマンドで Logstash を起動します。

```bash
./bin/logstash -f logstash-input-opensearch.conf
```

このコマンドを実行すると、Logstash は移行元のインデックスからデータを検索して移行先のインデックスに書き込み、その後 Logstash を終了します。

```
[2022-05-06T20:14:28,965][INFO][logstash.agent] Successfully
started Logstash API endpoint {:port=>9600, :ssl_enabled=>false}
…
…
[2022-05-06T20:14:38,852][INFO][logstash.javapipeline][main] Pipeline terminated {"pipeline.id"=>"main"}
[2022-05-06T20:14:39,374][INFO][logstash.pipelinesregistry] Removed pipeline from registry successfully {:pipeline_id=>:main}
[2022-05-06T20:14:39,399][INFO][logstash.runner] Logstash shut down.
```

## まとめ

logstash-input-opensearch プラグインを使うと、ある OpenSearch クラスタからデータを読み込み、同じクラスタまたは別の OpenSearch クラスタに書き込めます。データの再インデックスを計画している場合や、クラスタ間でデータを移動したい場合に役立ちます。変更の要望は [GitHub Issue](https://github.com/opensearch-project/logstash-input-opensearch/issues/new/choose) を作成して送ってください。このプロジェクトはオープンソースであり、[コミュニティからのコントリビューション](https://github.com/opensearch-project/logstash-input-opensearch/blob/main/CONTRIBUTING.md)を歓迎しています。
