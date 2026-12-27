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

Waits for the maintainer, and then the move is over. Discussed on 2026-12-27, the lead's proposals:
1. `--json` stays the MCP server's own; no text for a model names it.
2. `--dir` leaves the skill whole: an agent with a shell copies the page's folder, and MCP does without it already. What
   the server and `next:` use it for is found by the page's address. Whoever has it in a script of their own gets the
   files in the usual folder and an `ignored:` line. The rule settled above for `--dir` is then not needed.
3. A read that meets a wall with cookies of an earlier read asks again without them by itself; `--clear-cookies` and its
   advice go. Before the faults of the cookie store are mended (`safe-reads`), measure whether keeping cookies between
   reads gives anything at all.
4. A rule: an advice is given only where the agent or the user decides; where one step alone is left, the skill takes it
   itself (`work/answer-says-it-right/wordings.md` has the advices that break it).

After it: the item `documents-move` is closed, its private papers are cleaned away (`CLAUDE.local.md` says where they
are), and `safe-reads` is taken up.
