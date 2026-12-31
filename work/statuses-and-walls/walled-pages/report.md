# Report: a page that does not open has a way on

All three parts are built, reviewed and on the branch `walled-pages`, `dev` merged in, nothing pushed. Measured on 2026-12-31.

## What each part gives

**1. A walled page from the archive.** At a wall the archive is asked beside the readers; a reader's or the browser's live
page goes before its copy. The 42 walled addresses: 28 read before, 33 after (308, 445, 663, 70, 87 by copies of 8 months to
5 years); on the last run 34, for a reader got 524 that day. Seconds of those that were shut, before and after with the final code:

| | 70 | 87 | 308 | 445 | 663 | 601 | 274 | 354 | 524 | 631 | 728 | 962 | 972 | 852 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before | 17.9 | 12.2 | 16.9 | 18.1 | 17.8 | 17.2 | 22.3 | 26.1 | 30.6 | 19.5 | 17.1 | 18.7 | 10.0 | 27.7 |
| after | 18.4 | 12.5 | 18.6 | 18.0 | 32.0 | 17.7 | 21.0 | 21.6 | 29.5 | 17.8 | 17.2 | 17.6 | 12.9 | 27.8 |
| now | copy | copy | copy | copy | copy | copy* | shut | shut | reader | shut | shut | shut | shut | as before |

- The archive took 1 to 4 s, 18 s once (663, where it had the page). A page that stays shut waits for the readers anyway; in
  another run the archive ended up to 3 s after them. Its bound stays 20 s for the sake of 663.
- *601 is a shop's page with other goods on it than the known text (a tenth of its words): nothing in the copy tells that.
- 972 has a copy, refused: it says that it is paywalled, and the decision was "not for a paywalled page".
- 852 is a reader's copy with 9 % of the known words, before and after.
- 24 ordinary pages by both trees with `--allow-external`: no request to the archive, statuses alike, 20 texts
  letter for letter; the other four change from read to read by either tree (a reader's copy, news lists, a paywall's script).
- The age stands beside the date everywhere: `archive copy of 2021-09-28 (5 years old)`.

**2. The slash.** 351 good addresses in their other form: a slash too many is a 404 on 48 of 270 (all Wikimedia wikis, GitHub
Pages), one too few on 1 of 81. Failing addresses: of some 205 walls one site opens by a slash, PyPI; of some 85 with a 404 none
opens by one more, of some 45 one by one less. Built: at a wall a slash is added, at a 404 or 410 taken away; the other two ways
gained nothing and are not built. One request, 0.3 to 1 s, 5 s at most, on such failures alone. PyPI's projects and
Wikipedia's articles with a slash too many read `ok`; a made-up article stays `not_found`.

**3. A part of a discussion.** The page's own count (JSON-LD, an attribute) against the comments it marks whose words are in the
text. On 3 146 saved pages 11 lines, each looked at and true; articles get none. Live Reddit: 21 of 364, 23 of 82, 24 of
22,709. Not told: a page that counts but marks no comment; one whose comments the extractor lost; a WordPress thread of
which more than half is there (its reply buttons look like replies).

## Checks

- Suites on the final code, no failure: reading 170, statuses 142, sources 141, contract 309, security 123, fixes 230,
  mcp_smoke 44, props 85. After `reading`, `statuses`, `sources` and `props` only SKILL.md and two texts of `mcp_server.py`
  changed. Lint and vermin are clean.
- Review by a separate agent on Opus, three rounds: 9, 7 and 5 findings. Among those mended: nested JSON-LD ended a read; a scrap
  took the place of a page that came with a 403; the slash's request could eat the browser's time; a wall with the code 404 or
  503 went past the new rules. Not mended: a 404 with AWS' check script on a machine with no browser asks a reader before the
  archive (rare, the answer is right); the WordPress case above.
- Changed after the last round and not reviewed again, but tested: the words about a reader that was answered 404, `blocked` for a
  page that Chrome without Playwright drew behind a 404 or 503 wall, and such a page past a wall of code 200 taken as the page.

## Decided here, to be confirmed

- **At a wall the archive is not asked for an address that may carry a secret even under `--force-external`**: the brief says so
  without an exception, while for a page that is gone the flag does send it. To make both alike: drop `secret_why` from
  `may_archive`, and the sentences in `references/answer.md`, `docs/fetching.md` and `README.md`.
- A 404 or 503 that is a wall is treated as a wall: the readers before the archive, the advice "did not open", not "is gone".
- A text that came with a 403 and no wall's words stays unless the copy is at least as long.

## Left

- Found along the way, older than this work: whether washingtonpost.com gives its article or its teaser (1 246 or 205 words) is the
  browser's luck, by the old tree and the new.
- `tools/wall_archive.py` and its line in `docs/tests.md`: the count it was made for is done; it could go.
- `read()` has three calls of `archive_answer()`; one decision (`may_archive`, `refused_here`) serves them, the order is still
  held by comments.
- `ROADMAP.md`, statuses-and-walls: take out the archive idea and PyPI. more-discussions / particular-sites: the loss is told now.
- `ARCHITECTURE.md`: step 6 corrected. Proposed for step 4: "An address that was refused or not found is asked once more with a
  slash more or less at its end (`fetch_other_form()`), before anyone else." And for A small job: `ld_load()` parses a script of
  `ld_json()`, for `json.loads` ends a read on deep nesting; `comments_left()`; `answer.copy_date()`: `docs/adding.md` has all three.
