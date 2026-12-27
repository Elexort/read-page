# read-page: the project's rules and its map

read-page is a skill for AI agents: one command reads a web page or a document and answers with its text and with proof
of what was obtained. "The maintainer" is the project's owner, whom the common rules call the user; "a user" here is
whoever has installed the skill.

## What is public

- The repository is public: whatever lies in it, `STATE.md`, `work/` and commit messages included, anyone may read. A
  fault that could be turned against a user is described in the maintainer's `local/` alone until it is mended; the
  public files name its item of the roadmap and say no more.
- A push to `dev` publishes nothing. A push to `main` is a release: users install and update the skill from it. A tag
  starts nothing. More: `docs/release.md`, `docs/ci.md`.

## Rules

What the skill is:
- **It suits everyone.** It has to work for any agent, on any system and in any shell, a weak model included. It is not
  fitted to one program or one machine.
- **A general solution is better than a particular one.** A change for the sake of one site is avoided where it can be:
  look for a rule that helps other pages too. Where nothing but a case of its own will do, the maintainer decides.
- **The MCP server and the command line differ as little as can be by default**: they work alike, give the same result
  and, where possible, use the same code. There may be differences, but each is agreed with the maintainer explicitly
  and written down in `docs/mcp.md`.
- **The quality of a read comes before its speed.** A speed-up that makes a read worse may be taken when it gains many
  times more than it loses, both are measured and the maintainer agrees. A loss that the answer does not tell will not
  do: the skill promises to say what it obtained.
- **A change must not make reading worse.** If it alters what a read gives, the old code is compared with the new on the
  saved pages (`docs/tests.md`). Where something got worse, mend it or discuss it with the maintainer.
- **What `README.md` promises is kept.** Its section What it promises is the contract with the users: before you change
  what the skill does, see that the contract holds. To change a promise is the maintainer's decision.

How it is changed:
- **Before a commit** run the suites that the change touches, and the lint. A full pass is for a release; after a push
  to `dev` CI runs every suite but the one that asks other people's services, for a failure there may be theirs.
- **`main` and the maintainer's installed copy change only by the release of a version**, on the maintainer's word. What
  a release needs: `docs/release.md`.
- **The skill's environment is changed through `readpage.py --setup` alone.** A setup made for a test goes into an empty
  folder (`READ_PAGE_HOME`), removed afterwards.

## Commands

- A suite: `python -X utf8 tests/<suite>.py` from the repository's root; it ends with `N ok, M failed`.
- Lint, as CI does: `python -m ruff check --no-cache --select F scripts tests tools` and
  `uvx vermin --target=3.8- --violations --no-tips --eval-annotations scripts tests tools`.

## The map

- `STATE.md`: what is in work and what waits for the maintainer. `ROADMAP.md`: planned and postponed work.
  `ARCHITECTURE.md`: given with this file. `CHANGELOG.md`: a line under "Unreleased" when a user will notice a change.
  `SECURITY.md`: how a vulnerability is reported.
- **What a user installs**: `SKILL.md`; `references/`, details for an agent that uses the skill; `README.md`, the skill
  for people; `scripts/`, the engine and the MCP server; `LICENSE`; `.gitattributes`.
- `tests/`: the suites. `tools/`: publishing, CI's jobs, the instruments run by hand. `work/`: working papers.
- `docs/`: how the project is built; not installed, so nothing in `references/` links to it.
  - `docs/adding.md`: every place where a new flag, signal, reader, adapter, format, component or suite is named.
  - `docs/fetching.md`: HTTP, redirects, the browser and its guard, public readers, site adapters, the archive.
  - `docs/extraction.md`: the extractors, the block rule, the rules that shape the text after them.
  - `docs/answer.md`: the answer's size, the outline, the lines around the text, the saved copy.
  - `docs/tabs.md`: tabs, sections and selects, and which one is shown.
  - `docs/documents.md`: PDF, office files, archives, pictures: how each is recognised and converted.
  - `docs/ocr.md`: where OCR runs, its language packs. `docs/video.md`: the yt-dlp call, the subtitles.
  - `docs/languages.md`: encodings, addresses outside ASCII, locales.
  - `docs/deadline.md`: the 55 s of a read, the bounds of its steps, the debug log.
  - `docs/setup.md`: how `--setup` builds the environment. `docs/pins.md`: the versions it installs.
  - `docs/mcp.md`: how the MCP server is built and how it differs from the command line.
  - `docs/tests.md`: writing a check, running the suites, old code against new, the bench, what a test can miss.
  - `docs/agent-tests.md`: tests with small-model agents, the sandbox they run in.
  - `docs/ci.md`: what GitHub runs and how a red run is read. `docs/release.md`: branches, versions, publishing.
  - `docs/sites.md`: the registry of pages that broke the skill; a row when one is read right.
  - `docs/marketing/`: how the skill is shown to people; a line in `cases.md`, with its source, when a change sells.
- `CLAUDE.local.md` and `local/`: one machine's paths and traps, and what is private to the project; git-ignored.

@ARCHITECTURE.md
