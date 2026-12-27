---
title: "[翻訳] opensearch-java の JSON パース性能の改善"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "java", "performance", "json", "apachejames"]
publication_name: "opensearch"
published: true
published_at: 2023-06-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensource-perf/

私はオープンソースの愛好家として、コラボレーションによってオープンソースプロジェクトをより速く、より効率的にできると考えています。本記事では、[Apache James](https://james.apache.org/) プロジェクトに貢献している [Linagora](https://linagora.com/) の私たちのチームが、ベンチマークツールとフレームグラフを使って OpenSearch Java クライアントの性能問題を特定し、OpenSearch コミュニティと協力して解決した経緯を紹介します。

[Apache James](https://james.apache.org/) (Java Apache Mail Enterprise Server) は、Java で書かれたオープンソースのメールサーバーです。SMTP、IMAP、[JMAP](https://jmap.io/) といった一般的なメールプロトコルを実装しています。多様な拡張の仕組みを備えているのでカスタマイズしやすく、部品を組み合わせて独自のメールサーバーを作るツールボックスとしても手軽に使えます。Apache James はメールサーバーとして新しいアーキテクチャを採用しています。James 自体はステートレスで、状態の管理は NoSQL データベースとメッセージブローカーに任せます。そのため、James の運用は一般的な最近の Web アプリケーションと同じくらい簡単で、シャーディングやプロトコルを考慮したロードバランシングは必要ありません。分散構成のメールサーバーでは、Apache James は検索関連の機能に OpenSearch を使っています。

メールは非常に多くの人が使うアプリケーションで、一般に止められないシステムと見なされているため、メールサーバーを運用するうえで性能は重要です。中規模のデプロイでも、毎秒 1,000 件を超えるリクエストを処理することは珍しくありません。私たちは Apache James の性能をベンチマークするために、さまざまなツールを使っています。クラスタの性能のボトルネックや不具合を特定するために管理者に実行を推奨しているベンチマークの一部は、[ドキュメント](https://github.com/apache/james-project/blob/master/server/apps/distributed-app/docs/modules/ROOT/pages/benchmark/index.adoc)で説明しています。

Apache James は、メールデータベースの検索エンジンとして OpenSearch を使っており、依存ライブラリとして [opensearch-java クライアント](https://github.com/opensearch-project/opensearch-java)を利用しています。私たちは独自の [Gatling](https://gatling.io/) ベンチマークで性能テストを頻繁に実施しています。ライセンス上の理由で Elasticsearch 7.10 から OpenSearch に移行したとき (Apache のプロジェクトなので、Apache License 2.0 と互換性のあるライセンスを使う必要があります)、性能が劣化していないかを特に確認したいと考えていました。その結果、OpenSearch へのリクエストが遅くなっていることに気づき、原因の調査を始めました。

## 性能問題の特定

フレームグラフは、コードの実行の流れを分析してボトルネックを特定するのに役立つ可視化ツールです。フレームグラフを分析することで、性能問題を引き起こしているコードの箇所を特定できました。私たちは async-profiler でフレームグラフを生成し、頻繁な SPI ルックアップが性能問題の原因であることを突き止めました。

以下が、この問題の診断に使ったフレームグラフです。Apache James のコンテナ内から [async-profiler](https://github.com/jvm-profiling-tools/async-profiler) で取得しました。

`./profiler -d 120 -e itimer -f opensearch_2.4.0.html 1`

![](/images/opensource-perf/bc7cf9e09c6b.png)

次に、フレームグラフの左上にある検索ウィジェットで `"opensearch"` を検索しました。すると、HttpClient のイベントループを含むクライアントのスレッド (右側) と、Apache James から OpenSearch クライアントへの呼び出し (中央の小さなスタックトレース) が表示されます。

![](/images/opensource-perf/6d63d96a6c38.png)

クライアントのイベントループについて、以下のことがわかりました。

- JSON パーサーの実装を探すための SPI 呼び出しに、非常に多くのリソースを費やしています。CPU (クライアントの CPU 消費の約 26%) とヒープ割り当てを消費するだけでなく、HTTP イベントループもブロックするため、深刻な影響が出るおそれがあります。クライアントは少数のスレッドでリクエストを並列に送信しているので、スレッドがブロックされると全体のレイテンシとスループットが大きく悪化します。
- 予想どおり、JSON のパースはクライアントの CPU の 11%、ヒープ割り当ての 24% を占めています。
- イベントループ自体の処理はイベントループの CPU の約 60%、ヒープ割り当ての 25% を占めていますが、これは正常な範囲に見えます。
- イベントループの CPU の 2.3% は、Reactor リアクティブライブラリとの連携部分です。Future の変換やタスクのキューへの追加には時間がかかるので、これも正常です。

SPI の呼び出しを減らすために、[JsonValueParser.java](https://github.com/opensearch-project/opensearch-java/blob/a8df7e7c26ccc644811539c4fea57d97f1031aaa/java-client/src/main/java/org/opensearch/client/json/jackson/JsonValueParser.java#L52) に対する[変更](https://github.com/opensearch-project/opensearch-java/pull/293)を提出し、この問題を解決しました。SPI ルックアップをなくしたことで、JSON のパースは 50 倍高速になりました。これはブロッキング処理がなくなった分を含めない数字で、大きな改善です。

この問題の診断に使ったインタラクティブなフレームグラフは[こちら](https://github.com/opensearch-project/opensearch-java/files/10334079/opensearch_2.4.0.zip)からダウンロードできます。

その後、いつもどおりマイクロベンチマークを実行して変更を検証しました。これには [JMH](https://github.com/openjdk/jmh) が便利です。JMH は主要なメトリクスの集計、ウォームアップ、測定の繰り返しを行い、ナノ秒単位の分解能で測定できます。

以下が、この変更の根拠となる JMH の出力です。

### 変更前

```
Benchmark                Mode  Cnt   Score   Error  Units
JMHFieldBench.jsonBench  avgt    5  71.790 ± 2.125  us/op
```

### 変更後

```
Benchmark                Mode  Cnt  Score   Error  Units
JMHFieldBench.jsonBench  avgt    5  1.418 ± 0.024  us/op
```

### ベンチマークのコード

```java
package org.apache.james.backends.opensearch;

import java.io.IOException;
import java.util.concurrent.TimeUnit;

import org.apache.james.backends.opensearch.json.jackson.JacksonJsonpParser;
import org.junit.Test;
import org.openjdk.jmh.annotations.Benchmark;
import org.openjdk.jmh.annotations.Mode;
import org.openjdk.jmh.infra.Blackhole;
import org.openjdk.jmh.runner.Runner;
import org.openjdk.jmh.runner.options.Options;
import org.openjdk.jmh.runner.options.OptionsBuilder;
import org.openjdk.jmh.runner.options.TimeValue;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.ObjectMapper;

public class JMHFieldBench {
    public static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    @Test
    public void launchBenchmark() throws Exception {
        Options opt = new OptionsBuilder()
            .include(this.getClass().getName() + ".*")
            .mode (Mode.AverageTime)
            .timeUnit(TimeUnit.MICROSECONDS)
            .warmupTime(TimeValue.seconds(5))
            .warmupIterations(3)
            .measurementTime(TimeValue.seconds(2))
            .measurementIterations(5)
            .threads(1)
            .forks(1)
            .shouldFailOnError(true)
            .shouldDoGC(true)
            .build();
        new Runner(opt).run();
    }

    @Benchmark
    public void jsonBench(Blackhole bh) throws IOException {
        final JsonParser parser = OBJECT_MAPPER.createParser("[\"a\",\"b\"]");
        try {
            bh.consume(new JacksonJsonpParser(parser).getArrayStream());
        } catch (Exception e) {
            // do nothing
        } finally {
            parser.close();
        }
    }
}
```

このベンチマークは、Apache James のコミット [apache/james-project@d5af3a5](https://github.com/apache/james-project/commit/d5af3a52cd30eebf7a8fb4d8f2402920c42d5f7c) をベースに、この PR をバックポートする前と後で実行しました。

## OpenSearch コミュニティとの協力

オープンソースプロジェクトは単なるコードではなく、技術をより使いやすく効率的にするという共通の目標を持つ人々のコミュニティだと私は考えています。OpenSearch コミュニティと協力し、おそらく数えきれないほどのサーバーで動いているアプリケーションから SPI ルックアップをなくして JSON のパース性能を改善したことで、私たちもこの目標に貢献しました。協力することで、OpenSearch をより速く、より効率的にできました。技術と、その技術を使う人々のコミュニティの両方に良い影響を与えられるのは、やりがいのあることです。この事例は、コラボレーションとコミュニティへの参加によって、オープンソースの技術を誰にとってもより良いものにできることを示しています。
