# read-page: notes for working on this repo

This file is for developing the skill. The repository is public. Agents that use the skill read `SKILL.md`; the
engine is `scripts/readpage.py` with its modules in `scripts/`; the details agents may need are in `references/`.

What to read for what:
- `STATE.md`: what is in work, what is owed and what is open with the maintainer. Whoever leads the work reads it
  first and alone writes it.
- `DECISIONS.md`: what was decided or turned down, and why. Read it before proposing a change of design.
- `ROADMAP.md`: what is put off - planned work, what waits for a measurement, ideas.
- `CHANGELOG.md`: what each version brought, a few lines a user reads in seconds; its "Unreleased" section gathers
  what a user will notice in the next one.
- `tests/sites.md`: the registry of sites where the skill broke, where it works and where it does not yet. How many
  of them are read right is the measure of improvement.
- `CLAUDE.local.md`: one machine's paths and traps, and where its maintainer keeps private tools and corpora. It
  is git-ignored, so a contributor may keep a file of their own under that name.

A comment or a test that says `KNOWN-ISSUES 405` or `row 405` names a row of the `KNOWN-ISSUES.md` table, which
`DECISIONS.md` and `ROADMAP.md` replaced: `git show e4e3192:KNOWN-ISSUES.md` has every row whole.

## Rules
- The skill serves any agent, OS and shell, weak models included. Nothing is tailored to one harness or to one
  machine.
- `SKILL.md` is the procedure; details go to `references/`. Try not to swell its text: a change may call for
  editing the lines that are there, not for new ones. After a change read it through for contradictions, for places
  that can be read two ways, and for anything unclear.
- The skill installs nothing without the user's consent. Keys are the user's own.
- Measure before adopting a change, and read some of what was measured: a score that strips punctuation and spaces
  is blind to scrambled numbers and glued words. Fix a defect with a failing test first.
- A change carries its documents in the same commit: the test counts in `README.md`, `references/*` and
  `references/manifest-schema.json`; a line of `CHANGELOG.md` (Unreleased) when a user will notice the change; a
  line of `DECISIONS.md` when it decides or turns down something a later change might undo; a line of `ROADMAP.md`
  when it puts something off; a row of `tests/sites.md` when a site that broke is read right.

## Tests
- Each suite: `python -X utf8 tests/<suite>.py` from the repo root; it ends with `N ok, M failed`. Run them with
  `PYTHONDONTWRITEBYTECODE=1` (Claude Code sets it; a plain terminal does not): the suites import the skill's
  modules, and a `__pycache__` beside them is listed to agents. `python -m py_compile` writes one whatever the
  variable says: check syntax with ruff.
- Offline: reading sources blocks images speed mcp_parallel timeouts deadline formats statuses security contract
  props fixes channel office_fixtures docreaders mcp_smoke setup_audit environment cjk. Live: browser_live,
  sources_live. CI's offline jobs install no Playwright (their browser is Chrome's `--dump-dom`: no download
  events, no cookies): a check that needs Playwright goes in `tests/browser_live.py`, which CI's browser job runs.
- While working, run the suites a change touches; before a commit, all of them. A full pass that gates a push runs
  alone on its machine: a second suite beside it makes the timing checks fail.
- Local green is not CI green. Bugs that belong to one OS (sockets and processes on Linux, paths and subprocesses
  on Windows) show only there, and CI's oldest Python (3.9) has an older trafilatura and PyMuPDF, which read some
  pages differently. Where you can, run the suites under it before pushing a change to extraction or to the tests;
  read a push's CI run once it has finished.
- What a check must be:
  - It fails on the wrong path and does not pass through a fallback. A broken EPUB reader once passed because
    PyMuPDF read the book in its place.
  - A defence's test includes fakes that got past the defence as it stood.
  - A timing check compares n with 4n, best of three, never against a bound in seconds, and counts the work where
    it can. A scan made linear is also shown to give what the old one gave on random input.
  - It never assumes an ASCII temp folder or a UTF-8 console: `text=True` always has an `encoding`, and a check that
    is about an ASCII path makes one (`ascii_base()` in `tests/environment.py`).
- On a machine where `readpage.py --setup` has run, every suite that starts `readpage.py` or the MCP server as a
  process tests the environment's engines (they go under its Python by themselves); in-process checks use the
  Python the suite runs in. `READ_PAGE_SKIP=env` runs a suite without it; CI has none.
- The skill's own environment is changed through `readpage.py --setup` alone. A `--setup` made for a test goes into
  an empty `READ_PAGE_HOME`, removed afterwards. Never `uv python uninstall`: it has dropped another Python's
  registry key.
- Where the paid readers' keys are set in the environment, a suite is better run with them unset, unless the test
  is about the readers: a run should not use up their limit. `tests/harness.py` drops them for the reads it
  starts, but a check that runs a read inside the suite's own process sees them, asks the readers and fails.
- Agent tests may run on free models without asking. A page made to test an injection asks for something harmless.
- Agent tests under a harness's cut: `READ_PAGE_TEST_CUT` (`middle:8000` Cline, `head:16384` Zed, `tail:51200`
  OpenCode, `file:30000` Claude Code) makes the skill cut its own answer, CLI and MCP alike, the way that harness
  would (`references/answer.md`, For testing the skill). The contract suite runs an answer's `next:` command in
  every shell the machine has (cmd, bash or sh, PowerShell 5.1 and 7): one check a shell.
- A read that does not end in `tests/harness.py`'s `run_read` time is stopped with the stacks of its threads in the
  `ReadTimeout` it raises, which a red job's log prints: on POSIX `PYTHONFAULTHANDLER` and a SIGABRT, on Windows the
  read's own `READ_PAGE_TEST_STACKS_AFTER` (10 s before); they are read from its stderr and its cache's
  `stderr.log`. A read that had ended while a process it started held its output open is said so instead, and that
  process is not waited for.
- `tests/cjk.py` is the Chinese, Japanese, Korean and Russian suite (encodings, raw non-ASCII addresses and file
  names, the MCP server's stdin, OCR packs, the languages sent, a Chinese home and cache). On Windows a copy of
  `python.exe` whose application manifest says `<activeCodePage>zh-CN</activeCodePage>` (UpdateResourceW,
  RT_MANIFEST 24, id 1; `zh-TW` is 950, `ja-JP` 932, `ko-KR` 949) has the ANSI code page 936 for that process:
  run the suites with it, `READ_PAGE_SKIP=env`, no `PYTHONUTF8`, and `TEMP` in a Chinese folder, in the core
  shape (`PYTHONNOUSERSITE=1`) and with the engines on the path; `fixes`, `deadline` and `cjk` are the ones that
  need it. `scripts/intl.py` holds the decoding, the IRI-to-URI step and the user's languages.
- Binary fixtures go in `tests/ocr/` (small 1-bit PNGs cut from public-domain scans, for the real-tesserocr checks of
  `tests/environment.py`). `tests/fixtures/` is git-ignored (the offline corpus's pages belong to their sites), so a
  worktree has none: copy it from the main checkout.
- Lint as CI does: `python -m ruff check --no-cache --select F scripts tests tools` (no `.ruff_cache` in
  the skill's folder) and
  `uvx vermin --target=3.8- --violations --no-tips --eval-annotations scripts tests tools`.
- CI: `tests.yml` on every push (Ubuntu with Python 3.9 and 3.12, Windows, a browser job, lint);
  `macos.yml` on every push to dev (macOS 15, arm64), or by hand from the Actions tab.
  `detach.yml` (pushes to ci-detach, and by hand: a workflow that never ran cannot be started by hand from a branch)
  is a measurement for a hybrid read, not a test of the skill: whether a helper a command starts detached outlives the
  command and its step on Linux, macOS and Windows runners, in each shell (`tools/ci_detach.py`: start, then check;
  it writes in the runner's temp folder alone).
  Every suite runs even when an earlier one failed, so read all of a red run.
  `install.yml` (pushes to dev and ci-install, and by hand) is the real install: `--setup` into a
  folder with a space and Cyrillic in its path, the suites under the environment's Python, then a user's
  clone-and-read (and README's ZIP), a bare Python, containers (Alpine, Ubuntu 20.04 and 24.04, Debian 11, Rocky 8,
  Fedora, Arch, openSUSE), a proxy that inspects TLS (`tools/ci_proxy.py`: mitmproxy, its root in the OS's store),
  a Windows whose Python has the code page 936 or 950 in a profile named in Chinese (`tools/ci_acp.py`: an
  application manifest with `activeCodePage`, asserted by `GetACP()`), and the suites under `LC_ALL=zh_CN.GBK` (none
  told `-X utf8`, then `tests/cjk.py` once more told so: what it writes is UTF-8 bytes in a GBK world), on
  every free runner (Linux, Windows, macOS; x64 and arm64). `tools/ci_install.py` is what the jobs run; a matrix
  row's `expect` lists what its platform lacks for want of wheels (a floor), and any other gap is red.
  README's other way in, `npx skills add Elexort/read-page -g` (the skills CLI of Vercel Labs, Node 22.20 or newer),
  has the job `skills-cli` (Linux, shell steps of its own): it takes the command from README itself, runs it with a
  throwaway HOME and asserts what README says it leaves - the folder `read-page` in `$HOME/.agents/skills` with
  SKILL.md, `scripts/readpage.py` and `references/`, Claude Code's link to it, every file of `main`. The CLI installs
  `main` (the default branch), not the pushed commit; the paths are the CLI's (docs/agents.md of its repository), so
  a red run after its release may be the CLI's change: read what the step printed, then README's line.
  `tools/ci_proxy.py`, `tools/ci_acp.py` and `tools/ci_container.sh` change the machine they run on (a trusted root
  certificate, patched copies of programs, the package sources): off GitHub Actions they refuse unless given
  `--on-this-machine` (the container script runs in a container alone), and `ci_proxy.py stop` and
  `ci_acp.py restore` undo what they did. A run takes
  about 45 minutes (the suites); a read of a failed job: `gh run view <id> --log-failed` (once the whole run is
  done; `gh api --allow-escape-sequences repos/<owner>/<repo>/actions/jobs/<id>/logs` for a finished job of a
  run still going), or the artifacts `install-logs-*` (setup.log, setup-detail.log, setup.json, each suite's log).
  The workflows live on dev only (`main` is the skill alone): `gh workflow run <file> --ref <branch>` works
  from a branch that has the file, though the default branch has no workflow.

## Workflow
- Two branches. `dev` is the development branch: the code, tests, CI, notes; work and commit
  here. `main` is the skill alone - what a clone or a ZIP installs, and what the installed copy in
  the skills folder is (a clone of main). Never commit to main by hand:
  `python tools/publish.py --push --install <skills folder>/read-page` copies SKILL.md, README.md,
  scripts/, references/, LICENSE and .gitattributes there, from dev's committed HEAD. Run it in a
  dev working copy with a clean tree. Dev is pushed and main published after every change, without asking, the
  suites green first.
- `--setup`'s versions are pinned: `scripts/envsetup.py` (uv, Python, Node, defuddle, tessdata),
  `tools/setup_lock.py` (the Python packages; it writes `scripts/setup-lock.txt` with the SHA256 of
  every file - the versions stay what the lock has until `PINS` moves them; `--npm` writes
  `scripts/defuddle-lock.json`, npm's lock of defuddle's tree as of `DEFUDDLE_BEFORE`, after
  `DEFUDDLE_VERSION` moves; `--tessdata` wrote `scripts/tessdata-lock.txt`, every pack of the fixed release).
  uv's wheel, Node's archive and PyPI's Node wheel are pinned by SHA256 too (`UV_WHEEL_SHA256`,
  `NODE_SHA256`, `NODE_WHEEL_SHA256`): they move with `UV_VERSION`, `NODE_VERSION` and `NODE_WHEEL`, copied from
  PyPI's JSON and nodejs.org's `SHASUMS256.txt` (`tests/environment.py` compares every pin with its source when
  online). A pin moves only after the suites ran green with it. What one layout model process takes
  (`TABLES_PROC_RAM`, `TABLES_PROC_COMMIT` in readpage.py: a read counts from them how many it starts) was measured
  with the onnxruntime, pymupdf4llm and pymupdf-layout of the lock (`TABLES_PROC_MEASURED`; Linux's commit by a process's
  VmData, in a Linux environment of the lock's): when one of those pins
  moves, measure the figures again and move their versions (`tests/environment.py` fails until then). yt-dlp
  alone is not pinned: the newest release that has been out three days by pypi.org's dates, never older than the
  one installed, it and what it brings in beyond the lock installed by exact versions held to pypi.org's SHA256
  (`ytdlp_plans`; where pypi.org does not answer the index's dates decide, one `--exclude-newer` for the whole
  tree and the lock's packages let through). No source of `--setup` is used in plain http
  (`READ_PAGE_ALLOW_HTTP` names an intranet host that may be).
- The fold that finds a page's fake frame line (`answer.frame_shadow`) is shipped as data,
  `scripts/framefold.txt`, so it is the same on every Python: after changing its rules (`answer._frame_fold`,
  `_fold_rule`, `_LOOKALIKES`), or when a newer Python carries a newer Unicode, run `tools/frame_fold.py` on the newest
  Python at hand and commit the file with the change. `tests/contract.py` fails while the file is not made of the rules
  as they stand, and compares it whole on a Python of the file's Unicode (17.0: Python 3.15).
- A packaged Windows app (MSIX; Claude's desktop app is one) gets a private copy of whatever its
  processes write under `AppData\Local` or `AppData\Roaming`
  (`AppData\Local\Packages\<app>\LocalCache\`): no other program sees it. `AppData\Local\Temp`
  and the home folder are shared. To find out whether another program sees a file, look from
  outside the app, never from inside it.
- On Windows, stopping a background test run leaves its children alive: kill the tree with
  `taskkill /T /PID <pid> /F` before starting another run. Stop a run by the PID of your own launch, never by a
  pattern of its command line: another session may be running the same suite. Files the same way: remove what you
  made, never folders by a pattern of their names, for the temp folder and the page cache are shared.

## Versions
- The version strings (SKILL.md's metadata and date, `readpage.VERSION`, `mcp_server.SERVER_VERSION`, README) move only
  when a version is pinned; until then CHANGELOG's "Unreleased" section gathers what users will notice. Each change
  is a commit of its own.
- A version is pinned once: every suite and CI's whole matrix are green on the candidate; the acceptance bench has
  run; and a stress round of a small model has run - several agents (Haiku),
  each on a different research question made up for that round, finding sources by web search and reading them only
  with the skill, each then answering a questionnaire on how the skill served it (what was missing, where it erred,
  whether a text looked whole or cut, which advice it followed, what else would help). The round's questions and
  procedure live outside the repository. Each finding is sorted at once: fixed now, a line of `ROADMAP.md`, or a
  line of `DECISIONS.md` when it is turned down.
- The order that has worked:
  1. The candidate is on dev, pushed and published. On it: CI, the bench, the stress round.
  2. What they find is fixed before the pin when it is a regression, a wrong text or lost content: a failing test
     first, a measurement on saved pages, a review by a second agent. The brief that has worked for the reviewer:
     the range of commits, what each does, how it was measured, and the questions to break it on.
  3. The pin commit is the version strings and CHANGELOG's section alone: a few lines, each checked against the
     changes. A summary has said more than the code did.
  4. Every suite on the pin's exact tree: Windows alone on its machine, and Linux under Python 3.9.
  5. Push dev, publish, CI on the pin, then the tag. No push to dev while the pin's `install.yml` run goes: a new
     push cancels it. A macOS arm64 job "cancelled" with no steps was never given a runner: run it again
     (`gh run rerun <id> --failed`); it is not the code.
- The maintainer tests the harnesses when it suits. A pin does not wait for those tests, and what they find goes
  into the next version; `tests/contract.py` cuts every answer as each harness does in the meantime.
- A pinned version gets an annotated tag on main's commit; tags are set as whoever leads the work sees fit. A GitHub
  Release and an announcement only on the maintainer's word.
