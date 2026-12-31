# Versions: how one is pinned and released

Read this before pinning a version. `main` and the installed copy change by a release alone, on the developer's word
(`CLAUDE.md`, Rules).

## The two branches

- `dev` holds all of the work: code, tests, CI, documents, marketing. A push to it publishes nothing.
- `main` is the skill alone, which users install and update from, so a push to it is a release. `tools/publish.py` makes
  it from `dev`'s committed HEAD, and nobody commits to it by hand.

## What a pin needs

A version is pinned once every suite and CI's whole matrix are green on the candidate, and the acceptance bench
(`docs/tests.md`, The acceptance bench) and a stress round of a small model (`docs/agent-tests.md`, The stress round)
have run on it. Each finding is sorted at once: fixed now, put into `ROADMAP.md`, or turned down.

Before it, the limits of the programs that call the skill are measured anew (`docs/callers.md`, The stand) and the table
in `scripts/callers.py` is corrected: an answer that has outgrown a program's limit comes cut to all its users.

A pin does not wait for the developer's tests of the harnesses: what they find goes into the next version.

## The order that has worked

1. The candidate is on dev, pushed. On it: CI, the bench, the stress round. The round reads a copy of the candidate as a
   user would have it, not the installed one: `git archive -o X.tar <candidate> SKILL.md README.md LICENSE scripts
   references`, unpacked into a folder named `read-page`.
2. A regression, a wrong text or lost content that they find is fixed before the pin: a failing test first, a
   measurement on saved pages, a review by a second agent. The reviewer's brief that has worked: the range of commits,
   what each does, how it was measured, and the questions to break it on.
3. The pin commit is the version strings and CHANGELOG's section alone. `python -X utf8 tools/pin.py X.Y.Z
   [--date YYYY-MM-DD] [--dry]` moves the strings and turns "Unreleased" into the version's section. Then cut that
   section to a few lines for a user, each checked against the changes, not against a summary of them.
4. Every suite on the pin's exact tree, each run's summary ending `GREEN` and its head naming the pin's commit:
   Windows alone on its machine (`sh tools/run_suites.sh --python <a Python with CI's engines> --commit <pin> OUT`),
   and Linux under Python 3.9 with no environment of the skill, so that every read runs under 3.9
   (`--python <a Python 3.9> --venv <folder> --ci`, with `--commit` or, under WSL, `--archive`; `docs/tests.md`,
   Running the suites). `browser_live` once more by itself with what CI's browser job has, the newest Playwright and
   PyMuPDF alone (`--python <such a venv's> --ci OUT browser_live`): the full pass gives it the engines and the pinned
   Playwright, so what it takes for granted shows on GitHub first, when the release is under way.
5. Push dev and read CI on the pin (a job that was cancelled with no steps: `docs/ci.md`, Reading a run). No push to dev
   while the pin's `install.yml` run goes: a new push cancels it.
6. On the developer's word publish, from a clean `dev`:
   `python tools/publish.py --push --install <skills folder>/read-page`; then the tag. The script knows no `--help`:
   whatever it is given, it commits to the local `main`.
7. See to every harness of the developer's machine at once. One that does not read the shared folder `~/.agents/skills`
   sees only the skills of its own (Claude Code `~/.claude/skills`, LM Studio `~/.lmstudio/skills`). So one clone stands
   in the shared folder, each such harness has a link to it in its own folder (on Windows a junction; Claude Code
   follows it), and the pull of step 6 serves them all. The map in `CLAUDE.local.md` names the list of the machine's
   harnesses: look for ones installed since, and see that each names the skill among its own.

## A version that closes vulnerabilities

From the first push that holds a mend anyone can read what is wrong with the version that people have. So, beside the
order above:

- Nothing of it goes to GitHub before the release, documents included: `dev` stays local. What the faults are is written
  in the developer's `local/` alone (`CLAUDE.md`, What is public).
- What a pin needs is had on the local candidate: the bench, the stress round, both full passes, `--setup` from nothing
  with the suites in it on Windows and under Linux, and a Mac of GitHub's on the encrypted tree (`docs/ci.md`, A version
  that nobody may read yet).
- On the developer's word the push, CI, `publish.py` and the tag follow close upon one another. The last commit of `dev`
  names main's: "X.Y.Z: closes vulnerabilities, please update". A macOS job that was given no machine is not waited for.
- CHANGELOG's section opens with the same words and tells of the faults no more than a user needs. Whether GitHub gets a
  security advisory too, the developer decides.

## The tag and the release

- A pinned version gets an annotated tag on main's commit; tags are set as whoever leads the work sees fit.
- A GitHub Release and an announcement only on the developer's word.
