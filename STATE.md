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

The project goes on: the developer's decision of 2026-12-29. No change is begun before its parameter, today's value and
its aim are named; what is plainly worse than elsewhere is proved by a measurement, agreed with the developer and mended.

- **`page-text`**, before all else: a trial outside the project finds which changes make the text of a page better before
  blind judges, and how large each is. Then its list goes to the developer. Beside it a comparison of agents' answers to
  52 questions about real pages is being read for where the skill did worse. Both are in the developer's `local/`; who
  does what is in the lead's private notes.
- **`caller-size`**: a worker (Opus) on the branch `caller-size`, task `work/caller-size/brief.md`. The lead owes it the
  size of a long page's first piece, which the comparison above measures.
- **`office-fidelity`**, portions A to C: a worker (Opus) on the branch `office-fidelity`, task
  `work/office-fidelity/brief.md`.

## What is next

1. The report of the trial: the changes that `page-text` needs go to the developer for approval.
2. Accepting the two branches: merge into `dev` one after the other, the suites after each.
3. `kept-cookies`, to whose rule the developer said yes on 2026-12-28 (its brief is ready:
   `work/kept-cookies/next-page/brief.md`).
4. The version all this goes out with is named with the developer.

## Waits for the developer

- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
