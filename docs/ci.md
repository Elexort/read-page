# CI: what each workflow runs, and how a run is read

Read this when a CI run is red, and before changing a workflow or one of the `tools/ci_*` scripts. What a check
must be, and the suites run by hand, are in `docs/tests.md`.

The workflows live on `dev` alone (`main` is the skill alone): `gh workflow run <file> --ref <branch>` works from a
branch that has the file, though the default branch has no workflow.

## The workflows

- **`tests.yml`**, on every push: Ubuntu with Python 3.9 and 3.12, Windows, a browser job, lint. What its offline
  jobs lack is in `docs/tests.md` (What a check must be).
- **`macos.yml`**, on every push to dev, or by hand from the Actions tab: macOS 15, arm64, the suites of `tests.yml` but
  `tests/environment.py`, which only `install.yml` runs on a Mac.
- **`install.yml`**, on pushes to dev and ci-install, and by hand: the real install, on every free runner (Linux,
  Windows, macOS; x64 and arm64). It runs `--setup` into a folder with a space and Cyrillic in its path and the
  suites under the environment's Python; then a user's clone-and-read (and README's ZIP), a bare Python, containers
  (Alpine, Ubuntu 20.04 and 24.04, Debian 11, Rocky 8, Fedora, Arch, openSUSE), a proxy that inspects TLS
  (`tools/ci_proxy.py`: mitmproxy, its root in the OS's store), a Windows whose Python has the code page 936 or 950
  in a profile named in Chinese (`tools/ci_acp.py`: an application manifest with `activeCodePage`, asserted by
  `GetACP()`), and the suites under `LC_ALL=zh_CN.GBK` (none told `-X utf8`, then `tests/cjk.py` once more told so:
  what it writes is UTF-8 bytes in a GBK world).
- **`detach.yml`**, on pushes to ci-detach, and by hand: a measurement for a hybrid read, not a test of the skill.
  It finds out whether a helper a command starts detached outlives the command and its step on Linux, macOS and
  Windows runners, in each shell (`tools/ci_detach.py`: start, then check; it writes in the runner's temp folder
  alone). It runs on a push because a workflow that never ran cannot be started by hand from a branch.

`tests/sources_live.py` runs in none of them, for it asks other people's services and a failure there may be theirs: it
is run by hand after a change to the readers, the site adapters or the archive, and in a full pass.

A push of documents alone may go without a run, `[skip ci]` in the subject of its last commit: no suite opens `README.md`,
`ARCHITECTURE.md`, `docs/` or `work/`.

## `install.yml` in detail

- `tools/ci_install.py` is what the jobs run. A matrix row's `expect` lists what its platform lacks for want of
  wheels (a floor), and any other gap is red.
- The job `skills-cli` (Linux, shell steps of its own) covers README's other way in,
  `npx skills add Elexort/read-page -g` (the skills CLI of Vercel Labs, Node 22.20 or newer). It takes the command
  from README itself, runs it with a throwaway HOME and asserts what README says it leaves: the folder `read-page`
  in `$HOME/.agents/skills` with SKILL.md, `scripts/readpage.py` and `references/`, Claude Code's link to it, every
  file of `main`. The CLI installs `main` (the default branch), not the pushed commit. The paths are the CLI's
  (docs/agents.md of its repository), so a red run after its release may be the CLI's change: read what the step
  printed, then README's line.
- `tools/ci_proxy.py`, `tools/ci_acp.py` and `tools/ci_container.sh` change the machine they run on (a trusted root
  certificate, patched copies of programs, the package sources). Off GitHub Actions they refuse unless given
  `--on-this-machine` (the container script runs in a container alone), and `ci_proxy.py stop` and
  `ci_acp.py restore` undo what they did.
- A run takes about 45 minutes (the suites). A new push to the same branch cancels a run that is still going.

## Reading a run

- The run of a push is read once it has finished. Every suite runs even when an earlier one failed, so read all of a red
  run.
- A failed job: `gh run view <id> --log-failed`, once the whole run is done. For a finished job of a run still
  going: `gh api --allow-escape-sequences repos/<owner>/<repo>/actions/jobs/<id>/logs`. `install.yml` also leaves
  the artifacts `install-logs-*` (setup.log, setup-detail.log, setup.json, each suite's log).
- A macOS arm64 job "cancelled" with no steps was never given a runner: run it again
  (`gh run rerun <id> --failed`); it is not the code.
