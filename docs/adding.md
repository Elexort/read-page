# Adding a thing to the engine

Every place that a new thing has to be named in, for few checks find one that was left out; and which helper does a
small job. The parts and the mechanisms are in `ARCHITECTURE.md`, and what a change's documents are in `CLAUDE.md`,
Rules. A name without a file is in `scripts/readpage.py`. The function to copy is named where there is a good one.

## A flag of the command line, and an argument of the tool

Copy `--deny-images` (yes or no), `--alternate` (one that changes the text, so step 2 is for it) or `--chars` (it takes
a value): a search for the name in `readpage.py` and `mcp_server.py` shows every place.

1. `readpage.py`: argparse in `main()`, and the usage text at the top of the file. A value that cannot be used goes into
   `args.ignored` there, and the read goes on with the default.
2. `mode_key()` and its call in `read()`, if the flag changes the text: else a saved copy made without it is served.
3. Pass it down as a parameter, to every caller of the function that needs it: `doc_text()`, for one, has three (the
   read, a ZIP's member, the archive's copy), and a caller left out loses the flag without a word.
4. `CARRIED`, if a page read again under a continuation needs it (never one that fetches anew, nor `--force-external`).
5. `mcp_server.py`: `TOOLS`; `tool_read_url()` (a yes/no argument is one more name in its tuple of flags); `_SWITCH`, or
   `_VALUED` for a flag with a value, so that a row that names the flag names the argument over MCP; the list at the top
   of the file; and the list of arguments in `tests/mcp_smoke.py`. A flag without an argument there is a new difference
   between the two front ends: it is agreed with the maintainer first and written into `docs/mcp.md` (How it differs
   from the command line).
6. `README.md` (Flags), `references/answer.md`, `references/mcp.md`; `CHANGELOG.md`, under "Unreleased"; `SKILL.md` and
   `mcp_server.INSTRUCTIONS`, if an agent has to know when to use it.

## A signal, and a row of the answer

1. `manifest["signals"]["x"] = ...`, written so: `tests/props.py` finds the signals by their spelling (`SIGNAL_WRITES`)
   and holds them against the schema; it does not see one set by `update()`.
2. `references/manifest-schema.json` and `references/answer.md`.
3. A row in `answer.header()`, if the agent is to see it: without one it reaches only who reads the manifest (how the
   skill words its own lines: `docs/answer.md`, The lines around the text). A page's words in it are shortened first and
   then quoted by `answer.page_words()`: a row is cut at 300 characters, and a closing quote with it.
4. A new row's name goes into `answer._FRAME_ROW`, so that a page's line that imitates it is blanked.
5. If its text names a flag: its name in the list of `mcp_server.in_tool_terms()`, or the MCP answer names the flag of
   the command line.

A new line of the frame (`── ... ──`): its sentence goes at the end of `answer._SAID_ALWAYS` if no prose would ever say
it, else of `answer._SAID_STROKED`, for a page's own line that says the same is blanked by the first. It is written as
its neighbours are and has to hold a word that `_FRAME_CUE` finds (`docs/answer.md`, A page's line that imitates the
frame).

## A type of marker

`tabs.marker()` makes it. Its name goes into `answer.ELEMENT`, and, if it marks a place on a page as a tab does, into
`tabs.MARKER` and `blockrule.MARKER`; then `references/answer.md`.

## A file of the page's folder

`manifest["files"]`, `materialize()`, `SERVICE_NAMES` (a download may not take its name). No one list of them exists.
How an old one is cleared away: ask the lead first (`ROADMAP.md`, safe-reads).

## A worker process that answers many times

Copy `ddworker.Worker`. It starts its own process, not through `run()`, and joins `_CHILDREN`, so that a killed read
ends it. It is closed in `main()`, where the others are: end the process, wait for it, then join the thread that reads
its pipe, or Python's exit crashes on Windows. One that takes much memory is counted with the table model's
(`tables_fit()`).

## A public reader

1. A function like `_firecrawl()`: `(url, key, seconds, refresh, got)` gives `(text, the page's status or None, why
   there is no text)`.
2. `READERS`, whose order is the order they are asked in, and `READER_CALLS`.
3. Its key: `READER_KEYS`; `READER_KEY_NAMES`, which stays a literal, for `tools/reader_keys.py` reads it from the
   source; `setup_report()`; `KEY_NEEDED`, if it does not answer without one.
4. If it streams plain text: `STREAMED`, and `streamed_text()`, which takes its envelope off a part.
5. `docs/fetching.md` (Readers), `references/engines.md`, `README.md` (Engines; Keys).

## A site adapter

Only after the maintainer's word: the skill does by a rule for any site what it can. In `siteapi.py`: a row of
`PATTERNS`; a function like `pubmed()`, which takes `(m, deadline)` and gives `(markdown, raw answer)`, or None, and the
page is then read as any other; `ADAPTERS`; and `OUTSIDE`, if the service is not the site's own, for then it is a public
reader and needs the user's consent. It asks through `siteapi.get_text()`, which has a size limit.

## An extractor of HTML

1. A function in `engines.py`, and `engines.RUN`.
2. `EXTRACTORS`: the text of an engine in this list alone is given the steps that shape it (blocks, code, the site's
   chrome).
3. `others()` and the weighing in `extract()` (the pool, `best_clean`).
4. The table `quality` in `read()`, `_caps_now()`, `setup_rows()`, `gaps()`.
5. `docs/extraction.md`, `references/engines.md`, `README.md` (Engines).

## A document format

1. `magic()`, or `zip_subtype()` for a ZIP; `detect_kind()` (the header's type and the extensions).
2. `LOCAL_TYPES`, `FILE_EXTS`, `ZIP_DOCS`, and the two patterns of extensions in `read()` (search for `|epub|`).
3. If it is a kind of its own: every condition and tuple of kinds that names `"zip"`.
4. `_doc_text()`, which gives a reader its seconds (`secs`), and `gaps()`, for a file that no reader here can read. The
   reader itself in `docreaders.py` (its `read()` and `plain()`), run by `own_doc()` in a process with limits, for the
   files are strangers' (`docs/documents.md`, The skill's own readers); `docreaders._xml()` and `docreaders._Zip` hold a
   stranger's XML and archive within bounds. `--setup` gets no markitdown and no pandoc for it (there, Why no
   markitdown and no pandoc).
5. A test that cannot pass because PyMuPDF read the file instead (`docs/tests.md`, What a check must be).
6. `docs/documents.md`, `references/documents.md`, `README.md` (Engines).

## A program of the machine, found on `PATH`

1. The tuple of names in `_caps_now()`; ask for it as `c["cli"].get(name)`. `caps()` keeps its answer for an hour and
   does not see that the skill is newer: refuse a kept one that lacks the name, as `caps()` does by `"passed" in d`.
2. `ownenv.gives()`: a name it does not refuse is advised as `readpage.py --setup`, which does not bring this one. The
   command that does, by the machine's package manager: `ownenv._SYSTEM`.
3. `setup_rows()`, the setup report; `gaps()`, the rows `missing:` and `improve:`.
4. `CLIS` in `tests/setup_audit.py`, and its list of what `--setup` does not install.
5. The call: `run_tool()`, as `ARCHITECTURE.md` (A child process) has it.

## A component of `--setup`

- A Python package: `TOP` of `envsetup.py` and `PINS` of `tools/setup_lock.py`, which makes the lock (`docs/pins.md`).
- Anything else: a version with its hash, a method of `Work`, a step in `Work.go()` and its name in `STEPS`, and
  `ownenv._tools()`, or no read finds it.
- Both: `envsetup.check()`; `PARTS` there and in `tools/ci_install.py`, if the report calls it otherwise;
  `ownenv.gives()`, if some machine cannot have it; `_caps_now()`; `setup_rows()`; `gaps()`; `docs/setup.md`.

## A suite

`OFFLINE` in `tools/run_suites.sh`, the list in `tools/ci_install.py`, a step in `.github/workflows/tests.yml` and in
`macos.yml`. It ends with `sys.exit(check.done())`. A check of a subject that has a suite goes into
that suite.

## The helper for a small job

- **HTML, to find or strip**: the one-pass scans of `tabs.py` (`NextAt`, `tag_scan()`, `first_element()`, `tags_out()`,
  `comments_out()`, `strip_tags()`); copy `_page_h1()`. A tree only where nesting matters. A tag's name is matched with
  `(?ai)`: under `(?i)` alone `ſ` is an `s` and `ı` an `i`.
- **An attribute of a tag in hand**: `docreaders._attrs()`, not `_attr()`, which cuts `Don't` at its apostrophe and
  takes `data-src` for `src`. Both see quoted values alone: `<html lang=en>` gives nothing. **A page's visible text**:
  `engines.visible_text()`.
- **Markdown**: a code fence by `blockrule.fence_after()` on the stripped line, or `blockrule.spans()` for all of them,
  by CommonMark's rule; the toggles on three backticks, as in `answer.headings()`, are not to be copied. A heading:
  `answer.heading_of()`.
- **A table from rows of cells**: `docreaders.md_table()`, which escapes `|` and makes a line break in a cell a space
  (None for one column). Word, Excel and PowerPoint tables are bare `a | b` lines still: `ROADMAP.md`, table-form.
- **A page's bytes**: `smart_decode()`; an encoding a page declares: `intl.codec_of()`. **The user's languages**:
  `intl.user_langs()`.
- **An address**: `intl.iri_to_uri()` before it is asked; `host_of()` for its host as a key. **A path**:
  `ownenv.shown()` in an answer, `ownenv.fs_path()` back from one, `ownenv.arg_text()` for words of the command line.
- **Counting words** where a count decides something: `words_of()`, for `split()` sees a Chinese page as a few words.
  **A list of phrases** is matched on `fold()`ed text.
- **Files**: `human_bytes()` for a size in words, `spool_to_file()` for a body of unknown size, `server_file_name()` for
  a name that a server chose, `body_bytes()` for a fetched body that may be on disk.
- **OCR**: `ocr_pages()` for scanned pages, `ocr_picture()` for one picture, `intl.script_pack()` for the pack of a
  text's script.
- **The machine**: `hostmem.free_memory()`, which counts cgroups and Windows jobs; `pdftables.cpus()`, the CPUs that
  this process may use.
