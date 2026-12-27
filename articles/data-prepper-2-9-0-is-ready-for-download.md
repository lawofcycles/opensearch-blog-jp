---
title: "[翻訳] Data Prepper 2.9.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper"]
publication_name: "opensearch"
published: true
published_at: 2024-08-29
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/data-prepper-2-9-0-is-ready-for-download/

## はじめに

Data Prepper 2.9.0 のダウンロード提供を開始しました。今回のリリースには、コア部分の改善に加え、よく使われる多くのプロセッサーの改善が含まれています。

## 式の改善

Data Prepper では、ルーティングや条件付き処理で使う条件をより細かく書けるように、式のサポートを継続して強化しています。今回のリリースでは集合演算をサポートしました。集合演算を使うと、ある値が候補となる値の集合に含まれるかどうかを判定する条件を書けます。データの送信元システムに応じてルーティング先を変えたい場合に特に便利です。

また、文字列が別の文字列で始まるかどうかを判定する `startsWith` 関数も追加しました。

## デフォルトルート

Data Prepper はバージョン 2.0 からシンクへのルーティングを提供しています。パイプラインの作成者は Data Prepper の式を使って、要件に合わせてイベントを異なるシンクに振り分けられます。ただ、既存のどのルートにも一致しないイベントをどう扱うかが課題になっていました。よく使われていた解決策は、他のルートの条件を反転させたルートを作る方法です。しかしこの方法では他の条件をコピーして反転させる必要があり、書くのが難しいうえに、保守するのはさらに大変でした。

Data Prepper は `_default` という特別なルートをサポートするようになりました。このルートをシンクに指定しておくと、他のどのルートにも一致しないイベントを、任意のデフォルトのシンクに送れます。

たとえば、フロントエンドとバックエンドのイベントを別々のシンクに振り分ける単純なケースを考えます。この 2 種類のイベント用にシンクを 2 つ定義し、ルートを定義すれば振り分けられます。では、どちらにも一致しないイベントを受け取った場合はどうなるでしょうか。以下のパイプラインの例では、frontend と backend のどちらのルートにも一致しないイベントを処理する方法を示します。

```yaml
routes:
  - frontend: '/service == "front-end"`
  - backend: '/service == "back-end"`
sink:
 - opensearch:
      routes:
         - front-end
 - opensearch:
      routes:
         - back-end
  - opensearch:
       routes:
          - _default
```

## パフォーマンス

Data Prepper のメンテナーは、Data Prepper のパフォーマンス改善に取り組んできました。今回のリリースには、多くのプロセッサーの処理を高速化する内部的な改善が含まれています。この改善を得るには、バージョンを更新するだけで済みます。

Data Prepper 2.9 では、メモリ不足エラーやサーキットブレーカーの発動を減らすのに役立つ新機能も提供しています。多くのパイプラインでは、文字列で格納された元データを抽出して構造化データに変換します。`grok` や `parse_json` がその例です。これらのプロセッサーを使うと、処理する各イベントのサイズは 2 倍以上になります。メモリ使用量の大半はシステム内を流れるイベントが占めるので、必要なメモリ量が大きく増えます。

パイプラインの作成者の多くは、これらのプロセッサーを使った後、2 つ目のプロセッサーで元データを削除しているでしょう。元の文字列をシンクに保存する必要がない場合、これは良い方法です。ただし、この方法では必要なタイミングで文字列のメモリがガベージコレクションの対象になるとは限りません。Data Prepper のパイプラインがデータをバッチ単位で処理するためです。バッチがパイプラインを進む間、あるプロセッサーでメモリ使用量が増え、次のプロセッサーで減らそうとします。メモリの増加がバッチ単位で起こるので、Data Prepper は元データの削除を始める前に何千ものイベントを展開している可能性があります。

以下のパイプラインの例では、`grok` を実行した後に `delete_entries` を実行しています。`batch_size` に 100,000 を設定しているので、Data Prepper はメッセージを削除する前に 100,000 件のイベントを展開します。

```yaml
my-pipeline:
  buffer:
    bounded_blocking:
      batch_size: 100000
  processor:
    - grok:
        match:
          message: ["..."]
    - delete_entries:
        with_keys: ["message"]
```

このメモリ使用量の問題に対処するため、`grok` や `parse_json` を含む一部のプロセッサーに `delete_source` フラグを追加しました。

先ほどの例にこのフラグを使うと、パイプラインが簡潔になり、プロセッサー間で使われるメモリ量も減らせます。

```yaml
my-pipeline:
  buffer:
    bounded_blocking:
      batch_size: 100000
  processor:
    - grok:
        match:
          message: ["..."]
        delete_source: true
```

別のプロセッサーで元データを削除しているパイプラインがあれば、`delete_source` を使うように設定を変更して、全体のメモリ使用量を改善してください。

## 使い始めるには

- Data Prepper をダウンロードするには、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページにアクセスしてください。
- Data Prepper の使い始め方については、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.10 やその他のリリースで進行中の作業については、[Data Prepper のロードマップ](https://github.com/orgs/opensearch-project/projects/221)を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下のコミュニティメンバーに感謝します。

- [chenqi0805](https://github.com/chenqi0805) — Qi Chen
- [danhli](https://github.com/danhli) — Daniel Li
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [dlvenable](https://github.com/dlvenable) — David Venable
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [ivan-tse](https://github.com/ivan-tse) — Ivan Tse
- [jayeshjeh](https://github.com/jayeshjeh) — Jayesh Parmar
- [joelmarty](https://github.com/joelmarty) — Joël Marty
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [mishavay-aws](https://github.com/mishavay-aws)
- [oeyh](https://github.com/oeyh) — Hai Yan
- [san81](https://github.com/san81) — Santhosh Gandhe
- [sb2k16](https://github.com/sb2k16) — Souvik Bose
- [shenkw1](https://github.com/shenkw1) — Katherine Shen
- [srikanthjg](https://github.com/srikanthjg) — Srikanth Govindarajan
- [timo-mue](https://github.com/timo-mue)
