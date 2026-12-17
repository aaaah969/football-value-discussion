"""Tests for local player photos (app/player_images.py) and the downloader's offline parts
(scripts/download_player_images.py). No network is used."""
import importlib.util
import sys

import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import player_images as PI  # noqa: E402

spec = importlib.util.spec_from_file_location("dl", ROOT / "scripts" / "download_player_images.py")
DL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(DL)


def test_missing_photo_falls_back_to_placeholder(tmp_path):
    assert PI.photo_path(123, tmp_path) is None
    img = PI.image_for(123, tmp_path)
    assert isinstance(img, str) and img.lstrip().startswith("<svg")
    assert PI.credit_for(123, {123: PI.Credit("A", "CC BY 4.0", "", "")}, tmp_path) is None


def test_photo_is_found_by_player_id(tmp_path):
    (tmp_path / "418560.png").write_bytes(b"\x89PNG fake")
    (tmp_path / "7.jpg").write_bytes(b"")                       # empty file = broken download, ignored
    assert PI.photo_path(418560, tmp_path).name == "418560.png"
    assert PI.photo_path(7, tmp_path) is None
    assert PI.count_photos(tmp_path) == 2


def test_credits_file(tmp_path):
    f = tmp_path / "attribution.csv"
    DL.write_attribution(f, {5: {"player_id": 5, "file": "5.jpg", "artist": "Jane Doe", "license": "CC BY-SA 4.0",
                                 "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
                                 "source_page": "https://commons.wikimedia.org/wiki/File:X.jpg"}})
    c = PI.load_credits(f)[5]
    assert c.text() == "Photo: Jane Doe, CC BY-SA 4.0, via Wikimedia Commons"
    assert PI.load_credits(tmp_path / "none.csv") == {}


def test_sparql_matches_by_transfermarkt_id_property():
    q = DL.sparql_query([418560, 28003])
    assert "wdt:P2446" in q and '"418560"' in q and '"28003"' in q and "wdt:P18" in q


def test_parse_sparql_keeps_first_image_per_player():
    payload = {"results": {"bindings": [
        {"tm": {"value": "418560"}, "item": {"value": "http://www.wikidata.org/entity/Q1"},
         "image": {"value": "http://commons.wikimedia.org/wiki/Special:FilePath/Erling%20Haaland%202023.jpg"}},
        {"tm": {"value": "418560"}, "item": {"value": "http://www.wikidata.org/entity/Q1"},
         "image": {"value": "http://commons.wikimedia.org/wiki/Special:FilePath/Other.jpg"}},
        {"tm": {"value": "abc"}, "image": {"value": "x"}}]}}
    assert DL.parse_sparql(payload) == {418560: ("http://www.wikidata.org/entity/Q1", "File:Erling Haaland 2023.jpg")}


def test_only_free_licences_are_kept():
    for ok in ("CC BY-SA 4.0", "CC BY 2.0", "CC0", "Public domain", "PD-self"):
        assert DL.is_free_license(ok), ok
    for bad in ("Fair use", "All rights reserved", "", "CC BY-NC 2.0", "CC BY-ND 4.0"):
        assert not DL.is_free_license(bad), bad


def test_parse_commons_drops_non_free_and_strips_html():
    def page(title, lic):
        return {"title": title, "imageinfo": [{"thumburl": f"https://upload.wikimedia.org/{title}.jpg",
                                               "descriptionurl": "https://commons.wikimedia.org/wiki/" + title,
                                               "extmetadata": {"LicenseShortName": {"value": lic},
                                                               "Artist": {"value": "<a href='x'>Jane&nbsp;Doe</a>"}}}]}
    payload = {"query": {"pages": {"1": page("File:A.jpg", "CC BY-SA 3.0"), "2": page("File:B.jpg", "CC BY-NC 2.0"),
                                   "-1": {"title": "File:Missing.jpg"}}}}
    out = DL.parse_commons(payload)
    assert set(out) == {"File:A.jpg"} and out["File:A.jpg"]["artist"] == "Jane Doe"


def test_extension_of():
    assert DL.extension_of("https://u/x/250px-A.jpg") == ".jpg"
    assert DL.extension_of("https://u/x/250px-A.svg.png") == ".png"
    assert DL.extension_of("https://u/x/250px-A.tif") == ".jpg"


def test_shipped_photos_are_valid_and_credited():
    """Every photo in app/assets/players is a real image of the type its name says, named by a player ID
    that the app shows, with a credit line. Missing players use the placeholder by design."""
    import pandas as pd

    files = [p for p in PI.PHOTOS.iterdir() if p.suffix.lower() in PI.EXTENSIONS]
    if not files:
        pytest.skip("no photos downloaded")
    app_ids = set(pd.read_csv(ROOT / "models" / "fv_players.csv.gz", usecols=["player_id"])["player_id"].astype(int))
    credits = PI.load_credits()
    for p in files:
        assert p.stem.isdigit(), p.name
        head = p.read_bytes()[:12]
        if p.suffix.lower() == ".png":
            assert head.startswith(b"\x89PNG\r\n\x1a\n"), p.name
        elif p.suffix.lower() == ".webp":
            assert head[8:12] == b"WEBP", p.name
        else:
            assert head.startswith(b"\xff\xd8\xff"), p.name
        pid = int(p.stem)
        assert pid in app_ids, p.name
        assert PI.photo_path(pid) == p
        assert PI.credit_for(pid, credits) is not None, p.name
