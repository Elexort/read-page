# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
maintainer. What is planned is in `ROADMAP.md`.

## Where things stand

- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is on hold since 2026-12-10, at the maintainer's word. What is open with them stands in its items of
  `ROADMAP.md`.
- **The documents** are moved to the set of the common rules of 2026-12-26, and the maintainer has agreed to them. The
  old texts are in git: `git show 2879afe:docs/<file>` before the last cut, `git show 74c2bb9:<file>` before the move.
- **The code** has not changed since the full pass on b360eaf (23 suites green on Windows, Python 3.13), comments and
  docstrings apart.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new. On 2026-12-27 GitHub had no machine for the `macos-15` jobs in three tries.

## In progress: `safe-reads`

- One worker (Opus) has the whole item, from 2026-12-27: the branch `safe-reads`, a worktree under
  `.claude/worktrees/safe-reads`. The branch is not pushed before the version that carries it is released, for its diff
  shows what is wrong in the version people have. The brief, the worker's state and its report are private
  (`CLAUDE.local.md`, the map of `local/`).
- After its report the lead accepts it: the list of changed files, the key places, the review's findings, a full pass on
  Windows and one in WSL. Then it is merged into `dev`, still without a push, and the mended faults leave the private
  list.
- `slow-server-cut` comes next: it changes the same file, so it waits for the merge.

Waits for the maintainer: whether these mends go out as a version of their own as soon as they and `slow-server-cut` are
ready. The lead advises it: 0.5.5 is then these two items, and the wording items planned for it become 0.5.6. People get
the mends weeks sooner; the price is one more round of a release.
