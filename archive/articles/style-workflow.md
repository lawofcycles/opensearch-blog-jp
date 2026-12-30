---
title: "[翻訳] ドキュメント向けの新しいカスタム自動スタイルワークフロー"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "vale", "documentation", "lint"]
publication_name: "opensearch"
published: true
published_at: 2023-08-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/style-workflow/

OpenSearch Project は、[`documentation-website`](https://github.com/opensearch-project/documentation-website) リポジトリと [`project-website`](https://github.com/opensearch-project/project-website) リポジトリに新しい仕組みを導入しました。

ドキュメントとブログ記事が [OpenSearch Project Style Guidelines](https://github.com/opensearch-project/documentation-website/blob/main/STYLE_GUIDE.md) に沿っているかを確認するため、**カスタムの自動スタイルワークフロー**を作りました。このワークフローは [Vale](https://github.com/errata-ai/vale) という linter を使います。ルールとしては、スペルチェック (OpenSearch 向けにカスタマイズしたもの)、句読点、大文字・小文字の使い分け、文法、文体を実装しています。

このスタイルワークフローにより、品質保証の進め方を開発の進め方と揃えられるようになりました。どのルールを有効にするかを選べますし、ツールをコマンドラインで実行することも IDE に組み込むこともできます。この仕組みによって、高い品質基準を保ちながら、リリースサイクル中の作業時間を減らすことを目指しています。

## Vale のインストール

Vale をインストールするには、`brew install vale` を実行します。

ローカルでは次の 2 通りの方法でツールを使えます。

1. **コマンドラインから使う**。ディレクトリ全体 (`vale .`) または特定のファイル (`vale /path/to/file`) に対して Vale を実行します。Vale は次の画像のように、エラーをコマンドラインに出力します。
   ![コマンドラインでのエラー出力の例](/images/style-workflow/338bc1e00a2a.png)
2. **IDE の拡張機能として組み込む**。Vale は VS Code、IntelliJ IDEA などの JetBrains 製 IDE、Sublime、Emacs など多くの IDE に対応しています。VS Code に Vale を組み込むには、以下の手順で行います。
   - 左側のパネルで **Extensions** を選択し、**Vale VSCode** を検索します。
   - **Install** を選択し、VS Code を再起動します。

   Vale 拡張機能は、Microsoft Word と同じように、問題のある箇所に波線の下線を引きます。下線の付いたテキストにマウスカーソルを合わせると問題の内容が表示され、対応するルールも確認できます。ルールの説明には、ほとんどの場合プロジェクトのスタイルガイドの該当セクションへのリンクがあります。問題によっては **Quick Fix** を選んで自動で修正することもできます。次の画像はその例です。
   ![Vale のエラー表示の例](/images/style-workflow/1a37cbed4aa2.png)
   注意: Vale 拡張機能の表示は、ファイルを保存したときにだけ更新されます。

## レポートのレベル

スタイルワークフローには**3 段階のレポートレベル**があり、どのレベルを表示するかを選べます。

- **Error**: 誤った用法。
- **Warning**: 文法上は正しいが、スタイルガイドに沿っていない用法。
- **Suggestion**: ベストプラクティスに従っていない文体上の選択。現時点で suggestion として指摘されるのは受動態と未来時制だけです。

デフォルトでは、Vale は *error* と *warning* を報告するよう設定されています。**レポートのレベルを選ぶ**には、以下の手順で行います。

- 左側のパネルで **Extensions** を選択し、**Vale VSCode** を選択します。
- Vale VSCode 拡張機能の右下にある設定 (歯車) アイコンを選択し、**Extension settings** を選択します。
- Vale > Vale CLI: **Min Alert Level** のドロップダウンリストで、**suggestion** または他のレベルを選択します。

## 役に立つヒント

- 3 つのバッククォートの後に言語を指定したコードブロックは、チェックの対象外になります。例えば次のように書きます。

  ````markdown
  ```json
  GET _cat/aliases?v
  ```
  ````

  すべてのコードブロックで言語を指定することを推奨します。コマンドラインの操作には `bash` を使います。

  ````markdown
  ```bash
  sudo systemctl start opensearch
  ```
  ````

- ある単語がスペルミスとして指摘された場合、その単語はコード書式にすべきものかもしれません。一般に、コマンド、変数、設定にはコード書式を使います。例えば `ifnull`、`curdate`、`cluster_manager_timeout` などです。すべて大文字で書かれた値 (例えば `SELECT` や `AND`) も、基本的にはコード書式にします。

## スタイルワークフローの CI

`documentation-website` リポジトリと `project-website` リポジトリに、スタイルワークフローの CI を追加しました。この CI はすべての PR と、その PR に後から追加されるすべてのコミットに対して実行されます。そして次の画像のように、PR 内で error または warning として指摘されたテキストにコメントを付けます。

![CI によるコメントの例](/images/style-workflow/a258070d10fa.png)

この CI はマージをブロックしない設定になっていますが、コントリビューターには PR をマージする前にすべての error を修正することを求めています。

## まとめ

スタイルワークフローについて質問やフィードバックがある場合や、Vale が正しい単語を誤ってスペルミスとして指摘していると思われる場合は、[**kolchfa-aws**](https://github.com/kolchfa-aws/) または [**natebower**](https://github.com/natebower/) をタグ付けしてください。スタイル基準についての追加のガイダンスや詳しい情報は、[STYLE_GUIDE.md](https://github.com/opensearch-project/documentation-website/blob/main/STYLE_GUIDE.md) や [TERMS.md](https://github.com/opensearch-project/documentation-website/blob/main/TERMS.md) で確認できます。[OpenSearch ドキュメント](https://opensearch.org/docs/latest/)にコントリビュートしたい場合は、GitHub で気軽に issue や PR を作成してください。
