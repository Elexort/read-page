# The deadline: every timeout, retry and fallback

Read this before changing a step's bound, adding a step, or reading a trace of a read that ran out of time. What an
agent is told (a read ends by 55 s, `--download` has none) is in `references/answer.md`, Limits. The constants are at
the top of `scripts/readpage.py` and in `scripts/budget.py`; how each step works is in `docs/fetching.md`,
`docs/extraction.md` and `docs/documents.md`.

## One deadline, a fuse per step

**A read ends by 55 s** (`budget.SECONDS`), the CLI and MCP alike: MCP harnesses cancel a call at about 60 s (Codex,
Cline, Cursor, Claude desktop), and a cancelled call returns nothing, while the skill's own deadline prints what
arrived. The deadline is a backstop, not the plan: each step keeps its own bound, a fuse against a
stuck tool, and takes no more than what the deadline leaves after the **tail**. The tail - the block rule, the
pictures and the answer - always keeps 6 s (`budget.TAIL`). What arrived by the end of a step is kept. `--download`
has no deadline: the caller has said what to fetch, and what an agent chooses to pull is not the skill's to cap. It
lifts the bounds of HTTP, the pictures, a PDF's tables and the office readers; yt-dlp, OCR, `pdftotext`, the
extractors, the browser, the readers and the archive keep theirs. Nor is every transfer without a limit: one that goes
through the `curl` program (no `curl_cffi`, an internal host, every fingerprint refused) ends at 120 s, `run()`'s
default, and one through urllib at 10 s of silence. What the flag is to lift is undecided: `ROADMAP.md`,
download-limits. `READ_PAGE_TEST_DEADLINE` shortens the deadline for the test suites, and the tail shrinks with it.

**The harnesses' timeouts** the 55 s and `SKILL.md`'s "a timeout of 2 minutes" rest on, as read from their documents
and forums on 2026-11-05. Such figures go stale; read them again before a change rests on them.

- A shell command: Claude Code's Bash 120 s by default, up to 600; Codex 10 s unless the model passes `timeout_ms`;
  OpenCode and Kilo 120 s; Cursor's agent terminal about 30 s, then the command goes to the background (forum
  reports, not verified).
- An MCP call: Codex's `tool_timeout_sec` 60 s (its documents); Cline 1 minute (its documents, through a search's
  summary); Cursor's agent about 60 s (a forum); Claude Code's desktop app cancels a stdio call at about 60 s by a bug
  report, while its documented `MCP_TOOL_TIMEOUT` is very long; Gemini CLI 10 minutes.

So MCP has a floor of about 60 s, and a read must end before it.

## How a step's bound is sized

- **For a weak laptop's p99, not for a median.** A local step is sized for a weak laptop at 4 times the development
  machine (an i7-12700K), at p99 with a margin; a set of bounds that planned for p90, cut the long steps (the browser,
  extraction on a weak laptop) and gave the fast ones (the network) too much was turned down. A bound also says what
  runs beside it.
- **The bounds are fuses, not the time a read takes.** Of 181 reads with the default flags, 175 had no step at 80 % of
  its bound; the 6 others had one, the picture phase, then of 4 s. The sum of the bounds never happens.
- **A fuse should fire about as often for every kind of step.** Counted over the reads of a check: the picture phase
  fired on 2 of 130 reads on the development machine and on 3 of 65 on the emulated Celeron, the browser on 1 of 51,
  every other step never. The pictures were short-changed, and their phase went from 4 s to 6 (the measurement under
  Pictures, below).
- **Rescue tiers start together only on a signal** that the first tool will likely fail, not as a habit
  (`docs/fetching.md`, Rescue tiers at once).

## What a read records

**Every step is recorded as it ends** (`budget.record`): when it started, its seconds, its own cap, the cap it got, and
how it ended - `ok`, `cap` (its own fuse fired), `deadline` (the deadline had shortened its cap, and that fired),
`stall` (the server stopped sending) or `fail`.

**The debug log.** With `READ_PAGE_DEBUG=1` that list and much more go to the read's log file (`scripts/debuglog.py`;
`debug/*.jsonl` in the read's folder, or `READ_PAGE_DEBUG_DIR`), never to the answer. Its kinds: `run` (version,
flags, OS, CPUs, Python, `READ_PAGE_*` settings, which keys exist), `caps`, `step`, `event` (what `trace()` names:
HTTP attempts, cache, extraction), `decide` (after HTTP, extraction, browser needed, browser text, status - each with
every input of its rule), `browser` (launch, page open, loaded, each poll that changed something, settled), `net`
(each response and failure, redirect hops included), `picture`, `error` (an exception caught and gone on from, with
its last frames) and `summary`. A key is named, never printed. The log is a file and never lines of the answer: a weak
model retells the answer's lines worse, and the log is for whoever debugs the read.

## The bounds

Each step takes the smaller of its bound and what the deadline leaves.

| Step | Bound | Constant |
|---|---|---|
| HTTP | until 14 s before the deadline (a 45 s fuse) | `HTTP_RESERVE_TAILS`, `HTTP_STEP_SECONDS` |
| one connection | connect 7.5 s an attempt; the transfer cut below 1 KB/s for 10 s in a row | `HTTP_CONNECT_TIMEOUT`, `HTTP_LOW_SPEED` |
| extraction | the deadline (a 120 s fuse with `--download`) | `EXTRACT_FUSE` |
| browser | 25 s, leaving 1.5 tails before the deadline | `BROWSER_STEP_SECONDS`, `browser_reserve()` |
| the browser's load and settle | 20 s; 10 s to DOMContentLoaded for a page HTTP met as a wall | `BROWSER_TIMEOUT_MS`, `WALL_LOAD_SECONDS` |
| browser through `--dump-dom` | 15 s | |
| site API | 10 s | `SITE_API_SECONDS` |
| readers | 20 s in all, 12 s each | `READERS_STEP_SECONDS`, `READER_SECONDS` |
| Wayback | 20 s, leaving 1.5 tails | `ARCHIVE_STEP_SECONDS` |
| pictures | 6 s, inside the tail (about 4 s near the deadline) | `IMAGE_PHASE_SECONDS`, `IMAGE_TIMEOUT` |
| `pdftotext`; a machine's own `pandoc`, then `markitdown` | 10 s each | `CONVERTER_TIMEOUT` |
| the skill's EPUB, ODT, ODS, ODP and RTF readers | 10 s a read, less near the deadline | `CONVERTER_TIMEOUT` |
| a package's picture order | 10 s, less near the deadline | `PICTURE_ORDER_SECONDS` |
| a PDF's tables | 10 s a read of the model's own work, within the deadline less 1.5 tails | `PDF_TABLES_SECONDS`, `PDF_TABLES_RESERVE` |
| `--alternate` on a PDF | what the read has left | |
| OCR | 30 s for all pages | `OCR_TIMEOUT`, `OCR_MAX_PAGES` |
| `yt-dlp` | 20 s | `VIDEO_TIMEOUT` |

## Each step

**What nothing can end from outside**, for it runs in the read's own process: curl_cffi, urllib, html2text and
`tabs.mark()` on a page under 3 MB, PyMuPDF's text, the Word, Excel and PowerPoint readers, tesserocr. Each looks at
the clock itself, where it can.

**HTTP.** There is no fixed total: a slow but moving link is not cut (at 1 Mbit/s and +300 ms a page took up to 16 s).
A stall is cut by the connect timeout and the speed floor. What arrived is kept, with `signals.partial`.

- **The fingerprints** (`curl_cffi`), inside the HTTP step: one attempt each, two at most and a third after two plain
  403s; the next only after a refused 4xx that is not 404 or 410. A timeout breaks out: a dead host will not answer
  another fingerprint either (`docs/fetching.md`, TLS fingerprints).
- **Plain `curl`**, inside the HTTP step: once after every fingerprint was refused, or for an internal host, with the
  same speed floor; `--max-time` is what is left of the step. A dropped connection (an empty reply, a reset) is tried
  once more on a new one.
- **A certificate error**, inside the HTTP step: one more attempt, unverified, for a public URL alone, recorded in
  `signals.tls`.
- **Redirects**, inside the HTTP step: up to 8 hops, each checked by `hop_refused()`.

**Extraction.** defuddle has one worker a read (`ddworker.js`), loaded while the HTTP request is in flight; it makes
defuddle's CLI's own call, so its text is the CLI's. `page.md`, the main block and the visible length are made in Python
beside it; readability and trafilatura run side by side in processes of their own, only when defuddle is weak or
missing. defuddle still working at the deadline: `page.md` is the text (`signals.extract_late`). A process still working
is killed. A page over 3 MB of HTML runs no article extractor (`docs/extraction.md`).

**Browser.** One browser, 20 s for the load and the settle rule (`settle.py`); a second browser only when the first
fails to start, since a page one Chromium cannot render, another cannot either. A load that times out still returns
the DOM it has (`signals.render_partial`). A wall's challenge that has not loaded in 10 s is looping (wildberries once
held all 20 s). `--dump-dom` runs only when no Playwright or Patchright is installed, under the same rule.

**Site API.** Stack Exchange, npm, Hacker News, PubMed, and X's posts through fxtwitter (a public reader: with
`--allow-external` alone); the comments of a story in parallel. The page itself is read only when the API fails
(`docs/fetching.md`, Site adapters).

**Readers.** Firecrawl, Jina, Exa, Tavily, defuddle.md, at most 12 s each; the next only while 2 s are left. Only with
`--allow-external`; no reader is asked twice (a credit each time).

**Wayback.** The CDX lookup and the snapshot together, once per run; the CDX API itself sometimes takes a minute.

**Pictures.** 32 threads (`IMAGE_WORKERS`); a connection silent for 4 s is stuck. Only the pictures of the lines an
answer prints, each call its own; one 6 s phase an answer, shared by up to three rounds as the printed window grows. One
cut by the phase or lost to the network is fetched when its lines are printed again; one another page of the host has
is a hard link, no request. `--download` takes every picture of the page with no limit. The site's cookie jar is sent
with each request. What the phase did not reach is marked `not downloaded: no time (6 s)`. 6 s, not 4: with no limit,
129 reads of picture-heavy pages took p95 2.6 s and at most 5.8; 4 s cut 2.3 % of them, twice pictures still arriving
(NASA), and 6 s none.

**Converters.** `pdftotext`, then a machine's own `pandoc`, then `markitdown` (an office file nothing else reads): local
converters, one try each; a hung process is killed.

**The skill's EPUB, ODT, ODS, ODP and RTF readers** (`scripts/docreaders.py`): 10 s for all of a read's documents
together (a ZIP's too), less near the deadline; none with `--download`. Their process stops reading a little before
the time, writes what it read, and is killed at the time (`docs/documents.md`). A process start costs about 0.1 s on
Windows, 0.05 s in WSL. 68 hostile files of this kind (a few KB of EPUB, ODT or RTF each) end in 8.9 s at most. A
ZIP's document the time did not reach, or whose reader was stopped, says so under its name.

**A package's picture order**: in the read's own process, no picture, no scan; with no time left there is no order,
not a guess (`images_ordered` unset). How the order is read: `docs/documents.md` (A document's pictures).

**A PDF's tables.** The layout model's 10 s count its own work, all the read's PDFs together (a ZIP's, an archived
copy), its processes side by side, scaled by their measured pace, within the deadline less 1.5 tails. The model's
call cannot be interrupted, so a process still at work when the time is up is killed and its pages are named
(`signals.tables.left`). How many processes start, how their pace is measured, how the memory is counted, and how
the step and its processes end: `docs/documents.md` (A PDF's tables).

**`--alternate` on a PDF**: pymupdf4llm's Markdown in calls sized to fit what the read has left, so the time's end
costs one small call; the pages no call reached stay PyMuPDF's text and are named. The calls and their measurements:
`docs/documents.md`.

**OCR**: up to 3 pages side by side, scans only; three pages took 1.3-1.5 s together. What OCR reads and how a pack is
chosen: `docs/ocr.md`.

**`yt-dlp`**: network-bound, subtitles only, one try. The watch page (its cover, or the page itself without subtitles)
arrives beside it; when it gives none, YouTube's caption track comes through youtube-transcript-api, with its own
20 s.

## What a bound keeps

An ordinary page takes 1-3 s on a fast machine. On every bound what arrived is kept: the HTTP body, the browser's DOM,
a slow reader's text, a half-arrived archive snapshot (`partial`), the OCR pages that finished (`signals.ocr_timeouts`
names the others).

A PDF cut in transit says why (`cut_transfer`). Still arriving when its time ran out is `too_large` ("the PDF was
still arriving when the time for it ran out (41 s): 160K of 1.9M", advice `--download`); a server that stopped
sending, or a connection that broke, is `error` ("the server stopped sending the PDF after 12K of 195K"). Such a PDF
is not read: it needs its cross-reference table at the end. An archive cut in transit is read from the members that
arrived whole (`docs/documents.md`, An archive cut, damaged, or no ZIP).

## A weak laptop

"A weak laptop" and "an emulated Celeron" in the figures of these documents are an emulation on the development
machine's efficiency cores (Gracemont, the core of the Intel N100), each profile a Windows job that
`tools/weak/weakjob.py` makes (`docs/tests.md` has the command):

- **`e4`**: four E-cores, about an N100 laptop; one thread about 1.9 times slower than a P-core.
- **`e2c`** (also written `e2cap`): two E-cores under the job's hard cap of 1.03 CPUs, a Celeron N4020's total. The one
  quoted as "an emulated Celeron". Chrome runs there without starving, though a single burst runs faster than on a
  real N4020.
- **`e2h`**: two E-cores, each shared with a busy loop, about a Celeron N4020 (3.7 times slower). Fine for Python and
  node, but it starves the threads Chrome runs below normal priority (closing a browser took 56 s), and it favours
  short bursts of I/O, so start-up came out 2 times slower rather than 3.7: start-up is taken as 3.7 times the
  development machine's.
- In later runs the job's commit was capped at 4 or 8 GB, and its own disk I/O held by the job's rate control at a
  cheap eMMC's 2 000 IOPS and 150 MB/s.

**The model for a read**, where it was estimated rather than run: a CPU-bound step takes K times its time on the
development machine (K = 4 for a Celeron or a Pentium Silver, 2.5 for a typical cheap laptop); a network step keeps its
wait, and only its CPU grows (wall + (K - 1) x CPU); the browser takes the same formula, with Chrome's CPU summed over
its processes; a fresh process's imports are added.

**What the emulation cannot show.** The cap is on commit, not on RAM shared with an OS and a browser: a real 4 GB
laptop pages where the job would refuse. The rate control holds what the job's own threads send to the disk
(unbuffered I/O, flushes, the page faults of DLLs and mapped files), not the cache's read-ahead or its lazy writer, and
a file read once stays cached. `e2h`'s busy loops hold a thread another wakes for a time slice (`npm ci` took 4
minutes against 20 s), and `e2c` runs one thread at twice a Celeron's speed. No antivirus scans, no heat limit, and the
development machine's link. By the I/O counts below, a cold first read would take 12-81 s more on an old HDD (100
IOPS), which would take a cold browser read past the deadline; that is not measured. A run on a real weak laptop would
settle it (`ROADMAP.md`, other-machines).

Measured under the emulation, five reads one at a time, two and four at once, two rounds: nothing failed and nothing
crawled under 4 GB; four reads at once held 2.1 GB of commit and 1.8 GB of RAM, the PDF layout model 1.0 GB alone, and
8 GB changed no time. One read at a time no step reached its bound on `e4` or `e2c`. Warm, the eMMC cap changed
nothing; a cold first read took 0.1-6.1 s more under it, the browser's 182 MB in 7 900 disk reads the most.
