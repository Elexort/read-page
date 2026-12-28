# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **0.5.5 is going out**, by the developer's word of 2026-12-28 ("Да, выпускай"). The steps, each with the way to see
  whether it is done:
  1. `dev` is pushed: `git log -1 origin/dev` is the commit "0.5.5: closes vulnerabilities, please update".
  2. CI on that commit: `tests.yml` and `install.yml` green on Windows and Linux. A macOS job that was given no machine
     is not waited for, both kinds of Mac were green before the push. A red one: stop, and write to the developer.
  3. `python tools/publish.py --push --install ~/.agents/skills/read-page`: `git log -1 origin/main`. Until it has run
     nothing is committed on `dev`: it names main's commit after dev's last, and a push would cancel CI's run.
  4. The annotated tag `v0.5.5`, "read-page 0.5.5", on main's commit, pushed.
  5. The installed skill linked into Claude Code and LM Studio (`docs/release.md`, The order that has worked, 7).
  6. What goes with the release: What is next, 1.
- **What it was checked by** (2026-12-28), on the pin a861e2e, since which only tests and documents have changed: both
  full passes (23 suites on Windows with Python 3.13, 21 under WSL with 3.9); `--setup` from nothing and the suites in
  it on Windows, under WSL, on three Macs with Apple's processor and one with Intel's; the bench, 71 of 71, and the
  stress round, 8 of 8, on the candidates before it (`work/now/release-0.5.5/report.md`). The one check red on the
  Macs, two spellings of one path in `environment`, was the test's own fault, mended in f37dc36.
- **How a Mac was had before the version was public**: the branch `ci-mac` holds a tree encrypted, its workflow runs what
  `macos.yml` and the `setup` job of `install.yml` run on a Mac, and the log says a suite's name and counts alone. It
  is made by `work/now/release-0.5.5/mac/` (`seal.sh`, its head tells how; `watch.py` tells what came of the tries).
  A try for the mended `environment` alone repeats itself once an hour, till a Mac is given: not waited for.
- **The documents** are those of the common rules of 2026-12-26: the move to them is over. The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **CI was red** from 2026-12-10 on, from the causes in `work/slow-server-cut/causes.md` alone; they are mended in 0.5.5,
  so a red is new. GitHub is short of Macs (`docs/ci.md`).

## What is next

1. **After the release**: `safe-reads` leaves `ROADMAP.md`, and `slow-server-cut` with its folder once CI is green;
   `work/now/release-0.5.5/` and the private folders that go with the release are deleted, with their lines on the map;
   off GitHub go the branch `ci-mac`, the secret `NEXT_KEY`, the environment `mac-pause` and the workflow's runs.
   `docs/release.md` gets the order that a version about safety takes, the check on a Mac before the push with it.
2. **`kept-cookies`**: the developer said yes to its rule on 2026-12-28.
3. What was planned for 0.5.5 before is 0.5.6 and stays on hold (`ROADMAP.md`, The versions).

## Waits for the developer

- Nothing. Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.

## Decided by the developer on 2026-12-28

- **MCP opens a page's own files in the server's cache alone, as in 0.5.5**; no folders that the user allows, no copies:
  an agent that is to read other files is given a terminal (`docs/mcp.md`).
