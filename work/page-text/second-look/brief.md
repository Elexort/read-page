# Brief: the second look at live pages for 0.7.0, on a list that nobody of us chose

You are in charge of the whole of it: the reading, the finding, the mends, a review, a frozen commit, a report. The branch and its worktree are named in the prompt. Keep `state.md` beside this file.

## What for

0.7.0 makes a page's text in a new way, sends pages that scripts draw to the browser by a stricter rule, and looks at a scan for text that the recogniser left out (`docs/extraction.md`, `docs/fetching.md`, `docs/ocr.md`; what was built and measured: `work/page-text/report.md`). A first look at 139 live pages,
which its worker had named from memory, found eight classes of grave faults that no saved set had shown, and mended them (`work/page-text/live-look/report.md`). Those pages prove nothing now. Yours are 180 addresses that sixty ordinary questions in eighteen languages brought from a search (`list.tsv`;
`questions.tsv` says what was asked), the first three results each: what an agent opens in its day. The developer is in no hurry with this version and wants it tested well.

**The parameter**: on how many of these pages would someone who reads our text instead of the page lack something of weight for the question, or be misled by it, while the answer does not say so. Nobody knows the value today; the aim is 2 % and no class of fault with a general cause left. The second figure: the same for
Firecrawl Local on the same pages.

## The look

1. **The reading**, all within the hour: this branch (`new`), the released 0.6.1 (`~/.agents/skills/read-page`, read only), Firecrawl Local with its cloud off, and the words that a browser shows, with its screens. The stand has all of it: `~/read-page-dev/corpus/page-text/README.md`, `scripts/final.py`; the first look's
   tools, in `%TEMP%/claude/s/772622451931/scratchpad/live-look/work/` (`look.py`, `finding.py`, `show.py`, `txt.py`, `mkreaders.py`), do the whole round for a list: copy what you use. The texts go into `second-look-2027-01/` of the stand. An address that is dead is left out and counted.
   Read as an agent would: with `--allow-external`, no reader's key.
2. **The finding.** By a script first: what the browser, 0.6.1 or Firecrawl has and the new text lacks, with the reason that the code gives; then your eyes on every page where something is lacking. Then **every page** by a `reader` (Sonnet, medium, some six pages each, eight readers at a time at most): given the question of
   `questions.tsv`, the page's screens and our text with the answer's header, without a word on what is hoped for: what of value for that question, or for another that this page would be opened for, does the page show that the text lacks, puts in a misleading way or glues together; what of the text is not the page's; does the header say what is missing.
   Firecrawl's text goes to other readers in the same form, for a third of the pages, drawn by lot. Check every finding in the texts yourself before you count it.
3. **The table of faults**: what, its cause in the code, on how many pages, how grave, whether the first look had named it, whether 0.6.1 and Firecrawl have it. Pages where we are plainly better than both, and where one is ahead: rows for `docs/sites.md`.
4. **Not the text alone**: the status and its reason, the advice, how long the read took (over 15 s: why), a browser started for nothing, a wall that an ordinary browser passes. Count them and name the causes.

## The mends

As in the first look's brief (`work/page-text/live-look/brief.md`, The mends; How it is accepted; Constraints; Easy to go wrong), which hold here word for word, with these differences: nothing is pushed still, by you or by the lead (the branch holds mends of faults that are not published yet), and no commit message or file
tells of such a fault more than `CHANGELOG.md` does; what only scripts draw, and the scans, are yours too; the frozen code to compare with is the commit that the prompt names.
Mend what is grave and general, in one batch; a fault of one site is written down and left (the developer's word: single sites wait for `particular-sites`). Two questions of the first look are answered: a site's notice stays in the text; no rule knows a generator's class names.

**Known before you begin, for the same batch** (found by the lead and by the workers of the other branches; each with its case):
- Columns that are empty in every row at a table's end are written: 85 of 2,004 tables of the saved pages; on Wiktionary's pages of a verb two thirds of the text are their bars.
- A cell with several pictures is written over several lines, which breaks the table (`pagetext.py`).
- `pdf_scans()` counts words by `split()`: a short scanned page in horizontal Chinese inside a PDF with text is thrown away; `words_of()` counts them.
- The words of a window about cookies stay in the browser's text on some pages (`borders.py`).

If you find a general fault whose mend needs the developer's word or changes a mechanism of `ARCHITECTURE.md`, end your turn with the question, after everything that does not depend on it.

## The report

`report.md` here, under 100 lines: the two figures of the parameter with their intervals, the table of faults, the mends and their figures, what was left and why, the checks, the review. And your own judgement in three lines: would a third list be likely to show a new grave class.
