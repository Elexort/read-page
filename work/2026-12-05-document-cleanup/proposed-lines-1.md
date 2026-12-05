# Proposed lines, Part 1

Lines for files that are not Part 1's to edit, the pointers that must follow the move, notes for the other parts and
the lead, and questions. Each DECISIONS and ROADMAP line was checked against the working tree's `DECISIONS.md` and
`ROADMAP.md` as they stand with the lead's and the fourth agent's lines (not committed): where one covers the same
ground, it says so.

## DECISIONS.md

Under "What leaves the machine, and safety", beside "A read presents itself as a browser":

1. **Several real TLS fingerprints, tried in turn; none invented, and no bot User-Agent beside one.** Sites block
   the freshest profile first: npm answered 403 to `chrome` and 200 to `chrome124`, `chrome120` and `safari17_0`. An
   invented fingerprint is a signal of its own. `firefox155` with the skill's User-Agent got 403 on npm and Medium,
   and 200 with its own headers. (The lead's line covers the turned-down stealth engines; this one is what the HTTP
   tier does instead. `docs/fetching.md`, TLS fingerprints.)
2. **The browser and the TLS client are two instruments, not one ladder**: the browser is not asked to be "better
   than curl". Headless Chrome is detected by Cloudflare even with patched fingerprints (every variant tested); a
   TLS-impersonating client passes the same page with no JavaScript. (May merge into the lead's line above.)

A new section "The browser", or under "One read":

3. **The browser's text replaces the HTTP text only when the HTTP text was why it ran; length decides nothing else.**
   Of 39 pages that read well over HTTP, rendered again, "longer wins" chose wrong in 3 of the 6 real differences, and
   right on the 5 bot checks only because a check page is short. Turned down with it: a wider rule for sending a page
   to the browser. Of 26 more script-heavy pages read both ways, the browser added half as much again on 4, lost text
   on 2 and changed nothing on 20; `--alternate` is for those.
4. **The browser does not start beside readability and trafilatura when defuddle's text is weak**: they rescue the
   page 70 % of the time. (The browser beside every read is the lead's "Nothing is kept warm between reads".)
5. **One fresh browser context a page.** A tab reused after a challenge page leaks its state (`Execution context was
   destroyed`); a context costs 17 ms.

Under "Extraction":

6. **The site's chrome is trimmed only before the text's first block.** Keeping the chrome's blocks out of the block
   rule everywhere kept out 872 blocks on 517 pages, but 129 short articles fell under the fragment line's 35 % and
   two pages became login pages.
7. **trafilatura's `fast` mode stays off** (`TRAFILATURA_FAST`). It saved tens of milliseconds, since the process's
   import dominates, and changed which text won on 4 of 38 pages where defuddle was weak; on a Japanese novel it kept
   16 % of the text.
8. **The page goes to defuddle as it came, not cleaned first**: defuddle's site extractors read inline scripts, and the
   cleaned New York Times page lost 26 % of its text, for 9 % fewer bytes at p50.

Under "One read":

9. **`--screenshots` scrolls screen by screen; no full-page clip.** The clip took 10-49 s a tile on long pages, gave no
   tile on some, and caught tiles 2-3 blank on 9 of 12 pages, their pictures not loaded.
10. **A step's bound is a fuse sized for a weak laptop's p99, and a fuse should fire about as often for every kind of
    step.** A weak laptop is taken at 4 times an i7-12700K. Turned down: a set planned for p90, which cut the long
    steps (the browser, extraction) and gave the network too much. (`docs/deadline.md`, How a step's bound is sized.
    The preamble keeps tuned values out; this is the rule they are tuned by, so it may belong. The lead's call.)

Under "What leaves the machine, and safety", or "One read":

11. **A paid reader that met the page's wall ends the paid part, and no reader is asked twice in a read.** The next
    paid reader meets the same wall: in the readers' measurement Exa and Tavily never gave text where Firecrawl and the
    free Jina did not, and Amazon's wall cost three credits. An error costs a credit too.

Under "Setup":

12. **`--setup` downloads one thing at a time.** Built side by side and measured from nothing into fresh folders: 62
    and 68 s against 68 and 65, in WSL 83 against 79. The link is the limit (9 MB/s, no faster with four downloads),
    and the engines took 59 s instead of 26 beside the browser's download. (ROADMAP's "`--setup` with its steps
    overlapped" is another design and stays there.)
13. **The OCR packs are tessdata_fast's.** Against tessdata_best and the standard tessdata, through tesserocr, on 60
    readings: clean CER 0.19 / 0.48 / 1.71 %, the same 39.6 % on a poor scan, 0.21 / 0.61 / 0.45 s a picture, eng+rus
    8 / 31 / 43 MB. (`docs/ocr.md` points to `docs/setup.md` for this; Part 3 proposes the packs' choice, not the
    flavour.)

Mends of lines that are there:

- "**Node comes from Playwright's own wheel**: 36 to 56 MB less to download": by the old engines.md's own figures it is
  33-53 MB (nodejs.org's archives of 36.0-55.6 MB against npm's tarball of 2.9, which is still fetched). The 36-56 is
  the archives alone. `docs/setup.md` says 33-53.
- "**A Windows home longer than 120 characters is refused; no 8.3 short name is used.**" The skill does use 8.3 names
  elsewhere (a document staged for a program with narrow arguments, tesserocr's data folder: `docs/languages.md`).
  Proposed: "no 8.3 short name stands in for the home's path".
- "Without a hash, on purpose: yt-dlp and what it brings, and Playwright's browser": Part 3 raised it too. yt-dlp and
  what it brings beyond the lock are held to the SHA256 pypi.org publishes; TLS alone only where pypi.org does not
  answer (`docs/setup.md`, What is fetched). Proposed: "Not pinned, on purpose: yt-dlp and what it brings (held to the
  hashes pypi.org publishes), and Playwright's browser (TLS and its size alone)".

## ROADMAP.md

- The line "Text with no charset declared, taken for windows-1250 when charset_normalizer is present: Czech was wrong
  in 3 of 3 lengths, and Greek, Thai and Hebrew were read as Cyrillic" looks half stale: a Cyrillic reading now has to
  pass three tests that Greek, Hebrew and Thai bytes fail, and the old engines.md's "still wrong" is Hebrew with
  charset_normalizer (read as Cyrillic or Greek, said doubtful) and ISO-8859-2 taken for windows-1250. Proposed:
  "...Czech was wrong in 3 of 3 lengths (ISO-8859-2 taken for windows-1250); Hebrew is read as Cyrillic or Greek, and
  said doubtful." Not re-measured.
- Optional, under "Ideas, not promised": **The Rust `html-to-markdown` in place of html2text for huge pages.** 2-5
  times faster (the 16 MB HTML spec in 2.1 s against 5.1), keeps tables and code fences, but dropped pictures and
  links on small pages (1 picture of 7 on joelonsoftware). Waits for a quality check and a decision on the
  dependency. html2text is 3.9 % of extraction's time elsewhere. (`docs/extraction.md` records it as not taken; a
  ROADMAP line only if the lead sees it as waiting rather than turned down.)

## Pointers outside Part 1's files

- `SKILL.md` 130, "Engines, measured: [engines.md](references/engines.md)": the file no longer holds measurements.
  Proposed label: "Engines, readers, the browser, screenshots, `--setup`'s folder and sizes, encodings".
- `SKILL.md` 80, "(~0.5 GB download, no admin)": the first line `--setup` prints, and engines.md, say about 400-445 MB
  to download and 0.85-1.0 GB on disk. Proposed: "(~0.4 GB download, ~1 GB on disk, no admin)", or keep it as a
  rounded upper bound.
- `README.md` 562, "`references/engines.md` (every tier, timeout and failure mode)": the timeouts are in
  `references/answer.md`, Limits, now. Proposed: "(each engine, the readers, the browser, screenshots, `--setup`'s
  folder, sizes and mirrors, encodings)".
- `README.md` 422, "Details: `references/engines.md`": still right (its section Languages and encodings).
- `references/answer.md` 401 (Part 2): still right.
- `scripts/ownenv.py` 188: "references/engines.md" -> `docs/ocr.md` (Part 3 lists it too).
- `scripts/readpage.py` 289, `impersonations()`'s docstring: "Four attempts at most" -> "two at most, a third after two
  plain 403s" (`HTTP_ATTEMPTS`).
- `scripts/readpage.py` 140 `UA = "read-page/0.4 ..."` against `scripts/siteapi.py` 25 `read-page/0.5`, the skill at
  0.5.x: one of them is old. Not mended in the docs (they say "the honest `UA`").
- The anchor `references/engines.md#ocr-languages-measured` is gone; nothing links it now.
- `CLAUDE.md`'s map (the lead's), lines for the five new files:
  - `docs/fetching.md`: the HTTP tiers, TLS fingerprints, redirects, the browser (which, when, the settle rule) and
    its guard, the rescue tiers, the public readers, the site adapters, the archive, screenshots. Read it before
    changing how a page is fetched.
  - `docs/extraction.md`: the extractors, the block rule, and the rules that shape the text after them (code, the
    site's chrome, notes, entities, headings, the headline, script-held articles). Read it before changing what an
    extractor's text becomes.
  - `docs/languages.md`: a page's encoding, addresses outside ASCII, what is sent in the user's name, programs with
    narrow arguments, locales. Read it before changing any of them.
  - `docs/deadline.md`: the 55 s deadline, every step's bound and why it is sized so, the debug log, the weak-laptop
    emulation. Read it before changing a bound or reading a trace that ran out of time.
  - `docs/setup.md`: how `--setup` builds and checks the environment, its folder and rights, mirrors and redaction,
    and how a read enters the environment. Read it before changing `--setup` or a read's start.

## Notes for the other parts and the lead

- **Part 3, trafilatura's pictures.** Part 3's note says the old documents.md 103-108 ("trafilatura 2.2.0 accepts
  `include_images=True` and silently ignores it") was checked true. Checked here with trafilatura 2.2.0 on a sample
  article, the skill's own call: with the flag both an inline picture and a figure's came out as `![alt](address)`,
  without it none. So the old passage did not hold, and `docs/extraction.md` says the flag puts a picture where the
  page has it, as the code comment does.
- **Part 3, `docs/documents.md`** holds the PDF tables' processes, pace and stop rules, `--alternate` on a PDF, the
  readers' process, the picture order's scan and the cut archive whole; `docs/deadline.md` now keeps each step's
  bound and points there.
- **Part 2's question 5** (where the counts of paywalls, sign-ins and pages not found go): `docs/extraction.md` is about
  what an extractor's text becomes, not about how a status is decided; a `docs/statuses.md` beside the reference's
  "Statuses" fits better. The lead's call.
- **Part 2's question 4** (answer.md's one-line list of bounds): `docs/deadline.md` has the table with the constants;
  answer.md's line is what an agent meets in `reason:` and `advice:`, and does not contradict it.

## Questions for the lead

1. **The worker's warm-up, "66 ms against 50 ms saved".** The old plan's words read two ways: the warm-up costs 66 ms
   and saves 50, or dropping it saves 50 of 66. `docs/extraction.md` keeps the plan's words. Which is it?
2. **`READ_PAGE_CHROME`** (a path to a browser's program, tried first) is in the code and now in `docs/fetching.md`,
   but no user's document names it. Should `references/engines.md` (The browser) say it?
3. **Links from `references/` to `docs/`.** None: `references/` ships on `main`, where `docs/` is not, and a link by
   GitHub URL to `dev` would send an agent to text that is not the installed copy's. Each `docs/` file points back
   to `references/engines.md`. Right?
