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

- **`page-text`, 0.7.0**: built, reviewed, reported on 2027-01-01 (`work/page-text/report.md` on its branch, head b0c977d, 0.6.1 merged in; not pushed before 0.6.1 is out). Its
  aims are met but for the text that stands before a page's first line; its own blind judges on 51 practice pages read live: ours better 29, Firecrawl Local 11, equal 11. Being accepted by the
  lead: the report, the review, the documents and the key code are read, nothing in them has to go back; the Linux passes run. Some fifty live pages showed three faults that no set of saved pages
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
  report in its `work/ocr-reading/lost-text/`. Waits for the developer's word (below). On a yes the same worker makes a module of its some 400 lines of
  `readpage.py` (decided by the lead: `scripts/ocrleft.py`), has its last two mends (Georgian; a vertical page cut by the clock) reviewed, and it goes
  into 0.7.0 beside `page-text`, whose texts it does not touch. Found by it and not mended: a late OCR page makes the advice say that the connection broke.
- **A page that its scripts draw, and a read that says `ok` without it** (`dropped-content`, its last point): measured and tried, 2027-01-01;
  branch `drawn-by-scripts` (6a6c9ed), report and patch in its `work/dropped-content/drawn-by-scripts/`. Waits for the developer's word (below). On a yes the
  patch goes over the frozen commit of `page-text`, before the judges, by the same worker: it lacks its suite, its places of `docs/adding.md`
  (`undrawn` and `needs_scripts` in the manifest's schema), the documents, a new number of the cache's build. Decided by the lead: a file of its own
  (`scripts/undrawn.py`); a text that is only the site's notice that it needs JavaScript is `empty`, as a shell is today.
- **`browser-guard`, its second part** (a machine that refuses the browser its sandbox): built, reviewed and accepted by the lead on 2027-01-01, on the
  branch `browser-start`, which is not pushed before its version is out. It goes out first, as 0.6.1, when the developer has seen its words and said
  so. The candidate is built (branch `rc-0.6.1`, local alone) and every check of it is green: Windows, Linux, GitHub's Macs and Ubuntu, the bench. The steps of the release: `local/state.md`.

## Owed to the developer

- The words that an agent or a user will read of that part, before its version goes out.
- For 0.7.0, on the built code: 60 pages nobody has read before two blind judges, the held-out halves of the practice sets
  once, and whether the extractors are still needed. Promised: «Проверю на готовом коде и принесу цифры».

## Waits for the developer's answer

1. The words of `browser-guard`'s second part, and whether 0.6.1 may go out.
2. The scans. In 237 scans the reading lost a page or a run of 8 words and more on 52, and the answer said nothing of any. With the trial 5 of them come whole, 28 are named in
   the answer, 19 still pass in silence (other words were recognised in the place of the lost ones; pages in vertical columns). Characters read wrong: 28.3 -> 27.0 % on the
   pages of the work, 33.4 -> 33.1 % on those kept aside, most of it on poor typescripts (40 -> 33 %, 29 -> 27 %). 20 pages are named that lost no such run; most do lack some lettering.
   A median page takes 2.5 % longer, the mean 3.16 -> 3.37 s. Take it whole, take the naming alone, or leave it. The lead's advice: whole, into 0.7.0.
3. Pages drawn by scripts; the question: of 253 pages that we answer with a plain `ok` and no browser, 25 lack text of their own that scripts draw
   (tables, reviews, comments, descriptions). The trial sees an empty place meant for a table, a list or comments and goes to the browser by itself: 12 of the 25 come
   whole (4 of the 13 on pages it had not been made on), no text got worse, the browser starts on 14 more pages of 253, a mean read takes 2.5 s for 2.3.
   Half of the finds are repository pages of GitHub, which get the last change, its author and day, for 1.5 -> 5.4 s. A looser rule gives 15 of 25, starts the browser on 27
   pages, 7 of them for nothing, and on 4 takes rubbish. The lead's advice: the stricter one, into 0.7.0 before the judges; later GitHub by its open API without a browser
   (`particular-sites`).
4. After the judges: whether the extractors, which nothing calls any more, leave `--setup` in 0.7.0 (the lead's advice: yes).
