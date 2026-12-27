#!/usr/bin/env python3
"""Release translated articles to Zenn within its posting rate limit.

Zenn caps how many articles one account can post in the last 24 hours
(https://zenn.dev/faq/rate-limit). Articles pushed over the cap are skipped by
the Zenn deploy and stay 404 until their file changes again. So:

  * scripts/auto.py pushes every translated article to main right away.
  * Articles on main that are not live on Zenn (skipped over the cap) are
    re-posted here by touching the file, at most QUOTA per rolling 24 hours,
    newest original post first. Posting times are kept in work/_posted.json.
    Articles that go live on their own are not touched.

Usage:
  python scripts/release.py              # post up to the quota
  python scripts/release.py --dry-run    # show what would be posted
  RELEASE_QUOTA=8 python scripts/release.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import argparse
import fcntl
import json
import os
import re
import subprocess
import time
import urllib.request
from datetime import datetime, timedelta, timezone

os.chdir(ROOT)

from lib.state import load_checkpoint, save_checkpoint
from lib.git import run_git, add_files, commit, push, checkout_branch

QUOTA = int(os.environ.get("RELEASE_QUOTA", "10"))
POSTED = ROOT / "work" / "_posted.json"
LOG = ROOT / "work" / "_auto.log"
# Articles first added to main at or after this time are managed here.
# Older files are legacy and are never touched.
MANAGED_SINCE = "2026-12-27T01:50:00Z"
PUBLICATION_API = "https://zenn.dev/api/articles?publication_name=opensearch&order=latest&page={}"


def log(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')} release: {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def live_slugs() -> set:
    slugs, page = set(), 1
    while page:
        for attempt in range(8):
            try:
                req = urllib.request.Request(PUBLICATION_API.format(page),
                                             headers={"User-Agent": "Mozilla/5.0"})
                data = json.load(urllib.request.urlopen(req, timeout=60))
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 7:
                    raise
                time.sleep(30 * (attempt + 1))
        slugs |= {a["slug"] for a in data["articles"]}
        page = data.get("next_page")
        time.sleep(2)
    return slugs


def load_posted() -> list:
    return json.loads(POSTED.read_text()) if POSTED.exists() else []


def managed_on_main() -> dict:
    """slug -> published_at for articles first added to main since MANAGED_SINCE."""
    out = run_git("log", "origin/main", f"--since={MANAGED_SINCE}", "--diff-filter=A",
                  "--name-only", "--format=", "--", "articles/*.md")
    res = {}
    for path in sorted(set(out.split())):
        p = ROOT / path
        if not p.exists():
            continue
        m = re.search(r"^published_at:\s*(\S+)", p.read_text(), re.M)
        res[p.stem] = m.group(1) if m else ""
    return res


def ready_in_work() -> dict:
    res = {}
    for d in (ROOT / "work").iterdir():
        if (d / "checkpoint.json").exists():
            cp = load_checkpoint(d.name)
            if cp.get("status") == "ready":
                res[d.name] = cp.get("published_at") or ""
    return res


def touch(path: Path):
    """Change the file so Zenn deploys it again (toggle one trailing newline)."""
    text = path.read_text()
    path.write_text(text.rstrip("\n") + "\n" if text.endswith("\n\n") else text + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(ROOT / "work" / ".publish.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        checkout_branch("main")
        run_git("pull", "--ff-only", "origin", "main")

        now = datetime.now(timezone.utc)
        posted = load_posted()
        recent = [p for p in posted
                  if datetime.fromisoformat(p["t"]) > now - timedelta(hours=24)]
        room = QUOTA - len(recent)
        live = live_slugs()

        stuck = {s: d for s, d in managed_on_main().items() if s not in live}
        ready = ready_in_work()
        queue = sorted([(d, s, "stuck") for s, d in stuck.items()] +
                       [(d, s, "ready") for s, d in ready.items() if s not in stuck],
                       reverse=True)
        log(f"live={len(live)} stuck={len(stuck)} ready={len(ready)} "
            f"posted_24h={len(recent)} room={room}")
        if room <= 0 or not queue:
            return
        batch = queue[:room]
        if args.dry_run:
            for d, s, kind in batch:
                print(d, kind, s)
            return

        for d, slug, kind in batch:
            if kind == "stuck":
                touch(ROOT / "articles" / f"{slug}.md")
                add_files(f"articles/{slug}.md")
                commit(f"Repost article: {slug}")
            else:
                p = subprocess.run([sys.executable, "scripts/publish.py", "--slug", slug,
                                    "--no-push"], capture_output=True, text=True)
                if load_checkpoint(slug).get("status") != "committed":
                    log(f"publish failed {slug}: {(p.stdout + p.stderr)[-500:]}")
                    continue
            posted.append({"slug": slug, "t": now.isoformat()})
        push("main")
        POSTED.write_text(json.dumps(posted, indent=1))
        for d, slug, kind in batch:
            cp = load_checkpoint(slug)
            if cp.get("status") == "committed":
                cp["status"] = "pushed"
                save_checkpoint(slug, cp)
        log(f"posted {len(batch)}: " + ", ".join(s for _, s, _ in batch))


if __name__ == "__main__":
    main()
