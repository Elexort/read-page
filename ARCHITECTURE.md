# Architecture

How read-page is built, and the accepted way of each job it needs again and again: do such a job in the way named here,
not in a second one. A name without a file is in `scripts/readpage.py`. The details of a subject are in its file of
`docs/` (the map: `CLAUDE.md`). "Item `x`" is an item of `ROADMAP.md` that is still to settle the matter: until then do
as the line says, and leave the code's other ways as they are.

## The parts

**One engine, two front ends.** `scripts/readpage.py` is the command line and the whole read: it turns one address or
file into a page's folder (`content.md`, `page.md`, `manifest.json`, pictures) and prints the answer.
`scripts/mcp_server.py` starts `readpage.py --json` for each call of its tool `read_url` and renders that folder with
the same `answer.render()`; its tool `read` renders a saved folder itself, and starts `readpage.py` only for pictures
still to be fetched. How the two differ, and why: `docs/mcp.md`; a new difference is agreed with the maintainer first.

**Whose Python.** The engine runs on any Python from 3.8 up that the user has, with the standard library alone; every
other library is optional and imported where it is used. `--setup` brings a Python of its own (from
python-build-standalone, `envsetup.PYTHON_VERSION`) with those libraries, and a read then goes on under it, but nothing
may lean on its being there. CI checks the code for 3.8 (`vermin`) and runs the suites without `--setup` under 3.9 and
3.12.

**Dependencies go one way.** Of the modules only `mcp_server` loads `readpage`; what another needs of the read is passed
in, as `netguard.Guard(policy, log)` gets `browser_policy`. `ownenv` and `envsetup` run before any library exists.

**Few files in `scripts/`.** Some harnesses list every file of a skill's folder to the model at each load: a list of
about 30 costs some 500 tokens, and no agent of 44 sessions called anything but `readpage.py`. Until item
`skill-folder`: new logic with a subject of its own may have a module, decided case by case; no small file for one
function. A read writes nothing there, compiled Python included. And nothing in `scripts/` or `references/` may need
`tests/`, `tools/` or `docs/`: users install `main`, which has none of them.

| Module of `scripts/` | Responsible for |
|---|---|
| `readpage.py` | the command line, fetching, browser, documents, OCR, readers, video, pictures, statuses, cache |
| `mcp_server.py` | MCP over stdio: arguments, cancelling, four calls at once, what one result may carry |
| `answer.py` | the answer's text: header rows, window, outline, a quote's search, blanking of lines that imitate it |
| `budget.py`, `debuglog.py` | the read's clock and the record of its steps; the debug log |
| `ownenv.py`, `envsetup.py` | how a run enters the environment, which fix to advise; the work of `--setup` |
| `intl.py` | encodings, IDNA and IRI, the user's languages, a text's script |
| `engines.py`, `xchild.py`, `ddworker.*` | the Python extractors; the process of one; defuddle's node process |
| `blockrule.py`, `sitechrome.py` | puts back blocks an extractor dropped; drops a site's menu before the text |
| `tabs.py` | markers of tabs, sections, selects; also the one-pass HTML scans the other modules use |
| `pictures.py`, `mdtable.py` | picture markers and names; an HTML table to Markdown |
| `subtitles.py`, `lake.py`, `siteapi.py` | subtitles to text; Yuque's documents to HTML; a site's own API |
| `docreaders.py` | EPUB, ODT, ODS, ODP, RTF with the standard library, in a process with limits |
| `pdftables.py`, `hostmem.py` | the PDF layout model's process; free memory and CPU classes |
| `netguard.py`, `settle.py`, `screens.py` | the browser's guard proxy; when a page is done; screenshots |

**One read, in order:**

1. `ownenv.use()`, before the other imports: with an environment built, the run goes on under its Python.
2. `main()` takes the flags; `read()` starts the clock and the log and locks the page's folder. A `--from`, or a fresh
   saved copy (`cached()`), goes straight to `finish()`: the page is not asked again.
3. Consent, decided once: whether public readers and the archive may get this address.
4. The first source that applies: a video (`video_text()`), a site's API (`siteapi.read()`), a file of this machine,
   HTTP (`fetch_http()`). When the page is walled, gone or dead, readers or the archive start at once, if step 3 allows.
5. By kind (`detect_kind()`): media; plain text as it is; a document (`doc_text()`); HTML (`extract()`).
6. While the text is not good enough, or as a flag asks: the browser (`render()`), readers (`external_read()`), the
   archive (`archived_text()`); for a 404 or 410 the archive before the readers.
7. The text's shape: dropped blocks, code, the site's chrome, pictures. Then `content.md` and `page.md` are written.
8. Status, reason, advice, `store_cache()`, `finish()` (pictures, manifest, answer); `main()` ends the workers.

## Mechanisms

**Adding a thing.** A flag, a signal or a row of the answer, a marker, a reader, a site adapter, an extractor, a
document format, a program of the machine, a file of a page's folder, a worker process, a component of `--setup`, a
suite: each is named in several places, and few checks find one left out. Its section of `docs/adding.md` lists them.

**A small job** has its helper: to find or strip HTML, read an attribute, follow code fences, write a table, decode
bytes, handle an address or a path, count words, OCR, measure free memory. See the last section of `docs/adding.md`
before you write a pattern or a helper. No pattern with `.*?` or `[^>]*` over a whole page: on unclosed tags it takes
quadratic time.

**A child process.** `run()`, or `run_tool()` for a program found on `PATH` (`which()`): it never raises, gives `(rc,
stdout, stderr)` in bytes, and at the timeout ends the whole tree, which `subprocess.run(timeout=)` does not. An rc of
-1 is a timeout, or a program that was not started: then `stderr` says why. Copy `in_child()` for a module of ours,
`_picture_osd_cmd()` for a program.
- Always give the timeout, from `budget.cap()`: the default, 120 s, is longer than a read.
- By a list of arguments, never through a shell, for a page may choose an argument's text. Only a `.cmd` or `.bat` goes
  through `cmd.exe`, quoted or refused by `cmd_line()`. A program that takes ANSI paths alone on Windows gets them from
  `narrow_paths()`, a library that takes UTF-8 alone from `lib_path()`.
- Nothing of a read may start after it has ended (in a thread ask `read_over()`) or outlive it: a worker left behind
  crashed Python's exit on Windows. One exception: a video read's look for a newer yt-dlp (`ownenv.refresh_ytdlp()`).
- `mcp_server`, `ownenv`, `hostmem` and `envsetup` (`Work.sh()`) start theirs without `run()`. Helpers for processes,
  locks and files that every module could use: item `skill-folder`.

**The deadline.** `secs = budget.cap(OWN_BOUND, floor=1.0)`, the work, then `budget.record(name, t0, end, OWN_BOUND,
secs)`, where `end` is `"ok"`, `"fail"` or, if the time ran out, `budget.ended(OWN_BOUND, secs)`; copy the site API's
step in `read()`. A read has 55 s, the last 6 for the answer, for MCP clients give up at about 60 (`docs/deadline.md`).
`budget.py` stops nothing: the step itself keeps to its seconds, and what had arrived by then is kept. A call that may
block goes through `bounded()`, which waits at most so long and gives `(value, exception)`, or `Background`, which
starts it now and whose `result()` raises its error; when the time is up the thread of either is left running, so what
it calls may change nothing shared. No thread pools: Python waits for them at its exit. `--download` has no deadline: a
step whose bound is there only for the deadline's sake asks `budget.unlimited()`. Which bounds are of that kind: item
`download-limits`.

**The debug log.** `debuglog.exc(where, e)` in every `except` that goes on, `trace()` for an event,
`debuglog.log("decide", ...)` for a decision with its inputs; an address through `debuglog.mask_url()`. The answer never
holds any of it. A library that writes to stdout or stderr is silenced at its source, as in `pymupdf_quiet()`: stdout is
the answer, and harnesses show stderr beside it.

**Telling the agent something.** What is found goes into one dict, `manifest`; `answer.header()` makes the rows from it.
- One chain near the end of `read()` decides the status, and `status_reason` says why; an early return sets the status
  itself, with the reason in `status_reason` or `signals.limit`.
- `advice` is one line, the next step, cut at 400 characters: what to do goes first, for an agent does at once and to
  the letter what it names (`docs/answer.md`, The lines around the text). A flag that sends the address out is worded by
  `flag_step()`, `fragment_advice()` or `refused_said()`, never by hand.
- An unknown flag or a value that cannot be used is named in `ignored` and the read goes on, in both front ends: a flag
  that a model made up must not lose the call. `usage_error()` is for a call with nothing to read.
- A marker in the text is `[type · state · name]`, by `tabs.marker()` or, for a picture, `pictures.marker()`: one
  grammar, for two made a model learn two. A page's words in a row of ours go through `answer.page_words()`.
- What a model must know to act on it is said twice: in `SKILL.md`, and in `mcp_server.INSTRUCTIONS` or `TOOLS`, for a
  model with MCP alone never reads `SKILL.md`. The instructions stay under 4 096 bytes: an addition makes its room.

**Files and the page cache.** `page_dir(url)` is a page's folder. `content.md` and `page.md` are written by
`write_view()` alone, which blanks a page's lines that imitate the answer's frame; any other text by `write_text()`. A
file that others may read meanwhile goes under a temporary name, then `replace_file()`: copy `_jar_write()`. A scratch
file: `mkstemp(dir=ascii_stage_root() or None)`, removed in a `finally`.
- `cached()` gives a copy of a settled status for 15 minutes; `read()` takes it if its `mode_key()` is the call's. Raise
  `BUILD` only when new code would read an old folder wrong, for that orphans every saved page: a new signal or a new
  flag in `mode_key()` does not need it. `file_lock()` goes on without the lock after its seconds: copy `store_final()`.
- `--dir` may be the user's own folder: code added now deletes only what it is known to have written, `within()` it
  (item `safe-reads`).

**A page over HTTP.** `fetch_http()`: one deadline, every redirect checked, one dict as the result, no exception for a
failed network. The first address is not checked, for the user may ask for an internal page. Copy the meta refresh in
`read()`. Inside are three clients (`docs/fetching.md`), each with redirects, cookies and limits of its own: item
`one-page-fetch`. Until then a mend in one is looked for in the other two: `_cffi_follow()`, the `curl` program's part
of `_fetch_once()`, `_fetch_urllib()`.
- A page's pictures: `picture_phase()`. A site's API: `siteapi.get_text()`. A public reader: `_reader_call()`. A
  download of `--setup`: `envsetup.fetch()`. One client for the services among them: item `skill-folder`.

**What may leave the machine.** `external_allowed` in `read()` is the one decision whether a public service may get the
address: `host_is_private()` forbids it for good, `url_has_secret()` until `--force-external`. Then `asking(name)`,
which records it (false: the read is over, ask no one), and after it `answered()`. Before following what a page named:
`hop_refused(origin, target)`; for the browser `netguard.Guard` with `browser_policy()`, or `guard_requests()` where
that proxy steps aside. One cookie jar a host; `cookies_for_url()` says what may go to an address, and readers get none.
For each hop the headers are made anew for its host, a key and a cookie among them: copy `_fetch_urllib()`.

**Settings.** A variable `READ_PAGE_*` is read where it is used, an empty one meaning unset; one table of all: item
`skill-folder`. `READ_PAGE_SKIP` switches parts off: ask `SKIP`. The files that users install name no switch that takes
a guard of a read down, for an agent at a wall tries whatever it has read: of `READ_PAGE_SKIP` only `env`, `update` and
`tables`; the rest are named in `docs/` alone. `READ_PAGE_TEST_*`: the suites' hooks.

**What is installed.** `caps()` says it, for the read and for the setup report; an advice to install comes from
`ownenv.fix(name, default)`, which says `--setup` for every name that `ownenv.gives()` does not refuse. `readpage.py`
imports curl_cffi and PyMuPDF only through `curl_cffi_requests()` and `pymupdf_quiet()`. The browser's driver is
Playwright: the project installs and advises it alone, and beyond presenting itself as a browser it offers no means to
get past a site's protection. A Patchright the user already has is used, for that was their own choice. Where the code
still differs: item `browser-driver`.

**A test.** `check = Checks()` of `tests/harness.py`, pages from `serve()` or `advsrv.start()`, a read by `run_read()`,
folders by `mkdtemp()`, growth of work by `linear_time()`, at the end `sys.exit(check.done())`; copy `tests/channel.py`.
Older suites have a `check()`, a loader and an `inproc()` of their own, not to be copied: item `tests-architecture`.

## What the skill promises, and what it does not do

The promises to users stand in `README.md`, What it promises; one is added or changed only with the maintainer. Where
the code holds them, and two promises made to an agent (the last two):
- What a read got is said: the chain near the end of `read()` that decides the status, `signals`, `answer.header()`.
- No public reader or archive gets an address without `--allow-external` (or `--force-external`, which implies it): the
  conditions on `external_allowed` in `read()`; no variable grants the flag.
- Only `--setup` installs, on the user's yes; later a video read renews yt-dlp in the environment that `--setup` made.
- Over MCP a file is read only in a page's folder, of the cache or with its manifest: `mcp_server.owned_dir()`.
- No line of `content.md` moves after the first answer, so an outline's numbers stay true: `window_pictures()` rewrites
  a marker on its line.

The skill is for any page not yet read, before a harness's own fetch tool, which gives no proof of what it obtained. A
wall is not fought: `render()` is a headless browser, and no captcha is solved (`docs/fetching.md`, Against a site's
protection). One call reads one address and does not act: no search, no click, no batch, no walk through a site's
section (crawling is another product). Ten pages in one answer are 60 to 70 thousand tokens or a cut; read in turn
they take 26 s, by ten calls at once 3 to 5. To be looked at again when three different callers ask. No package ships
inside the skill (`docs/setup.md`, What stands in the skill's folder; open anew in item `skill-folder`).

## Provisional, and debt

- Only the table model's processes are counted against memory (`tables_fit()`): a second heavy pool needs one count.
- **`readpage.py` is too large, and `read()` strings every step together**, their order held by comments. New logic goes
  into a function outside `read()`, with one call left in it; an early `return finish(...)` skips all that stands below.
- **State of one read in module dictionaries** (`_DOCS`, `_PDF` and more): clear a new one where `read()` starts. One
  written while a document or a page is read has to be a `_PerThread`, as `_ZIPS` is and `_DOCS` is not: the archive's
  copy is read beside the page.
- An architecture critic has not looked at the engine or the tests yet (items `engine-architecture`,
  `tests-architecture`). Small faults known and not yet mended: item `small-faults`.
