# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
maintainer. What is planned is in `ROADMAP.md`.

## Where things stand

- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments; it changes with the next version, its README too.
- **0.5.5** is on hold since 2026-12-10, at the maintainer's word. What is open with them stands in its items of
  `ROADMAP.md`.
- **The order the maintainer set on 2026-12-26**: the documents' move is finished whole, they look through all of it,
  and only then the project's own work goes on, with `safe-reads` first.
- **CI is red** since 2026-12-10 from the causes in `work/slow-server-cut/causes.md` alone; a red of any other check is
  new.

## In progress: the documents' move (`ROADMAP.md`, documents-move)

Everything is in place and pushed. The code has not changed since the full pass on b360eaf (23 suites green on Windows,
Python 3.13), comments and docstrings apart. The old texts are in git: `git show 2879afe:docs/<file>` before the last
cut, `git show 74c2bb9:<file>` before the move.

Settled with the maintainer on 2026-12-27, and written into the items: the agent decides by itself whether outside
services may get an address; SKILL.md and the MCP texts become one text, and what leaves them (`model-texts`); a page's
own folder inside the one that `--dir` names (`safe-reads`); the installed skill is linked into Claude Code and
LM Studio at the next release.

Waits for the maintainer, and then the move is over: whether `--json`, `--dir` and `--clear-cookies` leave SKILL.md. The
lead advises it: none of them is lost by that, for each is used by the server or named by the answer itself where it is
needed (`work/model-texts/one-text.md`).

After it: the item `documents-move` is closed, its private papers are cleaned away (`CLAUDE.local.md` says where they
are), and `safe-reads` is taken up.
