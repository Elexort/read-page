# The test rig: what the suites' names do not say

Read this before you write or change a check, run a pass of the suites, measure or time a change, or when a read hangs
in a suite or a file is not where it was written. CI is in `docs/ci.md`, tests with agents in `docs/agent-tests.md`.

## What a check must be

- A mend comes with a check that fails without it.
- What a check or a test needs, an engine or a page, may be downloaded without asking.
- A check fails on the wrong path: it does not pass through a fallback.
- A defence's test includes fakes that got past the defence as it stood.
- A check of growth is a ratio of two sizes' times (`linear_time()`), never a bound in seconds. A scan made linear is
  also shown to give what the old one gave on random input.
- It assumes no ASCII temp folder and no UTF-8 console: `text=True` has an `encoding`, and a check about an ASCII path
  makes one (`ascii_base()` in `tests/environment.py`).
- Two paths are compared by their `realpath`: macOS's temp folder stands behind a link, and a framework build of Python,
  python.org's for macOS, names itself by the real path.
- A tool that starts reads drops the paid readers' keys (`tools/reader_keys.py`).
- A read whose files are looked at gets a cache of its own (`READ_PAGE_CACHE`): `harness.page_folder(cache, url)` is
  where it left them, `harness.cache_in(cache)` the folder that holds the whole of it.
- A check that needs Playwright goes in `tests/browser_live.py`, which CI's browser job runs. CI's offline jobs have no
  Playwright: their browser is Chrome's `--dump-dom`, with no download events and no cookies.
- A server that a browser is sent to has a thread a connection: Chrome opens one to spare now and then and says nothing on
  it, and a server with one thread waits there while the page's own request stands in the queue.
- A server behind TLS: `serve(routes, cert="expired")`, with a certificate of `tests/tls/` (its `make.py` says which
  there are); a read trusts `good` with `REQUESTS_CA_BUNDLE` set to `tests/tls/root.pem`.
- A binary fixture goes in `tests/ocr/`. `tests/fixtures/` is git-ignored, so a worktree has none: copy it from the
  main checkout.

## Running the suites

One suite is run as `CLAUDE.md`, Commands, says. In a plain terminal set `PYTHONDONTWRITEBYTECODE=1` (Claude Code sets
it), for harnesses list a `__pycache__` of `scripts/` to their models; `py_compile` writes one whatever the variable
says, so check syntax with ruff. A pass of every suite runs alone on its machine: a second suite beside it makes the
timing checks fail.

`sh tools/run_suites.sh --python <a Python with CI's engines> OUT` makes the pass; `--help` lists its options. The
failed checks of a run are `grep -h '^FAIL' OUT/*.log`, the skipped ones `'^SKIP'`.

- Under WSL test a tree on WSL's own disk, not one under `/mnt/c`: hand it a tar. `git archive -o X.tar REV`, then from
  Git Bash `MSYS_NO_PATHCONV=1 wsl.exe sh /mnt/c/<checkout>/tools/run_suites.sh --archive /mnt/c/<path>/X.tar ...`
- Where `--setup` has run, a read that a suite starts goes on under the environment's Python, whatever Python runs the
  suite. `--ci` keeps the environment out; `READ_PAGE_SKIP=env` does not, for tests set a `READ_PAGE_SKIP` of their own.
- `--ci` is near CI's offline job, not it: programs found off `PATH` (on Windows npm's `defuddle`) and the machine's
  extra libs stay, and CI's other steps are not run. The nearest pass is under WSL.
- Under CI's oldest Python: `--python <a Python 3.9> --venv <folder> --ci`; the venv is made and given CI's engines.
- On Windows, stopping a run in the background leaves its children alive: `taskkill /T /PID <pid> /F` before the next
  one. Take the PID of your own launch, never a pattern of the command line: someone else may run the same suite.

## Old code against new, on saved pages

    python -X utf8 tools/measure.py MODULE OLD CALL [DIR ...]

It needs saved pages, in the folders given or in `READ_PAGE_CORPUS`; `tests/fixtures` can be given beside them. A read's
cache folder has the same layout, so pages read for a study are measured the same way. Read the differences it prints: a
score that strips punctuation and spaces does not see scrambled numbers or glued words. Where you can, run the suites
under CI's oldest Python, 3.9, too before such a change is pushed: it reads some pages differently (Running the suites).

## The acceptance bench

    python -X utf8 tools/bench/accept.py OUT [bench|holdout|all] [ID,ID...] [--script PATH]

It reads live pages. `READ_PAGE_TEST_GDOC`, the address of a Google Doc shared by link, adds its case.

## The weak-laptop emulation

    python tools/weak/weakjob.py e2c --mem 4 --iops 2000 --mbps 150 -- python -X utf8 scripts/readpage.py URL

It needs Windows, a CPU with efficiency cores and psutil. Time on a quiet machine only: `python tools/weak/quiet.py`
exits 0 when it is. What the emulation distorts: `docs/deadline.md`, A weak laptop.

## Other instruments

- Before something could go public: `python -X utf8 tools/leak_scan.py --words-file FILE`, FILE outside the repository,
  one word a line that must not be published. An empty or wrong FILE shows in the report's first and last lines. The
  whole history takes minutes; before a push `--range origin/dev..HEAD` takes seconds.
- The MCP server by hand: `python -X utf8 tools/mcpcall.py [SKILL_DIR] '[["read_url", {"url": "..."}]]' [--init]`.

## The probes: what a harness shows, and what it counts

`readpage.py --probe N` and `--probe-units N` (over MCP `read_url(url="probe", probe=N)` and `probe_units=N`) show where
a harness cuts and which unit it counts; `README.md`, Proof, says how to read them. Cline's runtime shows the MCP
result's JSON form: the JSON's start takes 35 of the units it keeps at the head and each line's `\n` one more, so that
many fewer stand before the last line seen.

## A read that does not end

`run_read()` of `tests/harness.py` stops it and prints its threads' stacks in the `ReadTimeout`. For a read by hand,
`READ_PAGE_TEST_STACKS_AFTER=<seconds>` prints them.

## What a test can miss

- Claude Code sets `NoDefaultCurrentDirectoryInExePath=1` for its shells. With it neither cmd.exe nor Python from 3.12
  on looks for a program in the current folder; in any other shell on Windows both look there first. A check of how a
  program is found takes the variable out of the environment first.
- A read started in the suite's own process has no `READ_PAGE_TESSDATA`, which `ownenv` sets on the way into the
  environment. Its OCR takes the system tesseract's packs, which may lack one the check needs (Chinese).
- Such a read (`inproc()` of `tests/sources.py`) gets no stacks when it hangs. A SIGABRT dump goes to its cache's
  `stderr.log`, under WSL in a `/tmp` that is emptied when WSL stops.
- A crash at a read's exit can hide with `READ_PAGE_DEBUG_DIR` set, which moves the read's end. Reproduce it with no
  debug log, on one CPU, under the user's Python.

## Another code page

`tests/cjk.py` checks Chinese, Japanese, Korean and Russian input on any machine. For processes that really have
another ANSI code page on Windows:

    python tools/ci_acp.py python zh-CN --on-this-machine

It makes a copy of this Python with that code page and prints its path and how to remove it. Run `fixes`, `deadline`
and `cjk` with it, `READ_PAGE_SKIP=env`, no `PYTHONUTF8` and `TEMP` in a Chinese folder, once without the optional
libraries (`PYTHONNOUSERSITE=1`) and once with them.

## A packaged Windows app sees its own files

A packaged app (MSIX; Claude's desktop app is one) gets a private copy of what its processes write under
`AppData\Local` or `AppData\Roaming`; `Temp` and the home folder are shared. Whether another program sees a file is
looked at from outside the app, never from inside it.
