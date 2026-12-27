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

Settled with the maintainer on 2026-12-27: the agent decides by itself whether outside services may get an address
(`README.md` says so; the texts and the advice follow with `model-texts`); SKILL.md and the MCP texts become one text;
the installed skill is linked into Claude Code and LM Studio at the next release.

Waits for the maintainer, and then the move is over:
1. **What leaves SKILL.md and the MCP texts**: the list with the reason and the risk of each is in
   `work/model-texts/one-text.md`. Agreed?
2. **One rule for `--dir`** (`safe-reads`): the lead advises a folder of the skill's own, one a page, inside the folder
   given; nothing else in it is then touched. The files lie one level deeper than today. Agreed?

After it: the item `documents-move` is closed, its private papers are cleaned away (`CLAUDE.local.md` says where they
are), and `safe-reads` is taken up.
