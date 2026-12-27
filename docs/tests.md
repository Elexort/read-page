# The test rig: what the suites' names do not say

Read this before you write or change a check, before a pass of the suites, before measuring what a harness shows of
an answer, when a read hangs in a suite, before a run under another code page, and when a file written by one program is
not seen by another. What CI runs is in `docs/ci.md`; tests with agents are in `docs/agent-tests.md`.

## What a check must be

- A mend comes with a check that fails without it.
- What a check or a test needs, an engine or a page, may be downloaded without asking.
- It fails on the wrong path and does not pass through a fallback. A broken EPUB reader once passed because PyMuPDF
  read the book in its place.
- A defence's test includes fakes that got past the defence as it stood.
- A timing check compares n with 4n, best of three, never against a bound in seconds, and counts the work where it can.
  A scan made linear is also shown to give what the old one gave on random input.
- A folder it makes comes from `harness.mkdtemp`, which removes it when the suite ends (Running the suites, below).
- It never assumes an ASCII temp folder or a UTF-8 console: `text=True` always has an `encoding`, and a check that is
  about an ASCII path makes one (`ascii_base()` in `tests/environment.py`).
- Helpers beside those that `ARCHITECTURE.md` names (A test): `harness.mcp_said()`, an MCP result's text;
  `counted_linear()` of `tests/blocks.py`, which counts the work where it can be counted; `reader_keys.drop()` of
  `tools/`, for a tool that starts reads.
- A check that needs Playwright goes in `tests/browser_live.py`, which CI's browser job runs. CI's offline jobs install
  none: their browser is Chrome's `--dump-dom`, with no download events and no cookies.
- A binary fixture goes in `tests/ocr/` (small 1-bit PNGs cut from public-domain scans, for the real-tesserocr checks of
  `tests/environment.py`). `tests/fixtures/`, the offline corpus, is git-ignored, for its pages belong to their sites: a
  worktree has none, so copy it from the main checkout.

## Running the suites

One suite is run as `CLAUDE.md`, Commands, says. In a plain terminal set `PYTHONDONTWRITEBYTECODE=1` (Claude Code sets
it), for harnesses list a `__pycache__` of `scripts/` to their models; `py_compile` writes one whatever the variable says,
so check syntax with ruff. A pass of every suite runs alone on its machine: a second suite beside it makes the timing
checks fail.

`tools/run_suites.sh` (POSIX `sh`; Git Bash on Windows) runs suites one after another, each into `OUT/<suite>.log`,
and writes a line a suite, `<suite> rc=<code> <seconds>s skipped=<its SKIP lines> | <the log's last line>`, into
`OUT/summary.txt` and on the screen. Every suite runs whatever the one before it did. Like CI, it runs with no debug
log, with none of the paid readers' keys (the skill's `READER_KEY_NAMES`, which `tools/reader_keys.py` reads) and
with `PYTHONDONTWRITEBYTECODE=1`. `sh tools/run_suites.sh --help` lists its options, and `OFFLINE` and `LIVE` at its
head name the suites.

- Run by hand, a suite drops the paid readers' keys too: `tests/harness.py` takes them out of the suite's own
  environment when it is imported (every suite that starts a read imports it), so that neither a read the suite
  starts nor one it runs in its own process sees them. `READ_PAGE_TEST_KEEP_KEYS=1` keeps them, for a test of the
  readers (`tests/sources_live.py` sets it itself). `tools/run_suites.sh` unsets them as well, before the suites
  start.
- The head says what was tested: the commit, the archive and its commit, or the checkout's `HEAD` and whether
  `git status` shows changes. Then the Python that runs the suites, its version, and which of the engines CI's
  offline job installs it imports, with a `WARNING` line of its own when it imports none: the checks inside a
  suite's process that need an engine then skip, and the suite still ends `0 failed`. Then what `--caps` says of
  the reads a suite starts as a process: the skill's environment or none, their Python, and the libs and programs
  found beyond CI's engines.
- A suite is green when it exits 0 and its last count says `N ok, 0 failed` with N above 0. (A tree older than
  276f2c8, run with `--commit` or `--archive`, has `office_fixtures` print no count: its `ci_install.NO_COUNT` says
  so, and the runner takes that suite as green when it exits 0.) The last line is `GREEN: ...` or
  `NOT GREEN: ...`, which names each suite that was not and why (its exit code, a time-out, its failed checks, no
  count, nothing checked, no such suite), and both give the run's skipped checks. Skips are shown, not failed: some
  checks skip by design (CI's offline jobs have no Playwright). The exit code is 0 for green, 1 for not green, 2 for
  the runner's own error, which ends the summary with `RUNNER ERROR: ...`: `OUT/summary.txt` is emptied as soon as OUT
  is known, so that a run that dies early leaves no earlier run's verdict in it (the old suites' logs stay until a
  suite of the new run writes its own). The failed checks of a run:
  `grep -h '^FAIL' OUT/*.log`; the skipped ones: `grep -h '^SKIP' OUT/*.log`.
- `sh tools/run_suites.sh --python PY OUT`: every suite, the live ones last, under PY, a Python with CI's engines
  (without `--python`, `python3`, else `python`, whatever it has). Suites named after `OUT` run alone (`offline`
  stands for CI's offline list). A relative path given to `--python`, `--venv`, `--tree` or `--archive` is the
  caller's.
- `--commit REV` runs the suites on REV's exact tree, a `git archive` unpacked into a temp folder; `--archive TAR`
  does the same from a tar made by `git archive`. Under WSL, a tree on WSL's own disk is the one to test, not one
  under `/mnt/c`, so a tar made on Windows is handed over: `git archive -o X.tar REV`, then
  `wsl.exe sh /mnt/c/<checkout>/tools/run_suites.sh --archive /mnt/c/<path>/X.tar ...` (with `MSYS_NO_PATHCONV=1`
  from Git Bash).
- `--ci` runs in the shape of CI's offline job. The skill's environment is left out: `READ_PAGE_HOME` names a folder
  that is not there, so `--caps` says "not set up". It is looked for after `--caps` and after each suite: a suite that
  made it is named in `NOT GREEN` with what it made, and the folder is removed, so that the next suite is judged
  alone. Every folder of `PATH` that holds a `defuddle` is dropped, and under WSL so is every folder of Windows
  (`/mnt/...`). With no suites named, it runs the offline ones. Joined with `--venv DIR`, the run uses that venv's
  Python. If DIR holds no Python, the venv is made from `--python`'s interpreter, and a venv that cannot import each
  of CI's engines is given them by `pip install`. That is the run under CI's oldest Python:
  `--python <a Python 3.9> --venv <folder> --ci`.
- What `--ci` leaves as this machine has it, which the head's `--caps` line lists: a program a read finds off `PATH`
  (`_which()` in `scripts/readpage.py`: on Windows in `%APPDATA%\npm`, `%LOCALAPPDATA%\Microsoft\WinGet\Links`, the
  user's Python `Scripts` folder and the Tesseract-OCR folders, which no `PATH` edit reaches; on Linux in
  `~/.local/bin`, `/usr/local/bin` and a few more), the programs of the system's own folders (WSL's Debian has
  `pandoc`, `pdftotext`, `lynx` and `w3m` in `/usr/bin`), and the libs the Python has beyond CI's engines (Playwright,
  onnxruntime and others on a developer's Python). CI's offline job installs nine libs and no program. Nor does the
  runner take CI's other steps: the CLI's `--version`, `--caps` and setup-report step, the fake snap and flatpak
  browser wrappers made on Linux before `setup_audit`, `PROPS_TRACE=1` for `props`. The pass nearest CI's is under
  WSL: on Windows npm's `defuddle` stays.
- `--setup` first runs `readpage.py --setup` into a new `READ_PAGE_HOME` in the temp folder, as on a user's machine
  after `--setup`: the reads the suites start then go into that environment by themselves. Each suite, and the checks
  inside its process, still run under `--python`, so give one with CI's engines. Its output, time and size go to
  `OUT/setup.txt`. The setup's work runs detached, and the command follows it for `READ_PAGE_SETUP_WAIT` seconds
  (3600 unless the variable is set): a setup that fails, or is not done by then, is stopped with every process it
  started, no suite runs, and the run ends as the runner's error. The folder is removed at the end (`--keep` keeps
  it).

Green on one machine is not green on CI. Bugs that belong to one system (sockets and processes on Linux, paths and
subprocesses on Windows) show only there, and CI's oldest Python, 3.9, has an older trafilatura and PyMuPDF, which read
some pages differently. Where you can, run the suites under it before you push a change to extraction or to the tests.

On Windows, stopping a run in the background leaves its children alive: end the tree with `taskkill /T /PID <pid> /F`
before you start another. Take the PID of your own launch, never a pattern of the command line, for someone else may be
running the same suite.

The folders a suite makes are removed when its process ends. Every one goes through `harness.mkdtemp` (what
`tempfile.mkdtemp` was called for; `harness.remove_at_exit` takes a file or a folder made by other means), which keeps
the path it made and removes that path, never a folder found by its name. A folder made with no `dir` lies in a folder
of the run's own (`rp-run-*` in the temp folder), so a suite that failed (a check called `harness.note_failure()`,
which `Checks` and the own check functions of the suites do) keeps that one folder and ends with a line that names it:
what the failed checks left is evidence, and is removed by hand. A killed or crashed run leaves its `rp-run-*`. A
`tempfile.mkdtemp` call that a check needs as it is (its place chosen by `TMP`, say) stays one and is removed by that
check. A folder that cannot be removed at the end is named in a line (`not removed (in use)`): on Windows a file
that a check opened and did not close keeps its folder, so a check closes what it opens (`open_pdf` in
`tests/formats.py` closes the PDFs it opens when the suite ends). To tell whether a run left folders behind, list the
temp folder before and after it.

Why `--ci` leaves the environment out: on a machine where `--setup` has run, a read that a suite starts as a process
goes on under the environment's Python, whatever Python started the suite, and so tests that environment's engines. A
pass under Python 3.9 would then read every page under the environment's Python and check only its in-process checks
under 3.9. `READ_PAGE_SKIP=env` does not stop it: a test that sets a `READ_PAGE_SKIP` of its own
(`run_read(..., env={"READ_PAGE_SKIP": "browser"})`) replaces the run's value, and its read goes on under the
environment. A test that builds an environment in a `READ_PAGE_HOME` of its own still does so under `--ci`.

README names the suites and carries no counts of their checks: it is on `main` whole, as the repository's front page,
and each change of a test changed README with them, and so `main`.

## Old code against new, on saved pages

A change to extraction or to the answer is measured on saved pages before it is adopted: what the old code and the
new give on each page, and where they differ. Where you can, run the suites under CI's oldest Python, 3.9, too before
such a change is pushed: it reads some pages differently (Running the suites).

    python -X utf8 tools/measure.py MODULE OLD CALL [DIR ...] [--file raw.html|content.md|page.md]

`MODULE` is a module of `scripts/`. `OLD` is a git revision, or the path of an old copy of `MODULE.py`. The old
module is loaded from a `scripts/` folder of its own in the temp folder, beside this checkout's module: `git archive`
of OLD's `scripts/` for a revision, a copy of this checkout's with the file in its place for a path. What the module
finds beside its own file (`framefold.txt`, the helpers `readpage.py` starts as processes) is thus OLD's for a
revision; what it imports from `scripts/` is this checkout's. `CALL` is an expression of `mod`, `text` (the page's
file), `path` and `manifest`, such as `"mod.html2text_full(text)"` for `engines` or `"mod.mark(text)[0]"` for
`tabs`. The tool walks the folders for page folders that hold the file: a saved page's folder is a cache entry, with
`raw.html` and, for most, `content.md`, `page.md` and `manifest.json`. Each content is read once, and a file over
3 MB is skipped. A page is measured when neither side raised on it: the tool prints how many were measured of how
many, and each side's errors, the first of which is shown. Of the measured, it prints how many give another value
and on how many of those only spaces at a line's end or blank lines differ; a space lost inside a line counts as a
difference. Then the time of each side and the first difference of ten pages, which are to be read. It exits 1 when
no page was measured, and when the new code raised on a page where the old did not (a line says on how many pages and
which was the first). For a measurement one expression cannot make, a script imports `pages()`, `load_old()` and
`corpus()` from it. A score that strips punctuation and spaces is blind to scrambled numbers and glued words, so some of
what differs is always read.

The saved pages belong to their sites and stay out of git, as `tests/fixtures/` does. `READ_PAGE_CORPUS` names the
folder that holds them, which the tool walks when it is given no folder; `tests/fixtures` can be given beside it.
A read's own cache folder (`READ_PAGE_CACHE`, the folder `files:` names) has the same layout, so pages read for a
study can be measured the same way.

## The acceptance bench

`tools/bench/accept.py` reads the cases of `tools/bench/cases.py` the way SKILL.md tells an agent to. Each case is a
live public page with a fact to find, or the honest status of a page that walls or is gone. `BENCH` holds the pages
the skill was tuned on, and `HOLDOUT` pages no heuristic was tuned on. A case's first read takes
`--allow-external`, and a status other than ok follows its `advice:`, three runs at most. A fact outside the first
block is reached by the outline and `--from`, and also by reading on, and the calls of both ways are counted. Every
answer is held to the contract (9 980 bytes and 495 lines, LF only), and the same command once more must come from
the cache. Each case keeps its debug log.

    python -X utf8 tools/bench/accept.py OUT [bench|holdout|all] [ID,ID...] [--script PATH]
    python -X utf8 tools/bench/accept.py --sum OUT

It reads this checkout's `scripts/readpage.py` unless `--script` names another, such as an installed copy's. It drops
the paid readers' keys from the environment of every read (the names of the script it reads), unless
`READ_PAGE_TEST_KEEP_KEYS=1` is set, for a run that is to try the readers. A run
that stopped goes on where it stopped (`OUT/results.jsonl`), and a case named again is read again. A case for a
Google Doc shared by link joins `BENCH` when `READ_PAGE_TEST_GDOC` holds its address, as in `tests/cases.py`. The
bench knows that document by its kind alone, so the case is right when it reads as ok with 2 000 characters at least
(`min_chars`): a sign-in page or a stub is shorter.

## The weak-laptop emulation

The "weak laptop" figures of `docs/deadline.md` come from `tools/weak/weakjob.py`, on a Windows machine whose CPU has
efficiency cores. It runs a command, and every process the command starts, in a Windows job object. The job is held
to some E-cores (a profile), and may be given a cap on the commit of all its processes and an I/O rate on a volume:

    python tools/weak/weakjob.py e2c --mem 4 --iops 2000 --mbps 150 -- python -X utf8 scripts/readpage.py URL

What each profile stands for, and what the emulation cannot show, is in `docs/deadline.md`, A weak laptop. A line
`WEAKJOB {...}` on stderr (and `--json FILE`) gives the command's exit code, its wall and CPU seconds, the job's I/O
and the peaks of its commit and working sets. `--cpus` lists the CPU sets and times one thread on each kind of core;
on a CPU of one kind of core the profiles take its first cores. Timings swing between runs on a machine that is busy,
so `python tools/weak/quiet.py` samples every process's CPU for ten seconds and exits 0 when the machine is quiet.
`--wait LOG` waits for three quiet samples in a row. Both need psutil.

## Walled pages and the web archive

`python -X utf8 tools/wall_archive.py [DIR ...] [--urls FILE] [--status blocked,login_required] [--list]` makes the
count that the idea of reading a walled page from the web archive waits for (`ROADMAP.md`, statuses-and-walls). The
walled pages are the saved pages whose manifest says `blocked` (or the statuses given), under the folders given or
`READ_PAGE_CORPUS` (walked as `tools/measure.py` walks them), or the addresses of a file. Each one's latest archive
copy (`https://web.archive.org/web/2/<address>`) is read through the skill. The tool prints its status, words,
snapshot date and time, then the counts: copies that read, copies that are a wall themselves, no copy, and the age of
the copies that read. Whether a copy that reads holds the page's text is for the reader to look at. `--list` prints
the walled pages and asks the archive nothing.

## The leak scan

`python -X utf8 tools/leak_scan.py [--words-file FILE] [REPO [WORD ...]]` reads every blob of every ref, every commit
message, author and committer, and every annotated tag's tagger and message, of a repository (this checkout by
default). It reports what should not be published: key and token shapes, private keys, credentials in addresses and
assignments, long random strings, e-mail addresses, home folders with a user's name, public IP addresses, document
links that carry an id, the values of this environment's `*API_KEY`, `*TOKEN`, `*SECRET` and `*PASSWORD` variables
(never printed), and the words given. A binary blob is searched in its bytes (the words in UTF-8 and UTF-16LE), and
a ZIP file's members (an office document's metadata among them) as text; a stream compressed inside a PDF or a PNG
is not unpacked. The words that must not be published (a name, a handle, a host) go on the command line or in a file
outside the repository, one a line. The report's first lines say how many words were searched and which environment
values were compared, and its last line each word's hits: an empty or wrong words file shows there. Most hits are
the tests' own fakes; the reader decides. It reads only, and takes about three minutes on this repository's history.

## `next:` in every shell

The contract suite runs an answer's `next:` command in every shell the machine has (cmd, bash or sh, PowerShell 5.1
and 7): one check a shell. How the suite cuts an answer as each harness does is in `docs/agent-tests.md`, A
harness's cut.

## The probes: what a harness shows, and what it counts

Not for reading, and not in SKILL.md: tools for seeing what a harness or an MCP client does to a command's output or
a tool's result. README's Proof section describes them for people; `answer.probe()` and `answer.probe_units()` make
them.

- `readpage.py --probe N` prints N characters of numbered lines and nothing else, with no network: each line its
  number and how many characters stand before it, a head and a tail sentinel, 100 characters a line (`PROBE_LINE`),
  ASCII, so that characters, bytes and UTF-16 units are one count. What reaches the model shows what the harness
  passed on and where it cut. `probe:N` read as an address is a page of the same lines, answered as any page is
  (`readpage.py probe:20000 --from 21 --chars 12000` shows what an answer of that size sends).
- `readpage.py --probe-units N` tells the units apart: the same lines of 100 characters, but each line's label says
  its number and how many characters, UTF-16 units and bytes stand before it (`line 12 | 1100 chars 1190 utf16 1830
  bytes before`), and its filler is ASCII, Cyrillic (2 bytes), CJK (3 bytes) or a character past U+FFFF (2 units,
  4 bytes) by the line's number (1, 2, 3, 4, then again; `PROBE_FILLER`), so the three counts drift apart line by
  line. Take the last line the harness shows and where it cut that line: the label, plus what the shown part adds,
  gives the three counts at the cut, and the one that comes to the harness's limit is the one it counts. Cline's SDK
  counts UTF-16 units and keeps about 3 984 of them at each end, so the label of the last line before its gap says
  about 3 984 utf16, whatever it says of characters and bytes. The ASCII probe cannot tell them apart.
- Over MCP, `read_url(url="probe", probe=N)` and `read_url(url="probe", probe_units=N)` answer with the lines alone,
  and `read_url(url="probe:N", from=..., chars=...)` with the page. In Cline's runtime the probe shows the result's
  JSON form (`docs/mcp.md`, How a client counts a result): of the 3 984 units Cline keeps at the head, the JSON's
  start takes 35 and each line's `\n` one more, so the last line seen before the gap says that many characters fewer
  than 3 984 stand before it.

## The MCP server by hand

`python -X utf8 tools/mcpcall.py [SKILL_DIR] '[["read_url", {"url": "..."}]]' [--init] [--python PY] [--env K=V]`
starts a skill copy's server (this checkout's by default), initializes it, makes the calls and prints each result's
text as a client hands it to a model, an image block as `[image]`. `--init` prints the instructions and each tool's
description and arguments, with their lengths. It runs with no debug log and none of the paid readers' keys.

## A read that does not end

A read that does not end in `tests/harness.py`'s `run_read` time is stopped with the stacks of its threads in the
`ReadTimeout` it raises, which a red job's log prints: on POSIX `PYTHONFAULTHANDLER` and a SIGABRT, on Windows the
read's own `READ_PAGE_TEST_STACKS_AFTER` (10 s before). They are read from its stderr and its cache's `stderr.log`.
A read that had ended while a process it started held its output open is said so instead, and that process is not
waited for.

`READ_PAGE_TEST_STACKS_AFTER=<seconds>`: a read still running that long after it began prints the stack of every
thread to stderr (`faulthandler.dump_traceback_later`; while a page is read, stderr is the cache's `stderr.log`). The
test harness sets it on Windows, where it cannot ask another process for its stacks, so that a read it has to stop
says where it sat.

## What a test can miss

- A read started in the suite's own process has no `READ_PAGE_TESSDATA`, which `ownenv` sets for a read that goes
  through the environment. Its OCR takes the system tesseract's packs, which may lack the one a check needs (Chinese,
  on the machines tried), so a check of a Chinese picture passes or fails for the wrong reason.
- `tests/sources.py` reads in its own process (`inproc()`), so the stacks `run_read()` reports are never taken there.
  A hang's SIGABRT dump goes to fd 2, which the read has turned to its cache's `stderr.log`: under WSL in a `/tmp`
  that is emptied when WSL stops.
- A crash at a read's exit can hide from the debug log. An access violation after the whole answer was printed
  came 18 to 19 times in 20 under Python 3.13.2 on one slow core, with no debug log and the cache
  kept as a user has it. It never came with `READ_PAGE_DEBUG_DIR` set, which moves the read's end, nor under
  3.13.18 (the cause is in `ddworker.Worker.close()`'s docstring). Such a fault is reproduced on one CPU, with no
  debug log, under the Python the user has.

## Chinese, Japanese, Korean and Russian

`tests/cjk.py` is the suite for them: encodings, raw non-ASCII addresses and file names, the MCP server's stdin, OCR
packs, the languages sent, a Chinese home and cache. `scripts/intl.py` holds the decoding, the IRI-to-URI step and
the user's languages.

On Windows a copy of `python.exe` whose application manifest says `<activeCodePage>zh-CN</activeCodePage>`
(UpdateResourceW, RT_MANIFEST 24, id 1; `zh-TW` is 950, `ja-JP` 932, `ko-KR` 949) has the ANSI code page 936 for
that process. Run the suites with it, `READ_PAGE_SKIP=env`, no `PYTHONUTF8`, and `TEMP` in a Chinese folder, in the
core shape (`PYTHONNOUSERSITE=1`) and with the engines on the path. `fixes`, `deadline` and `cjk` are the suites
that need it.

## A packaged Windows app sees its own files

A packaged Windows app (MSIX; Claude's desktop app is one) gets a private copy of whatever its processes write under
`AppData\Local` or `AppData\Roaming` (`AppData\Local\Packages\<app>\LocalCache\`): no other program sees it.
`AppData\Local\Temp` and the home folder are shared. To find out whether another program sees a file, look from
outside the app, never from inside it.
