# The engine's architecture: what a survey of the code found

The code at 74c2bb9, read by an agent and in places run (marked "ran": by a small script on the module's own
functions, no suite). It is the critic's start and not a verdict: no architecture critic has looked yet. Lines are
those of 74c2bb9. The costs: S, a few places and a test; M, ten to thirty places in several files, or a measurement
first; L, a part rewritten in steps, each reviewed. What the faults among this harm in a user's hands is in
`safe-reads` and `small-faults`; shared helpers wait in `skill-folder`.

## 1. `readpage.py`: 14 518 lines, and `read()` with 1 708 of them

`read()` strings together, in this order: the per-read state cleared by hand; `--version`, `--caps`, the setup report;
the address or file; the folder and its lock; consent; a fresh copy; a manifest begun; a video; a site's API; Google's
export or HTTP; the early rescue tiers; media and too large; documents and scans; plain text; HTML with a refresh hop;
the browser; the readers; the archive; the text's shaping; the counts; the signals; the chain of statuses; the advice.

What this means in practice:
- About 250 local names in one scope and no inner function: a step can read and change whatever an earlier one left
  (`f`, `text`, `engine`, `html`, `kind`, `final`). Moving a step means finding out by reading which of them it needs.
- 11 early `return finish(...)` beside the last one (lines 12499, 12574, 12714, 12779, 12806, 12827, 12838, 12933,
  12958, 12989, 13136). A step added near the end is skipped by them; `manifest["status"]` is set in 24 places and
  `content` built by hand in 4.
- When the fetched answer is replaced by a better one, its signals are copied by hand and unevenly: `partial` in the
  first place only.
- The five conditions of consent stand in `read()`, not in the services: a sixth call that forgets one sends an
  address out.
- No test can call a step alone; every check of `read()` is a whole read.

What is already a separable part of the file (own state, few names from outside):

| Lines | Part | Leans on | How hard |
|---|---|---|---|
| 7187-8690 | PDF tables and scans | `TablesWorker`, `budget`, `caps()` | easy |
| 4872-6084 | archives, damaged Office files, Word/Excel/PowerPoint | `_PerThread`, `docreaders`, `budget` | easy |
| 9997-10505 | video, subtitles, transcripts | `run()`, cookies, `_VIDEO` | easy |
| 6087-6977 | OCR | `run_tool()`, stages, `caps()` | easy |
| 11174-12060 | pictures: finding, fetching, markers | cookies, `opener()`, `store_cache()` | middle |
| 1900-2230 | cookies | `file_lock()`, `host_of()` | easy, after the helpers |
| 672-1070, 1571-1860 | files, locks, stages, processes, cache | nothing above them | easy; the base of all others |
| 9662-9978 | the rules about addresses | `intl` | easy; `netguard` and tests use it |
| 8987-9660 | readers and archive | `asking()`, `extract()` | middle |
| 304-670, 10750-11050 | walls, statuses, logins, paywalls | `fold()`, `words_of()` | middle |
| 2301-3190 | fetching a page | cookies, rules | middle; best with `one-page-fetch` |
| 4136-4869 | the browser | `netguard`, `screens`, `settle` | middle |
| 3192-4133 | extraction | `tabs`, `engines`, defuddle's worker | hard: shares `_TABS`, `_DD` with `read()` |
| 12062-14518 | `main()`, `read()`, `finish()` | everything | last |

- **What it hampers.** Two workers cannot change the file side by side. A part cannot be read without searching 14 000
  lines. A new source, format or status touches `read()` in several places far apart.
- **Cost: L**, in steps that each stand alone. First the base (files, processes, rules about addresses), for all
  others import it; then one part a time, moved and not rewritten. The suites patch functions of the loaded
  `readpage`: a moved function has to be patched in its new module, so its tests move with it. `read()` last: into
  steps that take and return one record of the read.
- **Two limits.** Whatever moves stays in `scripts/`, plain modules, nothing to install; each file more is listed by
  some harnesses to the agent, so regions of a thousand lines, not of fifty. What one module more costs a read's start
  was not measured: measure it on the first step (`docs/tests.md`, The weak-laptop emulation).
- **Until then.** New logic: a function outside `read()`, one call inside. A fix inside `read()`: check the 11 early
  returns. Do not move a part along with another change.

## 2. No small modules below `readpage.py`

What any part needs (run a program, lock, write a file, a tag's attribute, a line of Markdown, a setting) lives in
`readpage.py`, which no module may import, or in a module of another name (`tabs.py` for HTML scans). So each module
makes its own, and a fault mended in one copy stays in the others: at least six cases were found (the 250 MB limit,
broken transfers in `envsetup.fetch()` but not in urllib's channel, `alive()`, the `(?ai)` rule of a pattern, and
more). Cost: M, one or two modules of 100 to 300 lines. It waits for `skill-folder`.

## 3. State of a read in module dictionaries

- **Where.** `_TABS`, `_PDF`, `_DOCS`, `_VIDEO`, `_ZIPS`, `_OFFICE`, `_DD`, `_ASKED`, `_OVER` and more, cleared by
  hand in `read()`, `read_begins()` and `tables_reset()`; `_TABS` by nobody. Only `_ZIPS` and `_OFFICE` are kept apart
  by thread (`_PerThread`).
- **What it hampers.** The archive's tier extracts beside the live page, and both write `_TABS["last"]`,
  `_PDF["converter"]`, `_DOCS["spent"]`: the answer may count another page's tabs or name the wrong converter (read,
  not run). A second read in one process needs the list of what to clear.
- **Cost.** S for `extract()` to return its tabs; M for all: one object made by `read()` and handed down.
- **Until then.** Return the value. If it must be global: clear it where the others are cleared, `_PerThread` when a
  tier beside may touch it.

## 4. Telling the agent: `advice`, `signals`, `status` by hand

- **Where.** `advice` is set in about 41 places and prefixed in six; a later `if` overwrites one; the header cuts it
  at 400 characters (`answer.header()`). Signals reach the agent only by a row written by hand in `answer.header()`;
  `tests/props.py` knows a signal by its spelling in the code, so the two set by `update()` escape the check against
  the schema. The names of flags in advice are turned into MCP's by patterns over a list of fields
  (`in_tool_terms()`).
- **What it hampers.** A new line of advice may silently lose, or be lost to, another. A new signal is forgotten in
  one of four places.
- **Cost.** M: a list of advice with weights, joined once; one table of signals (name, text, where shown).
  `tests/statuses.py` covers the wording.
- **Until then.** The step to take goes first in the line.

## 5. Lists kept in several places

- **Where.** The suites, the engines and the rule of "green" (`tools/run_suites.sh`, `tools/ci_install.py`,
  `tests.yml`, `macos.yml`, `docs/tests.md`); the files of a page's folder; the kinds of documents; the readers' keys; the
  extractors (`EXTRACTORS`, `others()`, `best_clean`, `quality`, `setup_rows()`); a component of `--setup` (about ten
  places).
- **What it hampers.** "Adding a thing" is a walk over places that no check watches. `macos.yml` already lacks
  `environment.py`.
- **Cost.** S each: one list that the rest reads, or a test that they agree where a file cannot read another.

## 6. One job done in more than one way, with one plain answer

Cost S unless said. Those that another item holds are named with it; the others are `small-faults`' to mend, and need
no plan of the whole.

- **Settings**: `skill-folder`; the three that do not do what they say, `small-faults`.
- **Scans of HTML**: `slow-and-repeat-reads`. **An attribute of a tag**: `small-faults`, its helper `skill-folder`.
- **The page's first heading, by which a "not found" page is told**: `headline-and-date`.
- **Whether a line is code**: `words-and-code-form`.
- **The skill's name to a server**: `pick-rule-and-small-fixes`.
- **JSON-LD** is read by three rules (`page_meta()` unescapes first and is strict, `paywall_signal()` does neither,
  `shipped_state()` passes it over). The same block gives a paywall sign and no author (ran); 9 saved pages. Answer:
  one `ld_objects(html)`.
- **The process-group flags**, word for word in three places of `readpage.py` and one of `mcp_server.py`. Answer: one
  constant.
- **Waiting for a blocking call**: `bounded()`; `transcript_video()` writes it again. Answer: `bounded()`.
- **stdin of a child**: `run()` leaves it inherited, ten others give `DEVNULL`. A child Python hangs on it when the
  parent is an MCP server (ran). Answer: `DEVNULL`; no command reads it.
- **The size of a thing in words**: `human_bytes()` is `pictures.size()` (`4K`), `tabs._human()` is `answer._human()`
  (`4.0 KB`), and two more. One answer may show both. Answer: `pictures.size()`, but `--setup`'s own.
- **Constants written twice**: `TAG_MAX` and `SHEET_ROWS` (`docreaders.py`, `readpage.py`), 3 MB of HTML
  (`readpage.py`, `tabs.py`), a model's largest picture (`mcp_server.py`, `screens.py`, `readpage.py`). Answer:
  import.
- **An EPUB's package**: `docreaders._epub_parts()` reads any prefix and quote, `epub_image_order()` does not, so such
  a book's pictures lose their order (ran). Answer: the first's patterns.
- **The types of a marker** stand in six places (`tabs.py`, `blockrule.py`, `answer.py` twice, `readpage.py` twice).
  Answer: one list in `tabs.py`, the patterns built from it.
- **Which kinds of file are documents**: eight lists in `readpage.py`, two of them word for word, each of the others
  different; `ods` and `odp` are missing from four. Answer: one table of extension, type and kind.
- **Reading `manifest.json`**: `load_manifest()` (12 calls) and three places by hand. Answer: the function. How it is
  written: `small-faults`.
- **What a page's folder holds**: four lists in `readpage.py`, each different, and names joined by hand in eight
  places. Answer: one table (name, who writes it, what it is for), which every step that goes over the folder asks. M;
  it waits for `safe-reads`.
- **WebVTT**: `subtitles.py` and `vtt_to_text()`, an older copy with a fault (`small-faults`). Answer:
  `subtitles.py`'s reader.
- **Finding the proxy**: `small-faults`.
- **The next step for the agent**, **lists kept by hand**: 4 and 5 above.
- Five more touch what a read keeps and sends: the maintainer's private notes.

## 7. Differences that are justified

Looked at and left; each needs no more than a line in `ARCHITECTURE.md`.

- Processes started past `run()`: `ddworker.py` and `TablesWorker` (a dialogue, not one call), `mcp_server.py` (a call
  must be cancellable), `ownenv.py` and `hostmem.py` (may not import `readpage`).
- Three job objects of Windows (`ownenv.py`, `hostmem.py`, `docreaders.py`): end a tree, read a limit, set a limit.
  `ownenv.py` should look at its call's result.
- Two guards of the browser, `netguard` and the request rule: a machine's own proxy leaves no room for ours.
- `envsetup.fetch()` beside the engine's clients: it runs before anything is installed and holds hashes.
- `docreaders.py`'s own HTML tree, decoder and marker: a process with `-I -S` for files of strangers. It does import
  `intl`, so its rule is "the standard library and `intl`".
- `meta_refresh()`'s own tokenizer: a redirect inside a comment or a script must not be followed.
- Three makers of Markdown tables, one a process; they differ in what they do with empty cells.
- `words_of()` counts, `blockrule.words()` matches texts; `login_words()` takes two Chinese characters a word, its
  reason in its docstring.
- `caps()` for a library with a version or a gate, import-and-see for one whose absence is harmless.
- Retries, each at its place with its reason.
- Test seams: constants for a check in the same process, `READ_PAGE_TEST_*` for a child, which sees no patched
  constant.

- `fold()`, `answer.find()`, `frame_shadow()` and `intl`'s script tools: alike by name, each answers another question.
- Three lists of what looks like a secret, one a job: `url_has_secret()` for an address before it goes to a public
  service, `debuglog._CRED` for what the log masks, `envsetup.redact_log()` for what an installer prints.
- This machine's code page: `docreaders.machine_cjk()` and `machine_oem()` ask what this machine's zip program writes
  names in, `intl._preferred()` which encoding its user's pages have. The table of code pages could be shared.

Looked for and in order: one door for a page's fetch; one clock; one wrapper for a read's programs; consent decided
once; one maker of the header for both front ends; one writer of a page's text; the office XML guard; `intl` for
encodings and addresses; the daemon-thread rule; the environment's hop. New work leans on these safely.
