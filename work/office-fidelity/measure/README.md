# The measurement of Office files, e-books and OpenDocument

`report.md`: what it found on read-page 0.5.5 before the mends. `files.tsv`: the 114 files, each with its address and licence.
The files, the pool they were drawn from and the outputs are kept outside git, in one folder, `O` below.

## The rule of choice (written before any file was read by either way)

- Kinds and numbers: docx 20, xlsx 18 + 3 sought for hidden sheets, pptx 15, epub, odt, ods, odp, rtf 8 each, doc, xls, ppt 6 each.
- The pool, `O/pool`: `collect.py` with seed 20261229 asks public catalogues for files of a format (Zenodo by language, figshare,
  data.gov.uk, govdata.de, open.canada.ca, HDX, data.gouv.fr, data.europa.eu by country, OAPEN); one file a dataset, up to 6 a source
  and kind, 8 KB-8 MB. `hunt.py` and `hunt_xlsx.py` sought files with comments, changes and hidden sheets.
- `draw.py` with the same seed: first the files that fill a quota of features (notes, tracked changes, text boxes, merged cells,
  hidden rows, formulas ...), then any; at most 3 of one publisher; not under 80 words, not over 400,000 cells.
- No file is swapped afterwards for what it showed.

## To repeat it

    python3 lo.py LIST O/lo                          # in a Linux with LibreOffice; LIST: id<TAB>kind<TAB>path
    python -X utf8 run.py O WAY SCRIPTS [KIND...]    # SCRIPTS: the scripts/ folder of the read-page to measure
    python -X utf8 score.py O before,after KIND      # a workbook: before:core,after:core (values before long rows are cut)
    python -X utf8 sum_text.py O KIND; python -X utf8 sum_sheets.py O KIND; python -X utf8 show.py O KIND
    python -X utf8 cut_rows.py O WAY SCRIPTS

`truth.py` is the parser of the truth and shares no code with read-page. `check/` compares automatic numbers and number formats with
LibreOffice's (`python -X utf8 check/n.py check O WAY`). `draw_unseen.py` drew the twenty files read once, at the end, into
`O/unseen`, a folder like `O`; `light.py O KIT` reads a folder with Firecrawl's library in read-page, and `ten.py O WAY` makes the
pairs of a blind reading.
