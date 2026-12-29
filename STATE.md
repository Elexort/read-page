# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **`dev` is not pushed until the next version goes out** (since 2026-12-30, the merge of `browser-step`; `docs/release.md`,
  A version that closes vulnerabilities): `origin/dev` stays at 8d88ae2. A Mac is had by `tools/ci_sealed/` (`docs/ci.md`).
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
- **`browser-step`**: accepted and merged into `dev` on 2026-12-30, not pushed (above). Every wall goes to the browser,
  under its usual name, before an outside copy; a site's next page goes to it too. Of 42 walled addresses 16 are read, 9
  before. The report: `work/kept-cookies/browser-step/report.md`; the folder goes when `says-what-lacks`, whose brief
  points to it, has reported. A page that needs the browser takes 0.16 s more, measured on a busy machine: to be measured
  again on a quiet one before the version.
- **One worker since 2026-12-29**, on Opus, in a worktree and on a branch of the same name: `says-what-lacks`
  (`work/now/says-what-lacks/brief.md`): what a text lacks is said, a vanished article is looked for in the archive at once,
  TED is read with its transcript. Its report is written; it has merged `dev` with `browser-step` in it and runs its suites
  on the whole. The lead has read its change and how the three places of `read()` were joined: right. Given to it besides
  on 2026-12-30: a public reader's text of under 300 words got past a wall reads `blocked`, for the wall's own HTML decides.
- **`discussions`**: accepted and merged into `dev` on 2026-12-29: X, Hacker News and Stack Exchange read whole, with who
  said what, when and to whom. What is left: `ROADMAP.md`, `more-discussions`. Its brief stays in `work/now/` until
  `says-what-lacks`, whose brief points to its frame, has reported.
- **`office-fidelity`**: its three portions are accepted and merged into `dev` on 2026-12-29 (the report:
  `work/office-fidelity/report.md`). Twenty files nobody had read, blind against the reader Firecrawl Local uses: ours 14,
  theirs 0, equal 6. With it, on 2026-12-30: raised figures as `10^6` and letters as `2^n`, a PDF's captioned table, no NUL,
  `--setup` without the three Office libraries. What is left: `ROADMAP.md`.

## What is next

1. On the developer's yes: `work/page-text/brief.md` from the trial's report and the two measurements, and a worker on a
   branch of its own; the built code is asked the bar's question anew, on pages nobody has read, and with it whether the
   extractors are still needed at all: without them a read takes a third of the time (1.3 s against 3.9) for the same F1.
2. The worker's report is accepted: the list of files, the key places, what it calls doubtful; a Mac by `tools/ci_sealed/`.
3. The version (below). Before it, by `docs/release.md`: both full passes, a Mac by `tools/ci_sealed/`, `--setup` from
   nothing, the bench, the stress round, the stand of `docs/callers.md` anew, the browser's step timed on a quiet machine
   (`docs/fetching.md`: 0.16 s more is the figure of a busy one), `ARCHITECTURE.md` cut towards 150 lines.

## Waits for the developer

- **The next version**, asked on 2026-12-30: 0.6.0 with all that is ready, without waiting for `page-text`, which then goes
  out by itself after it (0.7.0). The lead's advice: yes.
- **A walled page from the web archive** (`work/statuses-and-walls/defects-and-ideas.md`), to be asked with the count of
  2026-12-30 on 42 walled addresses: HTTP and the browser read 16, with the free readers 28, with the archive after them 33.
  Its cost: up to 20 s more where all else failed, and a copy that may be a year old. The lead's advice: yes, in the same
  read, with `--allow-external` alone and never for a paywalled page.
- The new way of making a page's text (`page-text`): the variants were shown to them side by side on 2026-12-29; the
  question: whether it is carried over into the skill.
- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
