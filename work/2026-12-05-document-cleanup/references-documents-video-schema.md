# Inventory: references/documents.md, references/video.md, references/manifest-schema.json

Read whole: the three files, SKILL.md, DECISIONS.md, ROADMAP.md. Code and tests were searched only for the
cheap checks in "Looks stale".

How to read the tables.

- Lines are the file's own line numbers. Where one very long line holds several stretches (documents.md lines 24
  and 34, and the table rows around them), the stretches are lettered `24a`, `24b` ... in the order they stand in
  the line, and each is named by its first words.
- "Share of the line" is an estimate from the length of the text; the line lengths themselves were measured with
  a regex length test (line 24 is 12-13 K characters, line 34 is 6-8 K, line 28 is 3-4 K, line 31 is 2-3 K,
  lines 23, 25, 26, 30, 33 and 36 are 1-2 K each, the rest of the table's lines are under 1 K).
- In the table of documents.md the three columns (Kind / Converter / Notes) are taken as one text per row; the
  Notes cell is marked where its kind differs from the Converter cell.
- DECISIONS.md and ROADMAP.md notes: the first words of the line that already says it, or `not in ...`.
- `KNOWN-ISSUES.md` no longer exists in the repository (checked: no such file at the root), so every mention of it
  is a pointer to nothing.

---

## 1. references/documents.md (197 lines, about 49 K characters)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1 | Documents: PDF, office, e-books, video | - | title | the file holds no video except one table row (37); video is video.md |
| 3-7 | (H1, opening) | USE + HISTORY | format detection order: magic bytes, Content-Type, extension; an archive's own `mimetype` says EPUB or ODT | HISTORY is the parenthesis on 5-7 ("an archive used to be an EPUB whatever its mimetype, an ODT came out empty"), about 15 % of the stretch |
| 9-14 | (H1, opening) | BUILD + USE | a document address that answers with a browser-pass page (PMC "Preparing to download", a proof of work): the browser takes it first, cookies are stored, the server is asked again; `signals.browser_step`; a step that needs a person stays what it is | the mechanism is BUILD; the last sentence and the field name are USE; ends in `KNOWN-ISSUES 424`; the same field is described in manifest-schema.json 319-321 |
| 16-19 | (H1, opening) | USE | a file on this machine: CLI path or `file://`, no network, copied never moved; over MCP only read-page's own folders | the MCP part is also in DECISIONS.md: "The MCP `read` tool opens only the skill's own page folders" |
| 21-22 | (table head) | - | | |
| 23a | table, PDF text layer | USE + HISTORY | converters (`pymupdf`, `pdftotext`); `signals.broken_pdf` cut vs damaged, what the answer says, `error` | HISTORY: "it was `empty`", the MuPDF 1.26 page-tree remark (BUILD) and `KNOWN-ISSUES 309`; about 45 % of the row |
| 23b | table, PDF text layer | USE | "Each page's start is marked ..." the `[page · 12]` marker, `[page · printed iv · 4]`, the header's converter names `document (pymupdf)`, `+ OCR` | `KNOWN-ISSUES 325`; markers are verified in code (see 5) |
| 23c | table, PDF text layer | BUILD | "A long PDF's outline with no headings names each block by its page and its first words past its running header" | `KNOWN-ISSUES 380`; short |
| 23n | table, PDF text layer, Notes | USE | the text layer is an approximation: ligatures and hyphenation break quotes | |
| 24a | table, PDF tables | BUILD + USE | when the tables step runs: `pymupdf4llm`'s layout model installed by `--setup`; which pages are asked (caption line, twelve lines of one number, eight rulings) | 4 % of the line; thresholds match code (`PDF_TABLE_NUMBERS = 12`, `PDF_TABLE_RULES = 8`); `KNOWN-ISSUES 322` |
| 24b | table, PDF tables | BUILD + MEASURE | "The model gives a table's box and its grid of cells; each cell gets ..." how words are put in cells, `split_rows`, `split_cols`, with counts (876 -> 892 of 1 051 rows; 654 -> 726 of 889; 1 -> 59 of 65) | 20 % of the line; about a quarter of the stretch is MEASURE (dated 2026-11-21, 11-26, 11-30); the conclusion (rules adopted) is stated only as the rules; `KNOWN-ISSUES 323`; DECISIONS.md has only "The model gives a table's box and grid; the page gives the words" |
| 24c | table, PDF tables | USE + BUILD | "The table stands as Markdown where those blocks stood, and only when its cells hold exactly their words ... the rest of the page is `pymupdf`'s text" | 2 % of the line |
| 24d | table, PDF tables, Notes | MEASURE | "`pymupdf`'s text has a table one cell a line. Measured 2026-11-19 on 94 tables ..." the A/B of table methods (pymupdf text 0 %, `find_tables()` 2 % and 65 %, pdfplumber, pymupdf4llm without and with the model 68 % and 99 %, with the page's words 74 % and 100 %), the busy-machine numbers, the two weak models asked for a cell | 22 % of the line; the conclusion IS stated nearby as a plain fact: its first sentence ("a table one cell a line") and 24a; also DECISIONS.md "A PDF's tables are laid out by pymupdf4llm's layout model on every read"; inside it two BUILD sentences ("A table whose box runs through a word of the page is left as text", ViT's headers) |
| 24e | table, PDF tables, Notes | BUILD (+ MEASURE inside) | "The model has 10 s a read, all the read's PDFs together ..." how the 10 s budget is scaled by each process's pace, crowding term `(processes + 1) / CPUs`, hybrid-CPU factor, Celeron and i7-12700K figures | 24 % of the line; DECISIONS.md: "The model's 10 s count its own work, scaled by its measured pace" and "On a hybrid CPU a background read plans for ..."; `KNOWN-ISSUES 288`, `283`; the same text is in code comments (`scripts/readpage.py` 7195-7245) |
| 24f | table, PDF tables, Notes | BUILD | "The pages go to as many model processes as the CPUs and the memory hold ..." 85 % of CPUs, 80 % of free memory and of commit, `scripts/hostmem.py`, `tables-procs.json`, per-process memory figures, when a new process may start, a failed page goes to another once | 27 % of the line; DECISIONS.md: "Table pages go to as many model processes as 85 % of the CPUs, within 80 % of the free memory"; `KNOWN-ISSUES 242, 283, 314, 316, 317`, `row 270, 272`; no user action in it |
| 24g | table, PDF tables, Notes | MEASURE + HISTORY | "Measured 2026-11-27 against one process ..." times with 8 processes, on 4 big cores, an N100, a Celeron; then "Before, 0.14-1.0 s a page ..." the figures of the single-process design | 15 % of the line; HISTORY is the "Before" part and `row 271`; the conclusion (processes help) is not stated as a plain fact in this file, only in DECISIONS.md |
| 24h | table, PDF tables, Notes | BUILD + USE + MEASURE | "A page over 8 000 vector paths or 2 000 words in one block is not asked in a read's time" -> `signals.tables.heavy`; the model's process is killed when time is up | 5 %; limits match code (`PDF_TABLE_PATHS = 8000`, `PDF_TABLE_WORDS = 2000`); 20 010 strokes / 5 010 strokes are MEASURE |
| 24i | table, PDF tables, Notes | USE | "Pages not laid out are named in `signals.tables.left` ... `signals.tables.error` ... `READ_PAGE_SKIP=tables` turns the step off" | 4 % of the line; `--download` lays them all out; page lists are ranges |
| 24j | table, PDF tables, Notes | DECISION | "`find_tables()` with the model switched on is not used: its cells came out scrambled" | not in DECISIONS.md (nearest: "PyMuPDF's `find_tables()` 2 % and 65 %" about the plain method) |
| 25a | table, PDF with `--alternate` | BUILD + USE | how `--alternate` reads: a warm-up call of two pages, then calls of at most ten pages, headings levelled across calls; pages no call reached stay `pymupdf`'s text and are named; a scan goes to OCR; the Markdown is taken only when it kept half the words | the heading-level remark (Attention, GPT-3, BERT, NIST 800-63B, "90 heading lines") is MEASURE, about 15 %; constants `PDF_MARKDOWN_WARMUP = 2`, `PDF_MARKDOWN_CALL = 10` match |
| 25b | table, `--alternate`, Notes | MEASURE | "0.2-0.5 s a page. Measured 2026-11-19 on five PDFs ..." headings 9-145 against none; 600 pages of tables; four reads of GPT-3 on two slow cores | the "0.2-0.5 s a page" is a plain fact; the rest is dated runs; not in DECISIONS.md |
| 26 | table, RTF | BUILD + USE | which RTF constructs the reader keeps (`\cellx`, `\listtext`, `\ansicpg`, `\uN`, `wzDescription` ...); hidden text and headers out; pictures written to `img/` and marked; WMF/EMF/PICT named `[a picture in WMF, not shown]`; limits 1 000 pictures, 32 MB each, 128 MB; `docreaders.rtf_plain` as fallback | about 60 % control-word detail (BUILD), 40 % what a reader of the answer sees (USE); limits match `docreaders.py` 49-77 |
| 27 | table, ODT | BUILD + USE | `content.xml` with `styles.xml`: headings, lists, tables, notes at the end, pictures, formulas as StarMath; tracked deletions and comments out | short |
| 28a | table, ODS, ODP | BUILD + USE | how a spreadsheet and a slide deck are read and what the answer looks like (`## its name`, `[^1]` comments, `## Slide N`, `notes: `), caps (512 MB content.xml, 2 000 000 / 4 000 000 cells, 250 000 / 1 000 000 for repeats, 32 / 128 MB text), external-link cache left out | half of the row; the output shapes are USE, the caps and "read as it unpacks" are BUILD; caps match code; the same caps are repeated in 31b |
| 28b | table, ODS, ODP, Notes | MEASURE | "measured 2026-11-21 against the plain reader ..." and "Measured 2026-11-26 on real files - 34 workbooks ... and 16 decks" | 45 % of the row; the sentences "Charts are left out" (USE) and "The plain reader is what is left when the reader breaks" (BUILD) are the only plain facts; conclusion not stated elsewhere |
| 29 | table, PDF scanned | USE + BUILD | render page to PNG and OCR (`tesserocr`, else `tesseract`); `missing: no text layer`; 150 dpi; a page over 25 million pixels is rendered at fewer dots | `KNOWN-ISSUES 311` (HISTORY, one example of a 200 x 200 in page = 2.7 GB); "33 ms, ~18 KB per page" is a small MEASURE; `OCR_RENDER_PIXELS = 25000000` matches |
| 30 | table, DOCX / PPTX / XLSX | BUILD + USE + HISTORY | converter order; how formulas appear (`(a+b)/(c-d)`, `root(3, x)` ...), what python-docx misses; XLSX: sheet size taken from the cells not `<dimension>`, 1 024 columns, clock every 256 rows; `office_plain`; pandoc/markitdown as last resort | HISTORY: openpyxl's padding to `A1:XFD1048576` (`KNOWN-ISSUES 304`); one clause of MEASURE ("on 136 formulas all present ... 42 % of pandoc's TeX"); Notes cell "tables survive; layout does not" is USE |
| 31a | table, EPUB | BUILD + USE | what the EPUB reader reads and keeps (spine, nav left out, tables, pictures as markers, MathML alt text, notes) | |
| 31b | table, EPUB, Notes | USE + BUILD | "Our readers' bounds:" the list of caps for all of the readers (part 32 MB, archive 128 MB, grid 250 000 cells, row 1 024 columns, tag 8 KB, nesting 100, 10 s, 2 GB memory) | caps are limits, so USE by the definition, but half of it is internal (tree holds 100 000 elements, a row of 800 000 cells took 365 MB -> 30; `KNOWN-ISSUES 312`); all numbers checked against `docreaders.py` 49-77: they hold |
| 31c | table, EPUB, Notes | BUILD + MEASURE | the 2 GB memory limit by OS (RLIMIT_AS, Job Object, none on macOS and why); "start 143 -> 154 ms" | 40 % of the row |
| 32 | table, plain ZIP | USE | `zip_text()`: files listed, text of up to 30, 20 MB a member, 60 MB in all | numbers match `readpage.py` 7137-7157 |
| 33a | table, a member's name | BUILD | the order in which code pages are tried for ZIP member names (UTF-8, Shift-JIS, ..., CP866, CP737, GBK ...), `fix_zip_names`, `zip_name` | pure algorithm; about 70 % of the row |
| 33b | table, a member's name, Notes | USE + MEASURE | what stays as it is (ASCII, CP437 accents); "Measured 2026-11-22 on 185 names ... 1 458 of 1 536 right"; "What the bytes cannot tell" (Korean alone read as GBK, 仕様書, Öl.txt) | the last part is a limitation (USE) |
| 34a | table, archive cut/damaged/no ZIP | BUILD + USE | `zip_whole()`: an archive `zipfile` cannot open is read member by member from local headers | 5 % of the line |
| 34b | table, archive ... | BUILD + HISTORY | "An office package is made to hold together from the parts it has ..." relationships, sheet lists, `[Content_Types].xml` repaired | 20 % of the line; every clause names what openpyxl or python-docx did before ("openpyxl stopped at one", "read nothing") |
| 34c | table, archive ... | BUILD + USE | the member the archive was cut in is read as far as it arrived; shared strings; `[lost]`; `signals.broken_archive.lost_strings` | 10 %; HISTORY clause "openpyxl stopped at the first such cell" |
| 34d | table, archive ... | USE + BUILD | the markers a cut leaves: `[rows · lost in the cut · 54-78954 · Third]`, `[sheet · lost in the cut · Fourth]`, `order unknown`; where the totals come from (`<dimension>`, settings.xml, meta.xml); 50 named at most | 25 % of the line; markers exist in `docreaders.py` 2749-2775; "the 40-word rule" is undefined here (defined in answer.md 179, 185); `KNOWN-ISSUES 313` is a hostile-input story |
| 34e | table, archive ... | MEASURE | "Measured 2026-11-26 on the 9 workbooks cut at 21 points (189 cuts ...)" up to "through the CLI, 45 real cuts are `ok` 42 times, 16 before" | 25 % of the line; conclusion ("what is built") is stated only through the earlier clauses; not in DECISIONS.md |
| 34f | table, archive ... | USE + BUILD + HISTORY | files with members that do not unpack (`zip_mend()`), a cut transfer ("it was `too_large` or `error` with nothing read", advice `--refresh` / `--download`), a name that says ZIP and is not (Word 97-2003, encrypted Office, gzip ...) | 8 % |
| 34g | table, archive ..., Notes | USE + BUILD | `signals.broken_archive` fields; under 40 words of whole members is `error`, more is `ok`; the advice's content; limits 32 MB / 128 MB / 10 000 members / 256 MB; no pandoc or markitdown asked | 15 %; ends in a small MEASURE ("Measured 2026-11-21/22: 10 000 members in 0.3 s ...") |
| 35 | table, DOCX footnotes | BUILD | `word/footnotes.xml` + `endnotes.xml` read through `zipfile` by `docx_notes()` | one clause of MEASURE (the "extra 13 %" markitdown reported) |
| 36 | table, images inside a document | BUILD + USE | `zip_images()` reads media into `img/`; picture order from `a:blip` / the EPUB spine (`picture-order`, 10 s); 250 MB cap; a picture left out keeps its marker; "not in the document" | HISTORY at the end ("an RTF's `rtf-pict-0003.png` ... was" asked of the server); "markers inside the text are still not invented" is unclear next to rows 26 and 31 |
| 37 | table, YouTube | USE + BUILD | yt-dlp subtitles, then `youtube-transcript-api`, then a machine's markitdown; title + transcript, one language | repeats video.md 10 and engines.md |
| 39-58 | Without markitdown: the A/B (2026-11-19) | MEASURE | 12-EPUB comparison of markitdown, pandoc and our readers (words, headings, tables, pictures, seconds); YouTube caption track vs markitdown on four videos; the environment shrank 741 -> 667 MB | 70 % of the section; split below |
| 41-42 | (same) | DECISION + HISTORY | markitdown was installed by `--setup` and no longer is ("the condition was that quality does not drop") | not in DECISIONS.md; the conclusion IS stated here as a plain fact, right above the measurement; also in `scripts/envsetup.py` 58-62 |
| 42-50 | (same) | MEASURE | the 12 EPUBs | |
| 50-53 | (same) | BUILD + HISTORY | raw pandoc was not enough (`gfm` divs, `[TABLE]`), hence `clean_pandoc()` | `clean_pandoc` exists (`readpage.py` 7047) |
| 53-55 | (same) | HISTORY | the cases only markitdown read before (a DOCX with a content control or text box; a plain ZIP) are now read | |
| 55-58 | (same) | MEASURE | YouTube: caption track directly vs markitdown (0.8-1.2 s against 4.8-5.3); 16 packages and 74 MB fewer | |
| 60-90 | Without pandoc: the A/B (2026-11-20, again 2026-11-21) | MEASURE | our readers against pandoc 3.9 on 52 files (15 EPUB, 18 ODT, 19 RTF); counts table (70-76); what pandoc lost | 85 % MEASURE; split below |
| 62-68 | (same) | MEASURE | what pandoc cost (41 MB download, 226 MB on disk) and the corpus | the size figures are also in `scripts/envsetup.py` 58-62 |
| 70-76 | (same) | MEASURE | the counts table: words, headings, table rows, footnotes, pictures | |
| 78-85 | (same) | MEASURE | where pandoc was wrong (mojibake of non-Latin RTF, lost endnotes, "(Figure )"), 6-17 times faster | |
| 85-87 | (same) | MEASURE + HISTORY | the hardening of 2026-11-21 (`KNOWN-ISSUES 152-160`) kept every count | |
| 87-88 | (same) | DECISION | "So `--setup` installs no pandoc; a machine's own stays the last resort" | not in DECISIONS.md; also in code (`readpage.py` 8695-8701) |
| 88-90 | (same) | USE + HISTORY | "What nobody reads now: a DOCX that is formulas alone (row 165) and an RTF's pictures (row 166)" | looks stale: see "Looks stale" |
| 92-101 | Google Docs, Sheets, Slides: the export endpoint is the primary path | USE + BUILD | `/document/d/ID/edit` is a JavaScript shell, `/export?format=docx` is the document; the skill rewrites the URL; a bounce to `accounts.google.com` from both means `login_required` | heading names Sheets and Slides, text covers Docs only; repeated in endpoints.md 23-25 and 32-35; the lines 94-96 numbers (663 KB, 734 KB, 11 pictures) are MEASURE in passing |
| 101 | (same) | MEASURE | one run: 11 326 characters, 2.4 s, `chain.tried` | plain fact (the export is primary) stands in 96-97 |
| 103-108 | trafilatura and images | BUILD | trafilatura 2.2.0 ignores `include_images=True`; the call is kept; picture markers depend on the extractor | belongs with HTML extraction (engines.md), not with documents; trafilatura 2.2.0 is the pin (`scripts/setup-lock.txt` 1127) |
| 110-117 | OCR: on when tesseract is there | USE + BUILD | OCR is on when `tesserocr` or `tesseract` is there; the page PNGs land in `files.pages`; `engine: document:ocr`, `signals.ocr_pages`; setup installs the language packs | line 117 is a one-line MEASURE (synthetic scan) |
| 119-123 | Languages, page by page | USE | which packs `--setup` fetches: ten languages, four scripts, vertical packs and Fraktur, the user's own (`READ_PAGE_LANG`, at most three), `osd`; sizes | matches `scripts/ownenv.py` 180-195; repeated in engines.md 433-436, 477-492 |
| 123-126 | (same) | MEASURE + DECISION | a scanned page is never read with all packs at once (52 pages in 13 languages: 2.2-16 s, 5.2 on average, against 2.15 per page; Korean 35 % CER) | DECISIONS.md: "A scan is read with the pack of its script, not with every pack at once" |
| 126-135 | (same) | BUILD (+ USE at 134-135) | how a page's pack is chosen: OSD script, `chi_sim`/`chi_tra`/`jpn` alone, English beside the others, Han retries, `intl.latin_pack` over 15 languages; a script with no pack is read with English and named in `improve` (`--ocr-langs eng+hin`) | `latin_pack` and 15 languages confirmed (`intl.py` 792-815); the same algorithm in engines.md 436-454 |
| 137-147 | Real scans (2026-11-23) | BUILD + MEASURE | turned pages, vertical columns, unsure pages, Fraktur: what is read again and with which packs | 146-147 are MEASURE (CER 67 -> 22 % ...); the built behaviour is not in DECISIONS.md (only "Measured and left out" items are) |
| 148-151 | (same) | MEASURE + DECISION + PLAN | measured 2026-11-29: 150 dpi reads better than 300 dpi and the scan's own; Fraktur alone gains | DECISION: DECISIONS.md "Pages are rendered at 150 dpi, for OCR and for a model that looks"; PLAN ("a rule for it is to be measured"): ROADMAP.md "Fraktur read at 300 dpi: 27.8 % of the characters wrong falls to 16.2 %" |
| 152-158 | (same) | USE + BUILD + HISTORY | `READ_PAGE_OCR_LANGS` decides every page; `--ocr N` uses the pack of the picture's page text, `row 404`; pointer to engines.md#ocr-languages-measured (anchor exists, engines.md 477); `READ_PAGE_TESSDATA`; "Without OCR nothing changes" | the `--ocr N` rule is repeated in answer.md 446-450 and engines.md 440-444 |
| 160-165 | (same) | USE | OCR counts as working only once tesseract started on a pack (`caps()`); a Windows profile folder with non-ASCII characters; `signals.ocr_error`; the fix `READ_PAGE_HOME` on an ASCII folder (at most 120 characters) | the number 120 matches `envsetup.py` `WIN_HOME_MAX`; a good troubleshooting paragraph |
| 167-168 | A text PDF's scanned pages, and a text layer that is no text | - | heading | |
| 169-170 | (same) | HISTORY | "OCR ran only for a document that averaged under 20 characters a page; now each page of a text PDF is looked at (`KNOWN-ISSUES 378, 379`)" | |
| 170-178 | (same) | BUILD | the scan rule (own text under 200 characters, a picture covering 40 % / 25 % one-bit / 85 %, dpi, no text of 18 points) and the garble rule (unmapped glyphs 15 %, punctuation order, code page as WinAnsi ...) | thresholds checked in code (`readpage.py` 8307-8342): they hold |
| 179-187 | (same) | USE + BUILD | the markers `[page · recognized by OCR, may be misread · 22]`, `[page · a scan, not recognized · 25]`, `[page · its text layer read again as windows-1251 · 7]`; the first three such pages are OCRed; `signals.scanned_pages`, `signals.broken_text`; a PDF in an archive is not OCRed | the number three is `OCR_MAX_PAGES = 3`; ROADMAP.md: "A scan longer than three pages: the first three are read by OCR and the others are named" |
| 187-190 | (same) | MEASURE | measured 2026-11-29: 2 540 pages of 51 PDFs, 178 scans; 2 526 pages, 26 broken | not in DECISIONS.md |
| 190-191 | (same) | HISTORY (unclear) | "A read past the third such page is 0.5.3's, window by window, as a scan's." | refers to a window-by-window read that DECISIONS.md and ROADMAP.md say was shelved; see "Anything else" |
| 193-197 | Exact quotes | USE | `raw.pdf` is kept; a PDF text layer is approximate; `content.engine: document`: quote markup and numbers freely, running text with care | |

### 1.1 Share by kind (by characters; estimate, about plus or minus 5 points)

| kind | share | where the weight is |
|---|---|---|
| BUILD | about 40 % | 24b, 24e, 24f (about 6 K of line 24), 33a, 34b-34d, 126-147, 170-178 |
| USE | about 27 % | 3-7, 16-19, 23, 24i, 32, 34d/34g, 119-123, 160-165, 179-187, 193-197 |
| MEASURE | about 27 % | 24d, 24g (about 5 K), 28b, 34e, the two A/B sections 39-90 (about 3.5 K), 148-151, 187-190 |
| HISTORY | about 4 % | 169-170, 34b-34c, 34f, 5-7, KNOWN-ISSUES and row mentions |
| DECISION | about 2 % | 41-42, 87-88, 24j, parts of 123-126 and 148-151 |
| PLAN | under 1 % | 151 only |

Line 24 alone is about a quarter of the file: of it about 50 % BUILD, 40 % MEASURE, 7 % USE, 3 % other. Lines 24 and
34 together are about 40 % of the file and about 15 % of that is USE. The table is about three quarters of the file;
below it the two A/B sections (39-90) are about 90 % MEASURE and DECISION.

KNOWN-ISSUES / row mentions: 19 `KNOWN-ISSUES N` mentions (lines 13, 23 x3, 24 x9, 29, 30, 31, 34, 86, 170) and
6 `row N` mentions (24 x3: 270, 271, 272; 89, 90: 165, 166; 155: 404). (`row 1` in "row 1 024" on line 31 is not one.)
There is no `STRESS-FINDINGS` mention.

### 1.2 Said twice

Within the file or with SKILL.md or my other files (only longer than a sentence):

- Line 24 (`--download`, "no time limit") and SKILL.md 101 ("`--download` lifts size and time limits"): the same fact, one clause each.
- documents.md 9-14 (`browser_step`, PMC proof of work) and manifest-schema.json 319-321: the same story; the schema has the longer form, with the AWS WAF case.
- documents.md 23, 179-187 (`[page · ...]` markers) and answer.md 189, 460 (the markers by name).
- documents.md 24-25 (tables, `signals.tables.left/heavy/error`, `--alternate`) and manifest-schema.json 459-499 (the `tables` description, nearly a paragraph of the same text), and answer.md 288.
- documents.md 34 (`broken_archive`, `lost_strings`, `partial`, `all_members`) and manifest-schema.json 206-241: the same field descriptions, in the schema in shorter form. documents.md 170-187 (`scanned_pages`, `broken_text`) and manifest-schema.json 257-279 likewise.
- documents.md 28 and 31 and 34 list the same caps three times (2 000 000 / 4 000 000 cells, 250 000 / 1 000 000, 32 / 128 MB).
- documents.md 119-135, 137-147 (OCR language choice) and engines.md 433-454, 477-492; also the code comment at `scripts/ownenv.py` 180-195. documents.md 152-156 (`--ocr N`, which pack) and answer.md 446-450 and engines.md 440-444.
- documents.md 92-101 (Google export) and endpoints.md 23-25, 32-35 (the `docx` export, the `accounts.google.com` bounce, `?format=txt`).
- documents.md 37 (YouTube row) and video.md 10; engines.md 423-432 also.
- documents.md 39-90 (markitdown and pandoc dropped) and engines.md 694, 756; the code: `scripts/envsetup.py` 58-62 and `scripts/readpage.py` 8695-8701 (a docstring, "references/documents.md").
- documents.md 24 (process count, memory, 10 s) and the comments at `scripts/readpage.py` 7195-7245: the same figures.

### 1.3 Looks stale

Checked against `scripts/` and `tests/`. The names, constants and limits below were found and agree (so they are
not stale): `READ_PAGE_SKIP`, `READ_PAGE_OCR_LANGS`, `READ_PAGE_TESSDATA`, `READ_PAGE_HOME`, `READ_PAGE_LANG`;
`docreaders.rtf_plain`, `omml_text`, `fix_zip_names`, `zip_name`; `zip_text`, `zip_whole`, `zip_mend`, `office_plain`,
`clean_pandoc`, `docx_notes`, `zip_images`, `caps`; `intl.latin_pack` over 15 languages; `scripts/pdftables.py`
(`split_rows`, `split_cols`), `scripts/hostmem.py`, `tables-procs`; the table-step limits (8 000 paths, 2 000 words,
10 s, 85 %, 80 %, pace 1.5, 12 lines, 8 rulings, 512 MB / 640 MB per process); the reader caps in `docreaders.py` 49-77;
`OCR_MAX_PAGES = 3`, `OCR_RENDER_PIXELS = 25000000`; the PDF scan and garble thresholds (`readpage.py` 8307-8342);
the pins pymupdf4llm / pymupdf-layout / pymupdf 1.28.2 and onnxruntime 1.20.1 (`scripts/setup-lock.txt`);
`tests/environment.py` exists; the markers `lost in the cut`, `order unknown`, `recognized by OCR, may be misread`,
`read again as`; WIN_HOME_MAX 120.

What did not hold or is doubtful:

1. Line 24: "each process with onnxruntime's threads the CPUs over the processes the read plans (one alone: all of them)".
   The code caps the threads at 8: `scripts/pdftables.py` 91 (`THREADS_CAP = 8`) and 162-165 (`threads_for`); the comment
   at `scripts/readpage.py` 7212-7213 says "8 at most". The line also has "(onnxruntime held to four threads, none
   spinning ...)" in the "Before" figures: that is the old design, but it reads like a present fact.
2. Lines 88-90: "What nobody reads now: a DOCX that is formulas alone ... and an RTF's pictures". Both are read today:
   `docreaders.omml_text` (`docreaders.py` 1826) is documented in line 30 of the same file, and the RTF reader
   writes pictures (`rtf-pict` names at `docreaders.py` 3074, 3147; line 26 of the same file). This sentence looks
   left from the day the A/B was written.
3. Lines 190-191: "A read past the third such page is 0.5.3's, window by window, as a scan's". The only places that mention
   reading window by window are DECISIONS.md 20 (turned down) and ROADMAP.md 40 (built and shelved, "wants a way that
   moves none"). No version of the skill that is shipped does it; the sentence cannot be followed by a reader.
4. Lines 92-101: the heading says Docs, Sheets, Slides; the text is about Docs. The code rewrites all three
   (`scripts/readpage.py` 10951-10955: `docx`, `xlsx`, `pptx`). `?format=txt` (line 96) is not used anywhere in
   `scripts/` (only `format=docx|xlsx|pptx` is built); it is true as a fact of the endpoint, not of the skill.
5. Line 24 points to `tests/environment.py` and the whole file points to `KNOWN-ISSUES N` (25 times) and `row N`:
   `tests/` is not shipped and `KNOWN-ISSUES.md` is gone, so an agent cannot follow any of these.
6. Line 114 vs 119-123: "fourteen language packs, four vertical ones and Fraktur's" and "ten languages ... four scripts
   ... the vertical packs and Fraktur" agree (10 + 4 = 14; code `OCR_DEFAULT_PACKS` has 14 + 5). Not stale; recorded
   so the lead does not recheck.

### 1.4 Entry points (where a reader is sent to documents.md)

- `SKILL.md` 131 ("documents: [documents.md](references/documents.md)"): the whole file, no section. The agent is
  given a 51 K file with no hint of where in it to look.
- `references/answer.md` 189 (the `[page · 12]` marker), 288 (end of the tables paragraph: "More in documents.md"),
  451 (`documents.md#ocr-on-when-tesseract-is-there`: the one anchor link; the anchor is valid), 461 (the markers
  `[rows · lost in the cut ...]` and `[page · ...]`).
- `references/engines.md` 694 (PDF tables, the layout model), 756 (pandoc dropped, our readers).
- `README.md` 563 (the list of docs).
- `scripts/envsetup.py` 62 (a comment: "both A/Bs are in references/documents.md") and `scripts/readpage.py` 8699
  (the docstring of `doc_text`). Neither is text the agent sees. If the A/B sections move, these two comments
  need the new address.
- `CLAUDE.md` 49 says a change carries what `references/*` say about it.
- The file itself points to `engines.md#ocr-languages-measured` (line 156; the heading exists, engines.md 477).
- `scripts/mcp_server.py` and `references/mcp.md` do not mention it. No `tests/` file mentions it.

### 1.5 Anything else

- A reader who comes from SKILL.md for "a PDF's tables came out as lines" finds them in a cell of 12 500
  characters that holds, in this order, a trigger rule, an algorithm, a benchmark, a time model, a process model,
  a second benchmark, a limit, the user-visible signals and a one-line decision. The only paragraphs an agent acts
  on are 24i and part of 24h, about 8 % of the cell.
- The table has three columns, but in rows 24, 25, 28, 31, 33 and 34 the Notes cell is not "notes": it holds the
  measurements (24, 25, 28, 34), the limits (31) or the list of what the bytes cannot tell (33).
- "The 40-word rule" (line 34) is not defined in this file.
- Line 36: "markers inside the text are still not invented" next to rows 26 and 31, which say RTF and EPUB pictures
  become markers where they stood. I could not tell from the text whether a DOCX picture gets a marker in the
  text; the manifest schema's `images[].in: list` ("a document's picture with no place in the text") suggests it
  does not. Not checked in code.
- Line 119 "(from 5.0)" has no unit; the reader cannot tell what "5.0" measures (OSD orientation confidence, as I
  read it).
- The title says "video" and the file has one video row (37); the section about the video is another file.
- Lines 103-108 (trafilatura and `include_images`) are about HTML extraction, not documents.
- Line 148-151 closes with a PLAN sentence inside a reference ("a rule for it is to be measured").

---

## 2. references/video.md (200 lines, about 19 K characters)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1-4 | Video: what is read today, and what a real "video understanding" would cost | HISTORY (framing) | "Status 2026-11-01. This file is a decision record: it says what works now, what does not, and why the usual recipe is not adopted" | the status date is older than the sections that follow (2026-11-22); the file is not only a decision record any more |
| 8-9, 11-13 | What works today (table) | USE | rows: a page with an embedded player (the iframe is not followed), a video file -> `media_only`, an audio file -> `media_only` | rows are short |
| 10 | What works today (table) | USE | the yt-dlp call, which tracks are asked (`READ_PAGE_SUB_LANGS`, else user's language, English, the speaker's `.*-orig`; one more call for the video's own language), the order of tracks read, what `content.md`, `transcript.vtt`, `page.md` hold, the first line (`by PyCon US, 2026-07-02`) | one cell of about 1.2 K characters; the flags match `readpage.py` 10138-10166; the order of tracks is repeated in engines.md 423-429 and answer.md 505-516 |
| 15-18 | (after the table) | BUILD + USE | why timestamps: cues grouped until a 2 s gap or 30 s, `vtt_to_text(block_seconds=30)` | `vtt_to_text` exists (`readpage.py` 10009); the 30 s is the user-visible part |
| 20-23 | (same) | USE | Limits today: captions only, one track per read, no translation, no speaker labels, no confidence; no captions = empty text with a note | |
| 25-46 | (same) | BUILD + USE | the yt-dlp environment: `--setup` installs `yt-dlp[default]` in the newest release at least three days old, by pypi.org's upload dates, by exact version and SHA256; fallback to the index's dates (`--exclude-newer`); a background look every three days; never goes back; `ytdlp.stamp`, `ytdlp.failed`, `ytdlp.lock`; Node given with `--js-runtimes` | about 2.5 K characters, 80 % BUILD; USE: `READ_PAGE_SKIP=update`, "a machine's own yt-dlp is left as it is"; a small MEASURE ("4.8 s against 2.8 s"); `KNOWN-ISSUES 341, 342`; the install part is repeated in engines.md 727-731, 806, 852; all names, 3-day and 1-hour figures confirmed (`ownenv.py` 959-960, `envsetup.py` 72) |
| 48-52 | Which text a track is | MEASURE | the census: 222 public videos, 199 infos read | introduces the section; all that follows is measured on it |
| 53-67 | (bullet "The format") | BUILD + HISTORY + MEASURE | the formats `scripts/subtitles.py` turns into WEBVTT (SRT, SBV, TTML, DFXP, srv1-3, json3, ASS, LRC), encoding and escaping rules | HISTORY: RuTube's SRT ("the answer said 'no subtitles'"), `KNOWN-ISSUES 305, 306, 307, 308`; MEASURE: "13 of its 31 ... 2 100 to 17 400 words"; about 55 % BUILD |
| 68-75 | (bullet "A dub") | USE + BUILD | a dubbed video's default audio can be the dub's; the answer names it (`subtitles en, automatic, of a dub (original audio zh-Hant)`); every automatic track carries `: numbers and names may be misheard` | USE; markers confirmed in code (`answer.py` 702-705); `KNOWN-ISSUES 327, 358` |
| 75-84 | (same) | BUILD + HISTORY | the info printed before the tracks (`--print-to-file video:%()j`), what happened with twenty dubs, with no info, `--no-playlist` | `KNOWN-ISSUES 467`; the flags exist in code (`readpage.py` 10133-10143) |
| 84-89 | (same) | MEASURE | counts: 1 of 39, 7 of 39, 14 listing three dubs or more, up to 19 `-orig` tracks, 13-19 s a read | ROADMAP.md 12: "A video with many dubs still takes its whole 20 s" has the plan |
| 90-96 | (bullet "A human track in the speaker's language") | BUILD + USE | one more call when the first brought only recognition; variants of a language (`pt-BR`, `zh-Hant`); live chat and `danmaku` are no tracks | "4-13 s more" and "15 s to fetch" are MEASURE |
| 97-102 | (bullet "A machine translation is refused") | HISTORY + BUILD | YouTube answers 429 to a machine translation, yt-dlp stopped; the call carries `--ignore-errors` | `--ignore-errors` is in code (10138); "16 of the 41 videos" is MEASURE; the same fact is in engines.md 431-432 |
| 103-120 | (bullet "YouTube's automatic captions roll") | BUILD + MEASURE + HISTORY | rolling captions: how `subtitles.rolled_cues()` takes the new line; the pause counted from when the line before was last spoken; x2.97 words before; `transcript.vtt` holds one cue per line | `rolled_cues` exists (`subtitles.py` 263); about 35 % MEASURE (169 of 183 files, 18 311 blocks -> 2 961 of 59, 99 of 101) |
| 122-132 | (same section, a closing paragraph) | MEASURE | "What the answers did": the census run through the code before and after (796 answers; 41 videos read for real): how many were better | 100 % MEASURE; the plain conclusion ("none is worse") is inside it |
| 134-137 | What a video that gives no transcript answers | USE | the page is read as a page, `signals.no_transcript` says why, `advice` and `missing:` name what to do | |
| 139-145 | (table) | USE | yt-dlp said X -> the answer (premiere/live not started, HTTP 429, any other error, nothing, time ran out) | strings exist in code (`readpage.py` 10181-10201); row 1 carries a HISTORY clause ("It was `no subtitles in en,ru` ... which cannot help"); "no other road to a track is tried" is BUILD |
| 147-154 | (same) | USE + HISTORY + BUILD | `--refresh` because the answer is kept 15 minutes (`CACHE_TTL = 900`); only subtitles are asked of YouTube; a media file cut in transit is `error` or `too_large` ("was `media_only` with a short file") | HISTORY at 150-152; the DASH remark at 153-154 is BUILD; strings found (`readpage.py` 2587-2607) |
| 156-167 | The usual recipe, and why it is not copied | DECISION | the chunk + embed + ASR + OCR recipe is not copied; retrieval is the caller's job, a vector store would add three moving parts | not in DECISIONS.md |
| 169-177 | What would add capability, in order of value per hour (table) | PLAN | ASR fallback with `faster-whisper` (`READ_PAGE_ASR=1`), key frames + OCR, diarisation, translation | ROADMAP.md 86-89 ("Video.") holds only the conclusion about local speech recognition, not the table; the others are not in ROADMAP.md; `READ_PAGE_ASR` exists nowhere but this file; "ffmpeg (no longer looked for ...)" is HISTORY |
| 178-181 | (same) | PLAN + DECISION | "Recommendation: timestamps now (done), ASR next only if a real need appears, frame OCR after that. Video is not a priority" | ROADMAP.md 86: "How to read a video better is looked at much later"; contradicted by 191, 197 below |
| 183-187 | What we will not do | DECISION | no raw video stream, no vector store, no transcription by default | not in DECISIONS.md |
| 189-196 | Decided (2026-11-22, measured) | DECISION + MEASURE | no local speech recognition (Whisper small WER 10.9 % against 8.9 % for the automatic track, 43 clips; 287-345 MB; 4-5 s of CPU per audio minute); no frame OCR for now | not in DECISIONS.md; the numbers are repeated in ROADMAP.md 86-89; about 40 % MEASURE |
| 197 | (same) | DECISION | "No frame OCR for now": a few dozen slide words a lecture, half of them noise | not in DECISIONS.md |
| 199-200 | (same, after a blank line) | PLAN | an open question: "A hard cap: 'a video longer than N minutes is not transcribed; here is the transcript command to run yourself'?" | not in ROADMAP.md; hangs under "Decided" with a question mark, no heading, no answer |

### 2.1 Share by kind (by characters; estimate, plus or minus 5 points)

| kind | share |
|---|---|
| BUILD | about 30 % (25-46, 53-67, 75-84, 90-96, 103-120) |
| USE | about 25 % (10, 20-23, 68-75, 134-154) |
| MEASURE | about 18 % (48-52, 84-89, 103-132 in part) |
| HISTORY | about 12 % |
| DECISION | about 9 % (156-167, 183-197) |
| PLAN | about 5 % (169-181, 199-200) |

The part an agent needs in order to act is lines 8-23 and 134-154, about a third of the file (about 6 K of 19 K
characters). Lines 25-46 and 48-132 (about 55 %) are internal. KNOWN-ISSUES mentions: 7 places (36, 60, 62, 64,
65, 75, 79) naming 341, 342, 305, 306, 307, 308, 327, 358, 467; no `row N`, no `STRESS-FINDINGS`.

### 2.2 Said twice

- video.md 10 and 68-75 and engines.md 423-432 and answer.md 505-516: the track choice (human track in the user's
  languages, then the speaker's, then recognition, a dub's, machine translation), the first line naming the track,
  `: numbers and names may be misheard`, `--sub-format vtt/srt/best`, `--ignore-errors`. All three are at paragraph
  length.
- video.md 25-46 and engines.md 727-731, 806, 852 (yt-dlp three days by pypi.org's dates, `ytdlp.lock`, the
  packages beyond the lock) and `scripts/envsetup.py` 68-72.
- video.md 147-154 (`media_only`, cut file `error` / `too_large`) and answer.md 520-522.
- video.md 191-196 (no local speech recognition, 8.9 % / 10.9 %, 287-345 MB) and ROADMAP.md 86-89: the same figures.
- video.md 147 (the answer is kept 15 minutes) and SKILL.md 102 (`--refresh` skips the 15-minute cache): one clause.
- video.md 12-13 and SKILL.md 74 (`media_only`: the URL is a file).
- video.md 7-9 (table head) and SKILL.md 128-132 do not repeat each other.

### 2.3 Looks stale

Checked and found as written: `READ_PAGE_SUB_LANGS` (`intl.py` 351-362, `readpage.py` 10098), `READ_PAGE_SKIP=update`
(`ownenv.py` 966-968), `ytdlp.stamp`, `ytdlp.failed`, `ytdlp.lock`, 3 days and 1 hour (`ownenv.py` 959-960,
`envsetup.py` 72), `--js-runtimes node:`, `--ignore-errors`, `--no-playlist`, `--print-to-file video:%()j`,
`--sub-format vtt/srt/best` (`SUB_FORMATS`), `VIDEO_TIMEOUT = 20`, `CACHE_TTL = 900`, `vtt_to_text(block_seconds=30)`,
`subtitles.rolled_cues`, `scripts/subtitles.py` and its formats, the advice strings of the table 139-145,
`signals.no_transcript`, `yt-dlp[default]`, "yt-dlp is the one engine not pinned" (not in `setup-lock.txt`;
`youtube-transcript-api` is).

Not found / not holding:

1. `READ_PAGE_ASR=1` (line 173) is in no code or test: it is a proposed name, which is fine inside a plan, but
   the text does not say it is a plan only.
2. Line 174 "ffmpeg (no longer looked for: the reader never runs it)": confirmed (`readpage.py` 1412 only mentions that
   the report names neither LibreOffice nor ffmpeg); this is a HISTORY clause.
3. Line 3 "Status 2026-11-01" is older than the sections dated 2026-11-22 (50, 189).
4. Line 11, "the player iframe is *not* followed": not traced in code.

### 2.4 Entry points

- `SKILL.md` 131 ("video: [video.md](references/video.md)"): the whole file, no section.
- `references/answer.md` 520 (`--refresh` once the video has started or the refusal has passed: the section
  "What a video that gives no transcript answers"), 523 ("No speech recognition, no frame analysis - video.md prices
  both": the sections "What would add capability" and "Decided").
- `references/engines.md` 732 ("days by pypi.org's dates ([video.md](video.md))": the update paragraph, lines 25-46).
- `README.md` 564 (the list of docs).
- `scripts/`: no mention. `tests/`: none.

### 2.5 Anything else

- 173/178 recommend "ASR next" and "frame OCR after that"; 191 and 197 decide against both (2026-11-22). The
  recommendation was not removed when the decision was written, so the file contradicts itself.
- 199-200: an unanswered question sits at the end under "Decided", after a blank line, with no heading.
- The file calls itself a decision record (3) but is half a mechanics description (25-132).
- The "A dub" bullet (68-89) is about 3.5 K characters in one list item; only its first third is usable by an agent.
- Line 12 says a video file is `media_only`, "the file is saved, no text, no transcription"; 150-154 say a file cut
  in transit is not kept. Both hold, but the table row does not point to the second.
- 75-76: the bare number `(358)` after `KNOWN-ISSUES 327` stands for another `KNOWN-ISSUES`.

---

## 3. references/manifest-schema.json (868 lines, 33 K characters)

No table by section is wanted. What the `description` texts hold that is not a description of the field.
Schema line numbers.

| line | field | kind | what it holds |
|---|---|---|---|
| 4 | root `description` | BUILD | names `tests/props.py` and says the test fails on a field missing here; `tests/` is not shipped |
| 69 | `url.final` | USE (long) | a description of 330 characters naming `signals.copy_of_asked`; a good one but dense |
| 134 | `content.cover` | MEASURE (a word) | "a whole text is often 40-90 %": an observed range, stated as a fact |
| 174 | `signals` description | HISTORY | "status_reason is set by the code for every normal answer ... it is not required here so an older entry still validates" |
| 198 | `signals.script_document` | BUILD (one site) | `lake`: Yuque's Lake document in a script string, "Aliyun's developer articles"; a site-specific adapter in the contract |
| 246 | `signals.broken_pdf` | HISTORY (a pointer) | `(KNOWN-ISSUES 309)` |
| 260 | `signals.scanned_pages` | HISTORY (a pointer) | `(KNOWN-ISSUES 378)` |
| 270 | `signals.broken_text` | HISTORY (a pointer) | `(KNOWN-ISSUES 379)` |
| 285 | `signals.document_note` | HISTORY | "(it was `missing: converter`)" |
| 295 | `signals.tabs` | BUILD | an internal module name, "(tabs.py)" |
| 321 | `signals.browser_step` | HISTORY + BUILD | the AWS WAF case ("x-amzn-waf-action: challenge, HTTP 202, 0 bytes") and `(KNOWN-ISSUES 460)`; the PMC story as in documents.md 9-14 |
| 383 | `signals.browser_inside` | BUILD | an internal name, `netguard`, and the proxy case |
| 405 | `signals.rescued_after` | BUILD | "the cache keeps such an answer 60 s, not 15 minutes" (`RESCUED_TTL = 60` in code: holds) |
| 462 | `signals.tables` | BUILD | one description of about 1.5 K characters that restates documents.md 24: 10 s of the model's work, processes side by side, "as many as the CPUs and the memory hold", longer when other work slows them, within the deadline |
| 727 | `images[].failed_at` | BUILD | the internal constant `PICTURE_RETRY_AFTER (30 s)` (holds: `readpage.py` 185) |
| 862 | `ocr.script` | HISTORY (a pointer) | `(KNOWN-ISSUES 404)` |

Counts: five `KNOWN-ISSUES` mentions (246, 260, 270, 321, 862), no `row N`, no dated measurement (no `2026-..`), no
version number. The file has few such texts for its size: the large majority of the `description` texts describe the field.

What the tests read: `tests/props.py` 652-666 (every manifest is validated against the file), `tests/contract.py`
1455-1458 (the `status` enum against SKILL.md's table), `tests/formats.py` 1986-1988 (the field names of
`signals.broken_archive`). I found no test that reads a `description` text, so cutting the text of a `description`
does not affect them (I searched `description` in `props.py` and `formats.py`; I did not read `contract.py`
whole).

Checks that hold: the `status` enum is the eight statuses of SKILL.md's table (the contract test holds it);
`PICTURE_RETRY_AFTER`, `RESCUED_TTL` and the `heavy` limits (8 000 paths, 2 000 words) agree with the code;
`fragment` threshold 0.35 (`readpage.py` 13642).

Entry points: `README.md` 222, 498, 564; `references/answer.md` 382 ("The full schema is manifest-schema.json");
`CLAUDE.md` 49 (a change must update it); the three tests above. `SKILL.md` and `scripts/` do not mention it.

Not asked, but odd: `video`, `archive`, `candidates`, `missing`, `improve` are bare `{"type": "object"}` or an array of
bare objects, so the "a manifest may not use a sub-field missing from this file" rule of line 4 does not hold for
them.
