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
- **Pages that scripts draw** (`work/dropped-content/drawn-by-scripts/report.md`; the developer: taken): on 139 pages not seen before 10 read `ok` without a part of their own, now 7; a mean read 2.06 -> 2.28 s. The lead's additions: `--refresh` reads such a page anew, for a `304` tells of its HTML alone (the old figures were given as checked); a place that says in its name that it waits for
  a table of the page's subject is a reason too (the NBA's standings came), as are three places that say what they wait for: 71 -> 75 of 3,108 saved pages.
- **Scans** (`work/ocr-reading/lost-text/report.md`; taken): of 14 pages lost whole none is silent, of 46 that lost a block 14 are; a page printed in columns says that it is read badly (half of its characters are wrong). The median page 3.5 % slower.
- **Tables and the portions of an answer** (`work/answer-and-continuation/tables/report.md`; taken): a later portion begins with the names of its columns. Right answers of small models on later portions: Haiku 44 -> 72 of 72, Qwen4 35B 46 -> 69 of 70, Laguna XS 10 -> 43 of 72. Answers needed: pages +0.2 %, documents +2.9 %, nearly all in
  ten huge sheets. Left as they are, by the lead: that price, and a table that begins within a tenth of a portion's top may be cut (4 pages' tables of 1,834).
- **The limits of a page's fetch, and the browser's start** (the items `one-page-fetch`, `download-limits`, `browser-guard`; the report is private until the version is out): what was cut, refused or too large is told for what it is by each of the three clients that fetch, in 74 of 75 cases tried where it was 25; reads are no slower. The lead's
  addition: a page that came cut is fetched anew by `--refresh` (the server's `304` gave the same half again).
- **The cache is a folder of the skill's own** inside the one that `READ_PAGE_CACHE` names (on `dev`): a read deleted what was not its own there. The developer, 2027-01-01: it goes out with 0.7.0, with no version of its own before. Beside it: an answer with no text showed an earlier read's without a word.
- **The name of `--alternate` stays** (`work/model-texts/flag-name/report.md`): models ask for `--full` in vain on 2.2 % of first reads and for `--alternate` on none, and where it is needed 82 % ask for it against 92 %.
- **The second look at live pages** (`work/page-text/second-look/report.md`): 180 addresses that sixty ordinary questions brought from a search. Of the 170 that opened the text silently lacked something of weight on 7 (4.1 %), and on 2 (1.2 %) after the mends made on these same pages; of 49 drawn by lot
  Firecrawl Local lacked it on 4, ours on 2. Its further batch: the page's own lines that left as a word about the site, 23 -> 3 of some 1,900 pages; a file without indents comes as code. On the 1,452 practice pages the figures are as before (87.76, 5.6, 1.8).
- **Every page of the registry, `docs/sites.md`, read with 0.7.0** (`work/site-registry/pass-0.7.0/report.md`): 108 -> 121 read right, 54 -> 44 not yet (one of them, a start page whose script replaces an old version number, is new in the table; of 267 pages kept both ways none else has out-of-date figures). Four pages had got worse, Reddit's long thread, SCMP, thoughtsre, Britannica: all four are mended and were read live whole.
- **The lead's own mends**, looked at by a reviewer nine times, the last with nothing to hold the version up, all on the joint branch: a cache that takes no file or no folder is told as that; what a page holds back ("870 remaining items") is told; a Chinese or Japanese text is measured by its characters; over MCP a continuation whose saved copy is gone begins at line 1;
  the article that a page's own data for search engines holds and the page does not show is put under the text (8 of 203 pages with such data; 0.6.1 had it by one of its extractors); `maybe a fragment` is said only where the page's own words outside the text outnumber it (22 false ones of 3,108 saved pages, now none);
  a diagram's title and description; what a page's `<meta>` says of it stays where a part at its side alone says it (GitHub's line on what a repository is).
- **What came short without a word** (`work/pictures-and-embeds/frames/report.md`, `work/now/comes-short/report.md`; taken by the developer, with the lists of services in `scripts/services.py`; merged at a1d17c7). The lead's own sets, which the worker had not seen, in brackets.
  *Text in a frame*: on 34 pages 31 have 91-100 % of the frame's words, where 33 had 0-28 % [13 pages: the main text whole on all, 0-8 % before]; none of 482 ordinary pages got an advert's.
  *What a page draws only near its window* (forums, feeds, reviews): the window grows with the page up to 30,000 pixels, some 9 thousand words, which the developer named [55 other forums: the six that gave 17-55 % of the first 20 posts' words give 98-100 %]; what stays undrawn is told.
  *A site's own text for agents* stays the text; where over a fifth of the page is not in it a row tells so and `page.md` has it; `--alternate` gives the page [99 pages: 92 the same to a byte, the other 7 are lists that change by the hour; 38 get the row; 33 of 33 by `--alternate` are the page].
  The price: a second request for such a page, 0.64 s at the median (the aim was 0.6); a page taller than its window takes 0.3 s more where nothing comes and 1-4 s where something does; some news pages bring the site's other stories.
- **The setup without the four extractors** (`work/now/extractors-out/report.md`; merged at c983bf6): 33 packages of Python where there were 49, no npm; 55 MB less on disk, 16 less to fetch; the text of 1,543 saved pages is the same to a byte.
- **The lead's mends of 2027-01-02**: a cell whose drawing stands beside hidden words (heroku.com/pricing, 136 empty cells); the items of a list inside a cell, which ran together by a space on 38 of 3,955 pages; a page at `http://` in an installed Chrome or Edge, which refuse it when nobody is there to agree (without `--setup` such a page that needs the browser came empty).

- **Pictures when they are asked for** (`work/now/images-on-request/report.md`; the developer's fourth decision below; merged at fe60aeb): none is downloaded unasked, `--images` brings those of the printed part, `--images 3 17` those alone; a page that is nothing but a picture gives it at once. On 40 ordinary pages the step took 0.62 s at the median and takes none,
  the whole read 2.32 -> 1.17 s; a picture's marker is a third shorter. Haiku got the picture where the answer was in it in 25 tries of 25, and asked for none where the text had it; by the command line that is one call more, over MCP none.

**Now** (2027-01-02, 16:31). In order:

1. done: the full passes on 0db6bf9 (Windows with a setup, 28 suites; Linux under 3.9, 26, and with a setup, 28; GitHub's Macs, `docs/ci.md`), all green after three checks and one race were mended; to be run anew on the version's last commit;
2. done: the final before blind judges, once, by 78a6e87 (the report is private, for its pages are the developer's own reading): **the bar is met on all three lines**. Of 60 unseen pages our text was chosen on 28, Firecrawl Local's on 9, 23 equal (Sonnet), and 33 : 9 : 18 (Opus); 0.6.1 had 18 : 32 : 10. Lost something of weight: ours 2, Firecrawl's 8 and 11. WCXB's held-out half:
   F1 86.84 against 85.15; with the extractors as a hint 86.36. Held-out threads 22 : 4 : 2, tables 8 : 0, hidden text 8 : 6 : 1. These figures stand for that commit; its pages are practice from now on;
3. done: the stress round with small models on 9474d88 (`work/agent-rounds/0.7.0/report.md`, joint branch): ten answers, none wrong in its main point; three were hampered by the skill;
4. done: **what both showed is mended** (`work/agent-rounds/0.7.0/mends/`, and the branch `after-final`, whose report is private), merged at 7762814 and looked at by a fresh reviewer twice. Of 3,108 saved pages 147 have another text than at 78a6e87. Beside other tools, `docs/sites.md`: 226 of 260 facts, were 181. The bench: 71 of 71.
   The lead's own additions: pictures that a page holds in its own address come as files (R's vignettes and reports, Jupyter: on eight real pages 117 of 117 charts had been lost without a word); a broken address costs itself, not the page; pages with megabytes of such pictures are read up to four times faster;
5. at work, each on a branch of its own, none pushed; the lead accepts each and merges it into the joint branch:
   a) **`plans-as-tables`** (since 13:13; its second round since 15:40; `work/now/plans-as-tables/` there): a comparison of plans that is laid out by blocks and is no table comes as one. After the first round the marks with no plan named on its own 42 pages were 1,605 -> 116. On 131 pages that it had not seen: of some 2,300 values that the screen can judge none stands under
      another plan's name, but of 19 such comparisons 8 came whole, 3 in part, 8 not at all. So the second round goes after the general causes of what was missed: at least 8 of the 11 are to come. For the last look the lead keeps 130 further pages;
   b) done: pictures on request, merged;
   c) **`hard-pages`** (`work/now/hard-pages/brief.md` there): a table of hard pages for README's first screen, by the developer's wish in place of the share of pages opened: how many of them read-page and the known tools open rightly. The other tools have read once; their second tries begin by themselves at 16:30. Then it needs the commit of ours to read by: the version's last one. Gone pages get no row. The table and its words are shown to the developer before they go in;
   d) **`helper-process`** has reported at 16:28 (`work/start-time/helper-process/report.md` there; not yet accepted by the lead, not yet told): outside a sandbox a process in a session of its own lives on to the next command in all 16 programs, a plain one in 12; inside a program's own sandbox in none of the ten that have one;
   e) **the browser's window made tall at once** (the developer's idea of 15:56, measured at once, waits for their word; below);
6. done: an early full pass of every suite on c5b97d2 (Windows with a setup, Linux under 3.9 and with a setup, GitHub's Macs, an Intel one among them): all green. Left: the same on the version's last commit (Debian's `contract` on a quiet machine, macOS's sizes of the setup for README, CI's files that the setup's change touched), the bench, and the release on the developer's word.

The callers' limits were measured anew on 2027-01-01 in all 16 programs: none disagrees with the table; every answer of ours came whole but in Gemini CLI's shell with nobody to ask, whose guard is described in `docs/callers.md`.

**Left for the lead before the pin**: `docs/sites.md`, Beside other tools, read anew on the commit with the mends (`work/site-registry/ahead-and-behind/`); README's first screen, by the developer's answer; `ARCHITECTURE.md`, 161 lines there, back to some 150. Done on the joint branch: README's Proof and `docs/marketing/cases.md` with the final's figures, the coverage measured (87 %, `tools/coverage.sh`).

To be asked with figures after the version: whether a rule may know the class names of LaTeXML, the program that makes arXiv's HTML, `particular-sites`. Counted on 17 saved papers: 5 have listings, which come without a code block, 6 have "thanks:" glued to an author, one table in 44 is a run of words.

## Owed to the developer

- Told on 2027-01-02 up to 13:26: the figures of the final, of the small models' round, of every mend; how each works, by their questions; that no rule for a single site has come into the code since 0.6.1; where a read loses time to Firecrawl Local beside its start (`ROADMAP.md`, start-time); why no PowerShell or sh in place of Python; the setup without the four extractors, lists in a cell, pages at
  `http://`; what is left to the release.
- Told at 14:55 what `comes-short` brought and its price, at 15:35 where that price comes from, at 16:31 the ways compared and the figures of pictures on request.
- Owed next: what becomes of a process left behind (5 d); the figures of 5 a; the table of hard pages; then their word on the release.
- Written down by their word of 12:10: `classifiers`, for 1.1 (`ROADMAP.md`, the last item; `work/classifiers/start.md`).

## Waits for the developer's answer

**The discussion of two points, open since 15:00 on 2027-01-02** ("I insist on nothing now, we have to understand what is better, the pluses and minuses of the ways", 16:23). What was measured for it, and what the lead advises:
- **A site's text for agents.** The request is the same since 0.5.0: Markdown if there is one, else HTML, else anything; the site chooses. Of 797 sites asked three ways (so, for HTML alone, as a browser) one refuses because of it (levels.fyi, the browser then reads it) and one lets in by it alone; no difference in time. Asked with no wish at all, 269 of 274 sites that have such a text give the page for people.
  The second request goes only to a site that has answered with its text for agents (3 to 6 of 100 pages that a search brings, 12 to 13 of their agents' own), 0.64 s there, some 0.03 s a read on the average. It finds out whether the page has more: of 99 such texts 38 lack a part. The trial of one request (branch `comes-short`, 8d40ee6) stands still: where the answer stood on the page alone, Haiku found it in 3 cases of 6 by the general row.
  **Advised: the two requests stay as they are merged.** On their yes the trial is dropped; on "one request" it is gone on with.
- **The tall window.** Tall at once and not after the page has settled: 30,000 pixels from the start, 67 pages twice each: 0.4 s less at the median, no page with less text, 3 with more (long threads twice as much), but a table of 4,500 rows drew for over a minute with nothing saved before. 12,000 pixels at once, and only a longer page grows to 30,000, 108 pages twice each: 0.33 s less, none with less, 6 with more, the second wait
  on 42 pages in place of 107. A finer print gains nothing; the density need not be known, for a window taller than the page draws nothing more. On two threads of a fast core the pauses that a person would feel are as many as now. **Advised: 12,000 at once, in 0.7.0**; on their yes the worker of `comes-short` builds it (ac29dbb8ab1609389 is told to wait). With it the browser may run at a lower priority.
  The browser reads 2 to 10 of 100 pages; no other page has to do with the window.

Else nothing. Their word of 2027-01-02, 13:16: everything proposed at 13:13 is accepted ("Все принято"); **0.7.0 is brought to its end and then there is a pause: the next version is begun on their word alone.** So what belongs to later versions (the start, the process in the background, `classifiers`) is not begun; the measure of the process, which runs, is brought to its report for them.

What they decided in the two messages of 13:03 and 13:16:
1. the start: the main file is divided first of all after 0.7.0 (`ROADMAP.md`, start-time). The process in the background is discussed by the figures of `helper-process` (`work/start-time/helper-process/brief.md` on that branch, since 13:07), never by leaving a sandbox;
2. comparisons laid out by blocks come as tables, wholly general (no names, no list): branch `plans-as-tables`, `work/now/plans-as-tables/brief.md` there, since 13:13. Before it 1,605 of 2,860 marks on the 42 pages stand with no plan named. They are told its figures before the release (Now, 5 a);
3. the rule on lists is in `CLAUDE.md`;
4. **pictures on request, in 0.7.0**: by default none is downloaded; `--images` all of the printed part, `--images 3 17` those alone; over MCP `images` puts them into the answer; a page that is nothing but a picture gives it at once; a trial with small models first. Done and merged.

Still to be shown to them before the release: the table of hard pages with its words (README's first screen), the figures of 2 and 4; then their word on the release.
