---
title: "[翻訳] OpenSearch で異なる Java ランタイムを使う"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "java", "jdk"]
publication_name: "opensearch"
published: true
published_at: 2022-03-28
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/opensearch-java-runtime/

OpenSearch はフォークした時点で OpenJDK 15 を同梱する構成を引き継ぎました。その後 8 つのリリースでは AdoptOpenJDK 15.0.1+9 をデフォルトのランタイムとしてきましたが、OpenSearch 1.3.0 で Adoptium (Temurin) 11.0.14.1+1 に置き換えました。この変更の主な理由は、JDK 11 が Long-Term Support (LTS) リリースであるのに対し、JDK 15 はそうではないことです。JDK の LTS リリースは安定性を重視しているため、今後の OpenSearch も常に LTS の JDK をデフォルトで同梱します。

| バージョン | 同梱 JDK (Linux) | テスト対象の JDK |
|---|---|---|
| [1.0.0](https://opensearch.org/versions/opensearch-1-0-0.html)–[1.2.4](https://opensearch.org/versions/opensearch-1-2-4.html) | AdoptOpenJDK 15.0.1+9 | 11, 14, 15 |
| [1.3.0](https://opensearch.org/versions/opensearch-1-3-0.html) | Adoptium (Temurin) 11.0.14.1+1 | 8, 11, 14 |

ただし、この表だけでは実態を表しきれていません。OpenSearch のディストリビューションは、エンジン本体と十数個のプラグインで構成されています。エンジンと各プラグインは、それぞれ複数の JDK (8, 11 LTS, 14, 15, 17 のうちいくつか) と複数の OS (Linux, Windows, FreeBSD, MacOS) でビルド・テストされます。その後、ディストリビューション全体をソースから再ビルドし、同梱 JDK でテストします。また、OpenSearch は JDK 8 との互換性をうたっていましたが、ほとんどのプラグインの CI には JDK 8 でのテストが含まれておらず、大半のコンポーネントは実際には JDK 8 をターゲットにビルドされていませんでした。

## バージョン 1.0 から 1.2.0

OpenSearch 1.0 から 1.2.4 までのディストリビューション全体は JDK 14 でビルドし、同梱の JDK 15 でテストしていました。個々のコンポーネントは、それぞれ JDK 14 でビルド・テストしていました。

## バージョン 1.3.0

1.3.0 では、ビルドとリリースの両方で JDK 14 を LTS バージョンの 11 に置き換えました。すべてのコンポーネントを JDK 8, 11, 14 でビルド・テストしています。

この変更の親 Issue は [opensearch-build#64](https://github.com/opensearch-project/opensearch-plugins/issues/64) と [opensearch-build#74](https://github.com/opensearch-project/opensearch-build/issues/74) です。OpenSearch エンジンでの実装は [OpenSearch#940](https://github.com/opensearch-project/OpenSearch/pull/940) で行い、続いて [security#1580](https://github.com/opensearch-project/security/pull/1580) などのプラグイン側でも対応しました。[OpenSearch#2321](https://github.com/opensearch-project/OpenSearch/pull/2321) ではソースとターゲットの Java バージョンを 8 に戻し、エンジンとプラグインで JDK 8 と互換性のないコードを修正しました。これにより、バージョン 1.3.0 は JDK 8 上で問題なく動作するようになりました。

当初はこのバージョンで同梱 JDK を 17 に上げる予定でしたが、いくつもの問題にぶつかりました。そこでエンジニアは [OpenSearch#2301](https://github.com/opensearch-project/OpenSearch/pull/2301) で JDK 11 に戻すことを決め、JDK 17 へのアップグレードは [opensearch-plugins#129](https://github.com/opensearch-project/opensearch-plugins/issues/129) で 2.0.0 に先送りしました。

### OpenSearch のランタイムをカスタマイズする

デフォルトでは、どの OpenSearch ディストリビューションも、実行に使う Java ランタイムを探すときにまず `JAVA_HOME` を参照します。`JAVA_HOME` が設定されていない場合は、同梱の JVM ランタイムがあればそれを使います。

OpenSearch 1.3.0 では、新しい環境変数 `OPENSEARCH_JAVA_HOME` にも対応しました。この環境変数は `JAVA_HOME` より優先されます。異なる JVM を使う複数のアプリケーションが同じシステムに同居している場合や、移行作業のために同じマシン上で OpenSearch のインスタンスを複数動かす場合に役立ちます。この設定は、performance-analyzer のように Java プロセスを起動するプラグインにも引き継がれます。詳しくは [OpenSearch#1872](https://github.com/opensearch-project/OpenSearch/issues/1872) を参照してください。

## バージョン 2.0.0

OpenSearch 2.0 では [Lucene を 9.0 にアップグレード](https://github.com/opensearch-project/OpenSearch/pull/1109)します。Lucene 9.0 は [JDK 11 以降を必要とします](https://cwiki.apache.org/confluence/display/LUCENE/Release+Notes+9.0)。さらに、[Java 8 のサポートが 2022 年 3 月に終了する](https://endoflife.date/java)ことから、OpenSearch 2.0 では [JDK 8 のサポートを終了します](https://github.com/opensearch-project/opensearch-plugins/issues/110)。

2.0.0 では、ディストリビューション全体を JDK 11 でビルドし、同梱の JDK 17 でテストします。個々のコンポーネントは、それぞれ JDK 11 と 17 でビルド・テストします。JDK 14 と 15 でのビルドとテストを続けるかどうかは、[opensearch-plugins#132](https://github.com/opensearch-project/opensearch-plugins/issues/132) で議論しています。

これらの変更は [OpenSearch#1368](https://github.com/opensearch-project/OpenSearch/pull/1368)、[2007](https://github.com/opensearch-project/OpenSearch/pull/2007)、[2025](https://github.com/opensearch-project/OpenSearch/pull/2025)、[2407](https://github.com/opensearch-project/OpenSearch/pull/2407) で行いました。プラグイン側で残っている作業は、[opensearch-plugins#129](https://github.com/opensearch-project/opensearch-plugins/issues/129) での JDK 17 対応、[opensearch-plugins#107](https://github.com/opensearch-project/opensearch-plugins/issues/107) での Gradle 7 へのアップグレード、[opensearch-plugins#110](https://github.com/opensearch-project/opensearch-plugins/issues/110) での Java 8 サポートの削除です。

## JDK のベンチマーク

エンジニアは JVM を切り替える前に、JDK 17 へのアップグレードが性能にどう影響するかを把握しておきたいと考えました。そこで、x64 版と ARM 版の OpenSearch-min を使い、JDK 8, 11, 14, 15, 17 でベンチマークテストを実施し、レイテンシーとスループットを評価しました。JDK 17 はすべての測定で他の JDK を上回りました。JDK 17 に最も近い結果を出したのは JDK 15 で、JDK 8 と 11 がそれに続きました。一方、JDK 14 は他の選択肢より大幅に遅い結果でした。この結果から、OpenSearch を動かすには JDK 17 が明らかに最良の選択肢だと判断し、チームは OpenSearch 2.0 で JDK 17 をデフォルトとして出荷する予定です。詳細と数値は [OpenSearch#1276](https://github.com/opensearch-project/OpenSearch/issues/1276) を参照してください。

## JDK を同梱しないディストリビューション

JDK を同梱しない OpenSearch ディストリビューションのリリースは、[opensearch-build#99](https://github.com/opensearch-project/opensearch-build/issues/99) で管理しています。現時点での回避策は、既存のディストリビューションをダウンロードして JDK を削除し、`JAVA_HOME` か `OPENSEARCH_JAVA_HOME` を設定することです。この方法は理想的とはいえないため、この機能が必要な方は Issue に +1 を付けてください。

## プラットフォームごとの事情

### FreeBSD

FreeBSD 向けの OpenSearch パッケージは [textproc/opensearch](https://www.freshports.org/textproc/opensearch/) から入手できます。これらのパッケージは Java を同梱しておらず、FreeBSD にインストールされているいずれかのバージョンの Java に依存します。

パッケージを自分でビルドする場合は、ビルド時に [`DEFAULT_VERSIONS` 環境変数](https://wiki.freebsd.org/Ports/DEFAULT_VERSIONS)で Java のバージョンを指定すれば (例: `DEFAULT_VERSIONS=java=15`)、パッケージが依存する Java のバージョンを変更できます。詳しくは [opensearch-build#101](https://github.com/opensearch-project/opensearch-build/issues/101) と [Releasing for FreeBSD](https://github.com/opensearch-project/opensearch-build#releasing-for-freebsd) を参照してください。

### Arch Linux

[コミュニティが提供している Arch Linux 向けの OpenSearch ディストリビューション](https://wiki.archlinux.org/title/OpenSearch)は、バージョン 1.2.3 と 1.2.4 のどちらでも Java 11 を[使用しています](https://github.com/archlinux/svntogit-community/blob/packages/opensearch/trunk/PKGBUILD#L34)。

### Windows と MacOS

現時点では、Windows と MacOS 向けの公式ディストリビューションはありません。ただし、いくつか注意点はあるものの、Windows 向けと MacOS 向けに OpenSearch をビルドしてディストリビューションを組み立てることはできます。使用する JDK のバージョンと設定オプションは Linux と同じです。詳細とコントリビュートの方法は [opensearch-build#33](https://github.com/opensearch-project/opensearch-build/issues/33)、[#37](https://github.com/opensearch-project/opensearch-build/issues/37)、[#38](https://github.com/opensearch-project/opensearch-build/issues/38) を参照してください。

## ドキュメント

[互換性に関するドキュメント](https://opensearch.org/docs/latest/opensearch/install/compatibility/)は、[documentation-website#459](https://github.com/opensearch-project/documentation-website/pull/459) で上記の変更を反映して更新済みです。
