# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.1 is out** (2027-01-01): `main` is c78b424, the tag `v0.6.1` on it, made from 15ceb5d of `dev`. No GitHub Release and no
  advisory: the developer's word. CI is green on all its 42 jobs at bafe525 of `dev`.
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

- **The second look at live pages** (`work/page-text/second-look/report.md`): 180 addresses that sixty ordinary questions brought from a search. Of the 170 that opened the text silently lacked something of weight on 7 (4.1 %), and on 2 (1.2 %) after the mends made on these same pages; of 49 drawn by lot
  Firecrawl Local lacked it on 4, ours on 2. On the 1,452 practice pages the figures are as before (87.76, 5.6, 1.8).

**Now**, each on a branch of its own beside the joint one, which is merged into it when it is accepted:

1. `second-look`, its last piece (a worker): the page's own lines that leave as a word about the site (on about 22 of 1,900 saved pages, aim 3 or fewer, at most 20 lines of the site's coming back); a source file without indents, which still comes as a table; an icon font's characters in the text; a photo in a Chinese scan.
2. `registry` (a worker): every page of `docs/sites.md` read with the joint tree, for what was read right and is not now, and for what of the rows "not yet" is right now. Its faults are mended before the freeze.
3. `documents` is done and merged (CHANGELOG, ROADMAP, ARCHITECTURE at its 150 lines, README's Proof, `docs/`, `references/`), and what it found beside is mended.
4. The lead's mends are in the joint branch: a cache that takes no file or no folder is told as that, with what to do; a page that says how many more comments or items it holds back ("870 remaining items" of a GitHub issue) is told so in the answer; a site's own Markdown
   comes without lines that are a container's tag alone; "hidden" is not said of what only fades in with the title, nor of a grid's row; a page that is a heading over markers of tabs goes to the browser (ratings.fide.com's table of 100 players came);
   a Chinese or Japanese text is measured against its page by its characters (an article of the Chinese Wikipedia was `maybe a fragment`, 33 %); "Main article: ..." of Wikipedia stays (on 24 of 3,108 saved pages such lines had left as a menu); over MCP a continuation whose saved copy is gone
   begins at line 1, as on the command line; `manifest.json` is written under a name of its own first. The last five are looked at by nobody yet: one look at them together is owed.
5. The callers' limits, measured anew on 2027-01-01 in all 16 programs: none disagrees with the table; every answer of ours came whole but in Gemini CLI's shell with nobody to ask, whose guard is described in `docs/callers.md`.

Then, in this order: both passes and CI on the joint tree, and the commit is frozen; the final before blind judges, once (the lead's brief is private), and the held-out halves, once; the bench; the stress round with small models (`docs/agent-tests.md`), its tasks are `tools/agents/tasks/0.7.0.md`; the release on the developer's word.

**Left for the lead before the pin**: the map; `docs/sites.md`, Beside other tools, read anew after the freeze (`work/site-registry/ahead-and-behind/`); the figures of README's Proof, which the final gives; a line for `docs/marketing/cases.md`.

To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML, `particular-sites`. Counted on 17 saved papers: 5 have listings, which come without a code block, 6 have "thanks:" glued to an author, one table in 44 is a run of words.

## Owed to the developer

- The figures of the second look at live pages, in plain words, with what was mended and what is left: promised for the end of that work.
- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

Nothing now. To be asked at the end of this stretch, with figures:
- README's first screen quotes the check of 226 pages of 2026-11-06, "no text came back short without saying so"; later looks found such pages (7 of 170, 2 after the mends): the sentence is theirs to change.
- Whether `answer-says-it-right`'s false label of a video's subtitles (24 of 92 called the video's own were the recognition uploaded) is mended in 0.7.0 already; the lead advises yes.
1. After the judges: whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0 (the lead's advice: yes).
