# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
maintainer. What is planned is in `ROADMAP.md`.

## Where things stand

- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is `safe-reads` and `slow-server-cut`, and goes out as soon as they are done: the maintainer's word of
  2026-12-27. What was planned for it before is 0.5.6 and stays on hold (`ROADMAP.md`, The versions).
- **The documents** are moved to the set of the common rules of 2026-12-26, and the maintainer has agreed to them, but
  the move is not over: corrections are to come (`ROADMAP.md`, documents-move). The old texts are in git:
  `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **The local `dev` is ahead of `origin/dev` and is not pushed until 0.5.5 is ready to go out**: since the merge of
  `safe-reads` its diff shows what is wrong in the version people have. So the bench, the stress round and the passes
  run on the local candidate first; the push, CI and the release follow close upon one another.
- **The code**: `safe-reads` is merged and accepted. At 25f1be7, whose `scripts/` is today's, the full pass on Windows
  (Python 3.13) had 22 of 23 suites green, `browser_live` green when run again alone; the one in WSL (3.9) 20 of 21, and
  `reading`, a fault of the test, is mended since and green on both. macOS has not run: CI shows it.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## What is next

1. The corrections of the documents' move, when they come (`ROADMAP.md`, documents-move).
2. `slow-server-cut`, by one worker, on the local `dev`; at its end both full passes.
3. The release of 0.5.5 (`docs/release.md`). Promised to the maintainer: before publishing, a list of what goes out.

Waits for the maintainer: the cookies between reads (`ROADMAP.md`, safe-reads). Neither the corrections nor
`slow-server-cut` depend on the answer.
