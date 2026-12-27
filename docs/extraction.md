# Extraction: which code shapes the text

Which code turns a page's HTML into the text and in what order. Read it before changing an extractor's call, the pick
among extractors, a rule that runs after them, or a marker of a tab, a section or a select. What an agent is told of
the extractors is in `references/engines.md`.

## The extractors

`extract()` in `readpage.py` runs them and picks (`text_score()`):

- defuddle runs in one Node process a read (`ddworker.py`, `ddworker.js`); `defuddle_start()` rewrites the page for it
  first, and each rewrite explains itself in the code;
- readability, trafilatura and html2text are in `engines.py`; html2text writes `page.md`. `xchild.py` runs one of
  them in a process of its own, which the deadline can kill.

Above `readpage.HUGE_HTML` no article extractor runs and `page.md` is the text (`huge_page()`). `tabs.MAX_HTML`, which
`sitechrome.py` takes too, is the same 3 MB, but counts scripts and styles, which `is_huge()` does not: change them
together.

## The order of the rules

`lake.drawn()` (a document a script holds for a viewer to draw) and `tabs.mark()` change the HTML before the
extractors. After them, in `read()`, before `content.md` is written: `inline_svg_text()`,
`blockrule.fences_apart()`, `markdown_menus()` (a site's own Markdown), `blockrule.restore()` (the extractor only
suggests: blocks of `page.md` go back), `blockrule.code_lines()`, `sitechrome.lead()`, `noscript_notes()`,
`picture_phase()`, the status signals, `page_title_on_top()`.

Not: keeping the blocks of the site's chrome out of the block rule everywhere: the menus' words count in the share the
fragment line weighs, so short articles read as fragments, and two pages became login pages.

## Hidden text

No rule of the skill takes a block out for being hidden: `tabs.py` marks a hidden panel and keeps its text, and
`sitechrome.py` counts nothing as chrome for being hidden. An extractor may still drop what a page hides: of a block
written twice for two widths, defuddle gets the desktop's (`tabs.variants_shown()`). A browser read's `page.md` has
only what shows, with the tab panels, `<details>` and collapsed regions of the main content (`VISIBLE_DOM`). What
should become of hidden text is open: `ROADMAP.md`, hidden-text.

## Tabs, sections and selects

`tabs.mark()` runs on the HTML before the extractors, which drop hidden panels, buttons and labels, and again with
`page=True` for `page.md`, where a panel too long for the text stays whole. The states' words are `tabs.STATE`'s;
`docreaders.LOST`, `SKILL.md`, `references/` and the MCP server's instructions repeat them. An engine is weighed
without the markers and without the text it did not see before, so markers choose no engine. The skill clicks nothing:
a tab that loads on click is named, not fetched (`ROADMAP.md`, check-hypotheses). Tabs of radio inputs and CSS alone
are not marked (`ROADMAP.md`, dropped-content), nor is a site's own Markdown (`server:markdown`): no HTML is read.
