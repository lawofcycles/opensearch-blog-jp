---
title: "[翻訳] OpenSearch と Amazon Nova Multimodal Embeddings で画像や動画を説明文から検索する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vectorsearch", "aws", "bedrock", "multimodal"]
publication_name: "opensearch"
published: true
published_at: 2026-12-22
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/search-images-and-video-by-description-using-amazon-nova-multimodal-embeddings-in-opensearch/

:::message
**TL;DR**: OpenSearch は Amazon Nova Multimodal Embeddings モデルに対応しています。このモデルはテキスト、画像、動画、音声を同じベクトル空間に配置するので、キャプションやタグがなくても、メディアに写っている内容を言葉で説明するだけで目的のメディアを探せます。セットアップには、セマンティック検索で使い慣れた取り込みパイプラインと `neural` クエリをそのまま使います。最良の結果を得るには、`VIDEO_RETRIEVAL` などの検索用の埋め込み用途 (embedding purpose) を指定したクエリ用モデルを別途登録してください。OpenSearch 3.3 以降で利用できます。
:::

OpenSearch は Amazon Bedrock 上の Amazon Nova Multimodal Embeddings モデルに対応しています。Nova Multimodal Embeddings モデルは、テキスト、ドキュメント画像、画像、動画、音声を 1 つのセマンティック空間に埋め込みます。どの種類のコンテンツも同じベクトル空間を共有するので、テキストの説明文を動画や画像と直接比較できます。そのため、キャプションやタグなどのテキストが付いていないメディアでも、内容をもとに検索できます。

これまで OpenSearch のマルチモーダル検索が対象としていたのはテキストと画像でした。Nova Multimodal Embeddings モデルでは動画と音声も扱えるようになり、セマンティック検索と同じ取り込みパイプラインと `neural` クエリでインデックス作成と検索ができます。

本記事では、小規模なストックメディアのライブラリから、必要な内容を説明するだけで目的のファイルを探す方法を紹介します。

## ストック映像を説明文で検索する

この例では、Pexels と Unsplash のロイヤリティフリーのファイル 9 件を格納したインデックスを作成しました。内訳は短い動画 4 本 (日の出の熱気球、夜の花火、浜辺の波、夜の交通) と画像 5 枚 (熱気球の写真 2 枚、飾り付けされた木、浜辺、夜の無人の通り) です。各ドキュメントに保存するのは、ファイル名と、Nova Multimodal Embeddings モデルがメディアから生成した埋め込みだけです。説明文やタグは持たないので、検索結果はすべて動画や画像の内容だけをもとに決まります。各ファイルへのリンクは [メディアの出典](https://github.com/opensearch-project/project-website/pull/4288/changes#media-sources) を参照してください。

セットアップでは、モダリティごとに Nova Multimodal Embeddings モデルを 1 つずつ用意し、メディアのフィールドごとに `text_embedding` プロセッサを 1 つずつ含む取り込みパイプラインを作成します。

```json
PUT /_ingest/pipeline/stock-media-pipeline
{
  "processors": [
    { "text_embedding": { "model_id": "your_video_model_id", "field_map": { "video": "video_embedding" } } },
    { "text_embedding": { "model_id": "your_image_model_id", "field_map": { "image": "image_embedding" } } },
    { "remove": { "field": ["video", "image"], "ignore_missing": true } }
  ]
}
```

Base64 エンコードした `video` フィールドまたは `image` フィールドを含むドキュメントをインデックスすると、パイプラインが埋め込みを生成し、元のメディアを削除します。モデルのコネクタやインデックスマッピングを含むセットアップ全体は [Multimodal search using Amazon Nova Multimodal Embeddings](https://docs.opensearch.org/latest/tutorials/vector-search/semantic-search/multimodal-search-nova/) を参照してください。

### テキストで動画を検索する

以下のクエリは、テキストの説明文を使って動画の埋め込みを検索します。`model_id` には、動画検索用に設定したテキストのクエリ用モデルの ID を指定します。

```json
GET /stock-media/_search
{
  "size": 3,
  "_source": ["file"],
  "query": {
    "neural": {
      "video_embedding": {
        "query_text": "fireworks lighting up the night sky",
        "model_id": "your_text_to_video_query_model_id",
        "k": 3
      }
    }
  }
}
```

このクエリは動画の埋め込みだけを検索するので、内容を表すファイル名はランキングに影響しません。最上位には花火の動画が返ります。

```json
"hits": [
  { "_id": "fireworks_night", "_score": 0.50169575, "_source": { "file": "fireworks_night.mp4" } },
  { "_id": "night_traffic_aerial", "_score": 0.38513654, "_source": { "file": "night_traffic_aerial.mp4" } },
  { "_id": "balloons_sunrise", "_score": 0.38390508, "_source": { "file": "balloons_sunrise.mp4" } }
]
```

### テキストで画像を検索する

画像も同じ方法で検索できます。`image_embedding` フィールドを「hot air balloon in the sky」(空に浮かぶ熱気球) で検索すると、熱気球の写真 2 枚が上位 2 件に返ります。「a quiet road at night」(夜の静かな道) で検索すると、無人の通りの写真が最初に返ります。テキストの代わりに画像、動画、音声ファイルで検索するには、Base64 エンコードしたファイルを `query_text` に渡し、そのモダリティ用のクエリ用モデルを使います。

## 埋め込み用途の選び方

Nova Multimodal Embeddings モデルへの各リクエストには、埋め込みの使い道を指定する埋め込み用途 (`embeddingPurpose`) を含めます。検索の場合、`GENERIC_INDEX` はインデックス作成向けに最適化された埋め込みを生成します。各検索用の用途は、特定の種類のコンテンツを検索するクエリ向けに最適化された埋め込みを生成します。

| コンテンツ | 埋め込み用途 |
| :--- | :--- |
| インデックスするコンテンツ (モダリティを問わない) | `GENERIC_INDEX` |
| テキストを検索するクエリ | `TEXT_RETRIEVAL` |
| 画像を検索するクエリ | `IMAGE_RETRIEVAL` |
| ドキュメント画像を検索するクエリ | `DOCUMENT_RETRIEVAL` |
| 動画を検索するクエリ | `VIDEO_RETRIEVAL` |
| 音声を検索するクエリ | `AUDIO_RETRIEVAL` |
| 複数のモダリティが混在するフィールドを検索するクエリ | `GENERIC_RETRIEVAL` |

`neural` クエリは、モデルのコネクタに設定されたパラメータでモデルを呼び出すので、リクエストごとに用途を変えることはできません。クエリで検索用の用途を使うには、`embeddingPurpose` 以外のコネクタ設定が同じクエリ用モデルを別途登録します。先ほどの例の `your_text_to_video_query_model_id` は、`VIDEO_RETRIEVAL` を使うテキストモデルです。

統合コネクタ (unified connector、OpenSearch 3.5 以降) はすべてのリクエストで `GENERIC_INDEX` を使うので、この場合も検索用の用途ごとにクエリ用モデルを別途用意する必要があります。統合コネクタを使うモデルはすべての種類のコンテンツを受け付けるので、クエリ用モデルは用途ごとに 1 つあれば足ります。たとえば `VIDEO_RETRIEVAL` のモデル 1 つで、テキストのクエリでも画像のクエリでも動画の埋め込みを検索できます。

9 件のファイルを使って、クエリ用モデルとインデックス用モデルを比較しました。どちらのモデルでも、すべてのクエリで正しいファイルが最上位に返りました。一方で、正解と次点のスコア差は、クエリ用モデルのほうが一貫して大きくなりました。花火のクエリでは、上位 2 件のスコアが `VIDEO_RETRIEVAL` では 0.502 と 0.385、`GENERIC_INDEX` では 0.426 と 0.375 でした。この規模のライブラリでは、インデックス用モデルをクエリに流用しても上位の結果は変わりませんでした。似た内容のコンテンツが多い大規模なライブラリでは、スコア差が大きいほうが、僅差の候補を区別しやすくなる可能性があります。

## 要件と制限事項

OpenSearch で Nova Multimodal Embeddings モデルを設定するときは、以下の点に注意してください。

- **コネクタの選択肢**: OpenSearch 3.5 以降では、統合コネクタを 1 つだけ使う構成にできます。取り込みパイプラインと `neural` クエリでは、統合コネクタは入力値を包む JSON (`{"image": "<Base64-encoded image>"}` など) からコンテンツの種類を判定し、それ以外の値はテキストとして扱います。それより前のバージョンでは、使うモダリティごとにコネクタを作成します。本記事の例では、モダリティごとのコネクタを使っています。
- **メディアのクエリには `query_text` を使う**: モダリティごとのコネクタは `query_image` フィールドに対応していません。代わりに、Base64 エンコードしたメディアを `query_text` に渡してください。
- **コネクタごとに形式は 1 つ**: 各コネクタには、画像、動画、音声の形式を 1 つずつ指定します。メディアを 1 つの形式に変換するか、形式ごとにモデルを作成してください。
- **入力の上限**: 同期リクエストで受け付けるのは、最大 30 秒の動画または音声と、Base64 エンコード後で最大 25 MB のインラインコンテンツです。それより長いファイルは、取り込み前に分割してください。
- **バージョン**: Nova Multimodal Embeddings モデルは、OpenSearch 3.3 以降と Amazon OpenSearch Service 2.17 以降で利用できます。Amazon OpenSearch Service では、`audio_embedding` 前処理関数を使うにはバージョン 3.3 以降が必要です。それより前のバージョンについては [Using Amazon OpenSearch Service](https://docs.opensearch.org/latest/tutorials/vector-search/semantic-search/multimodal-search-nova/#using-amazon-opensearch-service) を参照してください。

## 次のステップ

- Nova Multimodal Embeddings モデルを使ったマルチモーダル検索の設定方法 (オプションの検索拡張生成 (RAG) を含む) は、[Multimodal search using Amazon Nova Multimodal Embeddings](https://docs.opensearch.org/latest/tutorials/vector-search/semantic-search/multimodal-search-nova/) を参照してください。
- 統合コネクタを含むコネクタの選択肢の詳細は、[Nova Multimodal Embeddings connector blueprint](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_nova_multimodal_model_blueprint.md) を参照してください。
- 埋め込み用途と入力の上限の詳細は、[Nova Multimodal Embeddings request schema](https://docs.aws.amazon.com/nova/latest/userguide/embeddings-schema.html) を参照してください。

## メディアの出典

浜辺の波と夜の交通の動画は、Nova Multimodal Embeddings モデルの入力の上限に収まるよう低い解像度で再エンコードしました。夜の交通の動画は 15 秒に切り詰め、熱気球の写真 2 枚はトリミングしています。この例では、以下のロイヤリティフリーのメディアを使用しました。

- Pexels の動画: [日の出の熱気球](https://www.pexels.com/video/39738136/)、[花火](https://www.pexels.com/video/17735952/)、[浜辺の波](https://www.pexels.com/video/26845906/)、[夜の交通](https://www.pexels.com/video/11372816/)
- Unsplash の写真: [虹色の熱気球](https://unsplash.com/photos/z0uSs-Q1EkI)、[夜明けの熱気球](https://unsplash.com/photos/zhEk0x9OOhw)、[飾り付けされた木](https://unsplash.com/photos/c2y_W3vx_wU)、[浜辺](https://unsplash.com/photos/vrAAqkEBbMM)、[夜の無人の通り](https://unsplash.com/photos/8I-gdwRMw_M)

フィードバックや質問は [OpenSearch フォーラム](https://forum.opensearch.org/) にお寄せください。
