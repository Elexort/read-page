# Engines: what each one is for

What each engine of a read does, what it costs and where it fails; the public readers and the order they are asked
in; the browser and screenshots; the optional packages, and what `--setup` installs, where and in what size; pages
and addresses outside English. What the answer says of an engine (the first line, `chain.tried`) is in
[answer.md](answer.md#what-made-the-text); documents and scans are in [documents.md](documents.md), video in
[video.md](video.md).

## The engines

Times are warm, for one page on one Windows machine.

| Engine | Does | Costs | Fails at |
|---|---|---|---|
| `curl_cffi` | HTTP with a real browser's TLS and HTTP/2 fingerprint (Chrome, Firefox, Safari); decompresses gzip and br | 0.2-1.5 s | JavaScript pages; some sites refuse the newest Chrome fingerprint, so a few pinned ones are tried |
| the system's `curl` | the same without the fingerprint; every internal host goes this way | 0.1-0.6 s | walls that read the fingerprint (npm: 403) |
| `urllib` (standard library) | the last HTTP channel, when neither curl_cffi nor curl is there: the same redirect checks and bounds | 0.1-0.6 s | the same walls as curl |
| `defuddle` (Node) | main content and metadata; best coverage on framework docs | +0.9 s | JavaScript shells, walls; a link or a word inside a sentence whose class name holds one of its clutter words (`next-` is one) |
| `trafilatura` | main content, metadata, robust charset detection. Its text has no links: a page's links are in `page.md` | +0.2 s | JavaScript shells; keeps 7-25 % of docs pages |
| `html2text` | the whole page as Markdown: `page.md`; readability's article too | +0.1 s | nothing, it is a plain superset |
| a headless browser (Chrome, Edge, Chromium) | renders JavaScript, keeps hash routes | 0.65-1.4 s | Cloudflare-managed walls (npm, Stack Overflow) |
| `yt-dlp` | a video's subtitles ([video.md](video.md)) | 2-3 s | videos without captions |
| Firecrawl (`FIRECRAWL_API_KEY`) | renders through a residential proxy; opened the most walls in a measurement (11 of 14 hard pages) | 1 credit a page | needs a key |
| Jina Reader (no key) | renders JavaScript; asked by POST, so `#/` routes and Cyrillic addresses survive | free, rate-limited (`JINA_API_KEY` lifts it) | the same walls as everything else |
| Exa (`EXA_API_KEY`) | its index, or a live crawl on `--refresh`; opened Quora, as Jina did, where Firecrawl met a wall | 1 credit a page, 0.3 s median | X and `#/` routes |
| Tavily (`TAVILY_API_KEY`) | its extract, as Markdown; in the same measurement it opened nothing Firecrawl did not | 1 credit a page, 1.2 s median | a failing page holds it 12 s |
| defuddle.md (no key) | defuddle on their server | free | simple pages only (4 of 14); a 404 is their 502 |
| a site's API | Stack Exchange (the question, its answers by votes, every comment), npm (the version and its README), Hacker News (the item and its whole tree of comments), PubMed (citation, authors, abstract by section, identifiers, MeSH terms); X's posts, the thread around one and the replies to it through fxtwitter, a public reader | free, 0.1-1.3 s; a long thread up to 20 s | a failure, or 10 s with nothing come, reads the page the ordinary way |
| Wayback | the page as the archive saved it | free | a page never archived |

The public readers, fxtwitter and the archive are asked only with `--allow-external` (or `--force-external`), never
for an internal host, and for an address that may carry a secret only with `--force-external`
([answer.md](answer.md#privacy-and-the-network)). A site's own API needs no flag; `--alternate` and `--screenshots`
skip the APIs, for they ask for the page itself.

A `curl_cffi` older than 0.15 is passed over, for its request could hold the read for good: HTTP then goes as with
`curl` alone, and `--caps` and `improve:` say why.

## The public readers

The readers form one chain: Firecrawl, Jina, Exa, Tavily, defuddle.md. A reader that needs a key and has none is
skipped, so without keys it is Jina, then defuddle.md.

- The first answer with real text ends the chain. A wall, the site's sign-in page (given only where no reader had
  more), a text under 300 characters and 40 words, the addresses of its pictures and links not counted, the service's
  own error (402, 429) or no answer in 12 s moves on; a 404 or 410 the reader saw ends it, since every reader would
  see it.
- A paid reader that reached the page and met its wall (or saw a 401, 403, 407, 419, 429 or 451) ends the paid
  part: the next paid reader would meet the same wall, so only the free readers are still asked. A paid reader
  that failed for its own reason (no credits, a timeout) is replaced by the next one.
- Each reader is asked once a read: a paid one charges a credit for an error too.
- A key goes only to its own service; cookies never go to a reader.

## The browser

- **Which**: Playwright's `chromium-headless-shell`, which `--setup` installs, reads a page for its text; a browser
  on the machine takes the screenshots, and stands in where there is no shell - Chrome or Edge first, then Brave,
  Vivaldi, Opera, Yandex or a Chromium. `READ_PAGE_CHROME`, the path of a browser's program, is tried before them.
  Firefox and Safari are not used. One browser a read; another only when the first fails to start.
- **When**: for a `#/` route, `--screenshots` and `--alternate`; for a page whose HTTP text is a script's shell or a
  wall, or an app page that ships its data to its scripts with only a teaser in the text; for the next pages of a site
  that only the browser got past a check. At a wall it is tried before any public reader. Not for a 404, a 410 or a
  5xx, which the browser would get too, unless that answer is a wall's challenge. The server's text stands where the
  browser's has no more words, or is a wall the server's was not.
- **Nothing of the user's**: every launch is headless, in a fresh context, with no user profile. The skill never drives
  the browser the user works in, never reads its bookmarks, history or passwords, and never opens a window. The only
  state carried in is the per-site cookie jar the skill stored itself ([answer.md](answer.md#cookies)).
- **Its sandbox**: Chromium's sandbox walls a page off from the machine. Some Linux systems keep it from a browser that no
  package installed, Ubuntu since 23.10 among them. The browser then uses the sandbox helper of an installed Chrome,
  Chromium, Edge, Brave, Vivaldi, Opera or Yandex; where there is none, pages are read without a sandbox, and the setup
  report (`readpage.py` with no address) says so, with the ways to have it. They change the user's system: ask them, and
  leave it to them. A profile that the user laid stays when the skill is removed; it goes by
  `sudo apparmor_parser -R /etc/apparmor.d/read-page-browser && sudo rm /etc/apparmor.d/read-page-browser`.
  As root on Linux, and in most containers, there is no sandbox.
- **The local network**: a public page's browser is kept out of it, and the answer says so where a page reached
  inside ([answer.md](answer.md#privacy-and-the-network)).
- **No browser**: where none launches, the answer says `missing: browser`; everything that is not drawn by JavaScript
  still reads. A snap browser needs snapd and AppArmor to launch, which a container does not have.

## Screenshots (`--screenshots [N]`)

A way to see a page that has no text to read. `N` counts screens of a 1280x784 window, a laptop's layout; the default
is 2.

- With Pillow or PyMuPDF two screens are glued into one 1280x1568 picture, the long edge a vision host keeps without
  resizing; without them the screens come one by one, and `improve:` names Pillow. Nothing is scaled.
- The page is scrolled screen by screen. Its header bar shows on the first screen alone, its other fixed bars on none.
  The last screen stops where the page ends, never repeating what the screen before showed.
- `signals.screens` says how many screens came; `signals.screens_needed` how many the page has when that is more (`N`
  was smaller, or the read's deadline ended the loop with what was taken): the `files:` row says it then,
  `shots/ 1 - 2 of the page's 9 screens`. A step that fails ends the loop, and
  `signals.screenshots_failed`, with a `screenshots:` line in the header, names the step and what it said
  (`screen 2, capturing: TimeoutError: ...`).
- A PDF gives the same 1280x1568 pictures of two screens, through PyMuPDF; DOCX, XLSX, PPTX and EPUB have no pages,
  and say so.
- Cost: a 1280x1568 picture is about 2 700 tokens (about w x h / 750). Measured: MDN, three screens, 6.9 s in all;
  Wikipedia's Cat 13.2 s.

## Optional dependencies

The core is the standard library alone: with just `curl` the skill still fetches and reports. Each addition raises
quality, and the answer's `improve:` names the ones worth adding - as `readpage.py --setup` wherever it installs them,
else the machine's own command.

| Engine | Adds |
|---|---|
| `curl_cffi` | a browser's TLS fingerprint (npm, Medium), better charset handling |
| `defuddle` (Node) | the best main-content extraction (1.5-3x more text on docs sites) |
| `trafilatura`, `readability-lxml`, `html2text` | extraction in Python, and `page.md` |
| `pymupdf`, `pymupdf4llm` | PDF and its tables (the layout model, [documents.md](documents.md)); DOCX, XLSX, PPTX, EPUB, ODT, ODS, ODP, RTF and a plain ZIP need nothing (the skill's own readers) |
| `yt-dlp` | video transcripts |
| Playwright and its `chromium-headless-shell` | JavaScript rendering (a Patchright you already have is used in its place); without it, a Chrome on the machine still renders a page for its text |
| `pillow` | MCP `inline_images`: GIF, WebP, AVIF and BMP as PNG, pictures over 1 568 px scaled (PyMuPDF does SVG); screenshots glued two to a picture |
| `tesserocr` (tesseract inside), or the `tesseract` command | scanned PDFs, `--ocr N` |
| `FIRECRAWL_API_KEY`, `EXA_API_KEY`, `TAVILY_API_KEY` | the pages nothing local can read; any one of them, asked in that order |

## `--setup`: the skill's own environment

How `--setup` runs and when to run it is in [answer.md](answer.md#flags). What it makes:

- **The folder.** `.read-page` in the home folder on Windows, `~/Library/Application Support/read-page` on macOS,
  `$XDG_DATA_HOME` or `~/.local/share/read-page` on Linux; `READ_PAGE_HOME` moves it. Every agent on the machine
  sees it, and deleting it removes the environment. `--setup` takes a folder as its own only when it is not there yet, is
  empty, or holds its marks (`setup.json`, `setup.state`, `setup.lock`, `setup-detail.log`), and never a drive's root
  or the home folder itself; another is refused, named, before anything in it is touched, with an empty folder or the
  default proposed.
- **On Windows** the folder's path is at most 120 characters, for Windows refuses the environment's libraries by a
  longer path: a longer one is refused before anything is made or fetched. Not under AppData: a packaged app
  (Claude's desktop app is one) gets a private copy of what its processes write there, which a terminal and the next
  agent do not see.
- **What it installs**: uv, the skill's own Python, the Python packages of its lock, Node with npm and defuddle,
  Playwright's `chromium-headless-shell` and the OCR language packs ([documents.md](documents.md#the-language-packs)),
  then a check of every engine on a sample. Every file is held to a hash the skill carries but two, which are not
  pinned: the browser (TLS and its size alone), and yt-dlp with what it brings in (the hashes pypi.org publishes).
- **The size**: its first line says what it will download and keep - about 410 MB and 0.9 GB on Windows, 445 MB and
  1.0 GB on Linux, 400 MB and 0.85 GB on macOS (uv's cache, hard-linked into the environment, not counted twice) - or
  that the folder is up to date and only a check follows.
- **In use**: `readpage.py` and `mcp_server.py` run in the environment by themselves, whatever Python started them.
  `READ_PAGE_SKIP=env` keeps a run in the Python it was started with. An environment whose Python is gone is passed
  over, with the reason in `--caps`. One whose Python starts and fails leaves the read to the machine's Python, with
  an `environment:` line in the answer (`signals.env_failed`) and the reason in `--caps`.
- **The folder's rights.** On Windows a home outside the profile (`C:\read-page`) is made its user's, SYSTEM's and the
  administrators' alone where the folder is the skill's own, else `--setup` says so with the command. A home another
  account owns is refused. On Linux and macOS a home of another user is refused, and one that its group or others may
  write in is made 0700.

### Platform floors

A package with no build for the OS and CPU is left out and named in `setup.json`'s `problems`, with a reason and a
fix:

| Platform | Has no | So |
|---|---|---|
| Windows on ARM | `pymupdf-layout`, `tesserocr` | no PDF tables; no OCR but the machine's own `tesseract` |
| Linux on musl, x64 | `pymupdf-layout`, `playwright` | no PDF tables; no browser (nothing else drives one), so JavaScript pages stay unread |
| Linux on musl, arm64 | the same, and `pymupdf`, `tesserocr` | PDF text comes from `pdftotext`; no OCR but the machine's own `tesseract` |
| macOS 14 and older | `tesserocr` | no OCR but the machine's own `tesseract` |

Node on musl comes from PyPI's `nodejs-wheel-binaries`. The fix of a missing engine that is a program (OCR, PDF text)
is the machine's own package - winget, brew, or apt, apk, dnf, zypper or pacman - with no `sudo` for root; for the
others it is a plain "none here", and what still reads. A bare Linux lacks the system libraries of Chromium:
`playwright install-deps --dry-run` names them, and the fix is `apt-get install` of that list.

### Mirrors, a company's network

Where a machine does not reach GitHub, PyPI or nodejs.org, one variable names a mirror for each:

| Variable | For |
|---|---|
| `UV_DEFAULT_INDEX` (or `PIP_INDEX_URL`, or pip's own `index-url`) | the Python packages |
| `UV_PYTHON_INSTALL_MIRROR` | the skill's Python |
| `READ_PAGE_TESSDATA_URL` | the OCR packs |
| `PLAYWRIGHT_DOWNLOAD_HOST` | the browser |
| `npm_config_registry` | defuddle and npm's tarball (the user's registry, then registry.npmjs.org; a registry that wants a token answers 401) |
| `NODEJS_ORG_MIRROR` | Node, where Playwright's wheel has none |

- A mirror serves the bytes, never their hashes: a file that does not match is refused, whoever serves it. The
  browser and yt-dlp have no pinned hash (above).
- uv's own settings files (`uv.toml`, `[tool.uv]`) are not read, so a mirror one of them names goes in
  `UV_DEFAULT_INDEX`, or the file in `UV_CONFIG_FILE`. pip's `index-url` is read, because that is where a mirror is
  usually kept. The setup's log names every such setting it found.
- No source is used in plain `http://`: such an index, registry or mirror is left out, the default used, and the log
  says so. `READ_PAGE_ALLOW_HTTP=<host>` (hosts by commas) lets a company's intranet mirror through, and every line
  that uses it says it goes in plain http. A loopback address needs no leave.
- A proxy that inspects TLS works for every download when its root is in the machine's certificate store.

## Languages and encodings

- **The user's language.** `READ_PAGE_LANG` (`zh-CN`, `zh-TW`, `ja`, `ru`, or a list `zh-CN,en`); unset, the
  operating system's languages in the user's order, then English. From it come the `Accept-Language` the HTTP channels
  send, the browser's locale, the subtitle tracks asked of yt-dlp ([video.md](video.md#which-subtitle-track-is-read))
  and the OCR packs ([documents.md](documents.md#the-language-packs)). `READ_PAGE_SUB_LANGS` and `READ_PAGE_OCR_LANGS`,
  when set, are the user's own word and win.
- **A page's encoding.** `url.charset` names the codec. When the page named none, `signals.charset_guess` holds the
  guess, and the first line says `charset gb18030 (guessed)`; ` (doubtful)` is added when the reading rests on fewer
  than six non-ASCII characters, two readings are alike, charset_normalizer recognised no language in it, or a
  Cyrillic reading fails the letters' tests. Nothing is said for a page that named its charset or is UTF-8, except a
  UTF-8 page cut short that named nothing (`utf-8 (doubtful)`).
- **What reads right**: GBK, Big5, Shift_JIS, EUC-JP, EUC-KR, KOI8-R, windows-1251 and UTF-16, with or without
  `charset_normalizer`. The other single-byte scripts (Greek, Hebrew, Thai, Arabic, Turkish, Central European) need
  it: on 42 texts in ten languages' old code pages it read 30 right and 3 wrong with no doubt said; without it 9
  were right and none wrong in silence. Still wrong with it: Czech or Polish in ISO-8859-2 (taken for windows-1250
  or another Latin code page), Turkish, and a few words of Hebrew (read as Cyrillic); a long text may be wrong with
  no doubt said.
- **Addresses.** A raw `https://例子.测试/页面?q=中文` is asked as a browser asks for it, and the address the user gave
  is what the manifest and the cache key keep. A host a browser refuses is refused.
- **A POSIX locale that is not UTF-8** (`LC_ALL=zh_CN.GBK`): a name outside ASCII is the locale's bytes.
  `manifest.json` holds such a name escaped; the answer and `--json` name it in the locale's letters (`资料`), and a
  folder or a file given back in those letters (MCP's `read`, an MCP client's path) is the one they name.
- **The MCP server** reads its standard input as UTF-8 whatever the locale.
