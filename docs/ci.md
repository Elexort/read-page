# CI: what each workflow runs, and how a run is read

Read this when a CI run is red, and before changing a workflow or one of the `tools/ci_*` scripts. What a check
must be, and the suites run by hand, are in `docs/tests.md`.

The workflows live on `dev` alone (`main` is the skill alone). `gh workflow run <file> --ref <branch>` starts one from a
branch that has the file, though the default branch has no workflow; one that has never run cannot be started so.

## The workflows

- `tests.yml`, every push and pull request: the offline suites on Linux and Windows, a browser job, lint. What its
  offline jobs lack is in `docs/tests.md` (What a check must be).
- `macos.yml`, pushes to dev: the offline suites and the browser suite on macOS.
- `install.yml`, pushes to dev and ci-install: the real `--setup` on every free runner, in containers, behind a proxy
  that inspects TLS and under Chinese code pages. `tools/ci_install.py` holds what its jobs measure and assert.
- `detach.yml`, pushes to ci-detach: a measurement for a hybrid read, not a test of the skill (`tools/ci_detach.py`).

`tests/sources_live.py` runs in none of them, for it asks other people's services and a failure there may be theirs: it
is run by hand after a change to the readers, the site adapters or the archive, and in a full pass.

A push of documents alone may go without a run, `[skip ci]` in the subject of its last commit: no suite opens
`README.md`, `ARCHITECTURE.md`, `docs/` or `work/`. One job does read `README.md`: `skills-cli` of `install.yml` takes
its `npx skills add` command from it.

## Reading a run

- The run of a push is read once it has finished. Every suite runs even when an earlier one failed, so read all of a red
  run.
- A failed job: `gh run view <id> --log-failed`, once the whole run is done. For a finished job of a run still
  going: `gh api --allow-escape-sequences repos/<owner>/<repo>/actions/jobs/<id>/logs`. `install.yml` also leaves
  the artifacts `install-logs-*` (setup.log, setup-detail.log, setup.json, each suite's log).
- A macOS job "cancelled" with no steps was never given a runner: run it again (`gh run rerun <id> --failed`); it is
  not the code. The job's annotations say so (`gh api repos/<owner>/<repo>/check-runs/<job id>/annotations`). GitHub has
  been short of Macs since November 2026, arm64 first, and gives a job up after 15 minutes in the queue while its status
  page is green; its staff expect more of them from January 2027 and the usual service over January and February
  (https://github.com/orgs/community/discussions/211885). Till then a run may take several tries, hours apart.
- The first start of the Chrome that GitHub's Linux machines have takes 10 s and more on one machine of three, and the
  next one 0.8: the disk of a machine just made is filled as it is read (nine machines, 2027-01-01). So a check that
  gives one start of a browser a bound fails there now and then, with nothing wrong.
- Chrome asks Google for things of its own, some 14 requests a start; `tools/ci_proxy.py` knows them (`CHROMES_OWN`).

## A version that nobody may read yet

The code of a version that closes vulnerabilities is not on GitHub in the open before the version is out
(`docs/release.md`), and the only Macs there are for a check are GitHub's. `tools/ci_sealed/seal.sh`, from the project's
root in Git Bash, puts a commit's tree encrypted on the branch `ci-mac`. The workflow there runs what `macos.yml` and the
`setup` job of `install.yml` run; its log, which anyone reads, says a suite's name and counts alone, and what the suites
wrote comes back as an encrypted artifact.

- `seal.sh make <commit> <new folder>`, `seal.sh push <folder>`, then `python -X utf8 tools/ci_sealed/watch.py` in the
  background: it ends when a machine was given and its job has finished. A try that was given none starts the next by
  itself after 45 minutes, for 30 days. One Mac of each kind of processor is enough.
- A result: `gh run download <run> -D <folder>`, then `seal.sh read <folder>/<artifact>/plain.bin <out>` (`setup.bin` for
  the setup's part). In it: `plain/offline/summary.txt`, `plain/browser/summary.txt`, `setup/ci-suites-.txt`, and each
  suite's log.
- On an Intel Mac the setup's part runs alone: pip compiles PyMuPDF there for over half an hour (`docs/setup.md`).
- The lists `runners.json` and `suites.txt` say where and what; `RUNNERS` and `SUITES` stand in for them. GitHub's Linux
  works too (tried), its Windows was not tried: with both, all of CI could be had before the push.
- `seal.sh clean` once the version is out.
