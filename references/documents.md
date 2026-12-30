# Documents: PDF, office files, e-books, archives

What the skill reads of each kind of document, what the answer says about it, and what gets the rest when part of a
document is missing. A video is in [video.md](video.md); the answer's files, statuses and markers in general are in
[answer.md](answer.md).

## How a document is recognised

The bytes decide first (`%PDF`, `PK`, `{\rtf`), then `Content-Type`, then the address's extension: the extension
alone is never trusted. An archive names its own kind in its `mimetype` member: `application/epub+zip` is an EPUB,
`application/vnd.oasis.opendocument.text` an ODT.

**A file on this machine** goes through the same readers. The CLI takes a path or a `file://` URL, and nothing goes
to the network: no reader, archive, browser or picture download. The file is copied, never moved. Over MCP only a
page's own file in its folder of the cache is read, checked after links are resolved.

**A document behind a browser step.** Some document addresses answer first with a page that a browser passes before
the file: PMC's supplementary PDFs answer "Preparing to download ...", a proof of work the page's script solves
before it sets a cookie and loads the PDF. The skill's browser takes such a page, the server is asked again with the
cookies it set, and the document is read; `signals.browser_step` says what the page said. A step that needs a
person - a challenge to solve, a click, a form - is not such a page: it stays what it is.

## What is read of each kind

| Kind | Read by | What the text holds |
|---|---|---|
| PDF with a text layer | `pymupdf`, else `pdftotext` | the text layer, each page's start marked; tables as Markdown ([PDF](#pdf)) |
| PDF, scanned | OCR | the first three pages ([Scanned pages and OCR](#scanned-pages-and-ocr)) |
| DOCX, PPTX, XLSX | the skill's own readers, nothing to install | the document in its own order, its links, notes and charts' figures, numbers as the cells show them ([Office files](#office-files-docx-pptx-xlsx)) |
| EPUB, ODT, ODS, ODP, RTF | the skill's own readers, nothing to install | headings, lists, tables, notes ([below](#epub-odt-ods-odp-rtf-the-skills-own-readers)) |
| a plain ZIP | the skill | its list of files, then the text of up to 30 of them ([Archives](#archives)) |
| an archive cut, damaged, or no ZIP | the skill | what its whole members hold; what was lost, said where it was lost |
| Google Docs, Sheets, Slides | their export as DOCX, XLSX, PPTX | as those ([Google](#google-docs-sheets-slides)) |

What the document raises is told from what it stands at: `10^6` for 10⁶, `2^n`, `England^1` for a note's number; a unit's or
a letter's power and an ordinal are as they are typed, `km2`, `x2`, `1st`. A lowered one is not told (`CO2`).
Tables survive in every kind; a page's layout does not. A document's pictures stand as markers
([Pictures inside a document](#pictures-inside-a-document)).

## PDF

- **What made the text.** The header names it: `document (pymupdf)` for the text layer (about 0.02 s a page),
  `document (pymupdf4llm)` for `--alternate`, `document (pdftotext)`, and `+ OCR` where some pages are OCR's reading.
  `content.converter` holds the same name.
- **Pages.** Each page's start is marked where it starts, `[page · 12]`, or `[page · printed iv · 4]` where the
  page's own number (its label) is another; a PDF of one page has none. The markers are in the grammar of the text's
  other markers, so a page the advice names can be found and a figure's page cited.
- **A long PDF with no headings.** The outline names each block by its page and its first words past its running
  header (a line that three pages or more start or end with).
- **The text layer is an approximation**: ligatures and hyphenation break exact quotes ([Exact quotes](#exact-quotes)).
  A page whose text layer is no text is said so ([below](#a-text-pdfs-scanned-pages-and-a-text-layer-that-is-no-text)).
- **A PDF that does not open whole** is `signals.broken_pdf`: `cut` when it ends without its `%%EOF` in its last
  1 KB, `damaged` when it ends so and no page of it opens. The pages that open are read and the answer says the rest
  is missing; `advice` says what gets the rest: a whole copy of a file on this machine, or `--refresh` for a server's
  (the same bytes come back while the server's copy is cut). A PDF with no page that opens is `error`.
- **A PDF cut in transit is not read**: a PDF needs its last bytes. It is `too_large` when it was still arriving as
  its time ran out (`--download` takes it whole), and `error` when the server stopped sending or the connection broke
  (try again; `--download` waits as long as the server takes). An archive cut in transit is read
  ([below](#an-archive-cut-damaged-or-no-zip)).

### A PDF's tables

Where `--setup` installed `pymupdf4llm` and its layout model, a PDF's tables are laid out on every read: a table
stands as a Markdown table where it is on the page, and the rest of the page is `pymupdf`'s text. Without the model
a table comes out one cell a line. `READ_PAGE_SKIP=tables` turns the step off.

- **Which pages.** Those that look like they hold a table: a caption line (Table 3, TABLE IV, Таблица 2), twelve
  lines that are one number each, or eight rulings.
- **Which tables.** A table is put in only when its cells hold exactly the page's words - a check against a word
  lost or put in twice, not against a word in the wrong cell. A table whose box runs through a word of the page is
  left as text. A table the model does not see is found by its caption and its rulings, where it has them. A value over its share ("1 234" over "(12%)") is one row; two numbers under one name ("27.3 (0.4)"
  under "BLEU") stay one cell.
- **How well.** Of 94 tables in 9 arXiv papers, 75 % of the rows came out as a table row with each cell its own; of
  17 tables printed to PDF from web pages, 99 %. `pymupdf`'s text alone: none.
- **Time.** One time a read for all its PDFs (the PDF itself, the PDFs of a ZIP, an archived copy): 10 s of the
  model's own work, longer on a machine where other work slows it, within the read's deadline. On a quiet machine a
  paper's 30 pages of tables took 8.5 s.
- **Pages not laid out** are named in `signals.tables.left` (by file for the PDFs of a ZIP) and in `advice`, as
  ranges ("28-600"), with `--download`, which has no time limit and lays them all out. A page of over 8 000 vector
  paths or 2 000 words in one block of text is not asked in a read's time: `signals.tables.heavy`. A slow page those
  counts miss is stopped when the time is up, and the read keeps its deadline.
- **`signals.tables.error`** says why the model did not work (pymupdf4llm does not import without onnxruntime), and
  the pages after it stopped are named too.

### `--alternate` on a PDF

`pymupdf4llm`'s Markdown of the document when it is installed: headings, and the tables in its own way, within the
read's time - in calls of ten pages at most, so the time's end costs one small call (`--download`: one call). It
costs 0.2-0.5 s a page; on five PDFs it gave 9 to 145 headings where the text layer has none, and the same words
within 4 % (a tax form's 14 % more).

- The pages no call reached, and a page too heavy for a read's time, stay `pymupdf`'s text, named in
  `signals.tables.left` and the advice (`--download` lays out every page), also when no page at all came as
  Markdown.
- When the model cannot run (pymupdf4llm does not import without onnxruntime), `--alternate` is `pymupdf`'s text,
  and says so.
- The text layer is judged first: a scan goes to OCR with the flag as without it. The Markdown is taken only when it
  kept half of the document's words.

## Office files: DOCX, PPTX, XLSX

Read with Python's standard library alone, in a process of their own: nothing to install. A `.docm`, `.dotx`, `.ppsx` or
`.potx` file and a Strict OOXML package are read as the plain kind. A part that breaks is named and the rest is read; a
reader that breaks gives the plain text. When there is no text at all, a machine's own `pandoc`, then its `markitdown`,
are tried; `--setup` installs neither.

- **What the file hides or leaves open is told.** A hidden sheet is read and marked at its heading, `[sheet · hidden in
  the file · Draft]`; so are a hidden slide, `[slide · hidden in the file · 3]`, hidden columns at their sheet's heading,
  `[columns · hidden in the file · C-D · Data]`, and hidden rows where they stand, `[rows · hidden in the file · the next
  2 · Data]` (in a sheet with more than 100 such places once, at its heading). The reviewers' comments of a DOCX or a PPTX
  and a DOCX's hidden words are left out, its tracked changes read as accepted; the answer's `document:` line counts them.
- **A link** outside the file is `[its words](address)`; where the words are the address, the words alone.
- **A chart** is the table of figures stored with it: `[chart · its stored figures · axes: Year, % · its title]`, then a
  row for each category, the names of the series at the head. A DOCX has it after its paragraph, a PPTX where the slide has it; an XLSX's charts are
  left out, for their figures are its cells. A chart gives 200 rows, a note says how many more there are. One with no
  figures in the file is `[chart · not read · its title]`. A SmartArt diagram is the list of its texts.
- **A file inside the file** (an attached PDF, a workbook) is named, not read: `[file · not read · Excel.Sheet.12 ·
  ppt/embeddings/book.xlsx]`.
- **The old formats** (`.doc`, `.xls`, `.ppt`) are named, not read: the answer is `empty`, and `advice` says what a copy
  has to be saved as.
- **Headings, lists and the numbers a program counts by itself.** A paragraph in a style of the outline (`Heading 2`, `Title`,
  one of the author's own with a level) is a heading, with its number: `## 2.1 Scope`; a full sentence over 120 characters, a
  contract's clause, stays a paragraph with its number. A list is a nested Markdown list with the numbers the document shows:
  `1.` as they are, any other at the head of a bullet's text, `- (a) the tenant`. A cell of several items has them on its
  line, each after `•` or its number. A
  number of a kind not known here (ordinals, words, other scripts) is left out (a bullet stands for it) and counted on the `document:` line.
  A deck's list items stand the same way.
- **DOCX**: the document in its own order, with its tables, the text of its content controls (forms, templates) and
  of a text box after its anchor; the text and formulas inside a hyperlink, a tracked insertion, a smart tag, a field
  or a content control (a tracked deletion stays out); a footnote or an endnote is `[^1]` where it is called and `[^1]:
  its text` after the text, numbered in the order of the calls. A form's box is ☒ or ☐. A formula
  is one line in backticks where it stands, a group of more than one character in parentheses, as an ODT's formula is:
  `(a+b)/(c−d)`, `e^(−x^2)`, `C_(ij)`, `√(x+1)`, `root(3, x)`, `∑_(i=1)^n x_i`, `[a, b; c, d]`, `x̂`,
  `lim_(n→∞) a_n`.
- **PPTX**: `## Slide N: its title`, then its shapes' text (not the slide's number), its groups and tables, its pictures where the slide has them, and
  `notes: ` with the speaker notes.
- **What the file names and does not hold**, or what is broken in it, is marked in its place: `[slide · not read · 3]`,
  `[sheet · not read · Data]`, `[rows · not read · 55-? · Data]`.
- **XLSX**: each sheet `## its name`, then its rows, a row's cells joined by ` | `, its trailing empty cells and empty
  rows left out. A number is as its cell shows it (`3.3%`, `1,234.50`, `(12)`), a date as `2021-01-31`, a time as `18:00`; under a
  format of an uncommon shape (fractions, conditions of its own) it is the stored number. A cell's comment is a
  note of its cell, `1997 [^1]` in the cell and `[^1]: its text` after the sheet's rows. A formula is its stored result, and
  one with none is empty and counted. A row's cells past 1 024 columns are joined to its last, and `signals.document_note` counts those rows. The
  sheets have the converter's 10 s (none with `--download`): where the time runs out, the note names the sheet and the
  row, and what came before stands.

In a table of any of the three a row is one line: a line break inside a cell is a space, a `|` of its own is `\|`, and a
merged cell's text stands once, the places it covers empty. A Word or PowerPoint table of one column, which is a frame
round a text, keeps its paragraphs. A row among others that is too long for a line goes on in the next, `[row · goes on from column 41]`.

Not read: headers and footers, a page's layout, colours, bold and italic.

## EPUB, ODT, ODS, ODP, RTF: the skill's own readers

Read with Python's standard library alone, in a process of their own: nothing to install. A part or an element that
breaks is named and the rest is read; a reader that breaks gives the plain text, its paragraphs in order. The
document's own text is escaped for Markdown.

- **EPUB**: the spine in order through the package document; the navigation document and a `<nav>` table of
  contents left out. Headings, nested lists, tables with merged cells, emphasis, outside links, code with its
  language, pictures as markers where they stand (an SVG `<image>` too), MathML's alt text, ruby; a note as
  `[^n]: text` where the book keeps it.
- **ODT**: headings, lists numbered as their style says, tables with covered cells and repeats, notes at the end,
  pictures with their `svg:title`, a text box's paragraphs after its frame, a formula's StarMath source. Tracked
  deletions and comments are left out.
- **ODS**: each sheet `## its name`, then its shapes (a text box's paragraphs and lists, a shape's text, a picture's
  marker, whether on its page or anchored to a cell), then its table, rows and cells repeated as the sheet says,
  then each cell comment as a note of its cell (`1997 [^1]` in the cell, `[^1]: its text` after the table, its author
  and date left out). Empty rows and empty sheets are left out, and so is an external link's cache - the hidden copy
  of another file's sheet that LibreOffice and Excel keep for a formula (`table:table-source`), which no one opening
  the workbook sees. A linked sheet that is shown, and a hidden sheet of the workbook's own, are read; at its heading
  a hidden sheet is marked `[sheet · hidden in the file · Draft]`, hidden rows and columns that hold text
  `[rows · hidden in the file · 14-32, 40 · Data]`, `[columns · hidden in the file · C · Data]`. Charts are left out:
  their data are the cells.
- **ODP**: `## Slide N: its title` (a hidden slide marked under it), then its frames' text, lists, tables and pictures in order, a shape's and a group's text,
  then `notes: ` and its speaker notes.
- **RTF**: headings (by the style sheet and the outline level, a numbered one with its number), nested lists, tables
  on their columns, footnotes, hyperlinks, the text in its font's code page (Greek, Hebrew, Chinese, Russian); hidden
  text and headers are left out. A picture in PNG or JPEG is written to `img/` and stands as its marker where it
  stood, its alt text the one Word gave it. A WMF, EMF or PICT picture, which no browser or model shows, is named in
  its place: `[a picture in WMF, not shown]`. An RTF inside an archive keeps its pictures passed over. Random bytes
  after `{\rtf1` are "not text".

### Their limits

| What | Limit |
|---|---|
| one part of an archive, unpacked | 32 MB |
| a spreadsheet's `content.xml` | 512 MB, read as it unpacks, a row at a time; an XLSX's sheet 1 GB, its strings 256 MB |
| a text's or a presentation's `content.xml`, a PPTX's slide | 32 MB; a DOCX's `document.xml` 64 MB |
| an archive, all its parts | 128 MB |
| an RTF | 128 MB; its pictures 1 000, 32 MB each, 128 MB in all |
| one table's grid | 250 000 cells, spans and repeats included; a text's table 20 000 rows |
| all of a document's tables | 1 000 000 cells |
| the text of an XLSX | 128 MB |
| an ODS sheet | 2 000 000 cells it stores, a workbook 4 000 000; what repeats copy, 250 000 a sheet and 1 000 000 a workbook |
| a row | 1 024 columns: the cells past it are joined to its last |
| the text of a table's cells | 32 MB a table, 128 MB a document, a repeated cell counted as often as it repeats |
| a tag | 8 KB |
| nesting | 100 deep; deeper is read as text |
| time | 10 s for all the read's documents but PDF together; none with `--download` |
| memory | 2 GB, where the OS holds a process to it: Linux and Windows, not macOS |

What a limit cuts is said in `signals.document_note`, the answer's `document:` line: a table cut at its caps, a part
not unpacked, the time run out. A reader out of memory says "it ran out of memory" and gives the plain text.

## Pictures inside a document

- A document's pictures (DOCX, PPTX, EPUB, ODT, ODS, ODP, RTF) are written to `img/` and stand as markers where the
  document has them. One in a format that no browser or model shows (EMF, WMF, SVGZ ...) has a marker that says so. A
  picture the text does not place is listed after the text (`images[].in`: `list`), in the
  document's order: a DOCX's by `document.xml`, an EPUB's by its spine.
- That order is a step of the read: 10 s at most, less near the deadline. With no time left there is no order
  (`signals.images_ordered` unset), not a guess.
- An archive unpacks 250 MB of pictures in all, every byte read counting, kept or not. A copy of a picture (the same
  declared size and CRC) is read once, and a picture of 2 x 2 pixels or less is dropped.
- A picture left out keeps a marker: a copy's is its picture's marker; one over the size limit or one that does not
  unpack is a marker that says so; and so is a picture the text names that the document does not hold
  (`not in the document`), numbered after the others. Its address is its name inside the document, never asked of a
  server. A tracking pixel's link goes.

## Archives

### A plain ZIP

Its files are listed, then the text of up to 30 of them: text files as they are, documents (PDF, DOCX, XLSX, PPTX,
EPUB, ODT, RTF) through the readers above, one level deep. A member is read up to 20 MB, 60 MB in all. What is not read
is said: a line below the list counts the files past the 30; a member that is too large, does not unpack or is an
archive itself says so under its name; what a document's reader left out stands below the document's text. A PDF inside an archive is not read by OCR: its scanned pages are named. Its
tables are laid out, and named by file in `signals.tables.files`.

### A member's name

A name the archive marks as UTF-8 is read so. Any other is read in the code page that reads the archive's names as
names (Windows' own zipper writes the machine's code page, and so do many Chinese tools): UTF-8, Shift-JIS, the
machine's CJK and OEM code pages, CP437, CP866 (Cyrillic), CP737 (Greek), GBK, Big5, Korean. ASCII names and a CP437
name of accented letters (`Größe`) stay as they are. What the bytes cannot tell:

- without its code page on the machine, a Korean name of Hangul alone reads as GBK;
- a Shift-JIS name of kanji alone whose CP437 reading is Latin letters stays CP437 (`仕様書`);
- on a CJK machine, a Latin name whose accented letter and the letter after it make one character of the machine's
  code page is read in that code page (`Öl.txt`).

### An archive cut, damaged, or no ZIP

An archive that does not open whole - its table of contents, at its end, cut off or damaged - is read member by
member from the members' own headers, and its whole members are read as any archive's. An office file (DOCX, XLSX,
PPTX) or an OpenDocument file is made to hold together from the parts it has. An office file whose members do not all
unpack (a CRC that does not match) is read from the ones that do. An archive cut in transit is read from the members
that arrived whole; its advice says the transfer was cut: `--refresh` tries again, `--download` waits as long as the
server takes.

- **The member the cut fell in** is read as far as it arrived where a reader can take one in part: an OpenDocument
  file's `content.xml` (its sheets, rows and paragraphs up to the cut), a workbook's sheet (up to its last whole row)
  and its shared strings (up to the last whole entry). A workbook's text is in its shared strings, which Excel writes
  after its sheets: a cell whose string did not arrive reads `[lost]`, its number beside it stands, and the advice and
  `signals.broken_archive.lost_strings` say how many cells.
- **What the cut took is said where it took it.** A sheet cut short ends with `[rows · lost in the cut · 54-78954 ·
  Third]` after its last row that arrived: its first lost row, then its last by the sheet's extent (`54-?` where the
  sheet names none). A sheet the cut took whole stands where it would, `[sheet · lost in the cut · Fourth]`; without
  the workbook's list of sheets (`workbook.xml` and its relationships) no lost sheet is named.
- **An ODS cut in its `content.xml`** ends the sheet it was cut in with `[rows · lost in the cut · 54-? · Third]`, and
  names the sheets after it from `settings.xml` when that arrived (LibreOffice writes it first). These markers stand
  after the last sheet that arrived and claim no order among themselves: when more than one sheet is lost, each says
  so, `[sheet · lost in the cut · order unknown · Apple]`. Without `settings.xml` the lost sheets are counted from
  `meta.xml` (`the sheet 4 of 7`). 50 are named at most, then `[sheet · lost in the cut · N more]`. An ODS written by
  Excel has neither before its `content.xml`, so its lost sheets go unnamed.
- **A file whose name or type says ZIP and whose bytes do not** is named for what it is: a Word, Excel or PowerPoint
  97-2003 file, a password-protected Office file, gzip, 7-Zip, RAR, a picture, a program, text (its text is the
  answer), or data of no known type.

`signals.broken_archive` holds `how` (cut, damaged, not a ZIP), `what` it is when it is no ZIP, the members found,
those whole, and those not whole with why; `all_members` when every member was looked at (a file cut or damaged in its
table of contents alone: with no member in `not_whole`, it is all there); `partial`, the member read as far as it
arrived; `lost_strings`.

**Its status.** A cut or damaged archive whose whole members hold under 40 words of their own is `error` - or
`too_large`, when it was still arriving as its time ran out: `--download` has no deadline. More is `ok`. The
skill's markers, a picture's marker and the list of pictures are not the document's words. The advice says
how much was read - or that the whole members gave no text - and what gets the rest: a whole copy of a file on this
machine; `--refresh` for a server's (the same bytes come back while the server's copy is cut); nothing when only its
table of contents is cut or damaged. No machine's `pandoc` or `markitdown` is asked: they read an archive as
Python's `zipfile` does.

**Its limits.** A member is read up to 32 MB, all of them up to 128 MB, 10 000 members at most (folder entries
count), and every byte unpacked to judge them counts, kept or not, up to 256 MB an archive.

## Google Docs, Sheets, Slides

A Google document, spreadsheet or presentation (`docs.google.com`, `drive.google.com`) is read through its export,
as DOCX, XLSX or PPTX with its pictures ([endpoints.md](endpoints.md) has the addresses). Its `/edit` page is a
JavaScript shell with no text, so the skill rewrites the address before it fetches, and reads the page itself only
when the export answers with HTML or an error. A bounce to `accounts.google.com` from both means the document is
private: that is `login_required`, not a broken export.

## Scanned pages and OCR

OCR is on when `tesserocr` (which `--setup` installs, tesseract inside) or the `tesseract` command is there.
It reads a scanned PDF, a text PDF's pages that hold no text of their own, and a picture when asked (`--ocr N`,
[answer.md](answer.md)). A page is rendered at 150 dpi (about 33 ms and 18 KB a page; a page that would be over
25 million pixels gets fewer dots an inch, an A0 drawing 127), and the rendered pages are in `files.pages`: a model
that can look reads them more accurately than OCR does.

### A scanned PDF

A PDF with no text layer reports `missing: text layer`, so the caller knows why. With OCR its first three pages are
read side by side, each under `[page · recognized by OCR, may be misread · N]`: the engine is `document:ocr`,
`signals.ocr_pages` counts the pages, and `missing:` says the text comes from OCR of the first pages. Without OCR,
`missing:` names the fix, and `files.pages` holds the rendered pages. A scan of more than three pages says how many it
has: `document: a scan of 24 pages: the text is that of its first 3, the others are not recognized here`.

OCR has 30 s for its pages together, within the read's deadline. A page that did not finish is named
(`signals.ocr_timeouts`, and `signals.partial`); the other pages are kept.

### A text PDF's scanned pages, and a text layer that is no text

Each page of a text PDF is looked at.

- **A scanned page**: its own text is under 200 characters (a stamp, a page number, the running header), and a
  picture of the page covers much of it at a scan's resolution. A design's backdrop, a paper's figure and a slide's
  title over its photo are not scans.
- **A text layer that is no text**: a font with no map from its codes to Unicode, which shows in the characters -
  unmapped glyphs, punctuation in the order the glyphs were first used (`!"#$%&'()`), a legacy code page read as
  WinAnsi (`Ïîñòàíîâëåíèå`), letters at the wrong codes, glyph numbers read as letters.

A legacy code page is decoded again where the decoding is sure of it, the exact repair:
`[page · its text layer read again as windows-1251 · 7]`. The first three of the other pages - scans and broken
layers together, in page order - are read by OCR side by side, and a page's reading stands where the page does when
it has 10 words or more (a scan's: also twice its own text's words; a broken page's: no garble of its own):

```
[page · recognized by OCR, may be misread · 22]
[page · its text layer unreadable; recognized by OCR, may be misread · 2]
```

The rest are named, in their markers, in `signals.scanned_pages`, `signals.broken_text` and the advice:

```
[page · a scan, not recognized · 25]
[page · its text layer unreadable, not recognized · 9]        its layer's text under it
```

A scanned page on which OCR found next to nothing (a photo) stays as it is. The pictures of the pages OCR read are in
`files.pages`. A PDF inside an archive is not read by OCR: its pages are named.

### The language packs

`--setup` fetches, from tessdata_fast:

- `eng rus chi_sim chi_tra jpn kor deu fra spa por`, the ten languages with the most web text, and `ara ell tha heb`,
  four scripts English reads as nothing (27.4 MiB);
- the vertical packs of Chinese, Japanese and Korean and Fraktur's, `jpn_vert chi_tra_vert chi_sim_vert kor_vert frk`
  (13.7 MiB);
- the packs of the user's own languages (`READ_PAGE_LANG`, else the system's list; at most three);
- `osd`, tesseract's own detection of a page's script and orientation (10.1 MiB).

`readpage.py --setup --ocr-langs eng+hin` names more, kept for the next `--setup`.

**How a scanned page's packs are chosen.** tesseract's OSD names the page's script, and the page is read with that
script's pack: `chi_sim`, `chi_tra`, `jpn` and `frk` alone (they read the Latin-letter words in their text themselves),
every other with English beside it. A Han page is read with `chi_sim`, then with `chi_tra` and `jpn` while the
reading is unsure of itself. A Latin page is read with English and the user's own Latin-script packs, then again with
the pack of the language its words are in (one of 15) when that pack is here. A page whose script OSD is not sure of
is read with English and the user's own packs, then with the packs of the likeliest other scripts, three at most. A
page scanned on its side or upside down is turned upright when OSD is sure of the turn; a page printed in vertical
columns is read again with the vertical packs; a page OSD names Fraktur is read with `frk`. A page is never read with
every pack at once: that was slower and worse.

- `READ_PAGE_OCR_LANGS` (`eng+rus`), when set, decides every page. One exception: a page it gives to `chi_tra`
  alone is still read with `chi_sim` first, and with `chi_tra` while that reading is unsure - `chi_sim`'s
  confidence tells a traditional page, and `chi_tra`'s does not tell a simplified one.
- A picture (`--ocr N`) is read with the pack of its page text's script (Chinese, Japanese, Korean, Russian) or of
  its Latin-script language, English and the user's own packs of that script or of Latin beside it, each when the pack
  is here; the user's packs of another script only when OSD is sure the picture is in one of them (a Russian banner
  on an English page). With `READ_PAGE_OCR_LANGS` set, its packs and the pack of the page text's script.
- `signals.ocr_langs` names the packs the pages were read with. A pack the user named, the text called for or a sure
  script needs, and the machine lacks, is in `signals.ocr_missing_langs` and on an `improve` line that names the
  command (`readpage.py --setup --ocr-langs eng+hin`): a Hindi scan on a machine of the fourteen is read with English
  and named so. The user's own language's pack is named when a scan gives no text; `--ocr N` names it on its `ocr:`
  line.
- `READ_PAGE_TESSDATA` points at a data folder outside the install (the skill's environment sets its own).

### How well OCR reads

The share of characters read wrong (CER), with the packs chosen per page, measured on made pages (an article set in
two fonts, clean and as an office scan) and on real scans of old books from Wikisource:

| Pages | CER |
|---|---|
| made pages in the ten languages | 1.4 % on average (with English alone: 46.7 %); Korean 6.6 % |
| made pages in Arabic, Greek, Hebrew, Thai | 0.5-2.9 % |
| real scans printed horizontally | 21.6 % |
| real scans in Fraktur | 20.7 % |
| real scans printed vertically: Japanese, Chinese, Korean | 53.3 %, 66.9 %, 94.1 % |
| a page scanned on its side or upside down | 21.6 % |
| real pages whose script OSD was unsure of or wrong about | 46.4 % |

Old Korean prints stay near unread. The `tesseract` command, used where tesserocr has no wheel, reads no page with
the vertical packs or with the likeliest scripts' packs: tesserocr, which `--setup` installs, does.

### When OCR does not start

OCR counts as working only once tesseract has started on a pack: `caps()`, the setup report and the read all ask it,
not a listing of its folder. Where it is installed and does not start - on Windows a profile folder with characters
outside ASCII (`Иван`), which tesserocr cannot hand tesseract in the ANSI code page and which, with no 8.3 short
name, it cannot start from; a pack cut short - a scan reads `missing: ocr` with the reason (`signals.ocr_error`), not
a bare `empty`. The fix named for a path is `READ_PAGE_HOME` on an ASCII folder (on Windows of at most 120
characters), then `--setup` there.

## Exact quotes

`raw.pdf` is kept, but a PDF's text layer is itself an approximation. The manifest marks `content.engine: document`,
which means: quote markup and numbers freely, quote running text with care. For HTML the raw bytes are authoritative.
