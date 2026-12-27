# Versions: how one is pinned and released

Read this before pinning a version. `main` and the installed copy change by a release alone, on the maintainer's word
(`CLAUDE.md`, Rules).

## The two branches

- `dev` holds all of the work: code, tests, CI, documents, marketing. A push to it publishes nothing.
- `main` is the skill alone, which users install and update from, so a push to it is a release. `tools/publish.py` makes
  it from `dev`'s committed HEAD, and nobody commits to it by hand.

## What a pin needs

A version is pinned once:
- every suite and CI's whole matrix are green on the candidate;
- the acceptance bench has run (`docs/tests.md`, The acceptance bench);
- a stress round of a small model has run: several agents (Haiku), each on a different research question made up
  for that round, finding sources by web search and reading them only with the skill, each then answering a
  questionnaire on how the skill served it (what was missing, where it erred, whether a text looked whole or cut,
  which advice it followed, what else would help). `docs/agent-tests.md`, The stress round, says how it is run.

Each finding is sorted at once: fixed now, put into `ROADMAP.md`, or, when it is turned down, its reason written in a
phrase where the matter is described (`docs/`, `ARCHITECTURE.md`).

The maintainer tests the harnesses when it suits. A pin does not wait for those tests, and what they find goes into
the next version; `tests/contract.py` cuts every answer as each harness does in the meantime.

## The order that has worked

1. The candidate is on dev, pushed. On it: CI, the bench, the stress round. The round reads a copy of the candidate as a
   user would have it, not the installed one: `git archive -o X.tar <candidate> SKILL.md README.md LICENSE scripts
   references`, unpacked into a folder named `read-page`.
2. What they find is fixed before the pin when it is a regression, a wrong text or lost content: a failing test
   first, a measurement on saved pages, a review by a second agent. The brief that has worked for the reviewer: the
   range of commits, what each does, how it was measured, and the questions to break it on.
3. The pin commit is the version strings (SKILL.md's version and date, `readpage.VERSION`,
   `mcp_server.SERVER_VERSION`, README's) and CHANGELOG's section alone: a few lines, each checked against the
   changes. A summary has said more than the code did.
   `python -X utf8 tools/pin.py X.Y.Z [--date YYYY-MM-DD] [--dry]` moves the strings and turns "Unreleased" into
   the version's section, under a new empty one; it writes nothing unless each string is found once and the
   section holds a line. The version strings move at a release alone.
4. Every suite on the pin's exact tree, each run's summary ending `GREEN` and its head naming the pin's commit:
   Windows alone on its machine (`sh tools/run_suites.sh --python <a Python with CI's engines> --commit <pin> OUT`),
   and Linux under Python 3.9 with no environment of the skill, so that every read runs under 3.9
   (`--python <a Python 3.9> --venv <folder> --ci`, with `--commit` or, under WSL, `--archive`; `docs/tests.md`,
   Running the suites).
5. Push dev and read CI on the pin (a job that was cancelled with no steps: `docs/ci.md`, Reading a run). No push to dev
   while the pin's `install.yml` run goes: a new push cancels it.
6. On the maintainer's word publish: `python tools/publish.py --push --install <skills folder>/read-page`, from a clean
   `dev`; then the tag. The script knows no `--help`: whatever it is given, it commits to the local `main`.
7. See to every harness of the maintainer's machine at once. One that does not read the shared folder `~/.agents/skills`
   sees only the skills of its own (Claude Code `~/.claude/skills`, LM Studio `~/.lmstudio/skills`). So one clone stands
   in the shared folder, each such harness has a link to it in its own folder (on Windows a junction; Claude Code
   follows it), and the pull of step 6 serves them all. `CLAUDE.local.md` lists the harnesses of the machine: look for
   ones installed since, and see that each names the skill among its own.

## The tag and the release

- A pinned version gets an annotated tag on main's commit; tags are set as whoever leads the work sees fit.
- A GitHub Release and an announcement only on the maintainer's word.
