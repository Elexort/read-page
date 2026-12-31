# Brief: where read-page is ahead of every single tool, and where one is ahead of it

## What for

The developer, 2026-12-31: write down the problem pages, first of all those where read-page is clearly better than every tool
taken singly, and those where some tool is ahead of it. The first sell the skill; the second say what to mend. The result is two
tables in `docs/sites.md`, under a heading of their own after `## Reference pages`, and nothing else is changed in the project.

## What is held against what

- **read-page**: the code of the checkout you are given (0.6.0 to be), with `--allow-external`, no paid key, a fresh cache.
- **Firecrawl Local 0.1.1**, the strongest single tool: `~/read-page-dev/corpus/page-text/tools/firecrawl-local.exe`,
  run as `scripts/final.py` of that folder runs it (`fcl()`: its cloud off, a home of its own, no login). Never its `init`.
- **Jina Reader**, keyless: `https://r.jina.ai/ADDRESS`, a few seconds between two requests.
- **Each engine inside read-page by itself** (defuddle, trafilatura, readability) on the page's HTML as the server gives it:
  `scripts/engines.py`; for documents `pandoc` and PyMuPDF's plain text; for a video `yt-dlp`'s subtitles.
  What none of them is made for (a scan, a video) is said once for all of them, not tried page by page.

## Which pages

Public pages alone, never one from the developer's own reading (nothing out of `own-reading/`, `sets/own`, `addresses/`,
`finals/`). Take them from the comparison of 2026-12-28, `local/firecrawl-research/hands-on/report.md`, part 2 (its addresses:
`scripts/cap_pages.json` there), from `docs/sites.md` and `docs/marketing/cases.md`; look for one or two more of a kind where a row
would rest on one page.
- **Ahead**, a row a kind, 15-25 rows: a video's captions; a scan; formulas on Wikipedia and in arXiv's HTML; long threads with
  who answers whom (Hacker News, Stack Exchange, X, Discourse); npm; a page that is gone, from the archive; a site's
  check that the browser passes; exponents and tables in a PDF; an office file's numbers as shown, hidden sheets, notes;
  tabs and folded parts named; cells under a merged one; a talk's transcript; a file of this machine.
- **Behind**, every one that is found, most likely: GitHub's trending list, a book's description at Amazon, RFC 9110, `.xls`, shadow
  DOM, a script five seconds late, `pytorch.org/get-started`, `quotes.toscrape.com/js`, `webscraper.io`'s listing, the comments of
  schneier.com without authors, Reddit's comments past the first. All of these are of 0.5.5; some are mended since.

## How a row is decided

For each page write first, from the page itself in a browser or from its source, not from any tool's text, three to six facts
that a reader needs from it: a figure with what it belongs to, an author with their words, a line from the middle and one from
the end. Then look for each in every tool's text. **Ahead** = ours holds all or nearly all and every other lacks something of
weight. **Behind** = another holds something of weight that ours lacks. Else the page gets no row. The facts go to
`work/site-registry/ahead-and-behind/checks.json` (address, facts, which tool held which, date), with the small script that
looks for them, so that the count can be repeated. No model judges.

## The tables

`| Page | What is hard there | read-page | The best of the others | Checked |`, a line a page, plain words, figures where there are any;
under the first a sentence on what was held against it and when; under the second, for each row, the item of `ROADMAP.md`
that is to mend it (or "no item", named in your report). No word of praise: a reader sees the facts.

## Rules

Readers' keys unset; no paid credit; one read of a site at a time; a page that shuts is left. No address or text of the
developer's own in git. Scratch files outside the repository. Report, in English, under 40 lines: the counts, the rows
you are not sure of, what surprised you, what no item covers.
