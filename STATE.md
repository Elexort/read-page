# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
maintainer. What is planned is in `ROADMAP.md`.

## Where things stand

- **0.5.4** is released: pinned, published, tagged. `main` has stood since 2026-12-05 at 0.5.4 with later texts and
  comments.
- **0.5.5** has been on hold since 2026-12-10, at the maintainer's word. What is open with them stands in its items of
  `ROADMAP.md`.
- **The order the maintainer set on 2026-12-26**: the documents' move is finished whole, they look through all of it,
  and only then the project's own work goes on.

## In progress: the documents' move to the common rules' new set

- **Done**: `ROADMAP.md` by items, with `work/<item>/`; `ARCHITECTURE.md` and `docs/adding.md`; the log of decisions
  taken apart into `docs/` and deleted; `docs/sites.md`, `docs/marketing/`; `CLAUDE.md` with the rules agreed on
  2026-12-26; `README.md`, What it promises.
- **Done** too: the numbers of old records (`KNOWN-ISSUES 448`, a review's `M7`) are out of the comments and the checks'
  names, each reason in words. The old tables: `git show e4e3192:KNOWN-ISSUES.md`,
  `git show 74c2bb9:docs/stress-findings.md`.
- **Checked**: a separate agent held the new documents against the old ones (`git show 74c2bb9:<file>`), another
  answered 30 questions from the new documents alone; what both found is mended.
- **Pushed** on 2026-12-26 (b360eaf) after a green full pass (23 suites, Windows, Python 3.13). CI on it is red from the
  causes in `work/slow-server-cut/causes.md` alone, none of which comes from the move. The commits since are documents.
- **The maintainer has looked through it** (2026-12-26) and answered. Settled: `main` waits for the next version, its
  README with it; two promises left `README.md` (a wall is not fought, it only reads: `ARCHITECTURE.md` keeps both as
  what the skill does not do); the roadmap's order, with the move itself first (item `documents-move`).
- **Agreed with the maintainer on 2026-12-27 and in place**: the rules of `CLAUDE.md`, with what concerns tests or
  publication alone in `docs/`; the differences of the MCP server (`docs/mcp.md`), and what the code changes for them
  (item `mcp-one-answer`); outside services are allowed by the agent in the first call, over MCP too, and `README.md`
  says so.
- **In work**: `docs/` is cut down to what a next worker needs, by an agent in charge of that piece. "Why it is so" and
  "tried and turned down" stay only where the reason is fully objective, in a comment of the code or in a document.
- **Then**: the pointers and the map of `CLAUDE.md` after that cut, `ARCHITECTURE.md` looked through in the same way, a
  push, and the maintainer's word that the move is over.
- **Put off by the maintainer until after the move**, as items: `mcp-setup`, `model-texts`.
- The papers of the move and its detailed state are private: `CLAUDE.local.md` says where.
