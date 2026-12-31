# State of the last mends

- Written, each with its checks: 1 (archive under `--force-external`), 2 (`blockrule.restore()`), 3 (`pdftables.raised_spans()`,
  and `docreaders.up()` for `measures.2 [Note]`), 4 (the old note goes), 5 (`of_archive()`). The words and the registry's rows too.
- Not run yet, waiting for the lead's "go on": the suites, the lint of vermin, and the measurements.
- The measurements' scripts are in the scratch folder, `last-mends/`: `stage_a.py ROOT OUT K N DIR...` (what `restore()` is given,
  for the saved pages), `stage_b.py ROOT 3c01f4f DATA OUT` (old against new), `pdfs.py ROOT 3c01f4f FILES...` (the lines that change).
- The figure for mend 2, named beforehand: of the blocks put back (prose, code, table, figure), those whose neighbour before or
  after in the text is not the one page.md has ("one neighbour wrong"), and beside it "both wrong".
- To report, not mended: FDA's raised letters after a word ("Na=21669", "Timec"): a rule with a check of its own; `files.raw` cannot name
  the archive's file in a line or two (`archived_text()` gives no path); `STATE.md` still says that no secret address goes to the archive.
- Then: the review (`general-purpose`, Opus, high; the brief and `git diff 3c01f4f..`), the report.
