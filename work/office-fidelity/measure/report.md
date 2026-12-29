# Where our reading of Office files, e-books and OpenDocument is worse than it could be

Measured on 2026-12-29 on read-page 0.5.5, 114 real files (`files.tsv`: address, licence), against a truth made by a parser of my own from each file's XML and by LibreOffice (sheets: the value as shown). `light` (Firecrawl's
`anydoc` in the trial version) is a yardstick only. "After" is not a guess: the mends were built as a **prototype** in a copy of `scripts/` (`proto/`; the project is untouched) and scored by the same rules. It is measuring code: no clock,
no limits, no damaged files tried, and a check found four wrong things in its first form (mended, see below). "Lines" are its code lines; the project's own version with bounds and comments will be about 1.5 times that, tests apart.

## In short

- **The words of Word and PowerPoint are all there** (docx 60,934 of 60,940; pptx 12,337 of 12,337) and in order. What is missing is everything around them: no heading, no list, no tied note, half of the links' addresses.
- **Excel gives the stored value, not the shown one**: 516 percentages in 5 of 21 workbooks stand as fractions (0.3% as 0.0030890757044195849), 12,224 numbers have more digits than the sheet shows.
- **Lost without a word**: charts and SmartArt (6 of 35 docx and pptx files), 143 cell comments, 245 of 900 links of cells, 360 reviewers' comments, 11 embedded PDFs; hidden sheets are given and not said to be hidden.
- **The old .doc, .xls, .ppt are not read, and the answer is false about it**: "binary body ... there is no text to read" on 18 of 18.
- **EPUB and ODS need nothing of weight. ODT, RTF and ODP are good but for one named thing each** (rows 5, 9, 15). Their words, headings, lists, notes and values are all but complete, mostly better than light.

## The faults, in the order of gain for work

"Files" = files with the loss / files that have such a thing. "Told" = does the answer say it. Place: `scripts/readpage.py` unless named. DR = `scripts/docreaders.py`. *est.* = the size or the "after" is estimated, not built.

| # | What is lost or wrong | Files; how much | For one who quotes | Told | Place | Mend, lines | What could go wrong | Before -> after |
|---|---|---|---|---|---|---|---|---|
| 1 | .doc, .xls, .ppt: the answer says there is no text | 18/18 | **a false statement**: an agent reports an empty file | falsely | the `binary` branch near 14327; `not_zip()` 5350 already knows the kinds | 6 *est.* | nothing seen | "no text" -> "a Word 97-2003 document (.doc), not read" |
| 2 | xlsx: percentages as fractions, `2012.0` for a year, digits the sheet does not show, no currency sign; a date with ` 00:00:00` it does not have | 5/21 percent (516 cells); 2/21 `.0` (5,692); 6/21 digits (12,224); 1/21 currency (11); 8/21 dates (7,794). Only separators missing: 13/21 (38,025, harmless) | **a wrong-looking number**: 0.0333 for 3.33% | no | `_xlsx_lines()` 6271: `str(v)` | 95 + 4 | **a format read wrongly gives a false number.** The prototype's first form did: `0.0"%"` gave 333% for 3.3%. Now it shows only the plain shapes and gives the stored value for any other; it needs a table of formats checked against LibreOffice (`check/odd.py`, 72 of them, none false now). Rounding also hides digits somebody may want | as shown 297,108 -> 352,540 of 361,419; the rest are 7,838 ISO dates and 1,036 tiny numbers as 4.2E-06 |
| 3 | A row longer than 1,998 characters is cut into lines, 1,181 of 2,069 cuts inside a cell | xlsx 6/21, ods 2/8, docx 1/9; 1,805 rows; in three workbooks 40-74% of all rows | the second half reads as a row of its own: **a value under the wrong column** | no | `answer.split_long_lines()` 275 | 20 *est.*: cut between cells, say that the row goes on | the limit is there for the harnesses; every page's lines pass here, so old code against new on the saved pages | cuts inside a cell 1,181 -> 548 (cells longer than a line themselves), *counted, not built* |
| 4 | xlsx, ods: a sheet, rows or columns hidden in the workbook given as if in sight | sheets 5/5 (12); rows or columns in 5 more xlsx and in ods 2 of 8 | quotes a draft or a filtered-out row as published | no | `office_fast()`, xlsx `sheet()`; DR `_Sheet` | sheets 2; rows and columns 21; ods 5 *est.* | the `document:` line is cut at 400 characters, and there it would push out "the time ran out": say it at the sheet's heading. `ROADMAP.md` (`lost-links-and-figures`) plans such a marker for `veryHidden` sheets: one job. Many workbooks hide the empty columns at the right: do not count those | told 0 -> 12 of 12 |
| 5 | pptx, odp: a slide's title is not a heading | pptx 12/12 (136), odp 5/5 (90) | cannot name the place; the outline has only "Slide N" | no | `shapes()` 6440; DR `_Odt.draw()` 2238 | 3; 6 | 13 titles stand after other text of their slide in the file, and a heading there cuts the slide in two: put it on the `## Slide N` line or first | 0 -> 136 of 136; 0 -> 90 of 90 |
| 6 | docx, pptx: charts and SmartArt dropped | pptx 4/4 of 15 (12 objects), docx 2/2 of 20 (37); xlsx 44 charts in 1 file, whose data are in the cells; 13 of the pool's 60 pptx | **a silent loss**: in one deck of the ten both phone menus and all results are gone | no | `office_fast()`: `shapes()`, `blocks()` 6380 | 37 + 10; needs row 2 | the values lie there raw (`0.69230000000000003`) and need the chart's own format; the stored copy may be stale; a big chart is long; SmartArt's levels need about 12 lines more | objects with missing words: pptx 10 -> 0 of 12, docx 21 -> 1 of 37 |
| 7 | docx, pptx, xlsx: a link's address dropped where the text is not the address | docx 7/10 (49 of 115), pptx 9/11 (54 of 91), xlsx 3/5 (245 of 900) | cannot follow a source | no | `docx_para()` 6204, `shapes()`, `_xlsx_lines()` | 22; 8; 12 *est.* | an address that the author's own link cuts stays cut, and splits the one in the text (light does so in document 02 of the ten) | docx 66 -> 115 of 115; pptx 37 -> 90 of 91; xlsx not built |
| 8 | docx: notes not tied to their place, all in one paragraph, words broken inside (`L e texte`, `Manshūr ā t`), a part under 41 characters dropped | 6/6 (20 notes) | **a wrong attribution**: one note's source read as another's; a misspelt title | no | `docx_notes()` 11142 | 30, in place of 25 | nothing seen | tied 0 -> 20 of 20 |
| 9 | rtf: a character given as a field `SYMBOL` is dropped | 1 of 8 (3 characters: `t = 3,89472×10-23` became ` = 3,8947210-23`) | **a false number** | no | DR `_Rtf.field_end()` 3553 | 12 *est.* | the Symbol font needs a table of its own | not built |
| 10 | "not downloaded: not in the document" of a picture that is in it, in a format nobody can show; a docx picture in the old form (VML) and an embedded file have no marker | the false words: docx 2, epub 1 (14 `.svgz`), odt 1, 22 pictures; no marker: 1 docx, 11 embedded PDFs | **a false statement**; eleven attached PDFs unknown to the reader | falsely / no | the words at 12271; `blocks()` 6400 looks for `r:embed` alone | 3; 6 *est.* | none | - |
| 11 | docx: comments and tracked changes not mentioned | comments 2/2 (360), changes 3 files | does not know the text is a draft | no | `blocks()` | 5 | a comment on deleted text is not counted (32 of 360) | told 0 -> all files |
| 12 | xlsx: cell comments dropped (ods gives them) | 2/2 (143; 100 of them also stand in a cell); 11 of the pool's 99 | a note that qualifies a number is lost | no | `_xlsx_lines()` | 14 + 6 | the mark stands inside a cell with a number, `0 [^1]`, as in ods | 0 -> 143 |
| 13 | pptx: slide numbers as stray lines; a line break written as the control character `\x0b` ("Hyperglycaemia`\x0b`Demographics") | 6/15 (40 lines); 8/15 (24) | a stray "4" read as a figure; two words read as one | no | `shapes()` | 2; 1 | none | 51 -> 11 lines of digits alone (the 11 are the slides' own); 24 -> 0 |
| 14 | docx: headings | 11/11 (201); no docx of 20 has an outline of headings, 13 have "first words" | cannot name the section | no | `blocks()` | 40 (styles and what they are based on) | a paragraph styled as a heading for its looks becomes one | 0 -> 193 by the count, 200 in truth of 201 (7 differ by their number, "a. The Council...") |
| 15 | odt, rtf: a table column with no text in any row is left out; a cell's paragraphs or list items run together | column: odt 2/6, rtf 1/2 (41 rows); cells: odt 6 files (149), docx 6 (13), pptx 3 (14) | in a blank form `Name / blank / Owner` reads `Name, Owner`; two points quoted as one sentence. The reader of the ten chose light "clearly" for it | no | DR `md_table()` 385, `_Odt.cell()` 2345; `one_line()` 6252 | 2; 3 *est.* | sheets with hundreds of empty columns need the leaving out: only for a text's tables. Item `table-form` | rows whole with the empty columns counted: odt 1,064 -> 1,086, rtf 144 -> 163 *expected* |
| 16 | docx, pptx: lists; automatic numbers lost ("2.1", "(a)"), in headings too | docx 8/8 (381 items), pptx 8/8 (159 with a bullet of their own, up to 168 that inherit one) | "point (b)" cannot be cited | no | `blocks()`, `shapes()` | docx 80; pptx 45 | **a wrong number is worse than none**: the first form gave 19 wrong of 238; now all 238 agree with LibreOffice (`check/n.py`). Restarts and rare kinds are not met here | docx 0 -> 379; pptx 0 -> 153; the inherited ones not judged |
| 17 | .doc, .ppt, .xls read | 18/18 | silence -> the text | - | new code | container 38, doc 118, ppt 64, xls 30 + `xlrd` (BSD, pure Python; *est.* 250 without it) + row 2 | untrusted binary files: every offset bounded, a child process with limits. The largest risk here; a field's code leaked into one text | words: doc 0 -> 15,801 of 15,801, ppt 0 -> 2,781 of 2,781; xls cells 0 -> 162,906 of 164,884 as shown, the rest ISO dates |
| 18 | docx: a merged cell's text repeated in every cell it covers | 4 files, one title 6 times | noise; may be counted twice. A reader of the ten liked it: it shows what the cell covers | no | `office_row()` 6262 through python-docx | 20 | item `table-form` | 120 repeated words -> 0 |
| 19 | Superscripts written flat: `diabetes4`, `England1,5`, `10-23` for 10⁻²³, `µg/m3` | docx 3/20, pptx 2/15, odt 2/8, rtf 1/8 | a changed word; an exponent becomes another number (one case met) | no | `docx_para()`, `shapes()`, DR | 8 a reader *est.* | how to write it is to be decided; `m3` is read right by everyone | not built |
| 20 | Page headers and footers dropped | docx 6/7 and 7/9, odt 2/4 and 6/7, rtf 1/2 and 1/2 | mostly page numbers; in 4 files a date, a version or a table's title and notes | no | `office_fast()`, DR | 15 *est.* | give once, and not the page number | not built |
| 21 | pptx, docx: the alternative text of pictures | pptx 12/12 (42 of 43), docx 1/1 | little: most are "logo" or made by a program | no | `shapes()`, `blocks()` | 4 | an alt text may hold a path of its author's machine (one does) | 1 -> 44 of 44, by a search in the text |

Small and rare: a sheet whose empty rows run to 735,232 takes the whole 10 s and two hidden sheets after it are not read (1 of 21, **told**); a formula with no stored value is an empty cell, not told (none in the pool's 99 workbooks nor in up to 479
more that were looked through for one; seen on one made by hand; about 8 lines to tell); text boxes on a sheet (1 file, 3 boxes; ods gives them).

**A sensible first piece**: rows 1, 4 (sheets), 5, 10, 11, 13: about 35 lines, no choice of form, and it ends the false statements. **Then where numbers and sources are**: 2, 3, 6, 7, 8, 9, 12: about 280 lines. Headings (14) without their
numbers can go with either; the numbers (16) wait for a wider check. Rows 7, 8, 14, 16, 18, 21 of Word change one function: done together, as one reader of the document's XML (the prototype's `Word`, about 160 lines + 110 for styles, numbers and
lists), they replace python-docx here and cost less than one by one. Row 17 is a decision by itself.

## The kinds, by the points measured

Ours / light / after the prototype; "=" where it changes nothing. The numbers are items over all files of the kind.

| | docx 20 | pptx 15 | epub 8 | odt 8 | odp 8 | rtf 8 | doc 6 | ppt 6 |
|---|---|---|---|---|---|---|---|---|
| words there | 60,940 | 12,337 | 280,687 | 174,399 | 5,901 | 19,615 | 15,801 | 2,781 |
| of them lost | 6 / 2 / 1 | 0 / 0 / 0 | 144 / 617 / = | 3 / 1 / = | 0 / 3 / 0 | 3 / 139 / = | all / 49 / 0 | all / 0 / 0 |
| headings | 0 / 193 / 193 of 201 | 0 / 136 / 136 of 136 | 335 / 335 of 335 | 550 / 542 of 550 | 0 / 90 / 90 of 90 | 28 / 28 of 28 | 0 / 7 / 7 of 7 | 0 / 30 / 30 of 30 |
| list items | 0 / 371 / 379 of 381 | 0 / 141 / 153 of 159 | 253 / 374 of 379 (a) | 2,530 / 1,423 of 2,538 | 321 / 321 of 322 | 68 / 68 of 73 | 0 / 7 / 7 of 7 | 0 / 45 / 24 of 45 |
| table rows whole (d) | 130 / 128 / 131 of 131 | 94 / 94 / 94 of 94 | 337 / 261 of 337 | 1,086 / 1,085 of 1,086 | 16 / 16 of 16 | 163 / 163 of 163 | 0 / 26 / 25 of 26 | 0 / 0 / 0 of 7 |
| notes tied | 0 / 20 / 20 of 20 | - | 176 / 49 of 176 | 10 / 10 of 10 | - | 8 / 8 of 8 | 0 / 8 / 8 of 8 | - |
| speaker notes | - | 56 / 56 / 56 of 56 | - | - | 9 / 9 of 9 | - | - | 0 / 18 / 18 of 18 |
| links' addresses | 66 / 115 / 115 of 115 | 37 / 90 / 90 of 91 | 202 / 202 of 202 | 209 / 209 of 212 | 122 / 122 of 124 | 19 / 19 of 19 | 0 / 3 / 3 of 3 | - |
| pictures in place | 34 / 0 of 48 | 235 / 0 of 235 | 290 / 0 of 290 | 627 / 0 of 627 | 383 / 0 of 383 | 1 / 0 of 1 | 0 of 5 | 0 of 144 |
| text boxes | 20 / 20 of 20 | - | - | 609 / 609 of 609 | - | 4 / 4 of 4 | 0 / 0 / 1 of 1 | - |
| order kept | all | all | all | all | all | all | - | - |

(a) the 126 others are one book's end notes, given as notes. (d) a column that no row fills may be left out: with it counted, ours has 1,064 of 1,086 (odt) and 144 of 163 (rtf).

Sheets (the readers' own text, before long rows are cut):

| | xlsx 21 | ods 8 | xls 6 |
|---|---|---|---|
| cells | 361,419 | 253,519 | 164,884 |
| as shown: ours / light / after | 297,108 / 261,514 of its 271,011 (b) / 352,540 | 253,247 / 253,223 / = | 0 / 161,440 / 162,906 |
| wrong or lost | 0 (c) | 0 | all |
| hidden sheets (12) | given, not told / dropped, not told / given and told | none met | none met |

(b) light leaves hidden sheets and rows out without a word, so it has fewer cells. (c) no value is false as stored; how it looks is row 2 above.

Seconds, a whole read with the start of Python (median, slowest): docx 2.0, 4.5; xlsx 2.5, 12.0; pptx 1.8, 3.1; epub 2.0, 2.5; odt 1.8, 5.5; ods 2.8, 5.2; odp 2.1, 3.7; rtf 1.8, 3.1; light 1.3-2.9 for all. The reader itself takes under 0.1 s for
most; the prototype is as fast. The machine was shared with other work: read these as "no problem here", not as a comparison. No read failed but the old formats.

## The ten documents, read blind

Two readers (Sonnet, medium; A and B in random order; `reading-1.md`, `reading-2.md`, `ten-key.json`), five documents each. Ours was chosen for 5 (one a close call), light for 4, no difference in 1:
ours for the two decks where slides are marked `## Slide N` and light runs them together (one large, one small), for docx-figshare (merged cells repeated), uk-ea-water and ods-ca96fc (small); light for the two articles with footnotes (clear), for
the deck whose charts and menus we drop (large) and for the ODT form (clear). What our text lacked by their account: notes tied to their place, chart and SmartArt content, links' addresses, slide titles and lists, stray slide numbers, bullets run
together in a cell, columns closed up in a blank form. Rows 13, 15 and 19 were found by them, not by my counting; how often they occur was counted afterwards.

## What is doubtful

- **How often**: files with footnotes, comments, hidden sheets, formulas were sought on purpose, so "n of m that have it" holds and "n of 20" overstates. In the pool before the draw: notes 11 of 91 docx, merged cells 22 of 91, hidden sheets 5 of 99
  xlsx (3 sought), cell comments 11 of 99, charts or SmartArt 13 of 60 pptx.
- The prototype and the truth parser were written by one hand and may share a misreading. Against it: light agrees with the truth on headings, notes and links almost everywhere, LibreOffice's text agrees on words and on all 238 automatic
  numbers, and the reviewer recounted docx, pptx and part of xlsx with a parser of their own.
- The words are counted by letters and digits: a lost sign (×, ±, =) does not score in any kind. Row 9 is such a case, found by the reviewer; there may be others.
- 18 of the 40 epub, odt, ods, odp, rtf files come from the project's corpus, on which these readers were built.
- Only 6 files each of doc, xls, ppt; the prototype's figure of 100% there will not hold on odd files.
- LibreOffice shows dates in the American way; an ISO date is counted as right, with another look.

## The check of the measurement

By a separate Opus agent (high), on the files, with code of its own. It confirmed the "before" figures, the places in the code and the sums. **It found and I mended**: raw numbers in the prototype's charts; `.doc` note marks that were
all one literal `[^\1]`, which the count had taken for tied notes (it now compares the labels; no other kind changed); 19 wrong automatic numbers in one file; number formats shown falsely. **It added** rows 9 and 10's EPUB and ODT, the links of cells, the
hidden rows of ods, the ` 00:00:00` of dates, and moved the cut rows up. All its findings were accepted. The mended prototype was scored again and passed the reviewer's own two tests; it was not reviewed a second time.

How to repeat it: `README.md`. The prototype and the runs of 0.5.5 it speaks of are not kept here.
