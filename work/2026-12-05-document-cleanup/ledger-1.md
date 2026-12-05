# Ledger, part 1: `references/engines.md`

Where each stretch of the old `references/engines.md` (as `git show 8720f15:references/engines.md` has it, 950 lines,
101 056 bytes) went, by the rows of the inventory `references-engines.md`. Status: done.

Files of this part: `references/engines.md` (rewritten, 15.7 KB), `docs/fetching.md`, `docs/extraction.md`,
`docs/languages.md`, `docs/deadline.md`, `docs/setup.md` (all new).

Kinds of entry: kept (a file of `references/`, its heading), moved (a `docs/` file, its heading), proposed (a line in
`proposed-lines-1.md`), cut (with why), Part 2 / Part 3 (taken by that part, as the brief gives it). Every
`KNOWN-ISSUES N` and `row N` of the old file is cut; the rows below do not repeat it.

## Title and the engines table (1-73)

| old lines | what | where it went |
|---|---|---|
| 1-3 | title; "measured on 2026-10-29/31", warm, one page, one Windows machine | kept: engines.md, The engines ("Times are warm, for one page on one Windows machine"); the date cut (history, and wrong for the file) |
| 5-9 | curl_cffi, curl, urllib rows; the encoding chain in the curl_cffi cell | kept: engines.md, The engines; the encoding chain moved: languages.md, The bytes of a page; what reads right kept: engines.md, Languages and encodings; "every internal host" and `--compressed` moved: fetching.md, The HTTP tiers |
| 10 | defuddle row | kept (does, +0.9 s, fails at): engines.md, The engines; the clutter list, hidden classes, SVG, `<font>` rewrite, one pass moved: extraction.md, The extractors |
| 11 | trafilatura row | kept: engines.md; "keeps 7-25 % of docs pages" stays there alone; the cell `<div>` moved: extraction.md, The extractors. Added (lead's request, checked at `engines.trafilatura_text`, `include_links=False`): its text has no links, `page.md` has them; in engines.md and extraction.md. Mended: "+0.2 s in-process" is "+0.2 s", for `xchild.py` runs it in a process of its own (`readpage.py` 3316) |
| 12-19 | html2text, browser, yt-dlp, Firecrawl, Jina, Exa, Tavily, defuddle.md rows | kept: engines.md, The engines (short cells). Jina's envelope and `x-no-cache`, defuddle.md's front matter moved: fetching.md, Readers. Firecrawl's "never for an internal host, a secret only with `--force-external`" kept as one sentence under the table (answer.md, Privacy has it whole). html2text "never wrapped" moved: extraction.md, The extractors. Mended: Exa "the only reader that opened Quora" is "opened Quora, as Jina did, where Firecrawl met a wall" (the readers' measurement recounted; lead's check); Tavily's "nothing unique" said as "opened nothing Firecrawl did not", as that measurement has it |
| 20 | site APIs row | kept short: engines.md, The engines; the PubMed address forms and each API's detail moved: fetching.md, Site adapters |
| 21 | Wayback row | kept: engines.md; `id_` moved: fetching.md, The archive |
| 23-33 | the readers' chain | kept: engines.md, The public readers (the rules a user meets); the 14-page figures and the reasons moved: fetching.md, Readers. Mended: the order is `READERS` (Firecrawl, Jina, Exa, Tavily, defuddle.md: Exa third so its credits go to search), not "the order measured". Proposed: DECISIONS line 8 |
| 35-38 | site adapters only where the ordinary path fails | moved: fetching.md, Site adapters, with PubMed's reason added; "`--alternate` and `--screenshots` skip them" kept: engines.md. No DECISIONS line: "General, not for one site" covers it |
| 40-44 | redirects by hand | moved: fetching.md, Redirects |
| 46-53, 55-57 | netguard | moved: fetching.md, The browser's guard |
| 53-55 | why netguard: request routing missed redirects, found 2026-11-06 | moved without the date: fetching.md, The browser's guard (second paragraph); the story cut |
| 59-66 | netguard steps aside; `chain.skipped`, `signals.browser_inside` | moved: fetching.md, The browser's guard; the user's part kept: engines.md, The browser ("The local network"), pointing to answer.md, Privacy, which has it |
| 68-73 | the test block list, one count, an open question | moved: fetching.md, The browser's guard ("A block list, for a measurement"); the count (366 of 6 517 requests) cut: the A/B the lead put in `DECISIONS.md` ("The browser has no list of ad or tracker hosts...") replaces it, and the paragraph now points there instead of to an open question |

## TLS fingerprints (75-111)

| old lines | what | where it went |
|---|---|---|
| 75-90 | the 14-site table | moved: fetching.md, TLS fingerprints; the date cut |
| 92-97 | the rotation | moved: fetching.md, TLS fingerprints. Mended to the code: two attempts (`HTTP_ATTEMPTS`), a third after two plain 403s, the fourth entry a stand-in where the build lacks one; not "at most 4 attempts" |
| 97-103 | curl_cffi older than 0.15 | moved: fetching.md, TLS fingerprints ("An old curl_cffi", with `dist_version`, `CFFI_UNKNOWN`); the user's part kept: engines.md, The engines (one sentence) |
| 105-110 | two rules: no invented fingerprint, no bot User-Agent beside a handshake | moved: fetching.md, TLS fingerprints; proposed: DECISIONS line 1 |

## Browsers we try (113-194)

| old lines | what | where it went |
|---|---|---|
| 113-125 | where browsers are looked for; the table | moved: fetching.md, Which browser. Mended by `browsers()`: `READ_PAGE_CHROME` goes first; Windows' `Chrome SxS` folder is the canary; macOS has Chrome's beta and canary; WebKit's place. "Firefox and Safari not used" kept: engines.md, The browser |
| 127-131 | one browser, one 20 s budget | moved: fetching.md, Which browser. Mended: "Chrome, else Edge" is "the first of its order", which for a text-only render is the headless shell (lines 113-127 and 151-153 now say the order once) |
| 133-139 | the four stop rules | moved: fetching.md, When a page is done |
| 141-149 | 67 sites; the old rule's figures | moved: fetching.md, When a page is done; the old rule's figures cut (history). Added from the old plan: the 0.5 s rule's loss on 8 of 67 |
| 151-155 | text-only render takes the headless shell first | moved: fetching.md, Which browser; the user's part kept: engines.md, The browser |
| 155-158 | `page.md` is the visible DOM | moved: fetching.md, Which browser; "innerText was the page.md before" cut (history) |
| 158-162 | the browser starts early only when surely needed | moved: fetching.md, When the browser runs, pointing to DECISIONS "Nothing is kept warm between reads" (the lead's line holds the 5.5 -> 11.9 s figure) |
| 162-168 | no browser for 404/410/5xx; AWS WAF's empty challenge | moved: fetching.md, When the browser runs; "not for a 404..." kept: engines.md, The browser |
| 168-184 | which HTTP texts go to the browser; `shipped_state`; no wider rule; which text wins | moved: fetching.md, When the browser runs; proposed: DECISIONS lines 3 and 4; "`--alternate` is for the thinner text" cut (SKILL.md and answer.md, Flags say it) |
| 184 | `--dump-dom` | moved: fetching.md, Which browser; its 15 s in deadline.md, The bounds |
| 186-191 | headless, fresh context, no profile; snap | kept: engines.md, The browser; the snap detail moved: fetching.md, Headless. Mended: the cookie jar lives 6 hours (`COOKIE_TTL`; `READ_PAGE_COOKIE_HOURS` 2-24), not 7; engines.md points to answer.md, Cookies, which says it |
| 193-194 | `missing: browser` | kept: engines.md, The browser |

## Rescue tiers at once (196-209)

| old lines | what | where it went |
|---|---|---|
| 196-205 | which tools start together | moved: fetching.md, Rescue tiers at once. Mended: the AWS WAF challenge said as the exception to "a wall's status or header"; "when allowed" defined |
| 207-209 | the same answer, sooner | moved: fetching.md; "took up to 20 s each in a row" cut (history) |

## Screenshots (211-240)

| old lines | what | where it went |
|---|---|---|
| 213-216 | what `N` counts, 1280x1568, Pillow | kept: engines.md, Screenshots |
| 218-219 | screen by screen; the old full-page clip | moved: fetching.md, Screenshots; proposed: DECISIONS line 7 |
| 221-224 | per screen: 0.6 s, 150 ms | moved: fetching.md, Screenshots |
| 225-228 | bars | moved: fetching.md, Screenshots; one sentence kept: engines.md ("Its header bar shows on the first screen alone") |
| 229-230 | PNG, JPEG over 3.75 MB | moved: fetching.md, Screenshots |
| 231-236 | last screen; `signals.screens`, `screens_needed`, `screenshots_failed` | kept: engines.md, Screenshots; "took no picture in silence before" cut (history); a failing step ending the loop also in fetching.md |
| 237-238 | PDFs; office files have no pages | kept: engines.md, Screenshots |
| 239-240 | cost; MDN 6.9 s, Wikipedia 13.2 s | kept: engines.md, Screenshots; "Moscow's three tiles took 124 s" cut (history) |

## Rules that came out of the measurements (242-361)

| old lines | what | where it went |
|---|---|---|
| 244-246 | the browser is not asked to be "better than curl" | moved: fetching.md, The browser (two rules); proposed: DECISIONS line 2 |
| 247-248 | never trust one extractor; 0.35 | moved: extraction.md, Never one extractor's word alone; the user's side is SKILL.md 69 and answer.md, A fragment |
| 249-253 | one fresh context a page; a 404 is data; errors cost credits, each reader once | moved: fetching.md (Headless; The browser; Readers); "each reader once" kept: engines.md, The public readers; proposed: DECISIONS lines 5 and 8 |
| 254-263 | the block rule | moved: extraction.md, The block rule; `outside the text: N KB` is answer.md's (Part 2) |
| 258-261, 263-275 | the block rule's numbers; mdtable; paywall; price cards | moved: extraction.md, The block rule; price cards point to ROADMAP "Price cards an extractor drops whole" |
| 276-290 | code lines, fences | moved: extraction.md, Code is the page's `<pre>` |
| 291-299 | site chrome before the text | moved: extraction.md, The site's chrome |
| 299-308 | a notice is no chrome; measured and not taken; the `strip_tags` story | moved: extraction.md, The site's chrome (the notice is DECISIONS "A site's own notice stays"); "not taken" proposed: DECISIONS line 6; the story of the 56 s title cut (history; `tabs.strip_tags` named as it is today) |
| 309-319 | `<noscript>` notes | moved: extraction.md, A `<noscript>` note |
| 320-325 | an entity is the character | moved: extraction.md |
| 326-330 | a heading's words are its line | moved: extraction.md |
| 331-345 | headline on top | moved: extraction.md, The page's headline on top; "row 372" rewritten as what it is |
| 346-356 | Lake documents | moved: extraction.md, An article a script holds |
| 357-358 | internal hosts: no third party, no impersonation | moved: fetching.md, The HTTP tiers; DECISIONS ("`--allow-external` is leave...") and answer.md, Privacy hold the user's side |
| 359-361 | pin more than one fingerprint; npm 403 of 2026-10-30 | moved: fetching.md, TLS fingerprints (two rules); the date cut; said once with 92-97 |

## Language and encoding (363-475)

| old lines | what | where it went |
|---|---|---|
| 365-367 | intro; stdlib only; `tests/cjk.py` | moved: languages.md, intro |
| 369-388 | the bytes of a page; 42 cases | moved: languages.md, The bytes of a page (now numbered); the old figures in brackets (21 before, 0.4.6, 13, 6, 9) cut (history); "still wrong" kept: engines.md, Languages and encodings |
| 389-394 | a guess says so | kept: engines.md, Languages and encodings (answer.md has the first line's meaning in short) |
| 395-409 | addresses: IRI to URI, host, Location bytes | moved: languages.md, Addresses; the user's part (the address given is kept; a refused host) kept: engines.md |
| 410-422 | what is sent in the user's name | kept short: engines.md, Languages and encodings; the per-OS lookup and the Accept-Language forms moved: languages.md, What is sent in the user's name |
| 423-432 | which subtitle track | Part 3 (video.md, Which subtitle track is read; docs/video.md); engines.md and languages.md point there |
| 433-436 | OCR packs for everyone | Part 3 (documents.md, The language packs; docs/ocr.md); engines.md points there |
| 436-452 | `_ocr_plan` | Part 3 (docs/ocr.md) |
| 450-454 | missing packs; tesserocr by path | Part 3 |
| 455-464 | programs with narrow arguments | moved: languages.md, Programs with narrow arguments |
| 465-472 | a POSIX locale that is not UTF-8 | moved: languages.md; the user's part (manifest escaping, the answer's letters, a name given back) kept: engines.md |
| 473-475 | MCP stdin | moved: languages.md; one line kept: engines.md; "it was the locale's code page" kept there as the reason |

## OCR languages, measured (477-622)

| old lines | what | where it went |
|---|---|---|
| 477-622 | all of it, Time (KI 73) included | Part 3 (docs/ocr.md, Measured and the sections before it). The anchor `#ocr-languages-measured` is gone; no file links it now (documents.md no longer does) |

## Every timeout, retry and fallback (624-681)

| old lines | what | where it went |
|---|---|---|
| 624-634 | `budget.record`; `READ_PAGE_DEBUG` and the log's kinds | moved: deadline.md, What a read records; README 507 keeps the user's side |
| 636-642 | a read ends by 55 s; the tail; `--download` | Part 2 (answer.md, Limits) for the user; moved: deadline.md, One deadline, a fuse per step |
| 644-651 | HTTP, fingerprints, curl, certificate, redirects | moved: deadline.md, The bounds and Each step. Mended: the fingerprints' row says two attempts and a third, as the code and 92-97 now do |
| 651-652 | extraction; a page over 3 MB | moved: deadline.md (bounds, Extraction); the 3 MB rule and its 155 s moved: extraction.md, The extractors |
| 653-654 | browser 25 s; `--dump-dom` | moved: deadline.md; "used to double the step" cut (history); 20 s said once, in fetching.md |
| 655-658 | site API, readers, Wayback, pictures; 16/16; 6 s not 4 | moved: deadline.md (Each step); 16/16 in fetching.md, Site adapters. No DECISIONS line for 6 s: a tuned value (DECISIONS' own preamble) |
| 659-661 | converters; the skill's readers; picture order; 62-91 s before | moved: deadline.md, Each step, short, pointing to docs/documents.md (Part 3) for the process and the order's scan; "62-91 s before" cut (history) |
| 662 | a PDF's tables | moved: deadline.md, Each step, the bound alone; the process, pace, memory and stop rules are Part 3's docs/documents.md, A PDF's tables, which holds them whole (thread cap 8 included) |
| 663 | `--alternate` on a PDF | Part 3 (docs/documents.md, `--alternate` on a PDF); deadline.md points there |
| 664-665 | OCR; yt-dlp | moved: deadline.md, Each step |
| 667-675 | "105 s" before; `too_large`/`error` of a cut PDF; what arrives is kept | moved: deadline.md, What a bound keeps; "105 s" cut (history). Kept consistent with the code (`zip_whole`, `cut_transfer`): a PDF cut in transit is not read, an archive cut in transit is read from its whole members (Part 3 owns the subject) |
| 677-681 | start-up is cheaper | moved: setup.md, A read's start ("Start-up is cheap otherwise"); "cheaper" as history cut |

## Optional dependencies, and `--setup` (683-950)

| old lines | what | where it went |
|---|---|---|
| 685-699 | optional dependencies table | kept: engines.md, Optional dependencies; "pandoc left on 2026-11-21" cut (history); "EPUB, RTF and ODT" widened to ODS and ODP, which `docreaders.py` reads; "in-process extraction" mended to "extraction in Python" |
| 701-717 | the folder; marks; 120 characters; not AppData | kept short: engines.md, `--setup`; the reasons (WinError 206, the 116 + 14 sum, 372 us against 49) moved: setup.md, The folder |
| 717-762 | what `--setup` installs; hashes; tessdata A/B | moved: setup.md, What it installs, in order; What is fetched, and how it is checked; Why tessdata_fast. The pins are named by their constants (`UV_VERSION`, `NPM_VERSION`, ...), and counts that move with each pin (54 packages, 1 092 files, 26 npm packages, eight wheels, Node 24.21.0 then) are left to the lock files and `docs/pins.md`. The user's part (what, hashes but two) kept: engines.md. Proposed: DECISIONS line 10 (tessdata_fast) |
| 763-777 | platform floors | kept: engines.md, Platform floors (as a table); how a failure is told and the fix's commands moved: setup.md, Platform floors; the date and pypandoc's history cut; `install.yml`'s list is docs/ci.md's |
| 779-786 | OCR under a folder outside ASCII | moved: languages.md, Programs with narrow arguments (tesserocr's data folder) and A POSIX locale |
| 788-807 | detached work, state file, follower, job, ytdlp.lock | moved: setup.md, The run; the stories of the append handle and the follower that ended 0 cut (history) |
| 808-813 | first line's sizes | kept: engines.md, `--setup` (about 410/445/400 MB, 0.9/1.0/0.85 GB); the runners' figures and the packs' sizes moved: setup.md, Measured (dates cut) |
| 813-819 | steps side by side, measured, not kept | moved: setup.md, One download at a time; proposed: DECISIONS line 9 |
| 820-845 | venv per pin set; the hop; handshake; `setup.started` | moved: setup.md, The environment and A read's start; the user's part (`READ_PAGE_SKIP=env`, `environment:` line) kept: engines.md |
| 846-857 | what is fetched is checked; certificates | moved: setup.md, one table with 717-745 (said once) and Certificates; the proxy sentence kept: engines.md, Mirrors |
| 858-872 | folders and uv cache | moved: setup.md, The environment: built, kept, cleaned; the prune rule mended to the code (also where more than `STALE_CACHE_BYTES` is in no environment) |
| 874-883 | redaction | moved: setup.md, Where the installers fetch from |
| 883-891 | no plain http; `READ_PAGE_ALLOW_HTTP` | moved: setup.md; the user's part kept: engines.md, Mirrors |
| 891-904 | `UV_NO_CONFIG`; pip's config | moved: setup.md; the user's part kept: engines.md, Mirrors |
| 905-909 | mirror variables | kept: engines.md, Mirrors (a table) |
| 910-913 | `UV_NO_VERIFY_HASHES`, symlink, `NODE_TLS_REJECT_UNAUTHORIZED` | moved: setup.md, Where the installers fetch from |
| 915-945 | the home's rights | moved: setup.md, The home's rights; a short user's part kept: engines.md, `--setup`; "not looked at yet" points to ROADMAP's two lines (Needs a machine...) |
| 947-950 | `caps()` cache | moved: setup.md, A read's start |

## Additions

- trafilatura's text has no links, `page.md` has them (the coordinator, from the register of test findings; checked at
  `engines.trafilatura_text`): engines.md, The engines; extraction.md, The extractors.
- Exa and Quora mended (see 12-19).
- docs/deadline.md cut back where Part 3's docs/documents.md already holds the same facts whole: the PDF tables' stop
  rules, `--alternate` on a PDF, the readers' process, the picture order's scan, the cut archive.
- docs/languages.md's subtitle tracks cut to a pointer to docs/video.md (Part 3), which holds them.
- trafilatura's pictures (Part 3's note, from the old documents.md 103-108): checked with trafilatura 2.2.0 on a
  sample, the flag `include_images=True` does put the pictures in its text, so the old passage did not hold;
  extraction.md, The extractors, says what the code does.

## From the old plan

The items the lead gave this part from the old private plan, by their subject (the plan and its readers' lists are
private, so they are not named here by place):

Placed:

- The browser not started beside readability and trafilatura when defuddle is weak (they rescue 70 %): fetching.md,
  When the browser runs.
- netguard on 127.0.0.1 with a free port (bind 0), not another 127.x address: fetching.md, The browser's guard.
- The browser's text against the HTTP text of 39 pages that read well (72 % the same, five bot checks): fetching.md,
  When the browser runs ("Which text wins").
- What a warm process would save (the table of seven costs): fetching.md, Nothing kept warm between reads; the
  conclusion is the lead's DECISIONS line, which the section points to.
- The defuddle worker's warm-up kept, and a V8 snapshot impossible: extraction.md, The extractors.
- trafilatura's `fast` mode off, with both of its measurements: extraction.md, The extractors.
- No cleaning of the page before defuddle: extraction.md, The extractors.
- html2text 3.9 % of extraction, the Rust `html-to-markdown` not taken, turndown 2-5 %: extraction.md.
- How a bound is sized (a weak laptop's p99 at 4x the i7-12700K, the p90 set turned down, fuses about as often for
  every step, the headroom counts, pictures 4 -> 6 s, tiers together only on a signal): deadline.md, How a step's
  bound is sized.
- The settle rule's first proposal (0.5 s, which lost text on 8 of 67): fetching.md, When a page is done.
- The harnesses' timeouts, read 2026-11-05, with which ones are unverified: deadline.md, One deadline.
- The debug log a file, not lines of the answer, for a weak model retells them worse: deadline.md, What a read
  records.
- How a weak laptop was emulated, with the old issues table's row 73: deadline.md, A weak laptop.
- The download by engine and OS: setup.md, Measured, given as measured with that day's engines (pandoc and
  nodejs.org's Node, then fetched, named as no longer fetched).
- The two stale claims: Exa and Quora mended in engines.md; "a cut ZIP is not mended" not repeated: deadline.md says
  the opposite, as the code does, and points to Part 3's section.
- The browser's order and the headless shell first: said once (fetching.md, Which browser).
- Met beside the bound sizing and checked at the code (`readpage.py` 13185-13197, `LAUNCH_WAIT`): what starts the
  browser right after HTTP (a shell, a tiny page with a script, an empty mount node, a short wall) and the 3 s that
  readability and trafilatura wait for its page: fetching.md, When the browser runs.

Not placed:

- A fresh browser against a live one (1.6 s against 1.1 s a launch; Chrome's own start 0.13 s; the older skill's
  resident browser): not given to this part, and its conclusion is the lead's DECISIONS line "Nothing is kept warm".
  Left for the lead.
- The warm-up's figures (66 ms against 50 saved): placed, but the source can be read two ways (the warm-up costs
  66 ms and saves 50, or dropping it saves 50 of 66); the docs keep the source's words. Question 1 in
  `proposed-lines-1.md`.
