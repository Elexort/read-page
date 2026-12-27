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

Waits for the maintainer:
1. **`README.md`, What it promises, the point on other services**, was reworded, for the agent gives the permission and
   not the user: other services are asked about public pages alone; the agent allows it, but not for an internal address
   nor for a link with a token; for an address that looks secret it is told to have the user's yes; an address of the
   user's own network is never sent. Does it suit?
2. **The places where SKILL.md and the MCP texts differ with no reason**: the lead's advice for each is in the table of
   `work/model-texts/compared.md`. Agreed?
3. **The installed skill in Claude Code and LM Studio**, which do not read the shared folder of skills: link it into
   their folders now (the lead's advice), or at the release of 0.5.5?
4. **Is the move over?** Then the item is closed, its private papers are cleaned away (`CLAUDE.local.md` says where they
   are), and `safe-reads` is taken up.
