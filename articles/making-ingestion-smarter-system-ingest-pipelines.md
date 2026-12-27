---
title: "[翻訳] OpenSearch の system ingest pipeline でインジェストを賢くする"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "ingestpipeline", "plugin", "java"]
publication_name: "opensearch"
published: true
published_at: 2025-07-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/making-ingestion-smarter-system-ingest-pipelines-in-opensearch/

OpenSearch 3.1 では、プラグイン開発者向けの新機能として system ingest pipeline が導入されました。インデックスマッピング内のフィールドやパラメータに応じて実行される system ingest processor を定義しておくと、インジェスト時にドキュメントを自動で処理できます。これにより、ユーザーに ingest pipeline を手動で設定してもらわなくても、処理ロジックをプラグインに直接組み込めます。

これまでは、カスタムの ingest processor を作っても、パイプラインの設定と管理はユーザー自身が行う必要がありました。system ingest pipeline を使えばその負担をプラグイン側が引き受けるので、ユーザーは追加の設定なしで機能を使い始められ、設定の複雑さも減ります。

## system ingest pipeline と通常の ingest pipeline の違い

OpenSearch では、通常の ingest pipeline は [Ingest Pipeline API](https://docs.opensearch.org/docs/latest/ingest-pipelines/create-ingest/) で定義します。ユーザーはパイプラインを手動で設定し、インデックス設定か各インデックスリクエストでそのパイプラインを指定する必要があります。

system ingest pipeline も、ドキュメントのインジェスト時に 1 つ以上のプロセッサを適用する点は同じです。ただし、ユーザーが設定するものではありません。インデックスマッピングと、プラグインで登録した system ingest processor のファクトリーをもとに、OpenSearch がパイプラインを自動で生成します。

以下の表に、OpenSearch の通常の ingest pipeline と system ingest pipeline の主な違いを示します。

| パイプラインの種類 | 定義方法 | 実行のきっかけ | 無効化の方法 |
|---|---|---|---|
| **通常の ingest pipeline** | ユーザーが Ingest Pipeline API で手動定義する | インデックス設定で (default または final として) 指定するか、インデックスリクエストのパラメータで渡す | インデックス設定やインデックスリクエストからパイプラインへの参照を外す |
| **system ingest pipeline** | インデックスマッピングとプラグインが登録したプロセッサファクトリーをもとに OpenSearch が自動生成する | プロセッサファクトリーが認識するフィールドやパラメータがインデックスマッピングに含まれていると自動で実行される | クラスタ設定 `cluster.ingest.system_pipeline_enabled` を `false` にする |

## 仕組み

OpenSearch はドキュメントのインデックスリクエストを受け取ると、どの ingest pipeline を適用するかを決定します。OpenSearch 3.1 からは、この処理の中で、対象インデックスのインデックスマッピングをもとに system ingest pipeline も決定するようになりました。

system ingest pipeline を使うには、system ingest processor とそのファクトリーを登録する必要があります。ファクトリーはインデックスマッピングを評価し、プロセッサを作成するかどうかを判断します。作成する場合、そのプロセッサは自動生成される system ingest pipeline に追加されます。

以下の図に、インデックスリクエストに対して OpenSearch が ingest pipeline を決定する流れを示します。

![ingest pipeline の決定の流れ](/images/making-ingestion-smarter-system-ingest-pipelines/fd7151ffd9b5.png)

### パイプラインの実行と更新時の挙動

性能を上げるため、OpenSearch は生成した system ingest pipeline をインデックスごとにキャッシュします。このキャッシュはインデックスマッピングが変わると自動で無効化されるので、パイプラインは常に最新のマッピングと一致します。

ドキュメントのインデックス時、OpenSearch は適用対象のパイプラインをすべて順番に実行します。system ingest pipeline は常に default パイプラインと final パイプラインの後に実行されます。

### ingest pipeline と更新操作

OpenSearch では、[単一の更新](https://docs.opensearch.org/docs/latest/api-reference/document-apis/update-document/)と[一括 (bulk) 更新](https://docs.opensearch.org/docs/latest/api-reference/document-apis/bulk/)のどちらでも既存ドキュメントを更新できます。こうした更新には通常、変更したいフィールドだけを含む部分ドキュメントを指定します。

更新操作と ingest pipeline の関係は以下のとおりです。

- 単一の更新では、default パイプラインと final パイプラインが常に実行されます。
- bulk 更新では、デフォルトでは部分ドキュメントに対してどの ingest pipeline も実行されません。ただし、以下の例外があります。
  - `doc_as_upsert` が `true` の場合、部分ドキュメントに対して default パイプラインと final パイプラインが実行されます。
  - `upsert` ドキュメントを指定した場合、そのドキュメントに対して ingest pipeline が実行されます。

この挙動をより柔軟に設定できるようにする改善が、[こちらの提案](https://github.com/opensearch-project/OpenSearch/issues/17742)で議論されています。

system ingest pipeline の挙動は異なります。単一の更新と bulk 更新を含むすべての更新操作に常に適用されます。そのため、ドキュメントを最初にインデックスした後に更新が発生しても、system processor は派生フィールドを維持したり再生成したりできます。たとえば、OpenSearch 3.1 で Neural Search プラグインに導入された `system_ingest_processor_semantic_field` プロセッサは、system pipeline を使ってインジェスト時にテキスト埋め込みを生成し、元のフィールドが更新されると埋め込みを自動で再生成します。

プラグイン開発者は、system ingest processor が部分ドキュメントを正しく処理できるようにし、ユニットテストと統合テストに更新のシナリオを含めてください。そうしないと、更新を処理するときにプロセッサが失敗する可能性があります。

## カスタムの system ingest processor を作る

カスタムの system ingest processor を作成して登録すると、system ingest pipeline を拡張できます。カスタムの system ingest processor は以下の手順で作成します。

1. **system ingest processor を作成する**: **AbstractBatchingSystemProcessor** を継承した system ingest processor クラスを作成し、受け取ったドキュメントを変換するロジックを定義します。
2. **system ingest processor のファクトリーを作成する**: **SystemIngestProcessor.Factory** を継承したファクトリーを実装します。このファクトリーは、インデックスマッピングをもとにプロセッサを適用するかどうかを判断します。
3. **プロセッサのファクトリーを登録する**: プラグインで `getSystemIngestProcessorFactories()` メソッドをオーバーライドしてファクトリーを登録します。

以下に、プラグインで system ingest processor を作成して登録する実装の全体を示します。

### ステップ 1: system ingest processor を作成する

```java
/**
 * This system ingest processor will add a field to the ingest doc.
 */
public class ExampleSystemIngestProcessor extends AbstractBatchingSystemProcessor {

    /**
     * The type of the processor.
     */
    public static final String TYPE = "example_system_ingest_processor";

    /**
     * Constructs a new ExampleSystemIngestProcessor
     * @param tag tag of the processor
     * @param description description of the processor
     * @param batchSize batch size which is used to control each batch how many docs the processor can process
     */
    protected ExampleSystemIngestProcessor(String tag, String description, int batchSize) {
        super(tag, description, batchSize);
    }

    @Override
    protected void subBatchExecute(List<IngestDocumentWrapper> ingestDocumentWrappers, Consumer<List<IngestDocumentWrapper>> handler) {
        // Add your logic to batch process the docs
        handler.accept(ingestDocumentWrappers);
    }

    @Override
    public void execute(IngestDocument ingestDocument, BiConsumer<IngestDocument, Exception> handler) {
        super.execute(ingestDocument, handler);
    }

    @Override
    public IngestDocument execute(IngestDocument ingestDocument) {
        // Add your logic to process the doc
        return ingestDocument;
    }

    @Override
    public String getType() {
        return TYPE;
    }
}
```

### ステップ 2: system ingest processor のファクトリーを作成する

```java
/**
 * A factory to create the example system ingest processor
 */
public class ExampleSystemIngestProcessorFactory extends AbstractBatchingSystemProcessor.Factory {
    /**
     * The type of the factory.
     */
    public static final String TYPE = "example_system_ingest_processor_factory";
    /**
     * A default batch size.
     */
    private static final int DEFAULT_BATCH_SIZE = 10;

    /**
     * Constructs a new ExampleSystemIngestProcessorFactory
     */
    protected ExampleSystemIngestProcessorFactory() {
        super(TYPE);
    }

    @SuppressWarnings("unchecked")
    @Override
    protected AbstractBatchingSystemProcessor newProcessor(String tag, String description, Map<String, Object> config) {
        // Currently we only support index mapping data but in future we can support
        // using more info to control your system ingest processor
        final List<Map<String, Object>> mappings = new ArrayList<>();
        final Object mappingFromIndex = config.get(INDEX_MAPPINGS);
        final Object mappingFromTemplates = config.get(INDEX_TEMPLATE_MAPPINGS);
        if (mappingFromTemplates instanceof List) {
            mappings.addAll((List<Map<String, Object>>) mappingFromTemplates);
        }
        if (mappingFromIndex instanceof Map) {
            mappings.add((Map<String, Object>) mappingFromIndex);
        }

        // If no config we are not able to create a processor so simply return a null to show no processor created
        if (mappings.isEmpty()) {
            return null;
        }
        
        // Add your logic to decide if we should create the system processor
        // and how to create it
        return new ExampleSystemIngestProcessor(tag, description, DEFAULT_BATCH_SIZE)
    }
}
```

### ステップ 3: プロセッサのファクトリーを登録する

```java
/**
 * Example plugin that implements a custom system ingest processor.
 */
public class ExampleSystemIngestProcessorPlugin extends Plugin implements IngestPlugin {
   /**
    * Constructs a new ExampleSystemIngestProcessorPlugin
    */
   public ExampleSystemIngestProcessorPlugin() {}

   @Override
   public Map<String, Processor.Factory> getSystemIngestProcessors(Processor.Parameters parameters) {
      return Map.of(ExampleSystemIngestProcessorFactory.TYPE, new ExampleSystemIngestProcessorFactory());
   }
}
```

## まとめ

system ingest pipeline は、インデックスマッピングと登録済みのプロセッサファクトリーをもとにパイプラインを自動生成し、ドキュメント処理を簡単にします。手動での設定が不要になり、Neural Search プラグインによる埋め込みの生成のようなカスタムロジックが、インジェスト時に毎回同じように実行されます。通常のパイプラインと違って部分更新にも適用されるので、機械学習や検索のユースケースで特に役立ちます。

## 今後の予定

OpenSearch 3.1 で導入した基盤をもとに、system ingest pipeline をより柔軟にし、開発者向けのツールを充実させる改善を計画しています。現在、以下の改善を議論しています。

- [実行条件の設定](https://github.com/opensearch-project/OpenSearch/issues/17742): パイプラインを実行するタイミングを指定できるようにします。たとえば、作成、更新、ドキュメント全体の置き換えのいずれかの操作に限って実行するといった指定です。
- [シミュレーションのサポート](https://github.com/opensearch-project/OpenSearch/issues/18252): サンプルドキュメントに対してパイプラインの実行をシミュレートできるようにします。開発中の挙動の検証や問題の切り分けに使えます。
- [system ingest pipeline 用の Explain API](https://github.com/opensearch-project/OpenSearch/issues/18253): インデックスに対して生成されたパイプラインを、プロセッサの詳細や、そのプロセッサの提供元のプラグインやファクトリーを含めて確認できるようにします。インジェスト時にドキュメントがどう変換されるかを把握するのに役立ちます。
