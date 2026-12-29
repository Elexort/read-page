# State: office-fidelity

- Corpus (files, pool, LibreOffice's exports, outputs `out/WAY/ID`): the corpus folder outside git that the lead named, `office/`; copied 2026-12-29. `O` below.
- `measure/`: scripts and list to repeat the measurement (this machine's paths are arguments).

## Decisions
- Word gets a reader of its own XML (stdlib, in the readers' child process, bounds of docreaders) already in portion B, where its links, notes and charts are done; C adds headings, lists, numbers to it. No throwaway code beside python-docx.
- New module `scripts/officexml.py` (stdlib): Word, PowerPoint, Excel from their XML, charts, number formats; called by `docreaders.read()` in the readers' child process. Tell the lead in the report (ARCHITECTURE.md's table; item `skill-folder`). `office_fast()` stays the tests' entry.
- XLSX: own expat reader in place of openpyxl (hidden rows, comments, links would need a second pass otherwise). First compare: time, and every value equal to openpyxl's on the whole pool; keep what cut/salvaged workbooks say, the WIDTH join, time-out notes. If it is bad: openpyxl + a cache of formatters by `cell._style_id`.
- XLSX hidden rows and columns come with that reader, so in B, not A (say so in the report): a marker before each hidden run (up to 100 a sheet, else one at the heading), hidden columns by letters at the heading.
- The embedded files' marker of row 10 comes with B's Word reader too. DOCX links, notes `[^n]`, charts, SmartArt in B; headings, lists, numbers, merged cells (18), alt text (21) in C. No bold or italic.
- `|` in a cell is `\|`; a row starting with `#` is escaped. Number formats: plain shapes only, else the stored value; ISO dates.

## Where it stands
- [x] stage 0: measure/ + baseline `before` (56a45ec) for all kinds
- [ ] A: code and tests done, suites docreaders 172 ok, formats green; docs edited; left: README, docs/documents.md, `after-a` pass, lint, commit
- [ ] B: officexml.py begun (number formats, Book); Word, Deck not written; not wired into `office_fast`
- [ ] C  [ ] twenty unseen files  [ ] report
- Owed: index in the corpus folder; adapt check/n.py, check/odd.py, ten.py, marks.py to the final code.

## Added by the lead on 2026-12-29 (after the brief): the blind reading at the very end
- Once, with the finished code, on the twenty files nobody has looked at (the same twenty): pairs of our text and `light` (Firecrawl's `anydoc`, run as `run_ways.py` of `M` does; kit copied to `O/kit/joined`), order random, names hidden, judged by `reader` agents (Sonnet, medium, 4-5 pairs each) who may say "no difference"; the task worded as for `ten.py` (`reading-1.md`, `reading-2.md` of `M`), neutrally. The files are drawn before anyone knows how either way reads them.
- The bar: ours chosen no less often than theirs, and no text of ours lacks something of weight that theirs has. (0.5.5 on ten files: 5 : 4 : 1.)
- Where theirs is chosen: check the reason in the file itself, list it in the report with the smallest mend. "Slight" or "no difference" is no reason to change anything.
- What the improvements are for first of all (the developer): not worse than Firecrawl before independent judges, and better in what is really better, not merely different.
