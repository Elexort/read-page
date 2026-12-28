# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **In progress**: the lead accepts the mends of two old faults that the checks before 0.5.5 met (the branch
  `tls-and-cells`, its worktree of the same name; brief, state and the second review in `local/tls-and-cells/`): a line
  break inside a table's cell, and one that the lead's private notes name. The worker is done, its report read, the diff
  of `scripts/` too. The lead's own addition lies uncommitted in that worktree: a Word or PowerPoint table of one column
  keeps its lines (`office_row()`). Left: `formats` green on it (Windows, being run), the commit, the merge into the
  local `dev`, the lines for `ARCHITECTURE.md` and `docs/adding.md`, EIA's row in `docs/sites.md` (read right on the
  branch), the worktree and the branch removed.
- **On Windows, 68c0c45** (2026-12-28, the machine's filter off for 127.0.0.1): `timeouts`, `browser_live`, `fixes`,
  `security`, `channel` and `formats` green, so what was red there with `slow-server-cut` was the filter's doing.
  `formats` was run alone: with other suites beside it two timing checks of its PDF model fail.
- **The bench and the stress round before 0.5.5** are done, on 7d4467b: 71 of 71 and 8 of 8, no text worse than 0.5.4
  gives it (`work/now/release-0.5.5/report.md`). Their other findings are in the items of `ROADMAP.md`.
- **GitHub's macOS**: its two jobs were tried again on 2026-12-28 at 10:51 UTC and got no machine (`docs/ci.md`, Reading
  a run). macOS last ran our code on 2026-12-27 at 11:30 UTC, before the merge of `safe-reads`. What stands in for it
  meanwhile: nine suites under Linux with the temp folder behind a link, as macOS has it (`security`, `contract`,
  `mcp_smoke`, `channel`, `props`, `statuses`, `fixes`, `formats`, `environment`), on ea6ed38. All held but one check of
  `environment`, red for the stand-in's own paths: `--setup` names the place where a link really leads, and on a Mac
  that name holds the one the check looks for.
- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is `safe-reads` and `slow-server-cut`: both are done and merged. It goes out once its checks have passed:
  the developer has given their word (2026-12-27). What was planned for it before is 0.5.6 and stays on hold
  (`ROADMAP.md`, The versions).
- **The local `dev` is ahead of `origin/dev` and is not pushed until 0.5.5 is ready to go out**, documents included:
  since the merge of `safe-reads` its diff shows what is wrong in the version people have.
- **The code**: accepted. The last full passes were on 25f1be7, before `slow-server-cut`: 22 of 23 suites on Windows
  (Python 3.13; `browser_live` green when run alone), 20 of 21 under WSL (3.9; the red one mended since). With
  `slow-server-cut` one pass in CI's shape under WSL (3.13, every library's newest release) was green, 21 suites. macOS
  has not run: CI shows it.
- **The documents** are those of the common rules of 2026-12-26: the move to them is over. The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## What is next

1. **Accept both mends**: merge them into the local `dev`, then the bench once more on the new candidate, for they touch
   how a page is fetched. EIA's workbook is read again and its row in `docs/sites.md` changed.
2. **The release of 0.5.5**, by `docs/release.md` but for the order: the pin on the local `dev`, both full passes on the
   pinned tree (Windows, and Python 3.9 under WSL) with nothing else heavy on the machine, for another project's suites
   run on it now and then; then the push, CI and the release follow close upon one another, for from the push on the
   faults can be read. If CI is red then, or macOS gets no machine, it is settled with the developer at once what to do.
   With CI green the item `slow-server-cut` is closed.
3. **`kept-cookies`**, right after the release: the developer said yes to its rule on 2026-12-28.

## Owed to the developer

- In `CHANGELOG.md` the section of 0.5.5 opens with a line that this version mends faults of safety, so that people
  update: the developer's word of 2026-12-28, in place of a notice on GitHub.
- Before 0.5.5 is published, a list of what goes out, the two mends in it. It names what they have not been told yet:
  - over MCP a page's folder opens only in the cache; a copy of it elsewhere does not, which `docs/mcp.md` used to
    allow;
  - yt-dlp takes no settings from the folder the agent works in (those of the home folder stay), and an entry of `PATH`
    written with a bare `~` is left out for the programs a read starts;
  - the words that tell an agent when an address that may carry a secret can be sent out: "judge it yourself, do not
    ask - if the page is for everyone (news, a manual, a shop), not one shared with a person or a team".

## Waits for the developer

- **How 0.5.5 is checked on a Mac** (asked on 2026-12-28), for GitHub has too few machines and from the push on the faults
  can be read. (1) A temporary private repository under the developer's account: the Mac jobs are tried there until they
  get a machine, before anything is public; about 1.7 dollars a run of the 12 a month that a free plan includes; the
  developer deletes it afterwards, for the lead's login may not. No machine within a day: (2). (2) Publish once
  Windows and Linux are green, the Mac after it: faster, but a fault of the Mac alone would reach its users. (3) Push
  and wait for the Mac: not advised. The lead's advice: (1). Until the answer nothing is created.
