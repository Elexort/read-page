# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **In progress: `slow-server-cut`**, since 2026-12-28, by one agent (Opus, `high`) that is in charge of the whole
  piece. Its worktree is `.claude/worktrees/slow-server-cut`, its branch `slow-server-cut`, cut from the local `dev`;
  the brief and its own `state.md` are in `work/slow-server-cut/` there. Nothing else is at work.
- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is `safe-reads`, which is done, and `slow-server-cut`, and goes out as soon as that is done too: the
  developer has given their word (2026-12-27). What was planned for it before is 0.5.6 and stays on hold (`ROADMAP.md`,
  The versions).
- **The local `dev` is ahead of `origin/dev` and is not pushed until 0.5.5 is ready to go out**, documents included:
  since the merge of `safe-reads` its diff shows what is wrong in the version people have.
- **The code**: `safe-reads` is merged and accepted. At 25f1be7 the full pass on Windows (Python 3.13) had 22 of 23
  suites green, `browser_live` green when run again alone; the one in WSL (3.9) 20 of 21, and `reading`, a fault of the
  test, is mended since and green on both. macOS has not run: CI shows it. Since then `scripts/` has changed in comments
  and in where the MCP server takes one figure from, with `contract`, `fixes`, `mcp_smoke` and `environment` green on
  Windows.
- **The documents** are those of the common rules of 2026-12-26: the move to them is over. The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## What is next

1. **Accept `slow-server-cut`**: the list of changed files, the floor in the loops that read a body, the table of the
   servers' shapes, the review's findings that were turned down, the pass that stands for CI. Then merge it into the
   local `dev`, remove its worktree and branch, close the item in `ROADMAP.md`.
2. **The release of 0.5.5**, by `docs/release.md` but for the order: the bench, the stress round and the passes run on
   the local candidate; then the push, CI and the release follow close upon one another, for from the push on the faults
   can be read. If CI is red then, or macOS gets no machine, it is settled with the developer at once what to do. The
   passes are on the pinned tree, on Windows and under Python 3.9, with nothing else heavy on the machine: another
   project's suites run on it now and then.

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

The mend of what kept cookies lose (`ROADMAP.md`, kept-cookies), asked on 2026-12-28. No work waits for the answer. That
cookies are kept is as good as settled: the developer remembered sites that need them, and a new trial found them
(EUR-Lex, PMC; `docs/fetching.md`, HTTP). The question as it was put:

> The cookies stay. The one loss is mended by a rule for every site: its next page is read the way the last one was got.
> Booking's next hotels are then opened by the browser, whole, in about 11 s; EUR-Lex and all PDFs stay quick. To be
> done after 0.5.5. Do we do it so?
