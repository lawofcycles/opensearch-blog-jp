#!/usr/bin/env python3
"""Push all pending article commits on main in one push.

scripts/auto.py commits each translated article to main locally and calls
this once at the end of a run. Zenn posts at most a limited number of articles
per 24 hours (https://zenn.dev/faq/rate-limit); articles it skips are
redeployed by hand from Zenn's own dashboard. This script never re-pushes or
touches published files.

Usage:
  python scripts/release.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import fcntl
import os
from datetime import datetime

os.chdir(ROOT)

from lib.state import load_checkpoint, save_checkpoint
from lib.git import run_git, push, checkout_branch

LOG = ROOT / "work" / "_auto.log"


def log(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')} release: {msg}"
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def main():
    with open(ROOT / "work" / ".publish.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        checkout_branch("main")
        # Uncommitted local edits (e.g. skill docs) must not block the push,
        # so fetch and check fast-forward instead of pulling.
        run_git("fetch", "origin", "main")
        behind = run_git("rev-list", "--count", "main..origin/main")
        if behind != "0":
            run_git("rebase", "--autostash", "origin/main")
        ahead = run_git("rev-list", "--count", "origin/main..main")
        if ahead == "0":
            log("nothing to push")
            return
        push("main")
        for d in (ROOT / "work").iterdir():
            if (d / "checkpoint.json").exists():
                cp = load_checkpoint(d.name)
                if cp.get("status") == "committed":
                    cp["status"] = "pushed"
                    save_checkpoint(d.name, cp)
        log(f"pushed {ahead} commit(s)")


if __name__ == "__main__":
    main()
