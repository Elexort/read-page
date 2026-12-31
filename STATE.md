# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.0 is out** (2026-12-31): `main` is c3f1274, the tag `v0.6.0` on it, made from the pin 5208a9d of `dev`. No GitHub Release
  and no advisory: the developer's word.
- `dev` goes on from the pin, and is pushed as before: nothing that is on it has to be kept back.

## In progress

- **`page-text`, 0.7.0**: a worker (Opus, xhigh), worktree and branch `page-text`; brief, plan, state, report, review in its
  `work/page-text/`. Steps 1 to 4 of the plan (tree, renderer, borders, statuses) are built, reviewed and accepted (88ce3ee). It now mends
  rows 1 to 4, 9 and 11 of the report's "Found and not mended" (5 if it stays small), then builds steps 5 to 9: title, author and date;
  comments and threads with names; hidden text and tables; small rules; pages of cards. Then one closing round of reviews and
  checks, and a frozen commit. The final before blind judges is the lead's, once, on that commit. The other rows of that list go into
  this plan's items. Decided by the lead, to be told to the developer: `--alternate` now means the whole page with nothing left out.
- **Text that a scan's reading loses without a word** (`ocr-reading`, first part): a worker (Opus, high), worktree and branch
  `scan-loss`, by `work/ocr-reading/lost-text/brief.md`. A measurement and a trial: it stops with figures, and goes into `dev` only
  when the developer has seen them and agreed.
- **A page that its scripts draw, and a read that says `ok` without it** (`dropped-content`, its last point): a worker (Opus, high), worktree and
  branch `drawn-by-scripts`, by `work/dropped-content/drawn-by-scripts/brief.md`. A measurement and a trial, as the scans'.
- **`browser-guard`, its second part** (a machine that refuses the browser its sandbox): the developer said yes on 2026-12-31. A worker
  (Opus, xhigh), worktree and branch `browser-start`, which is not pushed before its version is out; the brief is private. It goes
  out as 0.6.1, or with 0.7.0, whichever is ready first.

## Owed to the developer

- The words that an agent or a user will read of that part, before its version goes out.
- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

Nothing yet. After the judges they are to be asked whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0
(the lead's advice: yes).
