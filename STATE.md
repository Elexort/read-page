# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.1 is out** (2027-01-01): `main` is c78b424, the tag `v0.6.1` on it, made from 15ceb5d of `dev`. No GitHub Release and no
  advisory: the developer's word. Of 42 jobs of GitHub's on it one was red, `setup (linux-arm64)`, by a check that did not know the setup report's third ending; the
  check is mended on `dev`, and CI on that push has to show it green.
- `dev` goes on from it and is pushed as before: nothing that is on it has to be kept back, and the branches of 0.7.0, which hold 0.6.1, may be pushed too.

## In progress: 0.7.0

**It is not hurried** (the developer, 2027-01-01): tested well before it goes out, and what is found on the way widens it beside what was planned. Four branches, merged into one when the workers have reported; then the tests below.

- **`page-text`**: built, reviewed (`work/page-text/report.md` on its branch), its look at 139 live pages done and its mends accepted by the lead (65d5bb9; `work/page-text/live-look/report.md`): a site's own Markdown is kept, marks drawn as pictures are told, pictures' descriptions come whole, facts beside the
  text come back. The marks have a module of their own (`scripts/marks.py`, decided by the lead). **Frozen at 96767b0.** Its aims are met but for the text that stands before a page's first line. Its own blind judges on 51 practice pages read live: ours better 29, Firecrawl Local 11, equal 11.
  Left for the lead at the merge: the lines that its two reports propose for `ARCHITECTURE.md`, the plan and the map; what they name as found and not mended into the plan's items; `docs/sites.md`, Beside other tools, read anew;
  README: "the engine that won, and the candidates it beat" and the figures of Proof are of older versions.
- **The text that a scan's reading loses without a word** (`ocr-reading`, first part): branch `scan-loss`, report in its `work/ocr-reading/lost-text/`. The developer: taken. The worker makes it whole: `scripts/ocrleft.py`, pages in vertical columns say that they read badly, the advice about a broken connection, a review.
  What it costs, told to the developer: a page 3.16 -> 3.37 s, 20 of 237 pages warned of with no big piece lost.
- **A page that its scripts draw, and a read that says `ok` without it** (`dropped-content`, its last point): branch `drawn-by-scripts`, report in its `work/dropped-content/drawn-by-scripts/`. The developer: taken if it is an improvement alone. The worker makes it whole over `page-text`: `scripts/undrawn.py`, a suite, documents, a review. What it
  costs, told to the developer: a mean read 2.3 -> 2.5 s, GitHub's repository pages 1.5 -> 5.4 s. A module for GitHub that would take that cost away is put off by them to the other sites' modules (`particular-sites`).
- **Tables and the portions of an answer** (`answer-and-continuation`; the developer's word of 2027-01-01): a table that fits a portion is not cut, and each later portion of a longer one begins with the names of its columns. Branch `table-portions`, brief, state, report in its `work/answer-and-continuation/tables/`.
- **The name of `--alternate` stays** (`work/model-texts/flag-name/report.md`; the rule was fixed before the trial, 800 asks of five models): models ask for `--full` in vain on 2.2 % of first reads and for `--alternate` on none, and where it is needed 82 % ask for it against 92 %; `--whole-page` 6.0 and 89.
- **The second look at live pages**: 180 addresses that sixty ordinary questions brought from a search (`work/page-text/second-look/`: brief, list). Given out on the merged code.

Then, in this order: both passes on Linux and Windows and CI on the merged tree; the second look and its mends; tests with agents on small models (`docs/agent-tests.md`), the callers' limits, the bench, the stress round; the final before blind judges, once, on the frozen commit (the lead's brief is private); the
documents; the release on the developer's word.

Small mends of the lead's go in with them: a file over the size limit says its real size (on `dev` already), and one of `browser-guard` that is kept with the lead until the version is pinned.

To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML, `particular-sites`. Counted on 17 saved papers: 5 have listings, which come without a code block, 6 have "thanks:" glued to an author, one table in 44 is a run of words.

## Owed to the developer

- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

1. After the judges: whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0 (the lead's advice: yes).
