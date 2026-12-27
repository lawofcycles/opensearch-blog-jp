"""Track which OpenSearch blog posts are already translated.

Source of truth:
  * data/translated_sources.json  -- committed ledger {blog_key: slug}
    (seeded from the whole git history, because legacy articles were removed
    from main but are still live on Zenn)
  * articles/*.md on main         -- the source URL line after :::message

A blog post is identified by the last path segment of its URL ("blog key"),
so old Jekyll-style URLs (/blog/technical-post/2023/06/foo/) and the current
WordPress URLs (/blog/foo/) match.
"""
import json
import re
import urllib.request
from pathlib import Path

from lib import ARTICLES_DIR

LEDGER = Path("data/translated_sources.json")
SKIP = Path("data/skip_sources.txt")
SITEMAP = "https://opensearch.org/post-sitemap.xml"
UA = {"User-Agent": "Mozilla/5.0"}
SRC_RE = re.compile(r'https?://(?:www\.)?opensearch\.org/blog/[^"\s<>)#?\]]+')


def blog_key(url: str) -> str:
    return url.rstrip("/").split("/")[-1].lower()


def _get(url: str, tries: int = 8) -> str:
    """GET with backoff on 429/5xx (opensearch.org rate-limits bursts)."""
    import time
    import urllib.error
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500 or i == tries - 1:
                raise
            time.sleep(min(30 * (i + 1), 300))
    raise RuntimeError("unreachable")


http_get = _get


def source_url_of(markdown: str):
    """Return the source blog URL of a translated article (first URL in head)."""
    head = markdown[:3000]
    m = re.search(r'^\s*(https?://(?:www\.)?opensearch\.org/blog/\S+?)/?\s*$', head, re.M)
    if m:
        return m.group(1)
    m = SRC_RE.search(head)
    return m.group(0) if m else None


def load_ledger() -> dict:
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def save_ledger(ledger: dict):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(dict(sorted(ledger.items())), ensure_ascii=False, indent=1) + "\n")


def record(url: str, slug: str):
    ledger = load_ledger()
    ledger[blog_key(url)] = slug
    save_ledger(ledger)


def translated_keys() -> set:
    keys = set(load_ledger())
    for md in Path(ARTICLES_DIR).glob("*.md"):
        src = source_url_of(md.read_text(errors="replace"))
        if src:
            keys.add(blog_key(src))
    if SKIP.exists():
        for line in SKIP.read_text().splitlines():
            line = line.split("#")[0].strip()
            if line:
                keys.add(blog_key(line))
    return keys


def list_blog_urls() -> list[str]:
    xml = _get(SITEMAP)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    return [u for u in urls if "/blog/" in u]


def untranslated_urls() -> list[str]:
    done = translated_keys()
    return [u for u in list_blog_urls() if blog_key(u) not in done]


def published_date(html: str):
    """Original publish date (YYYY-MM-DD) as shown on the blog."""
    m = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})', html)
    if not m:
        m = re.search(r'article:published_time"\s+content="(\d{4}-\d{2}-\d{2})', html)
    return m.group(1) if m else None
