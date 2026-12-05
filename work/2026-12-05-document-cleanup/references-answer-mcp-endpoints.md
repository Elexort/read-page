# Inventory: references/answer.md, references/mcp.md, references/endpoints.md

How to read this. Line numbers are those of the files as read on 2026-12-05 (answer.md 570 lines, mcp.md 292, endpoints.md 35). The files are hard-wrapped at about 120 characters, so a count of lines is close to a count of bytes, except in tables and a few very long lines (named below). Shares count non-blank lines and are rounded; where a stretch mixes kinds, its main kind is counted and the others are named in the table. `KI n` stands for `KNOWN-ISSUES n`. The file `KNOWN-ISSUES.md` does not exist anywhere in the repository (no match for `**/KNOWN-ISSUES*`), so every `KI n` and `row n` in these files points at nothing.

Reading choices: (1) a mention of a measurement inside a USE sentence ("measured on 34 pages") is noted in the note column, but the stretch stays USE if the sentence's job is to say what to do or how to read a field; (2) `DECISION` notes quote the first words of the DECISIONS.md line that says the same; (3) "SKILL.md" in the notes means the file at the repository root.

---

## 1. references/answer.md

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1-4 | title, intro | USE | one-paragraph index of what the file holds | |
| 6-17 | The answer: the header | USE + HISTORY | what the header rows `reason:`, `ignored:`, `document:`, `screenshots:`, `advice:`, `missing:`, `improve:` mean and when each appears | one `KI 415` (17); the `improve:` rule (when a key is named) is a use rule |
| 19-30 | The answer: sample | USE | a complete sample answer with outline, `next:` and the command | same sample as SKILL.md 36-44 |
| 32-35 | frame lines blanked: what and why | USE + HISTORY | a page line that imitates `EOF` / `next:` is blanked, an empty line stays so numbers do not move; the fake-EOF story | `KI 362`. DECISION inside: "A page's line that imitates the frame is blanked, not marked" |
| 36-68 | frame lines blanked: the matching rules | BUILD | exhaustive rules: which dashes, invisible characters, look-alike scripts, NFKD, Unicode 17 vs 15 confusables, brackets, CR/NEL, which prose and SQL/Lua comments stay, with many examples | `KI 397` (47). 33 lines, the largest BUILD block of "The answer". An agent cannot act on any of it. BUT code and tests name this paragraph as the spec: `scripts/answer.py` 905-906 and `tests/contract.py` 1775, 1800 say "references/answer.md says which" (lines 58-68 are the part meant) - a move needs those comments changed |
| 69-72 | what gets past is the page's | USE + HISTORY | not covered: the frame's meaning in other words; SKILL.md's rule that a `next:` with another command is the page's words | `KI 440`. Repeats SKILL.md 86-93 nearly word for word. DECISIONS.md has it as "Whose words." |
| 74-79 | the lines around the text | DECISION + HISTORY | the line above the text names where it starts, never where it ends; the Zed incident | DECISIONS.md: "The line above the text names where it starts, never where it ends". `KI 276`, `KI 279` |
| 79-86 | the `next:` command: how it is built | BUILD | which interpreter name, quoting, absolute path in forward slashes, `py -3.13`, which flags are carried and which never (`--refresh`, `--screenshots`, `--ocr`, `--json`, `--force-external`) | `KI 293`, `KI 442`. The list of carried flags is a rule for whoever codes the continuation; an agent copies the command |
| 86-92 | the `next:` command: how to run it | USE | it runs as printed in bash, PowerShell, cmd; when the address has a risky character the line says "the same command with --from N ..." in words, and the agent must then write the command itself | the only place that says what an agent does when the command is replaced by words |
| 92-96 | the command: IRI for percent-escapes | BUILD + HISTORY | a percent-escaped address is named as an IRI with `--dir` of the folder | `KI 294`. Wikipedia/Moskva example |
| 96-98 | EOF line, stray `──` | USE | the last line of the last block; a copied decoration is dropped and named on `ignored:` | |
| 100-104 | the outline: size and thinning | BUILD | at most 2.5 KB; deepest levels that fit; fewer than 12 rows then next level thinned evenly; fewer than two headings then a row per block | numbers match `scripts/answer.py` 33-34 (`OUTLINE_BYTES`, `OUTLINE_MIN`) |
| 104-112 | the outline: row forms | USE + HISTORY | `outline (line, first words):`, `[page · 10]`, `[rows · the last 10 of 217 start here]` and what they point at | `KI 321`, `380`, `326`, `447` (four stories of a model misreading a row) |
| 114-119 | block size and what harnesses cut | DECISION + MEASURE | 7 900 chars / 9 980 bytes / 495 lines as the harnesses' code had it on 2026-11-26 (Cline, Codex, Roo Code) | DECISIONS.md: "A block is at most 7 900 characters". The harness figures are a dated reading of other programs' code; the conclusion (the three limits) is stated as plain fact in the same stretch and in SKILL.md 48-49 |
| 119-121 | what the block size costs | MEASURE + HISTORY | about 7 700 chars where it was 9 850; Node's fs reference takes 54 answers instead of 43 | conclusion not stated elsewhere; it is the cost of a decision |
| 121-125 | where a block ends | BUILD | ends at a blank line or at a hard-wrapped paragraph end; heading goes with what it heads | `KI 428`, `KI 453` |
| 126-132 | `--from N` | USE | prints the block starting at line N from the saved copy; `--file` switches; if the copy is gone the page is read again and a `note:` says lines may have moved | |
| 134-144 | `--from "text"` | USE + HISTORY | start at the first line holding the text; markers by type and name; digits alone are a line number | `KI 302`. Same as mcp.md 104-110 |
| 146-156 | `--chars C` | USE + DECISION + HISTORY | how much one answer holds; 7 000 to 150 000; values outside are named on `ignored:`; `--to` is gone | DECISIONS.md: "A block is at most 7 900 characters, ... `--chars` takes no less than 7 000". `KI 295`. The `--to` removal story (until 2026-11-27) is history |
| 158-159 | no numbers in the text | USE | the text's lines carry no numbers; outline and pointers do | DECISIONS.md: "The text's lines carry no numbers" |
| 161-168 | files table | USE | `content.md`, `page.md`, `raw.*`, `manifest.json`, `img/`, `shots/` | |
| 170-172 | line length | USE | no line over 1 998 characters, a longer one is cut and every piece kept | matches `scripts/answer.py` 35 |
| 176-185 | Statuses: the table | USE + BUILD | meaning and next step of the eight statuses | cells are very long (the `blocked` cell about 1 KB). Holds BUILD details (20 languages, under 40 words, 5xx handling), one site-specific example (DPG Media's consent page, `KI 420`) and one measurement (`--alternate` opened none of 8 measured walls). The table is the heart of the file |
| 187-198 | engine labels: document, browser, reader | USE + HISTORY | what `document (pymupdf)`, `(browser)`, `(server; ...)`, `reader:firecrawl` mean | `KI 380`, `330`, `416`. Dense: one paragraph of 12 lines |
| 198-204 | `reader:fxtwitter`, what the flag governs | USE + HISTORY | fxtwitter is a public service; what `--allow-external` governs | `KI 449`. Repeats endpoints.md 21 and 27-29 |
| 204-210 | `api:NAME`, `chain.tried` | USE + HISTORY | which services were asked; `:failed`, `:unused` | `KI 448`. SKILL.md 54-56 says the shorter form |
| 211-214 | `server:markdown` | USE + HISTORY | the site answered in that type; menus-first Markdown starts at the title heading | `KI 422`. Repeats endpoints.md 6-8 |
| 215-222 | `+ N blocks of page.md`, `outside the text`, notices, video | USE + HISTORY | what the engine suffix and the `outside the text:` row mean; a site's notice is the page's text; nothing is dropped for being hidden | `KI 423`. DECISIONS.md: "A site's own notice stays in the text" |
| 222-228 | `maybe a fragment` | USE + HISTORY | the share under 0.35 means the answer shows `page.md`; the exception for a page of crumbs | `KI 419`. SKILL.md 69 says it in a line |
| 229-232 | `signals.script_document` | BUILD | a script-held article (Lake, Yuque, Aliyun) is drawn for the extractors | site-specific mechanism; not an agent's concern |
| 233-237 | why the share is shown only where it decides | MEASURE + DECISION | on the acceptance bench 7 of 40 whole texts were under 70 %; "49 % of the page" was read as half the content | DECISIONS.md: "The text's share of the page is shown only where the text may be a fragment". The conclusion is stated as plain fact in the same stretch |
| 237-243 | `partial`, `signals.paywall` | USE | a cut transfer; a page that says it is paywalled stays `ok` | |
| 243-246 | paywall: what the block rule puts back | BUILD + MEASURE | on 91 paywalled pages 147 blocks stayed out | DECISIONS.md: "The block rule puts back what an extractor dropped" is the nearest line; the count is not stated elsewhere |
| 246-250 | `paywalled:` first line | USE + HISTORY | the answer shows `content.md` with no `next:` through the menus | Spiegel, Le Monde and the bench's two fragments are a model's misreading told as history |
| 250-253 | `signals.redirect_root` | USE + MEASURE | a deep address ending on the home page is `ok` with an advice | "none of 292 addresses of the bench, the corpus and the campaign" is a count; the conclusion (such pages are not the case) is in the same sentence |
| 253-258 | redirects on the `url:` line | USE | which redirects are named, which are the same page; meta refresh | |
| 258-264 | saved copy, browser address, `copy_of_asked` | BUILD + USE | which address finds the saved copy; whose copy a reader's or archive's text is | mostly internal: cache key rules |
| 265-273 | reader's paywall prompt, charset guess, `reason:` | USE | `charset ... (guessed)`; status words describe the text; any status but `ok` has a `reason:` | |
| 275-283 | Exit code and bad flags | USE | exit 0/1/2; unknown flag or bad value left out and named on `ignored:`; misspelled flag is the flag meant | `KI 298`. DECISIONS.md: "An unknown flag or a bad value is left out and named on `ignored:`". SKILL.md 80-81 gives only 0 and 2 |
| 285-286 | robots.txt | USE + DECISION | `robots.txt` and `X-Robots-Tag: noai` are not consulted | DECISIONS.md: "A single read a user asked for behaves like a browser" |
| 288 | PDF tables | USE + BUILD | `signals.tables`: `pages`, `left`, `more`, `heavy`, `error`; advice names `--download` | one line of about 1.9 KB; holds thresholds (8 000 vector paths, 2 000 words) and the time rule of the model; the first half is what an agent reads, the second half is internals |
| 292-310 | Flags: the table | USE + MEASURE | one row per flag | `--alternate` row (301) carries a dated A/B (2026-11-19, 72 pages, 6.8 s against 2.5) whose conclusion is stated in the same row ("not for a wall"; the thinnest go to the browser by themselves); `--setup` row holds sizes (400-445 MB, 0.85-1.0 GB), which match `scripts/ownenv.py` 29-32 |
| 312-319 | the setup report, `--setup` | USE + BUILD | no URL prints the setup report; `--setup` runs detached and shows 100 s | |
| 321-327 | one URL, one folder; cache rules | USE + BUILD | which flags re-read in the same folder; `--refresh` revalidates | |
| 329-332 | cache lifetime | USE | 15 minutes; a failure is never served; a rescued answer one minute | `CACHE_TTL = 900`, `RESCUED_TTL = 60` in `scripts/readpage.py` 132, 1742 |
| 336-353 | Privacy: the two rules | USE | internal host never goes to a reader; a URL that may carry a secret stays local unless `--force-external` | DECISIONS.md: "`--allow-external` is leave to show a page's address"; "An address that may carry a secret goes to a public reader only by `--force-external`"; "Cookies go to the browser". SKILL.md 27-29, 98-101 say it shorter |
| 355-363 | Privacy: the network guard | BUILD | SOCKS5 proxy `netguard` checks every connection; `signals.browser_blocked`, `browser_inside`; cache folder `0700` | DECISIONS.md: "Only the browser's connections are pinned" is the nearest |
| 365-369 | Google exports and site APIs | USE | which sites go through an export or an API with no flag | repeats endpoints.md 23-29 |
| 371-382 | The manifest | USE | trimmed JSON sample and pointer to `references/manifest-schema.json` | |
| 384-394 | Limits | USE + BUILD | 386-388 the download caps (USE); 388-394 every step's own bound (BUILD) | `MAX_DOWNLOAD`, `MEDIA_LIMIT`, `MAX_PAGE_BYTES` match `scripts/readpage.py` 145-148. DECISIONS.md: "One deadline of 55 s bounds a whole read". The same bounds are in references/engines.md 651-665 (not read in full) |
| 396-405 | Cookies | USE | 6 hours, 2-24 h via `READ_PAGE_COOKIE_HOURS`, `--clear-cookies`, `signals.cookies`; remote readers never get them | DECISIONS.md: "Cookies go to the browser and to yt-dlp, never to a remote reader" |
| 409-421 | Pictures: markers | USE + HISTORY | marker form, repeat as `[img #3]`, not downloaded states | 417-420: "Until 2026-11-26 the state came after the alt" is history. SKILL.md 60-62 says it shorter |
| 423-440 | Pictures: what is downloaded | BUILD + USE | pictures of printed lines are downloaded, 6 s, retry after 30 s, hard links across pages, private hosts skipped | `KI 332`. An agent needs only: the count grows as it reads, `--deny-images` |
| 442-453 | `--ocr N` | USE + MEASURE | an agent that cannot see pictures asks for their text; languages; the `ocr:` line | the "7 of 16 labels in grey, 14 as ink" test is a measurement whose conclusion (best of two passes) is stated in the same sentence |
| 457-476 | Tabs: markers | USE + MEASURE | six marker forms and what each state means; a hidden panel over 4 KB stays in `page.md` | "the largest hidden panel of the 34 pages measured was 3.4 KB" is a count. SKILL.md 60-62 has the short version |
| 478-494 | Tabs: what is marked and which tab is shown | BUILD + HISTORY | the cascade `aria-selected`, `data-state`, `collapse in`, `aria-expanded`, `aria-multiselectable`; which sections count; Groq's table of tabs | `KI 466`, `KI 452`. 17 lines of selector rules; one measurement ("1 602 saved pages, 8 regions of links") |
| 496-501 | Tabs: not marked yet | PLAN + MEASURE | radio-input tabs, button groups, short panels of a tab box; the before/after run on 109 pages | ROADMAP.md: "Tabs made of radio inputs and CSS alone, button groups outside a table's header, the short panels of a tab box an extractor drops". The run (2026-11-26, 34 and 109 pages) is a one-time check that nothing changed |
| 503-523 | Video | USE + HISTORY | the `subtitles ...` first-line forms and what each says of whose words they are; no captions; what happens on errors | `KI 467`, `327`, `358` (each a story of a model misreading). `video.md` has more |
| 525-540 | MCP (signature and behaviour) | USE + BUILD | the two tool signatures, the call under `next:`, `inline_images`, four calls at a time | repeats mcp.md 60-102 and 159-174; DECISIONS.md: "An MCP result is text blocks alone". The signatures omit `ocr` and `probe` (see 1.3) |
| 542-546 | quoting a page's words | USE + HISTORY | words from a page or site stand in double quotes | `KI 446` |
| 548-570 | For testing the skill | BUILD | `--probe`, `--probe-units`, `READ_PAGE_TEST_CUT` (table of four cuts), `READ_PAGE_TEST_STACKS_AFTER` | the section says itself "Not for reading, and not in SKILL.md". `KI 410`. 23 lines. Pointed at from `scripts/answer.py` 176, `tests/contract.py` 668, `README.md` 540 (anchor `#for-testing-the-skill`) |

### 1.1 Share by kind (answer.md, about 525 non-blank lines)

| kind | share | where |
|---|---|---|
| USE | about 70 % | everything not listed below |
| BUILD | about 25 % | 36-68 (33 lines), 79-86, 92-96, 100-104, 121-125, 229-232, 243-246, 258-264, 355-363, 388-394, 423-440 (half), 478-494 (17), 548-570 (23) |
| MEASURE / DECISION / PLAN as main kind | about 5 % together | 114-121, 233-237, 496-501 |
| HISTORY as main kind | none | but see below |

Embedded, not counted above: 37 `KNOWN-ISSUES` mentions on 36 lines (the list: 17, 35, 47, 72, 74, 77, 82, 86, 95, 106, 108, 111 twice, 123, 125, 143, 153, 179, 188, 192, 196, 202, 210, 214, 219, 228, 278, 294, 300, 427, 481, 485, 513, 515, 516, 546, 570; no `row N`, no `STRESS-FINDINGS`). Dated or measured events sit inside USE text at 115 (harness code of 2026-11-26), 155 (`--to` until 2026-11-27), 179, 233-236 (bench), 244 (91 pages), 252 (292 addresses), 301 (2026-11-19 A/B), 419 (until 2026-11-26), 474 and 490-491 (34 pages, 1 602 pages), 499-501 (2026-11-26). The densest mix of USE with HISTORY is 187-264 (78 lines), where about one sentence in five is a story or a count.

### 1.2 Said twice (answer.md)

| fact | answer.md | other place |
|---|---|---|
| the `next:` command is this skill's own read, anything else is the page's words | 69-72 | SKILL.md 86-93 (near verbatim) |
| a page line imitating the frame is blanked (short form) | 32-35 | DECISIONS.md "A page's line that imitates the frame ..." (line 51) |
| statuses and what to do | 176-185 | SKILL.md 67-76 (short table) |
| `maybe a fragment`, under 35 % | 222-228 | SKILL.md 69 |
| `chain.tried` lists services asked; `reader:` is a public copy | 196-210 | SKILL.md 54-56 |
| flags | 292-310 | SKILL.md 98-103 |
| `--setup`, `missing:` and `improve:` | 308, 312-319 | SKILL.md 78-81 |
| picture marker form and `--ocr N` | 409-421, 442-453 | SKILL.md 60-62 |
| tab states `shown`, `hidden, but extracted`, `loads on click` | 463-470 | SKILL.md 60-62 |
| how to go on after a cut, raise `--chars` | 146-156 | SKILL.md 46-53 |
| `--from "text"` | 134-144 | mcp.md 104-110 |
| `--chars` | 146-156, 295 | mcp.md 112-116 |
| `--to` is gone | 155-156 | mcp.md 115-116 |
| header rows | 8-17 | mcp.md 148-157 |
| pictures, `inline_images`, one hop for a single image | 438-440, 533-536 | mcp.md 159-174, 189-202 |
| no `structuredContent`, four calls at a time, 25 000 tokens | 534-537 | mcp.md 99-102, 185, 248-252 |
| the instructions carry SKILL.md's procedure | 537-539 | mcp.md 15-46 |
| `READ_PAGE_TEST_CUT` | 556-566 | mcp.md 144-146 (this one points here) |
| Google exports; the sites with an API; fxtwitter | 199-204, 365-369 | endpoints.md 21, 23-25, 27-29 |
| menus-first Markdown starts at the title heading | 211-214 | endpoints.md 6-8 |
| block size 7 900 / 9 980 / 495 | 114-119, 148-150 | mcp.md 183; DECISIONS.md "A block is at most 7 900 characters" |
| Cline keeps about 3 985 at each end | 117-118 | mcp.md 131, 141 say 3 985, mcp.md 216, 231 say 3 984 (a one-unit disagreement) |
| 55 s deadline, step bounds | 386-394 | mcp.md 255-257; references/engines.md |

### 1.3 Looks stale (answer.md)

Checked and found in the code: `--from`, `--chars`, `--file`, `--json`, `--ocr`, `--allow-external`, `--force-external`, `--alternate`, `--download`, `--deny-images`, `--refresh`, `--clear-cookies`, `--screenshots`, `--caps`, `--setup`, `--ocr-langs`, `--version`, `--probe`, `--probe-units` (`scripts/readpage.py` 12213-12273); `--to` is still parsed only to be refused (12213). Constants: `BUDGET_CHARS` 7 900, `BUDGET_BYTES` 9 980, `BUDGET_LINES` 495, `LINE_CHARS` 1 998, `CHARS_MIN` 7 000, `CHARS_MAX` 150 000, `OUTLINE_BYTES` 2 500, `OUTLINE_MIN` 12, `TAIL_TABLE` 60, `TAIL_ROWS` 10 (`scripts/answer.py` 30-48, 440-441); `CACHE_TTL` 900, `COOKIE_TTL` 6 h with 2-24 h (`scripts/readpage.py` 132-139), `RESCUED_TTL` 60 (1742); `MAX_DOWNLOAD`, `MEDIA_LIMIT`, `MAX_PAGE_BYTES` (145-148); `IMAGE_PHASE_SECONDS` 6, `PICTURE_RETRY_AFTER` 30, `OCR_TIMEOUT` 30, `OCR_MAX_PAGES` 3, `CONVERTER_TIMEOUT` 10, `READER_SECONDS` 12, `READERS_STEP_SECONDS` 20, `ARCHIVE_STEP_SECONDS` 20, HTTP reserve 14 s (156-185); the `signals.*` names the file uses (`document_note`, `screenshots_failed`, `loading`, `tables`, `fragment`, `paywall`, `redirect_root`, `meta_refresh`, `copy_of_asked`, `charset_guess`, `browser_blocked`, `browser_inside`, `images_outside`, `images_reused`, `images_private_skipped`, `rescued_after`, `broken_archive`, `broken_pdf`, `script_document`, `no_transcript`, `cookies`, `tabs`, `browser_refused`); `chain.tried` entries `menus:-N` and `chrome:-N` (`scripts/readpage.py` 13559, 13602); `scripts/framefold.txt` (its header says unicode 17.0.0, as answer.md 46-47 says); the Unicode 15.0 / ICU 72 confusables comment (`scripts/answer.py` 911); `READ_PAGE_COOKIE_HOURS`, `READ_PAGE_TEST_CUT`, `READ_PAGE_TEST_STACKS_AFTER`, `READ_PAGE_LANG`, `READ_PAGE_OCR_LANGS`, `READ_PAGE_SKIP` (all present in `scripts/`); `--setup` sizes 400-445 MB and 0.85-1.0 GB (`scripts/ownenv.py` 29-32); "fourteen" OCR packs (`scripts/readpage.py` 1419, 12234). No object the file names was missing.

Differences worth the lead's attention:

- 390: "browser 20 s, one browser". In code the browser step is 25 s (`BROWSER_STEP_SECONDS`, `scripts/readpage.py` 161), the load inside it 20 s (`BROWSER_TIMEOUT_MS`, 4141). `references/engines.md` 653 states both (25 s step, 20 s load). The line is true only of the load.
- 390: "a site's API 10 s": the bound is `SITE_API_SECONDS` (used at `scripts/readpage.py` 12746); I did not open its value; `references/engines.md` 655 says 10 s.
- 527-528: the `read_url(...)` and `read(...)` signatures leave out `ocr` (both tools have it: `scripts/mcp_server.py` 211, 256) and `probe`, `probe_units` (214, 218). SKILL.md 128 names `ocr`. mcp.md 62-65 has the same gap.
- 308: "asks nothing - running it is the consent" is true of the command; SKILL.md 78-80 and mcp.md 27-28 say it runs on the user's yes. See 1.5.

### 1.4 Entry points (answer.md)

- `SKILL.md` 130: "Files, statuses, markers, cookies, privacy, limits, the manifest: answer.md" (no section anchor).
- `README.md` 540: `answer.md#for-testing-the-skill`; 561: the file list.
- `SECURITY.md` 18: "the limits `references/answer.md` states" (limits section).
- `CLAUDE.md` 70: "references/answer.md, For testing the skill".
- `STATE.md` 54: a to-do for answer.md and the contract suite.
- `scripts/answer.py` 176 ("For testing the skill") and 906 ("says which": the frame-blanking rules, lines 50-68).
- `tests/contract.py` 668 ("For testing the skill"), 1775 and 1800 (the blanking rules).
- `.github/workflows/install.yml` 278: tests that `references/answer.md` exists.
- From other reference files: `references/mcp.md` 146 (`#for-testing-the-skill`).
- Nothing the engine prints names `answer.md`. An agent reaches it only through SKILL.md 130; an agent with MCP alone, which never reads SKILL.md (DECISIONS.md, "MCP and the CLI differ as little as can be"), has no pointer to it at all.

### 1.5 Anything else (answer.md)

- Every `KNOWN-ISSUES n` points at a file that does not exist; a user cannot follow any of the 37.
- 36-68 and 69-72 differ in kind but sit together: the first is a matching spec (BUILD) that the code's comments cite; the second is the one thing an agent needs (SKILL.md's rule), already in SKILL.md 86-93.
- 308: "asks nothing - running it is the consent" can be read by an agent as "no need to ask the user". SKILL.md 78-80 says the opposite. Whoever edits should keep SKILL.md's wording.
- 8-17: the `improve:` rule ("names a paid reader's key only where the server refused this read ...") states the engine's rule, not what an agent does; SKILL.md 78-81 tells the agent.
- 288 is one line of about 1.9 KB; 301 and 179 are table cells of 600 to 1 000 characters. A reader sampling by line will not see their size.
- 187-264 is one run of about 78 lines in which engine labels, signals, redirects, paywall and charset topics follow one another with no sub-headings; an agent looking for one marker cannot find it by heading.
- 525-540 gives the MCP signature of `read` as `read(dir, file?, from=1, chars?)`, the same list as mcp.md 65, both without `ocr`.
- No contradiction found between answer.md and SKILL.md or DECISIONS.md on statuses, flags, the 7 900 block, the 55 s deadline, or the hidden-tab rule (472-474).

---

## 2. references/mcp.md

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1-8 | MCP frontend: why | BUILD + DECISION | two tools; no second implementation; each `read_url` runs `readpage.py` in a child process; limits live in `answer.py` and `readpage.py` | DECISIONS.md: "MCP and the CLI differ as little as can be" |
| 10-13 | Run | USE + BUILD | the command, protocol `2025-06-18`, stdlib only; which tests validate it | tests `tests/mcp_smoke.py`, `contract.py`, `mcp_sdk_client.py` exist |
| 15-23 | What a model is told: the 4 096 limit | DECISION + MEASURE | Claude Code (2.1.332) keeps 4 096 characters of instructions, measured 2026-11-30 with a codeword; so the instructions stay under 4 096 bytes, held by `tests/contract.py` | DECISIONS.md: "within the 4 096 characters Claude Code keeps. A test holds them under 4 096 bytes". The conclusion is stated in the same stretch |
| 25-33 | what the instructions carry | BUILD | the list of topics the server's instructions hold; `tests/contract.py` checks that SKILL.md and the instructions share phrases | `KI 447`, `441`, `444` |
| 34-36 | what the descriptions carry | BUILD | whose the words are, short, for clients that drop the instructions | `KI 441` |
| 37-40 | the answer's rows in tools' terms | USE | `refresh=true` for `--refresh`, `ocr=3` for `--ocr 3`; "When nothing works" points at the instructions | |
| 40-46 | the rewording rules | BUILD + HISTORY | which rows are reworded and which words are never touched (`files--refresh.lan`) | `KI 445`; "the merge-5 review's M1" |
| 48-51 | flags with no argument | USE | `--dir`, `--json`, `--setup`, `--ocr-langs`, `--caps`, `--version` have no argument and why | |
| 53-58 | Scope of `read` | USE + DECISION | `read` opens only a folder the skill wrote | DECISIONS.md: "The MCP `read` tool opens only the skill's own page folders" |
| 60-66 | Tools: signatures | USE | `read_url(...)`, `read(dir, file?, from=1, chars?)` | omits `ocr` from both (the code has it: `scripts/mcp_server.py` 211, 256) though 73-74 uses it; answer.md 527-528 has the same gap |
| 68-74 | arguments are the flags without dashes | USE + HISTORY | unknown argument left out and named on `ignored:`; `ocr=N` | the "old `offset`, `limit`, `allow_images`" are history |
| 76-102 | `read_url` answers like the CLI | USE + DECISION | sample answer with `read(...)` under `next:`; `read` without `file`; no `structuredContent` | DECISIONS.md: "An MCP result is text blocks alone". Sample at 80-90 repeats answer.md 19-30 |
| 104-110 | `from` takes a text | USE + HISTORY | same as the CLI | `KI 302`; repeats answer.md 134-144 |
| 112-116 | `chars` | USE + HISTORY | same as the CLI; `to` is gone | repeats answer.md 146-156 |
| 118-124 | `read` by file type | USE | text, image, audio/video results | `READ_PAGE_MCP_MEDIA` exists (`scripts/mcp_server.py`); `KI 296` |
| 126-133 | A probe, for testing a client | BUILD | `read_url(url="probe", probe=N)` | self-labelled "not for reading; SKILL.md does not name it" |
| 135-142 | `probe_units` | BUILD | the unit-telling probe, how to read its labels | |
| 144-146 | `READ_PAGE_TEST_CUT` | BUILD | a one-sentence pointer to answer.md 548-566 | |
| 148-157 | The header | USE + HISTORY | what the first line and the rows hold | `KI 255`, `261`; a parenthetical about the cache hit is history; repeats answer.md 8-17 |
| 159-174 | Images | USE | markers, `deny_images`, `inline_images`, single image one hop, private hosts | "SKILL.md, Pictures" (162) points at a section SKILL.md does not have (the markers are in its "Reading the answer", 60-62) |
| 176-187 | Limits: table | BUILD + MEASURE | which client enforces which limit (Cline, Codex, Roo, xAI, Bedrock, Claude Code, Qwen, Gemini) | the Claude Code 25 000-token row says "measured"; values match `scripts/mcp_server.py` 67-69 (`IMG_SIDE` 1568, `IMG_BYTES` 3.75 MB, `ANSWER_TOKENS` 25 000) |
| 189-195 | Limits: which pictures go in | USE + HISTORY | not decorations, not logos; Pillow and PyMuPDF needed; the setup report names both | `KI 310` (an SVG story) |
| 196-202 | Limits: the budget re-render | BUILD | text is rendered again inside what the pictures and JSON leave | |
| 204-229 | How a client counts a result | MEASURE | a reading of other programs' code on 2026-11-27: Cline's SDK, Cline's legacy bundle, Codex, with file and line numbers and commit ids | the conclusions are stated as plain facts: 222-224 ("with Cline leave `inline_images` and `screenshots` off, read a picture's words with `ocr`", a USE sentence found nowhere else), 220-221 ("which is why a result carries none"), and the Limits table (183). Of 26 lines about 3 are USE; the rest cites paths in other projects that will go stale |
| 231-233 | probe in Cline's runtime | MEASURE | what the probe shows in that runtime | |
| 235-239 | Degradation | DECISION | only `image` blocks are rendered; everything else goes as text with a path | not in DECISIONS.md |
| 241-247 | Protocol notes: version, batch | BUILD + HISTORY | answers with its own version; a batch gets `-32600` | "0.4.0 fixed a client hang" is history; `PROTOCOL` and `-32600` exist (`scripts/mcp_server.py` 36, 1188-1194) |
| 248-252 | Protocol notes: calls at once | BUILD + DECISION | four at a time; threads were not an option | not in DECISIONS.md (the `redirect_stdout` reason); `CALLS = 4` (277) |
| 253-258 | Protocol notes: cancel and deadline | BUILD + USE | cancelled call killed; 55 s deadline, `HARD_SECONDS` 58 | `HARD_SECONDS = 58` exists (278) |
| 259-262 | Protocol notes: a file on this machine | USE + DECISION | `read_url` takes a path only inside the skill's folders | DECISIONS.md: "The MCP `read` tool opens only the skill's own page folders" (covers `read`, not `read_url`) |
| 263-265 | Protocol notes: address that starts with `-` | BUILD + HISTORY | refused; child gets addresses after `--` | `KI 291` (a `url="--setup"` that once ran the installer) |
| 266-269 | Protocol notes: a warm process | BUILD | `readpage.py --serve-once` | the flag exists (`scripts/readpage.py` 14502) |
| 271-278 | Client config | USE | JSON config for a client | |
| 280-286 | Client config: UTF-8 | BUILD + HISTORY | the server reconfigures its streams; BOM dropped | "the first message was a parse error" is history |
| 288-292 | Why not a third tool | DECISION + PLAN | no `search`, `screenshot`, `click`; `show`/`explain` are backlog | DECISION: not in DECISIONS.md. PLAN: `show`/`explain` not in ROADMAP.md |

### 2.1 Share by kind (mcp.md, about 265 non-blank lines)

| kind | share |
|---|---|
| USE | about 45 % (37-40, 48-124 apart from 53-58 half, 148-174, 189-195, 259-262, 271-278) |
| BUILD | about 32 % (1-8, 25-36, 40-46, 126-146, 196-202, 241-258, 263-269, 280-286) |
| MEASURE | about 15 % (204-233 is 29 lines; 176-187 is 12) |
| DECISION / PLAN | about 7 % (15-23, 235-239, 288-292, parts of 53-58, 248-252) |
| HISTORY as main kind | none; 9 `KNOWN-ISSUES` mentions (30, 33, 36, 46, 110, 122, 152, 194, 265); dated events at 20, 115, 206 |

### 2.2 Said twice (mcp.md)

| fact | mcp.md | other place |
|---|---|---|
| instructions limit 4 096 bytes, a test holds it | 15-23 | DECISIONS.md "A test holds them under 4 096 bytes" |
| `read` opens only the skill's own folders | 53-58, 259-262 | DECISIONS.md; mcp.md says it twice itself |
| `from` as a quote, digits alone are a line | 104-110 | answer.md 134-144 |
| `chars`, `to` gone | 112-116 | answer.md 146-156, 295 |
| header rows | 148-157 | answer.md 8-17 |
| markers, `deny_images`, `inline_images`, private hosts | 159-174 | answer.md 409-440, 533-536 |
| budget 7 900 / 9 980 / 495, JSON counted | 183, 196-202 | answer.md 114-125, 534-536 |
| no `structuredContent` | 99-102, 220-221 | answer.md 536; DECISIONS.md "An MCP result is text blocks alone" |
| 55 s deadline | 255-257 | answer.md 387-388; DECISIONS.md |
| `READ_PAGE_TEST_CUT`, `--probe` | 126-146 | answer.md 548-566 |
| the procedure is carried by the instructions | 25-33 | SKILL.md 128; answer.md 537-539 |
| inside one file, the 3 984 / 3 985 count | 131, 141 (3 985) | 216, 231 (3 984) |

### 2.3 Looks stale (mcp.md)

Checked and present: `scripts/mcp_server.py` (`PROTOCOL = "2025-06-18"` at 36; `CALLS = 4` at 277; `HARD_SECONDS = 58` at 278; `IMG_SIDE` 1568, `IMG_BYTES` 3.75 MB, `ANSWER_TOKENS` 25 000, `PATH_LINE_TOKENS` 150 at 67-70; `-32600` at 1191-1194; `READ_PAGE_MCP_MEDIA`; `READ_PAGE_TEST_CUT`; `probe` and `probe_units` schema at 214-218), `scripts/answer.py`, `tests/mcp_smoke.py`, `tests/contract.py`, `tests/mcp_sdk_client.py`, `readpage.py --serve-once` (14502), `--probe`, `--probe-units`, `references/engines.md`. Nothing named is missing.

Did not hold or is loose:

- 62-65 and 73-74: the two signatures omit `ocr`, while 73-74 uses `ocr=N` and `ocr=true`; the code has `ocr` on both tools (`scripts/mcp_server.py` 211, 256). SKILL.md 128 lists it.
- 162: "SKILL.md, Pictures": SKILL.md has no section of that name.
- 216 and 231 "3 984" against 131, 141 and answer.md 117 "3 985": a one-unit difference between statements of the same fact.
- Not checked (outside the repository): "Claude Code (2.1.332)" at 19, and the commit ids, paths and line numbers of other projects at 206-229.

### 2.4 Entry points (mcp.md)

- `SKILL.md` 129: "MCP: ... - mcp.md" (no section).
- `README.md` 152 (`mcp.md#what-a-model-is-told`), 524 (the probe), 564 (file list).
- `references/answer.md` 540 and 553 (the MCP section; "Details").
- No script, test or CI file names `mcp.md`.
- An agent with MCP alone never reads SKILL.md, so it has no pointer to `mcp.md`; the server's instructions do not name it (no `references/` string in `scripts/mcp_server.py`).

### 2.5 Anything else (mcp.md)

- The file is written for a developer of the server (how clients count results, protocol notes, why not a tool) more than for a user of it: the user's part is lines 37-74, 76-124, 148-174, 189-195, 271-278, about 120 lines of 292.
- 204-229 is a code survey whose value is its three conclusions; the citations of line numbers in cline/cline and openai/codex (with commit ids) cannot be kept true by this repository.
- 176-187's limits table says "the worst adequate case among clients with a 1M context", a selection rule that appears only here.
- 126-142 (probe) and 144-146 (`READ_PAGE_TEST_CUT`) are testing text in a reference file whose purpose is use; answer.md 548-570 does the same.

---

## 3. references/endpoints.md

| lines | heading | kind | gist | note |
|---|---|---|---|---|
| 1-5 | Machine-readable versions of a page | USE + MEASURE | send `Accept: text/markdown` first; the script does so on every request; Cloudflare 7 KB instead of 330 KB, GitHub docs 24 KB instead of 154 KB | the conclusion (many docs sites answer with clean markdown) is stated as a plain fact in line 3; the two sizes are the whole measurement |
| 5-8 | menus-first Markdown | BUILD + HISTORY | when a site's Markdown is its whole page converted, the text starts at the heading that says the title; `chain.tried` `menus:-N` | `KI 422`; cms.law (399 lines) is the example; repeats answer.md 211-214 |
| 10-25 | the table of endpoints | USE | 15 rows of `Kind / URL` for docs pages, GitHub, npm, PyPI, Wikipedia, Stack Exchange, HN, arXiv, X, PubMed, Google Docs, Sheets, Slides | npm row carries "7-15 MB for react or typescript" (MEASURE, one phrase); PubMed row ends with a long list of what the record holds |
| 27-30 | which five the script itself uses | BUILD + USE | Stack Exchange, npm, HN, PubMed with no flag; X through fxtwitter with `--allow-external` | `scripts/siteapi.py` has exactly these five (`SE_API`, `NPM_API`, `HN_API`, `FX_API`, `PM_API`); repeats answer.md 199-204 and 365-369 |
| 32-35 | privacy of the exports; `/edit` rewrite | USE | a redirect to `accounts.google.com` or a `Sign in` title means the document is private; `/edit` URLs are rewritten | `google_export()` exists at `scripts/readpage.py` 10946 and handles `docs.google.com` and `drive.google.com` |

### 3.1 Share by kind (endpoints.md, 30 non-blank lines)

USE about 75 % (3-4, 10-25, 32-35); BUILD about 20 % (5-8, 27-30); MEASURE about 5 % (4-5, one phrase at 15). HISTORY as a main kind none; one `KNOWN-ISSUES 422` (8).

### 3.2 Said twice (endpoints.md)

| fact | endpoints.md | other place |
|---|---|---|
| menus-first Markdown starts at the title heading, `menus:-N`, `KI 422` | 5-8 | answer.md 211-214 |
| the five site APIs, X through fxtwitter with `--allow-external` | 27-30, 21 | answer.md 199-204, 365-369 |
| Google Docs, Sheets and Slides read through export | 23-25, 34-35 | answer.md 365-366 |
| `Accept: text/markdown` first | 3-5 | answer.md 211-212 |

### 3.3 Looks stale (endpoints.md)

Nothing found. Checked: `scripts/siteapi.py` has the five APIs and the URLs in the table (`api.stackexchange.com/2.3`, `registry.npmjs.org`, `hacker-news.firebaseio.com/v0`, `api.fxtwitter.com`, `eutils.ncbi.nlm.nih.gov/entrez/eutils`); `x_post` asks `/status/ID` (`scripts/siteapi.py` 231-233) as line 21 says; `google_export()` (`scripts/readpage.py` 10946-10955) turns document, spreadsheets and presentation into docx, xlsx, pptx as lines 23-25 say; `ACCEPT` starts with `text/markdown` (`scripts/readpage.py` 187). Not checked: the outside URLs themselves (Wikipedia `action=raw`, arXiv, PyPI) and the byte counts in lines 4-5 and 15.

### 3.4 Entry points (endpoints.md)

- `SKILL.md` 132: "a page's machine-readable versions: endpoints.md" (no section).
- `README.md` 563: the file list.
- No script or test names it. The engine's own answers do not send anyone here.

### 3.5 Anything else (endpoints.md)

- 33: "that is a different skill's job, not this one's" can be read by an agent as "another skill exists and I should call it". SKILL.md 105-116 ("When nothing works") says to ask the user and use their own browser or paste; the two do not say the same thing.
- The first paragraph (3-8) says the script already sends `Accept: text/markdown` on every request, so for an agent the table (10-25) serves the case of its own `curl` without Python (SKILL.md 118-124 "Without Python") and the case of wanting data rather than the page; the file never says so, and SKILL.md's "Without Python" section does not name the file.
- 6-8 is a note about an engine's output (`chain.tried`), in a file about endpoints; it is answer.md 211-214 in a shorter form.

---

## 4. Cross-file points for the lead

1. `KNOWN-ISSUES` is gone: 37 mentions in answer.md, 9 in mcp.md, 1 in endpoints.md, 47 in all. I did not test, mention by mention, whether the rule beside each stands without it; most read as a tag after a complete sentence, but 179 (DPG Media's consent case) and 479-481 (`KI 466`) name a site or a case that only the missing file explains.
2. The frame-blanking paragraph (answer.md 36-68) is BUILD but is cited as the spec from `scripts/answer.py` 906 and `tests/contract.py` 1775 and 1800; the same goes for "For testing the skill" (answer.md 548-570), cited from `scripts/answer.py` 176, `tests/contract.py` 668, `README.md` 540, `CLAUDE.md` 70. Moving either needs those pointers changed.
3. SKILL.md 129-132 is the only door to all three files; the engine never names them, and an MCP-only agent has no door.
4. SKILL.md 78-81 says `--setup` is "~0.5 GB download"; the code says 400-445 MB download and 0.85-1.0 GB on disk (`scripts/ownenv.py` 29-32; answer.md 308 matches the code). Not a file of this inventory, noted for the cross-check.
5. Duplicates between the three files (and SKILL.md) are mostly shorter versions of one fact; the longest repeats are the `from "text"` and `chars` paragraphs (answer.md 134-156, mcp.md 104-116), the pictures (answer.md 409-440, mcp.md 159-174, 189-202) and the MCP summary (answer.md 525-540, mcp.md 60-102).
