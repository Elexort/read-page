# State of the work

The working memory of whoever leads the work, who alone writes it: what is in progress, what is owed, what waits for the
developer. It is edited in place, in the same step as what it tells of; what another document holds is only named here. What
may not be said in public, and the runs and agents of the lead's machine, are in the git-ignored `local/state.md`, kept
by the same rules: read the two together.

## Where things stand

- **0.6.0 is out** (2026-12-31): `main` is c3f1274, the tag `v0.6.0` on it, made from the pin 5208a9d of `dev`. No GitHub Release
  and no advisory: the developer's word.
- `dev` goes on from the pin, and is pushed as before: nothing that is on it has to be kept back.

## In progress

- **0.7.0 is not hurried**: the developer's word of 2027-01-01. It is tested well before it goes out, and what is found on the way widens it beside what was planned. In it: `page-text` with the mends of its look at live pages,
  the scans, the pages that scripts draw, a new name for `--alternate` (each below).
- **`page-text`, 0.7.0**: built, reviewed, reported on 2027-01-01 (`work/page-text/report.md` on its branch, head b0c977d, 0.6.1 merged in; not pushed before 0.6.1 is out). Its
  aims are met but for the text that stands before a page's first line; its own blind judges on 51 practice pages read live: ours better 29, Firecrawl Local 11, equal 11. Being accepted by the
  lead: the report, the review, the documents and the key code are read, nothing in them has to go back; Linux is green, with a setup and without. Some fifty live pages showed three faults that no set of saved pages
  had: a Markdown that the site wrote itself is thrown away for its HTML (new in this version); the marks of a table of plans ("included", "not included") that are drawn as pictures are
  lost from the text (six of thirty pricing pages; 0.6.0 and Firecrawl Local too); a picture's own description is cut at 60 characters (0.6.0 too; Firecrawl Local has it whole), and on 21 % of `dev`'s
  pages the text says it nowhere else: whole, they make the texts .5 % longer. So before the final **a look at some 120 live pages of today's kinds and its mends**: a worker (Opus, high) on the same branch, brief, state, report
  in `work/page-text/live-look/`; it ends in a new frozen commit. The final before blind judges is the lead's, once, on that commit (with the pages drawn by scripts in it, if the developer says yes).
  Left for the lead at the merge: the lines that the report proposes for `ARCHITECTURE.md`, the plan and the map; its rows "Found and not mended" into the plan's items; `docs/sites.md` read anew;
  README: "the engine that won, and the candidates it beat" and the figures of Proof are of older versions.
  To be told to the developer: those three mends with their figures; `--alternate` now means the whole page with nothing left out (decided by the lead); a site that answers with a machine's Markdown of the whole page is asked for its
  HTML instead (built beyond the brief: `fetch_as_html()`; on 64 such pages F1 60.0 -> 71.2). A site's notices stay in the text, as the developer decided: cut, they would give +.02 of F(2).
  To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML (listings without fences, "Thanks:" glued to a title, tables of
  boxes as a run of words), `particular-sites`.
- **Text that a scan's reading loses without a word** (`ocr-reading`, first part): measured and tried, 2027-01-01; branch `scan-loss` (1187a8d),
  report in its `work/ocr-reading/lost-text/`. The developer, 2027-01-01: taken whole if it has no bad side; they are told what it costs (3.16 -> 3.37 s a page, 20 pages warned of with no big piece lost). The same worker makes a module of its some
  400 lines of `readpage.py` (decided by the lead: `scripts/ocrleft.py`), has its last two mends (Georgian; a vertical page cut by the clock) reviewed, and it goes
  into 0.7.0 beside `page-text`, whose texts it does not touch. Found by it and not mended: a late OCR page makes the advice say that the connection broke.
- **A page that its scripts draw, and a read that says `ok` without it** (`dropped-content`, its last point): measured and tried, 2027-01-01;
  branch `drawn-by-scripts` (6a6c9ed), report and patch in its `work/dropped-content/drawn-by-scripts/`. The developer, 2027-01-01: the stricter rule is taken if it is an improvement alone; they are told what it costs (GitHub's repository pages 1.5 -> 5.4 s, a mean
  read 2.3 -> 2.5 s). The patch goes over `page-text`, before the judges, by the same worker: it lacks its suite, its places of `docs/adding.md`
  (`undrawn` and `needs_scripts` in the manifest's schema), the documents, a new number of the cache's build. Decided by the lead: a file of its own
  (`scripts/undrawn.py`); a text that is only the site's notice that it needs JavaScript is `empty`, as a shell is today.
- **The name of `--alternate`**: since it means the whole page with nothing left out, the developer proposes `--full` (2027-01-01). To be settled: whether the word makes models ask for it at every read (a small trial with small models), what the flag means for a PDF and
  for a page that a site's API answers, the old name kept working.
- **`browser-guard`, its second part** (a machine that refuses the browser its sandbox): 0.6.1, going out now on the developer's word of 2027-01-01.

## Owed to the developer

- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

1. After the judges: whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0 (the lead's advice: yes).
