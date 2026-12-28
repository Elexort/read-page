# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **In progress: the checks before 0.5.5**, by one agent (Opus, `high`), since 2026-12-28: the acceptance bench and the
  stress round on the local candidate. Its brief, state and report: `work/now/release-0.5.5/`. Nothing else is at work.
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

1. **The checks' findings**: sort each one (mended before the pin, an item of `ROADMAP.md`, or turned down).
2. **The release of 0.5.5**, by `docs/release.md` but for the order: the pin on the local `dev`, both full passes on the
   pinned tree (Windows, and Python 3.9 under WSL) with nothing else heavy on the machine, for another project's suites
   run on it now and then; then the push, CI and the release follow close upon one another, for from the push on the
   faults can be read. If CI is red then, or macOS gets no machine, it is settled with the developer at once what to do.
   With CI green the item `slow-server-cut` is closed.
3. **`kept-cookies`**, right after the release: the developer said yes to its rule on 2026-12-28.

## Owed to the developer

- In `CHANGELOG.md` the section of 0.5.5 opens with a line that this version mends faults of safety, so that people
  update: the developer's word of 2026-12-28, in place of a notice on GitHub.
- Before 0.5.5 is published, a list of what goes out. It names what they have not been told yet:
  - over MCP a page's folder opens only in the cache; a copy of it elsewhere does not, which `docs/mcp.md` used to
    allow;
  - yt-dlp takes no settings from the folder the agent works in (those of the home folder stay), and an entry of `PATH`
    written with a bare `~` is left out for the programs a read starts;
  - the words that tell an agent when an address that may carry a secret can be sent out: "judge it yourself, do not
    ask - if the page is for everyone (news, a manual, a shop), not one shared with a person or a team".

## Waits for the developer

Nothing.
