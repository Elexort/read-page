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

- **`page-text`**, before all else: the trial outside the project is over and met the bar of `ROADMAP.md` before two judges
  (60 new pages: ours chosen 33 times, Firecrawl's 4, equal 23; 0.5.5 on the same pages 14, 26, 20; WCXB's held-out pages
  F1 87.1, 0.5.5 86.5, Firecrawl 85.2). On threads, hidden text and complex tables, which it hardly touched, it was measured
  afterwards: ours chosen 41 times, Firecrawl's 12, equal 8; 0.5.5 on the same pages 18, 41, 2. One way can serve everyone:
  without `--setup` a page comes today as a tag stripper's text (F1 69.1 on WCXB's practice pages; 0.5.5 with everything
  80.7), by the new way over a tree of our own 83.4 (with everything 83.5). The plan of building it here waits for the
  developer. Reports, briefs and figures: the developer's `local/`.
- **No worker is at work.** The pieces that the developer approved on 2026-12-29 are all accepted and merged: the size of an
  answer by the calling program, the Office reader and the raised figures (pushed); the browser's step and what a text
  lacks (`browser-step`, `says-what-lacks`, not pushed). `CHANGELOG.md`, Unreleased, tells what each gave; what is left
  of them: `ROADMAP.md`, `caller-size`, `office-fidelity`, `more-discussions`, `statuses-and-walls`, `small-faults`.
- **Mended by the lead beside them on 2026-12-30** (482eecf; reviewed twice, ten suites on the final code, none failed): the
  signs of a wall. How a status is decided: `docs/statuses.md`.
- **CI on 8d88ae2, the last pushed commit, is red by two faults of the checks**, mended on `dev` and not pushed: a check of
  `formats` asked a private part of the PDF library, which PyMuPDF 2.3 does not have there (the offline jobs take the newest
  one), and `office_fixtures` ran under the setup's Python, which has no library that writes office files any more. All
  else was green there, on the three Macs that got a machine too.

## What is next

1. On the developer's yes: `work/page-text/brief.md` from the trial's report and the two measurements, and a worker on a
   branch of its own; the built code is asked the bar's question anew, on pages nobody has read, and with it whether the
   extractors are still needed at all: without them a read takes a third of the time (1.3 s against 3.9) for the same F1.
2. The version (below). Before it, by `docs/release.md`: both full passes, a Mac by `tools/ci_sealed/`, `--setup` from
   nothing, the bench, the stress round, the stand of `docs/callers.md` anew. The browser's step is timed on a quiet
   machine: a page that needs the browser takes 0.09 s more than before `browser-step` (40 pages twice, 1.92 and 2.02 s).

## Waits for the developer

One question of four points, asked on 2026-12-30, about 06:40 local, word for word: «Делаем все четыре?» The lead's advice to
each: yes. The first two were asked before as «Выпускаем 0.6 сейчас вместе с архивом для закрытых страниц, а новый способ
собирать текст страницы переносим следом, в 0.7?»
1. **The next version is 0.6.0, now**, with all that is ready: the mend of the browser's start reaches users only with a
   version. **`page-text`** follows as 0.7.0: its variants were shown to them side by side on 2026-12-29.
2. **A walled page from the web archive**, in 0.6.0 (`work/statuses-and-walls/defects-and-ideas.md`): of 42 walled
   addresses HTTP and the browser read 16, with the free readers 28, with the archive after them 33. In the same read, with
   `--allow-external` alone, when all else failed, never for a paywalled page; up to 20 s more, and a copy may be years old.
3. **A Reddit thread whole**, with names and who answers whom, in 0.6.0 (`ROADMAP.md`, `more-discussions`): today 25
   comments of hundreds and no word of the rest, by the page's own requests 238 of 268 and 397 of 728 for 2.4 s more. If
   they say no, 0.6.0 still has to say how many of the thread's comments the text holds: a silent loss will not do.
4. **PyPI's address without its last slash**, in 0.6.0: the slash is added for this one site (the same file, Defects).

- Told to them on 2026-12-28: the known weak places that 0.5.5 does not mend (the developer's private notes),
  of which `browser-guard` needs their choice when it is taken up.
