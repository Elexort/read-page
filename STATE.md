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
  `ROADMAP.md` and waits for the developer.
- **`browser-step`**, started on 2026-12-29 while the developer thinks: `kept-cookies`, to whose rule they said yes on
  2026-12-28, and the faults of the browser's step with it. The brief: `work/kept-cookies/browser-step/brief.md`; the
  worktree and the branch `browser-step`; a worker on Opus. Its part C (the browser's usual name, the browser before outside
  copies at a wall) waits for the developer's word: on a yes the worker is told by a message.
- **`office-fidelity`**: its three portions are accepted and merged into `dev` on 2026-12-29 (the report:
  `work/office-fidelity/report.md`). Twenty files nobody had read, blind against the reader Firecrawl Local uses: ours 14,
  theirs 0, equal 6. What is left of it is in `ROADMAP.md` and waits for the developer.

## What is next

1. On the developer's yes: `work/page-text/brief.md` from the trial's report and the two measurements, and a worker on a
   branch of its own; the built code is asked the bar's question anew, on pages nobody has read, and with it whether the
   extractors are still needed at all: without them a read takes a third of the time (1.3 s against 3.9) for the same F1.
2. `browser-step` is accepted: its list of files, the key places, what it calls doubtful; macOS by CI after the merge.
3. The version all this goes out with is named with the developer. Before it: the two promises of `README.md` that were
   found not to hold are mended (which: the lead's private notes), and the stand of `docs/callers.md` is run anew.

## Waits for the developer

- Asked on 2026-12-29: whether the new way of making a page's text is built here by the plan told to them, one way for
  everyone; and with it four mends that the 52 questions showed (the browser under Chrome's usual
  name and before outside copies; discussions of X, Hacker News and Stack Exchange whole, with names; what is missing
  from a text said plainly; a PDF's table that came one cell a line).
- Asked with it: raised figures in documents (10⁶ reads as "106") mended before the next version; the three libraries for
  Office files, which nothing uses now, taken out of `--setup`.
- From `caller-size`, asked with the next message: how the rule "It is not fitted to one program or one machine" reads now
  (the wording proposed: `work/caller-size/report.md`, What the developer has to decide, 1); and whether a program that
  cannot be recognised gets a way of its own, measured once by a probe or named by the agent (advice: neither).
- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
