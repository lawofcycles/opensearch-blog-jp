---
title: "[翻訳] OpenSearch のスナップショット操作"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "snapshot", "backup"]
publication_name: "opensearch"
published: true
published_at: 2022-09-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/snapshot-operations/

本記事では、OpenSearch のスナップショット操作を詳しく解説します。スナップショットは、クラスタのインデックスと状態のバックアップです。状態には、クラスタ設定、ノード情報、インデックスのメタデータ、シャードの割り当て情報が含まれます。スナップショットは、クラスタが red になったときのような障害からの復旧や、データを失わずにあるクラスタから別のクラスタへデータを移すときに使います。現在開発中のリモート検索可能スナップショット (remote searchable snapshots) を使うと、すべてのシャードをクラスタのノードにダウンロードしなくてもスナップショットを復元できるようになります。この機能を実現するには、OpenSearch の既存のスナップショット操作を深く理解する必要があります。

本記事は、スナップショット操作の基本を理解する助けになるはずです。このトピックに興味を持ち、知識を実践に活かしたい方は、ぜひ [リモート検索可能スナップショット](https://github.com/opensearch-project/OpenSearch/issues/3895) へのコントリビュートを検討してください。

## クラスタで実行できるスナップショット操作

クラスタでは、以下のスナップショット操作を実行できます。

1. [スナップショットの作成](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#take-snapshots): リポジトリ内にスナップショットを作成し、クラスタ設定とインデックスのデータをバックアップします。
2. スナップショットの削除: 不要になったスナップショットをリポジトリから削除します。
3. [スナップショットの復元](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#restore-snapshots): 障害発生時やクラスタ移行時に、リポジトリ内のスナップショットを復元し、クラスタをスナップショット作成時と同じ状態に戻します。

スナップショットの作成と削除は [`SnapshotsService`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/SnapshotsService.java) が担当し、スナップショットの復元は [`RestoreService`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/RestoreService.java) が担当します。それぞれの操作は以降の節で詳しく説明します。重要な点として、スナップショットは増分 (incremental) で取得されます。つまり、スナップショットには前回成功したスナップショット以降に変更されたデータだけが保存されます。詳細は [Take and restore snapshots](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/) を参照してください。

## スナップショットの保存方法

スナップショットは、稼働中の OpenSearch クラスタから取得したバックアップで、リポジトリに保存されます。

### リポジトリとは

[`Repository`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/Repository.java) は、下層のストレージシステムを抽象化するインターフェイスで、スナップショットを扱うための高レベルな API を提供します。リポジトリのインターフェイスは、OpenSearch のプラグイン機能の一部です。OpenSearch には標準で 3 つのリポジトリ実装 (Amazon Simple Storage Service (Amazon S3)、Azure Blob Storage、Google Cloud Storage) が同梱されており、必要に応じてインストール環境で有効化できます。既存の実装がユースケースに合わない場合は、外部の開発者が独自のリポジトリ実装を提供することもできます。

抽象クラス [`BlobStoreRepository`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java) はリポジトリの基本実装で、スナップショット管理に共通する操作をすべて実装しています。デフォルトの共有ファイルシステムリポジトリは [`FsRepository`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/fs/FsRepository.java) が実装しており、それ以外の種類のストレージシステム向けのリポジトリはプラグインとして提供されます。

内部では、`BlobStoreRepository` は [`BlobStore`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/common/blobstore/BlobStore.java) を使います。`BlobStore` は [`BlobContainer`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/common/blobstore/BlobContainer.java) のラッパーで、ストアの統計情報の取得などの操作を追加で提供します。さらに `BlobContainer` インターフェイスは、下層のストレージシステム (共有ファイルシステムや、その他のプラグインベースの実装) を抽象化し、blob エントリを管理します。blob エントリとは、名前の付いたバイト列のことです。blob エントリに対する CRUD 操作は、`BlobContainer` インターフェイスの具象実装が定義します。たとえば `FsRepository` は、`BlobContainer` のファイルシステムベースの実装として [`FsBlobContainer`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/common/blobstore/fs/FsBlobContainer.java) を使います。その他のストレージシステムでは、`S3BlobContainer`、`GoogleCloudStorageBlobContainer`、`AzureBlobContainer`、`HdfsBlobContainer` のように、各リポジトリプラグインが下層の実装を提供します。

以下の図に、`Repository`、`BlobStore`、`BlobContainer` の関係を示します。

![](/images/snapshot-operations/52c2b38ae7d2.png)

### リポジトリの構造

1 つのリポジトリには複数のスナップショットを保存でき、各スナップショットには 1 つまたは複数のインデックスを含められます。低レベルでは、[`RepositoryData`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/RepositoryData.java) オブジェクトが、すべてのスナップショットの一覧と、インデックス名からリポジトリ内の `IndexId` への対応付けを保持します。あるインデックスのシャード `i` は、blob ストア内の `root/indices/${index-snapshot-uuid}/${i}` に置かれます。以下の図に blob ストアのディレクトリ構造を示します (詳細は [Javadocs](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/blobstore/package-info.java) を参照してください)。

![](/images/snapshot-operations/4e70aee21851.png)

## スナップショット作成の仕組み

クライアントは、[_snapshot](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#take-snapshots) API に対して `PUT` 操作を実行するとスナップショットを作成できます (スナップショット作成 API の詳細は [Take snapshots](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#take-snapshots) を参照してください)。新しいスナップショットを作成するときは、[`SnapshotService.createSnapshot`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/SnapshotsService.java#L408) メソッドが呼び出されます。同時に実行できるスナップショット作成処理は 1 つだけです。

### スナップショット操作でのノード間の連携

`ClusterState` オブジェクトは、現在のクラスタの状態に関する情報を保持します。

スナップショットに関して、クラスタマネージャーと他のすべてのノードの間には 2 つの通信経路があります。

1. クラスタマネージャーは、`ClusterState` オブジェクトのカスタムエントリである [`SnapshotsInProgress`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/cluster/SnapshotsInProgress.java) の内容を追加・削除・変更することで、`ClusterState` オブジェクトを更新します。すべてのノードは `SnapshotInProgress` の状態を読み取り、それに応じて該当するシャードスナップショットタスクを開始または終了します。
2. シャードスナップショットタスクを実行しているノードは、[`UpdateIndexShardSnapshotStatusRequest`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/UpdateIndexShardSnapshotStatusRequest.java) をクラスタマネージャーノードに送信し、タスクの成功または失敗を報告します。クラスタマネージャーノードは、その報告に応じて `ClusterState` オブジェクト内のスナップショットのエントリを更新します。

以下の図に、上で説明したクラスタマネージャーノード、データノード、`ClusterState` オブジェクトの間のやり取りを示します。

![](/images/snapshot-operations/225c2183e128.png)

### スナップショット作成の処理の流れ

以下の図に、スナップショット作成の処理の流れを示します。図中の番号は、後述の手順の番号に対応しています。

![](/images/snapshot-operations/5af32dfa436c.png)

1. クラスタマネージャーノード上の `SnapshotService` は、スナップショットリクエストの対象となるすべてのインデックスについて、プライマリシャードがどのノードに割り当てられているかを特定します。次に、`STARTED` 状態の `SnapshotsInProgress.Entry` を作成します。各スナップショットの `Entry` は、`ShardId` から `ShardSnapshotStatus` へのマップを持ち、スナップショットに関係するノードとシャードを追跡します。各シャードのステータス (enum `ShardState`) は、以下のいずれかに設定されます。
    - `INIT`: プライマリが正常なノード上にあるすべてのシャードの初期状態です。
    - `WAITING`: この時点でプライマリが初期化中です。
    - `MISSING`: シャードのプライマリが未割り当てです。

    `SnapshotsInProgress` は、`ClusterState` オブジェクトに含まれるスナップショットメタデータのコンテナです。そのため、クラスタマネージャーノードが [`ClusterStateUpdateTask`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/cluster/ClusterStateUpdateTask.java) を使って更新します。

2. プライマリのノードは [`ClusterChangedEvent`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/cluster/ClusterChangedEvent.java) を受け取り、`INIT` 状態のシャードについてスナップショット処理を実行します。
3. プライマリのノードは、シャードのデータファイルをスナップショットのリポジトリに書き込みます。
4. 書き込みが終わると、ノードはスナップショット処理のステータスを示すシグナルを付けて、`UpdateIndexShardSnapshotStatusRequest` をクラスタマネージャーに送信します。クラスタマネージャーは、シャードの状態を以下のいずれかに更新します。
    1. `SUCCESS`: シャードのスナップショットが成功しました。
    2. `FAILED`: エントリの作成後にシャードのプライマリが再配置されたか、プライマリのノード上でスナップショット処理が失敗しました。
5. すべてのプライマリシャードのスナップショットが完了状態 (`SUCCESS`、`FAILED`、`MISSING`) になると、クラスタマネージャーノードはスナップショットのエントリを `SUCCESS` に更新します。最後にすべてのメタデータをリポジトリに書き込み、スナップショット処理を終えます。
6. 最後に、クラスタマネージャーノードは `ClusterState` オブジェクトから `SnapshotsInProgress.Entry` を削除します。これでスナップショット作成処理が終了します。

クラスタマネージャーとデータノードは、どちらも blob ストアの読み書きができます。ただし、スナップショットの対象範囲や健全性に関するメタデータは、すべてクラスタマネージャーノードだけが書き込みます。データノードが書き込めるのは、自身がプライマリとして保持しているシャードの blob だけです。データノードは、プライマリシャードのセグメントファイルと、そのシャードについてリポジトリが保存しているすべてのセグメントファイルに関するメタデータをリポジトリに書き込みます。

### スナップショット作成時にプライマリのデータノードで行われる処理

シャードのプライマリを持つデータノードでは、[`BlobStoreRepository.snapshotShard`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java#L2336) メソッドが実行されます。このメソッドは以下の手順で処理を行います。

1. まず Lucene の `IndexCommit` オブジェクトを取得し、そのコミットに関係するすべてのファイル名を取得します。
2. 次に [`BlobStoreIndexShardSnapshots`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/index/snapshots/blobstore/BlobStoreIndexShardSnapshots.java) オブジェクトを取得します。このオブジェクトには、現在のデータノードに割り当てられたプライマリシャードについて、リポジトリ内にあるすべてのスナップショットの情報が含まれます。
3. `IndexCommit` とリポジトリからデータを取得したら、`IndexCommit` 内のファイルと blob ストアの既存ファイルを比較し、新たに書き込む必要があるセグメントファイルを特定します。
4. 次に、新しい [`BlobStoreIndexShardSnapshot`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/index/snapshots/blobstore/BlobStoreIndexShardSnapshot.java) を構築します。これには、スナップショットが参照するすべてのファイルの一覧と、スナップショットに関するいくつかのメタデータが含まれます。各セグメントファイルについて、参照先のファイルを一意の UUID を付けて blob ストアに書き込みます。この UUID と実際のセグメントファイルの対応は `BlobStoreIndexShardSnapshot` に記録されます。
5. 続いて、スナップショット内のすべてのファイルの詳細を含む `BlobStoreIndexShardSnapshot` のデータを書き込みます。
6. 最後に、更新したシャードメタデータ `BlobStoreIndexShardSnapshots` を書き込みます。

### リポジトリ内のスナップショットメタデータの更新

すべてのプライマリが必要なセグメントファイルを blob ストアに書き込み終えると、クラスタマネージャーノードは [`Repository.finalizeSnapshot`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java#L1369) を呼び出してスナップショットを確定します。

このメソッドは以下の処理を順に実行します。

1. まず、クラスタのメタデータを含む blob を、blob ストアリポジトリのルートの `/meta-${snapshot-uuid}.dat` に書き込みます。
2. 次に、各インデックスのメタデータを、そのインデックスのディレクトリ内の blob `/indices/${index-snapshot-uuid}/meta-${snapshot-uuid}.dat` に書き込みます。
3. 続いて、対象スナップショットの [`SnapshotInfo`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/SnapshotInfo.java) blob を、リポジトリのルート直下のキー `/snap-${snapshot-uuid}.dat` に書き込みます。
4. 最後に、新しいスナップショットを含む `RepositoryData` blob を更新して書き込みます。

## スナップショット削除の仕組み

スナップショットの削除では、リポジトリから削除するか、実行中であれば先に終了させてからリポジトリから削除します。リポジトリから削除するには、クライアントが [_snapshot](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#take-snapshots) API に対して `DELETE` 操作を実行します。

### スナップショットの終了

スナップショットの終了処理は、そのスナップショットの `SnapshotsInProgress.Entry` の状態を `ABORTED` に更新するところから始まります。その後、以下の手順が実行されます。

1. クラスタマネージャーノードが `ClusterState` オブジェクト内のスナップショットの状態を `ABORTED` に変更すると、スナップショットの終了処理が始まります。
2. すべてのノード上の `SnapshotShardsService` が、この `ClusterState` オブジェクトの変更を検知します。
3. シャードスナップショットのアクションが割り当てられているノードは、その処理を終了してクラスタマネージャーに通知します。`SnapshotShardsService` が終了要求を受け付けた時点でシャードスナップショットのアクションが完了済み、または `FINALIZE` 状態であれば、シャードの状態は `SUCCESS` としてクラスタマネージャーに報告されます。それ以外の場合は `FAILED` として報告されます。
4. すべてのシャードのステータスがクラスタマネージャーに報告されると、クラスタマネージャー上の `SnapshotsService` はスナップショット処理を終え、リポジトリ内のメタデータを更新します。
5. 最後に、クラスタマネージャー上の `SnapshotsService` が cluster state から `SnapshotsInProgress.Entry` を削除します。

以下の図に、クラスタマネージャー、リポジトリ、データノード、cluster state の間のやり取りを示します。図中の番号は、上で説明した手順の番号に対応しています。

![](/images/snapshot-operations/7650fad3e83b.png)

### スナップショットの削除

スナップショットの削除は、クラスタマネージャーノードだけで実行されます。スナップショットを削除するときは、以下の手順が実行されます。

1. `ClusterState` の `SnapshotsInProgress` にエントリがないことを前提として、`SnapshotsService` が `ClusterState` の [`SnapshotDeletionsInProgress`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/cluster/SnapshotDeletionsInProgress.java) にスナップショット削除用のエントリを作成するところから削除処理が始まります。
2. `ClusterState` の `SnapshotDeletionsInProgress` に削除エントリが入ると、`SnapshotsService` は対象スナップショットについて `Repository.deleteSnapshots` を呼び出します。
3. `Repository` は、スナップショットに関係するファイルをリポジトリのストアから削除し、スナップショットの削除を反映するようにメタデータを更新します。
4. リポジトリからスナップショットのデータを削除し終えると、`SnapshotsService` は `SnapshotDeletionsInProgress` から削除エントリを取り除く更新を `ClusterState` に送信します。これでスナップショットの削除処理が完了します。

以下の図に、クラスタマネージャー、リポジトリ、cluster state の間のやり取りを示します。図中の番号は、上で説明した手順の番号に対応しています。

![](/images/snapshot-operations/e6cec04f4e1e.png)

### リポジトリ内のスナップショットメタデータの更新

クラスタマネージャーノードでは、[`BlobStoreRepository.deleteSnapshots`](https://github.com/opensearch-project/OpenSearch/blob/1c787e8e28e04ca7f07ffd47b91fb6ff088d9648/server/src/main/java/org/opensearch/repositories/blobstore/BlobStoreRepository.java#L732) が実行されます。このメソッドは以下の処理を順に実行します。

1. まず、リポジトリデータ内の最新の `index-N` blob から、現在の `RepositoryData` を取得します。
2. 次に、スナップショットが参照する各インデックスについて、以下の処理を行います。
    1. `/indices/{index-snapshot-uuid}/meta-{snapshot-uuid}` にあるスナップショットの `IndexMetadata` を削除します。
    2. すべてのシャードディレクトリ `/indices/{index-snapshot-uuid}/{i}` を順に処理し、以下を実行します。
        1. `/indices/{index-snapshot-uuid}/{i}/snap-{snapshot-uuid}.dat` にある `BlobStoreIndexShardSnapshot` blob を削除します。
        2. シャードのパス `/indices/{index-snapshot-uuid}` 配下のすべての blob を一覧し、シャード内に残っている `BlobStoreIndexShardSnapshot` blob から新しい `BlobStoreIndexShardSnapshots` を構築します。構築したものは、次のシャード世代 (generation) の blob `/indices/{index-snapshot-uuid}/{i}/index-{uuid}` に書き込みます (シャードの世代は、リポジトリのルートにある `index-{N}` blob 内の `RepositoryData` が持つシャード世代のマップから取得します)。
        3. シャードディレクトリ内のセグメント blob (データ blob のプレフィックス `__` で識別します) のうち、前の手順で書き込んだ新しい `BlobStoreIndexShardSnapshots` から参照されていないものと、以前の `index-{uuid}` blob を集めます。集めた blob は、スナップショット削除処理の最後に削除します。
    3. 続いて、削除したスナップショットを取り除き、削除の影響を受けたシャードについて変更されたリポジトリ世代を更新した `RepositoryData` blob を書き込みます。
    4. 次に、リポジトリのルート直下に保存されている対象スナップショットのグローバルメタデータ blob `meta-{snapshot-uuid}.dat` と、`/snap-{snapshot-uuid}.dat` にある `SnapshotInfo` blob を削除します。
    5. 最後に、シャードディレクトリの更新時に集めた参照されていない blob をすべて削除します。さらに、前の手順で書き込んだ新しい `RepositoryData` から参照されていないインデックスフォルダや blob を、リポジトリのルート配下からすべて削除します。

## スナップショット復元の仕組み

リポジトリからスナップショットを復元するときは、[`RestoreService.restoreSnapshot`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/RestoreService.java#L296) メソッドが使われます。このメソッドは、クライアントが復元したいスナップショットに対して [_restore](https://opensearch.org/docs/latest/opensearch/snapshots/snapshot-restore/#restore-snapshots) API を呼び出したときに実行されます。スナップショットの復元処理は以下の手順で進みます。

1. サービスは、リポジトリ内にスナップショットが存在することを確認します。さらに、スナップショットのメタデータに対してバージョンチェックを行い、そのスナップショットを復元できることを確認します。
2. 上記のチェックが成功すると、サービスはスナップショットの追加情報と、スナップショット内のインデックスに関するメタデータを読み込みます。また、要求されたインデックスを絞り込み、リクエストのプロパティに応じてリネーム処理を行います。以降の手順では、cluster state の更新タスク (`submitStateUpdateTask`) を使って復元処理を進めます。
3. 手順 2 で絞り込んだ各インデックスについて、サービスは以下の処理を行います。
    1. 復元しようとしているスナップショットが削除処理中でないことを確認します。削除処理中であれば、`ConcurrentSnapshotExecutionException` で失敗します。
    2. `RestoreService` は、インデックスが現在クローズされているか、存在しないかを確認します。どちらかであればインデックスを新しいインデックスとして復元し、そうでなければ `SnapshotRestoreException` をスローします。
    3. 次に `RestoreService` は、インデックスのプライマリシャード数とレプリカシャード数を現在のクラスタ構成で収容できるかを検証します。
    4. 最後に、そのインデックスについて上記の事前チェックがすべて成功したら、新しいルーティングとメタデータのエントリを追加します。
4. ルーティング、メタデータ、シャードに必要な構造をすべて作成したら、`RestoreService` は `RestoreInProgress.Entry` を作成します。このエントリは cluster state に追加され、スナップショットの復元状況を追跡します。このエントリは個々のシャードの状態も保持します。シャードの状態は以下のいずれかです。
    1. `INIT`
    2. `STARTED`
    3. `SUCCESS`
    4. `FAILED`

    シャードは [`IndexShard.restoreFromRespository`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/index/shard/IndexShard.java#L2262-L2272) を使ってリカバリされます。各シャードは上記の状態を経て、リポジトリから割り当て先のノードに復元されます。`RestoreInProgress.Entry` は全体の状態も持っており、この状態は個々のシャードの状態から算出されます。

5. その後、リクエストは `AllocationService` にルーティングされます。`AllocationService` は未割り当てのシャードを割り当て、シャードのリカバリ処理を開始します。
6. シャードのリカバリ処理中は、[`RestoreInProgressUpdater`](https://github.com/opensearch-project/OpenSearch/blob/main/server/src/main/java/org/opensearch/snapshots/RestoreService.java#L904) のオブザーバーインスタンスがシャードの状態を追跡し、スナップショット復元全体の進捗を更新します。このオブザーバーインスタンスは、現在のシャードのリカバリ状況に基づいて `RestoreInProgress.Entry` 内のシャードの復元ステータスを更新するロジックを持っています。
7. 最後に、すべてのシャードの復元処理が完了すると、`RestoreInProgress.Entry` の全体のステータスが *`SUCCESS`* または *`FAILURE`* に更新されます。この更新後、`RestoreService` は `cleanupRestoreState` を呼び出して cluster state から `RestoreInProgress.Entry` を削除し、復元処理が完了します。

## コントリビュートするには

現在、私たちは検索可能スナップショット (searchable snapshots) の開発に取り組んでいます。この作業では、スナップショットの復元処理とリポジトリのインターフェイスを直接扱います。コントリビュートに興味がある方は、以下の Issue から始めるのがおすすめです。

- https://github.com/opensearch-project/OpenSearch/issues/2578
- https://github.com/opensearch-project/OpenSearch/issues/3895
- https://github.com/opensearch-project/OpenSearch/issues/2919
