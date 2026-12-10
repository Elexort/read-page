# read-page: notes for working on this repo

read-page is a skill for AI agents: one command reads a URL or a document and answers with its text and with proof
of what was obtained. This file is for developing the skill. The repository is public: whatever is written in it,
the state file and the working papers included, is for anyone to read.

## The map

- `STATE.md`: what is in work, what is owed and what is open with the maintainer. Whoever leads the work reads it
  first and alone writes it.
- `DECISIONS.md`: what was decided or turned down, and why. Read it before proposing a change of design.
- `ROADMAP.md`: what is put off - planned work, what waits for a measurement, ideas.
- `CHANGELOG.md`: what each version brought, a few lines a user reads in seconds; its "Unreleased" section gathers
  what a user will notice in the next one.
- What a user installs: `SKILL.md`, the procedure for an agent that uses the skill; `references/`, the details that
  agent may need, and no more than a user of the skill needs; `README.md`, the skill for people; `scripts/`, the
  engine (`readpage.py` with its modules, and the MCP server `mcp_server.py`); `LICENSE`.
- `SECURITY.md`: how a vulnerability is reported and what is in scope. README links to it.
- `docs/`: how the project is built and the measurements behind it, a subject a file. It is not installed, so
  nothing in `references/` links to it.
  - `docs/ci.md`: what each workflow runs and how a run is read. Read it when a run is red, and before changing a
    workflow or a `tools/ci_*` script.
  - `docs/tests.md`: the parts of the test rig a suite's name does not show - running the suites, old code against
    new on saved pages, the acceptance bench, the weak-laptop emulation and the other instruments of `tools/`, the
    probes, the stacks of a read that does not end, what a test can miss, a Python under another code page, what a
    packaged Windows app sees. Read it before a pass of the suites and before a measurement.
  - `docs/agent-tests.md`: tests with small-model agents - the sandbox they run in, the stress round, a test of a
    wording, an injection test, a harness's cut, free models through goose. Read it before any of them.
  - `docs/release.md`: what a pin of a version needs, and the order that has worked. Read it before a pin.
  - `docs/pins.md`: where each version `--setup` installs is pinned and how a pin moves; the frame fold's data
    file. Read it before moving a pin, and after changing the fold's rules.
  - `docs/stress-findings.md`: what each entry of the old register of test findings was, by its number: the key to
    a comment's `STRESS-FINDINGS 40`. Nothing is added to it.
  - How the engine is built, each read before changing what it describes:
    - `docs/fetching.md`: the HTTP channels and TLS fingerprints, redirects, the browser (which, when, its guard
      against the local network), the public readers, the site adapters, the archive, screenshots.
    - `docs/extraction.md`: the extractors, the block rule, and the rules that shape the text after them.
    - `docs/answer.md`: the answer's size and where a block ends, the outline, the lines around the text and
      `next:`, the blanking of a page's line that imitates them, redirects, the saved copy.
    - `docs/tabs.md`: what is marked as a tab, a section or a select, and which tab is shown.
    - `docs/documents.md`: how a document is recognised and converted - a PDF's tables and their processes, the
      shelved window and hybrid PDF reads, the office readers and the skill's own, archives, a document's pictures,
      why no markitdown or pandoc.
    - `docs/ocr.md`: where OCR runs, a text PDF's scanned and garbled pages, how a page's packs are chosen, the
      packs `--setup` fetches, text in pictures (built, not merged), the measurements.
    - `docs/video.md`: the yt-dlp call, which subtitle track is read, the formats, yt-dlp's own update, what is
      not done for video.
    - `docs/languages.md`: a page's encoding, addresses outside ASCII, locales, programs with narrow arguments.
    - `docs/deadline.md`: the 55 s deadline, every step's bound and how it is sized, the debug log, the weak-laptop
      emulation. Read it too when a read ran out of time.
    - `docs/setup.md`: how `--setup` builds and checks the environment, its folder and rights, mirrors, and how a
      read enters the environment.
    - `docs/mcp.md`: how the MCP server is built, and how each client counts a result.
- `tests/sites.md`: the registry of sites where the skill broke, where it works and where it does not yet. How many
  of them are read right is the measure of improvement.
- `marketing/`: how the skill is shown to people. `cases.md`, the cases that sell, each with its evidence and its
  source; `ideas.md`, every idea raised and its verdict; `competitors.md`, the tools to compare with;
  `positioning.md`, audiences and channels; `learning.md`, the materials already looked at; `role.md`, the prompt
  of a marketer's session, which has not been started. Read `cases.md` before changing what README claims.
- `work/`: the working papers of the tasks in hand, a folder a task, with nothing personal in them. A paper that
  has to name one machine's paths, or that draws on private material, is kept outside git.
- `CLAUDE.local.md`: one machine's paths and traps, where its maintainer keeps the corpora and the saved pages, and
  what is private to the project. It is git-ignored, so a contributor may keep a file of their own under that
  name.

`tools/` holds what publishes the skill, what makes its locks and its fold, what CI's jobs run, and the instruments
a developer runs by hand (`docs/tests.md` and `docs/agent-tests.md` say how each is run).

A comment or a test that says `KNOWN-ISSUES 405` or `row 405` names a row of the `KNOWN-ISSUES.md` table, which
`DECISIONS.md` and `ROADMAP.md` replaced: `git show e4e3192:KNOWN-ISSUES.md` has every row whole. One that says
`STRESS-FINDINGS 40` names an entry of the old register of test findings, which was taken apart into `ROADMAP.md`,
`DECISIONS.md` and `tests/sites.md`: `docs/stress-findings.md` has a row for every entry.

## Rules
- The skill serves any agent, OS and shell, weak models included. Nothing is tailored to one harness or to one
  machine.
- `SKILL.md` is the procedure; details go to `references/`. Try not to swell its text: a change may call for
  editing the lines that are there, not for new ones. After a change read it through for contradictions, for places
  that can be read two ways, and for anything unclear.
- The skill installs nothing without the user's consent. Keys are the user's own.
- Measure before adopting a change, and read some of what was measured: a score that strips punctuation and spaces
  is blind to scrambled numbers and glued words (`tools/measure.py` runs old code against new over saved pages).
  Fix a defect with a failing test first.
- A change carries its documents in the same commit: what `README.md`, `references/*`,
  `references/manifest-schema.json` and the subject's file in `docs/` say of the thing changed (a measurement and
  how a thing is built go to `docs/`, what a user of the skill acts on to `references/`); a line of `CHANGELOG.md`
  (Unreleased) when a user will notice the change; a line of `DECISIONS.md` when it decides or turns down something
  a later change might undo; a line of `ROADMAP.md` when it puts something off; a row of `tests/sites.md` when a
  site that broke is read right; a case of `marketing/cases.md`, one line with its source, when the change
  plainly sells.

## Tests
- Each suite: `python -X utf8 tests/<suite>.py` from the repo root; it ends with `N ok, M failed`. Run them with
  `PYTHONDONTWRITEBYTECODE=1` (Claude Code sets it; a plain terminal does not): the suites import the skill's
  modules, and a `__pycache__` beside them is listed to agents. `python -m py_compile` writes one whatever the
  variable says: check syntax with ruff. `sh tools/run_suites.sh --python <a Python with CI's engines> OUT` runs them
  in a row, the paid readers' keys unset, and its last line says `GREEN` or `NOT GREEN` (`docs/tests.md`, Running
  the suites).
- Offline: reading sources blocks images speed mcp_parallel timeouts deadline formats statuses security contract
  props fixes channel office_fixtures docreaders mcp_smoke setup_audit environment cjk. Live: browser_live,
  sources_live. CI's offline jobs install no Playwright (their browser is Chrome's `--dump-dom`: no download
  events, no cookies): a check that needs Playwright goes in `tests/browser_live.py`, which CI's browser job runs.
- While working, run the suites a change touches; before a commit, all of them. A full pass that gates a push runs
  alone on its machine: a second suite beside it makes the timing checks fail.
- Local green is not CI green. Bugs that belong to one OS (sockets and processes on Linux, paths and subprocesses
  on Windows) show only there, and CI's oldest Python (3.9) has an older trafilatura and PyMuPDF, which read some
  pages differently. Where you can, run the suites under it before pushing a change to extraction or to the tests;
  read a push's CI run once it has finished (`docs/ci.md`: what runs on a push, and how a red run is read).
- What a check must be:
  - It fails on the wrong path and does not pass through a fallback. A broken EPUB reader once passed because
    PyMuPDF read the book in its place.
  - A defence's test includes fakes that got past the defence as it stood.
  - A timing check compares n with 4n, best of three, never against a bound in seconds, and counts the work where
    it can. A scan made linear is also shown to give what the old one gave on random input.
  - It leaves no folder behind: a folder it makes comes from `harness.mkdtemp`, which removes it by the path it made
    when the suite ends (and keeps it, saying where, when a check failed; `docs/tests.md`).
  - It never assumes an ASCII temp folder or a UTF-8 console: `text=True` always has an `encoding`, and a check that
    is about an ASCII path makes one (`ascii_base()` in `tests/environment.py`).
- On a machine where `readpage.py --setup` has run, every suite that starts `readpage.py` or the MCP server as a
  process tests the environment's engines (they go under its Python by themselves); in-process checks use the
  Python the suite runs in. `READ_PAGE_SKIP=env` keeps the environment out only of the reads of a test that sets no
  `READ_PAGE_SKIP` of its own; `tools/run_suites.sh --ci` keeps it out of all of them, as on CI, which has none.
- The skill's own environment is changed through `readpage.py --setup` alone. A `--setup` made for a test goes into
  an empty `READ_PAGE_HOME`, removed afterwards. Never `uv python uninstall`: it has dropped another Python's
  registry key.
- A suite and the acceptance bench drop the paid readers' keys by themselves (`tests/harness.py`, from the skill's
  `READER_KEY_NAMES`), so that a run does not use up their limit, and a read inside the suite's own process does not
  ask the readers. `READ_PAGE_TEST_KEEP_KEYS=1` keeps them for a test of the readers (`tests/sources_live.py` sets it).
- Agent tests may run on free models without asking. A page made to test an injection asks for something harmless.
- A real page may carry a real injection. So a test agent that reads the open web runs in the sandbox alone, after
  the sandbox's self-test has passed (`docs/agent-tests.md`). A test agent in a harness that the sandbox does not
  hold (goose) is given the pages it reads, the rig's own or public ones picked for the test, and no task that
  sends it to search the web.
- Binary fixtures go in `tests/ocr/` (small 1-bit PNGs cut from public-domain scans, for the real-tesserocr checks of
  `tests/environment.py`). `tests/fixtures/` is git-ignored (the offline corpus's pages belong to their sites), so a
  worktree has none: copy it from the main checkout.
- Lint as CI does: `python -m ruff check --no-cache --select F scripts tests tools` (no `.ruff_cache` in
  the skill's folder) and
  `uvx vermin --target=3.8- --violations --no-tips --eval-annotations scripts tests tools`.
- On Windows, stopping a background test run leaves its children alive: kill the tree with
  `taskkill /T /PID <pid> /F` before starting another run. Stop a run by the PID of your own launch, never by a
  pattern of its command line: another session may be running the same suite. Files the same way: remove what you
  made, never folders by a pattern of their names, for the temp folder and the page cache are shared.

## Workflow
- Two branches. `dev` is the development branch: the code, tests, CI, notes; work and commit
  here. `main` is the skill alone - what a clone or a ZIP installs, and what the installed copy in
  the skills folder is (a clone of main). Never commit to main by hand:
  `python tools/publish.py --push --install <skills folder>/read-page` copies SKILL.md, README.md,
  scripts/, references/, LICENSE and .gitattributes there, from dev's committed HEAD. Run it in a
  dev working copy with a clean tree. Dev is pushed and main published after every change, without asking, the
  suites green first. The one hold: once the maintainer says that they are about to test the skill in other
  harnesses, nothing is pushed or published until they say the tests are over, so that the copy under test does
  not change.
- Each change is a commit of its own. The version strings (SKILL.md's metadata and date, `readpage.VERSION`,
  `mcp_server.SERVER_VERSION`, README) move only when a version is pinned (`docs/release.md`); until then
  CHANGELOG's "Unreleased" section gathers what users will notice.
- What `--setup` installs is pinned, and a pin moves only after the suites ran green with it; `scripts/framefold.txt`
  is made by a tool, not by hand (`docs/pins.md` for both).
