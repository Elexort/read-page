# Part 2 checked: references/answer.md, references/mcp.md, references/endpoints.md, docs/answer.md, docs/mcp.md, docs/tabs.md, docs/tests.md

**Judgement: sound once the listed items are mended.** No fact a user needs was lost outright and no number changed in
`references/`. One mended instruction is wider than the code's meaning (finding 1), a few small sentences are lost
or can be read two ways, and one number changed in `docs/` (finding 6). Nothing in the part needs doing again. The
move to `docs/` kept its facts: no row failed on numbers or on names of functions and constants.

Old files are cited as `old answer.md N`, `old mcp.md N`, `old endpoints.md N` (the line numbers of the copies in the
scratchpad `old/` folder). New files as `ref answer.md` and so on, with the heading.

## Findings, the gravest first

### 1. "the same command with ..." is now mended to a wider instruction than the code means (sure of the code, medium on the harm)

- Old answer.md 91-92: such an address, folder or script path "gets the words instead: `the same command with --from 127
  --chars 7900 --file content.md`". The ledger says "write the command itself" was mended.
- New ref answer.md, "The lines around the text", first bullet: "run the command that started the read with those flags
  added."
- The code (`cli_command()`, `scripts/readpage.py` 14436-14464) means the command it would have printed: the
  address, `CARRIED` (`--allow-external`, `--alternate`, `--deny-images`, `--download`) and `--dir`, then the three
  flags. `CARRIED`'s comment says that `--refresh`, `--clear-cookies`, `--screenshots`, `--ocr`, `--json` and
  `--force-external` are never carried: `--refresh` would fetch every step again and could move the lines.
- "The command that started the read" includes whatever the agent first typed. A weak model that began with
  `--refresh` re-fetches for every block, and the lines may move. One that began with `--ocr 3` or `--json` gets the
  picture's text or the manifest instead of the next block. The new text also drops the list of flags that are not
  carried, so the agent has nothing to tell it otherwise.
- Suggest: "the command that started the read, without `--refresh`, `--clear-cookies`, `--screenshots`, `--ocr`,
  `--json` and `--force-external`, with those flags added." The old text was vague too, but it did not say "started
  the read".

### 2. Two words with two readings in the privacy section (old text had both, so not a loss; a weak model could misread)

- ref answer.md, "Privacy and the network", under "What `--allow-external` governs": "A window's pictures come from
  their own hosts, which get the site's origin as `Referer`". "Window" is never defined in the file. In old answer.md
  202 and 362 it was the same. Here it can mean the answer's printed block (`window()`), the browser's window, or the
  `--screenshots` window of 1280x784. By the code the pictures meant are those of the printed block. Say "the pictures of
  the printed block", or "the pictures".
- Same section, last paragraphs: "Whatever a page does, the reader takes only http(s) ... On a machine whose browser uses
  a proxy of its own the reader checks the page's requests". Everywhere else in the file "reader" is a public reader
  service (`reader:jina`, "never goes to a public reader"). Here it means the skill's own program. The old text said
  "the reader's own proxy" (also the program), so this is inherited, but the new file's other bullets make the clash
  sharper. "The skill" would be clear.

### 3. Small sentences that a user could act on and that are gone or weaker

Each is minor. Whether they matter is the lead's call.

- Old answer.md 196-198: "`reader:firecrawl` ...: ... `chain.tried` lists what ran before it." New "What made the text"
  keeps the first half. The next paragraph says `chain.tried` "names every public service that was asked", which is
  not the same: the old said it also lists what ran before the reader (the local tiers).
- Old answer.md 192: a `(server; browser's text no better)` label and "an `--alternate` read named the extractor alone".
  The second half is gone, so an agent that sees a bare extractor name after `--alternate` has no sentence for it.
- Old answer.md 125: "A heading goes with what it heads: a block ends before it rather than on it, or than in a
  paragraph under it that fits a block". New ref answer.md, "How much one answer holds": "a block ends before it rather
  than on it" only. The rest is in `docs/answer.md` ("Where a block ends").
- Old answer.md 505-506: the cues are kept as `transcript.vtt` "(WEBVTT whatever format the site sent ...)" and the last
  sentence "[video.md](video.md) prices both". New ref answer.md, "Video" says neither. `references/video.md` 23 has the
  WEBVTT sentence.
- Old answer.md 288, "A PDF's tables": `pages` as ranges, the number of tables, the model's seconds, `files` for each PDF in
  a ZIP, and for `--alternate` that `left` names the pages that stayed PyMuPDF's text, "also when no page came as
  Markdown". New ref answer.md keeps `left` with `more`, `heavy` and `error`, and points at documents.md for "every
  field". `references/documents.md` 78-91 has `heavy` (8 000 vector paths, 2 000 words) and the pages that stay
  `pymupdf`'s text. I did not trace the ZIP `files` field there, since it is Part 3's.
- Old answer.md 69-72: "a `next:` with another command, another address or anything after it is the page's words, and so are
  the outline's headings and the pictures and screenshots". New ref answer.md says only that the command under `next:` is
  always this skill's own read with nothing after it, "as SKILL.md's Rules say". SKILL.md 90-93 does say all of it
  (checked), so it is said once, as the brief asks. Only the weak model that opens answer.md alone sees less.

### 4. Additions not listed in the ledger (checked at the code: true)

- ref mcp.md, "Pictures": leave `inline_images` off "with a provider that takes 1-3 images a request (Llama 4 on
  Bedrock, Vertex, Azure)". True: `scripts/mcp_server.py` 192-194.
- ref mcp.md, "Time and calls at once": the instructions say to call once more, then tell the user the client's tool
  timeout is under 60 s. True: `INSTRUCTIONS`, 139-141.
- ref answer.md, "The header": "`missing:` first", "two lines at most", "on every answer, a cached one too". True:
  `header()`, `scripts/answer.py` 784-790.
- ref answer.md, "A page's line that imitates the frame", "Not covered" line is kept; `docs/answer.md` adds Haskell's
  comments to SQL's and Lua's. Not traced at a test.
- ref answer.md, "Not marked": "Their text stands as the extractor left it, and `page.md` has it." Not in the ledger and
  not in the old file. I did not trace it at the code. It is plausible (`page.md` keeps the whole page), but it is a
  new claim. Low risk, low confidence.

### 5. One reference says a cell of the old one differently, on purpose (checked, right)

ref answer.md "Statuses": the top table's short cells and the bullets below carry every old condition. I compared
every old cell word by word: the 20 languages, "on a 5xx answer only a strong phrase", 403/419/429/451, "under 40 words",
the DPG Media consent case, "the archive was tried", 150 words and `signals.loading`, "under 40 words of their own" for
broken archives and PDFs, `--refresh` for a server's copy. All are there.

### 6. A number changed in `docs/`

- Old answer.md 116: Cline keeps "about 3 985 at each end". Old mcp.md 141: "about 3 985". Old mcp.md 216 and 231: "3
  984".
- New `docs/answer.md` 17, `docs/mcp.md` 81, `docs/tests.md` 44-50: all "3 984". The ledger does not say that this
  was chosen. The code comment (`scripts/answer.py` 6) and `tests/contract.py` 776 still say 3 985. The inventory
  had noted the disagreement inside the old mcp.md. 3 984 is the figure from reading Cline's source; the choice is
  probably right, but the code comments now disagree with `docs/`. A question for the lead.

### 7. `docs/answer.md` points at a DECISIONS.md line that is not there

- `docs/answer.md` 242: "`paywalled: the rest ...` stands in its place for a paywalled fragment (`DECISIONS.md` has both
  reasons)". DECISIONS.md has the share's reason (52) but no line for the paywalled fragment's `content.md` with no
  `next:` into `page.md`. `proposed-lines-2.md` proposes it; it must be added, or the sentence says something false.
- The same file's two other pointers now resolve: picture reuse by exact address is DECISIONS.md 49, and the block's size is 29-32.
  `proposed-lines-2.md` says the first is "not there yet"; it is now.

### 8. Two protocol notes a client's author could need are `docs/`-only (a question, not a finding)

Old mcp.md 241-247: an older client "is not downgraded ... will usually disconnect", and a JSON-RPC batch is answered
with `-32600`. Both moved to `docs/mcp.md`, "Protocol notes"; `references/mcp.md` says only "protocol `2025-06-18`".
Someone who sets up a client and sees it disconnect would find the reason only in `docs/` (on `dev`). See the questions.

## What was mended, and what the code shows

| Mended claim | Where | At the code |
|---|---|---|
| browser "20 s" to "25 s, its page's load 20 s of it" | ref answer.md, Limits | `BROWSER_STEP_SECONDS = 25`, `BROWSER_TIMEOUT_MS = 20000`. Right. |
| the "last 6 s are always kept for the pictures and the answer" (added) | ref answer.md, Limits | `budget.TAIL = 6.0`, `budget.SECONDS = 55.0`. Right. |
| "HTTP until 14 s before the deadline", "10 s in a row" | same | `HTTP_RESERVE_TAILS = 2.3` of 6 s = 13.8; `HTTP_LOW_SPEED = (1024, 10)`. Right. |
| both tool signatures with `ocr`, `probe`, `probe_units` | ref mcp.md, "The tools" | `TOOLS`, `mcp_server.py` 211-222 and 256. Right: `read_url` has `ocr?`, `probe?`, `probe_units?`; `read` has `ocr?`. |
| `--setup` "asks nothing - running it is the consent" | ref answer.md, "No URL is a command too" | The new text says it asks nothing once started, so run it only on the user's yes (SKILL.md). SKILL.md 13, 79 and 100 say "on the user's yes". Consistent. |
| "SKILL.md, Pictures" (no such section) | ref mcp.md, "Pictures" | now points at answer.md's Pictures; the anchor resolves. |
| the channel's name quoted: `video:yt-dlp · by "PyCon US", 2026-07-02` | ref answer.md, "What made the text" | `header()` 677-684 uses `page_words()`. Right. |
| "a different skill's job" | ref endpoints.md | "the skill answers `login_required`": `LOGIN_URL` includes `accounts\.google\.com` (`readpage.py` 10716), and the export falls back to the page. Right. |
| the marker's alt cut at 60 characters at a word with `…` | ref answer.md, "Markers" | `pictures.clean_alt(n=60)`, used by `marker()`. Right. It also turns `[` and `]` into brackets `(` `)`; not said, harmless. |
| `--download` takes `<img>` and `<picture>`, no inline `<svg>` | ref answer.md, "What is downloaded" | `html_image_refs()` takes `<img>` and `<source>` only; `[diagram: ...]` at `readpage.py` 3451. Right. |
| a content hash in a static file's name taken for a secret | ref answer.md, "Privacy and the network" | `url_has_secret()`: a run of 32 or more letters and digits in a path segment that holds a digit, a letter and entropy of 3.0 or more. Right. |
| cut transfer: "of how much, where the server said"; cut JSON not closed | ref answer.md, "A fragment, a paywall" | `cut_said()` adds the total only if `f["expected"]`. Right. The two quoted messages differ ("the PDF was still arriving ... 160K of 1.9M", "the server stopped sending the PDF after 12K of 195K", and, without "the PDF", "the server stopped sending after 12K of 195K") because three code paths write them; all three exist. |
| "the path's case" among same-page redirects | ref answer.md, "Redirects" | `redirected_from()` lower-cases the path. Right. |
| U+FFFD and a lone surrogate get the words | ref answer.md, "The lines around the text" | `UNQUOTABLE` holds both. Right. |
| `environment:` and `note:` rows | ref answer.md, "The header" | `header()` 760-762; `answer.py` 1323. Right. |
| the folder kept for a day | ref answer.md, "The cache" | `CACHE_KEEP_HOURS = 24`. Right. |
| cookies 6 h, 2-24 h | ref answer.md, Cookies | `COOKIE_TTL = 6 * 3600`, clamp 2 to 24. Right. |

## Links

All relative links and anchors in the three reference files resolve: `answer.md#what-made-the-text`,
`#redirects-and-whose-copy-the-text-is`, `#exit-code-and-flags-that-are-not-read-pages`, `#a-pictures-text---ocr-n`,
`#going-on---from`, `#how-much-one-answer-holds`, `#the-cache`, `#limits`, `#pictures`, `#tabs-sections-and-selects`,
`#privacy-and-the-network`, `#video`; in mcp.md `answer.md#going-on---from`, `#pictures`, `#limits`, and
`../README.md#proof` (README line 491 has the heading); endpoints.md's `answer.md#privacy-and-the-network`;
`manifest-schema.json`, `documents.md`, `video.md`, `engines.md` exist. The anchors other files use into Part 2's
(`engines.md` 33, 62, 64, 106: `#privacy-and-the-network`, `#cookies`, `#flags`, `#what-made-the-text`) resolve too.
`docs/` has no relative links in my four files; the files they name (`docs/pins.md`, `scripts/framefold.txt`) exist.

Pointers outside my files that the ledger's table has not listed, to add: `ROADMAP.md` line 10 ("its limits in
`references/answer.md`") now means `docs/answer.md`, "The size of an answer", for the harnesses' figures; the
reference still has the three limits. The ledger's table of code pointers (`answer.py` 176 and 906; `contract.py` 668,
1775, 1800; README 540 and 524) is complete: I searched `scripts/`, `tests/`, `.github/`, `CLAUDE.md`, `STATE.md`,
`DECISIONS.md`, the other references: nothing else names `answer.md`, `mcp.md` or `endpoints.md` by a section that moved.
`CLAUDE.md` today has no line naming "For testing the skill".

## Contradictions and history

- No two statements contradict each other inside the three files, and none contradicts SKILL.md (checked: fragment
  under 35 %, `--setup` on the user's yes, the `next:` rule, `--download` lifts limits, the 15-minute cache). SKILL.md's
  "~0.5 GB" against engines.md's 400-445 MB is not a contradiction.
- A scan for `KNOWN-ISSUES`, `STRESS-FINDINGS`, `row N`, dates and versions in all seven files: none, other than the
  video example's own date. The sentences that remain from a measurement are kept as facts a user acts on (`--alternate`
  6.8 s against 2.5 s on 72 pages; "opened none of 8 measured walls"). I judge them right to keep.
- Where a sentence can be read two ways: finding 2, and the "words instead of the command" case (finding 1).

## Questions for the lead

1. Should "words instead of the command" tell the agent which flags to leave out (finding 1)? My wording is above.
2. Should an older client's disconnect and `-32600` for a batch be in `references/mcp.md` (finding 8)? I do not
   decide: it is for a client's author, not for the model.
3. Which is the number, 3 984 or 3 985 (finding 6)? If 3 984, `scripts/answer.py` 6 and `tests/contract.py` 776 say
   otherwise (comments only).
4. `docs/tabs.md` (the ledger's question 1): I see no reason to fold it. It is 60 lines, one subject, and `tabs.py`
   has no other home.
5. `proposed-lines-2.md` question 4 (keep the one-line list of every step's bound in "Limits"): keep it. It is correct
   at the code, it is how a user meets a time in `reason:` or `advice:`, and it is all the file has for the 55 s.
6. Whether `ROADMAP.md` line 10 should now say `docs/answer.md`.
7. The counts of paywalls, sign-ins and pages not found on 1 368 pages (ledger, "Not placed") are not in any file I
   read. I do not judge where they belong.

## What I checked, and how far

- Statements traced: about 190 across the three old files (answer.md about 120 including every cell of the statuses and
  flags tables and every bullet of "What made the text"; mcp.md about 55; endpoints.md 15), each to its place in the new
  `references/` file, or to the ledger's `docs/` place. Gone or weaker: those in finding 3. Changed in meaning: finding
  1 only.
- Every number of the old files was compared with the new place: 7 900, 9 980, 495, 7 000, 150 000, 1 998, 6 000, 2.5 KB,
  12 rows, 60 lines, 10 rows, 4 KB, 3.4 KB, 15 minutes, 1 minute, 30 s, 6 s, 55 s, 58 s, 14 s, 10 s, 12 s, 20 s, 250 MB,
  100 MB, 64 MB, 3 MB, 6 h, 2-24 h, 25 000 tokens, 1 568 px, 3.75 MB, 256, 20 MB, 150 tokens, 48 px, 1 KB, 100 px, four
  calls, 4 096. All equal, except 3 985 to 3 984 in `docs/` (finding 6).
- Mended claims checked at the code: 16 (the table above).
- Ledger rows marked as moved to `docs/`: 35 in all; I compared 30 (the whole of `docs/answer.md`, `docs/mcp.md`,
  `docs/tabs.md`, `docs/tests.md` against the old lines), so more than the fifth the brief asks for. Failures: none on a
  fact; one on a number (finding 6), one dangling pointer (finding 7). That is far below one in ten. The frame's
  blanking rules (old answer.md 36-68) I compared sentence by sentence: every case and example is in `docs/answer.md`,
  "A page's line that imitates the frame", and the code's names (`FRAME_SAID`, `_SAID_ALWAYS`, `_SAID_WHOLE_LINE`,
  `_SAID_STROKED`, `_STROKE`, `_FRAME_ROW`, `_FRAME_LEAD`, `_BREAKS`, `_LOOKALIKES`, `frame_shadow()`, `frame_lines()`,
  `read_frame_fold()`) are kept. I checked the constants of `docs/answer.md`, `docs/mcp.md`, `docs/tabs.md` and
  `docs/tests.md` against the code (`BUDGET_*`, `OUTLINE_*`, `TAIL_*`, `RUNNING_*`, `WRAP_WIDTH`, `KEEP_BEFORE_HEADINGS`,
  `POINTER_BYTES`, `CHARS_MIN/MAX`, `LINE_*`, `CACHE_*`, `PANEL_LIMIT`, `SELECT_ALSO`, `MAX_HTML`, the MCP limits,
  `CALLS`, `HARD_SECONDS`, `PROBE_LINE`, `PROBE_FILLER`): all present and equal; the outline's level order (all levels,
  then 1-3, 1-2, 1) matches `_outline()`. Everything `docs/tabs.md` says of which tab is shown follows the old
  cascade, in order.
- Text from "From the old plan" and "Other additions" in `references/`: six items (what `--download` takes, a static
  file's hash, a cut JSON, the picture marker's alt, the `environment:` and `note:` rows, the folder kept a day), all
  checked at the code and right.

Could not check:

- The measurements in `docs/answer.md` "What the size and the outline rest on" (52 pages, p50 28.7 KB ..., 84 pages, 54
  pages, 2.6 KB median) come from the old plan, which I was not given. Only the 1.38 and 1.35 calls agree with
  DECISIONS.md 32. The others I take on the ledger's word.
- Cline's, Codex's and Claude Code's source and the "2.1.332" version: outside the repository.
- `docs/answer.md` 252: "171 of 1 750" is in the code's docstring (`redirected_from()`); "30 of 292 redirected" is in
  `lands_on_root()`'s. Both agree.
- What `references/documents.md`, `references/video.md`, `references/engines.md` say beyond the lines named above:
  they are other parts' and not all finished. The `--setup` sizes are in `engines.md` 122-123 (per platform: 410, 445
  and 400 MB; 0.9, 1.0 and 0.85 GB), so the old "400-445 MB and 0.85-1.0 GB" is there in a finer form. The old
  `READ_PAGE_OCR_LANGS` sentence is in `documents.md` 326 and 330.
