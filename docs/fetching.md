# Fetching: the HTTP tiers, the browser, the readers and the site adapters

Read this before changing how a page is fetched: an HTTP tier, its TLS fingerprints or its redirects, the browser
and its guard, the rescue tiers, the public readers, a site adapter, the archive or the screenshots. What an agent
is told of the same engines is in `references/engines.md`; every step's time bound is in `docs/deadline.md`; how a
page's bytes become characters, and how an address goes out, is in `docs/languages.md`. The code is
`scripts/readpage.py` unless another file is named.

## The HTTP tiers

A read fetches a page through the first of three channels that is installed:

- **`curl_cffi`**: HTTP with a pinned browser fingerprint, TLS and HTTP/2 (below); it decompresses gzip and br.
- **The system's `curl`**: the same without the fingerprint. It is given `--compressed`, because curl does not
  decode a body it did not ask to be compressed. Every internal host goes this way.
- **`urllib`** (the standard library): the last channel, when neither of the two is there, with the same redirect
  checks and bounds.

An internal host never goes to a third party and never gets TLS impersonation: plain curl fails fast there, and a
fingerprint is pointless (`_fetch_once`, `host_is_private`). A certificate the machine does not trust is tried once
more unverified, for a public address alone, and `signals.tls` says so.

## TLS fingerprints

`curl_cffi` ships a fixed fingerprint per browser version, and sites keep **allowlists**, so the question is not how
to randomise but which real versions still pass. Measured over 14 sites (npm, medium, reddit, x, glassdoor, indeed,
amazon, booking, zillow, walmart, tiktok, instagram, cloudflare docs, pypi), a 200 counted as passed:

| fingerprint | passes | notes |
|---|---|---|
| `chrome151` | 12/14 | npm and medium ok; amazon and booking refuse |
| `safari184` | 12/14 | the same 12, a different TLS family |
| `chrome124` | 10/14 | old but still accepted by npm and medium |
| `firefox135` | 9/14 | amazon passes only with Firefox 135-147 |
| `firefox155` | 11/14 | fails glassdoor and amazon |
| `chrome136`-`chrome152` but 151, `edge101` | 8-9/14 | rejected by npm and medium |
| `chrome` (alias of the newest) | 1/14 | the freshest profile is the first one blocked |

**The rotation** (`IMPERSONATIONS`, `impersonations()`): `chrome151 -> firefox135 -> safari184 -> chrome124`, and on
macOS `IMPERSONATIONS_MAC`: `safari184 -> chrome151_macos -> firefox135 -> chrome124`. The list is filtered at run
time against the targets this `curl_cffi` build has, so an old build degrades to `chrome124`, `chrome120` instead of
crashing.

- A read tries at most two fingerprints (`HTTP_ATTEMPTS`), and a third only when both answered a plain 403. The
  next one is tried only after a refused 4xx, any 4xx but 404 and 410 (`refused_fingerprint`). The list's fourth
  entry stands in where the build lacks one of the first three.
- One attempt is enough on 12 of the 14 sites; two add amazon.
- A timeout ends the rotation: a dead host will not answer another fingerprint either.
- When every fingerprint was refused, plain `curl` gets one try: Hacker News answers 419 to a browser's handshake
  and the page to curl.

Two rules, from the measurement and from the curl_cffi FAQ:

- **No invented fingerprint, and more than one real one.** Fingerprints are fixed per browser version, and an
  invented one is a signal. Sites add rules against the freshest Chrome profile: npm answered 403 to
  `impersonate="chrome"` and 200 to `chrome124`, `chrome120` and `safari17_0`. So the client walks a few pinned
  versions on a refused 4xx instead of giving up, then tries plain curl once.
- **No bot User-Agent beside a browser handshake.** `firefox155` with the skill's User-Agent got 403 on npm and
  medium; the same fingerprint with its own headers got 200. The `curl_cffi` tier therefore sends only `Accept`
  (`ACCEPT`, `text/markdown` first) and lets the impersonation own the rest; the honest `UA` stays on the
  plain-curl path and on picture requests.

**An old `curl_cffi`.** One older than 0.15 (`CFFI_STREAMS_FROM`) is passed over altogether: its streamed request could
wait for itself and hold the read for good. In 0.12 to 0.14 a streamed request whose transfer has already ended runs
its clean-up at once in the caller's thread, and the clean-up waits for the headers, which only that thread marks
afterwards (one hang in 45 runs of `tests/sources.py` under 0.13, and CI's job on Python 3.9, whose newest is 0.13).
Turned down in its place: a request without streaming, which keeps nothing of a slow or broken transfer, holds up to
250 MB and cannot `--download`; and an executor of the skill's own, which the library takes only through a private
attribute. The HTTP step then reads as with `curl` alone, and `--caps` and the answer's `improve:` say why. 0.15 needs
Python 3.10; `--setup` installs 0.17. The version is the metadata's beside the package the read imports
(`dist_version`): a `.dist-info`'s name, an `.egg-info`'s, the `Version` of one whose name has none, the lower where
two stand there. One whose version none of that tells is passed over too, named "(its version unknown)"
(`CFFI_UNKNOWN`).

## Redirects

All three HTTP tiers follow redirects **by hand** (curl_cffi with `allow_redirects=False`, curl without `-L`, urllib
with `_NoRedirect`), up to 8 hops
(`MAX_REDIRECTS`), so that `hop_refused()` can stop every hop that is not http(s), or that would take a public page
into the local network (`host_is_private()`: the host literal, an internal name, or the addresses the name resolves
to). curl also gets `--proto =http,https --proto-redir =http,https`. How a redirect's `Location` bytes go on is in
`docs/languages.md`.

## The browser

Two rules shape what the browser is for:

- **A browser is not asked to be "better than curl".** Headless Chrome is detected by Cloudflare even with patched
  fingerprints (every variant tested); a TLS-impersonating HTTP client passes the same page without any JavaScript.
  The two are separate instruments, not one ladder.
- **A 404 is data.** The browser also exposes the status, which a text-only pipeline does not.

### Which browser (`browsers()`)

Browsers are looked for in the registry's and the known install folders on Windows, in `/Applications` on macOS, on
`PATH` and among snap and flatpak builds on Linux, then in Playwright's own download (`PLAYWRIGHT_BROWSERS_PATH`
and Playwright's default folders). A program is listed once, and only when it is on disk. `READ_PAGE_CHROME`, a path
to a browser's program, goes first. Then, in the order `browsers()` lists them, which is the order a render with
screenshots tries them (a text-only render's order is below the table):

| Browser | How it is started |
|---|---|
| Chrome, Edge (stable) | `channel=chrome`, `channel=msedge` |
| Brave, Vivaldi, Opera, Opera GX (Windows), Yandex; a Chromium (macOS, Linux); snap and flatpak builds (Linux) | `executable_path` |
| Chrome and Edge beta, dev and canary (Windows' `Chrome SxS` and `Edge SxS` folders hold the canaries; macOS has Chrome's beta and canary) | `channel=chrome-beta` and the like |
| Playwright's or Patchright's bundled Chromium; on macOS Playwright's WebKit (`playwright install webkit`, `pw.webkit`), which stands before that Chromium: a download folder's names are read in reverse order (a defect: `ROADMAP.md`, pick-rule-and-small-fixes) | `executable_path` |
| Playwright's `chromium-headless-shell` (`--setup` installs it) | `executable_path` |
| Firefox, Safari | not used: no DOM dump in headless |

The read uses **one** browser, the first of its order, and tries another only when the first fails to start, at most
`BROWSER_TRIES` of them: a page one Chromium cannot render, another cannot either. One budget of **20 s**
(`BROWSER_TIMEOUT_MS`) from the start of the load covers loading and settling; the browser step around it is bounded
in `docs/deadline.md`.

A text-only render (no `--screenshots`) loads no pictures, media or fonts, and is the one that takes the headless
shell first: on the 67 sites below the shell read the same text and met the same walls as Chrome, at p50 4.6 s against
5.2 on a fast machine, and 6.4 against 13.2 on an emulated Celeron (faster on all 36 pages measured there). A
screenshot render keeps the table's order: a full Chrome (or Edge) in a 1280x784 window with reduced motion.

A browser read's `page.md` is html2text's Markdown of the **visible** DOM (`checkVisibility`): headings, links,
pictures, tables and code survive, and what the page hides stays out, but for what its main content folds away: tab
panels, `<details>`, collapsed regions (`docs/tabs.md` has their markers). The browser closes in its own thread while
the text is extracted.

Without Playwright or Patchright, or with `READ_PAGE_SKIP=playwright`, Chrome's own `--dump-dom` reads the page (15 s,
`--virtual-time-budget=8000`, a throwaway `--user-data-dir`).

### When a page is done (`scripts/settle.py`)

Waiting is automatic, and there is no selector, wait or request parameter: the caller does not know the page either.

The rule was measured on 67 sites (single-page apps, walls, heavy news and shop pages), on a fast machine and on an
emulated Celeron: each load was watched for 20-25 s, and the text at each candidate rule's stop was compared with the
text at the end. Done means, after DOMContentLoaded:

- **settled**: the text is not empty and unchanged for 1 s, nothing (XHR, fetch, document, **script**) has been in
  flight for 1 s in a row, and the mount node (`#app`, `#root`, `#__next`, `main`, ...) is neither empty nor a
  "Loading..." placeholder;
- **busy**: the text unchanged for 2 s, whatever is in flight: analytics that never end;
- **error page**: status 400 or more, unchanged and quiet for 1.5 s, no challenge script running (a 403 wall is let
  go in 1.5 s instead of 12);
- **empty**: no text 3 s after DOMContentLoaded, quiet, and no empty mount node waiting to be filled.

A poll that comes more than 0.5 s after the one before means the page's scripts held the probe: that pause is work,
not quiet. Two things the measurement showed: scripts in flight must count (Steam, AliExpress and Rutube fetch their
data right after a burst of scripts), and quiet must be a window, not one poll (rbc.ru answers 401 and fills the page
3 s later). A rule of 0.5 s of quiet that ignored scripts in flight and took one quiet poll for quiet lost text on 8
of the 67 sites. On a weak laptop Steam's polls came 3.7 s apart, and VK filled its page 12 s after DOMContentLoaded.

The rule lets go at p50 5.4 s from the launch (p90 8.9) on a fast machine and lost no text on the 67 sites. On the
emulated Celeron it lost 3 of 67: a bot check that loops, Airbnb still growing at 20 s, gosuslugi.ru.

### When the browser runs

- **It starts with the read only when it will surely be needed**: a `#/` route, `--screenshots`, `--alternate`. For a
  shell or a wall it starts right after HTTP, beside the extraction: under 300 visible characters with three scripts
  or more; under 300 with one script, not a 404, a 410 or a 5xx (crates.io, AliExpress and Telegram had waited
  0.6-1.2 s on a fast machine and 2.4-3.4 s on a weak laptop for three extractors to find nothing); an empty mount
  node or a "Loading..." placeholder; a wall with under 400 characters. readability and trafilatura then wait for its
  page to open, at most 3 s (`LAUNCH_WAIT`), so on a weak laptop they take the CPU while the page loads, not while
  Chrome starts. It is not started for every read (Nothing kept warm between reads, below): on a fast
  machine that would save 0.7 s.
- **Nor does it start beside readability and trafilatura** when defuddle's text is weak: those extractors rescue the
  page 70 % of the time, so the browser would start for nothing.
- **A 404, a 410 or a 5xx does not go to the browser**: it gets the same answer. A wall's challenge is the exception.
- **A challenge's header with no body at all** (AWS WAF's `x-amzn-waf-action: challenge`, HTTP 202, 0 bytes, to a
  client that does not ask for HTML first) goes to the browser before any reader. The browser asks for HTML, gets the
  challenge's script and passes it; its cookies are stored, the server is asked again, and an answer that is no
  challenge is read as any answer is: EUR-Lex's PDFs by this machine's own engines, not a reader's copy
  (`signals.browser_step`). Where the server still challenges the skill's requests, the browser's page is the text to
  weigh, and a reader is asked after that, as for any wall.
- **Which HTTP texts go to the browser.** A `#/` or `#!` route always (the server never sees it). A page whose HTTP
  text is weak *and* that has a script, an empty mount node or a wall: a page without any of them cannot change in a
  browser (4 of 22 browser runs in measurements were such pages). A page of under 200 words (`THIN_APP_WORDS`) that
  carries 40 KB or more (`THIN_APP_STATE`) of data for its own scripts - an inline script that is JSON, or one filling
  `__NEXT_DATA__`, `__NUXT__`, `__INITIAL_STATE__`... - is an app with a teaser and goes too (`shipped_state`). Of 168
  HTML pages measured, four were such and had seen no browser: it gave 30, 9 and 5 times the text on three
  (soundcloud 50 -> 1 526 words, aliexpress 79 -> 818, ivi 163 -> 894; 7-11 s a read instead of 1-5) and the same
  text on one (a GitHub issue, +3.5 s).
- **No wider rule held.** Of 26 more script-heavy pages under 2 000 words, read both ways, the browser added half as
  much again on four (bilibili, vc.ru, Yahoo Finance, Airbnb), lost text on two (meduza, notion.com/templates) and
  changed nothing on twenty. Those are what `--alternate` is for, when the text looks thinner than the page.
- **Which text wins.** The browser's text replaces the HTTP text only when the HTTP text was the reason it ran, and
  not when it is a wall the HTTP text was not, or has fewer words. Length decides nothing else. 39 pages that read
  well over HTTP were rendered again: 28 (72 %) gave the same extracted text, though in 16 of them the visible text
  differed (menus, navigation), so a sameness check compares the extracted text; 5 (13 %) were a bot check or nothing
  in the browser where curl_cffi had the text (openai, apnews, goodreads, pubmed, medium); 6 (15 %) differed - three
  live feeds that changed between the two fetches (bbc, arstechnica, pikabu), and three where the longer text was the
  worse one (lib.ru's list items run together, fastapi with more navigation links, anthropic.com/research a list of
  picture captions). So "longer wins" chose wrong in 3 of the 6 real differences, and right on the bot checks only
  because a check page is short.

### Headless, and nothing of the user's

Every launch is headless, in a fresh context, with no user profile: the skill never drives the user's own browser,
never reads its bookmarks, history or passwords, and never opens a window. The only state carried in is the
per-site cookie jar the skill stored itself (`COOKIE_TTL`, 6 hours; `READ_PAGE_COOKIE_HOURS` sets 2-24), which
`--clear-cookies` drops.

**One page, one fresh browser context.** Reusing a tab after a challenge page leaks state (`Execution context was
destroyed`); reusing the process is fine and costs 17 ms per context.

A snap- or flatpak-confined build is detected by its path. Launching a snap needs snapd and AppArmor, which a
container (and therefore CI) does not have: that is a packaging question, not a UI one.

### Nothing kept warm between reads

Each read starts its browser, its defuddle worker and its guard afresh, and none is held between reads, by the CLI or
by the MCP server; the one warm thing is the MCP server's spare Python process
(`readpage.py --serve-once`, `docs/mcp.md`). What a warm process would save, measured as the median of 5-7 runs, on
the development machine and on the emulated Celeron (`docs/deadline.md`, A weak laptop):

| What | Development machine | Emulated Celeron |
|---|---|---|
| Python with readpage's imports and curl_cffi | 0.28 s | 0.55 s |
| node alone | 0.13 s | 0.16 s |
| a defuddle worker's start and first page | 0.69 s | 1.65 s |
| a page in a running worker | 0.015 s | 0.06 s |
| a browser's launch, a blank page and its close | 0.85 s | 1.70 s |
| a page in a running browser | 0.04 s | 0.11 s |

The worker's start overlaps the HTTP request. netguard's start and close take under 1 ms, and it has nothing to keep
warm: each read has its own rules.

They are paid all the same. A browser started beside every read took the reads that needed none from 5.5 to 11.9 s on
a weak laptop. Kept warm between reads, a read's processes would save 0.5 to 3.7 s of it there and 0.3 to 1 s on a
fast machine, most of it on browser reads, for the 200 to 300 MB a browser holds idle in every client, a difference
between MCP and the CLI, and a process that has to survive its harness's pipes and kills. Nor does the skill remember
which hosts needed a browser.

## The browser's guard (`scripts/netguard.py`)

The browser of a public page goes out through **netguard**, a SOCKS5 proxy on `127.0.0.1` that this read's browser
alone uses. It listens on a free port the system gives (bind 0), which cannot collide; another 127.x address is not
used, for macOS configures 127.0.0.1 alone. Playwright gets `proxy=socks5://...` and adds
`--proxy-bypass-list=<-loopback>` (Chrome would send localhost past any proxy) and host resolver rules that leave every
name to the proxy; the `--dump-dom` path passes the same flags itself. Each connection arrives as `host:port`. `browser_policy()` refuses an internal name or address
literal, resolves a name once, refuses it when any of its addresses is inside, and the connection goes to exactly
those addresses: no second lookup for a rebinding DNS to answer differently. TLS stays end to end. Only the browser's
connections are pinned so: the HTTP steps check, then connect, and pinning them would take a connection class of the
skill's own, for a narrow window.

Playwright's request routing sees only a redirect chain's first URL: a public page that fetched its own `/hop` (a 302
to an internal address) would get the internal answer into its text, and a meta refresh to it would make the
internal page the text. Behind netguard the request rule is gone, so the fonts and media of a text render are off by
flags (`--disable-remote-fonts`, `--autoplay-policy=user-gesture-required`), and WebRTC may not open UDP past the proxy
(`--force-webrtc-ip-handling-policy=disable_non_proxied_udp`).

**Where it steps aside**: for an internal page (its own resources are inside), for a machine whose browser has a
proxy of its own (`system_proxy()`: the environment's, Windows' or macOS' setting, or a proxy auto-config script -
the browser keeps its way out), for WebKit, and for `READ_PAGE_SKIP=netguard`. There the request rule guards, and a
watch on the responses catches a hop that answered from inside: the browser's DOM is then not used (`chain.skipped`:
"the page reached into the local network", `signals.browser_inside`), and the advice says so outright and names the
flag that reads the page another way, `--allow-external` (a remote reader has no local network to reach). The request
itself has gone out in that case; with netguard it never opens.

**A block list, for a measurement.** No ad or tracker list is built in. `READ_PAGE_TEST_BLOCKLIST=FILE` (an ad-block
DNS filter's `||host^` rules, a hosts file, or a name a line) makes netguard refuse those names and their subdomains
before any lookup (`_test_blocklist`); the debug log counts them as refused "on the test block list". The browser
carries no such list, for a list of 189 000 names refused 341 requests on 34 of 67 pages and no read got faster (p50
7.48 s without it, 7.79 s with it). Nor does a read go through a filtering DNS: its owner would see every host read.

## Rescue tiers at once

When HTTP's answer says the page will need rescuing, the next tools start together instead of one after another;
each is bounded by the read's deadline:

- a dead host or a 5xx: the readers and the archive (when allowed), no browser;
- a wall's status (401, 403, 407, 419, 429, 451) or header: the readers (when allowed) beside the browser. An empty
  challenge (AWS WAF's, above) is the exception: it goes to the browser before any reader;
- a 404 or 410: the archive (when allowed); a reader then only confirms, with `--refresh`;
- `--force-external`: the readers from the start;
- a shell or a wall with little text: the browser, beside the extraction.

"When allowed" is `--allow-external` (or `--force-external`), for an address that may go to a public service
(`references/answer.md`, Privacy). The answer is chosen by the same order of preference as if the tools had run one
after another, only sooner. A reader started this way is only one the read would ask anyway, so no credit is spent on
a page that did not need it.

## Readers (`READERS`)

The public readers form one chain: `READERS = ("firecrawl", "jina", "exa", "tavily", "defuddle.md")`. Measured on 14
hard pages, Firecrawl opened 11, Exa 10, Jina 8, Tavily 7, defuddle.md 4. Exa is third, after the free Jina, so that
its credits go to search. A reader that needs a key and has none is skipped (`READER_KEYS`, `KEY_NEEDED`), so without
keys the chain is Jina, then defuddle.md.

- The first answer with real text ends the chain. A wall (`wall_signal()` on the reader's text and title), a text
  under 300 characters and 40 words (`reader_text_why()`), the service's own error (402, 429) or no answer in 12 s
  (`READER_SECONDS`) moves on. A 404 or 410 that the reader saw ends it, since every reader would see it.
- **A paid reader that reached the page and met its wall** (or saw a 401, 403, 407, 419, 429 or 451) **ends the paid part**: the
  next paid reader would meet the same wall. In the measurement Exa and Tavily never gave text where Firecrawl and the
  free Jina did not, and a glass wall like Amazon's cost three credits. Only the free readers are asked after it. A
  paid reader that failed for its own reason (no credits, a timeout) is replaced by the next one.
- **Errors cost money** on Firecrawl, Exa and Tavily (a 403 or 404 is still one credit), so a wall is never retried
  through them blindly: each reader is asked once a read.
- The next reader is asked only while 2 s (`READER_MIN_LEFT`) are left of the readers' step. Jina's and defuddle.md's
  answers are plain text (`STREAMED`): a part that arrived is still text.
- A key goes only to its own service. Cookies never go to a reader.
- A key set in the environment is the consent to spend that reader's credits, and no count of them is kept; the
  address goes out by the flag alone. A reader that
  wants a key is never asked without one, and no account is made for the user: Firecrawl's keyless mode is capped by
  address and was refused where it was tried.

**What `--allow-external` promises** is that no public reader or archive is asked without it, not that nothing leaves
the machine: a page the browser draws loads its own third parties. A service is the site's own (its servers, its API,
the files its page loads: no flag) or a public reader (the flag alone), with no third kind: X's posts were once read
through fxtwitter without the flag, under an engine name that the skill's words counted among those that ran on this
machine, and 16 of 16 answers of a small model, asked whether a third party had got the address, wrongly said that
none had. So a service that is not the site's own is named `reader:NAME`.
No variable grants the flag for unattended use: forgetting it is safe and costs one call.

What each reader is asked, and what is taken off its answer:

- **Firecrawl** (`FIRECRAWL_URL`): renders the page through a residential proxy.
- **Jina Reader** (`JINA_URL`): asked by POST, so `#/` routes and Cyrillic addresses survive. Its cached snapshot is
  asked again with `x-no-cache`; a wall it met is not text. Its envelope (`Title:`, `URL Source:`, `Markdown
  Content:`) goes, the title stays. `JINA_API_KEY` lifts its rate limit.
- **Exa** (`EXA_URL`): its index, or a live crawl (`livecrawl: always`) on `--refresh`.
- **Tavily** (`TAVILY_URL`): its extract, as Markdown.
- **defuddle.md** (`DEFUDDLE_MD_URL`): defuddle on their server; the YAML front matter goes, the title stays.

## Against a site's protection

A read presents itself as a browser and goes no further: curl_cffi's browser TLS and a headless browser are the whole
of it, and beyond that the project offers no means to get past a site's protection. Turned down: engines that spoof a
fingerprint and stealth frameworks, which exist to defeat protections. No captcha is solved, by a model or otherwise.
A wall gets an honest status and a legitimate way on: a public reader, the archive, the site's own API, the user's
browser. `robots.txt` and `X-Robots-Tag` are not consulted, for a single read a user asked for behaves like a browser:
to be looked at again if a site complains.

The browser's driver is Playwright: `--setup` installs it, and no other is to be installed or advised. A Patchright
that the user's own Python already has is found and used in its place, for having it was the user's own choice. One
advice of the code still names `pip install patchright`, and no test has run a read through it: `ROADMAP.md`,
browser-driver.

## Site adapters (`scripts/siteapi.py`)

An adapter stands only where the ordinary path failed in measurements: Stack Overflow and npm answer with a wall,
Hacker News' page has no comment text, X is a script shell, and PubMed's page answers a client without its script's
cookie with "Cookies must be enabled" and a headless browser with 403. PyPI, GitHub, arXiv and Wikipedia read fine the
ordinary way.

- **Stack Exchange** (`api.stackexchange.com`): the question and its answers by votes.
- **npm**: the version's document and the README from its tarball, streamed until the README.
- **Hacker News** (Firebase): the story and 30 top comments, the comments fetched in parallel.
- **PubMed** (NCBI's E-utilities): the record's citation, authors, abstract by section, identifiers and MeSH terms; a
  book's record (a chapter of StatPearls or GeneReviews) from the same call. The old `www.ncbi.nlm.nih.gov/pubmed/ID`
  address, the old mobile `.../m/pubmed/ID` and a search for one record's number (`?term=ID`) go the same way.
- **X** (`api.fxtwitter.com/status/<n>`): not X's own service but a public reader of it, so it is asked with
  `--allow-external` alone, names itself `reader:fxtwitter`, and gets only the post's number.

The others need no flag (the site's own service). An API has 10 s (`SITE_API_SECONDS`); a failure, or the time,
reads the page the ordinary way. The page itself is read only when the API fails: the API answered on all 16 reads of
a check, and a request for the page beside it was one more to the site, and CPU on a weak laptop, for nothing.
`--alternate` and `--screenshots` skip the adapters: they ask for the page itself.

## The archive (Wayback)

With `--allow-external`, the archive's copy is asked as `id_` (the page as it was saved, without the archive's
frame), the CDX lookup and the snapshot together, once per run. The CDX API itself sometimes takes a minute; the
step's bound is in `docs/deadline.md`.

## Screenshots (`scripts/screens.py`)

What an agent is told of `--screenshots [N]` is in `references/engines.md`. Inside:

- **The page is scrolled screen by screen**, an inner block when the page scrolls one (as Spotify does). A full-page
  clip is not used: it took 10-49 s a tile on long pages, gave no tile on some, and caught the pictures of tiles 2-3
  blank on 9 of 12 pages, which had not loaded.
- **Per screen** one wait for its pictures, its fonts and a quiet page (no DOM change for 150 ms, `QUIET_MS`), at most
  0.6 s (`WAIT_CAP`; measured p50 0.14 s, p90 0.26; a picture that never loads reaches the cap); then the bars are
  hidden and the screen captured. The context asks for reduced motion and animations are stopped (`STYLE`), so a
  section is not caught halfway through its entrance.
- **Bars**: a header-like bar (top at most 5 px, at least half the width, at most 160 px tall) stays on screen 1 and is
  hidden from screen 2 on; every other fixed or sticky element is hidden at once, by opacity. Hiding everything left
  a 57-280 px empty band at the top of screen 1 on 8 of 12 pages, and `visibility` leaked children (Squarespace).
- **The window is 1280x784** (`SCREEN_W`, `SCREEN_H`); with Pillow or PyMuPDF two screens make one 1280x1568
  picture, the long edge a vision host keeps: a taller one is scaled down, and its 16 px text came out at 7.8 px,
  still read, from a picture 3 000 px tall, and at 4.6 px, headings alone legible, from one 5 120 px tall. On 6
  sites the text column's median was 960, 779 and 912 px in windows 1 024, 1 280 and 1 440 wide, and none scrolled
  sideways; a 1 024 window would cost about 20 % fewer tokens, but may cut a wide table or a dashboard.
- **PNG**, captured once; a picture over 3.75 MB (`MAX_BYTES`) becomes JPEG q95 (`JPEG_Q`) in one pass (the worst
  case, noise, is 5.76 MB as PNG and 2.25 MB as JPEG q95). No metadata is written. A 1280x1568 picture of text is 85
  to 120 KB as PNG and 292 to 334 KB as JPEG q85.
- **No cap, no crop, no WebP.** `N` is not capped, for the caller owns the budget, and no screenshot is taken unasked.
  A tile is not cropped to the text's column: it would cost 30 to 40 % fewer tokens and be the skill's version of the
  page. PNG and JPEG are what every model's host reads; lossless WebP was 8 to 12 times smaller on a tile of text.
- A step that fails (the setup, or a screen's scroll, wait, hiding of the bars or capture) ends the loop, and
  `signals.screenshots_failed` names the step and what it said.
