"""Image download and processing."""
import re
import hashlib
import time
import urllib.error
import urllib.request
from pathlib import Path
from lib.state import get_work_dir

def extract_images_from_html(html: str) -> list[str]:
    """Extract image URLs from HTML content."""
    return re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html)

def download_images(slug: str, urls: list[str]) -> dict[str, str]:
    """Download images to work/{slug}/images/, return url->local path mapping."""
    img_dir = get_work_dir(slug) / "images"
    img_dir.mkdir(exist_ok=True)
    mapping = {}
    for url in urls:
        if not url.startswith("http"):
            continue
        ext = Path(url.split("?")[0]).suffix or ".png"
        name = hashlib.md5(url.encode()).hexdigest()[:12] + ext
        local = img_dir / name
        if not local.exists():
            ok = False
            for attempt in range(6):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=60) as resp:
                        local.write_bytes(resp.read())
                    ok = True
                    break
                except urllib.error.HTTPError as e:
                    if e.code != 429 and e.code < 500:
                        print(f"Warning: Failed to download {url}: {e}")
                        break
                    time.sleep(30 * (attempt + 1))
                except Exception as e:
                    print(f"Warning: Failed to download {url}: {e}")
                    break
            if not ok:
                continue
        mapping[url] = f"/images/{slug}/{name}"
    return mapping

ZENN_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
ZENN_MAX_BYTES = 3 * 1024 * 1024


def _shrink(path: Path) -> Path | None:
    """Re-encode an oversize image with ffmpeg to a JPEG under 3MB."""
    import subprocess
    out = path.with_suffix(".jpg") if path.suffix.lower() != ".jpg" else path.with_name(path.stem + "-s.jpg")
    for width in (2400, 1800, 1400, 1000):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-frames:v", "1",
                        "-vf", f"scale='min({width},iw)':-2", "-q:v", "4", str(out)])
        if out.exists() and out.stat().st_size <= ZENN_MAX_BYTES:
            return out
    return None


def normalize_for_zenn(slug: str, markdown: str, mapping: dict[str, str]) -> str:
    """Make every local image Zenn-compatible (ext + 3MB limit).

    Oversize still images are re-encoded to JPEG. Anything that still cannot be
    hosted on Zenn (SVG, oversize GIF, ...) is linked to the original URL.
    """
    img_dir = get_work_dir(slug) / "images"
    reverse = {v: k for k, v in mapping.items()}
    for local_ref, src_url in reverse.items():
        path = img_dir / Path(local_ref).name
        if local_ref not in markdown or not path.exists():
            continue
        ext = path.suffix.lower()
        if ext in ZENN_EXTS and path.stat().st_size <= ZENN_MAX_BYTES:
            continue
        new = _shrink(path) if ext in {".png", ".jpg", ".jpeg", ".webp"} else None
        if new:
            markdown = markdown.replace(local_ref, f"/images/{slug}/{new.name}")
        else:
            markdown = markdown.replace(local_ref, src_url)
        path.unlink()
    return markdown


def replace_image_urls(content: str, mapping: dict[str, str]) -> str:
    """Replace image URLs in content with local paths."""
    for old, new in mapping.items():
        content = content.replace(old, new)
    return content
