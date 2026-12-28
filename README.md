# OpenSearch Blog Japanese Translation

OpenSearch Project Blog の記事を日本語に翻訳して Zenn に公開するツール。

## Publication

https://zenn.dev/opensearch

## 公開モデル

- Zenn のデプロイ対象ブランチは `main`
- **公開済みの記事・画像は main に残し続ける。削除しない**。Zenn はデプロイ対象ブランチからファイルが消えると、そのライブ記事の画像も削除する（内容が同じ既存記事の再 push は no-op なので、残しておいても害はない）
- 新記事は追加するだけ
- Code Defender の push ブロックは `lib/git.py` の push が `core.hooksPath=/dev/null` で自動回避する

## セットアップ

### 必要なツール

- [Kiro CLI](https://kiro.dev/)
- Python 3.10+
- Node.js (npm)
- git
- gh (GitHub CLI)
- yt-dlp (セッション記事用)
- ffmpeg (セッション記事用)

### 認証

GitHub CLI でログイン済みであること（`gh auth login`）。MCP サーバーが `gh auth token` でトークンを取得します。

## 使い方

### オーケストレーター（推奨）

Kiro CLI の orchestrator エージェントがワークフロー全体を管理します。

```bash
kiro-cli chat --agent orchestrator
```

翻訳する記事の URL またはセッション動画の URL を伝えるだけで、取得→翻訳→レビュー→修正→公開まで自動で実行します。

### 全自動実行 (未翻訳記事の一括翻訳・毎日の新着チェック)

```bash
python scripts/auto.py --dry-run          # 未翻訳記事の一覧 (新しい順)
python scripts/auto.py --jobs 3           # 未翻訳記事を全部翻訳。最後にまとめて push
python scripts/release.py                 # main の未 push の commit をまとめて push
python scripts/auto.py --limit 3          # 新しい順に 3 件だけ
python scripts/auto.py -u <URL> ...       # 指定した記事だけ
scripts/daily.sh                          # 毎日のジョブ用。ログは work/_daily.log
```

- 未翻訳の判定: `https://opensearch.org/post-sitemap.xml` の `/blog/` 記事のうち、`data/translated_sources.json` (元記事キー → slug の台帳) にも `articles/*.md` の元 URL 行にも無いもの。キーは URL の最後のパス要素なので、旧 URL (`/blog/technical-post/2023/06/foo/`) と現 URL (`/blog/foo/`) が一致する
- 台帳は git 履歴の全記事と、別リポジトリから公開された Zenn 記事 (tkykenmt さん分) から作った。`scripts/publish.py` が公開時に追記してコミットする。翻訳しない記事は `data/skip_sources.txt` に URL を 1 行ずつ書く
- 1 記事の流れ: fetch → translator → (画像の Zenn 対応) → check → reviewer (`review.md` 最終行 `VERDICT: PASS|FIX`) → fixer (最大 2 回) → publish。エージェントは `kiro-cli chat --no-interactive --agent <name> --trust-all-tools` で動く。ログは `work/<slug>/agent-*.log`、全体ログは `work/_auto.log`
- 公開日: `scripts/fetch.py` が元記事の `datePublished` を checkpoint に保存し、`scripts/publish.py` が front matter の `published_at` をその日付で上書きする (LLM の出力に任せない)
- 画像の数: Zenn は `images/` 全体で 1000 ファイルを超えるとデプロイを中断し、どの記事も出なくなる。`scripts/fetch.py` はページ内の全 `<img>` (ロゴや著者写真を含む) を落とすので、`scripts/publish.py` は記事が参照する画像だけを `images/` にコピーする。上限に近づいたら Zenn のお問い合わせフォームで緩和を申請する
- 画像: Zenn は PNG / JPEG / GIF / WebP の 3MB までしか受け付けない。3MB を超える静止画は ffmpeg で JPEG に縮め、それでも無理なもの (SVG、大きい GIF) は元 URL を直接参照する
- 公開の上限: Zenn は直近 24 時間の投稿数に上限がある ([FAQ](https://zenn.dev/faq/rate-limit))。上限を超えて push した記事は Zenn のデプロイで飛ばされ、ファイルが再び変わるまで 404 のままになる。2026-12-27 には 1 時間で約 50 件 push し、公開されたのは 15 件だった
- `scripts/auto.py` は翻訳した記事を 1 件ずつ main に commit だけして、実行の最後に `scripts/release.py` で 1 回にまとめて push する
- 上限で止まった記事 (main にあるが Zenn で 404) は、Zenn のダッシュボードの再デプロイ機能で人が出す。スクリプトから再 push やファイルの書き換えで出し直さない
- 同時実行: `work/.auto.lock` で 1 プロセスだけ動く。公開 (commit / push) は `work/.publish.lock` で直列化する
- 失敗した記事は checkpoint の `attempts` が 2 になると以後スキップする。やり直すときは `work/<slug>/checkpoint.json` の `attempts` を消す
- opensearch.org と Zenn の API は短時間に多く叩くと 429 を返す。取得は `lib/sources.http_get` がバックオフして再試行し、公開日は `work/_dates.json` にキャッシュする。Zenn API を並列で叩かない

### 手動実行

個別のスクリプトを手動で実行することもできます。

#### Blog 翻訳

```bash
# 1. 記事を取得
python scripts/fetch.py -u https://opensearch.org/blog/some-article/

# 2. 翻訳（Kiro translator エージェント）
kiro-cli chat --agent translator

# 3. 自動チェック
python scripts/check.py --slug <slug>

# 4. AI レビュー（Kiro reviewer エージェント）
kiro-cli chat --agent reviewer

# 5. 修正（必要な場合、Kiro fixer エージェント）
kiro-cli chat --agent fixer

# 6. 公開（main に直接 commit & push。Zenn が main からデプロイ）
python scripts/publish.py --slug <slug>

# 7. 公開確認
#    https://zenn.dev/opensearch/articles/<slug>
```

#### セッション記事

```bash
# 1. 動画から素材を取得
python session.py --urls https://www.youtube.com/watch?v=xxx

# 2. 記事作成（Kiro session-writer エージェント）
kiro-cli chat --agent session-writer

# 3〜7. Blog 翻訳と同じ
```

#### 作業状況の確認

```bash
python scripts/status.py           # 一覧
python scripts/status.py --slug <slug>  # 詳細
```

## ディレクトリ構成

```
opensearch-blog-jp/
├── scripts/              # ワークフロー用スクリプト
│   ├── fetch.py          # 記事取得・画像DL
│   ├── check.py          # 自動チェック
│   ├── publish.py        # ファイルコピー・commit・push
│   └── status.py         # 作業状況確認
├── lib/                  # 共通ライブラリ
├── work/                 # 作業ディレクトリ（.gitignore）
├── articles/             # Zenn 記事
├── images/               # Zenn 画像
├── session.py            # セッション素材取得
└── .kiro/
    ├── agents/           # エージェント設定
    ├── prompts/          # プロンプトファイル
    └── skills/           # SKILL ドキュメント
```

## エージェント

| エージェント | 用途 | 実行方法 |
|-------------|------|---------|
| orchestrator | ワークフロー全体の管理 | `kiro-cli chat --agent orchestrator` |
| translator | Blog 翻訳 | orchestrator の sub-agent |
| reviewer | AI レビュー | orchestrator の sub-agent |
| fixer | レビュー指摘の修正 | orchestrator の sub-agent |
| session-writer | セッション記事作成 | orchestrator の sub-agent |
| dev | ツール自体の開発・改善 | `kiro-cli chat --agent dev` |

## ローカルプレビュー

```bash
npm install
npx zenn preview
```

## Contributing

翻訳リクエストは [Issues](../../issues) から。
