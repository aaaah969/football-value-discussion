"""Download freely licensed player photos for the app, once, so it can run offline afterwards.

Run from the repo root (needs internet; nothing else in the project needs it):

    python scripts/download_player_images.py                  # the 300 most valuable players in the app
    python scripts/download_player_images.py --top 1000       # more players
    python scripts/download_player_images.py --dry-run        # show what would be downloaded

Source and permissions
  - Players are matched by their stable Transfermarkt player ID (the project's player_id) through Wikidata property
    P2446 ("Transfermarkt player ID"), never by name. Wikidata data is CC0.
  - The photo is the player's Wikidata image (P18), a file on Wikimedia Commons. Only files whose Commons licence is
    CC0, public domain, CC BY or CC BY-SA are kept; anything else is skipped. Author, licence and source page are
    written to app/assets/players/attribution.csv and shown under the photo (CC BY / BY-SA require attribution).
  - Transfermarkt's own photo URLs (players.csv image_url) are NOT used: those photos are not openly licensed and
    Transfermarkt's terms do not allow re-use.
  - Only small thumbnails (250 px wide) are stored, one request at a time with a pause, with a descriptive
    User-Agent, as the Wikimedia API etiquette asks. Already downloaded players are skipped.

Uses only the Python standard library.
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
THUMB_WIDTH = 250
BATCH_WIKIDATA, BATCH_COMMONS = 100, 40
FIELDS = ["player_id", "file", "wikidata", "commons_file", "artist", "license", "license_url", "source_page"]
_FREE = re.compile(r"^(cc0|cc[- ]zero|public domain|pd\b|pd-|cc[- ]by(-sa)?(\s+\d[\w.]*)*\s*$)", re.I)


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
        req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(),
                                     headers={**headers, "Accept": "application/sparql-results+json",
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
    raise RuntimeError("unreachable")


def select_players(top: int, min_value: float) -> list[int]:
    import pandas as pd
    p = pd.read_csv(ROOT / "models" / "fv_players.csv.gz", usecols=["player_id", "tm_value_eur"])
    p = p[p["tm_value_eur"] >= min_value].sort_values("tm_value_eur", ascending=False)
    return p["player_id"].astype(int).head(top).tolist()


def read_attribution(path: Path) -> dict[int, dict]:
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        return {int(r["player_id"]): r for r in csv.DictReader(fh)}


def write_attribution(path: Path, rows: dict[int, dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for pid in sorted(rows):
            w.writerow({k: rows[pid].get(k, "") for k in FIELDS})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--top", type=int, default=300, help="most valuable players to look up (default 300)")
    ap.add_argument("--min-value", type=float, default=0, help="only players worth at least this many euros")
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between requests (default 1)")
    ap.add_argument("--contact", default="", help="optional contact (URL or e-mail) added to the User-Agent")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    agent = "football-value-discussion-photo-fetcher/1.0 (offline photos for a student ML project" + \
        (f"; {a.contact}" if a.contact else "") + ")"

    PI.PHOTOS.mkdir(parents=True, exist_ok=True)
    credits = read_attribution(PI.ATTRIBUTION)
    wanted = [p for p in select_players(a.top, a.min_value) if PI.photo_path(p) is None]
    print(f"{len(wanted)} players without a local photo to look up")

    found: dict[int, tuple[str, str]] = {}
    for i in range(0, len(wanted), BATCH_WIKIDATA):
        q = sparql_query(wanted[i:i + BATCH_WIKIDATA])
        found.update(parse_sparql(json.loads(_get(SPARQL, {"query": q, "format": "json"}, agent, post=True))))
        time.sleep(a.pause)
    print(f"{len(found)} have a Wikidata image")

    titles = sorted({t for _, t in found.values()})
    files: dict[str, dict] = {}
    for i in range(0, len(titles), BATCH_COMMONS):
        params = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata",
                  "iiurlwidth": THUMB_WIDTH, "titles": "|".join(titles[i:i + BATCH_COMMONS])}
        files.update(parse_commons(json.loads(_get(COMMONS_API, params, agent))))
        time.sleep(a.pause)
    print(f"{sum(1 for _, t in found.values() if t in files)} with a free licence (CC0, PD, CC BY, CC BY-SA)")

    saved = 0
    for pid, (item, title) in found.items():
        f = files.get(title)
        if not f:
            continue
        out = PI.PHOTOS / f"{pid}{extension_of(f['thumb'])}"
        if a.dry_run:
            print(f"would save {out.name}: {title} ({f['license']})")
            continue
        try:
            data = _get(f["thumb"], {}, agent)
        except (urllib.error.URLError, TimeoutError) as e:          # skip one failed photo, keep the rest
            print(f"  skipped {pid}: {e}")
            continue
        out.write_bytes(data)
        credits[pid] = {"player_id": pid, "file": out.name, "wikidata": item, "commons_file": title, **f}
        write_attribution(PI.ATTRIBUTION, credits)                     # saved as it goes
        saved += 1
        time.sleep(a.pause)
    print(f"saved {saved} photos to {PI.PHOTOS.relative_to(ROOT)}; total {PI.count_photos()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
