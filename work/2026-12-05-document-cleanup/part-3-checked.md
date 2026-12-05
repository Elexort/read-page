# Part 3, checked

**Judgement: sound once the listed items are mended.** No user-facing fact of the old files was found lost, and every
mended claim the ledger names holds at the code. There are two small errors in `references/documents.md` (items 1 and
2), three unclear sentences, one status that is stated too narrowly, one wrong function name in `docs/documents.md`, and
one schema description that overstates. Nothing here needs a second pass of the move to `docs/`.

Abbreviations: R = `references/documents.md`, RV = `references/video.md`, D = `docs/documents.md`, O = `docs/ocr.md`,
V = `docs/video.md`. Old lines are of the files in the scratchpad `old/` folder.

## What I found, the gravest first

1. **R, "Its status" (R 236-241, and R 208-210): an archive cut in transit that was still arriving is `too_large`, not
   `error`.**
   - Old (documents.md 34f/34g): a cut or damaged archive whose whole members hold under 40 words is `error`; the
     transit sentence said nothing of a status.
   - New: the same "under 40 words is `error`", with the transit sentence beside it giving only the advice
     "`--refresh` tries again, `--download` waits".
   - Code: `scripts/readpage.py` 13811-13815: `cut and word_count < 40 and transit and f.get("cut") == "step"` sets
     `too_large` with `signals.limit` "the document was still arriving when the time for it ran out". Only the other cut
     reasons give `error` (13816-13819, "what arrived is a stub"). `zip_advice(... step=True)` (5729) then says
     "--download has no time limit, and the file arrives whole".
   - D (404-405, 432-434) has it right. R is the file an agent reads, and the old text was already silent, so this is
     the part of the "mended by the code" ZIP claim that is still incomplete. A weak model that gets `too_large` on a
     cut archive is not told what to do. Sure of the code; the fix is one clause in R.

2. **R 345: the parenthesis is attached to the wrong figure.** R says "1.4 % on average, Korean 6.6 % (with English
   alone: 46.7 %)". In the old tables (engines.md 510-517) 46.7 % is the mean of the ten languages with English alone;
   Korean with English alone is 88.9 %. A reader takes 46.7 % for Korean. Sure.

3. **R 72-73: "of 17 tables printed to PDF from web pages, all of them".** The old text is 74 % and 100 % *of the rows*
   that come out as a table row with each cell its own. "All of them" can be read as all 17 tables. Sure it can be
   read so.

4. **R 91-92: "So they are when no page came as Markdown."** The old text says the pages are named in
   `signals.tables.left` and the advice "also when no page came as Markdown". The new sentence is hard to parse
   ("they are" what?). A weak model may read it as "they are `pymupdf`'s text", which is the same sentence's first
   half. Meaning is probably intact, but I would not leave it.

5. **R 326: "`READ_PAGE_OCR_LANGS` ... when set, decides every page" is not exact for `chi_sim` and `chi_tra`.**
   `ocr_pages`, `one()`, readpage.py 6863-6865: a page whose packs are `["chi_sim"]` or `["chi_tra"]` alone is read with
   `chi_sim` first on tesserocr, whoever named it, and `chi_tra` reads it again only while `chi_sim` is under 90
   (`han_order`, 6886-6903). O 175-177 describes this; R does not. This is the writer's own question 2. The old text
   said the same "decides every page", so nothing was lost, but the claim is wrong for a Taiwanese user who sets
   `chi_tra`, and no reference file says so. Either the code or R's line changes.

6. **D 283: `odf_text` is not a name in the code.** The plain reader of ODS and ODP is `docreaders.odf_plain`
   (docreaders.py 3734); there is no `odf_text` anywhere in `scripts/`. The old documents.md used `odf_text` for the
   past reader; the move carried the name over as a present fact. The brief asks that names of functions be kept.
   This is the only wrong name I met in about 70 names I looked up.

7. **Schema, `signals` description (line 174): "status_reason is in every answer, a crash's included".** Not true
   for a successful video read. The video path (readpage.py 12642-12713) returns `ok` without setting it, and
   `finish()` sets it only for a status that is not `ok` (14197-14200); the main path sets it at 13876. The old text
   ("for every normal answer") overclaimed the same way, and `tests/props.py` 55 is tolerant of its absence, so this is
   not a regression. How sure: fairly (I found no other writer of the field).

8. **A fact placed nowhere, and a contradiction with Part 1's file.** The old documents.md 103-108 said trafilatura
   2.2.0 accepts `include_images=True` and ignores it (no picture markers from it; defuddle keeps them). The ledger
   says it was checked true and left for Part 1. Part 1's `docs/extraction.md` 24-28 now says the opposite: "trafilatura
   2.2.0 writes an inline picture and a figure's alike as `![alt](address)`". The code comment at `scripts/engines.py`
   299 ("a picture stands where the page has it") agrees with Part 1. I cannot run the library. Either the writer's
   check or Part 1's sentence is wrong, and one of the two must change. See the questions.

9. **D, small losses and glosses in the move** (none of them touches R):
   - D 134-136 drops "52 such cuts in 6 tables before the lines were kept out" (old 24d).
   - D 145-147 drops "a third of its calls were lost to a rate limit", which explains the second weak model's 21
     against 20 questions.
   - D 315-316 drops "(231 MB)" after "one of 41 MB in 2.3 s and 67 MB".
   - D 391 says "(703 of 960 under five machines, before the Cyrillic and Greek rules)"; the old text says only "before".
     The gloss is the writer's reading and I could not confirm it.
   - The "Before ..." run times of the tables step in one process (a paper of 15 pages in 2.4 s instead of 0.6, one of
     75 in 10.7 s, NIST 800-63B in 7.2 s, a paper with no table in 2.0 s; on four slow cores 5.2, 11.6, 11.5, 4.4 s) were
     cut as history of a design no longer built. They are also the only per-document cost of the tables step in the old
     file. See the questions.

10. **R, low:** "tesseract 5.5.4 inside" (R 256) is a pin in a user file; `docs/pins.md` would move it and R would go
    stale. R 245-246 names `drive.google.com` beside `docs.google.com`; the code (readpage.py 10946-10955) rewrites
    only `/document|spreadsheets|presentation/d/` paths, so a Drive file link (`/file/d/`) is not read this way. Both are
    carried over from the old text.

## Questions for the lead

1. Item 8: which is right about trafilatura and `include_images`? If the old claim holds, `docs/extraction.md` 26-27 is
   wrong; if Part 1 is right, the old sentence was already stale and nothing needs placing.
2. Does a user need the "under 20 characters a page, so the PDF is a scan" rule? The old text had it only in a history
   sentence ("OCR ran only for a document that averaged under 20 characters a page; now ..."); its present half is in
   D 45-47 and O 11-12, not in R. R says only that a PDF with no text layer reports `missing: text layer`.
3. Do users need the costs the old text gave for the busy machine ("on a busy one 65-70 % and 73-78 %") and per
   document (item 9, the "Before" run times)? R keeps "longer on a machine where other work slows it" and names pages
   left in `signals.tables.left`, so the lead may judge it enough.
4. Item 5: is `READ_PAGE_OCR_LANGS=chi_tra` read with `chi_sim` first intended? (Writer's question 2.) R's line has to
   follow the answer.
5. Writer's questions 1 and 3 (the hash line in DECISIONS.md; the schema root's mention of unlisted objects) I did not
   judge. For 3: the root description's list (`video`, `archive`, items of `candidates`, `missing`, `improve`,
   `chain.skipped`) is correct against the schema (`"type": "object"` with no properties at lines 677, 765, 771, 777,
   781, 784).
6. The old open question "a hard cap: a video longer than N minutes ..." was cut as moot. I agree: nothing is
   transcribed.

## What I checked and found right

**The mended claims, at the code (all eight hold):**
- DOCX formulas are read: `docx_para` (readpage.py 5829-5864) calls `docreaders.omml_text` and writes each formula in
  backticks. R's DOCX bullet is right.
- An RTF's pictures are read: `docreaders` `picture()` (3072-3150) writes PNG and JPEG as `rtf-pict-NNNN` and names
  WMF, EMF and PICT in words (`[a picture in WMF, not shown]`); limits 1 000 / 32 MB / 128 MB match the constants
  (`PICTURES`, `PICTURE_BYTES`, `TOTAL_BYTES`). `rtf_images` takes them into `img/`.
- DOCX and PPTX pictures stand where the document has them: `office_fast` emits `![](word/media/...)` in the paragraph
  (6000-6003) and for a PPTX picture shape (6058-6061); `doc_pictures` marks them. The old "still not invented" did not
  hold.
- onnxruntime threads: `pdftables.THREADS_CAP = 8`, `threads_for` (162-165); `tables_command` passes the CPUs over the
  processes (7987). D's "8 at most; one alone, the CPUs, 8 at most" is right.
- Google Sheets and Slides: `google_export` (10946-10955) maps `document`, `spreadsheets`, `presentation` to `docx`,
  `xlsx`, `pptx`; the page is fetched only when the export is HTML, an error, has no body or bounces to
  `accounts.google.com` (12785-12792).
- The video sites: `VIDEO_URL` (9663-9671) is YouTube (watch, shorts, live, embed, youtu.be), TikTok, Vimeo, VK,
  RuTube, Dailymotion, Twitch (videos, clips), OK.ru, as RV says. No Bilibili.
- A read does not go past the third scanned page: `unread[:OCR_MAX_PAGES]` (8555) with `OCR_MAX_PAGES = 3`,
  `paths[:OCR_MAX_PAGES]` (6766); ROADMAP.md 92-93 says reading on was shelved. The old "0.5.3's, window by window" did
  not hold.
- ZIP against PDF cut in transit: `transit` is set for `kind == "zip"` with some bytes (12977); a cut PDF goes to
  `cut_transfer` and its status is `too_large` (still arriving) or `error` (12978-12988, 2590-2610), as R's PDF bullet
  says. The one gap is item 1.
- Also mended and right: `missing: text layer` (13075, 13113-13119); the video first line `by "PyCon US", 2026-07-02`
  with the quotes (answer.py 680-684, `page_words`); `frk` among the packs read alone (`OCR_ALONE`, 6291); the plain
  ZIP's document list without ODS and ODP (`ZIP_DOCS`, 7132).

**Statements traced, old to new:** about 190 of old documents.md (every table row's clauses, the A/B sections, Google,
OCR, scanned pages, exact quotes), all of old video.md (about 70), the subtitle and OCR text of engines.md 423-454 and
477-622 (about 60 passages), and answer.md 505-516. Against R and RV: no number changed, no "only when / unless /
never" lost or reversed except item 1; the limits table of R matches `docreaders.py` 49-77 constant for constant; the
video table texts match `video_text`, `ytdlp_why`, `track_note` and `cut_transfer` word for word; the naming table
matches `track_note` and the suffix rule at answer.py 703-705; the track order matches `pick_subtitle` (10384-10394).
RV and R say nothing that SKILL.md, `references/answer.md` (the Video and OCR sections) or `engines.md` contradict.

**Schema:** I read the 13 changed descriptions in old and new. Each still says what its field holds; the cut parts were
issue numbers, a test name, `netguard`, `tabs.py`, `PICTURE_RETRY_AFTER` (30 s, checked at readpage.py 185 and 11631),
and "it was `missing: converter`". The `browser_inside` rewording is right (13329-13337). Only item 7 is doubtful. No
`KNOWN-ISSUES` or `row N` remains in the three reference files; none in the three `docs/` files either. I did not run
the script that compares the two files without descriptions; I read the changed lines for JSON syntax and found none
broken.

**Ledger rows sampled against the old text and `docs/`:** about 30 of about 95 rows marked moved (every third or
more): 3-7, 9-14, 23a, 23b, 24a, 24b, 24d, 24e, 24f, 24g, 24h, 25a, 25b, 26, 28b, 30, 31b, 31c, 33a, 33b, 34e, 34f, 34g,
36, 39-58, 60-90, 92-101, 119-135, 137-151, 169-190; video rows 10, 25-46, 75-84, 84-89, 97-102, 103-120, 122-132,
139-145; engines 501-530 to 580-622. In D, O and V the numbers are the same everywhere I looked (the A/B tables, the
census counts, the table-process measurements, the CER tables), and names of functions and constants are kept except
`odf_text` (item 6): 1 failure in about 70 names, 1 in about 30 passages, well under one in ten. Constants checked
against the code and right: all `PDF_TABLE*`, `PDF_TABLES_*`, `TABLES_PROC_*`, `PDF_MARKDOWN_*`, `PDF_SCAN_*`,
`PDF_GARBLE_*`, `OCR_*`, `ZIP_WHOLE_*`, `XLSX_*`, `SUB_LIMIT`, `YTDLP_*`, `VIDEO_TIMEOUT`, `MEDIA_LIMIT`, `PAGE_LIMIT`
(250 MB), `PICTURE_ORDER_SECONDS`, `RUNNING_PAGES`, `RUNNING_LOOK`, `PDF_END_LOOK`. The OCR steps 1-7 of O match
`ocr_pages` and `_ocr_plan` (including the "three at most" of `OCR_UNSURE_TRIES` and the `took * 2 < secs` rule).

**Links:** every relative link and anchor in R, RV, D, O and V resolves (checked each anchor against its heading:
`#pdf`, `#scanned-pages-and-ocr`, `#office-files-docx-pptx-xlsx`, `#epub-odt-ods-odp-rtf-the-skills-own-readers`,
`#archives`, `#google-docs-sheets-slides`, `#pictures-inside-a-document`, `#exact-quotes`,
`#a-text-pdfs-scanned-pages-and-a-text-layer-that-is-no-text`, `#an-archive-cut-damaged-or-no-zip`,
`#the-language-packs`, `#the-transcript`, `#how-the-answer-names-the-track`,
`#what-a-video-that-gives-no-transcript-answers`, `#which-subtitle-track-is-read`,
`#why-no-markitdown-and-no-pandoc`). The docs files named in D, O and V exist, and their headings
(`Programs with narrow arguments` in `docs/languages.md`) exist. `references/engines.md` 119, 177-178 link to
`documents.md#the-language-packs` and `video.md#which-subtitle-track-is-read`, both fine. Every place where DECISIONS.md
is cited ("`DECISIONS.md` has why ...") has the line it points to (lines 100-109, 120, 150, 172).

**What I could not check:**
- Trafilatura's behaviour with `include_images` (item 8): I cannot run code.
- That the two schema files are equal without descriptions (the script's work); and that the schema is valid JSON, beyond
  reading the changed lines.
- The gloss "before the Cyrillic and Greek rules" (item 9), the pace figures D 158-160 and the 40 000-tag figure D 482-483,
  which are not in the old documents.md; the first three I found in code comments (readpage.py 7299, 5606; pdftables.py
  7), the 68.9 s I did not.
- The writer's DECISIONS.md and ROADMAP.md proposed lines (not mine), except that the ROADMAP.md lines 92-93 and 190-197
  say what the ledger claims.
- Passages that are Part 1's now and unfinished when I looked: none of Part 3's old lines were left there (the
  `include_images` passage is the one exception, item 8).
