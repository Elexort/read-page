# Documents: how the skill reads them

Read this before changing how a document is recognised or converted: PDF and its tables, the office readers, the skill's
own readers, archives, a document's pictures, Google's export. What a user sees of it is in `references/documents.md`,
OCR in `docs/ocr.md`, how a step's time bound is sized in `docs/deadline.md`.

## Which code reads what

`detect_kind()` and `zip_subtype()` in `scripts/readpage.py` name the kind, `doc_text()` picks the converter. A file of
this machine (`read_local_file()`) takes the same converters. A new format: `docs/adding.md`.

- PDF: PyMuPDF, else `pdftotext`.
- DOCX, PPTX, XLSX: `scripts/officexml.py`, called by `docreaders.read()` and started by `office_doc()`. Their tables come
  as lines of cells joined by ` | ` (`officexml.row_line()`), but for a Word or PowerPoint table of one column, which is a
  frame round a text and keeps its paragraphs; the other readers' come as Markdown tables (`ROADMAP.md`, table-form).
- EPUB, ODT, ODS, ODP, RTF: `scripts/docreaders.py`, started by `own_doc()`.
- A plain ZIP: `zip_text()`, its members through the same converters, one level deep.
- An office file these get no text from: a machine's own pandoc (`clean_pandoc()`), then its markitdown.

A document's address that answers with a short page and a script is loaded in the browser first (`browser_step()`,
`docs/fetching.md`). A step meant for a person (a challenge to solve, a form, a click) is not taken.

## PDF

A PDF's pages pass, in this order: PyMuPDF's text; the tables (`pdf_tables()`) or, with `--alternate`, pymupdf4llm's
Markdown (`pdf_markdown()`, same model processes); scans and broken text layers (`pdf_scans()`, `docs/ocr.md`); the
page markers (`pdf_join()`).

The marker `[page · 12]` has its shape in four places that change together: `pdf_join()`, `PDF_PAGE_MARK` (the word
counts leave it out), `answer.PAGE_MARK` (the outline) and `answer.ELEMENT`.

A PDF that is not whole: `pdf_broke()`, `pdf_advice()`. One cut in transit is not read (`cut_transfer()`).

## A PDF's tables

`pdf_tables()` chooses the pages and runs `scripts/pdftables.py`, one process or more. How many: by the CPUs
(`tables_cpus()`) and the memory (`tables_fit()`, `scripts/hostmem.py`), all reads of the machine counted together
(`tables_note()`). No other pool is counted: a second heavy one needs one count with it. A table is built in
`pdftables.page_tables()`: the model gives its box and grid, PyMuPDF its words.

A caption mends what the model takes wrongly (`pdftables.captioned()`): a table it saw as a part of the chart under it, or
not at all, is found by its caption and the rulings with the same ends; a box with a caption inside it is two tables. The
grid of such a box comes from the model's own part for grids (`model_grid()`), reached inside pymupdf.layout 1.28: when
that pin moves, `tests/formats.py` fails if the part is no longer there (under a Python that has pymupdf4llm: CI's has
not). A table without rulings is not looked for.

### Judging a change of the tables

- The corpus: 94 tables of 9 arXiv papers whose cells are known from their HTML on ar5iv (889 rows), and 17 tables
  printed to PDF from HTML (250 rows). No script in `tools/` scores it.
- The score: the rows that come out as a table row with each cell its own, with no time limit (`--download`), a raised
  figure's `^` left out of the comparison. It stands at 75 % of the papers' rows and 99 % of the printed ones.
- Count the words lost or added too, against PyMuPDF's text (`READ_PAGE_SKIP=tables`), and the captions kept.
- Not the rows whose cells stand in order on one line: a method that glues words together scores high on that.
- The other methods tried and their scores: the comment above `PDF_TABLES_SECONDS`.

## Raised figures

10⁶ read as text is 106. A figure that a file raises gets `^` where it would join a number (`10^6`) or stands after a word
as a note's number (`England^1`), and none where a line is usually written without (`km2`, `1st`, `x2`). A raised letter
gets it at a number or a bracket (`2^n`, `10^(i+1)`, a table's note at `35.8^a`), but not where it may be an ordinal (`2e`).

- The rule is one function, `docreaders.raised()`. A reader marks what the file raises with `docreaders.up()`, and
  `docreaders.read()` settles the marks once the text is whole, for the rule looks at what stands on both sides. A new
  reader does the same; a web page's `<sup>` does not go through it yet.
- A PDF says it only by its look: MuPDF's flag on a span, taken where the span is also smaller than its line
  (`pdftables.raised_lines()`), for the flag alone is set on whole lines of formulas. MuPDF sets the flag on lines that
  run from left to right alone; on one that runs exactly up, down or right to left `raised_spans()` takes MuPDF's own measure. In six arXiv papers no
  power of a number that ar5iv's HTML has is missed; what the PDFs have beside them are the axes of figures. The page's text and its look are walked line by line together
  (`write_raised()`): the digits alone stand in many places.
- Not looked at: a Word run raised by `w:position`, an Excel cell whose whole font is raised, a CSS class of an EPUB,
  a `<sup>` inside code, and `--alternate`, whose Markdown is pymupdf4llm's own.

## A NUL in a text

A PDF's glyph with no letter (TeX's large signs) comes from PyMuPDF as NUL, and grep takes a file with one for a binary
one. `doc_text()` takes them out for every kind of document.

## A PDF read window by window: turned down

Not: laying out only the pages an answer prints, the rest as later answers reach them. Lines of `content.md` then move
after the first answer, so an outline's numbers stop being true, and a read to the end took 2 to 4 times as long. The
code is the branch `keep/window-hybrid-base`. A form that moves no line is a hypothesis (`ROADMAP.md`,
check-hypotheses).

## The skill's own readers: Office, EPUB, ODT, ODS, ODP, RTF

The files are strangers'. `scripts/docreaders.py` and `scripts/officexml.py` run in a process of their own with the
standard library alone, and what they build is held by the caps at their tops: keep a new reader or part inside both.

- **A number of a sheet**: `officexml.number_format()` knows the plain shapes of a format, and gives None for any other:
  the cell then shows its stored value, for a wrong number is worse than an ugly one. A new shape is taken only when its
  results agree with LibreOffice's CSV export "as shown". A date is written as ISO writes it, whatever the file's form.
- **A number of a list**: `officexml.Numbers` counts as Word does, `Deck.marked()` as PowerPoint does. A kind of number not
  known gives none and is counted in the note. A new rule is taken only when LibreOffice's text export of a file made for it
  gives the same (its PDF for text boxes and notes, which the text lacks). Where it differs the standard stands (ISO 29500)
  for a level with `lvlRestart` and for a sub-level's `startOverride`, used each time the level starts anew. Two more
  differences: LibreOffice counts deleted and hidden paragraphs, and does not count an empty item that carries a section break.
- **A part's relations** come from `Package.rels()` alone; the main part is the one the package names, not a fixed path.

## Why no markitdown and no pandoc

`--setup` installs neither; a machine's own is a last resort.

- Not markitdown: it brings heavy packages for what the office readers and youtube-transcript-api do as well.
- Not pandoc for EPUB, ODT and RTF: 226 MB on disk, and on 52 files the skill's readers lost nothing it kept, and kept
  the endnotes, headings, tables and non-Latin RTF it lost.

## An archive cut, damaged, or no ZIP

`zip_whole()` reads an archive that does not open from its members' own headers (`zip_salvage()`); `zip_mend()` takes
one whose members do not all unpack, `_by_headers()` one whose offsets are wrong. The status and advice come from
`zip_reason()` and `zip_advice()`. What a cut lost is marked in two places: `officexml.Book` for a workbook
(`office_doc()` hands it what `zip_salvage()` found lost), `docreaders._cut_lost()` for an ODS.

Windows' own zipper and many Chinese tools write member names in the machine's code page with no UTF-8 flag. Code that
shows or matches a member's name calls `docreaders.fix_zip_names()` first (`zip_salvage()`: `zip_name()`).

## A document's pictures

A reader writes `![alt](path in the archive)` where a picture stands. `zip_images()` (RTF: `rtf_images()`) puts the
files into `img/`, and `doc_pictures()` turns those names into markers. Their order: `docx_image_order()`,
`epub_image_order()`.

## Google Docs, Sheets, Slides

The `/edit` page is a JavaScript shell, so `read()` fetches the export instead (`google_export()`), and the page itself
only where the export fails. The export addresses for users: `references/endpoints.md`.
