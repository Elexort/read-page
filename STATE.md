# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. What is planned is in `ROADMAP.md`. What may not be said in public is in the lead's notes in the
developer's git-ignored `local/` (`CLAUDE.local.md` has its map): read them together with this file.

## Where things stand

- **`dev` is not pushed until the next version goes out** (since 2026-12-30, the merge of `browser-step`; `docs/release.md`,
  A version that closes vulnerabilities): `origin/dev` stays at 8d88ae2. A Mac is had by `tools/ci_sealed/` (`docs/ci.md`).
- **0.5.5 is out** (2026-12-28, 19:29 UTC): `main` is 45d3725, the tag `v0.5.5` on it; the developer's installed copy is
  updated and linked into Claude Code and LM Studio. A new session of Claude Code lists the skill; LM Studio was not tried.
- GitHub is short of Macs: a macOS job "cancelled" with no steps was given no machine (`docs/ci.md`). Both kinds of Mac
  were green on 0.5.5 before it went out.
- **The documents** are those of the common rules of 2026-12-26. The old texts are in git: `git show 2879afe:docs/<file>`
  before the last cut, `git show 74c2bb9:<file>` before the move.

## What is in work

The project goes on: the developer's decision of 2026-12-29. No change is begun before its parameter, today's value and
its aim are named; what is plainly worse than elsewhere is proved by a measurement, agreed with the developer and mended.

- **0.6.0 goes out next**, on the developer's word of 2026-12-31. Its last piece is with a worker (Opus, high; worktree and
  branch `walled-pages`; brief and state in `work/statuses-and-walls/walled-pages/`): a walled page from the web archive in
  the same read, which says outright that the original did not open and why, and of what date the copy is; one rule for
  every site, the slash tried where a page did not open; a discussion of which the text holds a part says so. All else of
  the version is on `dev`: `CHANGELOG.md`, Unreleased.
- **`page-text` is approved** as 0.7.0. The trial outside the project met the bar of `ROADMAP.md` before two judges (60 new
  pages: ours chosen 33 times, Firecrawl's 4, equal 23; 0.5.5 on the same pages 14, 26, 20; WCXB's held-out pages F1 87.1,
  0.5.5 86.5, Firecrawl 85.2). On threads, hidden text and complex tables, which it hardly touched, it was measured
  afterwards: ours chosen 41 times, Firecrawl's 12, equal 8; 0.5.5 on the same pages 18, 41, 2. One way can serve everyone:
  without `--setup` a page comes today as a tag stripper's text (F1 69.1 on WCXB's practice pages; 0.5.5 with everything
  80.7), by the new way over a tree of our own 83.4 (with everything 83.5). The pages where the other tool's text was chosen
  (36, ten mended since) are taken apart: it has no better algorithm, it mostly cuts less; seven small rules are taken from
  it, two pages were drawn by scripts alone (`dropped-content`). **The developer's word of 2026-12-31 on that study**: a piece
  cut out of the article itself is a serious fault, the borders are to be thought over; where a choice cannot be avoided,
  the extra stays, a slightly smaller fault. **With a worker** (Opus, xhigh; worktree and branch `page-text`, brief, plan and
  state in `work/page-text/`): its plan is accepted with that weight; it builds up to the borders and statuses (step 4), then
  stops for the lead's look. Until 0.6.0 is out it keeps to the four slow cores. Reports and figures: the developer's `local/`.
- **Mended by the lead beside them on 2026-12-30** (482eecf; reviewed twice, ten suites on the final code, none failed): the
  signs of a wall. How a status is decided: `docs/statuses.md`.
- **CI on 8d88ae2, the last pushed commit, is red by two faults of the checks**, mended on `dev` and not pushed: a check of
  `formats` asked a private part of the PDF library, which PyMuPDF 2.3 does not have there (the offline jobs take the newest
  one), and `office_fixtures` ran under the setup's Python, which has no library that writes office files any more. All
  else was green there, on the three Macs that got a machine too.

- **Checks begun early**, on 24ed6c2, all of 0.6.0 but `walled-pages`: Linux under Python 3.9 (green, 25 suites); GitHub's
  Macs on the encrypted tree (branch `ci-mac`; `seal.sh clean` once the version is out): green, macOS 15 with both parts,
  an Intel one with `--setup` from nothing and every suite in it, macOS 26 without the setup's part; the stand of
  `docs/callers.md`: 14 programs measured, none disagrees with the table, the two of VS Code are to be measured again when
  WSL is restarted (another project's session had it out of memory, and since then every system in it was ended after 105 s).
  The stress round's tasks: `tools/agents/tasks/0.6.0.md`. What the last piece changes is run again, and every suite on the pin.

## What is next

1. **`walled-pages` accepted and merged**, then the version by `docs/release.md`: both full passes, a Mac by
   `tools/ci_sealed/`, `--setup` from nothing, the bench, the stress round, the stand of `docs/callers.md` anew. The
   browser's step is timed on a quiet machine: a page that needs the browser takes 0.09 s more than before `browser-step`
   (40 pages twice, 1.92 and 2.02 s).
2. **`page-text`**: at its stop after step 4 the lead looks at the borders: what is left out and why, blind judges on
   practice pages. The built code is asked the bar's question anew, on pages nobody has read, and with it whether the
   extractors are still needed at all: without them a read takes a third of the time (1.3 s against 3.9) for the same F1.
3. **`docs/sites.md` gets a table of the pages where read-page is clearly better than every single tool, and of those where
   one is ahead of it** (the developer's wish of 2026-12-31), from the comparison of 2026-12-28 and the study of the other
   tool's better pages, our side read anew once `walled-pages` is merged.

## Waits for the developer

- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
