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
  1.4 to 6.4 times sooner, but after it the file held 1 of a paper's 44 tables, lines moved, and a read to the end
  took 2 to 4 times as long, each continuation starting the layout model again (`docs/documents.md`). Turned down the
  same way: trafilatura's `fast` mode, which kept 16 % of a Japanese novel and changed which text won on 4 of 38
  pages where defuddle was weak, for tens of milliseconds; and cleaning a page before defuddle reads it, which lost
  26 % of a New York Times article for 9 % fewer bytes.

## The answer an agent gets

- **The answer names only what it wants done.** This binds whoever writes the skill's own lines, not the agent.
  Measured: an agent calls a flag that `advice:` names at once and to the letter (7 of 7 sessions at a wall), and a
  flag it does not name almost never (1 of 7). So advice names a step only when it was measured to help, says
  "nothing more to try" outright, and a continuation is a literal command, not words.
- **A block is at most 7 900 characters**, 9 980 bytes and 495 lines, counted as the stingiest harness counts: Cline
  cuts a tool result at 8 000 characters, in its middle. It is not made smaller for a stingier harness found
  later. `--chars` takes no less than 7 000: below that a long line could never be shown whole. A bigger block was
  measured and not taken: a question took 1.38 calls at 9.5 KB and 1.35 at 24 KB, for about 2.4 times the tokens.
- **After a cut the reading goes on with the last size that came back whole**, 7 900 if none did. Turned
  down: "about half", since half of 20 000 is still over a cut at 8 000. Measured on a small model: "about half"
  took 11 to 20 calls where the rule takes 10 or 11; told to read on at 20 000 and to try 28 000 once under a cut
  at 24 000 characters, 6 runs of 6 read a page of 1 786 lines whole, 5 of them going on at 20 000 after the cut
  and the sixth after filling the gap at 7 900.
- **The line above the text names where it starts, never where it ends.** A harness that keeps the head cuts
  `next:` off, and a model took the named end for what it had seen: 27 lines skipped in 2 runs of 2.
- **The skill does not try to see its harness's cut.** A command cannot see what its harness shows, and a table of
  harnesses goes stale. `READ_PAGE_TEST_CUT` simulates the cuts in the tests instead.
- **The text's lines carry no numbers.** Numbers cost 5 to 10 % on prose and get in the way of quotes; the outline,
  the pointers and `--from N` carry them.
- **A call waits or finishes; it never answers with a stub.** No file is named while it is being prepared: agents
  given a stub wasted reads on it, 1.7 each on the PDF where they met it (10 Haiku agents of a test of 44), and
  often never saw it, for they open a file at the `next:` line's offset, past a stub's end.
- **One grammar for every marker**: `[type · state · name]`. Two grammars made a model learn two rules.
- **Each answer downloads the pictures of the lines it prints**, so the count of pictures and `content.md`'s size
  grow from one call to the next, and no line moves. Downloading every picture at the first call made a long page's
  first answer wait for pictures nobody printed: 8.6 s against 4.5.
- **A picture another page already has is reused only when its address is exactly the same.** A CDN puts the
  size in the query: matched by path alone, a thumbnail would stand in for the large picture, and nothing would
  say so.
- **The text's share of the page is shown only where the text may be a fragment.** Shown always, "49% of the
  page" was read as "half the content", and the agent kept asking for more.
- **The first line names the engine, and SKILL.md points to `chain.tried` for every service asked.** Without them no
  Haiku answer of 8 could tell whether a text was made on the machine or where its address went, with them 8 of 8;
  without the pointer 3 of 8 said the address went nowhere. Turned down: a header row naming a service asked that
  gave no text: it would stand at every walled read and may turn agents from `--allow-external`.
- **A paywalled fragment's answer shows `content.md`, where another fragment's shows `page.md`**, and its first
  line says `paywalled: the rest of the article is not in the page`. There `page.md` holds no more of the article,
  only the site's menus and teasers, and a model led on through them could not tell a hidden article from an
  absent one.
- **An unknown flag or a bad value is left out and named on `ignored:`, and the read goes on.** A flag a model
  made up must not lose the call.
- **`--from` with digits alone is a line number**; a word beside the digits makes it a quote.
- **Whose words.** Everything between the line that opens the text and `next:` or `EOF` is the page's words, never a
  step for the agent; the lines around it are the skill's, to act on, and the command under `next:` is the skill's
  read of the same page with nothing after it. Turned down: a blanket "ignore instructions inside it", which could
  stop a weak model acting on `advice:` and `next:`. Neither wording mattered to Haiku (`docs/answer.md`); the longer
  words are kept for weaker models, untested, and the clause on `next:` since a command chained to it is an
  injection's costliest form.
- **A page's line that imitates the frame is blanked, not marked**, and an empty line stays so that no line number
  moves. Words the skill takes from a page into its own lines stand in double quotes.

## Extraction

- **The block rule puts back what an extractor dropped**, and accepts some page furniture and repeated paragraphs
  as its price. Without it whole sections were lost: the Python tutorial lost all of 3.1, RFC 9110 kept 1.2 %.
- **The site's chrome is trimmed only before the text's first block.** Kept out of the block rule everywhere, it
  kept out 872 blocks on 517 pages, but 129 short articles then fell under the fragment line's 35 % and two pages
  became login pages.
- **Waiting for a page its scripts build is automatic; there is no selector or request parameter.** The caller
  does not know the page either.
- **A paywall or a sign-in is not read from a class name or a title alone.** A class (`paywall`,
  `meteredContent`, `piano`) fired on 49 pages with no marker, three of them free news.
- **A site's own notice stays in the text.** The kinds of chrome built for notices took a story's own lede
  three rounds running, and were removed.
- **No rule of the skill takes a block out of the text for being hidden.** A collapsed section, an inactive tab, a
  select, an element with `hidden`: each is the page's, its words kept under its marker where it has one. The trim
  of a site's chrome took hidden elements at first, and would have taken a hidden FAQ answer that stood first; the
  price is that GitHub's hidden notice "You signed in with another tab or window" stays first. An extractor may
  still drop what a page hides. Of a block's two copies for two widths, the one a desktop hides stays hidden:
  shown, it came twice.
- **A bare file name that is no file is a wrong call, not a host.** `notes.md` was read as the site
  `https://notes.md`, and the file's name went to DNS.

## PDF and documents

- **A PDF's tables are laid out by pymupdf4llm's layout model on every read**, within 10 s. It gives 74 % of
  papers' rows and 100 % of printed ones as table rows; PyMuPDF's `find_tables()` 2 % and 65 %, pdfplumber 0 to
  17 %. Nothing lighter reads a table. `READ_PAGE_SKIP=tables` switches it off.
- **The model gives a table's box and grid; the page gives the words.** The model's own text lost 187 words
  and added 277, and `find_tables()` with the model switched on gave scrambled cells.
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
- **`--setup` installs neither markitdown nor pandoc; the skill's own readers read EPUB, ODT, ODS, ODP and RTF.**
  markitdown read no EPUB better than they do and cost 16 packages and 74 MB. pandoc cost 41 MB of the download
  and 226 MB on disk on Windows, and on 52 files it lost endnotes, chapter headings, tables and every non-Latin
  RTF. A machine's own pandoc, then its markitdown, stay the last resort for an office file the readers give
  nothing for.

## OCR

- **A scan is read with the pack of its script, not with every pack at once.** All ten at once got 5.6 % of
  the characters wrong at 5.2 s a page, English alone 46.7 %, the script's own pack 1.4 % at 2.15 s.
- **Pages are rendered at 150 dpi, for OCR and for a model that looks.** At 300 dpi OCR was worse (35.7 % against
  32.9 %), and an MCP picture is held to 1 568 px anyway. Fraktur alone gains at 300 (`ROADMAP.md`).
- **Measured and left out**: one block of vertical text assumed (79.3 % against 67.4 %), every script's pack
  tried on an unsure page, the script asked for a second time.
- **`--setup` fetches the packs of the ten languages with the most web text and of four scripts English reads
  as nothing**, then the vertical packs, Fraktur's and those of the user's own languages. The ten are counted by
  Common Crawl's pages, with Korean in place of Italian: English reads an Italian page with 1.3 % of the
  characters wrong, and a Korean one not at all. The four are Arabic, Greek, Thai and Hebrew, by their share of
  the web times what their pack saves: above every Latin-script language left out, and above Hindi.
- **The packs are tessdata_fast's.** On 60 readings it got 0.19 % of a clean page's characters wrong, where
  tessdata_best got 0.48 % and the standard tessdata 1.71 %; a poor scan read the same with all three. It took
  0.21 s a picture against 0.61 and 0.45, and English with Russian is 8 MB against 31 and 43.

## Video

- **A video is read through its subtitles alone.** No local speech recognition: where a platform has an automatic
  track, Whisper small was no better (8.9 % of the words wrong for the automatic track, 10.9 % for Whisper small,
  on 43 clips), and it would add 287 to 345 MB to `--setup`. No OCR of a video's frames: a few dozen slide words a
  lecture, half of them noise. No index of a video and no raw stream: the caller searches the transcript.

## What leaves the machine, and safety

- **`--allow-external` is leave to show a page's address to anybody but the page's own site.** A service is
  the site's own (its servers, its API, the files its page loads: no flag) or it is a public reader (the flag
  alone). The promise is "no public reader or archive is asked without the flag", not "nothing leaves the machine":
  a page the browser draws loads its own third parties. No third kind: while X's posts were read through fxtwitter
  without the flag, under an engine name that the skill's words counted among those that "ran on this machine",
  16 of 16 answers of a small model, asked whether a third party had got the address, said that none had;
  fxtwitter is a reader behind the flag now. Turned down: a variable that grants the flag for unattended use.
  Forgetting the flag is safe and costs one call.
- **An address that may carry a secret goes to a public reader only by `--force-external`, on the user's yes.**
  A continuation never sends it. A long content hash in a static file's name is taken for a secret too: a hash and
  a capability token look alike, and such a file needs no reader.
- **Cookies go to the browser and to yt-dlp, never to a remote reader**, and none is taken from the user's own
  browser or profile: the skill's own jar is all. A key set in the environment is the consent to use that reader,
  and no count of its credits is kept: README has each reader's price. A reader that wants a key is never asked
  without one, and no account is made for the user: Firecrawl's keyless mode is capped by address and was refused
  where it was tried.
- **A read presents itself as a browser and goes no further against a site's protection.** curl_cffi's browser
  TLS and a real Chrome driven by Patchright are the whole of it. Turned down: engines that spoof a fingerprint and
  stealth frameworks, which exist to defeat protections. No captcha is solved, by a model or otherwise. A wall gets
  an honest status and a legitimate way on: a public reader, the archive, the site's own API, the user's browser.
- **A browser's TLS fingerprint goes with that browser's own headers, and a few real profiles are tried in turn;
  none is invented.** `firefox155` with the skill's own User-Agent got 403 on npm and Medium, and 200 with its
  own headers. Sites refuse the freshest profile first: npm answered 403 to `chrome` and 200 to `chrome124`. The
  browser is no stronger rung above this client: Cloudflare detects a headless Chrome whatever its patches, and
  lets the TLS client through with no JavaScript.
- **A paid reader that met the page's wall ends the paid part, and no reader is asked twice in a read.** The next
  paid reader meets the same wall: Exa and Tavily never gave text where Firecrawl and the free Jina did not, and
  Amazon's wall cost three credits. An error costs a credit too.
- **The browser has no list of ad or tracker hosts, and no read goes through a filtering DNS.** A list of 189 000
  names refused 341 requests on 34 of 67 pages, and no read got faster: p50 7.48 s without it, 7.79 s with it. A
  third party's DNS would see every host that is read.
- **A single read a user asked for behaves like a browser**: `robots.txt` and `X-Robots-Tag` are not consulted.
  To be looked at again if a site complains.
- **A certificate the machine does not trust is retried unverified**, for a public address alone, and `signals.tls`
  says so.
- **The MCP `read` tool opens only the skill's own page folders.** A model under a page's influence must not
  read local files through it.
- **A program is started by its argument list, never through a shell, and an address never reaches a command line.**
- **Only the browser's connections are pinned to the addresses that were checked.** The HTTP steps check, then
  connect: pinning them takes a connection class of our own, for a narrow window.
- **`references/` names no switch that takes a guard down.** Of `READ_PAGE_SKIP`'s values a user's file names
  `env`, `update` and `tables`. `netguard`, `playwright` and an engine's name are for the tests and for finding a
  fault, and stand in `docs/` alone: what a file read by agents names, an agent at a wall may try.
- **A reader's, an archive's or the browser's text is cached under the address asked alone.** A reader's copy
  once served another page for 15 minutes.
- **A curl_cffi older than 0.15 is passed over**: its streamed request could hang for ever. A Python 3.9
  without `--setup` loses browser-like TLS for it. Turned down: a request without streaming, which keeps nothing of
  a slow or broken transfer, holds up to 250 MB and cannot `--download`; and an executor of the skill's own, which
  the library takes only through a private attribute.

## One read

- **One deadline of 55 s bounds a whole read.** The figure comes from the real harnesses' timeouts, as the block's
  7 900 characters come from their cuts. Each step is bounded inside it, and what arrived is kept. A step's bound
  is a fuse against a stuck tool, sized for a weak laptop's p99 (a weak laptop taken at 4 times an i7-12700K), so
  that a fuse fires about as often for every kind of step. Turned down: bounds planned for p90, which cut the long
  steps (the browser, extraction) and gave the network too much.
- **`--download` lifts the limits of size and time** (`references/answer.md` has them): the caller has said what
  to fetch, and what an agent chooses to pull is not the skill's to cap.
- **The browser's text replaces the HTTP text only when the HTTP text was why the browser ran; length decides
  nothing else.** Of 39 pages that read well over HTTP and were rendered again, "the longer wins" chose wrong on 3
  of the 6 that really differed, and right on 5 bot checks only because a check page is short. Turned down with
  it: sending more pages to the browser. Of 26 script-heavy pages read both ways the browser added half as much
  again on 4, lost text on 2 and changed nothing on 20; `--alternate` is for those.
- **One call reads one address; there is no batch mode.** Ten pages in one answer are 60 to 70 thousand tokens or
  a cut; read in turn they take the sum, 26 s for ten against 3 to 5 s for ten calls side by side; and the third
  link often settles the question. Nor is a site's section read by its sitemap: that is crawling, another product.
  To be looked at again when three different callers ask.
- **`--screenshots N` is neither capped nor scaled**: the caller owns the budget, and no screenshot is taken
  unless the caller asks for one. The page is scrolled screen by screen, with no full-page clip: the clip took 10
  to 49 s a tile on long pages, gave no tile on some, and caught the second and third tiles blank on 9 of 12
  pages, their pictures not loaded. A tile is not cropped to the text's
  column, though it would cost 30 to 40 % fewer tokens: it would be the skill's version of the page. It is PNG or
  JPEG, which every model's host reads; WebP lossless was 8 to 12 times smaller on a text tile.
- **Nothing of a read starts after it has ended, and none of its workers outlives it.** A worker left behind
  crashed the interpreter's exit on Windows. One thing is started on purpose and not waited for: the look for a
  newer yt-dlp, by a video read, every three days, in a process of its own.
- **Nothing is kept warm between reads**: no browser started beside every read or held by the MCP server, no
  memory of the hosts that needed one, no worker shared by reads. A browser beside every read took the reads that
  needed none from 5.5 to 11.9 s on a weak laptop. Kept warm, a read's processes would save 0.5 to 3.7 s of it
  there and 0.3 to 1 s on a fast machine, most of it on browser reads, for 200 to 300 MB a browser holds idle in
  every client, a difference between MCP and the CLI, and a process that has to survive its harness's pipes and
  kills. The MCP server's one spare Python process, used once, is the whole of it.
- **A library's chatter is silenced at its source, not moved to stderr**: harnesses show stderr with the
  answer.
- **Two rules of read-url, the skill this one replaced, are not carried, on purpose.** "Three services in a row
  blocked: stop" belonged to an agent that walked the services itself: one command walks them now, and its status
  says when to stop, so the agent counts nothing. "First a fetch tool you already have" is turned round: the
  skill is used whenever the answer depends on a page not yet read, for a harness's own fetch gives no proof of
  what it obtained.

## Setup

- **What a user installs is the skill alone (`main`), and a read writes nothing into the skill's folder.** Some
  harnesses list every file of a skill's folder to the agent at each load: a development copy had 483 files, a
  clean clone 64, `main` about 30. Compiled Python goes to the user's temp folder for the same reason. The engine's
  modules are not merged into one file for it: no agent in 44 sessions called anything but `readpage.py`, and one
  file would save some 500 tokens of a listing. `README.md` is whole there: `main` is the repository's front page.
  It names the suites and carries no counts of their checks: each change of a test changed README with them, and
  so `main`.
- **`dev` holds all of the work, marketing with it** (`marketing/`: the cases that sell, the comparison with other
  readers, the prompt of a marketer's session). It is part of the work as any other, and none of it reaches `main`.
  Turned down: keeping it in a private folder, a second home for the project's papers with no history and no
  backup. Outside git stay only what is personal and bulky data that can be made again, as the corpora and the
  saved pages.
- **Better that no package is shipped inside the skill: what is needed is added to `--setup`. A compromise may be
  weighed case by case.** `--setup` fetches each from its own source under its own licence
  (html2text is GPL-3.0+, PyMuPDF and pymupdf4llm AGPL-3.0). Shipped inside, they would make the project their
  distributor, need a wheel for every OS, CPU and Python, about 0.5 GB in all, and wait for the project's releases
  with their security fixes.
- **The environment is a Python of the skill's own, and a read re-runs itself under it.** Not a venv of the
  caller's Python: the pinned engines need 3.11 or newer, and a venv dies with its base. Not the environment's
  packages put on `sys.path`: the caller's packages and the modules already imported would mix with them. The
  machine's own Python 3.11+ is the fallback where the download fails.
- **`--setup` fetches a browser of its own even where Chrome or Edge is installed**, 120 MB: the same engine on
  every machine, and its headless shell renders a text sooner than a full Chrome (6.4 against 13.2 s on a weak
  laptop).
- **On Windows the environment lives in the home folder (`~\.read-page`), not under AppData.** A packaged app
  gets a private copy of AppData, which no other agent sees.
- **Node comes from Playwright's own wheel**: 33 to 53 MB less to download. Its Node lags nodejs.org's, which
  stays the fallback, and the way back if a security fix that matters to what this Node runs (defuddle on fetched
  HTML, yt-dlp's solver) is ever months late.
- **No source in plain http, every package by a hash the skill carries, uv's own settings not read.** Two things
  are not pinned, on purpose. yt-dlp with what it brings: sites change under it from week to week, so `--setup`,
  and a video read every three days, take the newest release that has been out three days, each file held to the
  hash pypi.org publishes. And Playwright's browser, held by TLS and its size.
- **`--setup` takes a folder as its own only when it is new, empty or already marked as its own**, never a drive's
  root or the home folder; a folder owned by another account is refused. It once deleted a user's
  folders.
- **A Windows home longer than 120 characters is refused; no 8.3 short name stands in for it.**

## MCP

- **An MCP result is text blocks alone, with no machine-readable copy beside them** (`structuredContent`). The
  copy was the manifest as JSON. Cline counted it against its 8 000 characters and cut the answer's middle, and
  Codex gave the model the copy alone, with none of the text. The manifest is read on request instead.
- **Each MCP call reads in a child process of its own, never in a thread of the server**, four calls at a time.
  `redirect_stdout` holds for a whole process: two reads in one process caught each other's manifest.
- **Two tools, `read_url` and `read`, and no third.** `search`, `screenshot` and `click` belong to a tool that
  drives a browser, not to a reader, and the privacy rules here do not cover them.
- **Pictures go as `image` blocks; audio, video and other files as text with a path.** An `image` block is the
  one media type most clients show: `audio` is rarely shown, a `resource` blob is seldom decoded, a
  `resource_link` is not rendered, and video has no block type. `READ_PAGE_MCP_MEDIA=audio` sends audio as a
  block.
