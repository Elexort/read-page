# One form for every document's tables

From a survey of the code at 74c2bb9 ("ran": shown by a small script).

- **A Markdown table with a rule under its head**: HTML (`mdtable.markdown()`), EPUB, ODF and RTF
  (`docreaders.md_table()`), PDF (`pdftables.gfm_table()`).
- **Bare `a | b` lines**: Word and PowerPoint (`office_fast()`), Excel (`_xlsx_lines()`), a machine's pandoc
  (`_clean_prose()`).

**What differs.** In the bare form a `|` inside a cell is not escaped; Word's rows stand apart by blank lines; Excel's
empty last cells vanish. A merged cell of Word is given once for each column it spans: a title over three columns
stands three times in its row, for python-docx repeats the cell in `row.cells` (ran on 2026-12-28; 0.5.4 too). The same
sheet as `.ods` is a table and as `.xlsx` is loose lines (ran). The form is documented (`references/documents.md`: "a
row's cells joined by ` | `"), a reason for it is not. A line break in a cell is a space since 0.5.5, but in a Word or
PowerPoint table of one column, which is a frame round a text (`office_row()`).

**The lead's proposal, to be discussed**: the Markdown table for Word and PowerPoint, and for Excel after the
measurement. Against it for Excel: a table's rows are all padded to the widest one, so a sheet with one wide row pays
in every row; a line over 1 998 characters is cut into pieces, which breaks the table; and Excel's rows are handed out
one by one, so that those before the time ran out stand.

**The measurement**: how a small model reads each form a table can take. Beside it an idea: a round of agent tasks on
documents nobody knows by heart.

**What moves**: four places to `docreaders.md_table()`, which wants all rows at once and gives None below two columns;
`references/documents.md`, `tests/formats.py`, the markers of rows lost in a cut file, `answer.table_tails()`. M.
Escaping `|` and giving a merged cell once can go first.
