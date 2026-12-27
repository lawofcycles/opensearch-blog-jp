---
title: "[翻訳] たった 1 つのスペースが OpenSearch のバックアップを壊した経緯と Aiven による修正"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "snapshot", "knn", "troubleshooting", "aiven"]
publication_name: "opensearch"
published: true
published_at: 2026-05-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/how-a-single-space-broke-opensearch-backups-and-how-aiven-fixed-it/

OpenSearch のインデックスを [スナップショット](https://docs.opensearch.org/latest/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/) でバックアップしておくことは、障害復旧に欠かせません。スナップショットがあれば、何か問題が起きたときにインデックス済みのデータ、クラスタ設定、クラスタの状態を復元できます。開発環境から本番環境へのようにクラスタ間でデータを移すときや、OpenSearch のバージョンアップグレードのときにも、スナップショットとリストアの手順が使われます。[Aiven](http://www.aiven.io) のエンジニアは、ある顧客のスナップショットが失敗し続ける原因の調査を手伝いました。原因は、たった 1 つのスペース文字でした。

**TL;DR**

KNN フィールド名に含まれていた 1 つのスペースが、OpenSearch のスナップショットによるバックアップを失敗させていました。Aiven はその原因を突き止め、修正の実現に協力しました。

- スナップショットのファイル検証はスペースを含むファイル名を受け付けませんでした。一方で KNN プラグインは、ファイル名の一部になるフィールド名にスペースを使うことを許していました
- エラーメッセージが冗長で、ストレージバックエンドによって挙動も異なっていたため、このバグの原因は追いにくいものでした
- Aiven のエンジニアは実験を一つずつ重ねて問題を切り分け、ストレージ全般の問題という見立てから、KNN 固有の命名の衝突へと絞り込みました
- upstream にバグを報告し、OpenSearch v2.17 で修正されました
- 修正版が出るまでの間、Aiven は影響を受ける顧客がこの問題に遭遇しないよう、アップグレードを止めるガードレールを追加しました

## エラーを追う

この種のバグは原因を追うのが難しいことがあります。インデックスに大量のデータがあると、スナップショットの作成には時間がかかります。OpenSearch はエラーをログに出力するよう設定できますが、エラーメッセージが実際に何を意味しているのかは必ずしも明らかではありません。今回出力されたエラーメッセージは冗長なものでした (以下はメッセージを再現したもので、実際の顧客の情報ではありません)。

```
Jul 11 13:02:01 os-knn-test-1 opensearch[87]: [2024-07-11T13:02:01,536][WARN ][o.o.r.b.BlobStoreRepository] [os-knn-test-1] [opensearch-20240711t125920832386z-frequent/IjyRjHELRT-9SQYOUCq5nQ] failed to delete shard data for shard [knn-index][0] org.opensearch.OpenSearchParseException: missing or invalid physical file name [_0_2011_my vector.hnswc]| at org.opensearch.index.snapshots.blobstore.BlobStoreIndexShardSnapshot$FileInfo.fromXContent(BlobStoreIndexShardSnapshot.java:344) ~[opensearch-2.15.0.jar:2.15.0]| at org.opensearch.index.snapshots.blobstore.BlobStoreIndexShardSnapshots.fromXContent(BlobStoreIndexShardSnapshots.java:298) ~[opensearch-2.15.0.jar:2.15.0]| at org.opensearch.repositories.blobstore.ChecksumBlobStoreFormat.deserialize(ChecksumBlobStoreFormat.java:144) ~[opensearch-2.15.0.jar:2.15.0]| at org.opensearch.repositories.blobstore.ChecksumBlobStoreFormat.read(ChecksumBlobStoreFormat.java:119) ~[opensearch-2.15.0.jar:2.15.0]| at org.opensearch.repositories.blobstore.BlobStoreRepository.buildBlobStoreIndexShardSnapshots(BlobStoreRepository.java:3587) ~[opensearch-2.15.0.jar:2.15.0]| at org.opensearch.repositories.blobstore.BlobStoreRepository$3.doRun(BlobStoreRepository.java:1388) [opensearch-2.15.0.jar:2.15.0]| at org.opensearch.common.util.concurrent.ThreadContext$ContextPreservingAbstractRunnable.doRun(ThreadContext.java:941) [opensearch-2.15.0.jar:2.15.0]| at org.opensearch.common.util.concurrent.AbstractRunnable.run(AbstractRunnable.java:52) [opensearch-2.15.0.jar:2.15.0]| at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1136) [?:?]| at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:635) [?:?]| at java.base/java.lang.Thread.run(Thread.java:840) [?:?]|
```

このログからわかるのは、下層のストレージの処理がファイルを削除できずに失敗していること、そして問題がファイル名そのものに関係していることです。ファイルが消えたのか、名前が変わったのか、それとも別の何かが起きているのかはわかりません。ネットワークの問題かもしれませんし、ストレージシステム自体に関係する問題かもしれません。

## 実験で掘り下げる

最初の実験では、Amazon S3 のボリュームを切り替えてバックアップ先を変えました。これで一時的には解決したように見えました。最初のバックアップは成功しましたが、その後、問題が再発しました。

次に、実際にどのファイルがスナップショットの対象になっているかを調べました。シャード名 knn-index から、このファイルは OpenSearch が [k 近傍法 (K-Nearest Neighbours)](https://en.wikipedia.org/wiki/K-nearest_neighbors_algorithm) で効率的なベクトル検索を行うための構造の一部だとわかります。このファイルは何らかの理由で削除に失敗しています。さらにいくつか実験を重ねると、挙動に一貫性があることがわかりました。OpenSearch のストレージバックエンド全般の問題ではなく、KNN インデックスに固有の問題です。

## バックアップのファイル名

ここでひらめきがありました。なぜこのファイルは削除しにくいのでしょうか。ファイル名には珍しいものが含まれています。「my」と「vector」の間のスペース文字です。Linux や Windows などの現代的なオペレーティングシステムでは、ファイル名にスペースを使っても何の問題もありません。ただし [ある人の言葉](https://softwareengineering.stackexchange.com/questions/355908/should-i-avoid-using-spaces-in-my-filenames) を借りると、「*ファイル名のスペースは問題にならない。問題になるとき以外は*」です。これが原因ではないでしょうか。

調べてみると、スナップショットリポジトリのファイル検証はスペースを含むファイル名を拒否していました。その一方で KNN プラグインは、セグメントのファイル名に埋め込まれるフィールド名にスペースを使うことを何の制限もなく許していました。次の課題は、この問題をどう直すかです。OpenSearch はオープンソースなので、[バグを報告](https://github.com/opensearch-project/OpenSearch/issues/14740) しました。ほどなく、コミュニティの他のメンバーからも [同じ問題に遭遇した](https://github.com/opensearch-project/k-NN/issues/2219) という報告が寄せられました。

## 修正と回避策

オープンソースプロジェクトでは、バグを報告しても、いつ修正されるかの保証はありません。OpenSearch チームの対応は迅速で、最終的に修正は OpenSearch v2.17 に取り込まれました。それまでの間、Aiven は顧客にインデックス名にスペースを使わないよう案内しました。この問題は OpenSearch v2.x へのアップグレード時に表面化することが多かったため、Aiven はファイル名にスペースが含まれている場合にアップグレードを止めるガードレールを追加しました。

依存しているオープンソースのコードを深く調べる時間や知識が、どのチームにもあるわけではありません。Aiven は OpenSearch をホストするサービスを提供しています。このサービスは高い信頼性を前提に作られており、顧客は下層の検索エンジンを気にせず自社のサービスに集中できます。豊富な経験、実験に基づく進め方、そして時折のひらめきによって、Aiven はコミュニティにとって頼れる存在であり、[OpenSearch ソリューションプロバイダー](https://opensearch.org/solutions-providers/) としての専門性を備えています。
