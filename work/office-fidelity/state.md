# State: office-fidelity

- Corpus (files, pool, LibreOffice's exports, outputs `out/WAY/ID`): the corpus folder outside git that the lead named, `office/`; copied 2026-12-29. `O` below.
- `measure/`: scripts and list to repeat the measurement (this machine's paths are arguments).

## Decisions
- Word gets a reader of its own XML (stdlib, in the readers' child process, bounds of docreaders) already in portion B, where its links, notes and charts are done; C adds headings, lists, numbers to it. No throwaway code beside python-docx.
- New module `scripts/officexml.py` (stdlib): Word, PowerPoint, Excel from their XML, charts, number formats; called by `docreaders.read()` in the readers' child process. Tell the lead in the report (ARCHITECTURE.md's table; item `skill-folder`). `office_fast()` stays the tests' entry.
- XLSX: own expat reader in place of openpyxl (hidden rows, comments, links would need a second pass otherwise). First compare: time, and every value equal to openpyxl's on the whole pool; keep what cut/salvaged workbooks say, the WIDTH join, time-out notes. If it is bad: openpyxl + a cache of formatters by `cell._style_id`.
- XLSX hidden rows and columns come with that reader, so in B, not A (say so in the report): a marker before each hidden run (up to 100 a sheet, else one at the heading), hidden columns by letters at the heading.
- The embedded files' marker of row 10 comes with B's Word reader too. DOCX links, notes `[^n]`, charts, SmartArt in B; headings, lists, numbers, merged cells (18), alt text (21) in C. No bold or italic.
- `|` in a cell is `\|`; a row starting with `#` is escaped. Number formats: plain shapes only, else the stored value; ISO dates.

## Where it stands
- [x] stage 0 (56a45ec); [x] A (6d1e2b4)
- [ ] B: committed 51a0651, measured (`after-b`); the Opus review is done (agent a08a8fbe95360c6bc, its scripts in the scratch `review-b/`), its findings being mended, then the re-review by the same agent (it writes its answer to a file):
  1 damaged workbook `ok` with nothing (zip_mend() no longer called); 2 chart's date1904; 3 parts missing or unlinked lost silently; 4 quadratic: `_BLANK`, `points()`, `linked_from()`/`add()`; 5 a slide cut by time lost whole; 6 a picture takes its neighbour's alt; 7 fractions of a second, `[m]`, E+00 rounding; 8 rows of 2-3 cells cut inside unmarked, prose with `|` in code taken for a row; 9 links on pictures, over paragraphs, pptx titles/shapes, `\l "x" \o "tip"`; 10 groups past CHART_ROWS silent, docs' limits wrong; 11 hMerge="0", chart title from a cell, sheet text box `#`, `\-` in cells, hidden shape, depth 100, broken sheet named by part; 12 THREADED unused, para() copy, own_doc(pictures=) carries lost; 7 places without a test (chart row cap, shape's link, text cap, threaded, sheet boxes, multi-level categories, chartex)
- [ ] C: headings, lists, automatic numbers (rows 14, 16; 18 and 21 are done in B); then row 15 if small; whether the three Office libraries leave the environment
- [ ] twenty unseen files, the blind reading  [ ] report
- Owed: an index in the corpus folder; adapt check/n.py, ten.py, marks.py to the final code; ARCHITECTURE.md's lines (docreaders, officexml, `office_fast`).

## For the report
- Figures before -> after-b: docx links 66 -> 115 of 115, pictures placed 34 -> 48 of 48, notes tied 0 -> 20 of 20, charts 16 -> 36 of 37 (the last a scorer's artefact); pptx titles 0 -> 134 of 136, links 37 -> 90 of 91, charts 2 -> 12 of 12; xlsx cells as shown 278,742 of 357,998 -> 352,541 of 361,419, the rest dates in ISO (7,838), 1e-06 where LibreOffice writes zeros (1,036), 4 text (a link, an error's name); wrong 1,974 -> 0, in another column 7,124 -> 0; hidden sheets told 0 -> 12 of 12. rtf words 2 more, nothing else moved. odt, ods as in A.
- Found on the way: a date format with no year ("1-2" typed as a range that Excel made a date) is given as the whole date; the sheet Dogs of xlsx-zen-por-be5122 has 94 runs of hidden rows, each marked.
- `tests/formats.py` as committed in A crashed at a sheet's name openpyxl refuses; mended in B.

## Added by the lead on 2026-12-29 (after the brief): the blind reading at the very end
- Once, with the finished code, on the twenty files nobody has looked at (the same twenty): pairs of our text and `light` (Firecrawl's `anydoc`, run as `run_ways.py` of `M` does; kit copied to `O/kit/joined`), order random, names hidden, judged by `reader` agents (Sonnet, medium, 4-5 pairs each) who may say "no difference"; the task worded as for `ten.py` (`reading-1.md`, `reading-2.md` of `M`), neutrally. The files are drawn before anyone knows how either way reads them.
- The bar: ours chosen no less often than theirs, and no text of ours lacks something of weight that theirs has. (0.5.5 on ten files: 5 : 4 : 1.)
- Where theirs is chosen: check the reason in the file itself, list it in the report with the smallest mend. "Slight" or "no difference" is no reason to change anything.
- What the improvements are for first of all (the developer): not worse than Firecrawl before independent judges, and better in what is really better, not merely different.
