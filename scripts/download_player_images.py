"""Download freely licensed player photos for the app, once, so it can run offline afterwards.

Run from the repo root (needs internet and Pillow; the app itself needs neither):

    python scripts/download_player_images.py --all            # every player in the app (about 8,700 photos)
    python scripts/download_player_images.py                  # the 300 most valuable players
    python scripts/download_player_images.py --top 1000       # more players
    python scripts/download_player_images.py --dry-run        # show what would be downloaded
    python scripts/download_player_images.py --convert-only   # re-encode existing JPG/PNG photos as WebP

Source and permissions
  - Players are matched by their stable Transfermarkt player ID (the project's player_id) through Wikidata property
    P2446 ("Transfermarkt player ID"), never by name. Wikidata data is CC0.
  - The photo is the player's Wikidata image (P18), a file on Wikimedia Commons. Only files whose Commons licence is
    CC0, public domain, CC BY or CC BY-SA (including country versions such as "CC BY-SA 3.0 de") are kept; anything
    else is skipped. Author, licence and source page are written to app/assets/players/attribution.csv and shown
    under the photo (CC BY / BY-SA require attribution).
  - Transfermarkt's own photo URLs (players.csv image_url) are NOT used: those photos are not openly licensed and
    Transfermarkt's terms do not allow re-use.
  - Commons' standard 250 px thumbnail is fetched one request at a time with a pause and a descriptive User-Agent,
    as the Wikimedia API etiquette asks, then stored as a 160 px wide WebP (about 7.5 KB each).

Resumable: a player counts as done when both the photo and its credit line exist, so a stopped run (rate limit,
network error, Ctrl+C) simply continues where it stopped. Rate limits (HTTP 429/503) are waited out as the server
asks (Retry-After) with growing back-off.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import player_images as PI  # noqa: E402

SPARQL = "https://query.wikidata.org/sparql"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
THUMB_WIDTH = 250                      # a standard Commons thumbnail size (served from cache)
PHOTO_WIDTH, WEBP_QUALITY = 160, 80    # what is stored: 160 px wide WebP
BATCH_WIKIDATA, BATCH_COMMONS = 400, 40
CACHE_DIR = ROOT / "scripts" / ".photo_cache"     # look-up results, so a stopped run does not repeat them (not in Git)
FIELDS = ["player_id", "file", "wikidata", "commons_file", "artist", "license", "license_url", "source_page"]
_FREE = re.compile(r"^(cc0|cc[- ]zero|public domain|pd\b|pd-|cc[- ]by(-sa)?(\s+\d[\w.]*)?(\s+[a-z]{2})?\s*$)", re.I)


# --------------------------------------------------------------------------- pure helpers (tested offline)
def sparql_query(player_ids: list[int]) -> str:
    values = " ".join(f'"{int(p)}"' for p in player_ids)
    return ("SELECT ?tm ?item ?image WHERE { VALUES ?tm { " + values + " } "
            "?item wdt:P2446 ?tm . ?item wdt:P18 ?image . }")


def parse_sparql(payload: dict) -> dict[int, tuple[str, str]]:
    """player_id -> (Wikidata item URL, Commons file title). First image wins."""
    out: dict[int, tuple[str, str]] = {}
    for b in payload.get("results", {}).get("bindings", []):
        tm = b.get("tm", {}).get("value", "")
        if not tm.isdigit() or int(tm) in out:
            continue
        img = b.get("image", {}).get("value", "")
        name = urllib.parse.unquote(img.rsplit("/", 1)[-1]).replace("_", " ")
        if name:
            out[int(tm)] = (b.get("item", {}).get("value", ""), "File:" + name)
    return out


def is_free_license(short_name: str) -> bool:
    return bool(_FREE.match((short_name or "").strip()))


def strip_html(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def parse_commons(payload: dict) -> dict[str, dict]:
    """Commons file title -> thumbnail URL and licence data, for freely licensed files only."""
    pages = payload.get("query", {}).get("pages", {})
    norm = {n["to"]: n["from"] for n in payload.get("query", {}).get("normalized", [])}
    out = {}
    for page in (pages.values() if isinstance(pages, dict) else pages):
        info = (page.get("imageinfo") or [None])[0]
        if not info:
            continue
        meta = info.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not is_free_license(lic) or not info.get("thumburl"):
            continue
        title = page.get("title", "")
        out[norm.get(title, title)] = {
            "thumb": info["thumburl"], "license": strip_html(lic),
            "license_url": meta.get("LicenseUrl", {}).get("value", ""),
            "artist": strip_html(meta.get("Artist", {}).get("value", ""))[:200],
            "source_page": info.get("descriptionurl", "")}
    return out


def extension_of(url: str) -> str:
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower()
    return ".jpeg" if ext == ".jpeg" else ext if ext in PI.EXTENSIONS else ".jpg"


# --------------------------------------------------------------------------- network
def _get(url: str, params: dict, agent: str, post: bool = False) -> bytes:
    headers = {"User-Agent": agent, "Accept": "application/json, image/*"}
    if post:                                                       # long SPARQL queries go as a form POST
        accept = "application/sparql-results+json" if url == SPARQL else "application/json"
        req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(),
                                     headers={**headers, "Accept": accept,
                                              "Content-Type": "application/x-www-form-urlencoded"})
    else:
        req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params) if params else url,
                                     headers=headers)
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and attempt < 7:             # rate limited: wait as asked, then retry
                wait = e.headers.get("Retry-After", "")
                wait = int(wait) if wait.isdigit() else 65 * (attempt + 1)
                wait = min(max(wait, 5), 300)
                print(f"  rate limited ({e.code}), waiting {wait} s")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:   # network hiccup: back off, retry
            if attempt == 7:
                raise
            print(f"  network error ({e}), retrying in {20 * (attempt + 1)} s")
            time.sleep(20 * (attempt + 1))
    raise RuntimeError("unreachable")


def select_players(top: int | None, min_value: float) -> list[int]:
    """App players by value, most valuable first; top=None means all of them."""
    import pandas as pd
    p = pd.read_csv(ROOT / "models" / "fv_players.csv.gz", usecols=["player_id", "tm_value_eur"])
    p = p[p["tm_value_eur"] >= min_value].sort_values("tm_value_eur", ascending=False)
    ids = p["player_id"].astype(int)
    return (ids if top is None else ids.head(top)).tolist()


def read_attribution(path: Path) -> dict[int, dict]:
    """Credits by player ID. Later lines win, so appended lines from a resumed run replace older ones."""
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        return {int(r["player_id"]): r for r in csv.DictReader(fh) if (r.get("player_id") or "").isdigit()}


def write_attribution(path: Path, rows: dict[int, dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        for pid in sorted(rows):
            w.writerow({k: rows[pid].get(k, "") for k in FIELDS})
    tmp.replace(path)


def append_attribution(path: Path, row: dict) -> None:
    """Add one credit line (cheap, so it can run after every photo)."""
    new = not path.is_file()
    with open(path, "a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in FIELDS})


def load_cache(name: str) -> dict:
    f = CACHE_DIR / name
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def save_cache(name: str, data: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = CACHE_DIR / (name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(CACHE_DIR / name)


def to_webp(data: bytes, width: int = PHOTO_WIDTH, quality: int = WEBP_QUALITY) -> bytes:
    """Re-encode an image as a WebP at most `width` px wide (keeps the aspect ratio)."""
    import io

    try:
        from PIL import Image
    except ImportError:                                               # pragma: no cover - message only
        raise SystemExit("Pillow is needed to store WebP photos: pip install pillow")
    im = Image.open(io.BytesIO(data))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if im.width > width:
        im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "WEBP", quality=quality, method=6)
    return out.getvalue()


def save_photo(pid: int, data: bytes, folder: Path) -> Path:
    """Write <pid>.webp atomically and remove older JPG/PNG copies of the same player."""
    out = folder / f"{int(pid)}.webp"
    tmp = folder / f".{int(pid)}.webp.part"
    tmp.write_bytes(to_webp(data))
    tmp.replace(out)
    for ext in PI.EXTENSIONS:
        old = folder / f"{int(pid)}{ext}"
        if ext != ".webp" and old.is_file():
            old.unlink()
    return out


def is_done(pid: int, credits: dict[int, dict], folder: Path) -> bool:
    """Done = a WebP photo and its credit line both exist."""
    p = PI.photo_path(pid, folder)
    return p is not None and p.suffix == ".webp" and pid in credits


def convert_existing(folder: Path, credits: dict[int, dict]) -> int:
    """Re-encode JPG/PNG photos already on disk as 160 px WebP and point their credits at the new file."""
    n = 0
    for p in sorted(folder.iterdir()):
        if p.suffix.lower() in PI.EXTENSIONS and p.suffix.lower() != ".webp" and p.stem.isdigit():
            pid = int(p.stem)
            out = save_photo(pid, p.read_bytes(), folder)
            if pid in credits:
                credits[pid]["file"] = out.name
            n += 1
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--top", type=int, default=300, help="most valuable players to look up (default 300)")
    ap.add_argument("--all", action="store_true", help="look up every player in the app")
    ap.add_argument("--min-value", type=float, default=0, help="only players worth at least this many euros")
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between requests (default 1)")
    ap.add_argument("--contact", default="", help="optional contact (URL or e-mail) added to the User-Agent")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh-lookup", action="store_true", help="ignore cached Wikidata/Commons look-ups")
    ap.add_argument("--convert-only", action="store_true", help="only re-encode existing photos as WebP")
    a = ap.parse_args(argv)
    agent = "football-value-discussion-photo-fetcher/1.1 (offline photos for a student ML project" + \
        (f"; {a.contact}" if a.contact else "") + ")"
    PI.PHOTOS.mkdir(parents=True, exist_ok=True)
    credits = read_attribution(PI.ATTRIBUTION)

    if not a.dry_run:
        n = convert_existing(PI.PHOTOS, credits)
        if n:
            print(f"re-encoded {n} existing photos as {PHOTO_WIDTH} px WebP")
        write_attribution(PI.ATTRIBUTION, {p: r for p, r in credits.items() if PI.photo_path(p)})
    if a.convert_only:
        return 0

    wanted = [p for p in select_players(None if a.all else a.top, a.min_value) if not is_done(p, credits, PI.PHOTOS)]
    print(f"{len(wanted)} players without a local photo to look up")
    # 1) Wikidata: player ID -> (item, Commons file). Cached per player ("" = no image), so a resumed run skips it.
    lookup = {} if a.refresh_lookup else load_cache("wikidata_lookup.json")
    ask = [p for p in wanted if str(p) not in lookup]
    for i in range(0, len(ask), BATCH_WIKIDATA):
        batch = ask[i:i + BATCH_WIKIDATA]
        hits = parse_sparql(json.loads(_get(SPARQL, {"query": sparql_query(batch), "format": "json"}, agent, post=True)))
        lookup.update({str(p): list(hits[p]) if p in hits else "" for p in batch})
        save_cache("wikidata_lookup.json", lookup)
        print(f"  Wikidata: {min(i + BATCH_WIKIDATA, len(ask))} of {len(ask)} looked up", flush=True)
        time.sleep(a.pause)
    found: dict[int, tuple[str, str]] = {p: tuple(lookup[str(p)]) for p in wanted if lookup.get(str(p))}
    print(f"{len(found)} have a Wikidata image")

    # 2) Commons: licence and thumbnail per file. Cached per file title ("" = not freely licensed).
    meta = {} if a.refresh_lookup else load_cache("commons_files.json")
    titles = sorted({t for _, t in found.values()} - set(meta))
    for i in range(0, len(titles), BATCH_COMMONS):
        batch = titles[i:i + BATCH_COMMONS]
        params = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata",
                  "iiurlwidth": THUMB_WIDTH, "titles": "|".join(batch)}
        free = parse_commons(json.loads(_get(COMMONS_API, params, agent, post=True)))
        meta.update({t: free.get(t, "") for t in batch})
        save_cache("commons_files.json", meta)
        time.sleep(a.pause)
        if (i // BATCH_COMMONS) % 25 == 0:
            print(f"  licences checked: {min(i + BATCH_COMMONS, len(titles))} of {len(titles)}", flush=True)
    files = {t: m for t, m in meta.items() if m}
    todo = [(pid, item, title) for pid in wanted if pid in found
            for item, title in [found[pid]] if title in files]
    print(f"{len(todo)} with a free licence (CC0, PD, CC BY, CC BY-SA)", flush=True)
    saved = failed = 0
    for k, (pid, item, title) in enumerate(todo, 1):
        f = files[title]
        if a.dry_run:
            print(f"would save {pid}.webp: {title} ({f['license']})")
            continue
        try:
            out = save_photo(pid, _get(f["thumb"], {}, agent), PI.PHOTOS)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:   # skip one bad photo, keep going
            print(f"  skipped {pid}: {e}")
            failed += 1
            continue
        row = {"player_id": pid, "file": out.name, "wikidata": item, "commons_file": title, **f}
        credits[pid] = row
        append_attribution(PI.ATTRIBUTION, row)                      # saved as it goes: safe to stop any time
        saved += 1
        if k % 100 == 0:
            print(f"  {k} of {len(todo)} done", flush=True)
        time.sleep(a.pause)
    if not a.dry_run:                                                   # tidy: one sorted line per photo
        write_attribution(PI.ATTRIBUTION, {p: r for p, r in credits.items() if PI.photo_path(p)})
    print(f"saved {saved} photos ({failed} failed, re-run to retry) to {PI.PHOTOS.relative_to(ROOT)}; "
          f"total {PI.count_photos()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
