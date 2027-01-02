# read-page: the project's rules and its map

read-page is a skill for AI agents: one command reads a web page or a document and answers with its text and with proof
of what was obtained. "A user" here is whoever has installed the skill.

## What is public

- The repository is public: whatever lies in it, `STATE.md`, `work/` and commit messages included, anyone may read. A
  fault that could be turned against a user is described in the developer's `local/` alone until it is mended; the
  public files name its item of the roadmap and say no more.
- A push to `dev` publishes nothing. A push to `main` is a release: users install and update the skill from it. A tag
  starts nothing. More: `docs/release.md`, `docs/ci.md`.

## Rules

What the skill is:
- **It suits everyone.** It has to work for any agent, on any system and in any shell, a weak model included. What it
  knows of single programs is one table (`scripts/callers.py`) that only fits an answer's size to what the program passes
  on; a program that is not in it loses nothing, and nothing else in the skill is fitted to a program or a machine.
- **A general solution is better than a particular one.** Nothing is made for the sake of one site: look for a rule that helps
  other pages too (sites that need a case of their own wait for the developer in `ROADMAP.md`, particular-sites). What fits many sites may be held as a
  list, apart from the code. Each new mechanism with a list is agreed with the developer first.
- **The MCP server and the command line differ as little as can be by default**: they work alike, give the same result
  and, where possible, use the same code. There may be differences, but each is agreed with the developer explicitly
  and written down in `docs/mcp.md`.
- **An advice is given only where the agent or the user decides.** Where the skill can work out the one next step by
  itself, it takes that step in the same read, while the time lasts, and does not spend a turn of the model on advice.
- **What is missing is worse than what is extra.** Useful text of a page that is lost is a serious fault. Where a choice cannot
  be avoided, the extra stays; but the extra is a fault too, and the aim is all of the useful text and nothing beside it.
- **The quality of a read comes before its speed.** A speed-up that makes a read worse may be taken when it gains many
  times more than it loses, both are measured and the developer agrees. A loss that the answer does not tell will not
  do: the skill promises to say what it obtained.
- **A change must not make reading worse.** If it alters what a read gives, the old code is compared with the new on the
  saved pages (`docs/tests.md`). Where something got worse, mend it or discuss it with the developer.
- **What `README.md` promises is kept.** Its section What it promises is the contract with the users: before you change
  what the skill does, see that the contract holds. To change a promise is the developer's decision.

How it is changed:
- **Before a commit** run the suites that the change touches, and the lint. A full pass is for a release; after a push
  to `dev` CI runs every suite but the one that asks other people's services, for a failure there may be theirs.
- **`main` and the developer's installed copy change only by the release of a version**, on the developer's word. What
  a release needs: `docs/release.md`.
- **The skill's environment is changed through `readpage.py --setup` alone.** A setup made for a test goes into an empty
  folder (`READ_PAGE_HOME`), removed afterwards.

## Commands

- A suite: `python -X utf8 tests/<suite>.py` from the repository's root; it ends with `N ok, M failed`.
- Lint, as CI does: `python -m ruff check --no-cache --select F scripts tests tools` and
  `uvx vermin --target=3.8- --violations --no-tips --eval-annotations scripts tests tools`.

## The map

- `STATE.md`: what is in work and what waits for the developer. `ROADMAP.md`: planned and postponed work.
  `ARCHITECTURE.md`: given with this file. `CHANGELOG.md`: a line under "Unreleased" when a user will notice a change.
  `SECURITY.md`: how a vulnerability is reported.
- **What a user installs**: `SKILL.md`; `references/`, details for an agent that uses the skill; `README.md`, the skill
  for people; `scripts/`, the engine and the MCP server; `LICENSE`; `.gitattributes`.
- `tests/`: the suites. `tools/`: publishing, CI's jobs, the instruments run by hand. `work/`: working papers.
- `docs/`: how the project is built; not installed, so nothing in `references/` links to it.
  - `docs/adding.md`: every place where a new flag, signal, reader, adapter, format, component or suite is named.
  - `docs/fetching.md`: HTTP, redirects, the browser and its guard, discussions, readers, site adapters, the archive.
  - `docs/extraction.md`: which code shapes the text and in what order; hidden text; tabs, sections, selects.
  - `docs/statuses.md`: how a status is decided: a wall, a sign-in, a page that is gone.
  - `docs/answer.md`: the answer's size, the lines around the text, the saved copy, lines that imitate the skill's.
  - `docs/callers.md`: how the limits of the programs that call the skill are measured (`tools/callers/`).
  - `docs/documents.md`: PDF, office files, archives, pictures: how each is recognised and converted.
  - `docs/ocr.md`: where OCR runs, its language packs, its scores. `docs/video.md`: which code reads subtitles.
  - `docs/languages.md`: encodings, addresses outside ASCII, locales.
  - `docs/deadline.md`: the harnesses' timeouts, how a step's bound is sized, the emulated weak laptop.
  - `docs/setup.md`: `--setup`, how a read enters its environment, how a pinned version moves, the frame fold's data.
  - `docs/mcp.md`: how the MCP server is built and how it differs from the command line.
  - `docs/tests.md`: writing a check, running the suites, old code against new, the bench, what a test can miss.
  - `docs/agent-tests.md`: tests with small-model agents, the sandbox they run in.
  - `docs/ci.md`: what GitHub runs, how a red run is read, a run on code that is not public yet. `docs/release.md`:
    branches, versions, publishing.
  - `docs/sites.md`: the registry of pages that broke the skill; a row when one is read right.
  - `docs/marketing/cases.md`: cases that sell the skill; a line, with its source, when a change sells.
- `CLAUDE.local.md` and `local/`: one machine's paths and traps, and what is private to the project; git-ignored.

@ARCHITECTURE.md
