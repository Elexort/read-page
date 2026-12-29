# Report: office-fidelity

All three portions are done on the branch `office-fidelity`: A 6d1e2b4; B 51a0651, 42ecc0f, ab77514; C 460a1b5, 5f4ec3a,
90043ed. Not pushed, not merged. "Before" is the code of 56a45ec, "after" that of 90043ed. Rows are those of
`measure/report.md`; how to repeat a figure: `measure/README.md`.

## The outcome

**Against Firecrawl's `anydoc`**, blind, once, on twenty files drawn before any program had read them: ours chosen 14
times (7 clear, 7 slight), theirs 0, no difference 6. On ten other files 0.5.5 had stood 5 : 4 : 1. The bar is met.
- What this does not say: many of the reasons are what 0.5.5 had already (a sheet's name, a slide's number, a picture at
  its place), and theirs lacks. Against 0.5.5 the gain is in the table below, not in these twenty pairs.
- One reader gave the choice of pair 08 under the wrong letter (its reasons described our text); the pair was read anew
  by another, which chose ours. Four Sonnet readers had five pairs each.
- "Nobody has looked at them": as part of the pool they were drawn from they had been through bulk runs (number formats,
  the reviewer's comparison of words). Nobody had read a text of theirs. Two of the six .docx are near-identical forms.
- What theirs has and ours has not, all of it named by the readers as slight or a matter of looks: line breaks inside a
  cell as `<br>` (ours: ` • `), empty rows of a sheet kept, bold and italics.

**On the 114 files**, before -> after:

| Row | What | Before | After |
|---|---|---|---|
| 1 | .doc, .xls, .ppt named for what they are | 0 of 18 | 18 of 18 |
| 2 | xlsx: cells as the sheet shows them | 278,742 of 357,998 | 352,541 of 361,419 |
| 3 | xlsx: cells wrong / in another column / missing from their row | 1,974 / 7,124 / 5,438 | 0 / 0 / 0 |
| 3 | ods: the same | 470 / 314 / 81,445 | 0 / 0 / 0 |
| 4 | xlsx: hidden sheets told; files whose hidden rows or columns hold something told | 0 of 12; 0 of 3 | 12 of 12; 3 |
| 5 | slide titles as headings: pptx; odp | 0 of 136; 0 of 90 | 134; 79 |
| 6 | charts and SmartArt: docx; pptx | 16 of 37; 2 of 12 | 36; 12 |
| 7 | links with their address: docx; pptx | 66 of 115; 37 of 91 | 115; 90 |
| 8 | docx: notes tied to their place | 0 of 20 | 20 |
| 10 | docx: pictures placed | 34 of 48 | 48 |
| 14 | docx: headings (false ones) | 0 of 201 (3) | 154 (0) |
| 16 | list items: docx; pptx | 0 of 381; 0 of 159 | 377; 153 |
| 16 | items at their depth: docx; pptx | 0 of 12; 0 of 19 | 12; 19 |

- No word was lost: the words found stay the same or grow in every kind; whole table rows too (docx 126 of 127, the same
  one before; pptx 81 of 81; merged rows all).
- **Every number that differs from LibreOffice's was looked at**: 7,838 are dates, ours in ISO; 1,036 are values below
  0.0001, ours `1.2E-06`, theirs a row of zeros; 4 are text (a link, the name of an error). None is another number.
- Automatic numbers of paragraphs: 247 equal to LibreOffice's, none different, 6 not found by the check, for they are
  typed by hand in the file.
- The 47 headings "missing" in docx: numbered clauses of one contract set in a heading's style (kept as paragraphs with
  their number, see below) and one style of its own with no level. The
  11 titles in odp: ten slides of a bilingual deck have two title boxes, and the second stands as text; one title is over
  200 characters and stays a paragraph.
- Time: the 114 reads together 258 s before, 219 s after; the slowest 11.6 s before, 4.6 s after.
- On the twenty new files the same count: docx headings 0 -> 29 of 30, notes 0 -> 16 of 16, links 11 -> 14 of 14; pptx
  titles 0 -> 33 of 33; odp 0 -> 13 of 13; xlsx cells as shown 68,516 -> 71,822 of 77,934, none wrong (the rest: 5,364
  ISO dates, 748 small values).

**Checks.** `tests/office.py` is new (91 checks). At 90043ed, each with 0 failed: office 91, docreaders 172, formats 209,
contract 303, blocks 148, props 85, fixes 228, mcp_smoke 44, setup_audit 40, images 56, reading 78, cjk 233, security 123.
The other suites were not run. The timing checks of docreaders and formats fail on this machine under load or on its slow
cores, and pass on the fast ones alone. Lint (ruff, vermin 3.8) clean. Two
Opus reviews, of B and of C, each with a second round on the mends; the last mends of C (90043ed: a list named without a
level takes its style's level) are what the reviewer proposed, checked against LibreOffice on made files and not reviewed
a third time. **Not checked**: Word, Excel and PowerPoint themselves (every truth is the file's XML or LibreOffice), macOS.

## By portions: what was decided beyond the brief, or otherwise

- **A.** Hidden rows and columns of xlsx, and the mark of an embedded file, came in B with the new reader. A's commit left
  `tests/formats.py` crashing at one check; mended in B.
- **B.** A new module, `scripts/officexml.py`: Word, Excel and PowerPoint read from their XML with the standard library,
  in the document readers' child process and under its limits. The links, notes and charts of Word, and hidden rows and
  comments of Excel, would each have needed a second pass beside python-docx and openpyxl; now one pass does it, and these
  files are read without `--setup`. Rows 18 (a merged cell's text once) and 21 (alternative text) came free with it.
- **B.** Word's hidden text is left out and counted in the `document:` line; form fields give their value.
- **C.** Row 15 is done: a column with no text stays when it stands between columns that have some; one at the right
  edge does not, for there it is noise. A cell's paragraphs are told apart by ` • `.
- **C.** A paragraph in a heading's style and longer than 120 characters is a paragraph with its number, not a heading:
  contracts set whole clauses so. At a longer bound the count is 180 of 201, and an outline of sentences.
- **C.** An automatic number whose kind we do not know is a bullet, and the `document:` line counts them. Where LibreOffice
  departs from ISO 29500 (`lvlRestart`, deleted paragraphs) ours follows the standard: `docs/documents.md`.

## Advice on the rows left out

- **19, superscripts written flat: worth doing**, as an item of its own. In one of the twenty new files both programs give
  "106 K" for 10⁶ K and "1013" for 10¹³ in five places; the reader called it heavy, and it is a wrong number told as
  right. The rule I advise: mark a superscript only where it joins a digit (`10^6`, `10^-23`) or is a note's figure after a
  word (`England^1,5`); leave `m3`, `1st` as they are. About 8 lines a reader, five readers. The form `^` is the
  developer's to decide.
- **20, headers and footers: worth little**. Give each distinct one once, at the end, without page numbers: about 15 lines
  a reader. In the new files it would add a report's number and its funding line in one, a document's name in another.
- **Rows whose first cell is empty** start with ` | `, which a Markdown reader takes for the row's border, one column to
  the left. Known to `table-form`; a merged cell's text given once (row 18) makes such rows more frequent in Word.

## A long line that is code or data (the lead's second message)

`answer.split_long_lines()` now marks a table's row that it cuts: the next line begins `[row · goes on from column 7]`, or
`goes on in column 7` when one cell alone was too long. The cut takes one space's place, so the row is put together again
by joining the pieces with a space (a tab or two spaces at the cut would become one space). **This does not cover code and data**: there the pieces are still bare lines.
- What would fit: inside a fence, and on a line that begins as JSON does, every piece after the first begins with a marker
  `[line · goes on] `, and the whitespace at the cut stays at the end of the piece before; then taking out "line break +
  marker" gives the original to the byte.
- Cost: some 8 lines in that function, the marker's word in `tabs.STATE`, a line in `references/answer.md`, a check, an old
  against new run. No line moves that did not move already.
- How often: of 1,572 saved pages 25 have a line that long (58 lines), 2 of them in a fence, none JSON. The saved pages
  hold no raw JSON answers, so for the kind of address you met this count says nothing.

## Findings of the reviews not taken up, and what stays

- A .docx whose picture alone is damaged gives no `broken_archive`. A damaged sheet is named by its part, not its name.
- The format `mm:ss` keeps the hours. A date whose format has no year is given whole.
- Excel's placeholder text of a comment thread stays when the thread's own part is missing.
- An empty list item that carries a section break is counted (in `docs/documents.md`).
- pptx: a paragraph without a number between two that inherit theirs starts the count anew.
- odt: a numbered list inside a table's cell has bullets, not numbers (0.5.5 gave nothing).
- A shape cut in its middle by the time limit loses its earlier paragraphs; the answer says that it was cut.
- Bounds without a test that fails when they go: the 63 columns exactly, part of `lvlOverride`, a list's header.
- A sheet with 94 runs of hidden rows has 94 marker lines (the bound is 100, then one line at the sheet's heading).
- One picture used twice with two alternative texts has the first text in both markers: the picture code names a file
  once. Older than this work.

## To decide

1. **python-docx, openpyxl and python-pptx can leave the environment**: no code of `scripts/` uses them. I left them, for
   the lock is changed on the lead's word. Places: `envsetup.py` (the list of packages near line 63, the check near 3398),
   `tools/setup_lock.py` (its pins), `scripts/setup-lock.txt`, `README.md` (the row `pillow`, `psutil`). CI keeps them: the
   suites make their files with them. I advise it: fewer packages to fetch and to trust.
2. **The new module** (`skill-folder` decides such cases one by one): 1,943 lines. I advise to keep it; inside
   `readpage.py` or `docreaders.py` it would have doubled the debt named below.
3. The form of superscripts (row 19), and whether the marker for code and data is made, and where (`caller-size` works on
   the same function's sizes).

## Ready lines

`ARCHITECTURE.md`, the modules' table:
- `docreaders.py` | EPUB, ODT, ODS, ODP, RTF with the standard library, and the door to `officexml`, in a process with limits
- `officexml.py` | Word, Excel, PowerPoint from their XML: numbers as shown, links, notes, lists, charts, what is hidden

`ARCHITECTURE.md`, shared things:
- An office reader writes a table's row by `docreaders.md_table()`, a cell by `cell_line()`, a list by `officexml.list_block()`,
  a line that states something (`[sheet · hidden]`) by `state_marker()`, a Symbol-font character by `symbol()`: a new reader
  uses these.
- A row cut for its length begins its next line with `[row · goes on from column N]` (`answer.split_long_lines()`).

`ROADMAP.md`:
- `office-fidelity`: remove; done.
- New, `superscripts`: a raised figure that changes a number or a word is marked in Word, PowerPoint, ODF and RTF (row 19
  of `work/office-fidelity/measure/report.md`; five places in one deck of twenty new files). The form is to be decided.
- New or under `small-faults`: page headers and footers once, without page numbers (row 20); a second alternative text of one picture.
- `table-form`: a row whose first cell is empty begins with ` | ` (above).
- `lost-links-and-figures`: its sentence on hidden sheets and numbers "is done in `office-fidelity`" now refers to what is
  in the code (`docs/documents.md`).

Debt: the code that salvages a cut office archive (`readpage.py`, near 5480-5830) was shaped by what openpyxl refused; our
reader refuses less, so part of it may go. It hampers whoever changes how a damaged file is read.

## Left on disk

In the corpus folder, `office/`: the files, LibreOffice's exports, the texts of each way (`out/`), the code of "before" and
"final", and `unseen/` with the twenty files, the key and the readers' verdicts (`blind/`). The twenty are used up: they have
now been read. The caches of the runs are deleted.
