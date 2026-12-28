# Branded Document Generation

## Overview

Maintainer tooling for turning a Markdown source into an Open Kitty branded PDF.
The pipeline is a two-stage render: `pandoc` converts Markdown to HTML, then
WeasyPrint converts that HTML to a print-ready PDF that honours the brand's
`@page`, `@font-face`, and local-file rules. The generator script lives beside
this guide in the internal pack at `assets/open-kitty-branded-pdf.py`.
It replaces the former `spec-kitty-branded-pdf` generator, which took its fonts
and logo from `spec-kitty-design`; that repository is not incorporated, pending
rights clarification.

## When to use

Use this tool when a deliverable is audience-facing and warrants the Open Kitty
brand: release reports, development-cycle postmortems, announcements, and other
documents that leave the maintainer team. It first served the 3.2.6
development-cycle postmortem.

Do not reach for it for internal scratch, notes, or throwaway drafts. The
decision of *when* a deliverable warrants branding, and the review workflow
around it, belong to the `branded-deliverable` tactic; this guide is the *how*.

## Setup

- **`pandoc`** on PATH — Markdown (GFM) to HTML.
- **WeasyPrint** importable by the Python you run the generator with — HTML
  to PDF. A `weasyprint` CLI on PATH is not used: only the library takes the
  URL fetcher that confines what the render may read (see the cautions).
- **A checkout of `open-kitty/open-kitty-design`** — supplies the fonts
  (`fonts/dinish/`, `fonts/jetbrains-mono/`) and the shield
  (`assets/shield/open-kitty-shield.svg`). If the fonts are absent, WeasyPrint
  falls back to system faces and the PDF renders off-brand.

Install the Python dependencies into an environment that also has WeasyPrint's
native libraries available:

```bash
pip install weasyprint
# pandoc is a system package:
#   macOS:        brew install pandoc
#   Ubuntu/Debian: sudo apt install pandoc
# verification tools ship with poppler:
#   macOS:        brew install poppler
#   Ubuntu/Debian: sudo apt install poppler-utils
```

## Usage

The generator takes a Markdown input and a PDF output, plus optional cover and
running-footer metadata. A `--title` produces a full branded cover page; omit
it for a bare content render.

```bash
python assets/open-kitty-branded-pdf.py \
  --input report.md \
  --output report.pdf \
  --title "3.2.6 Cycle Report" \
  --subtitle "Development-cycle postmortem" \
  --lede "What shipped, what slipped, and what the team changed." \
  --eyebrow "Open Kitty · Release Report" \
  --footer-center "3.2.6 CYCLE REPORT" \
  --meta "DATE=2026-09-04" \
  --meta "AUTHOR=Maintainer team" \
  --design-repo /path/to/open-kitty-design
```

An executive debrief ("WTF happened with X") can take the WTF cover: the same
cover elements on a dark panel under a large "WTF?!", with a rotated stamp and
a pinned note for the one-line answer:

```bash
python assets/open-kitty-branded-pdf.py --input debrief.md --output debrief.pdf \
  --cover wtf --title "happened with the release" \
  --stamp "Intermittent report" \
  --note "<b>Did it ship? Not yet.</b> One sentence of why." \
  --meta "AS OF=2026-12-25 22:00 UTC" --meta "SCOPE=..." --meta "FOR=..."
```

Flags:

- `--input` / `--output` — required source Markdown and destination PDF.
- `--title` — cover title (HTML allowed for line breaks); omit for no cover page.
  With `--cover wtf` the title follows the "WTF?!" art, so start it with
  "happened"; `--cover wtf` without a `--title` is an error.
- `--subtitle`, `--lede`, `--eyebrow` — cover copy. The eyebrow renders in
  ALL-CAPS monospace with wide tracking.
- `--footer-center` — the centred running-footer label on every non-cover page.
- `--meta "LABEL=value"` — repeatable cover meta chip.
- `--cover plain|wtf` — cover style (default `plain`).
- `--stamp`, `--note` — the WTF cover's stamp text and pinned note (HTML
  allowed in the note).
- `--html-title` — the document title; defaults to the cover title as plain
  text (with "WTF" in front on the WTF cover), else the input file name.
- `--keep-html` — keep the intermediate HTML beside the PDF.
- `--no-part-breaks` — keep parts on the same page. By default each part title
  (a level-one heading) after the first starts a new page.
- `--design-repo` — path to the `open-kitty-design` repo. See the auto-detect
  note below.

## What the pipeline enforces

The generator bakes the Open Kitty print identity into the output, from the
tokens in `open-kitty-design` (`tokens/tokens.json`). These are constraints,
not suggestions:

- **Print treatment is light cream.** The page is the light `bg` token,
  `#FBF8F1`, with `#FFFDF8` cards and `#F3EDE0` shaded rows.
- **Gold leads, purple accents.** The gold fill `#F6C12B` carries the cover
  band, heading underlines and left-rules, and table headers; the Open Kitty
  purple `#74127F` carries list markers, part-title marks, quote rules and
  links. Neither is used as body text on cream.
- **Dark ink for headings and body.** Headings in `#170E10`, prose in
  `#2B2028`, secondary text in `#65565F`.
- **The WTF cover is the dark surface.** `#1B1218` with a gold dot field, a
  purple glow, a gold stamp and a gold note with a purple shadow.
- **Typefaces.** DINish for display, headings and body; JetBrains Mono for
  code, labels and the eyebrow. Both are loaded as local `@font-face` files from
  `open-kitty-design`, so an offline run stays on-brand.
- **No Spec Kitty brand assets.** The generator uses nothing from
  `spec-kitty-design` (logo, Falling Sky, Swansea, the Spec Kitty yellow).
- **Voice.** Composed, direct, concrete. Sentence case. No emoji. No
  exclamation marks. Source prose you feed the generator must already comply —
  the tool renders what you give it.

The brand authority for these values is the `open-kitty-design` repo:
`tokens/tokens.json` and `assets/INVENTORY.yaml`.

## Verifying the output

Do not trust that a PDF is correct because the command exited zero. Verify it:

```bash
# Confirm page count, size, and that a PDF was actually produced:
pdfinfo report.pdf

# Rasterise pages to PNG for a visual/design-review pass:
pdftoppm -png -r 150 report.pdf review-page
# produces review-page-1.png, review-page-2.png, ...
```

Rendering the pages to PNG is not optional polish — it is how the design-review
step in the `branded-deliverable` tactic inspects real output. A designer
review pass (profile `designer-dagmar`) on the rendered pages caught
eyebrow-contrast and body-measure issues that were invisible in the source
Markdown.

## Cautions

- **WeasyPrint must be importable; the CLI is not a fallback.** The generator
  renders in-process so it can confine what WeasyPrint reads, and stops with an
  error if `weasyprint` is not importable. A `weasyprint` CLI on PATH (often a
  pyenv shim) does not help: run the generator with the Python interpreter
  that has WeasyPrint installed.
- **Raw HTML in the source is not passed through.** It renders as literal
  text, and WeasyPrint may read only `file:` URLs inside the design repo and the
  output directory (plus `data:` URLs). A source cannot attach a local file
  (`<a rel="attachment">`) or fetch a remote image; network images and links to
  files elsewhere are skipped with a warning. Put a figure you need beside the
  output PDF and reference it with Markdown image syntax.
- **The shield carries an attribution.** It is CC BY 4.0; whenever the cover
  shows it, the generator prints its attribution from `assets/INVENTORY.yaml`
  in small type at the foot of the cover. Do not remove that line.
- **The design-repo auto-detect only finds a sibling checkout.** The generator
  walks parent directories looking for an `open-kitty-design` sibling. When you
  run it from elsewhere, pass `--design-repo` explicitly, or the fonts and shield
  will be missing and the PDF renders off-brand.
- **pandoc GFM breaks a bold span that starts with `~`.** A `**~...**` bold span
  placed immediately after another bold span on the same line can be
  mis-parsed by pandoc's GFM reader (the `~` is read as strikethrough). Reword
  the source so the two bold spans are not adjacent, or so the second does not
  lead with `~`.
