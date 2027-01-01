# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.1 is out** (2027-01-01): `main` is c78b424, the tag `v0.6.1` on it, made from 15ceb5d of `dev`. No GitHub Release and no
  advisory: the developer's word. CI is green on all its 42 jobs at 3764833 of `dev`, which has one check more right than the release.
- `dev` goes on from it and is pushed as before. 0.7.0 is put together on a local branch that is not pushed before the version is pinned (`CLAUDE.md`, What is public): mends of `one-page-fetch`, `download-limits`, `browser-guard` and `slow-and-repeat-reads` go out with it.

## In progress: 0.7.0

**It is not hurried** (the developer, 2027-01-01): tested well before it goes out, and what is found on the way widens it beside what was planned. In it, each accepted by the lead by its report and its key places (paths are on the joint branch):

- **`page-text`** (`work/page-text/report.md`, `work/page-text/live-look/report.md`): a page's text is made by the skill's own code alone. Its own blind judges on 51 practice pages read live: ours better 29, Firecrawl Local 11, equal 11.
- **Pages that scripts draw** (`work/dropped-content/drawn-by-scripts/report.md`; the developer: taken): on 139 pages not seen before 10 read `ok` without a part of their own, now 7; a mean read 2.06 -> 2.28 s. The lead's addition: `--refresh` reads such a page anew, for a `304` tells of its HTML alone (the old figures were given as checked).
- **Scans** (`work/ocr-reading/lost-text/report.md`; taken): of 14 pages lost whole none is silent, of 46 that lost a block 14 are; a page printed in columns says that it is read badly (half of its characters are wrong). The median page 3.5 % slower.
- **Tables and the portions of an answer** (`work/answer-and-continuation/tables/report.md`; taken): a later portion begins with the names of its columns. Right answers of small models on later portions: Haiku 44 -> 72 of 72, Qwen4 35B 46 -> 69 of 70, Laguna XS 10 -> 43 of 72. Answers needed: pages +0.2 %, documents +2.9 %, nearly all in
  ten huge sheets. Left as they are, by the lead: that price, and a table that begins within a tenth of a portion's top may be cut (4 pages' tables of 1,834).
- **The limits of a page's fetch, and the browser's start** (the items `one-page-fetch`, `download-limits`, `browser-guard`; the report is private until the version is out): what was cut, refused or too large is told for what it is by each of the three clients that fetch, in 74 of 75 cases tried where it was 25; reads are no slower. The lead's
  addition: a page that came cut is fetched anew by `--refresh` (the server's `304` gave the same half again).
- **The cache is a folder of the skill's own** inside the one that `READ_PAGE_CACHE` names (on `dev`): a read deleted what was not its own there. The developer, 2027-01-01: it goes out with 0.7.0, with no version of its own before. Beside it: an answer with no text showed an earlier read's without a word.
- **The name of `--alternate` stays** (`work/model-texts/flag-name/report.md`): models ask for `--full` in vain on 2.2 % of first reads and for `--alternate` on none, and where it is needed 82 % ask for it against 92 %.

**Now**: both passes on Linux and Windows on the joint tree; **the second look at live pages** (given out 2027-01-01), 180 addresses that sixty ordinary questions brought from a search (`work/page-text/second-look/`), and its mends. Then, in this order: both passes again and CI on the joint tree; tests with agents on small models (`docs/agent-tests.md`), the callers' limits, the bench, the stress round; the final
before blind judges, once, on the frozen commit (the lead's brief is private); the documents; the release on the developer's word.

**Left for the lead before the pin**: the plan's items by what the reports settled and what they name as found and not mended (page-text's report, Lines for the shared documents; the scans' and the scripts', Left); the map; `docs/sites.md`, Beside other tools, read anew; README: "the engine that won, and the candidates it beat" and the figures of Proof are of older versions; CHANGELOG's section shortened to what a user notices.

To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML, `particular-sites`. Counted on 17 saved papers: 5 have listings, which come without a code block, 6 have "thanks:" glued to an author, one table in 44 is a run of words.

## Owed to the developer

- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

1. After the judges: whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0 (the lead's advice: yes).
