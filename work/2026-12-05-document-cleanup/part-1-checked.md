# Part 1 checked: `references/engines.md` and its five `docs/` files

**Judgement: sound once the listed items are mended.** All eight mended claims hold at the code, the move to `docs/`
kept its facts (no failure in the sample), and no link leads nowhere. What is left is a few user-facing gaps and two
statements that now say more than the code does. None of them is a wrong fact in `docs/`.

Old file: the copy of `references/engines.md` as it stood before the split (`git show 5d4b131:references/engines.md`;
"old N"). New files:
`references/engines.md` ("new N"), `docs/fetching.md`, `docs/extraction.md`, `docs/languages.md`, `docs/deadline.md`,
`docs/setup.md`. Lines 423-454 and 477-622 of the old file are Part 3's and were not judged.

## Findings, gravest first

### 1. `READ_PAGE_CHROME` and the browser order: no user's file has them; the new text is narrower than the code

- Old 113-127 gave the whole order of browsers. New 54-56 says only: "a Chrome or Edge on the machine takes the
  screenshots, and stands in where there is no shell".
- The code (`browsers()`, `scripts/readpage.py` 1108-1217) lists these, in order:
  1. `READ_PAGE_CHROME`, if it is a file, first.
  2. Chrome, Edge.
  3. Brave, Vivaldi, Opera, Opera GX, Yandex, a Chromium, snap and flatpak builds.
  4. Beta, dev and canary builds.
  5. Playwright's bundled Chromium, and WebKit on macOS.
  6. The headless shell.
- A screenshot render keeps that order (`_render`, 4551-4559), so with no Chrome or Edge it falls to Brave and the
  rest, then the bundled Chromium, then the shell. A weak model reading "Chrome or Edge takes the screenshots" may
  tell the user that screenshots need Chrome. That does not follow from the code. I did not run it, so how sure I
  am: sure of the order, not of whether the shell's screenshot looks right.
- `READ_PAGE_CHROME` is a variable a user may set. Only `docs/fetching.md` names it, and `docs/` is not installed
  with the skill. This is the writer's question 2. My answer is yes: one sentence in "The browser", "**Which**".
- The same holds for `READ_PAGE_SKIP=netguard` and `=playwright`. Old 61 named `READ_PAGE_SKIP=netguard`, the only
  place a user's file did. README 292 and 327 name `=env` and `=update` only. Whether these are for users or for
  tests is a question for the lead (see the questions).

### 2. Two rules in "The browser" now say more than the code does

- **"Not for a 404, a 410 or a 5xx, which the browser would get too"** (new 58-59). Old 162-163 said "unless the
  answer is a wall's challenge". `docs/fetching.md` ("A 404, a 410 or a 5xx ... A wall's challenge is the
  exception") and the code keep the exception: `dead_answer = ... and not wall_http`, readpage.py 13301. So a 503
  that is Cloudflare's challenge does go to the browser. The reference says it never does.
- **"Where the browser's text is no fuller, the server's stands"** (new 59). Old 180-183 had a second condition. The
  browser's text does not replace the HTTP text when it is a wall that the HTTP text was not, whatever its length
  (readpage.py 13378: `not b_wall or wall_http or len(text) < 400`, and `b_words >= word_count`). The new one-line
  rule drops the wall condition. It also reads as "length decides", which old 182 and `docs/fetching.md` ("Length
  decides nothing else") deny. The weighing is a word count, and a wall check comes first. For `--alternate` the
  fuller text in characters wins, and for a `#/` route any non-empty text does. `answer.md` 246 ("browser's text no
  better") is consistent with the short form, so the fix is a clause, not a rewrite.

### 3. Lost: Chrome alone still renders a page, without Playwright

- Old 183-184 and the `--dump-dom` row: with no Playwright or Patchright, a Chrome on the machine reads the page
  through `--dump-dom`. The code does this (readpage.py 4834-4868, and `READ_PAGE_SKIP=playwright` forces it).
- New engines.md 99 says "Playwright and its `chromium-headless-shell` (or Patchright and a Chrome or Edge) |
  JavaScript rendering". It does not say that a bare Chrome, or Edge or another browser, renders text. An agent
  told by `improve:` to install Playwright will not know the machine already renders text. It is in `docs/` only.
- Moderate to low. How sure I am: sure of the loss; unsure it is needed.

### 4. `--setup` details that an agent meets and that now stand only in `docs/setup.md`

None is a wrong claim. Each is something a user may hit; I cannot say whether it is needed.

- A second `--setup` asked with other `--ocr-langs` than the run at work "says what that run will not do and what to
  run once it ends, and exits 1" (old 794-796). Exit 1 is not in `answer.md` 353 as a case of `--setup`. The message
  carries the instruction, so the loss is small.
- A `--setup` waits up to five minutes for a background yt-dlp update (old 806-807). The agent's command can sit that
  long.
- A name shown with U+FFFD under a UTF-8 locale (old 471-472) is a thing an agent sees. It is in `docs/languages.md`
  only.

### 5. Smaller statements that are wrong or cut loose

- new 110: "Every agent on the machine sees it, and deleting it removes everything". Not quite: the read cache lives in
  the temp folder, and `docs/setup.md` ("Outside the folder") says so. README 295 and `answer.md` 396 say "removes
  it" and "removes it all". Say "removes the environment".
- new 44, the readers' "fewer than 40 words": the code (`reader_text_why`, 9071-9079) is under 300 characters and
  under 40 words. The old file said the same, so the error is inherited.
- new 47, "(or saw a 401, 403, 429 or 451)": the code (readpage.py 9053) is 401, 403, 407, 419, 429, 451. The old file
  said the same list. `docs/fetching.md` 274 repeats it. Rescue tiers (fetching.md 253) has the full list.
- new 26, Tavily: "in that measurement it opened nothing Firecrawl did not". "That measurement" has no antecedent in
  the table (new 23 says "in a measurement", for Firecrawl). Reads as a dangling reference.
- Ledger row 473-475 says "it was the locale's code page" is kept in engines.md as the reason. It is not there (new
  195). The loss is harmless, since it is history; the ledger is wrong.
- Outside Part 1: `answer.md` 263-265 says fxtwitter is "never" asked for an address that may carry a secret. The code
  (`external_allowed` 12524-12527, then 12735) asks it with `--force-external`. new 31-33 is right. Part 2's reviewer
  should look.

### 6. `docs/`: small points

- `docs/fetching.md` 100: on macOS the code lists WebKit before Playwright's bundled Chromium. Within one folder
  `sorted(os.listdir(base), reverse=True)` puts `webkit-*` before `chromium-*` (readpage.py 1194-1204). The table has
  them in the other order. Low; I did not run it.
- `docs/fetching.md` 93: "READ_PAGE_CHROME goes first" is true of the list. A text-only render then moves the shell
  in front of it (4558). The paragraph at 108-111 says the shell goes first, so it is not wrong, but the two are
  not joined.
- `HUGE_HTML` ("over 3 MB of HTML", `docs/extraction.md` 60, `answer.md` 483, old 652): the code measures the HTML
  after scripts and styles are taken out as well (`is_huge`, readpage.py 3844). Old and new alike omit it.
- `docs/fetching.md` 104 is one 190-column line (style; not mine).
- `docs/deadline.md` 195-196, "By the I/O counts below": the counts are in the paragraph after; read as "below" it
  is fine.

## Mended claims, checked at the code (point 3): 8 of 8 hold

1. **Cookie jar**: `COOKIE_TTL = 6 * 3600`, 2-24 h by `READ_PAGE_COOKIE_HOURS` (readpage.py 133-139). Right in
   `fetching.md` 187. `engines.md` points to `answer.md` 494, which says the same.
2. **Fingerprints**: `HTTP_ATTEMPTS = 2`. The loop (2898-2939) takes a third only when both codes were 403
   (`any(code != 403)` breaks) and the next only after `refused_fingerprint` (a 4xx but 404, 410). Any exception
   breaks the loop, not only a timeout. The fourth entry of `IMPERSONATIONS` is reached only where the build lacks
   one of the first three. All as `docs/fetching.md` 44-50 says. The docstring of `impersonations()` (289, "Four
   attempts at most") is stale, as the writer's proposed line says.
3. **Order of the readers**: `READERS = ("firecrawl", "jina", "exa", "tavily", "defuddle.md")`, the comment says Exa
   is third "so its credits go to search" (9404-9408). Right.
4. **Quora**: the old plan's corrected table says Firecrawl 11, "open everything anyone opened except Quora (a
   wall)", Exa and Jina opened Quora, Tavily opened nothing Firecrawl did not. The new Exa and Tavily cells match.
5. **trafilatura's own process**: `engines.trafilatura_text` is run by `xchild.py` in a process that can be stopped
   (readpage.py 3317, 3650-3670). "+0.2 s" without "in-process" is right.
6. **Browser order, `READ_PAGE_CHROME`, `Chrome SxS`**: `browsers()` as in finding 1. Canary is `Chrome SxS` and
   `Edge SxS` on Windows, macOS has Chrome's beta and canary only, Linux has none. `docs/fetching.md` 95-102 matches
   the code, except the WebKit order in finding 6. The text-only reorder (shell first, 4553-4559) matches.
7. **uv's cache**: `tidy_uv_cache` (envsetup.py 2539-2563) runs `uv cache prune --ci` when an older environment's
   lock was not kept or when more than `STALE_CACHE_BYTES` (150 MB) is in no environment. `drop_stale_pins` runs
   `uv cache clean` for moved pins before the install. `docs/setup.md` 187-195 is right. A plain `prune` runs only
   for `.tmp*` folders of an earlier run.
8. **trafilatura's text has no links**: `include_links=False`, `include_tables=True`, `include_images=True`
   (engines.py 302-306). Right in `engines.md` 19 and `extraction.md` 24-29. I left the `include_images` claim to
   the lead's run.

Also checked and right: `SIZE_NOTE` (410 MB / 0.9 GB, 445 / 1.0, 400 / 0.85); `WIN_HOME_MAX` 120 =
250 - 116 - 14; `FOLLOW_SECONDS` 100; `CAPS_TTL` 3600; `budget.SECONDS` 55, `TAIL` 6, `READ_PAGE_TEST_DEADLINE` shrinks
the tail; every constant in `docs/deadline.md`'s table that I looked up; `HUGE_HTML`, `THIN_APP_WORDS` 200,
`THIN_APP_STATE` 40 000, `LAUNCH_WAIT` 3.0, `WALL_LOAD_SECONDS` 10, `settle.py` 1 / 1 / 2 / 1.5 / 3 / 0.5, `screens.py`
`WAIT_CAP` 0.6, `QUIET_MS` 150, 3.75 MB, q95, bar rule (5 px, half the width, 160 px); the reader calls send no
cookies (`_reader_call`), so "cookies never go to a reader" is right; the platform floors table; the mirror table.
All names of functions and constants that `docs/` gives and that I searched for exist in `scripts/`.

## The move to `docs/` (point 4)

I took 14 moved ledger rows, about one in five, spread across the file: the site APIs (old 20), netguard (46-57), the
rotation (92-97), the stop rules (133-139), the browser's start conditions (158-184), screenshots (221-230), the
bytes of a page (369-388), addresses (395-409), narrow arguments (455-464), the timeout table (644-665), start-up
(677-681), the install order (717-762), the home's rights (915-945), and `caps()` (947-950). Numbers, conditions and
names are the same in all 14. None failed, so the move needs no second pass.

The blocks I checked line by line for numbers (not by sample): `extraction.md` against old 254-356 and
`deadline.md`'s table against old 644-665. Part 3's `docs/documents.md` holds the PDF-tables, docreaders and
picture-order details that `deadline.md` points to (I looked for RLIMIT_AS, `-I -S -B`, the 85 % and 512 MB rules,
`tables-procs.json`, `[^<>]{0,8192}`, 68.9 s and found them).

Not traced: the "From the old plan" numbers in `docs/deadline.md` (sizing) and `docs/setup.md` ("Measured"). I spot-checked
"181 reads, 175 of them with no step at 80 %" against the plan and it matches. One item of the plan looks unplaced:
"defuddle's 10 s CLI cap fired on 4 of 61 pages on `e2h`, and the engine became trafilatura or readability" (plan
line 519, after "Caps are fuses"). The ledger does not list it. I do not know whether the lead gave it to Part 1.

## Points 2 and 5

- `references/engines.md` has no issue number, no `row N`, no date and no pointer to `docs/`. The grep shows none of
  `KNOWN-ISSUES`, `row N`, `STRESS-FINDINGS`, a date or `docs/` in it, and none of `KNOWN-ISSUES`, `row N` or
  `STRESS-FINDINGS` in the five `docs/` files.
- What is still a measurement in `engines.md` and is borderline: new 83-84 ("Measured: MDN, three screens, 6.9 s in all;
  Wikipedia's Cat 13.2 s"); new 187-189 (42 texts: 30 right and 3 wrong with it, 9 right and none wrong in silence
  without it). The second can be read as "charset_normalizer is risky". It is what the old file said.
- new 18 ("an inline element whose class holds a clutter word") is kept from the old file and means nothing to a user.
  A weak model cannot act on it.
- Contradictions: new 54-56 against `README.md` 334 agree. No contradiction with `SKILL.md`, but two stale spots in
  `SKILL.md`: line 80 "(~0.5 GB download, no admin)" against 400-445 MB and 0.85-1.0 GB in new 122-124 and in
  `SIZE_NOTE`; and line 130 "Engines, measured". Both are still as they were. The writer proposed both changes.
- The proposed `README.md` 562 and `scripts/ownenv.py` 188 pointers are still unmended. `README.md` 422 sends the
  console-code-page advice (`PYTHONUTF8=1`, `chcp 65001`) to `engines.md`, which does not have it, and the old file
  did not either.

## Links (point 5)

All eight links of `engines.md` resolve: `answer.md#what-made-the-text`, `#privacy-and-the-network`, `#cookies`,
`#flags`, `documents.md`, `documents.md#the-language-packs`, `video.md`,
`video.md#which-subtitle-track-is-read`. The `docs/` files have no markdown links, only backticked paths, and all of
those files and the `DECISIONS.md` and `ROADMAP.md` lines they name exist. No file links the removed anchor
`#ocr-languages-measured`.

## Other things that look odd

- `UA` is `read-page/0.4` in `scripts/readpage.py` 140 and `read-page/0.5` in `scripts/siteapi.py` 25 (the proposed
  lines already say it). Confirmed.
- `ownenv.py` 188 still says `references/engines.md` for the OCR packs. Confirmed.

## Questions for the lead

1. `READ_PAGE_CHROME`: should `engines.md` name it? I think so (finding 1). Same for `READ_PAGE_SKIP` values
   `netguard` and `playwright`; I do not know whether those are for users.
2. Should the reference keep the `--dump-dom` fallback (finding 3) and the exit code 1 of a `--setup` follower
   (finding 4)? I could not tell whether a user needs them.
3. Is a screenshot taken by the headless shell, when it is the only browser, good enough for the reference to say so?
   I did not run it.
4. The worker warm-up "66 ms against 50 ms saved" (the writer's question 1): I could not resolve it from the code or
   from the plan's long line; no help from `ddworker.js`.
5. The "defuddle's 10 s CLI cap fired on 4 of 61 pages on e2h" line of the plan (see above): was it Part 1's?
6. The writer's question 3 (no link from `references/` to `docs/`): I agree. The reference has none, and `docs/` is
   not installed.

## What was checked, in counts

- Old file read whole outside Part 3's lines: 1-422, 455-476, 623-950. About 150 statements that an agent could act on
  were looked for in the new `references/` (including the ones moved, found in `answer.md`, `video.md`, `documents.md`
  or the schema). Not found or weaker in `references/`: those in findings 1-5. Found in another reference file
  (`answer.md` Limits, Flags, Cookies, Privacy and `--setup`; `video.md`; `documents.md`; the schema's signals):
  the timeouts a user meets, `partial`, `too_large`, `extract_late`, `render_partial`, `huge`, `ocr_timeouts`,
  `charset_guess`.
- Mended claims checked at the code: 8 of 8, plus the Exa and Tavily cells, the SIZE_NOTE, WIN_HOME_MAX and the browser
  constants.
- Ledger rows sampled for point 4: 14, none failed.
- Links: 8 in `engines.md`, 0 broken; backticked paths in the five `docs/` files all exist.
- Not checked: `docs/extraction.md`'s trafilatura-pictures claim (the lead's run); the figures of the old plan beyond
  the one spot-check; the tests; `docs/pins.md` (not mine); how the browser order behaves on macOS or Linux (read at the
  code, not run).
