# OCR: what is planned, and two ideas

Each is measured first, on the scans of `docs/ocr.md`, Measured.

- **A page, or a block of one, that the recogniser drops is lost under a plain `ok`** (2026-12-31; the first to be mended, for text is
  lost and the answer does not say so). `archives.gov/files/research/jfk/releases/2025/0318/104-10009-10021.pdf`, two typed pages of a poor copy:
  of the second, two columns of codes that an eye reads well, there is its marker and nothing under it; of the first, twelve names
  in a row in the middle of a column are not there. It is Tesseract's cutting of a page into blocks (`psm` 3), not a rule of ours.
  Right words, of 77 on the first page and 69 on the second, English pack:

  | how the page is read | first page | second page | s a page |
  |---|---|---|---|
  | as today: 150 dpi, `psm` 3 | 61 | 0 | 2.4, 0.5 |
  | 150 dpi, `psm` 4 (one column of lines) | 71 | 0 | 2.3, 0.4 |
  | 150 dpi, `psm` 4, `thresholding_method` 2 | 69 | 25 | 2.3, 1.2 |
  | 150 dpi, `psm` 11 (words wherever they stand) | 63 | 20 | 1.8, 1.6 |
  | 300 dpi, `psm` 3 | 54 | 11 | 3.3, 2.4 |
  | 300 dpi, `psm` 11 | 63 | 32 | 4.0, 1.8 |

  Two parts: (1) a page that is not blank and gave no words, or next to none, is read once more in another mode, and is named in
  the answer where that gives nothing either; (2) a sign for a dropped block: the share of the page's ink that no recognised
  word covers, counted first on the scans of `docs/ocr.md`; where it is large, a second reading, and the one with more words at
  confidence 80 and over is kept, as `ocr_picture()` does.
- **A scan's pack chosen by its language**, not by its script alone (`intl.script_pack()`): Ukrainian, Belarusian,
  Serbian, Bulgarian, Persian, Urdu. Turkish and Vietnamese in the choice of a Latin pack.
- **A Han scan is read with `chi_sim` first even for a user who named `chi_tra`**, and with `chi_tra` only while that
  reading's confidence is under 90 (`ocr_pages()`): whether the named pack first is as right, and sooner.
- **Fraktur read at 300 dpi**: 27.8 % of the characters wrong falls to 16.2 %, and no other script gains.
- **A scan longer than three pages** (`OCR_MAX_PAGES`): the first three are read by OCR and the others are named.
  Reading on was built window by window and shelved, because it moved lines: it wants a way that moves none
  (below, Reading a scan past its third page).
- **A bar chart read by `--ocr N`** lost its rows when the second pass turned its coloured bars black at its cut of
  120 (`OCR_DARK_ON_LIGHT`). At 100 a made chart read all four rows, and on 33 pictures of text the cut at 100 gained
  4 words and lost 1 in the same time. Check first that it still does.

## Ideas, not promised

- **Text in pictures, the middle way.** The pictures of a printed window that look like text are read by OCR within a
  time budget, and the text stands beside the marker, labelled. It was built with the window-by-window PDF read and
  never merged (the branch `keep/window-hybrid-base`; what it gained and cost: below, Text in pictures beside their
  markers); `--ocr N` reads a picture on demand meanwhile.
- **macOS's own OCR**, for macOS 14 and older, where tesserocr has no wheel (`ownenv.ocr_here()`): needs a Mac.

A neural engine and preprocessing: `check-hypotheses`, 7.

## Reading a scan past its third page: measured

Measured on 2026-12-01. Pages read side by side share one engine, and 1 to 8 pages at once peaked at about 180 MB. A
scanned page at 150 dpi took 0.22 s to recognise at the median with the English pack (1.38 s at most) on 161 pages, 1.15
s (2.22) on 47 under an emulated Celeron. Tesseract's layout analysis alone (`AnalyseLayout()`, no recognition, 0.09 s a
page) foretold the lines the read writes on 153 of the 161 pages; of the 8 misses, 7 were an old dictionary's dense
pages with 1 to 32 lines more, and one page had a line fewer. Lines reserved ahead would still move on about one page in
twenty, so a read on past three pages that moves no line would append a scan's pages in order.

## Text in pictures beside their markers: built, not merged

Built with the window read and never merged (the branch `keep/window-hybrid-base`; `docs/documents.md`, A PDF read
window by window): a picture an answer prints that looks like text is read by OCR within a time budget, and its text
stands under its marker, labelled `recognized by OCR, may be misread`. A picture looks like text by its size, a ground
that covers 30 % of it or more and 16 colours that cover 85 % or more, or three of its 3 x 3 tiles that do (4.4 ms a
picture). Of 169 labelled pictures of saved pages, text stood for each of the 9 pictures of text and for none of the 125
with no text. Measured on 2026-11-30, and the cost on the two days after:

- **What a model gains.** 14 questions on pictures' words, 6 on saved pages and 8 on made ones, each asked of Haiku
  three times over each arm's answer and scored blind: 2 right of 42 without the pictures' text, 33 with it, and no
  wrong answer either way. The label made the model hedge, and it said so where OCR misread a word. A real page often
  says a graphic's facts in its prose as well: without the pictures' text the model answered the three questions on an
  OPEC article from its prose, 9 times of 9. Out of reach: a route map's garbled reading, a bar chart's rows lost at
  the second pass's cut.
- **What it costs.** 0.06 to 0.61 s more a first answer on a fast machine, up to 1.41 s on a weak laptop (a budget of
  5 s). A library's mail, about 100 pages of letters set as pictures, took 845 s to read to its end against 61, for
  60 000 words of the pictures' text.
- Its text added 2 to 42 lines under a picture's marker, and every line after it moved: a form that moves none puts
  the text in a file beside the picture.
