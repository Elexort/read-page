# read-page: the project's rules and its map

read-page is a skill for AI agents: one command reads an address or a document and answers with its text and with proof
of what was obtained: which engine gave it, whether it may be only a part, what to do next. This file is for developing
the skill; an agent that uses it reads `SKILL.md`. "The maintainer" is the project's owner, whom the common rules call
the user; "a user" here is whoever uses the skill.

## What is public, and what a push does

- The repository is public: whatever is written in it, `STATE.md`, `work/` and commit messages included, anyone may
  read. A fault that could be turned against a user is described in the maintainer's `local/` alone until its mend is
  published; the public files name its item and say no more.
- `dev` is the development branch and holds all of the work: code, tests, CI, documents, marketing. A push to it
  publishes nothing; CI then runs the suites on Linux, Windows and macOS, all but `sources_live`, which asks other
  people's services.
- `main` is the skill alone, which users install and update from, so a push to it is a release. `tools/publish.py` makes
  it from `dev`'s committed HEAD, and nobody commits to it by hand.
- A tag starts nothing.

## Rules

What the skill is:
- **It serves any agent, system and shell, weak models included.** Nothing is tailored to one harness or one machine. A
  solution for one site is avoided: look for a general rule. Where a site cannot be read without a case of its own, the
  case is made only with the maintainer's approval.
- **The MCP server and the command line behave alike.** Every difference is listed in `docs/mcp.md` (How it differs from
  the command line), and a new one is made only with the maintainer's approval.
- **The quality of a read comes before its speed.** A speed-up that loses something may be taken when it gains many
  times more than it loses, both are measured and the maintainer agrees. A loss that the answer does not tell is never
  taken: the skill promises to say what it obtained.
- **What `README.md` promises to users binds every change** (its section What it promises).
- **`SKILL.md` is the procedure and stays short**, for every agent pays for it at each load; details go to
  `references/`. A change edits the lines that are there rather than adds new ones. After it read the file through: for
  contradictions, for what can be read two ways, for what is unclear.

How it is changed:
- **Before you propose a change of design, read the subject's file in `docs/` whole**: what was turned down stands there
  with its reason.
- **A change to what a read gives is measured before it is adopted**, old code against new on the saved pages
  (`tools/measure.py`), and some of what differs is read: a score that strips punctuation and spaces is blind to
  scrambled numbers and glued words.
- **A defect is mended with a failing test first.**
- **A comment and a check's name give their reason in words**, never by the number of a record, a finding or a review:
  the number outlives the table it points to.
- **Each change is a commit of its own and carries its documents**: `README.md` and `references/*`, with
  `manifest-schema.json` (what a user of the skill acts on); the subject's file in `docs/` (how it is built, what was
  measured, what was turned down and why); a line under "Unreleased" in `CHANGELOG.md` when a user will notice it; a row
  of `docs/sites.md` when a site that broke is read right; a line of `docs/marketing/cases.md`, with its source, when it
  plainly sells.
- **Before a commit: the suites that the change touches, and the lint.** No full pass is needed for a push to `dev`: CI
  makes it, all but `tests/sources_live.py`, which is run by hand after a change to the readers, the site adapters or
  the archive. Read the push's run once it has finished (`docs/ci.md`).
- **`main` and the installed copy change only by the release of a version, on the maintainer's word**, so that a version
  number names one code. Before it: a full pass, the acceptance bench and a round of agents (`docs/release.md`). The
  version strings move only then.
- **What tests and checks need may be downloaded without asking**, and a test with agents may run on free models without
  asking.
- **A test agent that reads the open web runs in the sandbox alone**, after the sandbox's self-test: a real page may
  carry a real injection. An agent in a harness that the sandbox does not hold (goose) is given the pages it reads, and
  no task that sends it to search the web (`docs/agent-tests.md`).
- **The skill's own environment is changed through `readpage.py --setup` alone**; a `--setup` made for a test goes into
  an empty `READ_PAGE_HOME`, removed afterwards. Never `uv python uninstall`: it has dropped another Python's registry
  key.

## Commands

- A suite: `python -X utf8 tests/<suite>.py` from the repository's root; it ends with `N ok, M failed`. In a plain
  terminal set `PYTHONDONTWRITEBYTECODE=1` (Claude Code sets it): harnesses list a `__pycache__` of `scripts/` to their
  models. `py_compile` writes one whatever the variable says: check syntax with ruff.
- Every suite: `sh tools/run_suites.sh --python <a Python with CI's engines> OUT`, alone on its machine, for a second
  suite beside it makes the timing checks fail. The last line says `GREEN` or `NOT GREEN`.
- Lint, as CI does: `python -m ruff check --no-cache --select F scripts tests tools` and
  `uvx vermin --target=3.8- --violations --no-tips --eval-annotations scripts tests tools`.

## The map

Beside this file: `STATE.md`, what is in work and what waits for the maintainer; `ROADMAP.md`, planned and postponed
work; `ARCHITECTURE.md` (given with this file); `CHANGELOG.md`, what each version brought, a few lines a user reads in
seconds; `SECURITY.md`, how a vulnerability is reported and what is in scope.

- **What a user installs**: `SKILL.md`; `references/`, the details an agent that uses the skill may need, and no more;
  `README.md`, the skill for people; `scripts/`, the engine and the MCP server; `LICENSE`; `.gitattributes`, which
  keeps the line ends LF.
- `tests/`: the suites. `tools/`: what publishes the skill, makes its locks and its fold, runs CI's jobs, and the
  instruments run by hand. `work/`: the working papers of the items and the tasks in hand.
- `docs/`: how the project is built and the measurements behind it. It is not installed, so nothing in `references/`
  links to it. Read a subject's file before changing what it describes:
  - `docs/adding.md`: every place where a new flag, signal, reader, adapter, extractor, format, component or suite has
    to be named, and the helper for each small job.
  - `docs/fetching.md`: the HTTP channels, redirects, the browser and its guard, public readers, site adapters, the
    archive, screenshots.
  - `docs/extraction.md`: the extractors, the block rule, the rules that shape the text after them.
  - `docs/answer.md`: the answer's size, the outline, the lines around the text and `next:`, the blanking of a page's
    line that imitates them, a redirect's `url:` line, the saved copy.
  - `docs/tabs.md`: what is marked as a tab, a section or a select, and which tab is shown.
  - `docs/documents.md`: how a document is recognised and converted: PDF tables, the office readers, archives, pictures;
    the shelved hybrid read; why no markitdown and no pandoc.
  - `docs/ocr.md`: where OCR runs, the packs `--setup` fetches, how a page's packs are chosen, what was measured.
  - `docs/video.md`: the yt-dlp call, which subtitle track is read, what is not done for video.
  - `docs/languages.md`: encodings, addresses outside ASCII, locales, programs with narrow arguments.
  - `docs/deadline.md`: the 55 s of a read, every step's bound, the debug log, a weak laptop. Read it too when a read
    ran out of time.
  - `docs/setup.md`: how `--setup` builds and checks the environment, its folder, mirrors; how a read enters it.
  - `docs/mcp.md`: how the MCP server is built, how it differs from the command line, how each client counts a result.
  - `docs/tests.md`: what a check must be, running the suites, old code against new, the bench and the other
    instruments, a read that hangs, what a test can miss, a packaged Windows app's own view of the files. Read it before
    you write a check, run a full pass or measure, and when a suite hangs or a file is not where it was written.
  - `docs/agent-tests.md`: tests with small-model agents: the sandbox, the stress round, a test of a wording, an
    injection test, a harness's cut, free models. Read it before any of them.
  - `docs/ci.md`: what each workflow runs, and how a red run is read. Read it before changing a workflow or a
    `tools/ci_*` script.
  - `docs/release.md`: what a release needs, and the order that has worked.
  - `docs/pins.md`: where each version that `--setup` installs is pinned and how a pin moves; the frame fold's data.
  - `docs/sites.md`: the registry of pages where the skill broke, works, or does not yet. How many of them are read
    right is the measure of improvement.
  - `docs/marketing/`: how the skill is shown to people: the cases that sell with their evidence, ideas, competitors,
    positioning. Read `cases.md` before changing what README claims.
- `CLAUDE.local.md` and `local/`: one machine's paths and traps, evidence of tests, what is private to the project.
  Git-ignored, so a contributor may keep their own under these names.

@ARCHITECTURE.md
