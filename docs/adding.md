# Adding a thing to the engine

Every place that a new thing has to be named in, for few checks find one that was left out; and which helper does a
small job. Read the section of what you add. A name without a file is in `scripts/readpage.py`.

## A flag of the command line, and an argument of the tool

Copy `--deny-images` (yes or no), `--alternate` (changes the text) or `--chars` (takes a value).

1. `readpage.py`: argparse in `main()`, and the usage text at the top of the file.
2. `mode_key()` and its call in `read()`, if the flag changes the text: else a saved copy made without it is served.
3. Every caller on its way down: `doc_text()`, for one, has three (the read, a ZIP's member, the archive's copy), and a
   caller left out loses the flag without a word.
4. `CARRIED`, if the command under `next:` has to keep it.
5. `mcp_server.py`: `TOOLS`; `tool_read_url()` (a yes/no argument is one more name in its tuple of flags, which
   `switch()` reads), and `tool_read()` if it acts on a saved folder; `_SWITCH`, or `_VALUED` for a flag with a value,
   so that a row that names the flag names the argument over MCP; the list at the top of the file; the list of arguments
   in `tests/mcp_smoke.py`. A flag with no argument there is a new difference, written into `docs/mcp.md`.
6. A value that cannot be used is named in `ignored`, as an unknown flag is, and the read goes on, in both front ends: a
   flag that a model made up must not lose the call.
7. `README.md` (Flags), `SKILL.md`, `references/answer.md`, `references/mcp.md`; `mcp_server.INSTRUCTIONS`, if an agent
   has to know when to use it.

## A signal, and a row of the answer

1. `manifest["signals"]["x"] = ...`, written so: `tests/props.py` finds the signals by their spelling and holds them
   against the schema, and does not see one set by `update()`.
2. `references/manifest-schema.json` and `references/answer.md`.
3. A row in `answer.header()`, if the agent is to see it. Shorten a page's words before `answer.page_words()`: a row is
   cut at 300 characters, and the closing quote with it.
4. A new row's name goes into `answer._FRAME_ROW`, so that a page's line that imitates it is blanked.
5. A row whose text names a flag is listed in `mcp_server.in_tool_terms()`, or the MCP answer names the command line's
   flag.

A new line of the frame (`── ... ──`): its sentence goes at the end of `answer._SAID_ALWAYS` if no prose would say it,
else at the end of `answer._SAID_STROKED` (at the end, for `_SAID_WHOLE` takes sentences by their position), and it
holds a word that `_FRAME_CUE` finds. A page's own line that says the same is then blanked.

## A type of marker

`tabs.marker()` makes it. Its name goes into `answer.ELEMENT`, and into `tabs.MARKER` and `blockrule.MARKER` if it marks
a place on a page as a tab does; then `references/answer.md`.

## A file of the page's folder

No one list of the files exists: `manifest["files"]` (its keys are closed in `references/manifest-schema.json`), the
`files:` row of `answer.header()`, `SERVICE_NAMES` (a download may not take the name), `prune_unreferenced()` (what a
`--refresh` deletes).

## A worker process that answers many times

Copy `ddworker.Worker`: it joins `_CHILDREN` through `on_start`, so that a killed read ends it, and `main()` closes it
where the others are closed, through its `close()`.

## A public reader

1. A function like `_firecrawl()`: `(url, key, seconds, refresh, got)` gives `(text, the page's status or None, why
   there is no text)`.
2. `READERS`, whose order is the order they are asked in, and `READER_CALLS`.
3. Its key: `READER_KEYS`; `READER_KEY_NAMES`, which stays a literal, for `tools/reader_keys.py` reads it from the
   source; `setup_report()`; `KEY_NEEDED`, if it does not answer without one.
4. If it streams plain text: `STREAMED`, and `streamed_text()`, which takes its envelope off a part.
5. `references/engines.md`, `references/answer.md`, `README.md`.

## A site adapter

In `siteapi.py`: a row of `PATTERNS`; a function like `pubmed()`, which takes `(m, deadline)` and gives `(markdown, raw
answer)`, or None, and the page is then read as any other; `ADAPTERS`; `OUTSIDE`, if the service is not the site's own,
for then it is a public reader and needs the user's consent. A discussion is written by `threads.write()`, and one that
comes in parts calls `deadline.begun()` with the first: copy `x_post()`. Then `references/answer.md`, `references/engines.md`,
`references/endpoints.md`, `README.md`.

## An extractor of HTML

1. A function in `engines.py`, and `engines.RUN`.
2. `EXTRACTORS`: only the text of an engine in this list is shaped after it (dropped blocks, code, the site's chrome).
3. `others()`, and the weighing in `extract()` (the pool, `best_clean`).
4. The table `quality` in `read()` (a name not in it counts as `high`), `_caps_now()`, `setup_rows()`, `gaps()`.
5. `docs/extraction.md`, `references/engines.md`, `README.md`.

## A document format

1. `magic()`, or `zip_subtype()` for a ZIP; `detect_kind()`.
2. `LOCAL_TYPES`, `FILE_EXTS`, `ZIP_DOCS`, and the two patterns of extensions in `read()` (search for `|epub|`).
3. If it is a kind of its own: every condition and tuple of kinds that names `"zip"`.
4. `_doc_text()`, which gives a reader its seconds, and `gaps()`, for a file that no reader here can read.
5. A reader of ours goes into `docreaders.py` (its `read()` and `plain()`) and is run by `own_doc()`, in a process with
   limits, for the files are strangers'; `docreaders._xml()` and `docreaders._Zip` hold a stranger's XML and archive
   within bounds.
6. A test of it must not pass because PyMuPDF read the file instead (`docs/tests.md`).
7. `docs/documents.md`, `references/documents.md`, `README.md`.

## A program of the machine, found on `PATH`

1. The tuple of names in `_caps_now()`; ask for it as `c["cli"].get(name)`. `caps()` keeps its answer for an hour and
   does not see that the skill is newer: refuse a kept one that lacks the name, as `caps()` does by `"passed" in d`.
2. `ownenv.gives()` refuses it, for `--setup` does not bring it; the command that does: `ownenv._SYSTEM`.
3. `setup_rows()` and `gaps()`.
4. `tests/setup_audit.py`: `CLIS`, and its set of what `--setup` does not install.

## A program that calls the skill

A row of the table in `scripts/callers.py`, whose head explains the cells; nothing else in `scripts/` names a program.
1. Its signs: the names its process and its package go by, the variables it sets for a command, the name it gives an MCP
   server. A sign that another program shows too is none. How they are found: `docs/callers.md`; what was tried and is not
   worth its cost: the docstring of `recognised()`.
2. Its limits, as the stand measures them (`docs/callers.md`): a row of `PROGRAMS` in `tools/callers/run.py`. A limit that
   depends on the model gets the least it can be and a `+`.
3. A case in `tests/callers.py` if it is recognised in a new way. What may stand between a program and its command, such as
   a sandbox's starter: `BETWEEN`.

## A setting

A variable `READ_PAGE_*` is read where it is used, an empty one meaning unset. `READ_PAGE_TEST_*` are the suites' hooks.
- Not to be copied: `READ_PAGE_COOKIE_HOURS`, `READ_PAGE_OCR_LANGS` and `READ_PAGE_SKIP` are read once, when their module
  loads, so a suite sets them before its process starts, and an empty `READ_PAGE_OCR_LANGS` counts as set (`ROADMAP.md`,
  small-faults).
- `READ_PAGE_SKIP` switches parts off: ask `SKIP`. `SKILL.md`, `README.md`, `references/` and the answer name of it only
  `env`, `update` and `tables`, for an agent at a wall tries whatever it has read; any other is named in `docs/` alone.
- One that a user is to know: `README.md` and the file of `references/` on its subject.

## A component of `--setup`

- A Python package: `TOP` of `envsetup.py` and `PINS` of `tools/setup_lock.py`, which makes the lock (`docs/setup.md`).
- Anything else: a version with its hash, a method of `Work`, a step in `Work.go()` and its name in `STEPS`, and
  `ownenv._tools()`, or no read finds it.
- Both: `envsetup.check()`; `PARTS` there and in `tools/ci_install.py`, if the report calls it otherwise;
  `ownenv.gives()`, if some machine cannot have it; `_caps_now()`; `setup_rows()`; `gaps()`; `docs/setup.md`,
  `references/engines.md`.

## A suite

`OFFLINE` in `tools/run_suites.sh` and, if it needs nothing that `--setup` does not bring, in `tools/ci_install.py`; a
step in `.github/workflows/tests.yml` and in `macos.yml`. A check of a subject that has a suite goes into that suite.

## The helper for a small job

- **HTML, to find or strip**: the one-pass scans of `tabs.py` (`NextAt`, `tag_scan()`, `first_element()`, `tags_out()`,
  `comments_out()`, `strip_tags()`); copy `_page_h1()`. A tree only where nesting matters. Match a tag's name with
  `(?ai)`: under `(?i)` alone `ſ` is an `s` and `ı` an `i`.
- **An attribute of a tag in hand**: `docreaders._attrs()`, not `_attr()`, which cuts `Don't` at its apostrophe and
  takes `data-src` for `src`. Both see quoted values alone: `<html lang=en>` gives nothing.
- **A page's visible text**: `engines.visible_text()`.
- **Markdown**: a code fence by `blockrule.fence_after()` on the stripped line, or `blockrule.spans()` for all of them,
  by CommonMark's rule, not by a toggle on three backticks as in `answer.headings()`. A heading: `answer.heading_of()`.
- **A raised figure or letter** (10⁶, a note's number): the piece is marked by `docreaders.up()`, and
  `docreaders.raised_figures()` on the whole text writes `^` or nothing; the rule is `docreaders.raised()` alone.
- **A discussion**, of any site: `threads.message()` for each message, `threads.write()` for the text; `threads.plain()`
  for words that are not Markdown, `threads.when()` for a moment.
- **A table from rows of cells**: `docreaders.md_table()`; in `officexml.py` a row is `row_line()`.
- **A page's bytes**: `smart_decode()`; an encoding a page declares: `intl.codec_of()`.
- **What a page says of itself in data** (JSON-LD): `ld_json()`, in one pass, each script parsed by `ld_load()`; what is
  said in its video, from there: `with_transcript()`.
- **The archive's copy in place of a page that is gone or walled**: `archive_answer()`, with the reasons to refuse one
  (`archived_copy_why()`); a copy's date and age in words: `answer.copy_date()`.
- **How many comments a page counts and its text holds**: `comments_left()`; in a copy without its HTML `comments_missing()`.
- **The address of a page's next part**, safe to print: `next_part()`.
- **The user's languages**: `intl.user_langs()`.
- **An address**: `intl.iri_to_uri()` before it is asked; `host_of()` for its host as a key.
- **A path**: `ownenv.shown()` in an answer, `ownenv.fs_path()` back from one, `ownenv.arg_text()` for words of the
  command line.
- **Counting words** where a count decides something: `words_of()`, for `split()` sees a Chinese page as a few words.
- **A list of phrases** is matched on `fold()`ed text.
- **Files**: `human_bytes()` for a size in words, `spool_to_file()` for a body of unknown size, `server_file_name()` for
  a name that a server chose, `body_bytes()` for a fetched body that may be on disk.
- **OCR**: `ocr_pages()` for scanned pages, `ocr_picture()` for one picture, `intl.script_pack()` for the pack of a
  text's script.
- **The machine**: `hostmem.free_memory()`, which counts cgroups and Windows jobs; `pdftables.cpus()`, the CPUs that
  this process may use.
