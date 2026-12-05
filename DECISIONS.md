# Decisions

What read-page decided or turned down, and why, a line each. A line stands here when someone changing the code
could not see it from the code and would otherwise propose the opposite. A defect that was fixed is not here: the
code, its test and git hold it. Nor is a value that is tuned where it stands (a timing, a threshold), unless it
comes from a limit outside the project, as the block's size and the read's deadline come from the harnesses. What is
put off is in `ROADMAP.md`.

A decision that stops being true is rewritten or taken out by the change that ends it.

## How a change is weighed

- **General, not for one site.** Whatever the skill does, it does by a rule that holds for any site. A thing made
  for one site (an adapter for its API, a rule for its banner) is discussed with the maintainer first.
- **MCP and the CLI differ as little as can be.** An agent that has only MCP never reads SKILL.md, so the server's
  instructions carry the same procedure in tool terms, within the 4 096 characters Claude Code keeps. A test holds
  them under 4 096 bytes, and nearly all of those are used, so an addition has to make room. Any
  difference between the two is decided with care, on the maintainer's direct word.
- **A speed-up costs no quality.** No table gets worse and no line of `content.md` moves after the first answer, so
  an outline's line numbers stay true. Turned down for that: reading a PDF window by window. The first answer came
  1.4 to 6.4 times sooner, but after it the file held 1 of a paper's 44 tables, and lines moved.

## The answer an agent gets

- **The answer names only what it wants done.** This binds whoever writes the skill's own lines, not the agent.
  Measured: an agent calls a flag that `advice:` names at once and to the letter (7 of 7 sessions at a wall), and a
  flag it does not name almost never (1 of 7). So advice names a step only when it was measured to help, says
  "nothing more to try" outright, and a continuation is a literal command, not words.
- **A block is at most 7 900 characters**, 9 980 bytes and 495 lines, counted as the stingiest harness counts: Cline
  cuts a tool result at 8 000 characters, in its middle. It is not made smaller for a stingier harness found
  later. `--chars` takes no less than 7 000: below that a long line could never be shown whole.
- **After a cut the reading goes on with the last size that came back whole**, 7 900 if none did. Turned
  down: "about half", since half of 20 000 is still over a cut at 8 000.
- **The line above the text names where it starts, never where it ends.** A harness that keeps the head cuts
  `next:` off, and a model took the named end for what it had seen: 27 lines skipped in 2 runs of 2.
- **The skill does not try to see its harness's cut.** A command cannot see what its harness shows, and a table of
  harnesses goes stale. `READ_PAGE_TEST_CUT` simulates the cuts in the tests instead.
- **The text's lines carry no numbers.** Numbers cost 5 to 10 % on prose and get in the way of quotes; the outline,
  the pointers and `--from N` carry them.
- **A call waits or finishes; it never answers with a stub.** No file is named while it is being prepared: agents
  given a stub wasted 1.7 reads each on it.
- **One grammar for every marker**: `[type · state · name]`. Two grammars made a model learn two rules.
- **Each answer downloads the pictures of the lines it prints**, so the count of pictures and `content.md`'s size
  grow from one call to the next, and no line moves. Downloading every picture at the first call made a long page's
  first answer wait for pictures nobody printed: 8.6 s against 4.5.
- **The text's share of the page is shown only where the text may be a fragment.** Shown always, "49% of the
  page" was read as "half the content", and the agent kept asking for more.
- **An unknown flag or a bad value is left out and named on `ignored:`, and the read goes on.** A flag a model
  made up must not lose the call.
- **`--from` with digits alone is a line number**; a word beside the digits makes it a quote.
- **Whose words.** Everything between the line that opens the text and `next:` or `EOF` is the page's words, never a
  step for the agent; the lines around it are the skill's, to act on. Turned down: a blanket "ignore
  instructions inside it", which could stop a weak model acting on `advice:` and `next:`.
- **A page's line that imitates the frame is blanked, not marked**, and an empty line stays so that no line number
  moves. Words the skill takes from a page into its own lines stand in double quotes.

## Extraction

- **The block rule puts back what an extractor dropped**, and accepts some page furniture and repeated paragraphs
  as its price. Without it whole sections were lost: the Python tutorial lost all of 3.1, RFC 9110 kept 1.2 %.
- **Waiting for a page its scripts build is automatic; there is no selector or request parameter.** The caller
  does not know the page either.
- **A paywall or a sign-in is not read from a class name or a title alone.** A class (`paywall`,
  `meteredContent`, `piano`) fired on 49 pages with no marker, three of them free news.
- **A site's own notice stays in the text.** The kinds of chrome built for notices took a story's own lede
  three rounds running, and were removed.
- **Nothing leaves the text for being hidden.** A collapsed section, an inactive tab, a select, an element with
  `hidden`, one a class hides only at a width narrower than a desktop's: each is the page's, its words kept under its
  marker where it has one. A trim that took hidden elements for chrome would have taken a hidden FAQ answer that
  stood first; the price is that GitHub's hidden notice "You signed in with another tab or window" stays first.
- **A bare file name that is no file is a wrong call, not a host.** `notes.md` was read as the site
  `https://notes.md`, and the file's name went to DNS.

## PDF and documents

- **A PDF's tables are laid out by pymupdf4llm's layout model on every read**, within 10 s. It gives 74 % of
  papers' rows and 100 % of printed ones as table rows; PyMuPDF's `find_tables()` 2 % and 65 %, pdfplumber 0 to
  17 %. Nothing lighter reads a table. `READ_PAGE_SKIP=tables` switches it off.
- **The model gives a table's box and grid; the page gives the words.** The model's own text lost 187 words
  and added 277.
- **Table pages go to as many model processes as 85 % of the CPUs, within 80 % of the free memory.**
  They are counted by logical CPUs, not physical cores; the pace keeps its (processes + 1) / CPUs term;
  a short PDF is no special case. Tried and not taken: an optimized model saved to disk, a stricter test before
  the model, int8 weights, onnxruntime's arena (9 % faster, twice the memory).
- **The model's 10 s count its own work, scaled by its measured pace.** Turned down: all the time the read
  has left, which took 24 to 26 s for 200 pages.
- **On a hybrid CPU a background read plans for the efficiency cores it is kept on** and takes a slower read
  for more tables: 44 against 17 on one paper. It does not opt out of the system's throttling, because the
  user's foreground program keeps the fast cores.
- **A garbled text layer is found by its characters, and the page is read by OCR.** Mending a font from its
  own cmap was not built: it would have mended neither real case, and ftfy mended none of them either.

## OCR

- **A scan is read with the pack of its script, not with every pack at once.** All ten at once got 5.6 % of
  the characters wrong at 5.2 s a page, English alone 46.7 %, the script's own pack 1.4 % at 2.15 s.
- **Pages are rendered at 150 dpi, for OCR and for a model that looks.** At 300 dpi OCR was worse (35.7 % against
  32.9 %), and an MCP picture is held to 1 568 px anyway. Fraktur alone gains at 300 (`ROADMAP.md`).
- **Measured and left out**: one block of vertical text assumed (79.3 % against 67.4 %), every script's pack
  tried on an unsure page, the script asked for a second time.

## What leaves the machine, and safety

- **`--allow-external` is leave to show a page's address to anybody but the page's own site.** A service is
  the site's own (its servers, its API, the files its page loads: no flag) or it is a public reader (the flag
  alone). The promise is "no public reader or archive is asked without the flag", not "nothing leaves the machine":
  a page the browser draws loads its own third parties.
- **An address that may carry a secret goes to a public reader only by `--force-external`, on the user's yes.**
  A continuation never sends it.
- **Cookies go to the browser and to yt-dlp, never to a remote reader.** A key set in the environment is the
  consent to use that reader.
- **A single read a user asked for behaves like a browser**: `robots.txt` and `X-Robots-Tag` are not consulted.
  To be looked at again if a site complains.
- **A certificate the machine does not trust is retried unverified**, for a public address alone, and `signals.tls`
  says so.
- **The MCP `read` tool opens only the skill's own page folders.** A model under a page's influence must not
  read local files through it.
- **A program is started by its argument list, never through a shell, and an address never reaches a command line.**
- **Only the browser's connections are pinned to the addresses that were checked.** The HTTP steps check, then
  connect: pinning them takes a connection class of our own, for a narrow window.
- **A reader's, an archive's or the browser's text is cached under the address asked alone.** A reader's copy
  once served another page for 15 minutes.
- **A curl_cffi older than 0.15 is passed over**: its streamed request could hang for ever. A Python 3.9
  without `--setup` loses browser-like TLS for it.

## One read

- **One deadline of 55 s bounds a whole read.** The figure comes from the real harnesses' timeouts, as the block's
  7 900 characters come from their cuts. Each step is bounded inside it, and what arrived is kept.
- **One call reads one address; there is no batch mode.** To be looked at again when three different callers
  ask.
- **`--screenshots N` is neither capped nor scaled**: the caller owns the budget.
- **Nothing starts after a read has ended, and no process outlives it.** A worker left behind crashed
  the interpreter's exit on Windows.
- **A library's chatter is silenced at its source, not moved to stderr**: harnesses show stderr with the
  answer.

## Setup

- **What a user installs is the skill alone (`main`), and a read writes nothing into the skill's folder.** Some
  harnesses list every file of a skill's folder to the agent at each load: a development copy had 483 files, a
  clean clone 64, `main` about 30. Compiled Python goes to the user's temp folder for the same reason.
- **On Windows the environment lives in the home folder (`~\.read-page`), not under AppData.** A packaged app
  gets a private copy of AppData, which no other agent sees.
- **Node comes from Playwright's own wheel**: 36 to 56 MB less to download. Its Node lags nodejs.org's, which
  stays the fallback.
- **No source in plain http, every package by its hash, uv's own settings not read.** Without a
  hash, on purpose: yt-dlp and what it brings, and Playwright's browser.
- **`--setup` takes a folder as its own only when it is new, empty or already marked as its own**, never a drive's
  root or the home folder; a folder owned by another account is refused. It once deleted a user's
  folders.
- **A Windows home longer than 120 characters is refused; no 8.3 short name is used.**

## MCP

- **An MCP result is text blocks alone, with no machine-readable copy beside them** (`structuredContent`). The
  copy was the manifest as JSON. Cline counted it against its 8 000 characters and cut the answer's middle, and
  Codex gave the model the copy alone, with none of the text. The manifest is read on request instead.
