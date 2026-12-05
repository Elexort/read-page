# Inventory of references/engines.md

File read whole (950 lines, about 101 KB). Compared with SKILL.md, DECISIONS.md and ROADMAP.md. Claims checked against `scripts/`, `tests/`, `tools/` and `.github/` by search only.

How to read the table:

- Lines are the file's own line numbers. Many lines are one very long paragraph or table cell (the longest, line 662, is about 4 KB), so a line range is not a measure of volume. Where one line holds two kinds, the note says so.
- Notes for `MEASURE` say whether the conclusion is also stated nearby as a plain fact. Notes for `DECISION` give the first words of the DECISIONS.md line, or `not in DECISIONS.md`. Notes for `PLAN` give the ROADMAP.md line, or `not in ROADMAP.md`.
- `KI n` means a mention of `KNOWN-ISSUES n`; `row n` means a mention of `row n`. No `KNOWN-ISSUES` file exists in the repository, so every such mention points at nothing. There are 47 of them in this file (11 in line 662 alone).
- Section order and headings follow the file. The first section has no heading of its own beyond the title.

## Table

### Title and the engines table (lines 1-73, no sub-heading)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1-3 | Engines: what each one is for | HISTORY + MEASURE | Frame: "Measured on 2026-10-29/31", times warm, one page, one Windows machine | Frame is wrong for the file: dated items run to 2026-11-28 (lines 55, 174, 353, 810). Nothing a user acts on |
| 5-9 | (table) curl_cffi, curl, urllib rows | USE + BUILD | What each HTTP tier does, costs, fails at | Line 7 holds a 700-character encoding-detection chain (BUILD, said again at 369-388) |
| 10 | (table) defuddle row | BUILD + HISTORY | defuddle internals: clutter list, hidden-class rules, SVG, `<font>` rewrite, one pass | One 1.6 KB cell. KI 451, 462, 450. Only "+0.9 s" and "Fails at" are USE |
| 11 | (table) trafilatura row | BUILD + HISTORY | Table cell `<div>` unwrapped; "keeps 7-25 % of docs pages" | KI 463 |
| 12-19 | (table) html2text, browser, yt-dlp, Firecrawl, Jina, Exa, Tavily, defuddle.md rows | USE | What each is for, cost, where it fails, key needed | Line 15 has a MEASURE fragment ("11 of 14 hard pages"), restated at 23-24. Line 16 (Jina) has BUILD detail: envelope removed, `x-no-cache` |
| 20 | (table) site APIs row | USE + BUILD + HISTORY | Which sites have an API path; which flag each needs | 1.4 KB cell. KI 449. PubMed address forms are BUILD |
| 21 | (table) Wayback row | USE | Archived copy with `id_` | |
| 23-33 | (readers paragraph) | BUILD + MEASURE | Reader chain order, what moves on, what ends the chain, paid part ends on a wall | MEASURE: 14 hard pages, "three credits" at Amazon. Conclusion (the order, "asked once") is stated as fact in the same paragraph. Order claim is imprecise, see "Looks stale" |
| 35-38 | (site adapters) | BUILD + DECISION | Adapters exist only where the ordinary path fails | DECISION: not in DECISIONS.md (nearest is "General, not for one site"). Last sentence ("`--alternate` and `--screenshots` skip them") is USE. PubMed is missing from the list of reasons |
| 40-44 | (redirects by hand) | BUILD | Redirects followed by hand; `hop_refused()`, `host_is_private()`, curl protocol flags | |
| 46-53, 55-57 | (netguard) | BUILD | SOCKS5 proxy for the browser, flags, pinned addresses, no second lookup | DECISION in part: "Only the browser's connections are pinned..." |
| 53-55 | (netguard, why) | HISTORY | Playwright's request routing missed redirects; found 2026-11-06 | Inside the long line 55 |
| 59-66 | (netguard steps aside) | BUILD + USE | When netguard is off; then `chain.skipped`, `signals.browser_inside`, advice names `--allow-external` | The USE part is the last sentence only |
| 68-73 | (test block list) | BUILD + MEASURE + PLAN | `READ_PAGE_TEST_BLOCKLIST` for tests; one count (366 of 6 517 requests); open question | MEASURE: no conclusion, it ends on an open question. PLAN: not in ROADMAP.md. Developer-only variable |

### TLS fingerprints: which ones actually pass (75-111)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 75-90 | TLS fingerprints | MEASURE | Table: 14 sites, pass counts per fingerprint, 2026-10-30 | Conclusion stated as the rotation at 92-97 and the rules at 105-110 |
| 92-97 | (rotation) | BUILD | Order chrome151, firefox135, safari184, chrome124; plain curl at the end; macOS list | Says "at most 4 attempts": wrong, see "Looks stale" |
| 97-103 | (curl_cffi older than 0.15) | USE + BUILD + HISTORY | Old curl_cffi is skipped; `--caps` and `improve:` say why; version-reading rules | KI 411. DECISIONS.md: "A curl_cffi older than 0.15 is passed over". Lines 100-103 (how the version is read) are BUILD |
| 105-110 | Two rules | DECISION | Do not randomise; do not mix a bot User-Agent with a browser handshake | not in DECISIONS.md. Repeated in part at 359-361 |

### Browsers we try, in order (113-194)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 113-125 | Browsers we try | BUILD + USE | Where browsers are looked for; table of 16 candidates | The "Firefox / Safari: not used" row is USE. "Chrome SxS" (row 3-8) and "canary" (row 9-14) may be the same browser: not checked |
| 127-131 | (one browser, 20 s) | BUILD | One browser, one 20 s budget, rule in `settle.py` | 20 s said again at 653. Opens the 67-site measurement sentence |
| 133-139 | (done means) | BUILD | The four stop rules: settled, busy, error page, empty | |
| 141-149 | (what the measurement taught) | MEASURE + HISTORY | 67 sites, p50 5.4 s vs old rule 6.3 s; Celeron 3 lost vs 12 | Conclusion is stated at 133-139 as the rule. Old rule is HISTORY |
| 151-155 | (text-only render) | MEASURE + BUILD | Headless shell reads same text as Chrome, p50 4.6 vs 5.2 s | Conclusion ("takes the headless shell first") stated as fact in the same sentence |
| 155-158 | (page.md is the visible DOM) | BUILD + HISTORY | `checkVisibility`; innerText "was the page.md before" | |
| 158-162 | (when the browser starts) | BUILD + DECISION + MEASURE | Starts early only when surely needed; Celeron 5.5 to 11.9 s | DECISION: not in DECISIONS.md |
| 162-168 | (404/5xx; AWS WAF challenge) | BUILD + HISTORY | No browser for 404/5xx; empty challenge goes to the browser before any reader | KI 460. Overlaps 201 and 205, see section 5 |
| 168-184 | (when HTTP text goes to the browser; `shipped_state`) | BUILD + MEASURE + DECISION | `#/` route, weak text with a script, thin app page (200 words, 40 KB); 168 pages measured 2026-11-19; "no wider rule held"; "longer wins" chose wrong | Constants match `THIN_APP_WORDS`, `THIN_APP_STATE`. MEASURE conclusion is stated as the rule just before it. DECISION (no wider rule, not "longer wins"): not in DECISIONS.md. Last sentence (`--alternate` is for the thinner text) is USE |
| 184 | (`--dump-dom`) | BUILD | CLI fallback, 15 s | Repeated in the table at 654 |
| 186-191 | (headless, fresh context) | USE | Never drives the user's browser, no profile, no window; cookie jar droppable with `--clear-cookies` | "7 hours" is wrong, see "Looks stale". Lines 189-191 (snap, AppArmor, CI) are BUILD |
| 193-194 | (no browser) | USE | `missing: browser`; the rest still reads | |

### Rescue tiers at once (196-209)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 196-205 | Rescue tiers at once | BUILD | Which tools start together on which HTTP signal | Line 201 vs 163-168: see section 5 |
| 207-209 | (same answer, sooner) | BUILD + HISTORY | Same order of preference, only sooner; "took up to 20 s each in a row" | |

### Screenshots (211-240)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 213-216 | Screenshots | USE | What `N` counts, default 2, 1280x1568 glued picture, Pillow in `improve:` | |
| 218-219 | (scrolling) | BUILD + HISTORY + MEASURE | Scroll screen by screen; "the old full-page clip took 10-49 s a tile" | MEASURE conclusion stated as fact in the same bullet |
| 221-224 | (per screen) | BUILD + MEASURE | 0.6 s cap, 150 ms quiet, p50 0.14 s | Constants match `screens.py` |
| 225-228 | (bars) | BUILD + MEASURE | Header-like bar kept on screen 1; "left a 57-280 px band on 8 of 12 pages" | |
| 229-230 | (PNG/JPEG) | BUILD + MEASURE | Over 3.75 MB becomes JPEG q95 | Matches `screens.py` |
| 231-236 | (last screen; signals) | USE + HISTORY | `signals.screens`, `screens_needed`, `screenshots_failed` and its header line | HISTORY: "took no picture in silence before" |
| 237-238 | (PDFs, office files) | USE | PDF goes the same way; docx/xlsx/pptx/epub have no pages | |
| 239-240 | (cost) | USE + MEASURE | About 2 700 tokens a picture; MDN 6.9 s, Wikipedia 13.2 s | Old-way figure ("Moscow's three tiles took 124 s") is HISTORY |

### Rules that came out of the measurements (242-361)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 244-246 | Rules that came out... | DECISION | Do not ask a browser to be "better than curl"; two instruments | not in DECISIONS.md |
| 247-248 | | BUILD + USE | "Never trust one extractor": `main/visible` below about 0.35 is a fragment, `page.md` has the rest | Same 35 % threshold as SKILL.md 69, and at 306-307 |
| 249-253 | | DECISION + BUILD | One fresh context per page; a 404 is data; errors cost credits, each reader asked once | not in DECISIONS.md. "Each reader asked once" is also at 656 |
| 254-263 | (block rule) | BUILD | `blockrule.py`: which blocks come back, which stay out; header says `outside the text: N KB` | DECISIONS.md: "The block rule puts back what an extractor dropped". The header wording is USE (one clause) |
| 258-261, 263-275 | (block rule, numbers) | MEASURE + BUILD | 60 pages, 22 of 59 gain 95 KB; RFC 9110 5.5 to 374 KB; 290 pages with spans; 91 paywalled pages; 1 611 pages, 3 changed | Conclusion stated as the rule in the same paragraph. Price-card rule and KI 394 at 269-275; `mdtable.py` rule at 261-264 is BUILD |
| 276-290 | (code is the page's `<pre>`) | BUILD + MEASURE + HISTORY | `code_lines`, `fences_apart`, `fence_after`; counts on 1 591 pages | KI 417. The CommonMark fence rule (288-290) is BUILD only |
| 291-299 | (site chrome before the text) | BUILD | `sitechrome.py`: which blocks before the text are chrome | |
| 299-308 | (a notice is no chrome; measured and not taken) | DECISION + MEASURE + HISTORY | Site notices stay; "keeping the chrome's blocks out everywhere was measured and not taken" | KI 423. First part: DECISIONS.md "A site's own notice stays in the text." Second part (872 blocks, 129 articles under 35 %): not in DECISIONS.md. Line 304 also holds the `strip_tags` story (a 56 s title) |
| 309-319 | (a `<noscript>` note) | BUILD + HISTORY | `noscript_notes`, what counts as a note | KI 418 (Yahoo News pick 198 to 36 words) |
| 320-325 | (an entity is the character) | BUILD + MEASURE | `refs_as_characters`; 98 files change | KI 469 |
| 326-330 | (a heading's words are its line) | BUILD + MEASURE | `headings_unwrapped`; 95 files change | KI 421 |
| 331-345 | (headline on top) | BUILD + MEASURE + HISTORY | `page_title_on_top` rules: which h1, which title, "four fifths of its words" | KI 425, row 372, 464, 465. 187 of 1 013 texts. About 2 KB for one rule |
| 346-356 | (an article a script holds) | BUILD + MEASURE | `lake.py`: Aliyun's Lake documents drawn first | 16 articles, 2026-11-28: 29-30 words to 98-100 % of the document. One site, which DECISIONS.md "General, not for one site" says is discussed first |
| 357-358 | | DECISION + USE | Internal hosts never go to a third party and never use TLS impersonation | not in DECISIONS.md as such; DECISIONS.md "`--allow-external` is leave to show..." covers part. Said at 8, 15, 40-44 |
| 359-361 | | DECISION + HISTORY | Pin more than one fingerprint; 2026-10-30 npm 403 for `chrome` | not in DECISIONS.md. Same fact as 92-97 and 7 |

### Language and encoding outside English (363-475)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 365-367 | Language and encoding... | BUILD | Intro; stdlib only; `tests/cjk.py` | |
| 369-388 | (the bytes of a page) | BUILD + MEASURE | Codec detection order and tests; 42 old-code-page cases: 30 right with charset_normalizer | MEASURE conclusion is not stated as a short fact elsewhere. Last sentence ("Still wrong: Hebrew..., ISO-8859-2 taken for windows-1250") is a USE limit and matches ROADMAP.md "Text with no charset declared, taken for windows-1250..." |
| 389-394 | (a guess says so) | USE | `url.charset`, `signals.charset_guess`, `(guessed)`, `(doubtful)`, when nothing is said | README 417-418 says it too |
| 395-409 | (addresses) | BUILD + USE | IRI to URI, punycode, UTS 46, redirect Location bytes | The "address the user gave is what the manifest keeps" clause is USE |
| 410-422 | (what is sent in the user's name) | USE + BUILD | `READ_PAGE_LANG`, where the default comes from, `Accept-Language`, subtitle languages, OCR packs | README 412-414 and answer.md 448 mention the variable. The per-OS lookup order (410-415) is BUILD |
| 423-432 | (which subtitle track) | USE + BUILD + HISTORY | Order of tracks; the first line names the track | HISTORY: `--ignore-errors` because 429 on a machine translation stopped yt-dlp. video.md was not read; likely overlaps |
| 433-436 | (OCR languages, the packs) | USE | Fourteen packs for everyone, user's packs, `osd`, `--setup --ocr-langs` | Matches `OCR_DEFAULT_PACKS`. Also at 491-492, 749-753, 810-811 |
| 436-452 | (OCR pack choice) | BUILD | `_ocr_plan`: the whole chain of choices with constants | 17 lines; one sentence |
| 450-454 | (missing packs; tesserocr path) | USE + BUILD | `signals.ocr_missing_langs`, `improve`, 150 dpi kept | |
| 455-464 | (programs with narrow arguments) | BUILD + HISTORY | ANSI-code-page arguments, ASCII staging folder, 8.3 name, `PYTHONUTF8=1` | Mentions 8.3 names; see section 5 |
| 465-472 | (POSIX locale not UTF-8) | BUILD + USE | Paths as locale bytes; links under ASCII names; `manifest.json` escaping | Rare case |
| 473-475 | (MCP stdin) | BUILD + HISTORY | stdin is UTF-8 whatever the locale | README 420 says the same |

### OCR languages, measured (477-622)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 479-492 | Which packs | MEASURE + DECISION | Common Crawl language shares; why these ten, then four more | Conclusion (the 14 packs) is at 433-436. Same text is in a comment at `scripts/ownenv.py` 175-188. DECISION: not in DECISIONS.md |
| 494-499 | (what a pack buys) | MEASURE | CER, English alone vs own pack, per language | Conclusion stated as fact at 433-454 |
| 501-530 | The three ways | MEASURE | 94 synthetic scans; table English / all ten / per page / own pack | Conclusion is stated at 520-526 and in DECISIONS.md "A scan is read with the pack of its script, not with every pack at once" with the same numbers (5.6 %, 5.2 s, 46.7 %, 1.4 %, 2.15 s) |
| 532-539 | (CJK pages with English words) | MEASURE | Does English need to sit beside a pack | Conclusion in `_ocr_plan` text at 445-447 |
| 541-549 | (27 real scans) | MEASURE | Wikisource scans; vertical pages unread | Ends with the vertical-pack story, see 591-599 |
| 551-561 | The four more | MEASURE | Arabic, Greek, Thai, Hebrew; Greek trust 0.4; 7 real scans | `OCR_SCRIPT_TRUST` Greek 0.4 matches code |
| 563-580 | Real scans as they come | MEASURE | 92 pages, corpus described, before/after table | |
| 582-590 | Turned | BUILD + MEASURE | Rotate upright from 5.0, re-ask the script, re-read if confidence under 60 | Conclusion partly stated; BUILD and MEASURE interleaved |
| 591-599 | Vertical | BUILD + MEASURE | Vertical packs, order and thresholds; layout mode vs one block 67.4 vs 79.3 % | DECISIONS.md: "Measured and left out: one block of vertical text assumed (79.3 % against 67.4 %)". Last sentence (old Korean prints near unread) is a USE limit |
| 600-607 | Unsure of the script | BUILD + MEASURE + DECISION | At most three likeliest packs; five-line probe tried and not taken | DECISIONS.md: "every script's pack tried on an unsure page" |
| 608-611 | Fraktur | BUILD + MEASURE | OSD names it; read with `frk` alone | ROADMAP.md "Fraktur read at 300 dpi" is another point (dpi) |
| 612-614 | The tesseract command | USE + BUILD | Command fallback cannot read vertical or unsure pages; tesserocr can | A limit a user may meet |
| 615-622 | Time | MEASURE + HISTORY | Emulated Celeron timings, all within 55 s; one skipped check fixed | KI 73. Conclusion ("within the read's 55 s, no page late") is in the same sentence |

### Every timeout, retry and fallback (624-681)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 624-634 | Every timeout... | BUILD + USE | `budget.py` step records; `READ_PAGE_DEBUG=1`, log kinds | README 507 mentions `READ_PAGE_DEBUG`. Constants match `budget.py` |
| 636-642 | (a read ends by 55 s) | USE + DECISION + BUILD | 55 s for CLI and MCP; the tail of 6 s; `--download` has no deadline | DECISIONS.md: "One deadline of 55 s bounds a whole read." Also SKILL.md 30, answer.md 388-394, mcp.md 255 |
| 644-651 | (table) HTTP, fingerprints, curl, certificate, redirects | BUILD | Bounds per HTTP step | 14 s, 45 s, 7.5 s, 8 hops match code. Row 647 contradicts 92-97 |
| 651-652 | (table) extraction; page over 3 MB | BUILD + MEASURE | Extraction workers; HTML spec took 155 s and 1.2 GB before | Conclusion is the rule in the same cell |
| 653-654 | (table) browser, `--dump-dom` | BUILD + HISTORY | 25 s step; second browser only on failed start | "used to double the step" HISTORY. 20 s repeated from 129 |
| 655-658 | (table) site API, readers, Wayback, pictures | BUILD + MEASURE + DECISION | Bounds; "the API answered on all 16 reads"; "6 s, not 4: 129 reads" | The 6 s decision is not in DECISIONS.md (DECISIONS.md says tuned values stay where they stand) |
| 659-661 | (table) converters, our EPUB/ODT/RTF readers, picture order | BUILD + MEASURE + HISTORY | Bounds; hostile files held a read 62-91 s before, now 8.9 s | |
| 662 | (table) a PDF's tables | BUILD + MEASURE + HISTORY | The pace and memory rules for layout processes; the kill rules | About 4 KB in one cell, 16 KI/row mentions. DECISIONS.md has three lines on it: "Table pages go to as many model processes...", "The model's 10 s count its own work...", "On a hybrid CPU a background read plans..." |
| 663 | (table) `--alternate` on a PDF | BUILD + MEASURE | 2-page warm-up, then calls of 10 pages | |
| 664-665 | (table) OCR; yt-dlp | BUILD + USE | OCR 30 s, 3 pages; yt-dlp 20 s, fallback to youtube-transcript-api | |
| 667-675 | (before and after the deadline) | HISTORY + USE | Worst case "105 s" before, 55 s now; `too_large` / `error` wording for a cut PDF; what arrives is kept | The status wording is USE (also answer.md). 105 s is HISTORY |
| 677-681 | (start-up is cheaper) | HISTORY + BUILD | PATH lookup once, lazy urllib openers, warm MCP process | |

### Optional dependencies, and `--setup` (683-950)

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 685-699 | Optional dependencies | USE | Table: which package adds what, in `improve[]` terms | Line 694 holds a HISTORY aside ("pandoc left on 2026-11-21"); said again at 755-756, 768-769 |
| 701-717 | (`--setup`, the folder) | USE + DECISION + BUILD | Where the environment lives per OS; which folders `--setup` accepts; 120-character Windows limit; not AppData | DECISIONS.md: "`--setup` takes a folder as its own only when...", "A Windows home longer than 120 characters is refused...", "On Windows the environment lives in the home folder...". KI 343. Reasons (WinError 206, MSIX, 372 us vs 49) are MEASURE/HISTORY |
| 717-762 | (what `--setup` installs) | BUILD + MEASURE + HISTORY | One paragraph of about 45 lines: uv, CPython, lock, Node, npm, defuddle lock, packs, hash rules, A/B of tessdata_fast | All pin numbers match `envsetup.py`, `setup-lock.txt`, `defuddle-lock.json`. KI 351, 171. DECISIONS.md: "Node comes from Playwright's wheel", "No source in plain http, every package by its hash". MEASURE: tessdata A/B (757-761), Node saving 33-53 MB. Hash rules are said again at 846-857 |
| 763-777 | Platform floors | USE + MEASURE | Which platform lacks which engine; how a missing engine is fixed | MEASURE: a CI install on every runner, 2026-11-21. `install.yml` exists. Conclusion ("what still reads") is stated in the same paragraph |
| 779-786 | OCR under a folder with letters outside ASCII | BUILD + HISTORY | `tess_dir`, 8.3 name or relative path | Old failure told as a story |
| 788-807 | (detached work, state file, follower) | BUILD + HISTORY | Detached run, `setup.state`, a second `--setup` follows | KI 345, 346, 354 |
| 808-813 | (first line, sizes) | USE + MEASURE | About 410 / 445 / 400 MB download, about 0.9 / 1.0 / 0.85 GB kept | SKILL.md 80 says "~0.5 GB download": see section 5. Real-install figures 2026-11-21 are MEASURE |
| 813-819 | (steps overlapped) | MEASURE + DECISION | Built and measured, 62/68 s vs 68/65 s, no gain, not kept | not in DECISIONS.md. ROADMAP.md: "`--setup` with its steps overlapped" says 7 to 19 % sooner on weak machines, not adopted: the two differ in what they report |
| 820-845 | (the venv, the hop, the start-up check) | BUILD + MEASURE + HISTORY | New venv per pin set; `ownenv.use` hop; handshake file | KI 354. MEASURE: `--version` 0.18 / 0.24 / 0.34 s |
| 846-857 | (what is fetched is checked) | BUILD | List of hash checks per source; system certificate store | Repeats 718-745 |
| 858-872 | (folders and uv cache) | BUILD + MEASURE | `cache/` folders; `uv cache clean` vs `prune` numbers | KI 347 |
| 874-883 | (redirected installers, redaction) | BUILD + HISTORY | `redact`, `redact_log` | KI 344 |
| 883-891 | (no plain http) | DECISION + USE | `refuse_plain_http`, `READ_PAGE_ALLOW_HTTP` for an intranet mirror | DECISIONS.md: "No source in plain http, every package by its hash..." |
| 891-904 | (`UV_NO_CONFIG`, pip config) | BUILD + MEASURE | Why uv config is ignored; pip index becomes uv index | Measured with uv 0.13.9 |
| 905-909 | (mirror variables) | USE | One variable per mirror, listed | README 385-395 lists the same variables |
| 910-913 | (symlink, `NODE_TLS_REJECT_UNAUTHORIZED`) | BUILD + MEASURE | `UV_NO_VERIFY_HASHES` not passed on; symlink mode replaced by hardlink | |
| 915-945 | (home folder rights) | BUILD + USE + PLAN | Windows ACL and POSIX mode checks, links, what is refused | KI 355, 431, 430, 433, 350, 432. PLAN at 935-937 and 941-942 ("not looked at yet"): ROADMAP.md "The rights of a home folder under the user's profile, and of every folder above a home" and "A home's ACL on macOS". About 30 lines for one check |
| 947-950 | (`caps()` cache) | BUILD | `caps.json`, kept an hour | Matches `caps()` docstring |

## 1. Share by kind

Rough share of the file's text, by volume (characters), judged by the main kind of each stretch. Line counts mislead here because the long lines (10, 20, 662, 717-762, 915-945) are much heavier than the short ones. Error about plus or minus 5 points per kind.

| kind | share |
|---|---|
| BUILD | about 48 % |
| MEASURE | about 26 % |
| USE | about 15 % |
| HISTORY | about 7 % |
| DECISION | about 4 % |
| PLAN | under 1 % |

By section (lines, main kinds):

| section | lines | main kinds |
|---|---|---|
| Title, engines table, readers, adapters, netguard, test block list | 1-73 | USE (table) then BUILD |
| TLS fingerprints | 75-111 | MEASURE, BUILD |
| Browsers we try | 113-194 | BUILD, MEASURE |
| Rescue tiers | 196-209 | BUILD |
| Screenshots | 211-240 | USE, BUILD |
| Rules that came out of the measurements | 242-361 | BUILD, MEASURE |
| Language and encoding | 363-475 | BUILD, USE |
| OCR languages, measured | 477-622 | MEASURE (almost all) |
| Every timeout... | 624-681 | BUILD (table), USE (the 55 s) |
| Optional dependencies, and `--setup` | 683-950 (28 % of the file's lines) | BUILD, then USE and MEASURE |

The text a user or agent needs is mostly in these places: the engines table (5-21), TLS rule (97-103), browser privacy and `missing: browser` (186-194), screenshots (213-216, 231-240), the guess markers (389-394), `READ_PAGE_LANG` and subtitle track (410-432), OCR packs (433-436, 450-454), the 55 s deadline (636-642), the dependency table (685-699), the `--setup` folder rules and download size (701-717, 808-813), platform floors (763-777), mirror variables (905-909). That is roughly 15 % of the file.

## 2. Said twice

With SKILL.md (only what is longer than a sentence):

- `--allow-external` gates public readers and archives: SKILL.md 27-29; this file 15, 19-21, 656 (table cells and row), 23-33.
- The 55 s read deadline: SKILL.md 30; this file 636-642 (and answer.md 388-394, mcp.md 255).
- Fragment threshold, under 35 % of the page's words: SKILL.md 69; this file 247-248 and 306-307.
- `--force-external` sends the address to public readers, only on the user's yes: SKILL.md 99-101; this file 15 and 204.
- `--alternate` re-reads with every extractor when the text looks thinner: SKILL.md 98-99; this file 180-181.
- `missing:` / `improve:` and `--setup` as the fix: SKILL.md 78-81; this file 193-194, 685-687, 808-813. The download size differs (see section 5).

Inside the file:

- Hash and pin checks of everything `--setup` fetches: 717-745 and 846-857 (uv wheel, Node archive, npm tarball, packs, yt-dlp from pypi.org, defuddle lock).
- Fingerprint rotation and why more than one: 92-97, 359-361, 647; also the table line 7 and 98.
- Deadlines: 636-642 and 667-675 (what a bound keeps), the 20 s browser budget at 129 and 653, `--dump-dom` 15 s at 184 and 654, "each reader is asked once" at 252-253 and 656, "12 s each" at 23-33 and 656.
- Internal hosts stay local: 15, 40-44, 357-358.
- The fourteen OCR packs: 433-436, 491-492, 749-753, 810-811. The pack choice per page: 436-452 and 520-526.
- Same 35 % fragment line: 247 and 306-307.
- `pandoc` left on 2026-11-21: 694, 755-756, 768-769.
- Non-ASCII folder and the ANSI code page: 455-464 and 779-786 (same cause, two places).
- Windows home limit and AppData: 709-718 and again through the whole `--setup` text; also DECISIONS.md.
- Plain-http refusal and mirror variables: 883-891 and 905-909; README 385-395 lists the variables too (not compared word for word).

## 3. Looks stale

Checked in `scripts/`. Things that hold (not listed one by one): all files named in the text exist (`siteapi.py`, `netguard.py`, `settle.py`, `screens.py`, `blockrule.py`, `mdtable.py`, `sitechrome.py`, `lake.py`, `intl.py`, `budget.py`, `debuglog.py`, `docreaders.py`, `envsetup.py`, `subtitles.py`, `ddworker.js`, the three lock files, `tools/setup_lock.py`, `tests/cjk.py`, `.github/workflows/install.yml`); every named function and constant I searched exists (`wall_signal`, `hop_refused`, `host_is_private`, `browser_policy`, `system_proxy`, `shipped_state`, `page_title_on_top`, `noscript_notes`, `code_lines`, `fences_apart`, `fence_after`, `strip_tags`, `refs_as_characters`, `headings_unwrapped`, `_ocr_plan`, `script_pack`, `latin_pack`, `host_ascii`, `system_languages`, `foreign_home`, `link_gone`, `others_home`, `secure_home_posix`, `refuse_plain_http`, `redact`, `redact_log`, `OCR_*`, `WIN_HOME_MAX`, `SETUP_MARKS`, `NPM_INTEGRITY`, `NODE_SHA256`, `NODE_WHEEL_SHA256`, `UV_WHEEL_SHA256`); the pins match (uv 0.13.9, CPython 3.13.18, 54 packages, 1 092 hashes, 16 top packages, defuddle 0.19.4 with 27 lock entries, npm 11.19.1, Node 24.22.3 and 24.19.0, 125 tessdata packs, `--before=2026-11-19`); timeouts match (`HTTP_STEP_SECONDS` 45, connect 7.5, 8 redirects, readers 12 s and 20 s, archive 20 s, browser 25 s, `WALL_LOAD_SECONDS` 10, `OCR_TIMEOUT` 30, PDF tables 10, site API 10, tail 6 s, deadline 55 s, huge page 3 MB).

What did not hold:

1. Line 188: the cookie jar lives "7 hours". Code: `COOKIE_TTL = 6 * 3600`, adjustable 2-24 h by `READ_PAGE_COOKIE_HOURS` (`scripts/readpage.py` 133-137). README 324 and 484 and answer.md 305 and 396 say 6 hours. The variable is not named in this file.
2. Line 92: the rotation is "at most 4 attempts". Code: `HTTP_ATTEMPTS = 2`, a third family only after two plain 403 answers (`scripts/readpage.py` 160, 2901-2904); `IMPERSONATIONS` has four entries but the loop stops earlier. The file's own table at 647 says "1 each (2, a 3rd after two plain 403s)", so lines 92 and 647 contradict each other.
3. Lines 23-24: the readers form a chain "in the order measured" (Firecrawl 11, Exa 10, Jina 8, ...). Code: `READERS = ("firecrawl", "jina", "exa", "tavily", "defuddle.md")` (`scripts/readpage.py` 9408); the code comment says "Exa is third so its credits go to search". Jina is second though it opened fewer pages than Exa.
4. Line 3: "Measured on 2026-10-29/31" as the frame of the whole file; later sections carry dates up to 2026-11-28, and the table's cost columns were not rechecked.
5. Lines 109-110: the honest UA is `read-page/0.4`. This matches `UA` in `readpage.py` 140, but `siteapi.py` 25 sends `read-page/0.5`, and the skill's version is 0.5.4. Not wrong, but the number looks old.
6. Line 7 and 98-103 name `scripts/intl.py` and `curl_cffi` 0.15 / 0.17: hold. No other number differed.

Not checked: any behaviour, every figure in the measurement sections, the long text of lines 662 and 701-762 beyond the pins.

## 4. Entry points

Where a reader is sent to this file (searched SKILL.md, README.md, `scripts/`, `references/`, `tests/`, `tools/`, `.github/`, CHANGELOG, CLAUDE.md, STATE.md):

| from | text | points to |
|---|---|---|
| SKILL.md 130 | "Engines, measured: [engines.md](references/engines.md)" | the whole file, no section |
| README.md 422 | "Details: `references/engines.md`" at the end of the language and encoding paragraph | "Language and encoding outside English" (363-475). The sentence before it advises `PYTHONUTF8=1` / `chcp 65001` for the console; the file has nothing on that (464 is about programs the skill runs) |
| README.md 562 | docs list: "`references/engines.md` (every tier, timeout and failure mode)" | the whole file; the description fits only 624-665 |
| references/answer.md 393 | "the table with the reasons is in engines.md" | "Every timeout, retry and fallback" table (644-665) |
| references/documents.md 156 | `engines.md#ocr-languages-measured` | "OCR languages, measured" (477-622); the anchor exists |
| references/mcp.md 255 | "Every read ends by its 55 s deadline anyway (see `references/engines.md`)" | 636-642 |
| scripts/ownenv.py 188 | comment "never better than the page's own pack: references/engines.md" | 501-530 (520-526) |

No test, tool, workflow or CHANGELOG line names the file. `scripts/engines.py` is a different file (a module) and shares only the name. The file itself links to `documents.md` (694, 756), `video.md` (732) and its own anchor `#ocr-languages-measured` (751).

SKILL.md sends an agent here with the label "Engines, measured", and the label tells nothing of what an agent may look for; the only places other docs send a reader to are the deadline (636-642 and the table), the OCR measurement (477-622) and the encoding section (363-475).

## 5. Anything else that looks wrong

- Line 7 versus 647 versus code on the number of TLS attempts: see section 3, item 2. An agent or a developer reading line 92 would count four attempts and would mis-read a trace.
- Line 15 and 204 say a URL with a secret goes to Firecrawl "only with `--force-external`"; line 201 says a wall's status or header sends "the readers (when allowed) beside the browser". Both are consistent with SKILL.md, but "when allowed" is not defined in the file, and an agent reading only this file cannot tell what allows it.
- Lines 163-168 against 201 and 205: an empty AWS WAF challenge goes to the browser "before any reader"; a wall's status or header starts the readers "beside the browser". The first is a special case of the second, but the text does not say so, and "header" in 201 can be read as including it.
- Line 808-813 says the first line announces about 400-445 MB to download; SKILL.md 79-80 says "~0.5 GB download". Not a contradiction by rounding, but two numbers for one fact in two shipped files.
- DECISIONS.md "Node comes from Playwright's wheel: 36 to 56 MB less to download" against this file's 33-53 MB (line 733; archives 36.0 to 55.6 MB minus npm's 2.9 MB tarball give 33-53). The two documents differ by about 3 MB.
- DECISIONS.md "A Windows home longer than 120 characters is refused; no 8.3 short name is used", while lines 459 and 781 use 8.3 names for the staging folder and the tesserocr data folder. Different folders, but a reader may take them as opposed.
- Lines 305-308 and 813-819 and 158-162 and 168-184 record turned-down options ("measured and not taken") that DECISIONS.md does not hold.
- Section size: "Optional dependencies, and `--setup`" is 268 of 950 lines (28 %) and one paragraph (717-762) is about 45 lines with no break. Line 662 is a single table cell of about 4 KB with 16 issue references. Lines 10 and 20 are cells of 1.4-1.6 KB. For an agent that opens this file for one answer, these are the hardest places to read.
- The `## Rules that came out of the measurements` section (242-361) is 120 lines of per-step algorithms (block rule, code fences, chrome, noscript, entities, headings, title, Lake). Each one carries its corpus counts; none of them tells a user anything to act on beyond the header's `outside the text: N KB` (258).
- `KNOWN-ISSUES` mentions point at a file that is not in the repository (47 mentions); `row N` mentions (rows 270, 272, 282, 285, 287, 315, 317, 372, 404, 464, 465) point at the issues table that no longer exists.
- Line 7 and 395-409: the file mentions `intl.py` for encoding, and 369-388 repeats the detection steps in more detail. Table cell and section both state the codec list.
- Section titled "OCR languages, measured" (477-622) is 146 lines of events with corpus names, in a file whose SKILL.md label is "Engines, measured". The conclusions live at 433-454 and in DECISIONS.md (the OCR bullets).

## Unsure of

- The shares in section 1 are estimates by eye of volume, not computed. Mixed lines (the long table cells, 717-762, 915-945, 369-388) could move several points between BUILD, MEASURE and HISTORY.
- "Chrome SxS" and "canary" in the browser table (113-125) may be the same browser; not checked in code.
- Whether SKILL.md's "~0.5 GB" is meant as an upper round figure.
- Overlaps with README.md, answer.md, documents.md and video.md were only spot-checked where an entry point or a variable name led there; those files were not read whole.
