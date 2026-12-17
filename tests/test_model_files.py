"""The saved LightGBM model files must stay byte-for-byte as written (LF line endings).

LightGBM reads each tree by the byte length in its `tree_sizes=` header. A CRLF checkout (Windows Git with
core.autocrlf) adds one byte per line, and loading fails with "Model format error, expect a tree here".
.gitattributes marks models/*.txt as -text to prevent that; these tests catch it if it happens anyway.
Fix a broken checkout with:  git rm --cached models/*.txt  then  git checkout -- models/
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODEL_FILES = sorted((ROOT / "models").glob("*.txt"))


def test_model_files_exist():
    names = {p.name for p in MODEL_FILES}
    assert {"it3_lightgbm.txt", "it3_spread.txt"} <= names


@pytest.mark.parametrize("path", MODEL_FILES, ids=lambda p: p.name)
def test_model_file_has_no_crlf(path):
    data = path.read_bytes()
    assert b"\r\n" not in data, (
        f"{path.name} has Windows (CRLF) line endings, so LightGBM cannot load it. "
        "Run: git rm --cached models/*.txt && git checkout -- models/")


@pytest.mark.parametrize("path", MODEL_FILES, ids=lambda p: p.name)
def test_tree_sizes_match_the_bytes(path):
    data = path.read_bytes()
    m = re.search(rb"^tree_sizes=(.*)$", data, re.M)
    if m is None:
        pytest.skip("not a LightGBM model file")
    sizes = [int(s) for s in m.group(1).split()]
    start = data.index(b"Tree=0")
    assert data[start + sum(sizes):].startswith(b"end of trees")
