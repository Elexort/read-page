# Helpers that several modules write each for itself

They wait for the answer to one question: may shared helpers go into one or two new files of `scripts/`? `readpage.py`
is what no module may import, so each module makes its own, and a fault mended in one copy stays in the others: at
least six cases were found. The maintainer thinks one public function or class may do. The price of a file is known:
some harnesses list every file of the skill to the agent, about 30 files for some 500 tokens.

From a survey of the code at 74c2bb9. Until the answer: use the way that `ARCHITECTURE.md` names, and where a module
cannot reach it, say so in the report instead of writing a third.

## Asking a fixed service (readers, archive, sites' APIs)

Eight `urlopen` calls: `_reader_call()`, two in the archive's `wayback()`, three in `siteapi.py` (`get_json()`,
`tar_readme()`, `get_text()`), two in `envsetup.py`. Pictures have a client of their own (`_fetch_image()`).

- What differs: gzip (two), the User-Agent (three), what is kept of a body that broke off, and what the maintainer's
  private notes name.
- `envsetup.py`'s are meant: it runs before anything is installed. That `siteapi.py` is a pure module is meant too.
- Proposed: one small client in a module of the standard library (one User-Agent, gzip, a broken body said) for the
  readers, the archive, the adapters and the pictures. 7 call sites; `tests/sources.py` patches
  `siteapi.urllib.request.urlopen`, so its seam moves. A middle-sized work, low to middle risk.
- `siteapi.get_json()` could be `json.loads(get_text())` at once: over the limit the JSON fails and the page is read
  as any other.

## Processes, locks and files

- **Run a program and end its tree**: `run()` with `kill_tree()` (19 call sites) against `Work.sh()` and `_bg_run()`
  of `envsetup.py`, which are `subprocess.run(timeout=)`: with a 2 s bound and a grandchild holding the pipe that call
  came back after 8 s.
- **A lock between processes**: `file_lock()` (5 uses) against `_try_lock()` and `_lock_state()` of `envsetup.py`. On
  a disk without locks (some network shares) `file_lock()` goes on, while `--setup` takes the lock for held and says
  that the work did not start (read in the code, not run).
- **A file written whole or not at all**: `replace_file()` (3 uses), a loop in `tables_note()`, `_write_json()` of
  `envsetup.py`, and `write_manifest()`, which writes in place (`small-faults`).
- **Is this path inside that folder**: `within()`, `inside()` and `owned_dir()` of `mcp_server.py`, `_inside()` of
  `envsetup.py`, a bare `startswith` in `video_text()`. `envsetup.py`'s rule is the most right.
- **Does this process live**: `hostmem.alive()` against `_pid_alive()` of `envsetup.py`.
- Two differences are meant and have to survive a merge: `file_lock()` goes on without the lock ("a lost update is
  better than a hung read"), and `_pid_alive()` takes an unknown pid for alive ("the lock decides then") where
  `hostmem.alive()` says dead.
- Proposed: one place that both import, `ownenv.py`, which `readpage.py`, `envsetup.py` and `mcp_server.py` import
  already, or one new file beside it (about 150 lines, the standard library alone), since `ownenv.py` is compiled at
  every start and should stay small. About 20 call sites; `tests/environment.py`, `mcp_parallel.py` and `security.py`
  cover them; `run()`'s timeout against a grandchild has no test of its own. Middle risk in `envsetup.py`.

## Settings

Some thirty reads of `READ_PAGE_*`, each by its own rules: at import or at each use; empty is unset for most, set for
`READ_PAGE_OCR_LANGS`; lists by commas, by `+`, or both; `READ_PAGE_SKIP` parsed in `engines.py`, `ownenv.py` (twice)
and `screens.py`. No document lists all the variables. The three that do not do what they say are in `small-faults`.
Proposed after them: one table (name, kind, default, for whom) with four readers (a flag, words, a path, seconds).
Tests set several at import: keep the "when" as it is.

## Finding things in HTML

- One-pass scans in `tabs.py` (about 25 uses in four modules), some 25 regular expressions over the whole page in
  `readpage.py`, `pictures.py` and `engines.py`, and an `html.parser` tree in two places. The scans are the way (the
  scanners left are timed and moved in `slow-and-repeat-reads`); their home would better be a file named for them.
- **An attribute of a tag**: `docreaders._attrs()`, `subtitles._attr()` and the inner pattern of
  `pictures.real_srcs()` are right for quoted values (`docreaders._attrs()` sees no unquoted one, `<html lang=en>`:
  the helper has to); `_attr()` of `readpage.py` (6 users) and the patterns in `page_meta()` and `page_meta_image()`
  cut `Don't` at its apostrophe and take `data-src` for `src`: 196 picture texts on 54 of the saved pages, 11
  descriptions. The fault does not wait for the helper: `small-faults`. Proposed: one `attr(tag, name)` beside the
  scans. Picture addresses change on a few pages.
