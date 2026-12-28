#!/usr/bin/env python3
"""Render a Markdown document to an Open Kitty branded PDF.

Maintainer tooling, adapted from ``spec-kitty-branded-pdf.py``. Same structure and
print treatment (warm cream page, a gold signature colour, a running mono footer,
underlined part titles and left-ruled subsection titles), with the identity taken
from the ``open-kitty-design`` repository: DINish (display and body), JetBrains Mono
(labels, code, eyebrow), the Open Kitty shield, and the colour tokens in
``tokens/tokens.json`` (light surfaces for the page, dark surfaces for the WTF cover).

Two covers:

- ``plain``: the executive-debrief cover (gold band, shield, eyebrow, title,
  subtitle, lede, meta chips) on the cream page.
- ``wtf``: the same elements on a dark panel with the "WTF?!" art: dotted
  background, a rotated stamp (``--stamp``) and a pinned note (``--note``) for the
  one-line answer.

Each part title (a level-one heading) after the first starts a new page;
``--no-part-breaks`` keeps parts flowing on the same page, for short documents.

Requirements
------------
- ``pandoc`` on PATH (Markdown -> HTML)
- ``weasyprint`` importable by the Python that runs this script (HTML -> PDF). The
  CLI is not used: only the library takes the URL fetcher that confines what the
  render may read (see below).
- a checkout of ``open-kitty/open-kitty-design`` (``--design-repo``); it supplies
  ``fonts/dinish``, ``fonts/jetbrains-mono`` and ``assets/shield/open-kitty-shield.svg``.
  Without it WeasyPrint falls back to system faces and the cover has no shield.

Input safety
------------
Raw HTML in the Markdown is not passed through (it renders as literal text), and
WeasyPrint may only read ``file:`` URLs inside the design repo and the output
directory (plus ``data:`` URLs); network URLs and other local files are refused, so
a source cannot embed ``/etc/...`` as a PDF attachment or fetch a remote image.

Usage
-----
    python open-kitty-branded-pdf.py --input report.md --output report.pdf \
        --title "WTF happened with X" --subtitle "..." --lede "..." \
        [--eyebrow "Open Kitty · Executive Debrief"] [--footer-center "X DEBRIEF · 2026-12-25"] \
        [--meta "AS OF=..." --meta "SCOPE=..." --meta "FOR=..."] \
        [--cover wtf --stamp "Intermittent report" --note "<b>Answer.</b> ..."] \
        [--design-repo /path/to/open-kitty-design] [--no-part-breaks]
"""

from __future__ import annotations

import argparse
import html as _html
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname

DESIGN_REPO_NAME = "open-kitty-design"
# The shield is CC BY 4.0; this is its attribution as open-kitty-design's
# assets/INVENTORY.yaml gives it. Printed on the cover whenever the shield is used.
SHIELD_ATTRIBUTION = "Open Kitty shield, by the Open Kitty contributors, CC BY 4.0"


def _default_design_repo() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / DESIGN_REPO_NAME
        if (cand / "fonts").is_dir():
            return cand
    return Path.home() / DESIGN_REPO_NAME


def _font_faces(fonts: Path) -> str:
    d, m = fonts / "dinish", fonts / "jetbrains-mono"
    faces = [
        ("DINish", d / "DINish-Regular.woff2", 400, "normal"),
        ("DINish", d / "DINish-Medium.woff2", 500, "normal"),
        ("DINish", d / "DINish-Bold.woff2", 700, "normal"),
        ("DINish", d / "DINish-Bold.woff2", 900, "normal"),
        ("DINish", d / "DINish-Italic.woff2", 400, "italic"),
        ("DINish", d / "DINish-BoldItalic.woff2", 700, "italic"),
        ("JetBrains Mono", m / "JetBrainsMono-Regular.woff2", 400, "normal"),
        ("JetBrains Mono", m / "JetBrainsMono-Bold.woff2", 700, "normal"),
        ("JetBrains Mono", m / "JetBrainsMono-Italic.woff2", 400, "italic"),
    ]
    return "\n".join(
        f"@font-face {{ font-family:'{fam}'; src:url('{p.as_uri()}') format('woff2'); font-weight:{w}; font-style:{s}; }}"
        for fam, p, w, s in faces
        if p.is_file()
    )


def _css(fonts: Path) -> str:
    return (
        _font_faces(fonts)
        + """
:root {
  --gold:#F6C12B; --gold-deep:#9A6510; --purple:#74127F; --purple-deep:#4B0C61; --lilac:#E4C6E7;
  --page:#FBF8F1; --card:#FFFDF8; --input:#F3EDE0; --muted:#EBE3D2;
  --ink:#2B2028; --ink-strong:#170E10; --ink-soft:#65565F; --hair:#E2D8C5;
  --night:#1B1218; --night-2:#271B24; --night-text:#E8E0D8; --night-muted:#B4A6AE; --cream:#FCF8ED;
  --display:'DINish', ui-sans-serif, system-ui, sans-serif;
  --body:'DINish', ui-sans-serif, system-ui, sans-serif;
  --mono:'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
}

@page {
  size:A4; margin:20mm 22mm 18mm 22mm; background:#FBF8F1;
  @bottom-left   { content:"Open Kitty"; font-family:var(--mono); font-size:7pt; color:#65565F; letter-spacing:.08em; }
  @bottom-center { content:"__FOOTER__"; font-family:var(--mono); font-size:7pt; color:#65565F; letter-spacing:.12em; }
  @bottom-right  { content:counter(page)" / "counter(pages); font-family:var(--mono); font-size:7pt; color:#65565F; }
}
@page:first { margin:0; @bottom-left{content:none} @bottom-center{content:none} @bottom-right{content:none} }

html { font-size:10.5pt; hyphens:none; }
body { font-family:var(--body); color:var(--ink); background:var(--page); line-height:1.5; margin:0; }

/* Plain cover: the executive-debrief cover. */
.cover { page-break-after:always; height:297mm; box-sizing:border-box; background:var(--page); padding:46mm 24mm 24mm; position:relative; overflow:hidden; }
.cover .rule-top { position:absolute; top:0; left:0; right:0; height:9mm; background:var(--gold); border-bottom:1.6mm solid var(--purple); }
.cover img.logo { width:30mm; display:block; margin-bottom:10mm; }
.cover .eyebrow { font-family:var(--mono); font-size:8.6pt; letter-spacing:.16em; text-transform:uppercase; color:var(--purple); margin-bottom:7mm; }
.cover h1.title { font-family:var(--display); font-weight:900; font-size:40pt; line-height:1.02; color:var(--ink-strong); margin:0 0 6mm; letter-spacing:-.01em; }
.cover .subtitle { font-family:var(--display); font-weight:500; font-size:14.5pt; color:var(--ink); margin:0 0 3mm; max-width:140mm; }
.cover .lede { font-size:11pt; color:var(--ink-soft); max-width:140mm; margin:0 0 10mm; line-height:1.5; }
.cover .meta {
  position:absolute; bottom:24mm; left:24mm; right:24mm;
  border-top:1.5pt solid var(--gold); padding-top:4mm;
  display:flex; justify-content:space-between; gap:6mm;
  font-family:var(--mono); font-size:8pt; color:var(--ink-soft); letter-spacing:.03em;
}
.cover .meta span { flex:1; }
.cover .meta b { display:block; color:var(--ink-strong); font-weight:700; margin-top:1mm; }

/* WTF cover: the same elements on a dark panel, with the WTF?! art. */
.cover.wtf { background:var(--night); color:var(--night-text); padding:22mm 22mm 24mm; }
.cover.wtf .dots { position:absolute; top:0; left:0; right:0; bottom:0; opacity:.16;
  background-image:radial-gradient(circle, #F6C12B 1.2px, transparent 1.4px); background-size:9px 9px; }
.cover.wtf .glow { position:absolute; width:190mm; height:190mm; right:-70mm; top:-60mm; border-radius:50%;
  background:radial-gradient(circle, rgba(140,28,147,.55) 0%, rgba(116,18,127,.18) 45%, rgba(27,18,24,0) 70%); }
.cover.wtf .rule-top { height:5mm; border-bottom:1.2mm solid var(--purple); }
.cover.wtf .head { position:relative; display:flex; align-items:center; gap:6mm; margin-top:6mm; }
.cover.wtf img.logo { width:22mm; margin:0; }
.cover.wtf .eyebrow { color:var(--gold); margin:0; }
.cover.wtf .stamp { position:absolute; top:18mm; right:16mm; transform:rotate(6deg);
  border:2.2pt solid var(--gold); color:var(--gold); padding:2.2mm 3.6mm; border-radius:2mm;
  font-family:var(--mono); font-weight:700; font-size:9pt; letter-spacing:.12em; text-transform:uppercase; }
.cover.wtf .wtf-art { position:relative; font-family:var(--display); font-weight:900; font-size:124pt;
  line-height:.88; letter-spacing:-.03em; color:var(--cream); margin:16mm 0 0; }
.cover.wtf .wtf-art .t { color:var(--gold); }
.cover.wtf .wtf-art .q { color:var(--lilac); }
.cover h1.title::before { content:none; }
.cover h1.title { border-bottom:none; padding-bottom:0; }
.cover.wtf h1.title { position:relative; color:var(--cream); font-size:27pt; margin:5mm 0 4mm; }
.cover.wtf .subtitle { position:relative; color:var(--night-text); }
.cover.wtf .lede { position:relative; color:var(--night-muted); }
.cover.wtf .note { position:absolute; left:22mm; right:26mm; bottom:50mm; transform:rotate(-1.2deg);
  background:var(--gold); color:var(--ink-strong); padding:4.5mm 6mm; border-radius:1.5mm;
  box-shadow:1.4mm 1.8mm 0 var(--purple); font-size:10.5pt; line-height:1.4; }
.cover.wtf .note b { font-size:11.5pt; }
.cover.wtf .meta { color:var(--night-muted); border-top-color:var(--gold); }
.cover.wtf .meta b { color:var(--cream); }
.cover .credit { position:absolute; bottom:10mm; left:24mm; right:24mm; font-family:var(--mono); font-size:6pt; color:var(--ink-soft); letter-spacing:.04em; }
.cover.wtf .credit { left:22mm; color:var(--night-muted); }

.content { padding:0; }
h1, h2, h3, h4 { font-family:var(--display); color:var(--ink-strong); line-height:1.15; }
h1 { font-weight:900; font-size:21pt; margin:10mm 0 3mm; padding-bottom:2mm; border-bottom:2.5pt solid var(--gold); page-break-after:avoid; }
h1::before { content:""; display:inline-block; width:3mm; height:3mm; background:var(--purple); margin-right:3mm; vertical-align:middle; }
h2 { font-weight:700; font-size:14pt; margin:7mm 0 2mm; padding-left:3mm; border-left:3pt solid var(--gold); page-break-after:avoid; }
h3 { font-weight:700; font-size:11.5pt; margin:5mm 0 1.5mm; page-break-after:avoid; }
h4 { font-weight:700; font-size:10.5pt; color:var(--ink-soft); margin:4mm 0 1mm; }
p { margin:0 0 2.6mm; }
strong { font-weight:700; color:var(--ink-strong); }
em { font-style:italic; }
a { color:var(--purple); text-decoration:none; border-bottom:1pt solid var(--gold); }
ul, ol { margin:0 0 3mm; padding-left:6mm; }
li { margin:.8mm 0; }
ul li::marker { color:var(--purple); }
ol li::marker { color:var(--purple); font-weight:700; }
hr { border:none; border-top:1pt solid var(--hair); margin:6mm 0; }

code { font-family:var(--mono); font-size:8.2pt; background:var(--input); color:var(--purple-deep); padding:.3mm .15em; border-radius:2px; }
pre { background:var(--muted); border:1pt solid var(--hair); border-left:3pt solid var(--purple); border-radius:3px; padding:3mm 4mm; overflow:hidden; page-break-inside:avoid; }
pre code { background:none; color:var(--ink); font-size:8pt; padding:0; line-height:1.45; }

blockquote { margin:3mm 0; padding:2mm 4mm; background:var(--card); border-left:3pt solid var(--purple); color:var(--ink-soft); }
blockquote p { margin:1mm 0; }

table { width:100%; border-collapse:collapse; margin:3mm 0 4mm; font-size:8.6pt; }
tr { page-break-inside:avoid; }
thead th { font-family:var(--display); font-weight:700; font-size:8.4pt; background:var(--gold); color:var(--ink-strong); text-align:left; padding:1.6mm 2.4mm; }
tbody td { padding:1.4mm 2.4mm; border-bottom:.6pt solid var(--hair); vertical-align:top; }
tbody tr:nth-child(even) { background:var(--input); }
tbody code { font-size:7.6pt; }
.content > h1:first-child { margin-top:0; }
"""
    )


PART_BREAK_CSS = ".content > h1 ~ h1 { break-before:page; margin-top:0; }\n"


def _css_string(text: str) -> str:
    """Escape ``text`` for a double-quoted CSS string inside a <style> element.

    HTML entities are not decoded there, so escape for CSS: backslash and quote,
    drop line breaks, and write ``<`` as a CSS escape so ``</style>`` cannot occur.
    """
    text = " ".join(text.splitlines())
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("<", "\\3c ")


def _plain_title(title: str) -> str:
    """The cover title as plain text: tags stripped, entities decoded, spaces collapsed."""
    return " ".join(_html.unescape(re.sub(r"<[^>]*>", " ", title)).split())


def _guarded_url_fetcher(weasyprint: Any, roots: list[Path]) -> Any:
    """A WeasyPrint URL fetcher that reads only ``data:`` and ``file:`` URLs under ``roots``."""

    def check(url: str) -> None:
        parsed = urlparse(url)
        if parsed.scheme == "data":
            return
        if parsed.scheme == "file" and parsed.netloc in ("", "localhost"):
            path = Path(url2pathname(unquote(parsed.path))).resolve()
            if any(path.is_relative_to(root) for root in roots):
                return
        raise ValueError(f"refused to fetch {url!r}: only data: and file: URLs under {', '.join(map(str, roots))}")

    fetcher_class = getattr(weasyprint, "URLFetcher", None)
    if fetcher_class is not None:  # WeasyPrint 67+: a URLFetcher subclass

        class GuardedFetcher(fetcher_class):  # type: ignore[misc, valid-type]
            def fetch(self, url: str, headers: Any = None) -> Any:
                check(url)
                return super().fetch(url, headers)

        return GuardedFetcher(allowed_protocols=("file", "data"))

    default = weasyprint.default_url_fetcher  # older WeasyPrint: a plain function

    def fetch(url: str, *args: Any, **kwargs: Any) -> Any:
        check(url)
        return default(url, *args, **kwargs)

    return fetch


def _raw_to_text(node: Any) -> Any:
    """Turn every raw (HTML) node of a pandoc JSON AST into literal text."""
    if isinstance(node, list):
        return [_raw_to_text(n) for n in node]
    if not isinstance(node, dict):
        return node
    if node.get("t") == "RawInline":
        return {"t": "Str", "c": node["c"][1]}
    if node.get("t") == "RawBlock":
        return {"t": "Para", "c": [{"t": "Str", "c": node["c"][1].rstrip("\n")}]}
    return {k: _raw_to_text(v) for k, v in node.items()}


def _markdown_to_html(source: Path) -> str:
    """GFM to an HTML fragment, with raw HTML in the source rendered as text.

    ``-f gfm-raw_html`` asks pandoc not to pass raw HTML through, but some pandoc
    releases (3.1.x) still emit it from the gfm reader, so the AST is also filtered:
    any raw node that survives becomes literal text.
    """

    def pandoc(*args: str, stdin: str | None = None) -> str:
        return subprocess.run(["pandoc", *args], input=stdin, check=True, capture_output=True, text=True).stdout

    ast = json.loads(pandoc("-f", "gfm-raw_html", "-t", "json", str(source)))
    return pandoc("-f", "json", "-t", "html5", stdin=json.dumps(_raw_to_text(ast)))


def _cover(args: argparse.Namespace, logo: Path) -> str:
    if not args.title:
        return ""
    meta = "".join(f"<span>{_html.escape(k)}<b>{_html.escape(v)}</b></span>" for k, v in (args.meta or []))
    logo_tag = f'<img class="logo" src="{logo.as_uri()}" alt="Open Kitty">' if logo.is_file() else ""
    credit = f'<div class="credit">{_html.escape(SHIELD_ATTRIBUTION)}</div>' if logo_tag else ""
    eyebrow = f'<div class="eyebrow">{_html.escape(args.eyebrow)}</div>'
    tail = (
        f'<h1 class="title">{args.title}</h1>'
        f'<div class="subtitle">{_html.escape(args.subtitle)}</div>'
        f'<p class="lede">{_html.escape(args.lede)}</p>'
    )
    if args.cover == "wtf":
        stamp = f'<div class="stamp">{_html.escape(args.stamp)}</div>' if args.stamp else ""
        note = f'<div class="note">{args.note}</div>' if args.note else ""
        return (
            '<section class="cover wtf"><div class="dots"></div><div class="glow"></div><div class="rule-top"></div>'
            f'<div class="head">{logo_tag}{eyebrow}</div>{stamp}'
            '<div class="wtf-art">W<span class="t">T</span>F<span class="q">?!</span></div>'
            f'{tail}{note}<div class="meta">{meta}</div>{credit}</section>'
        )
    return (
        f'<section class="cover"><div class="rule-top"></div>{logo_tag}{eyebrow}{tail}'
        f'<div class="meta">{meta}</div>{credit}</section>'
    )


def build(args: argparse.Namespace) -> int:
    if args.cover == "wtf" and not args.title:
        print("error: --cover wtf needs --title (without a title there is no cover)", file=sys.stderr)
        return 2
    try:
        import weasyprint  # type: ignore  # optional runtime dependency without stubs
    except ImportError:
        print(
            "error: weasyprint is not importable; install it (pip install weasyprint) or run this "
            "with a Python that has it (the weasyprint CLI is not used)",
            file=sys.stderr,
        )
        return 1
    design = Path(args.design_repo).resolve()
    fonts = design / "fonts"
    logo = design / "assets/shield/open-kitty-shield.svg"
    if not fonts.is_dir():
        print(f"warning: Open Kitty fonts not found under {fonts}; PDF will use fallback faces", file=sys.stderr)

    body = _markdown_to_html(Path(args.input).resolve())

    css = _css(fonts).replace("__FOOTER__", _css_string(args.footer_center))
    if not args.no_part_breaks:
        css += PART_BREAK_CSS
    title = args.html_title or _plain_title(args.title) or Path(args.input).stem
    if not args.html_title and args.title and args.cover == "wtf":
        title = f"WTF {title}"  # the cover reads "WTF?!" then the title
    doc = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{_html.escape(title)}</title>"
        f"<style>{css}</style></head><body>{_cover(args, logo)}"
        f'<section class="content">{body}</section></body></html>'
    )

    out = Path(args.output).resolve()
    tmp_html = out.with_suffix(".build.html")
    tmp_html.write_text(doc, encoding="utf-8")
    fetcher = _guarded_url_fetcher(weasyprint, [design, tmp_html.parent])
    try:
        weasyprint.HTML(filename=str(tmp_html), url_fetcher=fetcher).write_pdf(str(out))
    finally:
        if not args.keep_html:
            tmp_html.unlink(missing_ok=True)
    print(f"wrote {out}")
    return 0


def _meta_pair(value: str) -> tuple[str, str]:
    label, _, val = value.partition("=")
    return label.strip(), val.strip()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Render Markdown to an Open Kitty branded PDF.")
    p.add_argument("--input", required=True, help="source Markdown file")
    p.add_argument("--output", required=True, help="destination PDF path")
    p.add_argument("--title", default="", help="cover title (HTML allowed for line breaks); omit for no cover")
    p.add_argument("--html-title", default="", help="document <title>; defaults to the cover title as plain text (prefixed 'WTF' on the wtf cover), else the input file name")
    p.add_argument("--subtitle", default="")
    p.add_argument("--lede", default="")
    p.add_argument("--eyebrow", default="Open Kitty · Executive Debrief")
    p.add_argument("--footer-center", default="OPEN KITTY", help="centred running-footer label")
    p.add_argument("--meta", type=_meta_pair, action="append", help="cover meta chip 'LABEL=value' (repeatable)")
    p.add_argument("--cover", choices=("plain", "wtf"), default="plain", help="cover style; wtf needs --title")
    p.add_argument("--stamp", default="", help="wtf cover: text of the rotated stamp")
    p.add_argument("--note", default="", help="wtf cover: pinned note (HTML allowed), e.g. the one-line answer")
    p.add_argument("--design-repo", default=str(_default_design_repo()), help="path to the open-kitty-design repo (fonts and shield)")
    p.add_argument("--keep-html", action="store_true", help="keep the intermediate HTML beside the PDF")
    p.add_argument("--no-part-breaks", action="store_true", help="do not start each part title (level-one heading) after the first on a new page")
    return build(p.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
