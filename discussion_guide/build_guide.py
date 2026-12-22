"""Build the student discussion guide (HTML + PDF) for the football market-value project.

Usage (from the repository root):   python discussion_guide/build_guide.py

The code lines, saved outputs and figures are read from the real files (report/project_report.ipynb and app/);
only the explanations come from discussion_guide/content_*.py. The build stops if any non-blank code line has no
explanation, so the guide cannot silently skip a line. Nothing is re-run or re-scored.

Printing uses headless Google Chrome or Microsoft Edge from the command line (no extra Python packages).
"""
from __future__ import annotations

import base64
import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import content_app as CA        # noqa: E402
import content_notebook as CN   # noqa: E402
import content_parts as CP      # noqa: E402

NOTEBOOK = ROOT / "report" / "project_report.ipynb"
OUT_HTML = HERE / "Football_Value_ML_Discussion_Guide.html"
OUT_PDF = HERE / "Football_Value_ML_Discussion_Guide.pdf"
SIX = [("what", "What", "السطر ده بيعمل إيه؟"),
       ("why", "Why", "ليه استخدمناه؟"),
       ("output", "Output", "إيه النتيجة اللي حصلنا عليها؟"),
       ("interpretation", "Interpretation", "إزاي نفهم النتيجة؟"),
       ("benefit", "Benefit", "استفدنا منها إيه في المشروع؟"),
       ("limitations", "Limitations", "إيه حدود الطريقة المستخدمة؟")]
MAX_OUTPUT_LINES = 40


# --------------------------------------------------------------------------- small helpers
def md(text: str) -> str:
    """Escape, then **bold**, `code` and blank-line paragraphs."""
    t = html.escape(text.strip())
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return "".join(f"<p>{p.replace(chr(10), ' ')}</p>" for p in t.split("\n\n"))


def parse_key(key: str) -> tuple[int, int]:
    a, _, b = str(key).partition("-")
    return int(a), int(b or a)


def notes_html(notes: dict, width: int, valid: set[int], where: str) -> str:
    covered: set[int] = set()
    items = []
    for key, text in notes.items():
        a, b = parse_key(key)
        if a > b or not any(x in valid for x in range(a, b + 1)):
            raise SystemExit(f"{where}: note {key} points at no code line")
        covered.update(range(a, b + 1))
        label = f"L{a:0{width}d}" if a == b else f"L{a:0{width}d}–{b:0{width}d}"
        items.append((a, f'<li><span class="ln">{label}</span>{md(text)}</li>'))
    missing = sorted(valid - covered)
    if missing:
        raise SystemExit(f"{where}: no explanation for line(s) {missing}")
    return '<ul class="notes">' + "".join(i for _, i in sorted(items)) + "</ul>"


def code_html(lines: list[str], first: int = 1, width: int = 2) -> str:
    rows = []
    for n, line in enumerate(lines, first):
        rows.append(f'<span class="cl"><span class="no">{n:0{width}d}</span>{html.escape(line) or " "}</span>')
    return '<pre class="code">' + "".join(rows) + "</pre>"


def six_html(six: dict, where: str) -> str:
    missing = [k for k, _, _ in SIX if not six.get(k)]
    if missing:
        raise SystemExit(f"{where}: missing six-question answers {missing}")
    rows = "".join(f'<tr><th><span class="en">{en}</span><span class="ar" lang="ar" dir="rtl">{ar}</span></th>'
                   f"<td>{md(six[k])}</td></tr>" for k, en, ar in SIX)
    return f'<table class="six">{rows}</table>'


def output_html(cell: dict) -> str:
    parts = []
    for out in cell.get("outputs", []):
        kind = out.get("output_type")
        if kind == "stream":
            parts.append(("text", "".join(out["text"])))
        elif kind in ("execute_result", "display_data"):
            data = out["data"]
            if "image/png" in data:
                parts.append(("img", data["image/png"]))
            elif "text/plain" in data:
                parts.append(("text", "".join(data["text/plain"])))
    blocks, text_buf = [], []

    def flush():
        if text_buf:
            lines = "".join(text_buf).strip("\n").splitlines()
            if len(lines) > MAX_OUTPUT_LINES:
                lines = lines[:MAX_OUTPUT_LINES] + [f"... ({len(lines) - MAX_OUTPUT_LINES} more lines in the notebook)"]
            blocks.append('<pre class="out">' + html.escape("\n".join(lines)) + "</pre>")
            text_buf.clear()

    for kind, val in parts:
        if kind == "text":
            text_buf.append(val if val.endswith("\n") else val + "\n")
        else:
            flush()
            blocks.append(f'<img class="fig" src="data:image/png;base64,{val.strip()}" alt="saved figure">')
    flush()
    if not blocks:
        return ""
    return '<div class="saved"><div class="tag">Saved output (from the notebook\'s last run, not a new run)</div>' \
           + "".join(blocks) + "</div>"


# --------------------------------------------------------------------------- part II: the notebook
def notebook_part() -> str:
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cells = nb["cells"]
    unexplained = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and i not in CN.CELLS]
    if unexplained:
        raise SystemExit(f"notebook cells without explanations: {unexplained}")
    out = ['<h1 class="part" id="part2">II. Notebook walkthrough: <code>report/project_report.ipynb</code></h1>',
           md(CN.INTRO)]
    section, sub = "", ""
    n_code = 0
    for i, cell in enumerate(cells):
        src = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            for line in src.splitlines():
                if line.startswith("## ") and not line.startswith("### "):
                    section = line[3:].strip()
                    out.append(f'<h2 class="chapter">{html.escape(section)}</h2>')
                elif line.startswith("### "):
                    sub = line[4:].strip()
            continue
        n_code += 1
        c = CN.CELLS[i]
        lines = src.splitlines()
        valid = {n for n, l in enumerate(lines, 1) if l.strip()}
        where = f"notebook cell {i}"
        out.append(f'<section class="cell"><h3>Code cell {n_code:02d} | {html.escape(sub)}</h3>')
        if c.get("summary"):
            out.append(f'<div class="summary">{md(c["summary"])}</div>')
        out.append(code_html(lines))
        out.append(notes_html(c["lines"], 2, valid, where))
        out.append(output_html(cell))
        out.append(six_html(c["six"], where))
        out.append("</section>")
    return "\n".join(out)


# --------------------------------------------------------------------------- part III: the app
def app_part() -> str:
    out = ['<h1 class="part" id="part3">III. App walkthrough: the Streamlit app</h1>',
           md(CA.INTRO)]
    for f in CA.FILES:
        path = ROOT / f["file"]
        lines = path.read_text(encoding="utf-8").splitlines()
        width = 3 if len(lines) >= 100 else 2
        out.append(f'<h2 class="chapter">{html.escape(f["file"])} ({len(lines)} lines)</h2>')
        out.append(md(f["about"]))
        covered_by_blocks: set[int] = set()
        for b in f["blocks"]:
            a, z = b["range"]
            show = b.get("show", (a, z))
            where = f'{f["file"]} lines {a}-{z}'
            valid = {n for n in range(a, z + 1) if n <= len(lines) and lines[n - 1].strip()}
            out.append(f'<section class="cell"><h3>Lines {a}–{z} | {html.escape(b["title"])}</h3>')
            if b.get("summary"):
                out.append(f'<div class="summary">{md(b["summary"])}</div>')
            if show:
                out.append(code_html(lines[show[0] - 1: show[1]], show[0], width))
                if show != (a, z):
                    out.append(f'<p class="excerpt">Excerpt: lines {show[0]}–{show[1]} shown; the rest of lines '
                               f'{a}–{z} is chart styling explained in the notes below.</p>')
            if f.get("every_line", True):
                out.append(notes_html(b["lines"], width, valid, where))
            else:
                out.append('<ul class="notes">' + "".join(
                    f'<li><span class="ln">{"L" + k.replace("-", "–")}</span>{md(t)}</li>'
                    for k, t in b["lines"].items()) + "</ul>")
            out.append(six_html(b["six"], where))
            out.append("</section>")
            covered_by_blocks.update(range(a, z + 1))
        if f.get("every_line", True):
            gaps = sorted(n for n, l in enumerate(lines, 1) if l.strip() and n not in covered_by_blocks)
            if gaps:
                raise SystemExit(f'{f["file"]}: lines outside every block: {gaps}')
    out.append('<h2 class="chapter">The two newer pages, in summary</h2>')
    for p in CA.NEW_PAGES:
        out.append(f'<section class="cell"><h3>{html.escape(p["title"])}</h3>{md(p["about"])}')
        out.append(six_html(p["six"], p["title"]))
        out.append("</section>")
    return "\n".join(out)


# --------------------------------------------------------------------------- the document
CSS = """
:root { --ink:#1d1d22; --muted:#5d5d66; --line:#dcdce3; --soft:#f4f3fa; --accent:#5b3fd1; --accent-soft:#ebe6fb;
        --code:#f7f7f9; --out:#fbfaf6; }
@page { size: A4; margin: 17mm 14mm 16mm 14mm;
  @top-left { content: "FOOTBALL VALUE ML  /  STUDENT DISCUSSION GUIDE"; font: 600 7pt "Segoe UI", Arial, sans-serif;
              color: #8a8a94; letter-spacing: .06em; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt "Segoe UI", Arial, sans-serif; color: #8a8a94; } }
@page :first { @top-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font: 9.6pt/1.45 "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: var(--ink); background: #fff; margin: 0; }
p { margin: 0 0 6px; }
code { font: 8.4pt Consolas, "Cascadia Mono", monospace; background: var(--soft); padding: 0 3px; border-radius: 3px; }
h1, h2, h3 { break-after: avoid; page-break-after: avoid; line-height: 1.2; }
h1.part { font-size: 19pt; color: var(--accent); margin: 0 0 10px; break-before: page; page-break-before: always; }
h1.part code { font-size: 14pt; background: none; }
h2.chapter { font-size: 13.5pt; margin: 20px 0 8px; padding-bottom: 4px; border-bottom: 2px solid var(--accent); }
h3 { font-size: 10.8pt; margin: 14px 0 6px; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; }
.cover .kicker { font: 600 8pt "Segoe UI", Arial, sans-serif; letter-spacing: .12em; color: var(--muted); }
.cover h1 { font-size: 34pt; line-height: 1.05; margin: 18mm 0 6mm; color: var(--ink); }
.cover .sub { font-size: 13pt; color: var(--accent); margin-bottom: 8mm; }
.cover .lede { font-size: 11pt; max-width: 150mm; }
.cover dl { display: grid; grid-template-columns: 34mm 1fr; gap: 3mm 6mm; font-size: 9.5pt; margin: 0; }
.cover dt { font-weight: 600; color: var(--muted); }
.cover dd { margin: 0; }
.cover .foot { font-size: 8.5pt; color: var(--muted); border-top: 1px solid var(--line); padding-top: 3mm; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 8.8pt; }
th, td { border-bottom: 1px solid var(--line); padding: 4px 6px; text-align: left; vertical-align: top; }
thead th { background: var(--soft); font-weight: 600; }
tr { break-inside: avoid; page-break-inside: avoid; }
.grid th { width: 30%; }
section.cell { margin-bottom: 14px; }
.summary { color: var(--muted); font-style: italic; margin-bottom: 4px; }
pre { margin: 4px 0 6px; white-space: pre-wrap; word-break: break-word; }
pre.code { background: var(--code); border: 1px solid var(--line); border-left: 3px solid var(--accent);
           padding: 6px 8px; font: 7.8pt/1.38 Consolas, "Cascadia Mono", monospace; }
pre.code .cl { display: block; padding-left: 26px; text-indent: -26px; }
pre.code .no { display: inline-block; width: 26px; text-indent: 0; color: #9a9aa6; user-select: none; }
ul.notes { list-style: none; padding: 0; margin: 4px 0 8px; }
ul.notes li { display: grid; grid-template-columns: 62px 1fr; gap: 6px; padding: 2px 0; break-inside: avoid; }
ul.notes li p { margin: 0; }
ul.notes .ln { font: 600 7.8pt Consolas, monospace; color: var(--accent); padding-top: 1px; }
.saved { border: 1px dashed #cfc9b6; background: var(--out); padding: 6px 8px; margin: 6px 0 8px; }
.saved .tag { font: 600 7pt "Segoe UI", Arial, sans-serif; letter-spacing: .05em; color: #8b7f5c; text-transform: uppercase;
              margin-bottom: 3px; }
pre.out { font: 7.2pt/1.32 Consolas, monospace; margin: 2px 0; }
img.fig { display: block; max-width: 100%; max-height: 120mm; margin: 4px auto; break-inside: avoid; }
table.six { border: 1px solid var(--line); border-radius: 4px; margin-top: 6px; break-inside: auto; }
table.six th { width: 30mm; background: var(--accent-soft); border-bottom: 1px solid #d6cdf5; }
table.six th .en { display: block; font-weight: 700; color: var(--accent); }
table.six th .ar { display: block; font-weight: 400; font-size: 7.6pt; color: var(--muted);
                   font-family: "Segoe UI", Tahoma, Arial, sans-serif; text-align: right; }
table.six td p { margin: 0 0 3px; }
.excerpt { font-size: 8pt; color: var(--muted); font-style: italic; }
.qa { break-inside: avoid; margin-bottom: 8px; }
.qa .q { font-weight: 700; }
.box { background: var(--soft); border-left: 3px solid var(--accent); padding: 6px 10px; margin: 8px 0; }
.toc li { margin: 2px 0; }
"""


def document() -> str:
    body = [CP.cover(), CP.how_to_use(SIX), CP.foundations(), notebook_part(), app_part(), CP.viva(), CP.checklist()]
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            "<title>Football Value ML Discussion Guide</title>"
            f"<style>{CSS}</style></head><body>" + "\n".join(body) + "</body></html>")


def find_browser() -> str:
    for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/usr/bin/google-chrome", "/usr/bin/chromium",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if Path(p).exists():
            return p
    sys.exit("Google Chrome or Microsoft Edge is needed to print the PDF")


def main() -> None:
    OUT_HTML.write_text(document(), encoding="utf-8")
    print("HTML:", OUT_HTML.relative_to(ROOT).as_posix())
    if "--html-only" in sys.argv:
        return
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--generate-pdf-document-outline", "--no-first-run", "--disable-extensions",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.resolve().as_uri()],
                   check=True, capture_output=True, timeout=180)
    print("PDF: ", OUT_PDF.relative_to(ROOT).as_posix(), f"({OUT_PDF.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
