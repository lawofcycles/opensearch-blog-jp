#!/usr/bin/env python3
"""Translate and publish every untranslated OpenSearch blog post, headless.

For each post: fetch -> translator -> check -> reviewer -> (fixer -> check)* ->
publish. Agents run through `kiro-cli chat --no-interactive`. The article's
published_at is forced to the original post's date (scripts/publish.py).

Usage:
  python scripts/auto.py                 # all untranslated posts, newest first
  python scripts/auto.py --limit 5       # at most 5 posts
  python scripts/auto.py --jobs 4        # 4 posts in parallel
  python scripts/auto.py --dry-run       # only list what would be translated
  python scripts/auto.py -u <URL> ...    # specific posts

Only one run at a time (work/.auto.lock). Publishing is serialized
(work/.publish.lock) because it commits and pushes on main.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import argparse
import concurrent.futures as cf
import fcntl
import json
import os
import re
import subprocess
import time
from datetime import datetime

os.chdir(ROOT)

from lib.sources import untranslated_urls, published_date, blog_key, http_get
from lib.state import load_checkpoint, save_checkpoint, get_work_dir
from lib.image import normalize_for_zenn

AGENT_TIMEOUT = 45 * 60
MAX_FIX_ROUNDS = 2
MAX_ATTEMPTS = 2
LOG = ROOT / "work" / "_auto.log"
PY = sys.executable

COMMON = (
    "作業ディレクトリはこのリポジトリのルート。git の操作、GitHub Issue の作成、"
    "scripts/publish.py の実行はしない。指定されたファイル以外は書き換えない。"
)


def log(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def run(cmd, logfile=None, timeout=None):
    out = open(logfile, "a") if logfile else subprocess.PIPE
    try:
        p = subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT, text=True,
                           timeout=timeout, cwd=ROOT)
    finally:
        if logfile:
            out.close()
    return p


def agent(name, prompt, slug):
    logfile = get_work_dir(slug) / f"agent-{name}.log"
    with open(logfile, "a") as f:
        f.write(f"\n===== {datetime.now().isoformat()} {name}\n{prompt}\n=====\n")
    p = run(["kiro-cli", "chat", "--no-interactive", "--agent", name,
             "--trust-all-tools", prompt], logfile, AGENT_TIMEOUT)
    if p.returncode != 0:
        raise RuntimeError(f"{name} exited {p.returncode} (see {logfile})")


def check(slug) -> int:
    run([PY, "scripts/check.py", "--slug", slug])
    return load_checkpoint(slug).get("review_errors", 1)


def normalize(slug):
    md = get_work_dir(slug) / "translated.md"
    text = md.read_text()
    new = normalize_for_zenn(slug, text, load_checkpoint(slug).get("image_mapping", {}))
    if new != text:
        md.write_text(new)


def fetch(url) -> str:
    p = run([PY, "scripts/fetch.py", "-u", url])
    m = re.search(r"\(slug: ([^)]+)\)", p.stdout or "")
    if not m:
        raise RuntimeError(f"fetch failed: {(p.stdout or '')[-500:]}")
    return m.group(1)


def process(url):
    slug = fetch(url)
    cp = load_checkpoint(slug)
    if cp.get("status") in ("pushed", "committed"):
        return slug, "already published"
    if cp.get("attempts", 0) >= MAX_ATTEMPTS:
        return slug, "skipped (max attempts)"
    cp["attempts"] = cp.get("attempts", 0) + 1
    save_checkpoint(slug, cp)
    d = f"work/{slug}"
    pub = cp.get("published_at") or "不明"

    if not (get_work_dir(slug) / "translated.md").exists():
        agent("translator", (
            f"{d}/content.html の記事本文 (<article> 内) を翻訳して {d}/translated.md を作成してください。"
            f"translating-blogs スキルと zenn-writing スキルのルールに従ってください。"
            f"元記事 URL は {url}、元記事の公開日は {pub} です。front matter の published_at に {pub} を入れてください。"
            f"画像は {d}/checkpoint.json の image_mapping で元 URL を /images/{slug}/<ファイル名> に置き換えてください。"
            f"ナビゲーション、フッター、関連記事、著者紹介のリンク一覧など本文以外は訳さないでください。"
            + COMMON), slug)
        cp = load_checkpoint(slug); cp["status"] = "translated"; save_checkpoint(slug, cp)

    for rnd in range(MAX_FIX_ROUNDS + 1):
        normalize(slug)
        errors = check(slug)
        review = get_work_dir(slug) / "review.md"
        if review.exists():
            review.unlink()
        agent("reviewer", (
            f"{d}/translated.md を {d}/content.html の原文と突き合わせてレビューしてください。"
            f"自動チェック結果は {d}/review_checks.json です。"
            f"誤訳、訳抜け、不自然な日本語、Zenn 記法の誤り、画像パスの誤りを確認し、結果を {d}/review.md に書いてください。"
            f"review.md の最後の行は、修正が必要なら `VERDICT: FIX`、そのまま公開できるなら `VERDICT: PASS` にしてください。"
            f"translated.md は書き換えないでください。" + COMMON), slug)
        text = review.read_text() if review.exists() else ""
        verdict = "PASS" if re.search(r"VERDICT:\s*PASS", text) else "FIX"
        log(f"{slug} round {rnd}: check errors={errors} review={verdict}")
        if errors == 0 and verdict == "PASS":
            break
        if rnd == MAX_FIX_ROUNDS:
            break
        agent("fixer", (
            f"{d}/translated.md を、自動チェック結果 {d}/review_checks.json と AI レビュー {d}/review.md の指摘に基づいて修正してください。"
            f"原文は {d}/content.html です。" + COMMON), slug)
        cp = load_checkpoint(slug); cp["status"] = "fixed"; save_checkpoint(slug, cp)

    normalize(slug)
    if check(slug) != 0:
        cp = load_checkpoint(slug); cp["status"] = "failed"; save_checkpoint(slug, cp)
        return slug, "FAILED (check errors remain)"

    with open(ROOT / "work" / ".publish.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        p = run([PY, "scripts/publish.py", "--slug", slug, "--no-push"])
    cp = load_checkpoint(slug)
    if cp.get("status") != "committed":
        raise RuntimeError(f"publish failed: {(p.stdout or '')[-800:]}")
    return slug, "committed"


PUSH_INTERVAL = 20 * 60


def push_pending():
    """Push local commits on main. Batched so Zenn gets few, larger deploys."""
    with open(ROOT / "work" / ".publish.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        ahead = subprocess.run(["git", "rev-list", "--count", "origin/main..main"],
                               cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if ahead in ("", "0"):
            return
        from lib.git import push
        push("main")
        for d in (ROOT / "work").iterdir():
            if (d / "checkpoint.json").exists():
                cp = load_checkpoint(d.name)
                if cp.get("status") == "committed":
                    cp["status"] = "pushed"
                    save_checkpoint(d.name, cp)
        log(f"pushed {ahead} commit(s) to origin/main")


DATES = ROOT / "work" / "_dates.json"


def dates_for(urls):
    """Original publish dates, cached in work/_dates.json (fetched slowly)."""
    cache = json.loads(DATES.read_text()) if DATES.exists() else {}
    for u in urls:
        if u in cache:
            continue
        try:
            cache[u] = published_date(http_get(u)) or ""
        except Exception as e:
            log(f"date fetch failed {u}: {e}")
            cache[u] = ""
        DATES.write_text(json.dumps(cache, indent=1))
        time.sleep(1)
    return cache


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-u", "--urls", nargs="*")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    lock = open(ROOT / "work" / ".auto.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another auto.py run is in progress; exiting")
        return

    subprocess.run(["git", "pull", "--ff-only", "origin", "main"], cwd=ROOT,
                   capture_output=True)
    urls = args.urls or untranslated_urls()
    if not args.urls:
        dates = dates_for(urls)
        urls.sort(key=lambda u: dates[u], reverse=True)
    if args.limit:
        urls = urls[:args.limit]
    log(f"start: {len(urls)} post(s), jobs={args.jobs}")
    if args.dry_run:
        for u in urls:
            print(u)
        return

    import threading
    stop = threading.Event()
    def pusher():
        while not stop.wait(PUSH_INTERVAL):
            try:
                push_pending()
            except Exception as e:
                log(f"push failed: {e}")
    threading.Thread(target=pusher, daemon=True).start()

    results = {}
    def safe(u):
        try:
            return process(u)
        except Exception as e:
            return blog_key(u), f"ERROR {e}"
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        futs = {ex.submit(safe, u): u for u in urls}
        for fut in cf.as_completed(futs):
            slug, status = fut.result()
            results[futs[fut]] = status
            log(f"{slug}: {status}")
    stop.set()
    push_pending()
    ok = sum(1 for s in results.values() if s == "committed")
    log(f"done: published {ok}/{len(urls)}")


if __name__ == "__main__":
    main()
