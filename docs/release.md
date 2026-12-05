# Versions: how one is pinned

Read this before pinning a version. How `main` is published after an ordinary change is in `CLAUDE.md` (Workflow).

## What a pin needs

A version is pinned once:
- every suite and CI's whole matrix are green on the candidate;
- the acceptance bench has run (`docs/tests.md`, The acceptance bench);
- a stress round of a small model has run: several agents (Haiku), each on a different research question made up
  for that round, finding sources by web search and reading them only with the skill, each then answering a
  questionnaire on how the skill served it (what was missing, where it erred, whether a text looked whole or cut,
  which advice it followed, what else would help). `docs/agent-tests.md`, The stress round, says how it is run.

Each finding is sorted at once: fixed now, a line of `ROADMAP.md`, or a line of `DECISIONS.md` when it is turned
down.

The maintainer tests the harnesses when it suits. A pin does not wait for those tests, and what they find goes into
the next version; `tests/contract.py` cuts every answer as each harness does in the meantime.

## The order that has worked

1. The candidate is on dev, pushed and published. On it: CI, the bench, the stress round.
2. What they find is fixed before the pin when it is a regression, a wrong text or lost content: a failing test
   first, a measurement on saved pages, a review by a second agent. The brief that has worked for the reviewer: the
   range of commits, what each does, how it was measured, and the questions to break it on.
3. The pin commit is the version strings (`CLAUDE.md`, Workflow, names them) and CHANGELOG's section alone: a few
   lines, each checked against the changes. A summary has said more than the code did.
   `python -X utf8 tools/pin.py X.Y.Z [--date YYYY-MM-DD] [--dry]` moves the strings and turns "Unreleased" into
   the version's section, under a new empty one; it writes nothing unless each string is found once and the
   section holds a line.
4. Every suite on the pin's exact tree, each run's summary ending `GREEN` and its head naming the pin's commit:
   Windows alone on its machine (`sh tools/run_suites.sh --python <a Python with CI's engines> --commit <pin> OUT`),
   and Linux under Python 3.9 with no environment of the skill, so that every read runs under 3.9
   (`--python <a Python 3.9> --venv <folder> --ci`, with `--commit` or, under WSL, `--archive`; `docs/tests.md`,
   Running the suites).
5. Push dev, publish, CI on the pin, then the tag. No push to dev while the pin's `install.yml` run goes: a new
   push cancels it. A job that was cancelled with no steps is in `docs/ci.md`, Reading a run.

## The tag and the release

- A pinned version gets an annotated tag on main's commit; tags are set as whoever leads the work sees fit.
- A GitHub Release and an announcement only on the maintainer's word.
