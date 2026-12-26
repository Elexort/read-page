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
- **In work**: the final wording of `CLAUDE.md`'s rules, in Russian, for the maintainer to agree; decisions in `docs/`
  counted and thinned out; the sizes of the documents; their questions on the differences of the MCP server.
- The papers of the move and its detailed state are private: `CLAUDE.local.md` says where.
