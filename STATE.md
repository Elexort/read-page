# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **0.5.5 is pinned on the local `dev`, a861e2e, and both full passes on that tree are green** (2026-12-28): 23 suites on
  Windows (Python 3.13; three groups at once, `formats` alone), 21 under WSL (3.9). Skipped: what the other system has,
  and the paid readers' live reads; asked with a made-up key, those three services answer the new code as they do 0.5.4.
- **In progress**: `--setup` from nothing with the pinned code, on Windows and under WSL, each into a folder of its own,
  then `environment`, `mcp_smoke`, `contract` and `browser_live` on it (`setup-win`, `setup-wsl` in
  `local/release-0.5.5/`): nobody had run it since `safe-reads` changed how programs are looked for.
- **The bench on the last candidate**, 08a92cb (the pin's `scripts/` but for the version): 71 of 71, one case on its
  second try, for the site walled this machine and Jina failed that once. Two handshakes broke and were asked again
  with the check on; no read went past a certificate. A cached read takes 0.6 s, as in 0.5.4.
- **The two mends made just before the pin** are merged: a row of an office file's table is one line, and what a page
  gets whose certificate is not accepted (`docs/fetching.md`).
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
- **0.5.5** is `safe-reads`, `slow-server-cut` and the two mends: all are done and merged. It goes out once its checks
  have passed: the developer has given their word (2026-12-27; they were told of the two mends on 2026-12-28). What was
  planned for it before is 0.5.6 and stays on hold (`ROADMAP.md`, The versions).
- **The local `dev` is ahead of `origin/dev` and is not pushed until 0.5.5 is ready to go out**, documents included:
  since the merge of `safe-reads` its diff shows what is wrong in the version people have.
- **The documents** are those of the common rules of 2026-12-26: the move to them is over. The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## What is next

1. **The setups' result**, then the check on a Mac as the developer decides (Waits for the developer).
2. **The list of what goes out** to the developer (Owed to the developer), and their word that it goes.
3. **The release of 0.5.5**, by `docs/release.md` from its point 5 on: the leak scan, the push, CI, the release and the tag
   follow close upon one another, for from the push on the faults can be read. If CI is red then, it is settled with the
   developer at once what to do. With CI green the item `slow-server-cut` is closed.
4. **After it**: `safe-reads` and `slow-server-cut` leave `ROADMAP.md` with their folders, `work/now/release-0.5.5/` and the
   private folders that go with the release too; a line in `docs/release.md` on the order that a version about safety
   takes; then **`kept-cookies`**: the developer said yes to its rule on 2026-12-28.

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
