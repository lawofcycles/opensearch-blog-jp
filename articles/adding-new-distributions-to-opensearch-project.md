---
title: "[翻訳] OpenSearch Project に新しいディストリビューションを追加する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "rpm", "jenkins", "python"]
publication_name: "opensearch"
published: true
published_at: 2022-10-31
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/adding-new-distributions-to-opensearch-project/

OpenSearch は 1.x 系ではバージョン 1.3.2、2.x 系では 2.0.0 から、成果物を `TAR`、`Docker`、`RPM` を含む複数のディストリビューションで提供しています。振り返ると、ここまでの道のりは困難でもあり、面白いものでもありました。

最初のディストリビューションである `TAR` をもとに、私たちはそのアーカイブをコンテナに包んで `Docker` としてリリースし、さらに `x64` と `arm64` を含む複数のアーキテクチャに対応しました。一方で、それ以外のディストリビューションの開発は遅れていました。基盤となるコードベースにハードコードされた箇所が多く、拡張が難しかったためです。

OpenSearch は改善を続けています。コミュニティからは `RPM` パッケージの要望が寄せられていました。`RPM` があれば、Linux ユーザーは複雑な手動セットアップなしに OpenSearch と OpenSearch Dashboards のクラスターをデプロイ、実行、テストできます。私たちはこの新しいディストリビューションへの需要と利点を認識し、実装の優先度を上げました。その結果、`RPM` ディストリビューションを実現するために、コードの全面的な見直し、モジュール化、テストを行う 2 か月間のプロジェクトが立ち上がりました。

私は `RPM` プロジェクトのリードエンジニアとして、新しいディストリビューションを追加する手順、プロセス、結果をコミュニティに共有したいと考えています。今後、新しいディストリビューションを追加するコードを貢献する際に、本記事の情報を役立ててください。

## はじめに

[opensearch-build](https://github.com/opensearch-project/opensearch-build) リポジトリは、OpenSearch Project の成果物生成の中心です。自動化やパイプラインの大半は、このリポジトリのコードを実行しています。新しいディストリビューション (本記事では `RPM`) の実装を「どこから始めるか」を知るには、opensearch-build リポジトリのワークフローを理解する必要があります。

OpenSearch Project の最終リリース成果物 (SNAPSHOT 以外) には 2 つの形式があります。プラグインを含む形式 (通常形式) と、プラグインを含まない形式 (min 形式、TAR のみ) です。この区別により、OpenSearch は OpenSearch エンジンと関連プラグインという 2 つの部分に自然に分かれます。エンジンはメインの [OpenSearch](https://github.com/opensearch-project/OpenSearch) リポジトリをもとにしています。関連プラグインは、[機械学習プラグイン](https://github.com/opensearch-project/ml-commons)、[インデックス管理プラグイン](https://github.com/opensearch-project/index-management)、[SQL プラグイン](https://github.com/opensearch-project/sql)など、それぞれ独自のリポジトリにあります。

OpenSearch の成果物の生成は、`Build`、`Assemble`、`Test` の 3 つのステージで構成されます。

`build` ステージでは、まず OpenSearch エンジンと関連プラグインのソースコードを個別にコンパイルします。このステージでは、OpenSearch エンジンと関連プラグインがそれぞれのビルドスクリプトを実行し、指定したプラットフォームとディストリビューション形式に応じた成果物を生成します。その結果、エンジンの min 成果物と、各プラグインの zip ファイルが得られます。続く `assemble` ステージで、プラグインの zip を OpenSearch エンジンにインストールし、最終製品として再パッケージします。これらの製品はオブジェクトストレージのステージング用バケットに push されます。push が完了すると製品の検証 (`test` ステージ) が行われ、その後リリース用にオブジェクトストレージの本番用バケットへ昇格されます。

**例: opensearch-build リポジトリの `src` ディレクトリのディレクトリ構造 (ツリー)**

```
opensearch-build/src
├── assemble_workflow
├── build_workflow
├── checkout_workflow
├── ci_workflow
├── git
├── jenkins
├── manifests
├── manifests_workflow
├── paths
├── run_assemble.py
├── run_build.py
├── run_bwc_test.py
├── run_checkout.py
├── run_ci.py
├── run_integ_test.py
├── run_manifests.py
├── run_perf_test.py
├── run_sign.py
├── sign_workflow
├── system
└── test_workflow
```

`build_workflow`、`assemble_workflow`、`test_workflow` の各ディレクトリには、それぞれ `build`、`assemble`、`test` ステージのコードがあります。本記事では、新しい OpenSearch ディストリビューションの実装に欠かせない `build` ステージと `assemble` ステージを扱います。

ディストリビューションの自動ビルドでは Jenkins で opensearch-build リポジトリのコードを実行していますが、本記事ではその詳細には触れません。詳しくは [OpenSearch automated build system is now live](https://opensearch.org/blog/community/2022/10/public-jenkins/) を参照してください。本記事では、必要な変更を加えた `build` と `assemble` のコードをローカル環境で実行する方法を説明します。

**例: Jenkins で成果物を生成する流れ (簡略版)**

![](/images/adding-new-distributions-to-opensearch-project/0c9c51bfdcc2.png)

上の図のように、コントリビューターが [opensearch-project](https://github.com/opensearch-project) のリポジトリにコードをコミットするか Pull Request (PR) をマージすると、[Public Jenkins](https://build.ci.opensearch.org/) 上のパイプラインが起動します。パイプラインは `build_workflow`、`assemble_workflow`、`test_workflow` を順に実行し、最終製品をオブジェクトストレージの本番用バケットに昇格させます。昇格した製品は `artifacts.opensearch.org` で公開されます。

## build_workflow の実行方法

`build_workflow` についてよく聞かれるのが「どうやって実行するのか」という質問です。この質問に答えるには、出力を制御するためにどのようなパラメーターが使えるかを理解する必要があります。

`RPM` 追加前の `opensearch-build/src/build_workflow/README.md` (旧版)

```
The following parameters are available in `build.sh`.

| Name                    | Description                                     |
|-------------------------|-------------------------------------------------|
| -s, --snapshot          | Build a snapshot instead of a release artifact. |
| -a, --architecture      | Specify architecture to build.                  |
| -p, --platform          | Specify platform to build.                      |
| --component [name ...]  | Rebuild a subset of components by name.         |
| --keep                  | Do not delete the temporary working directory.  |
| -l, --lock              | Generate a stable reference manifest.           |
| -v, --verbose           | Show more verbose output.                       |
```

上に示したのは、`RPM` を実装する前に `build_workflow` で使えたパラメーターです。`--distribution` パラメーターはありません。ディストリビューションの種類は `--platform` パラメーターによってハードコードで決まっていたためです。当初は、`platform=linux` であれば `distribution=tar` であるという前提になっていました。

次に、`build_workflow` のコマンドを見ていきます。まず [opensearch-build](https://github.com/opensearch-project/opensearch-build) リポジトリをクローンしてルートディレクトリに移動し、例として以下のコマンドで 1.3.2 バージョンの tarball の成果物をビルドします。なお、本記事の説明のためにコンポーネントを `OpenSearch` だけに絞っています。指定しなければ、入力マニフェストファイル [`opensearch-1.3.2.yml`](https://github.com/opensearch-project/opensearch-build/tree/1.3.2/manifests/1.3.2/opensearch-1.3.2.yml) に含まれるすべてのコンポーネントがデフォルトでコンパイルされます。

```bash
# More information on the commands can be found in README.md of each workflow directory

./build.sh manifests/1.3.2/opensearch-1.3.2.yml --component OpenSearch -p <> -a <> ......
```

次に、ディストリビューションの違いを扱うための新しいパラメーターを追加します。

```
| -d, --distribution      | Specify distribution to build, default is `tar`. |
```

`./build.sh` を実行すると、内部で `./run.sh` が実行されて python/pip の依存関係を確認し、続いて `src/run_build.py` が実行されます。`src/run_build.py` は `build_workflow` のエントリーポイントで、ユーザーが指定したパラメーターの処理を含むビルドプロセスを開始します ([run_build.py](https://github.com/opensearch-project/opensearch-build/blob/1.3.2/src/run_build.py) を参照してください)。

```python
from build_workflow.build_args import BuildArgs
......
args = BuildArgs()
```

次に、[src/build_workflow/build_args.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-f5a380768626613f257a019bff13f8aec914e2b2983cea9d7a4552436eba4a45) に `argparse` モジュールを使った以下のコードを追加します。

```python
# tar and zip already existed prior to our change
# we will keep them so that olded functions are not broken

SUPPORTED_DISTRIBUTIONS = ["tar", "zip", "rpm"]
......
parser.add_argument(
    "-d",
    "--distribution",
    type=str,
    choices=self.SUPPORTED_DISTRIBUTIONS,
    help="Distribution to build.",
    default=None,
    dest="distribution"
)
```

この新しいパラメーターに対応するには、ほかのファイルも更新する必要があります。たとえば [src/build_workflow/build_target.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-22bbfc8727ab963ed470460b1996e12fbb9974a4caafb113fd2319ffa08a0a46) や [src/run_build.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-db6a1b8175460e03234674e4c8951029102a373968c4f6cc87e01b17301c2ea8) です。

`build_workflow` を実行するときは、入力マニフェストファイル (本記事では `manifest/1.3.2/opensearch-1.3.2.yml`) を使います。このファイルには、ビルドしたいコンポーネント (OpenSearch エンジンと関連プラグイン) が記述されています。マニフェストファイルについて詳しく知りたい場合は、[src/manifests](https://github.com/opensearch-project/opensearch-build/tree/1.3.2/src/manifests) のコードを参照してください。`build_workflow` と `assemble_workflow` の実行後には、結果を記録するマニフェストファイル (どちらも `manifest.yml` という名前) がそれぞれ 1 つずつ生成されます。この 2 つの `manifest.yml` は「build マニフェスト」と「bundle マニフェスト」と呼ばれます。「bundle マニフェスト」は「dist マニフェスト」と呼ばれることもあります。

`assemble_workflow` が build マニフェストを使って、指定されたディストリビューション形式で実際の成果物を組み立てられるように、build マニフェストに distribution のキーと値のペアを追加します。そのために、[src/build_workflow/build_recorder.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-124059c5fa06b48851cc78f9260a851e37dec9dbbb3e9ea7cde945ad7b159c75) と [src/manifests/build_manifest.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-728703e829193efc4033a1975aee498a8752fcd2999254326c08865a4af19992) を更新します。

`build_recorder.py` では、`distribution` のデフォルト値を `tar` に定義します。

```python
 self.data["build"]["distribution"] = target.distribution if target.distribution else "tar"
```

`build_manifest.py` では、`distribution` のデフォルトを `None` にします。こうすることで、`distribution` のキーと値のペアを持たない過去のリリースの `manifest.yml` ファイルも新しいコードで扱えます。

```python
 self.distribution: str = data.get('distribution', None)
```

ここまでの手順が終わったら、ビルドスクリプトを作成できます。まずは [src/build_workflow/builder_from_source.py](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-e4f0b9f43bd4f3a5d5ca99e4ba9e7f38544f1078d2687d9ce5ae973df896e9ff) に取り組みます。このファイルは、`ScriptFinder` 関数が返すシェルスクリプトをサブプロセスで実行します。入力マニフェストに該当するキーがない場合、`distribution` の値は `None` になります。そこで、`distribution` が `None` のときは `-d` パラメーターを渡さないように、コマンドのリストに filter を適用します。

```python
build_script = ScriptFinder.find_build_script(self.target.name, self.component.name, self.git_repo.working_directory)
 
build_command = " ".join(
    filter(
        None,
        [
            "bash",
            build_script,
            f"-v {self.target.version}",
            f"-p {self.target.platform}",
            f"-a {self.target.architecture}",
            f"-d {self.target.distribution}" if self.target.distribution else None,
            f"-s {str(self.target.snapshot).lower()}",
            f"-o {self.output_path}",
        ]
    )
)
```

`ScriptFinder.find_build_script` のロジックは [src/paths/script_finder.py](https://github.com/opensearch-project/opensearch-build/blob/1.3.2/src/paths/script_finder.py#L57-L70) にあり、`build.sh` という名前のビルドスクリプトを探します (このスクリプトは opensearch-build リポジトリのルートディレクトリにあるものと同じ名前ですが、中身はまったく異なり、コンポーネント固有のビルド処理に使われます)。このスクリプトは、以下のいずれかのパスで見つかります。

1. opensearch-build リポジトリの `scripts/components/<Component Name>/build.sh`
2. コンポーネント自身のリポジトリのルートにある `build.sh`
3. コンポーネント自身のリポジトリの `scripts/build.sh`

[OpenSearch エンジン](https://github.com/opensearch-project/OpenSearch)の場合、opensearch-build リポジトリに [scripts/components/OpenSearch/build.sh](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-004d8135f0e1267ff669721dc64b44f84729dc6fe871c6c2ef02eb9d1e04959d) スクリプトが存在するので、このスクリプトが優先され、`ScriptFinder` 関数の戻り値になります。これで、`builder_from_source.py` が `opensearch-build/build.sh` (ルートの build.sh) のパラメーターをすべて `scripts/components/OpenSearch/build.sh` (コンポーネントの build.sh) に渡していることを確認できました。

[scripts/components/OpenSearch/build.sh](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-004d8135f0e1267ff669721dc64b44f84729dc6fe871c6c2ef02eb9d1e04959d) では、変数に `distribution` を追加し、対応する Gradle タスクの呼び出し方を変更します。OpenSearch エンジンでは Gradle を使って Java コードをコンパイルして成果物を作ります。コンポーネントの build.sh は `platform` の値を見て Gradle タスクを決めていました。ここに条件を追加し、`PLATFORM`、`DISTRIBUTION`、`ARCHITECTURE` の組み合わせで最終成果物の形式を決めるようにします。

```bash
case $PLATFORM-$DISTRIBUTION-$ARCHITECTURE in
    linux-tar-x64)
        PACKAGE="tar"
        EXT="tar.gz"
        TYPE="archives"
        TARGET="$PLATFORM-$PACKAGE"
        QUALIFIER="$PLATFORM-x64"
        ;;
......

    linux-rpm-x64)
        PACKAGE="rpm"
        EXT="rpm"
        TYPE="packages"
        TARGET="rpm"
        QUALIFIER="x86_64"
        ;;
......

./gradlew :distribution:$TYPE:$TARGET:assemble -Dbuild.snapshot=$SNAPSHOT
```

x64 アーキテクチャの Linux ホストで OpenSearch エンジンの `RPM` ディストリビューションをビルドする場合は、以下のコマンドで該当する Gradle タスクが実行されます。

```bash
./gradlew :distribution:packages:rpm:assemble -Dbuild.snapshot=$SNAPSHOT
```

実行が終わると、opensearch-build リポジトリのルートディレクトリにある `RPM` ディレクトリに、以下のディレクトリ構造ができます。`RPM` ディレクトリの実装について詳しく知りたい場合は、[こちらの GitHub PR](https://github.com/opensearch-project/opensearch-build/pull/1807) を参照してください。

```
opensearch-build/rpm
└── builds
    └── opensearch
        ├── core-plugins
        ├── dist
        │   └── opensearch-min-1.3.2.x86_64.rpm
        ├── manifest.yml
        └── plugins

......
```

これで `RPM` の `build` の実装は完了です。

Python のコードがコンポーネントの build.sh を呼び出して `distribution` の値を渡すので、適切な Gradle タスクが選ばれます。コンパイル後には、成果物として OpenSearch エンジンの min RPM が得られ、`assemble_workflow` に引き渡す build マニフェストが `builds/opensearch/dist/manifest.yml` に作られます。`--component` にほかのコンポーネントも指定した場合や、指定を省略してデフォルトのままにした場合は、ほかのプラグインも同様にコンパイルされ、`builds/opensearch/plugins` ディレクトリに出力されます。OpenSearch エンジンのリポジトリに含まれるプラグインは、OpenSearch エンジンのコードベースの一部なので `core-plugins` ディレクトリに出力されます。

最終製品を作るのに必要な成果物がそろったので、次のステージである `assemble_workflow` に進みましょう。

## assemble_workflow の実行方法

`build_workflow` では、`root build.sh` スクリプトと `component build.sh` スクリプトを呼び出し、これらのスクリプトが Gradle タスクを実行することで OpenSearch の成果物が生成されることを説明しました (OpenSearch Dashboards も同様ですが、Gradle ではなく Yarn を使います)。成果物を結合し、最終製品としてまとめるには、`assemble_workflow` に機能を追加する必要があります。

`build_workflow` の情報は build マニフェストの `manifest.yml` に保存されているので、以下のコマンドでその YAML ファイルを入力として渡し、assemble プロセスを開始できます。

```bash
# More parameters can be found in the README

./assemble.sh rpm/builds/opensearch/manifest.yml
```

`build_workflow` と同様に、`assemble_workflow` で新しい `distribution` パラメーターに対応するには、[src/manifests/bundle_manifest.py](https://github.com/opensearch-project/opensearch-build/pull/1659/files#diff-8b97bcb19b01a2a0ed56bf0c59749b05bc42ca477be40ac20875bc8eaed0c16d) などいくつかのファイルを変更する必要があります。

```python
self.distribution: str = data.get('distribution', None)
```

build マニフェストの `manifest.yml` にある `distribution` の値は、[src/assemble_workflow/bundle_recorder.py](https://github.com/opensearch-project/opensearch-build/pull/1659/files#diff-a742a2a190bd469d6c4b14d13560d969a43fb51389cbd5a959b1f8805ca8a4e2) が読み取ります。これにより、`assemble_workflow` の中でその値を使えるようになります。

```python
self.distribution = build.distribution
```

次に、ファイル構成を理解する必要があります。すべてがビルド関連である `build_workflow` と違い、`assemble_workflow` は bundle と dist に分かれています。「bundle」は、OpenSearch エンジンと関連プラグインをまとめたバンドルを作る、assemble 全般の機能を担います。「dist」は、ディストリビューションの種類ごとの再パッケージに固有のロジックを持ちます。bundle と dist の関係について詳しくは、[Assemble Artifacts Based on Distribution Not File Extension](https://github.com/opensearch-project/opensearch-build/pull/1659/files#diff-52d601c8af5bd5f8c66790da6f0e84de498460c18a30989e80634b33aba688c3) を参照してください。

`RPM` ディストリビューションを実装する前に、`Tar` や `Zip` といった既存のディストリビューションを扱っているコードを整理する必要があります。具体的には、[src/assemble_workflow/dist.py](https://github.com/opensearch-project/opensearch-build/pull/1659/files#diff-b6de2321e4e1b16c1d5c6a3c6c4ef51bb2a5a3473f116500a9f859e18f4c7d0a) の `from_path` 関数を削除します。この関数は、ファイルの拡張子をもとにディストリビューションの種類をハードコードで決めているためです。

```diff
You need to remove all of these old logic

- @classmethod
- def from_path(cls, name: str, path: str, min_path: str) -> 'Dist':
-     ext = os.path.splitext(path)[1]
-     if ext == ".gz":
-         return DistTar(name, path, min_path)
-     elif ext == ".zip":
-         return DistZip(name, path, min_path)
-     else:
-         raise ValueError(f'Invalid min "dist" extension in input artifacts: {ext} ({path}).')
```

続いて、ディストリビューションごとのクラスを選ぶ役割を持つ新しいファイル [src/assemble_workflow/dists.py](https://github.com/opensearch-project/opensearch-build/pull/1659/files#diff-9d09f47256a1ba3eb99c43c336833f2854a076cef3e1ed048ab2a536aa0caea3) を作成します。

```python
from assemble_workflow.dist import Dist, DistTar, DistZip

class Dists:
    DISTRIBUTIONS_MAP = {
        "tar": DistTar,
        "zip": DistZip,
    }

    @classmethod
    def create_dist(cls, name: str, path: str, min_path: str, distribution: str) -> Dist:
        if distribution is None:
            logging.info("Distribution not specified, default to tar")
            distribution = 'tar'

        return cls.DISTRIBUTIONS_MAP[distribution](name, path, min_path)
```

`DistTar` と `DistZip` は dist クラスです。これらのクラスは、各ディストリビューションを正しく組み立てて最終製品のバンドルを作るのに必要な固有のロジックを持っています。build マニフェストの `manifest.yml` から読み取った `distribution` の値に応じて、対応するクラスを返します。

同様の `DistRpm` を実装する前に、例として [DistTar クラス](https://github.com/peterzhuamazon/opensearch-build/blob/b0ac712e1ce6d10e901ab549d7335ee3b20c81b9/src/assemble_workflow/dist.py#L87-L94)を見てみましょう。

```python
class DistTar(Dist):
    def __extract__(self, dest: str) -> None:
        with tarfile.open(self.path, "r:gz") as tar:
            tar.extractall(dest)

    def __build__(self, name: str, dest: str) -> None:
        with tarfile.open(name, "w:gz") as tar:
            tar.add(self.archive_path, arcname=os.path.basename(self.archive_path))
```

`DistTar` クラスは `Dist` クラスを継承し、extract と build という 2 つの `@abstractmethod` を実装します。extract は、build ステージで作られた OpenSearch エンジンの tarball の成果物を受け取って中身を展開し、プラグインをインストールして設定を調整できる状態にします。build (`build_workflow` とは別物です) は、展開した中身を extract の後にまとめ直し、最終製品のバンドルとして新しい tarball を作り直します。`Extract` と `build` は、それぞれ `untar` と `tar`、あるいは `unzip` と `zip` に相当すると考えてかまいません。

中身を展開した後の追加の調整は、[src/run_assemble.py](https://github.com/peterzhuamazon/opensearch-build/blob/b0ac712e1ce6d10e901ab549d7335ee3b20c81b9/src/run_assemble.py#L42-L45) で行えます。このファイルは、opensearch-build リポジトリのルートディレクトリにある `assemble.sh` から呼び出されます。

```python
with Bundles.create(build_manifest, artifacts_dir, bundle_recorder, args.keep) as bundle:
    bundle.install_min()
    bundle.install_plugins()
    logging.info(f"Installed plugins: {bundle.installed_plugins}")
```

処理の流れは次のとおりです。`assemble.sh` が `run_assemble.py` を呼び出し、`run_assemble.py` が `Bundles.create` を呼び出します。`Bundles.create` は `bundle_opensearch.py` のクラスを返し、`Bundle` を継承した `BundleOpenSearch` のインスタンスが作られます。`Bundle` は内部で `Dists.create` を呼び出し、`Dists.create` が返した `DistTar` の [extract](https://github.com/peterzhuamazon/opensearch-build/blob/b0ac712e1ce6d10e901ab549d7335ee3b20c81b9/src/assemble_workflow/bundle.py#L137-L139) を呼び出します。

```python
min_dist = Dists.create_dist(min_bundle.name, min_dist_path, min_path, self.build.distribution)
logging.info(f"Extracting dist into {self.tmp_dir.name}.")
min_dist.extract(self.tmp_dir.name)
```

展開が終わると `run_assemble.py` に戻り、インストールを続けます。

```python
bundle.install_min()
bundle.install_plugins()
```

プラグインを 1 つもインストールしていない OpenSearch と OpenSearch Dashboards は、最小構成 (`minimal`) の製品という意味で `min` と呼ばれます。`bundle.install_min()` と `bundle.install_plugins()` の 2 つの呼び出しは、[builder_from_source](https://github.com/opensearch-project/opensearch-build/pull/1629/files#diff-e4f0b9f43bd4f3a5d5ca99e4ba9e7f38544f1078d2687d9ce5ae973df896e9ff) の `build()` 呼び出しと同じように動作し、内部で別のスクリプト `install.sh` を実行してインストールを完了させます。`bundle.install_min()` では [src/scripts/component/OpenSearch/install.sh](https://github.com/opensearch-project/opensearch-build/pull/1726/files#diff-18196b41230cd78d55ad94c1f4b6b54ad7c225aaa48b16495f6d4352e26e760c)、`bundle.install_plugins()` では `src/scripts/default/install.sh` が実行されます。OpenSearch と OpenSearch Dashboards はそれぞれ異なる方法でプラグインをインストールするため、通常、プラグイン用の `install.sh` は何もしません。代わりに、[bundle_opensearch.py](https://github.com/opensearch-project/opensearch-build/blob/1.3.2/src/assemble_workflow/bundle_opensearch.py) の以下の関数で呼び出しをオーバーライドします。

```python
def install_plugin(self, plugin: BuildComponent) -> None:
    tmp_path = self._copy_component(plugin, "plugins")
    cli_path = os.path.join(self.min_dist.archive_path, "bin", self.install_plugin_script)
    self._execute(f"{cli_path} install --batch file:{tmp_path}")
    super().install_plugin(plugin)
```

インストールが完了したら、`run_assemble.py` に戻って残りの以下の関数を呼び出します。

```python
bundle_recorder.write_manifest(bundle.min_dist.archive_path)
bundle.package(output_dir)
bundle_recorder.write_manifest(output_dir)
```

[bundle.package](https://github.com/peterzhuamazon/opensearch-build/blob/b0ac712e1ce6d10e901ab549d7335ee3b20c81b9/src/assemble_workflow/bundle.py#L100-L101) のロジックを確認すると、内部で `DistTar` の `build` を呼び出し、展開した中身から tarball を作っていることがわかります。

`assemble_workflow` の動作がわかったので、`RPM` 用の処理を新たに実装しましょう。`TAR` と同じように、[src/assemble_workflow/dist.py](https://github.com/opensearch-project/opensearch-build/pull/1726/files#diff-b6de2321e4e1b16c1d5c6a3c6c4ef51bb2a5a3473f116500a9f859e18f4c7d0a) に新しいクラス `DistRpm` を追加します。

```python
from assemble_workflow.bundle_rpm import BundleRpm
......

class DistRpm(Dist):

    def __extract__(self, dest: str) -> None:
        BundleRpm(self.filename, self.path, self.min_path).extract(dest)

    def __build__(self, name: str, dest: str) -> None:
        BundleRpm(self.filename, self.path, self.min_path).build(name, dest, self.archive_path)
```

[src/assemble_workflow/dists.py](https://github.com/opensearch-project/opensearch-build/pull/1726/files#diff-9d09f47256a1ba3eb99c43c336833f2854a076cef3e1ed048ab2a536aa0caea3) にも同様の変更を加えます。続いて、`RPM` 固有の bundle のコードを [src/assemble_workflow/bundle_rpm.py](https://github.com/opensearch-project/opensearch-build/pull/1726/files#diff-51ea9acc525537d3b2ac2f474be50508d751694c05ef79c611e09d937d07e774) に実装します。このファイルの処理は、`extract` と `build` の 2 つの `@abstractmethod` に分かれます。

- extract
  - OpenSearch の min 版の `.rpm` を受け取り、`rpm2cpio` を実行して `.rpm` を `.cpio` 形式に変換します。
  - `cpio -imdv` コマンドで `.rpm` の中身のファイルを展開します。
  - `bundle.install_min()` と `bundle.install_plugins()` が実行される前に、必要な設定を準備します。
- build
  - インストールが終わったら、最終ビルドに向けてディレクトリ構造を整えます。
  - `rpmbuild` を使って、リリース用の最終製品となる `.rpm` を生成します。
  - 最終製品の `.rpm` を対応するディレクトリ (`opensearch-build/rpm/dist/opensearch/`) に移動します。

`assemble_workflow` 実行後のディレクトリ構造 (ツリー) は、`build_workflow` の後のツリーとほぼ同じです。違いは、新しい成果物を含む `dist` フォルダーが追加されている点です。

```
opensearch-build/rpm
├── builds
│   └── opensearch
│       ├── core-plugins
│       ├── dist
│       │   └── opensearch-min-1.3.2.x86_64.rpm
│       ├── manifest.yml
│       └── plugins
└── dist
    └── opensearch
        ├── manifest.yml
        ├── opensearch-1.3.2-linux-x64.rpm
......
```

これで、`opensearch-build` のコードベースに `RPM` ディストリビューションの作成プロセスを実装できました。

`rpmbuild`、`.spec` ファイル、`.service` ファイル、署名について詳しくは、GitHub の [opensearch-build/scripts/pkg/](https://github.com/opensearch-project/opensearch-build/tree/1.3.2/scripts/pkg) を参照してください。

## まとめ

私たちは OpenSearch Project に新しいディストリビューションを追加することで、改善を続けています。`RPM` の追加にあわせて、コミュニティがより簡単にコードを貢献できるように、新しい構成、標準の作業手順、そして取り掛かりの入り口を整えました。たとえば現在、[Graylog](https://www.graylog.org/) と協力して、`RPM` と同様の手順で `DEB` ディストリビューションを実装しており、その [ドラフト PR](https://github.com/opensearch-project/opensearch-build/pull/2526) はレビュー中です。OpenSearch に新しいディストリビューションを追加するプロセスの改善に、ぜひ一緒に取り組んでください。
