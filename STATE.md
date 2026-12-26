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
- **Left**, in this order:
  1. CI on b360eaf, pushed on 2026-12-26 after a green full pass (23 suites, Windows, Python 3.13), is red from the
     causes in `work/slow-server-cut/causes.md` alone, a new release of PyMuPDF now among them. Two macOS jobs got no
     runner and were started again: `offline (macos)` (run 51978305890) and `setup (macos-26-arm64)` (run
     51978305982). To read them, then push the commits since: a push before that would cancel the second.
  2. The maintainer looks through everything: the rules, the order of the roadmap, the promises, the list of
     differences between the MCP server and the command line (`docs/mcp.md`).
  3. `main`: one publication outside a release was agreed on 2026-12-26, for its README links to the log of decisions,
     which is gone. The lead advises against it since: it would carry what `dev` has changed in `scripts/` and
     `references/` under the number 0.5.4, and `safe-reads` should be done before README's promises are published. It
     waits for the maintainer's answer; until then `main` stays as it is.
- The papers of the move and its detailed state are private: `CLAUDE.local.md` says where.
