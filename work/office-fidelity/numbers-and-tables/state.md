# State: numbers-and-tables

In progress (one worker, in charge of the piece). Order: tables (part 2), raised figures (1), NUL (3), setup (4), review, report.

- Part 2, the cause found: on x5's page 5 the layout model calls Table III and the bar chart right under it one box of class
  `picture`; `page_tables()` takes boxes of class `table` alone. Next: count how often a captioned table gets no table on the set
  of about 60 PDFs, then a rule.
- Scratch: the session's scratchpad, `numbers-and-tables/`: `set/` the PDFs, `layout/` the model's answers kept, `boxes.py`.
- Done in the code (uncommitted at first): `pdftables.captioned()` (a table found by its caption and rulings; a box cut at a caption),
  `docreaders.raised()` the one rule for raised figures, used by every office reader and by `pdftables.page_text()`; NUL out in `doc_text()`.
- Numbers so far: 63 PDFs, 1,289 pages: 487 -> 497 tables, no word lost, CPU the same; raised figures: 222 office files, all raised
  figures seen; powers of ten in 10 papers against ar5iv: none missing.
