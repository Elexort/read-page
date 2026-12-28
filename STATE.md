# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **0.5.5 is pinned on the local `dev`, a861e2e, and both full passes on that tree are green** (2026-12-28): 23 suites on
  Windows (Python 3.13; three groups at once, `formats` alone), 21 under WSL (3.9). Skipped: what the other system has,
  and the paid readers' live reads; asked with a made-up key, those three services answer the new code as they do 0.5.4.
- **`--setup` from nothing with the pinned code** ended well on both systems (2026-12-28): 1 min 43 s under WSL, 2 min
  9 s on Windows, `10/10 check` in each. On it `environment`, `mcp_smoke` and `contract` are green on both,
  `browser_live` on Windows; under WSL a page drawn by scripts was read by hand.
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

1. **The release of 0.5.5** by the developer's answer (below), by `docs/release.md` from its point 5 on: the leak scan
   (clean on 2026-12-28 up to the pin), the push, CI, the release and the tag follow close upon one another, for from the
   push on the faults can be read. If CI is red then, it is settled with the developer at once what to do. `publish.py`
   names main's commit after the last commit of `dev`: that one is to say "0.5.5: closes vulnerabilities, please
   update". The pin bears the date 2026-12-28 in `SKILL.md` and `CHANGELOG.md`: if it goes out on another day, that
   commit corrects both. With CI green the item `slow-server-cut` is closed.
2. **After it**: `safe-reads` and `slow-server-cut` leave `ROADMAP.md` with their folders, `work/now/release-0.5.5/` and
   the private folders that go with the release too; a line in `docs/release.md` on the order that a version about
   safety takes; then **`kept-cookies`**: the developer said yes to its rule on 2026-12-28.

## Waits for the developer

- **The list of what goes out in 0.5.5** was shown to them on 2026-12-28, with what they had not been told before: over
  MCP a copy of a page's folder does not open; yt-dlp takes no settings from the agent's folder; an entry of `PATH`
  with a bare `~` is left out; the words that tell an agent when an address that may carry a secret can be sent out.
  An objection changes the pin.
- **How 0.5.5 is checked on a Mac** (asked on 2026-12-28), for GitHub has too few machines and from the push on the
  faults can be read. (1) A temporary private repository under the developer's account: the Mac jobs are tried there
  until they get a machine, before anything is public; about 1.7 dollars a run of the 12 a month that a free plan
  includes; the developer deletes it afterwards, for the lead's login may not. No machine within a day: (2). How: the
  pin's tree with `macos.yml` alone in `.github/workflows/`, for the other workflows start on a push too and would spend
  that money; pushed over SSH as `dev`, then `gh run rerun <id> --failed` until a machine comes. (2) Push
  now, CI on Windows and Linux (some 40 minutes), publish, the Mac after it: faster, but a fault of the Mac alone would
  reach its users. The lead's advice: (1). Until the answer nothing is created or pushed.
