# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.5.5 is out** (2026-12-28): `main` is 45d3725, the tag `v0.5.5` on it.
- **0.6.0 goes out once its checks are green**: the developer's word of 2026-12-31. It is not pinned: that day's first pin was
  withdrawn for the last mends, below. All the rest of it is on `dev`.
- **`dev` is not pushed until then** (`docs/release.md`, A version that closes vulnerabilities): `origin/dev` stays at 8d88ae2,
  where CI is red by two faults of the checks themselves, mended on `dev`.
- From the pin to the release nothing is committed on top of it: what changes meanwhile goes into `local/state.md`.

## In progress

- **The last mends of 0.6.0**: a worker (Opus, high), worktree and branch `last-mends`, begun at 3c01f4f; brief and state in its
  `work/now/last-mends/`. All five are written. Left: old code against new on the saved pages, the suites, its review, its
  report; then the lead looks at it and merges it. One of the five is the developer's decision of 2026-12-31: under
  `--force-external` an address that may carry a secret goes to the archive at a wall too. An address of the user's own
  network goes nowhere with any flag: the lead left that so and told them.
- **`page-text`, 0.7.0**: a worker (Opus, xhigh), worktree and branch `page-text`; brief, plan, state in its `work/page-text/`.
  The new way is wired in up to the borders and the statuses, its suites are not run yet. It stands still until Windows' full
  pass is over; then suites, measures, review, the merge of `dev`, a report, and it stops for the lead: what is left out of a
  page and why, blind judges on practice pages, whether the extractors go. Until 0.6.0 is out it keeps to the four slow cores.

## What is left of 0.6.0, in order

1. `last-mends` into `dev`; the pin; the leak scan.
2. On the pin: both full passes and `--setup` from nothing, on Windows and on Linux; the Macs (`tools/ci_sealed/`); the
   bench; of the stress round only the two pages that showed the faults, read by hand. On the withdrawn pin the bench
   (71 of 71), the stress round (9 of 9) and Linux under Python 3.9 are green; the other three runs go on.
3. The push, CI, `publish.py`, the tag, the harnesses of the machine, `seal.sh clean`. No security advisory: a line of the
   changelog alone, the developer's word. Then the worktrees and branches `walled-pages` and `last-mends` go.
4. A table of the pages where read-page is ahead of every single tool, and of those where one is ahead of it (the developer's
   wish of 2026-12-31): a worker on Sonnet, `work/site-registry/ahead-and-behind/brief.md`.

## Owed to the developer

- Once 0.6.0 is out: the line of `docs/callers.md` to paste into the programs that need a hand: Antigravity's app, LM Studio,
  Claude's desktop chat.
- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

Nothing.
