# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **0.5.5 is out** (2026-12-28, 19:29 UTC): `main` is 45d3725, the tag `v0.5.5` on it; the developer's installed copy is
  updated and linked into Claude Code and LM Studio. A new session of Claude Code lists the skill; LM Studio was not tried.
- **CI** on 0.5.5's code was green on Windows and Linux but for one check of `channel` in GBK; on a slow Mac with Intel's
  processor `formats` missed a bound of its own. Both are mended on `dev` after the release: 6eea868 is green on the three
  systems, but for three macOS jobs of `install` that were given no machine.
- GitHub is short of Macs: a macOS job "cancelled" with no steps was given no machine (`docs/ci.md`). Both kinds of Mac
  were green on 0.5.5 before it went out.
- **The documents** are those of the common rules of 2026-12-26. The old texts are in git: `git show 2879afe:docs/<file>`
  before the last cut, `git show 74c2bb9:<file>` before the move.

## What is in work

- **Where the project goes** is being decided by the developer since 2026-12-28. The research for it is finished: the trial
  comparison with other tools that read pages is in `work/site-registry/measure/` (its first table was mended on
  2026-12-29), the rest in the developer's `local/`. Before they decide, the developer asked on 2026-12-29 for one more
  comparison: the skill beside a set of separate skills, one for each kind of source. It runs in `local/`; who does what
  and what is asked is in the lead's private notes.

## What is next

1. The developer's decision. Nothing new is started before it.
2. If the project goes on as it is: `kept-cookies`, to whose rule the developer said yes on 2026-12-28 (its brief is ready:
   `work/kept-cookies/next-page/brief.md`), then the version it goes out with is named with the developer. What was planned
   for 0.5.5 before is 0.5.6 and stays on hold until they take it up (`ROADMAP.md`, The versions).

## Waits for the developer

- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
