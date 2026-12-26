# What the extractors do to a page's structure

Each is measured on the saved pages before it is adopted. The pages are rows of `docs/sites.md`.

- **defuddle takes a paragraph that holds a footnote's reference for the footnote**, and the body comes twice (BIS's
  commentary on OTC derivatives): a definition whose words stand in the body is no footnote.
- **trafilatura glues an opening fence to the line before it**, and `text_score` counts a `#` line inside code as a
  heading, so trafilatura's broken text beat defuddle's right one (learn.chatgpt.com's AGENTS.md guide). Then see
  whether the same page's file tree, `## folder/` inside list items, comes right; else unwrap such headings.
  (`blockrule.fences_apart()` mends closing fences only.)
- **defuddle turns every h1 into h2**, so a page of h1 sections and h2 parts loses a level (Chroma's Context Rot: six
  `## Experiment` beside the sections they belong to). Shift the levels before defuddle or set them back after; count
  the outlines that change.
- **defuddle's nested lists drift**: the first sub-item gets one tab, its siblings two (gemini-cli's GEMINI.md page).
  Override the list rule in `scripts/ddworker.js` or re-indent after it, and report it upstream.
- **A `<pre>` whose lines are `<div>`s comes out as one line** (agents.md's sample file): a block element inside a
  `<pre>` ends a line before the extractors, and `pre_texts` (`blockrule.py`; it ends a line at `<br>` alone) reads it
  so.
- **defuddle drops an inline element that holds a space alone**, space and all (`needle-in-a-haystackstyle`,
  anthropic.com): before the extractors such an element becomes a plain space.
