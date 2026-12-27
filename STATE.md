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
- **The code** on `dev` has not changed since the full pass on b360eaf (23 suites green on Windows, Python 3.13), comments and
  docstrings apart.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the macOS jobs, tried again and again.

## In progress: `safe-reads`

- One worker (Opus) has the whole item, from 2026-12-27: the branch `safe-reads`, a worktree under
  `.claude/worktrees/safe-reads`. It is not to be hurried (the maintainer's word). The brief, the worker's state and its
  report are private (`CLAUDE.local.md`, the map of `local/`).
- After its report the lead accepts it: the list of changed files, the key places, the review's findings, a full pass on
  Windows and one in WSL. Then it is merged into `dev`, and the mended faults leave the private list.
- **From that merge on `dev` is not pushed until 0.5.5 is ready to go out**, for the diff shows what is wrong in the
  version people have. So the bench, the stress round and the passes run on the local candidate first; the push, CI and
  the release follow close upon one another.
- Then come the corrections of the documents' move, and `slow-server-cut`, which changes the same file as `safe-reads`.

Nothing waits for the maintainer.
