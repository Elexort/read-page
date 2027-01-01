# Architecture

How read-page is built, and the accepted way of each job it needs again and again: do such a job in the way named here,
not in a second one. A name without a file is in `scripts/readpage.py`. The details of a subject are in its file of
`docs/`. "Item `x`" is an item of `ROADMAP.md` that is still to settle the matter: until then do as the line says, and
leave the code's other ways as they are.

## The parts

**One engine, two front ends.** `scripts/readpage.py` is the command line and the whole read: it turns one address or
file into a page's folder (`content.md`, `page.md`, `manifest.json`, pictures) and prints the answer.
`scripts/mcp_server.py` starts `readpage.py --json` for each call of its tool `read_url` and renders that folder with
the same `answer.render()`; its tool `read` renders a saved folder itself, and starts `readpage.py` only for pictures
not yet fetched. The server still words some of the answer by itself (the notes on pictures and screenshots, the call
under `next:`): that is to go into shared code (item `mcp-one-answer`), so add no such text to `mcp_server.py`. The
names that `docs/adding.md` lists do go there.

**Whose Python.** The engine runs on any Python from 3.8 up that the user has, with the standard library alone; every
other library is optional and imported where it is used. `--setup` brings a Python of its own with those libraries, and
a read then goes on under it, but nothing may lean on its being there.

**Dependencies go one way.** Of the modules only `mcp_server` loads `readpage`; what another needs of the read is passed
in. `ownenv` and `envsetup` run before any library exists.

**Few files in `scripts/`**, for some harnesses list every file of a skill's folder to the model at each load. New logic
with a subject of its own may have a module, decided case by case (item `skill-folder`); no file for one small function.
A read writes nothing there, compiled Python included. Nothing in `scripts/` or `references/` may need `tests/`,
`tools/` or `docs/`: users install `main`, which has none of them.

| Module of `scripts/` | Responsible for |
|---|---|
| `readpage.py` | the command line, fetching, browser, documents, OCR, readers, video, pictures, statuses, cache |
| `mcp_server.py` | MCP over stdio: arguments, cancelling, four calls at once, what one result may carry |
| `answer.py` | the answer's text: header rows, window, outline, a quote's search, blanking of lines that imitate it |
| `callers.py` | which program called, and how much of an answer it passes on: a table on top, the recognising below |
| `budget.py`, `debuglog.py` | the read's clock and the record of its steps; the debug log |
| `ownenv.py`, `envsetup.py` | how a run enters the environment, which fix to advise, what the system lets the browser's sandbox have; the work of `--setup` |
| `intl.py` | encodings, IDNA and IRI, the user's languages, a text's script |
| `engines.py`, `xchild.py`, `ddworker.*` | the Python extractors; the process of one; defuddle's node process |
| `blockrule.py`, `sitechrome.py` | puts back blocks an extractor dropped; drops a site's menu before the text |
| `tabs.py` | markers of tabs, sections, selects; also the one-pass HTML scans the other modules use |
| `pictures.py`, `mdtable.py` | picture markers and names; an HTML table to Markdown |
| `subtitles.py`, `lake.py`, `siteapi.py` | subtitles to text; Yuque's documents to HTML; a site's own API |
| `threads.py` | a discussion as text, of any site: who said what, when, to whom; no other way of writing it |
| `docreaders.py` | EPUB, ODT, ODS, ODP, RTF with the standard library, in a process with limits; the door to `officexml` |
| `officexml.py` | Word, Excel, PowerPoint from their XML: numbers as shown, links, notes, lists, charts, what is hidden |
| `pdftables.py`, `hostmem.py` | the PDF layout model's process, a PDF page's text; free memory and CPU classes |
| `netguard.py`, `settle.py`, `screens.py` | the browser's guard proxy; when a page is done; screenshots |

**One read, in order:**

1. `ownenv.use()`, before the other imports.
2. `main()` takes the flags; `read()` starts the clock and the log and locks the page's folder. A `--from` goes straight
   to `finish()`.
3. Consent, decided once: whether public readers and the archive may get this address. Then a fresh saved copy made with
   the same flags (`cached()`) goes straight to `finish()`: the page is not asked again.
4. The first source that applies: a video (`video_text()`), a site's API (`siteapi.read()`), a file of this machine,
   HTTP (`fetch_http()`), once more with a slash more or less at the address's end where it was refused or not found
   (`fetch_other_form()`). When the page is gone (one whose address goes to the site's home page is) or its server dead,
   readers or the archive start at once, if step 3 allows; at a wall they wait for the browser's turn (`readers_wait()`),
   so that no address leaves the machine for a page it opens.
5. By kind (`detect_kind()`): media; plain text as it is; a document (`doc_text()`); HTML (`extract()`).
6. While the text is not good enough, or as a flag asks: the browser (`render()`), readers (`external_read()`), the
   archive (`archived_text()`): before the readers for a 404 or 410, beside them at a wall, where their copy goes first
   (`may_archive`).
7. The text's shape: dropped blocks, code, the site's chrome, pictures. A reader's text is judged by itself, not by the
   HTML that this machine was given (`text_html`, `page_html`). Then `content.md` and `page.md` are written.
8. Status, reason, advice, `store_cache()`, `finish()` (pictures, manifest, answer); `main()` ends the workers.

## Mechanisms

**Adding a thing.** A flag, a signal or a row of the answer, a marker, a reader, a site adapter, an extractor, a
document format, a program of the machine, a file of a page's folder, a worker process, a component of `--setup`, a
suite: each is named in several places, and few checks find one left out. Its section of `docs/adding.md` lists them.

**A small job** (HTML to find or strip, a table, a discussion's message, a raised figure as 10⁶, a page's bytes, an
address, a path, a count of words) has its helper: the last section of `docs/adding.md`. No pattern with `.*?` or
`[^>]*` over a whole page: on unclosed tags it takes quadratic time.

**A child process.** `run()`, or `run_tool()` for a program found on `PATH`: it never raises, and at the timeout
it ends the whole tree, which `subprocess.run(timeout=)` does not. Copy `in_child()` for a module of ours,
`_picture_osd_cmd()` for a program. A worker that answers many times: `docs/adding.md`.
- Always give the timeout, from `budget.cap()`: the default, 120 s, is longer than a read.
- A program is looked for by `which()`, outside `readpage.py` by `ownenv.find_program()`, never by `shutil.which()` or
  by its bare name; one of Windows itself is `ownenv.system_program()`. It works in a folder of ours or of the
  system's, not in the caller's, so its paths are absolute.
- By a list of arguments, never through a shell, for a page may choose an argument's text; a `.cmd` or `.bat` by
  `run_tool()` alone, which quotes for cmd.exe or refuses. A path that a program or a library cannot take:
  `docs/languages.md`.
- A browser is started by the ways that `sandbox_ways()` gives, in turn, in the order of `browser_order()`; one start without
  Playwright is `chrome_prints()` (`docs/fetching.md`, The browser). A variable for one program alone: `run_tool(env=)`.
- Nothing of a read may start after it has ended (in a thread ask `read_over()`) or outlive it; one exception is a
  video read's look for a newer yt-dlp.
- Not to be copied: `mcp_server`, `ownenv`, `hostmem` and `envsetup` start theirs without `run()` (item `skill-folder`).

**The deadline.** A read has 55 s, for MCP clients give up at about 60; the last 6 are for the dropped blocks, the
pictures and the answer, and `budget.cap()` leaves them out already. A step asks `budget.cap()` for its seconds, keeps
to them by itself (`budget.py` stops nothing), keeps what had arrived by then and ends with `budget.record()`: copy the
site API's step in `read()`. A call that may block goes through `bounded()` or `Background`, whose thread is left
running when the time is up, so what it calls may change nothing shared. No thread pools: Python waits for them at its
exit. How a bound is sized, and `--download`: `docs/deadline.md`.

**The debug log.** `debuglog.exc(where, e)` in every `except` that goes on, `trace()` for an event,
`debuglog.log("decide", ...)` for a decision with its inputs; an address through `debuglog.mask_url()`. The answer never
holds any of it. A library that writes to stdout or stderr is silenced at its source, as in `pymupdf_quiet()`: stdout is
the answer, and harnesses show stderr beside it.

**Telling the agent something.** What is found goes into one dict, `manifest`; `answer.header()` makes the rows from it.
- One `if`/`elif` near the end of `read()` decides the status and `status_reason` (`docs/statuses.md`). An early return
  sets the status itself, with the reason in `status_reason` or `signals.limit`.
- `advice` is one line, the next step, cut at 400 characters: what to do goes first, for an agent does at once and to
  the letter what it names (`docs/answer.md`). One that ends with an address goes through `fitted()`, for an address that
  is cut still looks like one. A flag that sends the address out is worded by `flag_step()`, `fragment_advice()` or
  `refused_said()`, not by hand, as two older lines in `read()` do.
- What a model must know to act on it is said twice: in `SKILL.md`, and in `mcp_server.INSTRUCTIONS` or `TOOLS`, for a
  model with MCP alone never reads `SKILL.md`.

**The size of an answer.** `answer.limits(chars, passes)` makes it of the size asked for and of what the calling program
passes on (`caller_passes()` on the command line, `_CLIENT` in the server); whatever prints a page's text renders within
it, and `answer.carried()` says what `next:` names. What is known of a program is a row of `callers.TABLE`, with no `if`
for a program anywhere else. A sign that may name the wrong program is worse than none: a larger answer than the caller
passes on comes cut. The suites run as "no program known" (`tests/harness.py`). More: `docs/callers.md`, `docs/answer.md`.

**Files of a page.** `page_dir(url)` is a page's folder in `cache_root()`, which is a folder of our own inside the one that
`READ_PAGE_CACHE` names: that one may hold anything of the user's, and here old folders are deleted. A page's text goes into
`content.md` and `page.md` by `write_view()` alone, which blanks the lines that imitate the answer's frame; any other text by `write_text()`. A file
that others may read meanwhile goes under a temporary name, then `replace_file()`: copy `_jar_write()`. A scratch file:
`mkstemp(dir=ascii_stage_root() or None)`, removed in a `finally`. Files are deleted by the look of their names
(`prune_unreferenced()`, `dead_parts()`) in a page's folder of the cache alone: any other may hold the user's own. Until
it is whole, a file there has the name that `part_name()` gives.

**A page over HTTP.** `fetch_http()`: one deadline, every redirect checked, one dict as the result, no exception for a
failed network; `fetch_page()` for the page a read is about, for it asks again without old cookies at a wall. A loop
that reads a page's body goes through `above_floor()`. A place of `read()` that goes on with another fetch's answer calls
`note_tls()`, and what a page read past its server's certificate names is asked inside `no_session()`. Why, the three
clients inside and the functions of the other fetches: `docs/fetching.md`, HTTP.

**What may leave the machine.** `external_allowed` in `read()` is the one decision whether a public service may get the
address: `host_is_private()` forbids it for good, `url_has_secret()` until `--force-external`, and no variable grants
`--allow-external` or `--force-external`. Then `asking(name)`, which records it (false: the read is over, ask no one),
and after it `answered()`; the request itself through `opener(siteapi.OwnHost)`, for a redirect would take the key
along. Before following what a page named: `hop_refused(origin, target)`. One cookie jar a host; `cookies_for_url()`
says what may go to an address, and readers get none. For each hop the headers are made anew for its host, a key and a
cookie among them.

**Settings.** A variable `READ_PAGE_*` is read where it is used, an empty one meaning unset; the three that are not, and
where a new one is told: `docs/adding.md`, A setting. No text that an agent may read (`SKILL.md`, `README.md`,
`references/`, the answer) names a switch that takes a guard of a read down: at a wall it tries whatever it has read.

**What is installed.** `caps()` says it; an advice to install comes from `ownenv.fix(name, default)`. `readpage.py`
imports curl_cffi and PyMuPDF only through `curl_cffi_requests()` and `pymupdf_quiet()`.

**A test.** Copy `tests/channel.py`; the helpers are in `tests/harness.py`. The older suites' own `check()`, loader and
`inproc()` are not to be copied (item `tests-architecture`). More: `docs/tests.md`.

## What the skill promises, and what it does not do

Beside what `README.md` promises to users, two promises hold for an agent:
- No line of `content.md` moves after the first answer, so an outline's numbers stay true: `window_pictures()` rewrites
  a marker on its line.
- Over MCP a file is read only in a page's folder of the cache, and only the page's own: `mcp_server.owned_dir()`,
  `page_file()`.

A wall is not fought, and no captcha is solved (`docs/fetching.md`, Against a site's protection). One call reads one
address and does not act: no search, no click, no walk through a site's section, no batch (ten pages in one answer are
more than a client takes). No package ships inside the skill (`docs/setup.md`; open anew in item `skill-folder`).

## Provisional, and debt

- **`readpage.py` is too large, and `read()` strings every step together**, their order held by comments. New logic goes
  into a function outside `read()`, with one call left in it; an early `return finish(...)` skips all that stands below.
- **State of one read in module dictionaries** (`_DOCS`, `_PDF` and more): clear a new one where `read()` starts. One
  written while a document or a page is read has to be a `_PerThread`, as `_ZIPS` is and `_DOCS` is not: the archive's
  copy is read beside the page.
