# Ledger, Part 3: references/documents.md, references/video.md, the schema's descriptions

Where every row of `references-documents-video-schema.md` went, by the old file's lines (`git show
0b3afd6:references/<file>`), and the OCR and subtitle-track text taken from `engines.md` and `answer.md` (HEAD).

Abbreviations: **R** = `references/documents.md` (new), **RV** = `references/video.md` (new), **D** = `docs/documents.md`,
**O** = `docs/ocr.md`, **V** = `docs/video.md`, **P** = `proposed-lines-3.md`. "Cut" means dropped from the repository's
present text (git keeps it); a reason is given.

Progress (mended as each part is done):
- [x] references/documents.md
- [x] references/video.md
- [x] references/manifest-schema.json descriptions (+ the check script)
- [x] docs/documents.md
- [x] docs/ocr.md
- [x] docs/video.md
- [x] proposed-lines-3.md
- [x] links and anchors checked; committed

## 1. references/documents.md (old 197 lines)

| old lines | what | where it went |
|---|---|---|
| 1 | title "... e-books, video" | R title, "video" dropped (the file holds none), "archives" added |
| 3-7 | detection order; `mimetype` | R "How a document is recognised"; D "Recognising a document" (`detect_kind`, `zip_subtype`); the parenthesis on what an archive used to be: cut (history) |
| 9-14 | a document behind a browser step | R "How a document is recognised" (what the user sees, `signals.browser_step`); D "Recognising a document" (`browser_step()`, how a pass is told); `KNOWN-ISSUES 424` cut |
| 16-19 | a file on this machine; MCP's folders | R "How a document is recognised"; D (`read_local_file()`); MCP's reason stays in DECISIONS.md |
| 23a | PDF text layer; `broken_pdf` | R "PDF" (cut / damaged, advice, `error`); D "PDF" (`pdf_broke`, `PDF_END_LOOK`, the MuPDF 1.26 note as present fact); "it was `empty`" and `KNOWN-ISSUES 309`: cut |
| 23b | page markers, converter names | R "PDF" (What made the text, Pages); D "PDF" (`pdf_join`, `pdf_labels`, `PDF_PAGE_MARK`); `KNOWN-ISSUES 325` cut |
| 23c | outline of a long PDF | R "PDF"; D "PDF" (`answer.page_marks`, `RUNNING_PAGES`, `RUNNING_LOOK`); `KNOWN-ISSUES 380` cut |
| 23n | text layer approximate | R "PDF" and "Exact quotes" |
| 24a | when the tables step runs | R "A PDF's tables" (Which pages); D "Which pages are asked" with the constants; `KNOWN-ISSUES 322` cut |
| 24b | how a table is made, `split_rows`/`split_cols` | R "A PDF's tables" (Which tables, the user-visible part); D "How a table is made" and "Measured" (876 -> 892 of 1 051; 654 -> 726 of 889; 1 -> 59 of 65); dates and `KNOWN-ISSUES 323` cut |
| 24c | table as Markdown only when cells hold exactly the words | R "A PDF's tables"; D "How a table is made" |
| 24d | the A/B of table methods | D "Measured" (the methods table, busy-machine numbers, the two weak models); R keeps the conclusion (74 %, 100 %, none from the text) |
| 24e | the 10 s, pace, crowding, hybrid CPU | D "The model's time"; R "A PDF's tables" (Time: 10 s, longer when other work slows it); `KNOWN-ISSUES 288, 283` cut |
| 24f | processes, memory, `tables-procs.json` | D "How many processes"; onnxruntime threads mended by the code: `pdftables.THREADS_CAP` (8) at most; `KNOWN-ISSUES 242, 283, 314, 316, 317` and `row 270, 272` cut |
| 24g | measured against one process; "Before ..." | D "How many processes" (the measured run); the "Before, 0.14-1.0 s a page ..." figures of the single-process design and `row 271`: cut (history: a design no longer built, and its conclusion is in DECISIONS.md) |
| 24h | heavy pages | R "A PDF's tables" (Pages not laid out); D "Which pages are asked" (`PDF_TABLE_PATHS`, `PDF_TABLE_WORDS`) and "The model's time" (20 010 / 5 010 strokes) |
| 24i | `signals.tables.left/error`, `READ_PAGE_SKIP=tables` | R "A PDF's tables" |
| 24j | `find_tables()` with the model not used | D "Measured"; P: a DECISIONS line |
| 25a | `--alternate`: warm-up, calls of ten, levelled headings | R "`--alternate` on a PDF" (what the user sees); D "`--alternate` on a PDF" (constants, levelling) |
| 25b | `--alternate` measured | R (0.2-0.5 s a page; 9-145 headings; words within 4 %, a tax form 14 %); D (the 600 pages, four reads of GPT-3 on two slow cores); dates cut |
| 26 | RTF | R "EPUB, ODT, ODS, ODP, RTF" (RTF bullet, what the user sees) and "Their limits"; D "The skill's own readers" (control words, `rtf_plain`) |
| 27 | ODT | R (ODT bullet); D "The skill's own readers" |
| 28a | ODS, ODP: shape of the answer, caps | R (ODS and ODP bullets; caps once, in "Their limits"); D "The skill's own readers" (read as it unpacks) |
| 28b | ODS/ODP measured | D "The skill's own readers", Measured; "Charts are left out" to R; "the plain reader is what is left" to R and D; dates cut |
| 29 | PDF scanned: render, OCR, 150 dpi, 25 Mpx | R "Scanned pages and OCR" (on when, 150 dpi, 33 ms and 18 KB, fewer dots); O "Rendering" (`render_dpi`, `OCR_RENDER_PIXELS`, the 200 x 200 in page, 2.7 GB, 25 dpi, A0 127); `KNOWN-ISSUES 311` cut |
| 30 | DOCX / PPTX / XLSX | R "Office files"; D "The office readers" (formulas through `omml_text`, 136 formulas, 42 % of pandoc's TeX, `<dimension>` set aside as present fact, `XLSX_WIDTH`); `KNOWN-ISSUES 304` cut |
| 31a | EPUB | R (EPUB bullet); D "The skill's own readers" |
| 31b | the readers' bounds | R "Their limits" (one table, the caps said once); D "The skill's own readers" (tree of 100 000 elements, the 800 000-cell row -> 30); `KNOWN-ISSUES 312` cut |
| 31c | memory limit by OS; 143 -> 154 ms | D "The skill's own readers" (Their memory); R "Their limits" (2 GB: Linux and Windows, not macOS) |
| 32 | plain ZIP | R "A plain ZIP"; D "Archives", A plain ZIP (`zip_text`) |
| 33a | member names: code-page order | D "A member's name" (the numbered order, `fix_zip_names`, `zip_name`); R "A member's name" (the list of code pages, short) |
| 33b | what stays, measured, what the bytes cannot tell | R (what stays; what the bytes cannot tell); D (1 458 of 1 536; 703 of 960); date cut |
| 34a | `zip_whole()` | R "An archive cut, damaged, or no ZIP"; D same heading |
| 34b | office package made to hold together | R (one sentence); D (relationships, sheet list, `[Content_Types].xml`, as present behaviour; "openpyxl stopped at one" kept as the reason, not as history) |
| 34c | member read as far as it arrived; `[lost]` | R (The member the cut fell in); D |
| 34d | markers of a cut; totals; 50 named | R (What the cut took ..., An ODS cut ...); D (where the totals come from); "the 40-word rule" now defined where it is used (R "Its status"); `KNOWN-ISSUES 313` cut |
| 34e | cut workbooks measured | D "An archive cut ...", Measured (189 cuts ... 45 real cuts `ok` 42 times, 16 before); date cut |
| 34f | `zip_mend()`; cut transfer; not a ZIP | R (an office file whose members do not all unpack; an archive cut in transit; not a ZIP); D (`zip_mend`, the "Cut in transit" bullet, `cut_transfer`); "it was `too_large` or `error` with nothing read": cut (history) |
| 34g | `broken_archive` fields; status; limits; no pandoc | R ("`signals.broken_archive` holds ...", Its status, Its limits); D (the limits' constants; 10 000 members in 0.3 s) |
| 35 | DOCX footnotes | R (DOCX bullet: footnotes and endnotes under `Notes`); D (`docx_notes()`); markitdown's "extra 13 %": D "Why no markitdown" |
| 36 | pictures inside a document | R "Pictures inside a document"; D "A document's pictures" (`zip_images`, `picture-order`, `PICTURE_ORDER_SECONDS`); "markers inside the text are still not invented" did not hold (DOCX and PPTX pictures stand where the document has them): mended by the code; the RTF `rtf-pict-0003.png` history: cut |
| 37 | YouTube row | cut from R's table: a video is in RV, which R's opening points to |
| 39-58 | without markitdown: the A/B | D "Why no markitdown and no pandoc" (the 12 EPUBs, the YouTube caption track 0.8-1.2 s against 4.8-5.3, 741 -> 667 MB, 16 packages); P: a DECISIONS line |
| 41-42 | markitdown was installed and no longer is | P: DECISIONS line (markitdown not installed); "the condition was that quality does not drop": cut (history; the measurement stands in D) |
| 50-53 | raw pandoc, `clean_pandoc()` | D "Why no markitdown and no pandoc" (`clean_pandoc` as built) |
| 53-55 | the cases only markitdown read before | cut (history: they are read now; R's DOCX bullet says content controls and text boxes; R's plain ZIP says a ZIP is read) |
| 60-90 | without pandoc: the A/B | D "Why no markitdown and no pandoc" (41 MB / 226 MB, the corpus, the counts table, where pandoc was wrong, 6-17 times faster) |
| 85-87 | hardening kept every count | D (the counts held after the readers were hardened); `KNOWN-ISSUES 152-160` cut |
| 87-88 | no pandoc installed | P: DECISIONS line; R "Office files" says `--setup` installs neither |
| 88-90 | "what nobody reads now: DOCX formulas alone, RTF pictures" | cut: did not hold (both are read: `docreaders.omml_text`; RTF pictures to `img/`); `row 165, 166` cut |
| 92-101 | Google export | R "Google Docs, Sheets, Slides" (all three, per the code: docx, xlsx, pptx); D "Google Docs, Sheets, Slides" (`LOGIN_URL`, 663 KB / 734 KB / 11 pictures, the 11 326-character run); `?format=txt` dropped here (the skill does not use it; endpoints.md keeps the endpoint) |
| 101 | one run measured | D "Google Docs, Sheets, Slides" |
| 103-108 | trafilatura ignores `include_images` | not placed: it is HTML extraction, Part 1's `docs/extraction.md`. Checked true with the pinned trafilatura 2.2.0 (a page with an `<img>`: no image in the output either way). P: a note for Part 1 |
| 110-117 | OCR on when tesseract is there | R "Scanned pages and OCR" (opening and "A scanned PDF"); O "The engine"; "14 ms to detect a missing text layer" and the one synthetic scan ("SCANNED REPORT / Total 42 units"): cut (a single check, superseded by O's measurements) |
| 119-123 | which packs `--setup` fetches | R "The language packs" (with sizes); O "The packs `--setup` fetches" (why, with the figures) |
| 123-126 | never every pack at once | R (one sentence); O "Measured" (the full table); DECISIONS.md already has the line |
| 126-135 | how a page's pack is chosen | R "The language packs", How a scanned page's packs are chosen (user level); O "How a scanned page's packs are chosen" (the algorithm, the constants) |
| 137-147 | real scans: turned, vertical, unsure, Fraktur | R (one sentence each, user level) and "How well OCR reads" (CER table); O (steps 1-7 and "Measured", Real scans) |
| 148-151 | 150 dpi vs 300 dpi | O "Rendering" (the measurement whole); DECISIONS.md already has the decision; ROADMAP.md already has Fraktur at 300 dpi; "a rule for it is to be measured": cut (said in ROADMAP.md) |
| 152-158 | `READ_PAGE_OCR_LANGS`, `--ocr N`, `READ_PAGE_TESSDATA` | R "The language packs" (bullets); O "A picture's packs"; the anchor `engines.md#ocr-languages-measured` replaced: R points to nothing outside, O holds the measurement; `row 404` cut; "Without OCR nothing changes" -> R "A scanned PDF" (Without OCR, `missing:` names the fix) |
| 160-165 | OCR counts as working once started; non-ASCII folder | R "When OCR does not start"; O "The engine" (`_tess_ready`, `_OCR_STATE`); docs/languages.md (Part 1) has the folder's mechanics |
| 167-168 | heading | R and O keep it |
| 169-170 | "OCR ran only for a document that averaged under 20 ..." | cut as history; its present half (a PDF averaging under 20 characters a page is a scan) stays: O "Where OCR runs", D "PDF" |
| 170-178 | scan rule, garble rule | R (user level: what a scan is, what a broken layer is); O "A text PDF's scanned pages ..." (every constant, the real documents behind them) |
| 179-187 | markers; first three; signals; archive not OCRed | R (the four markers, `signals.scanned_pages`, `signals.broken_text`, archive); O ("Then OCR", `_PDF`, `scans_advice`) |
| 187-190 | measured: 2 540 pages, 2 526 pages | O "A text PDF's scanned pages", Measured; date cut |
| 190-191 | "a read past the third such page is 0.5.3's, window by window" | cut: did not hold (no shipped version reads on; ROADMAP.md has the shelved window-by-window read) |
| 193-197 | exact quotes | R "Exact quotes" |

## 2. references/video.md (old 200 lines)

| old lines | what | where it went |
|---|---|---|
| 1-4 | title, "Status 2026-11-01 ... decision record" | cut (history; the file is now what is read of a video) |
| 8-9, 11-13 | table: embedded player, video file, audio file | RV "What is read" |
| 10 | the yt-dlp row: call, tracks, files, first line | RV "What is read", "The transcript", "Which subtitle track is read"; V "The call" (the flags) |
| 15-18 | why timestamps; `vtt_to_text` | RV "The transcript" (blocks of up to 30 s, a pause of 2 s); V "Rolling captions" (`vtt_to_text`, why) |
| 20-23 | limits | RV "Limits" |
| 25-46 | the yt-dlp environment and update | RV "yt-dlp itself" (user level); V "The call" (`--js-runtimes`, 4.8 s against 2.8 s, `--cache-dir`) and "yt-dlp's own update" (stamp, failed, lock, never backwards, the Windows job, three tries); the install by pypi.org's dates: `docs/setup.md` and `docs/pins.md` (Part 1) already hold it, V points there; `KNOWN-ISSUES 341, 342` cut |
| 48-52 | the census | V "The census" |
| 53-67 | formats, encoding, escaping, TTML, ASS; RuTube | RV "The transcript" (the list of formats); V "Formats" (`subtitle_text`, `_ttml`, `_xml`, escaping, `_ass_words`, `SUB_LIMIT`) and the RuTube measurement; the "answer said 'no subtitles'" history and `KNOWN-ISSUES 305-308` cut; "a track a site names automatic" to RV |
| 68-75 | a dub; suffixes on the first line | RV "Which subtitle track is read" and "How the answer names the track"; V "Which track is read" (`spoken_language`, `subtitle_kinds`, `answer.py`'s suffixes); `KNOWN-ISSUES 327, 358` cut |
| 75-84 | the early info; no info; `--no-playlist` | V "The call" (early info, why; an old yt-dlp; `--no-playlist`, why); RV (the two "not known" forms in the naming table; the playlist sentence); `KNOWN-ISSUES 467` cut |
| 84-89 | dub counts | V "The census", Dubs; RV "Limits" (13-19 s for a video with many dubs); ROADMAP.md already has the plan |
| 90-96 | the human track in the speaker's language; variants; id-named tracks; live chat | RV "Which subtitle track is read"; V "The second call" (`own_tracks`, `track_for`, 4-13 s, 15 s to fetch) |
| 97-102 | machine translation refused; `--ignore-errors` | V "The call" (`--ignore-errors`, why, 16 of 41) |
| 103-120 | rolling captions | RV "The transcript" (one sentence); V "Rolling captions" (all the figures) |
| 122-132 | what the answers did | V "The census", What the answers did |
| 134-137 | no transcript: page read as a page | RV "What a video that gives no transcript answers" |
| 139-145 | the table of yt-dlp's words | RV (the table, its history clause "It was `no subtitles in en,ru` ..." cut); V "When yt-dlp gives no track" (`ytdlp_why`) |
| 147-154 | `--refresh`; only subtitles; a media file cut in transit | RV (`--refresh` and the 15 minutes; "A media file cut in transit"); V "The path" (the stream's 403, `cut_transfer`, DASH); "was `media_only` with a short file ..." cut (history) |
| 156-167 | the usual recipe, not copied | V "What is not done, and why" (No index, no raw stream); P: a DECISIONS line |
| 169-177 | what would add capability (table) | ASR and frame OCR: decided against (V, P DECISIONS); speaker labels and translation: P ROADMAP; `READ_PAGE_ASR` (a name that exists nowhere) and the ffmpeg clause: cut |
| 178-181 | "ASR next ... frame OCR after that"; not a priority | cut: contradicted by the decision below it; "video is not a priority" is ROADMAP.md's "looked at much later" |
| 183-187 | what we will not do | V "What is not done, and why"; P: DECISIONS line |
| 189-196 | no local speech recognition, measured | V "What is not done, and why" (the measurement whole); P: DECISIONS line (ROADMAP.md's Video item repeats its figures: P proposes it point to DECISIONS) |
| 197 | no frame OCR | V; P: DECISIONS line |
| 199-200 | "a hard cap: a video longer than N minutes ..." | cut: moot, nothing is transcribed (P says so, for the lead to overrule) |

Also from the old video.md, checked against the code: "Bilibili" in the site list is no `VIDEO_URL` site (a Bilibili
address is read as a page): RV's list is `VIDEO_URL`'s (YouTube, TikTok, Vimeo, VK, RuTube, Dailymotion, Twitch, OK.ru).

## 3. references/manifest-schema.json, the descriptions

The check: `schema_check.py` (scratchpad) strips every `description` from the old and the new file and compares them:
"equal with every description taken out: True", 92 descriptions in each, 13 changed. Run again before the commit.

| field | what was there | now |
|---|---|---|
| root | `tests/props.py` named, "a test fails on a field missing here" | no test named; says `video`, `archive` and the items of `candidates`, `missing`, `improve` and `chain.skipped` are not listed field by field |
| `signals` | "status_reason is set by the code for every normal answer ... an older entry" | "status_reason is in every answer, a crash's included; a manifest that an older version saved may lack it." |
| `signals.script_document` | Yuque's Lake, Aliyun's developer articles | the container detail dropped; the value kept |
| `signals.broken_pdf` | `(KNOWN-ISSUES 309)` | cut |
| `signals.scanned_pages` | `(KNOWN-ISSUES 378)` | cut |
| `signals.broken_text` | `(KNOWN-ISSUES 379)` | cut |
| `signals.document_note` | "(it was `missing: converter`)" | cut |
| `signals.tabs` | "(tabs.py)" | cut |
| `signals.browser_step` | the AWS WAF case and `(KNOWN-ISSUES 460)` | the number cut; the case kept as what the field covers |
| `signals.browser_inside` | `netguard` | "the browser's guard against the local network" |
| `signals.tables` | the processes clause | "longer when other work slows it"; the rest kept |
| `images[].failed_at` | `PICTURE_RETRY_AFTER (30 s)` | "an answer printed 30 s or more later" |
| `ocr.script` | `(KNOWN-ISSUES 404)` | cut |

`url.final` (330 characters), `content.cover` ("40-90 %") and `signals.rescued_after` (60 s, holds) were left as they
are: they describe the field.

## 4. engines.md (HEAD) 423-454, 477-622, and answer.md 505-516

| lines | what | where it went |
|---|---|---|
| engines 423-429 | which subtitle track; the first line names it | RV "Which subtitle track is read" and "How the answer names the track"; V "Which track is read" |
| engines 429-432 | `--sub-format`, `subtitles.py`, `--ignore-errors` and the 429 | V "The call" and "Formats" |
| engines 433-436 | the packs `--setup` fetches; `--ocr-langs` | R "The language packs"; O "The packs `--setup` fetches" |
| engines 436-449 | `_ocr_plan`: the user's word, the text's script, OSD, Han, unsure, missing | O "How a scanned page's packs are chosen" and "A picture's packs"; R (user level); `row 404` cut |
| engines 449-454 | missing packs named; `--ocr N`'s line; tesserocr by path, 150 dpi | R "The language packs" (bullets); O "Rendering" (`_tess_page`) |
| engines 477-492 | which packs, Common Crawl | O "The packs `--setup` fetches", Why these; date cut |
| engines 494-499 | what a pack buys | O (same section) |
| engines 501-530 | the three ways, the table, OSD's scripts | O "Measured", Made pages; "this machine" dropped, the versions kept (tesserocr 2.13, tessdata_fast) |
| engines 532-539 | CJK with English; Han confidences; `latin_pack` | O "Measured" |
| engines 541-549 | 27 real scans | O "Measured", Real scans (the 27) |
| engines 551-561 | the four more | O "Measured", The four scripts |
| engines 563-579 | real scans as they come, the table | O "Measured", Real scans (the table: "before / after" named "without / with" the rules) |
| engines 580-622 | turned, vertical, unsure, Fraktur, the command, time | O "How a scanned page's packs are chosen" (the rules) and "Measured" (the figures); the Celeron run: O "Time", `KNOWN-ISSUES 73`'s `e2c` cut |
| answer 505-516 | track naming, the not-known forms, the suffixes | RV "How the answer names the track"; P: answer.md trims to a pointer (Part 2's) |

## From the old plan

- A browser cannot stand in for tesseract (`TextDetector` behind a flag, a secure page, "not implemented" on Windows):
  O "The engine".
- Why pdfplumber's "one line" score is no way to read a table (89 % of the papers' rows, words glued, 6 840 rows of no
  table; `find_tables()` made tables of figures): D "A PDF's tables", Measured.
- The cut ZIP: checked at the code, a cut ZIP is mended - read from the members that arrived whole (`zip_whole`, the
  HTTP step's `f["partial"]`): R "An archive cut, damaged, or no ZIP" and D "Cut in transit". The plan's measurement
  holds and is kept there: a DOCX's text whole from 10 % of its bytes. A cut PDF is not read (`cut_transfer()`): R
  "PDF" and D "Cut in transit", with a retest made for it (PyMuPDF 1.28.2: three arXiv papers open no page from 10, 25,
  50 or 75 % of their bytes, one none at 90 %; a PDF of 2002 none at 99 %). Part 1 is told (P) not to say "a cut ZIP is
  not mended".
- Nothing from the old plan was left unplaced.
