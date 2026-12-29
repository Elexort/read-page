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

- **`page-text`**, before all else: the trial outside the project is over and met the bar of `ROADMAP.md` before two judges
  (60 new pages: ours chosen 33 times, Firecrawl's 4, equal 23; 0.5.5 on the same pages 14, 26, 20; WCXB's held-out pages
  F1 87.1, 0.5.5 86.5, Firecrawl 85.2). On threads, hidden text and complex tables, which it hardly touched, it was measured
  afterwards: ours chosen 41 times, Firecrawl's 12, equal 8; 0.5.5 on the same pages 18, 41, 2. One way can serve everyone:
  without `--setup` a page comes today as a tag stripper's text (F1 69.1 on WCXB's practice pages; 0.5.5 with everything
  80.7), by the new way over a tree of our own 83.4 (with everything 83.5). The plan of building it here waits for the
  developer. Reports, briefs and figures: the developer's `local/`.
- **`caller-size`**: accepted and merged into `dev` on 2026-12-29 (the report: `work/caller-size/report.md`): an answer is
  as large as the calling program passes on. Read to the end in 16 programs, no answer came cut. What is left of it is in
  `ROADMAP.md`.
- **Three workers since 2026-12-29**, each on Opus, in a worktree and on a branch of the same name; all of them touch
  `readpage.py`, so they are merged one by one:
  - `browser-step` (`work/kept-cookies/browser-step/brief.md`): `kept-cookies`, the faults of the browser's step, the
    browser's usual name and its turn before outside copies at a wall;
  - `says-what-lacks` (`work/now/says-what-lacks/brief.md`): what a text lacks is said, a vanished article is looked for in
    the archive at once, TED is read as a video;
  - `numbers-and-tables` (`work/office-fidelity/numbers-and-tables/brief.md`): raised figures as `10^6`, a PDF's table that
    comes one cell a line, the three Office libraries out of `--setup`.
- **`discussions`**: accepted and merged into `dev` on 2026-12-29: X, Hacker News and Stack Exchange read whole, with who
  said what, when and to whom. What is left: `ROADMAP.md`, `more-discussions`. Its brief stays in `work/now/` until the two
  workers whose briefs point to its frame have reported.
- **`office-fidelity`**: its three portions are accepted and merged into `dev` on 2026-12-29 (the report:
  `work/office-fidelity/report.md`). Twenty files nobody had read, blind against the reader Firecrawl Local uses: ours 14,
  theirs 0, equal 6. What is left of it is with the worker `numbers-and-tables`.

## What is next

1. On the developer's yes: `work/page-text/brief.md` from the trial's report and the two measurements, and a worker on a
   branch of its own; the built code is asked the bar's question anew, on pages nobody has read, and with it whether the
   extractors are still needed at all: without them a read takes a third of the time (1.3 s against 3.9) for the same F1.
2. The three workers' reports are accepted: the list of files, the key places, what they call doubtful; macOS by CI after
   each merge.
3. The version all this goes out with is named with the developer. Before it: the two promises of `README.md` that were
   found not to hold are mended (which: the lead's private notes), and the stand of `docs/callers.md` is run anew.

## Waits for the developer

- The new way of making a page's text (`page-text`): the variants were shown to them side by side on 2026-12-29; the
  question: whether it is carried over into the skill.
- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
