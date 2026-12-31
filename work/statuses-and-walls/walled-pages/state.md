# State: walled-pages

Scratch: the session's `scratchpad/walled-pages/` (W): `old/` = the tree before; `walls.py TREE OUT` reads the 42 (needs
`../browser-step/ds/1-0-0.csv`); `slash.py good|bad OUT`, `links.py`, `slashsum.py`; `scan3.py` counts comments on saved pages.

- [x] baseline of the 42, old code, 2026-12-31: 28 read, 13 shut (10-31 s), W/walls-old/rows.jsonl
- [x] part 2 measured. 351 good addresses of different hosts in their other form: a slash more is a 404 on 48 of 270 (all
  Wikimedia wikis, spiegel, yna, GitHub Pages...), a slash less a 404 on 1 of 81, a wall on PyPI alone. Failing ones (saved,
  and 2 500 links of saved pages): walls ~205, none opens by a slash but PyPI (three that seemed to opened by themselves the
  second time); 404: slash added 0 of ~85, slash taken 1 of ~45 (spiegel.de/abo/); 53 made-up ones: none, nothing spoilt.
  Decided: at a wall a slash is added, at a 404/410 it is taken away; the other two ways gain nothing and are not built.
- [x] all three parts are coded, with documents and checks (`tests/reading.py`: "a wall that nobody opens" and the two sections
  after it). Part 1: `wall_archive` in `read()`, `archive_answer(wall=True)`, `called_home()`, `asks_signin()`,
  `answer.copy_date()`; part 2: `fetch_other_form()`, `page_url`; part 3: `comments_left()`: 11 of 3 146 saved pages, all threads.
- [x] first run of the 14 shut ones, new code: 33 of 42 (308, 445, 663, 70, 87 from the archive); 601 `ok` with a shop's page of
  other goods; 972 refused, its copy is paywalled
- [ ] the whole 42 with the new code: W/walls-new/rows.jsonl (running); seconds before and after for the report
- [ ] suites (`W/suites.sh NAME...`, logs W/t-NAME.log): reading, statuses, sources, contract, security, fixes, mcp_smoke, props
- [ ] 20 ordinary pages old/new with --allow-external; three Reddit threads, spaced out
- [ ] review by a separate Opus agent (high), mend; merge dev; report.md (under 80 lines)
- One thing is told to the lead in the last message alone (see the summary of the talk)
- Decided by myself: the archive's bound at a wall stays 20 s, started with the readers
