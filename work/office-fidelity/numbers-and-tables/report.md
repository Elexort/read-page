# Report: raised figures, captioned tables, NUL, three libraries less

Branch `numbers-and-tables`, `dev` merged in. All four parts are done. Questions: none.

## What was done

1. **Raised figures.** One rule, `docreaders.raised()`: `^` where a raised figure would join a number (`10^6`, `10^−23`, `2^(3)3^2`) or is a
   note's figure after a word (`England^1,5`); `m3`, `km2`, `x2`, `Ca2+`, `1st` stay. A reader marks what the file raises (`up()`),
   `docreaders.read()` settles the marks once. Word (runs and styles), Excel (rich text), PowerPoint, charts, ODF, RTF, EPUB; PDF by
   MuPDF's flag together with the letters' size (`pdftables.page_text()`, `raised_lines()`), in its text and in its tables.
2. **Tables one cell a line.** The cause on x5: the layout model takes Table III and the chart under it for one picture, and Tables
   I and II, with a caption between, for one box. The mend, for all PDFs: `pdftables.captioned()` finds a table with no box by its caption and its
   rulings and cuts a box at a caption inside it; the grid comes from the model's own part for grids.
3. **NUL** is taken out in `doc_text()`, for every kind of document. On p4 it was a large sign of a formula.
4. **`--setup`** installs 49 packages, not 54: `python-docx`, `openpyxl`, `python-pptx`, and `xlsxwriter`, `et-xmlfile`
   that they brought. The suites and CI keep them as their own tools. An environment made before goes on working; the next `--setup`
   makes a new one beside it (41 s from uv's cache).

## How it was checked

| What | Before | After |
|---|---|---|
| Tables in 82 PDFs, 1,577 pages | 588 | 600, no word lost or added |
| Papers' rows whole (889) | 652, 73 % | 664, 75 % |
| Printed tables' rows whole (250) | 248, 99 % | 248, 99 % |
| CPU of the tables' step on those 82 PDFs | 771 s | 767 s |
| Whole read of x5, two rounds of 4: the fastest | 5.6 s, 5.6 s | 5.8 s, 6.0 s (+3 %, +7 %) |
| The same of p4 | 9.8 s, 10.3 s | 10.1 s, 10.4 s (+3 %, +2 %) |
| 222 office, ODF, RTF and EPUB files, CPU | 50.0 s | 49.1 s |

- x5: Table III's rows whole in the first read's `content.md`, Tables I and II two correct tables.
- How often a table was missed: seven of some 590 had no box, three boxes held two tables (about 1.7 %). 16 of the 82 PDFs were fetched after the rule was
  written; they gave three of the finds and one fault, mended since.
- Raised figures: in the 222 files (the 20 of the blind reading among them) every figure that the XML raises is seen by the reader; the words
  are the same but for `^`. PDFs: in six papers no power of a number that ar5iv's HTML has is missed; 0 of the 66 PDFs' pages
  has the sign at a wrong place. The cost is not measurable.
- `--setup` in an empty folder, removed since. Windows: ends well, 4 of 4 engines answer, a DOCX, an XLSX and a PPTX are read by it. WSL Debian: the
  same, and a PDF. The gain is small: **1.2 MB of download, 6 MB on disk, no time that can be measured** (the package step took 1,996 s against
  1,969 s, both run at once on a slow network). The sizes that README and `ownenv` name stay true.
- Suites on the merged version: docreaders 177, office 94, contract 309, fixes 228, environment 304, setup_audit 40, mcp_smoke 44,
  blocks 149, images 56, security 123, statuses 129, cjk 233, props 85, sources 110, deadline 22: no failure. The lint is clean; the leak
  scan of `dev..HEAD` found nothing.
- **`tests/formats.py` is not green**: 221 ok and 1 failed, then 220 and 2, on the final code. No check of this work fails. The two:
  how much slower the slower cores are (`hostmem.core_speed()`, a file not touched here), and the 300,000-row workbook at a deadline of 2 s
  (empty in the suite, twice). Both passed in other runs of this branch. The workbook run by itself, 7 times on each code, was read in all 14;
  its reader takes the same CPU, 1.8-1.9 s, in both. Other workers loaded the computer all the while; the old code's whole suite was not run beside
  it, so run this suite once more on a quiet computer.

## Review

Opus, high effort; twice (the change, then its rework). Accepted and mended: the sign put on the same digits earlier on a page
(`210^6 people`); a raised `#` or `+` at a line's start not escaped; a table running on over prose; a caption of two lines at a cut; an
italic raised figure; quadratic time in `rulings()` and `caption_rest()`; a page drawn once for each table; a page with `/Rotate`; a wrapped
cell taken for prose; a plot of many squares that switched the search off. The mends of the second look's findings follow the reviewer's
proposals and were run on the reviewer's own cases, but were not reviewed a third time. Not taken: a tower of
powers (`2^(2^3)` comes as `2^23`), rare.

## Doubtful, or left

- A table with a caption and no rulings, that the model does not see, is still one cell a line. One table of the
  82 PDFs with an odd layout (the caption far from the rulings' width) is left so on purpose: the rule gave a part of it.
- `pdftables.model_grid()` reaches a private part of pymupdf.layout 1.28 (debt). If it is gone after a move of the pin, a read goes on without
  these tables; `tests/formats.py` fails then, but only under a Python with pymupdf4llm, which CI has not.
- A single note after a one-letter word (`Hepatitis B` with note 1) stays `B1`: the rule cannot tell it from a power.
- Not looked at: Word's `w:position`, an Excel cell raised as a whole, a CSS class of an EPUB, `--alternate`'s Markdown.
- `siteapi.py` has a `^` rule of its own for PubMed's `<sup>` (debt): it goes when web pages take `docreaders.raised()`.
- `docs/sites.md`, the row of the BIS workbook, still expects `document (openpyxl)`: no longer possible.

## Lines proposed

- `ARCHITECTURE.md`, a small job or a mechanism: "**A raised figure** (10⁶, a note's number): mark the piece with `docreaders.up()`, and
  `docreaders.raised_figures()` on the whole text writes `^` or nothing; the rule is `docreaders.raised()` alone."
- `ARCHITECTURE.md`, the table of modules, `pdftables.py`: "the PDF layout model's process; a PDF page's text with its raised figures".
- `ROADMAP.md`: strike "whether python-docx, openpyxl and python-pptx leave the environment"; add to the web page's item that
  `<sup>` goes through `docreaders.raised()`.
