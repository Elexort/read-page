# OCR: where it runs, how a page's packs are chosen, and how well it reads

What a user sees of OCR - the markers, the signals, the packs `--setup` fetches - is in `references/documents.md`
(Scanned pages and OCR); `--ocr N`'s answer is in `references/answer.md`. This file is how it is built and the
measurements each rule rests on. The OCR step's time bound is in `docs/deadline.md`; why the packs are tessdata_fast's
is in `docs/setup.md`; how tesserocr opens a data folder whose path is outside ASCII is in `docs/languages.md`
(Programs with narrow arguments).

## Where OCR runs

- **A scanned PDF**: its text averages under 20 characters a page (`doc_text`). Its first `OCR_MAX_PAGES` (3) pages
  are rendered (`render_pdf_pages`) and read by `ocr_pages()`; `signals.scanned`. `--alternate` changes nothing here:
  no layout tool finds text that is not there.
- **A text PDF's pages that hold no text of their own**: `pdf_scans()`, below.
- **A picture**, on `--ocr N`: `ocr_picture()`, below.
- A document inside an archive is not read by OCR: a PDF there has its scanned pages named.

## A text PDF's scanned pages, and a text layer that is no text (`pdf_scans`)

Every page of a text PDF is looked at; a page with text of its own is not loaded again to look at its pictures.

**A scan** (`pdf_scan_page`): its own text is under `PDF_SCAN_FEW` (200) characters - a stamp, a page number, the
running header over the picture of a page - and one of:

- a picture shaped as the page (its sides' ratio within `PDF_SCAN_SHAPE`, 15 %, of the page's) covers
  `PDF_SCAN_SHARE` (40 %) of it;
- a picture of one bit a pixel, a scanner's black and white, covers `PDF_SCAN_INK` (25 %) at `PDF_SCAN_INK_DPI`
  (150) or more;
- its pictures together cover `PDF_SCAN_COVER` (85 %), whatever their shapes (a scan in strips);

each picture at `PDF_SCAN_DPI` (100) or more (a design's backdrop is 72 dpi), and no visible, level text of
`PDF_SCAN_TITLE` (18) points or more stands over them (`_shown_over`): a scan's own words over its picture are an OCR
layer's, which is invisible, or a stamp's, which is small (4-12 points), where a slide shows its title over a photo
at 28. The thresholds were set by real documents: GAO-24-107146's scanned tables (122 characters, the header; the
scan 64 % of the page), the World Health Statistics' chapter pages (31-92 characters over 185 pictures, the largest
page-sized at 72 dpi: no scan), a House hearing's letters inserted at a third of the page under GPO's line of 194
characters (300 dpi, one bit).

**A text layer that is no text** (`pdf_garbled`): a font with no map from its codes to Unicode gives what its codes
are read as. A page is judged from `PDF_GARBLE_LEAST` (40) characters, leaders and rules counted once, each distinct
character looked at once (a Cyrillic page of 6 000 characters takes 4 ms):

| What it says | The test |
|---|---|
| unmapped glyphs | U+FFFD, private use, C0 controls and `(cid:N)` are `PDF_GARBLE_BAD` (15 %) of the characters (a court filing's LiberationSans with no map: 23-85 %; good pages at most 4.7 %, a standard's bullets in private use) |
| codes in the order of use | letters under `PDF_GARBLE_LETTERS` (15 %), signs over `PDF_GARBLE_PUNCT` (60 %), of `PDF_GARBLE_KINDS` (12) kinds or more (a table of contents' dots are one kind: 81 % on one) |
| a code page read as WinAnsi | from 30 letters, U+00C0-U+00FF are `PDF_GARBLE_CODEPAGE` (40 %) of them (good pages at most 4 %, a trilingual statistics table's) |
| glyph numbers read as letters | `PDF_GARBLE_SCRIPTS` (4) scripts each hold a tenth of the letters (Japanese's kanji and kana are one script: a Japanese page with English terms is two) |
| letters at the wrong codes | from 100 Latin letters, in a text not mostly of a script written without spaces: vowels under `PDF_GARBLE_VOWELS` (20 %) of them, in "words" of `PDF_GARBLE_TOKEN` (15) characters or more on average, whole lines whose spaces were read as signs (a letter's 14-17 % in "words" of 23-80; good pages 24 % at the least, in words of 11) |

A page read as a legacy code page in WinAnsi is decoded again (`pdf_recode`) where the skill's own decoding of a page
whose encoding is not said (`intl.guess`) is sure of it - a close call counts only where the two readings agree, as
KOI8-R and KOI8-U do on Russian - and its marker says `its text layer read again as <codec>`. MuPDF already maps a
font's glyph names. Mending a font from its own cmap was not built: it would have mended neither real case, and ftfy
mended none of them either.

**Then OCR.** The first `OCR_MAX_PAGES` (3) of the other pages, scans and broken layers together, in page order, are
rendered and read side by side by `ocr_pages()`. A page's reading becomes its text when it has `PDF_SCAN_WORDS` (10)
words or more, and, for a scan, twice the words of its own text (a photo's few false words are not taken); for a
broken page, no garble of its own. A scan OCR found next to nothing on stays as it is; the pictures of the pages OCR
did not read are removed. `_PDF["scans"]` and `_PDF["broken"]` keep what was done for the manifest
(`signals.scanned_pages`, `signals.broken_text`); `scans_advice()` writes the advice.

Measured: the scan rule on 2 540 pages of 51 PDFs called 178 pages scans, all in four mixed documents (the GAO
report's scanned tables, the House hearing's inserted letters, a complaint's exhibits, a library's scanned mail) and
six scans; the garble rule on 2 526 pages called 26 broken (two court filings', four made ones) and none of 2 388 good
pages; each takes 1-5 ms a page. The garble rule's corpus was 2 093 pages of 50 good PDFs (the tables' corpus, reports,
court filings, Russian legal acts) and the broken pages of three real ones and four made ones: no test calls a good
page broken.

## Rendering

A page is rendered at `OCR_RENDER_DPI` (150, for OCR and for a model that looks: OCR was worse at 300, below, and an
MCP picture is held to 1 568 px anyway), about 33 ms and 18 KB a page, or at fewer dots an inch where it would be over
`OCR_RENDER_PIXELS` (25 million: `render_dpi`). PDF allows a page of 200 x 200 in, 30 000 x 30 000 pixels at 150 dpi,
2.7 GB in the read's own process; it is rendered at 25 dpi, an A0 drawing at 127.

The same pages read at 300 dpi and at the scan's own resolution (77-295 dpi), 92 real pages and 36 turned copies:
32.9 % CER at 150, 35.7 at 300, 34.8 at their own; 41 pages worse at 300 and 29 better; the same CPU time a page
(4.3-4.4 s), a quarter more memory at 300 (498 -> 620 MB at the peak). Fraktur alone gains, 27.8 -> 16.2 % at 300
(`ROADMAP.md`, ocr-reading).

tesserocr is given a rendered page by its path where the path is ASCII and the page is not turned (`_tess_page`), so
the page keeps the resolution its file says. Otherwise the page goes as a picture with its resolution given
(`SetSourceResolution`): a picture tesserocr hands over is re-saved without one, and tesseract took a page rendered at
150 dpi for 70.

## The engine

`tesserocr`, tesseract 5.5.4 in the read's own process, is what `--setup` installs; the `tesseract` command, where
tesserocr has no wheel, is the fallback (`ocr_pages`, `ocr_picture`). tesserocr lets the read's other threads run
while it reads, and its own clock stops a page at the step's seconds (`Recognize(ms)`).

`_tess_ready()` starts tesseract once on one pack before OCR counts as working: a listing of the data folder proves
nothing, for a path tesseract cannot open, a pack cut short and a wheel with no data all list fine and fail at the
first picture. An installed tesserocr that does not start leaves its reason in `_OCR_STATE["why"]`, which a scan's
answer gives as `signals.ocr_error`; `caps()` and the setup report ask the same.

A browser cannot stand in for tesseract: Chrome, Edge and Chromium expose `TextDetector` only behind
`--enable-experimental-web-platform-features`, in a secure page, and on Windows its `detect()` answers that text
detection is not implemented.

The pages of a scan are read side by side, a thread a page (three took 1.3-1.5 s together, 0.7-1.5 s each in a
row), within `OCR_TIMEOUT` (30 s) as the read's deadline allows. A page that did not finish is named in the text
(`[page N: OCR did not finish in S s]`) and in `signals.ocr_timeouts`; the others are kept.

For a read past `OCR_MAX_PAGES` (`ROADMAP.md`, ocr-reading), measured on 2026-12-01: pages read side by side share one
engine, and 1 to 8 pages at once peaked at about 180 MB. A scanned page at 150 dpi took 0.22 s to recognise at the
median with the English pack (1.38 s at most) on 161 pages, 1.15 s (2.22) on 47 under an emulated Celeron. Tesseract's
layout analysis alone (`AnalyseLayout()`, no recognition, 0.09 s a page) foretold the lines the read writes on 153 of
the 161 pages; of the 8 misses, 7 were an old dictionary's dense pages with 1 to 32 lines more, and one page had a
line fewer. Lines reserved ahead would still move on about one page in twenty, so a read on past three pages that
moves no line would append a scan's pages in order.

## The packs `--setup` fetches

`ownenv.OCR_DEFAULT_PACKS`: fourteen packs, the four vertical packs and `frk`; `osd` (`ownenv.OCR_SCRIPT_PACK`), the
script and orientation detection; the packs of the user's own languages (`intl.locale_packs`, by
`ownenv.ocr_pack_for`, at most `OCR_MORE_PACKS`, 3); and the packs `--setup --ocr-langs` was named, kept in
`setup.json` as `ocr_named`. Each is held to `scripts/tessdata-lock.txt` (`docs/setup.md`, `docs/pins.md`).

**Why these.** Common Crawl's language statistics for CC-MAIN-2026-43 (2.17 billion HTML pages by their primary
language, CLD2; `plots/languages.csv` of commoncrawl/cc-crawl-statistics, the ten crawls of 2026 within a point of it):
English 42.6 %, Russian 6.3, German 5.8, Japanese 4.9, French 4.8, Spanish 4.7, Chinese 4.4, Italian 2.6, Portuguese
2.5, Polish 1.9, Dutch 1.8, Czech 1.1, Turkish 1.1, Indonesian 1.1, Vietnamese 1.0, Korean 0.9, Ukrainian 0.8, Swedish
0.7, Arabic 0.7, Persian 0.6, ... Hindi 0.2. By speakers (Ethnologue 2026) Hindi is third and Arabic fifth: little web
text for their speakers, who write much of it in English. Chinese is second by speakers and underestimated by a crawl
from the US (apps, logins, the firewall), and it is both its scripts, whose packs read each other's text at 20-33 %
CER.

- **The ten**: the first nine languages, Chinese as two packs, and Korean in place of Italian - English reads an
  Italian page at 1.3 % CER (0.5 with its pack) and a Korean one not at all.
- **Four scripts** English reads as nothing, whose pack saves the most CER for its share of the web after those
  (share of pages x CER points the pack saves): Arabic 0.67 x 83, Greek 0.51 x 83, Thai 0.35 x 98, Hebrew 0.26 x 82 -
  above any Latin-script language left out (Vietnamese 0.98 x 21, Turkish 1.14 x 15, Polish 1.89 x 7.5, Italian
  2.58 x 0.8) and Hindi (0.21 x 79); 4.9 MB together.
- **The vertical packs** of Chinese, Japanese and Korean (7.9 MB): pages printed in columns read as nothing with the
  horizontal ones (95-121 % CER on 27 real pages). **Fraktur**, `frk` (6.4 MB): German print to the 1940s, read at
  31.5 % CER with English and `deu`, 20.7 with it (17 real pages).
- A language outside these is the user's own when it is (its pack comes beside them), or named missing when a scan is
  in its script.

What a pack buys over English alone, on the made pages below (CER, English alone -> the language's own pack): Russian
85.9 -> 0.4 %, Japanese 98.2 -> 1.3, Chinese 91.3 / 93.5 -> 1.6 / 2.0, Korean 88.9 -> 6.6 (with English), Arabic 85.5
-> 2.9, Hindi 80.5 -> 1.2, Greek 83.7 -> 1.1, Hebrew 84.2 -> 2.4, Thai 98.5 -> 0.5, Ukrainian 80.4 -> 2.5 (19.0 with
`rus`); and the Latin-script ones: Vietnamese 23.5 -> 2.3, Turkish 15.2 -> 0.2, Czech 12.9 -> 1.1, Polish 7.7 -> 0.2,
Portuguese 2.6 -> 0.1, Spanish 2.5 -> 0.9, German 2.3 -> 0.3, Italian 1.3 -> 0.5, French 1.1 -> 0.1, Dutch 0.1,
Indonesian 0.2. A Latin-script pack buys the accents; another script's pack buys the page.

## How a scanned page's packs are chosen

`ocr_pages()` reads each page with the packs of its own script, never with every pack at once. For
each page, while the page's time allows another reading (`room()`), and with tesserocr unless said otherwise:

1. **OSD** (`osd`, `PSM.OSD_ONLY`, where the `osd` pack is here) names the page's script with its confidence, and its
   orientation. A page OSD sees turned by a quarter, a half or three quarters at `OCR_TURN_TRUST` (5.0) or more is
   read upright (`_turn_of`), and its script asked again upright (a Greek page turned: 0.3, upright 1.3).
2. **The plan** (`_ocr_plan(have, "", script)`): a script told at its trust (`OCR_SCRIPT_TRUST`, else
   `OCR_SCRIPT_TRUST_ELSE`, 1.0) chooses its pack from `OCR_SCRIPT_PACKS` - the user's own pack of the script first (a
   Ukrainian's `ukr`, a Taiwanese user's `chi_tra`), else the first one here - with English beside it, unless the pack
   reads alone (`OCR_ALONE`: `chi_sim`, `chi_tra`, `jpn`, `frk`). A page told as Latin is read with English and the
   user's Latin-script packs. A page whose script is not told, or told below its trust, is read with English, the
   user's own packs and those `--setup` was named. A pack the script needs and the machine lacks goes to
   `info["missing"]` (`signals.ocr_missing_langs`); the user's own packs are wishes (`info["maybe"]`), named only when
   the scan gave no text. A page the plan gives `chi_sim` or `chi_tra` alone is read with `chi_sim` first, whatever
   the user's own.
3. **A turn is checked**: where the page read turned is under `OCR_UNSURE` (60) mean word confidence, it is read as it
   lies too, and the surer reading kept, by `OCR_HAN_MARGIN` (3), whatever time is left.
4. **A Han page** not in vertical columns is read again with `chi_tra` while the best reading is under `OCR_HAN_SURE`
   (90), and with `jpn` under `OCR_HAN_JAPANESE` (70): a reading is kept when it is `OCR_HAN_MARGIN` more confident
   than the best before it (`han_order`).
5. **A page in vertical columns**: where tesseract's layout puts `OCR_VERTICAL_SHARE` (half) of the characters in
   blocks written top to bottom (`_vertical_share`), and OSD named Han, Japanese or Korean or the reading is under
   `OCR_UNSURE`, the page is read again with the vertical packs in its script's order (`OCR_VERTICAL_PACKS`, else
   `OCR_VERTICAL_ELSE`), each while the best is under the confidence named beside it, stopping where the best reads
   less surely than the first reading (a page on its side is laid out vertically too); the most confident kept.
6. **A script OSD is unsure of**, or a Latin page whose reading is under `OCR_UNSURE`: the likeliest other scripts'
   packs, OSD's own answer's first, then the scripts OSD was seen to take for it (`OCR_SCRIPT_TAKEN`), at most
   `OCR_UNSURE_TRIES` (3) of them, while the best reading is under `OCR_UNSURE`; a reading is kept by
   `OCR_HAN_MARGIN`.
7. **The language of a Latin page's words** (`intl.latin_pack`, the commonest words of 15 Latin-script languages):
   where it has a pack here that the page was not read with, the page is read again with it and English, while the
   page's time allows the same again; not after a vertical pack or `frk` (Fraktur's German is `frk`'s own).

`READ_PAGE_OCR_LANGS`, when set, names the packs of every page: no OSD and no reading again, but where it names
`chi_sim` or `chi_tra` alone, which is read as a Han page is (steps 2 and 4). The `tesseract` command turns a page by
its OSD report too, reading a copy turned upright, and checks the turn by its TSV's confidences; it gives no layout
and, in plain text, no confidence, so it reads no page in the Han order, with the vertical packs or with the likeliest
scripts' packs.

`budget.record("ocr", ...)` traces the engine, the pages, the late ones, the packs and each page's script, confidence
and turn.

## A picture's packs (`ocr_picture`)

A picture's page has text, so `_picture_plan` starts from it (`_ocr_plan(have, page_text)`):

- `READ_PAGE_OCR_LANGS` when set, and the pack of the page text's script beside it;
- else the pack of the text's script (`intl.script_pack`: `chi_sim` or `chi_tra` by the characters only one of them
  has, `jpn` where kana is a tenth of the text at least or kanji in Japan's own forms are there, `kor` for Hangul,
  `rus` for Cyrillic), or the pack of its Latin-script language (`intl.latin_pack`), with English and the user's own
  packs of that script or of Latin beside it. A pack of another alphabet beside English read an English picture's
  words in its letters (`Мах GDT_TS` for Max with `eng+rus`, `ЛОВА` for TOBA with `jpn+eng+rus`).
- Where the page's packs leave out one of the user's that is here, or the page tells no language and the user's packs
  of a script other than Latin stand beside English, the picture's own script is asked of OSD from
  `OCR_PICTURE_OSD_MIN` (20) characters (OSD's own default, 50, told 2 of 20 one-line Russian pictures; 20 told 12 of
  them at Cyrillic's trust and took none of 20 English or 20 Chinese ones for another script; 10 took Chinese ones for
  Cyrillic). When OSD is sure of a script one of those packs reads, or of Latin on a page that told no language, the
  picture is read as a scan's page of that script is. On 99 pictures of English pages it told the user's other
  script at its trust once, a photo with no words. What OSD cannot tell keeps the page's packs: of made pictures on an
  English page, read for a Russian user, 5 of 6 Russian ones came out in Cyrillic; the sixth, a table of short words
  that OSD named Cyrillic at 2.38, under its trust of 3.0, did not. For a Chinese user 2 of 3, a one-line
  banner lost.

Two passes - the picture in grey, and dark against light at `OCR_DARK_ON_LIGHT` (120) - and the one with more words
read at confidence 80 or more is kept: on five figures of a blog post the second pass read four better (a diagram on
coloured boxes: 7 -> 14 of its 16 labels) and the grey one the fifth; a picture twice the size read no better at three
times the time. A third pass, dark against light at 100 or at 80, gained a word or two on 4 to 6 of 33 pictures of
text for 35 to 60 % more time, and made no picture's text readable that was not: not taken. A dark picture is inverted
first. An SVG drawing gives its `<text>` elements (`svg_text`), read, not recognised.

## Text in pictures beside their markers: built, not merged

Built with the window read and never merged (the branch `keep/window-hybrid-base`; `docs/documents.md`; `ROADMAP.md`,
ocr-reading): a picture an answer prints that looks like text is read by OCR within a time budget, and its text stands
under its marker, labelled `recognized by OCR, may be misread`. A picture looks like text by its size, a ground that
covers 30 % of it or more and 16 colours that cover 85 % or more, or three of its 3 x 3 tiles that do (4.4 ms a
picture). Of 169 labelled pictures of saved pages, text stood for each of the 9 pictures of text and for none of the
125 with no text. Measured on 2026-11-30, and the cost on the two days after:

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

## Measured

**Made pages.** The Wikipedia article on the Moon in 24 languages, an A4 page of it in two fonts each (Times and
Arial; SimSun, YaHei, JhengHei, MS Gothic, Yu Gothic, Malgun, Tahoma, Nirmala), clean and as a mediocre office scan (a
degree of skew, blur, noise, JPEG), each an image-only PDF rendered at 150 dpi; CER against the text, page by page,
with tesserocr 2.13 and tessdata_fast, one engine started a reading as `ocr_pages` does, for an English user. On the
ten languages (40 pages), CER and seconds a page:

| | English alone | all ten packs at once | chosen per page | the page's own pack, told |
|---|---|---|---|---|
| mean of the ten | 46.7 % / 0.95 s | 5.6 % / 5.22 s | 1.4 % / 2.15 s | 1.4 % / 1.18 s |
| English | 0.3 / 0.92 | 0.4 / 2.54 | 0.3 / 1.19 | 0.3 / 0.92 |
| Russian | 85.9 / 0.97 | 0.5 / 2.17 | 0.4 / 1.46 | 0.4 / 1.12 |
| German, French, Spanish, Portuguese | 1.1-2.6 / 0.93-1.00 | 0.3-1.7 / 2.17-4.09 | 0.1-0.9 / 2.23-2.55 | 0.1-0.9 / 1.00-1.25 |
| Chinese, simplified | 91.3 / 1.03 | 8.6 / 9.02 | 1.6 / 2.89 | 1.6 / 1.40 |
| Chinese, traditional | 93.5 / 1.06 | 6.2 / 10.42 | 2.0 / 3.47 | 2.0 / 1.55 |
| Japanese | 98.2 / 0.89 | 1.8 / 9.10 | 1.3 / 1.39 | 1.3 / 1.00 |
| Korean | 88.9 / 0.80 | 35.3 / 6.73 | 6.6 / 1.61 | 6.6 / 1.39 |
| Hindi (no pack here) | 80.5 / 1.12 | 81.4 / 14.5 | the same as English, `hin` named missing | 1.2 / 1.86 |

All of them at once was never better than the page's own pack (German the same 0.3 %) and slower, up to 16 s a page
(Arabic). Tesseract reads a word with the first pack and tries the others on the words it is unsure of, so English
first wrecked Korean (34 % against 6.6 with Korean first), and a Latin page whose own pack was not among them read
worse than with English alone (Portuguese 3.7 % with the seven of German, French and the rest, 2.6 with English). The
choice per page matched the page's own pack everywhere; its time over that pack's is OSD (0.32 s a page on average,
0.25-0.60), the second reading of a Latin page in its language (about 1 s: German and French pages took as long as
with all ten at once, 2.2-2.6 s) and a second Chinese pack where the first was unsure.

OSD's script, by the page's language: Latin pages Latin at 0.2-27, or Cyrillic at 0.2-1.4 (7 of 48); Cyrillic 10-60;
Han 0.5-1.4 (Chinese), Japanese 2.0-2.7, Korean 0.8-1.6 (OSD's own rule makes Han count for the other two); Greek
0.7-5.4; Arabic, Hebrew, Devanagari, Thai 9-210. The trusts of `OCR_SCRIPT_TRUST` come from these, on 160 made pages
in 24 languages and up to 9 fonts: no page was taken for any script but Latin, Cyrillic or its own.

**Chinese, Japanese and Korean pages with English words in them** (16 pages, 13-17 terms each): `chi_sim`, `chi_tra`
and `jpn` alone read the terms as well as with English beside them (12-16 against 12-16) and the rest better (0.4-2.6 %
CER against 0.7-3.0, about 0.7 s less a page); `kor` alone read none of them (16-20 % CER), with English beside it
10-11 of 14-15 (6-12 %). `frk` reads its Antiqua words itself (with English beside it 0.1-0.8 points worse on 7 of 11
Fraktur pages). Told apart by mean word confidence, the Han pages: `chi_sim` 88-91 on simplified ones, 79-87 on
traditional ones (where it misread a fifth to a third of the characters), `chi_tra` 86-92 on both, Japanese pages 44-56
with either and 90-92 with `jpn`; reading both packs at once (`chi_sim+chi_tra`) was 3.7-10 % CER on a simplified page
at twice the time. The language of a Latin page's English reading (`intl.latin_pack`): right on every page of the 12
Latin languages measured but Turkish and Vietnamese, which it leaves undecided, and no language named for a page in
another script.

**The four scripts.** Chosen per page (CER, seconds a page; English alone before): Arabic 2.9 % / 2.12 s (85.5 /
1.53), Greek 1.1 / 1.84 (83.7 / 1.25), Hebrew 2.4 / 1.56 (84.2 / 1.50), Thai 0.5 / 1.72 (98.5 / 1.18); Persian, read
with `ara`, 20.0 (85.6). The ten languages read as before, page by page the same packs and the same CER (68 pages:
2.31 s a page against 2.29). OSD's Greek is the least sure of the scripts with a pack of their own: on 14 Greek pages
in seven fonts it said Greek at 0.5-10.3 (three under 1.0, where a trust of 1.0 left those pages to English's
79-82 %) and once Cyrillic (2.9, read as English's); no Latin or Cyrillic page of 112
made and 18 real ones was taken for Greek, so Greek counts from 0.4, and 13 of the 14 pages read at 0.7-4.7 %. On 7
real scans OSD was right twice - a Greek page of 1912 at 1.3 (9.8 % with `ell` against 74.6 with English) and a Thai
one at 8.9 (20.9 against 98.5) - and took the others for Latin, Cyrillic or Arabic: two Hebrew pages for Arabic, one
at 0.8 (English's 81 %, 24 with `heb`) and one at 1.0 (read with `ara`, 103 % against English's 95 and `heb`'s 88).

**Real scans.** 92 proofread pages of Wikisource with their scans from Commons (public domain, one CC BY-SA, one
CC0; the text the proofread wikitext, markup out): 34 pages - 27 in 11 languages, 5 of them printed vertically (the
page 6.5 inches wide at 150 dpi), and 7 of the four scripts' measurement above -, 22 more Chinese, Japanese and Korean
pages printed vertically, 4 horizontal Chinese ones, 17 German pages in Fraktur (prints of the 16th to the 19th
century, a magazine of 1856-1893) and 15 in Antiqua; 42 copies of 14 of them and of made pages turned 90, 180 and 270
degrees; and 10 made vertical pages (the Moon article set in columns: Chinese in both scripts, Japanese in two fonts,
Korean; clean and as a scan). Each page at 150 dpi, through `ocr_pages` without and with the rules for turned,
vertical, unsure and Fraktur pages, CER and seconds a page:

| pages | n | without | with |
|---|---|---|---|
| turned copies | 42 | 67.0 % / 1.68 s | 21.6 % / 2.20 s |
| real vertical: Japanese, Chinese, Korean | 13, 7, 7 | 95.1, 121.1, 101.4 % / 1.58 s | 53.3, 66.9, 94.1 % / 2.83 s |
| made vertical | 10 | 95.1 % / 5.36 s | 13.8 % / 5.15 s |
| real pages whose script OSD was unsure of or wrong about | 6 | 90.2 % / 1.32 s | 46.4 % / 4.75 s |
| real Fraktur | 17 | 31.5 % / 1.94 s | 20.7 % / 2.84 s |
| real horizontal, the other 23; real Antiqua German, 15; horizontal Chinese, 4 | 42 | 21.6 % / 1.54 s | 21.6 % / 1.55 s |
| made, 24 languages | 176 | 5.4 % / 1.69 s | 4.9 % / 1.71 s (one Greek page OSD took for Cyrillic: 82 -> 4) |

On the 27, read with the ten packs only: where OSD was sure and the pack is here, the choice read as the page's own
pack did: Russian of 1910 15-17 % CER (old
spelling) against 86-88 with English and 17-21 with all ten at once, French 2.3-4.0 against 3.1-6.0, Spanish 2.2-3.0
against 3.1-5.3, Portuguese 4.2 against 5.9-7.4, German 17-29 (old print) against 19-30, at 0.8-3.7 s a page against
2.4-26.7 for all ten at once. A horizontal traditional Chinese page read at 21.9 % (all ten 35.2, English 98.0). The 5
vertical pages read at 88-100 % every way, with no vertical pack; OSD took two of them, and a sparse list of Chinese
titles, for Latin (that list: 98.4 % with English, 60.3 with `chi_tra`, 83.8 with all ten).
Arabic pages read before `ara` was among the packs: English's 82-84 %, 15-31 % with it.

- **Turned.** On the 42 copies OSD was right 37 times, at 3.6-22 (34 from 5.0: English, French, Spanish, Portuguese,
  Arabic, Greek, Thai, Chinese, Japanese, Korean, Russian), and named a wrong turn only under 3.7. Of 278 upright
  pages it named a turn for 11, under 3.3 but for two pages of the Fraktur magazine (6.9, 9.4), and asked again of
  them turned, it was as sure they were upright (10.0, 6.8), so it is not asked again to confirm a turn. The reading
  tells: those two read at 50 and 51 as they
  lay and at 33 and 29 turned, while a turned copy reads turned at 64-93. Left turned wrong or not at all: one hard
  page's copies (OSD wrong every way), a Russian page's (3.6-4.6) and two of a Korean one's.
- **Vertical.** Tesseract's own layout finds the columns written top to bottom whatever pack reads the page (0.83-1.00
  of the characters on 35 of the 37 vertical pages, the other two read as nothing at all; none on 241 horizontal
  pages). OSD took 4 of the 27 real ones for Latin; four of them were Japanese. `chi_sim_vert`'s confidence tells a
  traditional page; `chi_tra_vert`'s does not tell a simplified one (84 on a simplified page it read at 27 % CER).
  With the page's layout (the default page mode) against one block of vertical text (PSM 5): 67.4 against 79.3 % on
  the 27; a page in tiers ran its tiers' columns together. Old Korean prints stay near unread (woodblocks in archaic
  Hangul).
- **Unsure of the script.** Mean word confidence tells a wrong script: 180 horizontal pages read with their own pack
  42-95 (under 64 only where the reading itself is poor, 37-88 % CER), English on 104 pages of another script 12-54.
  The likeliest scripts rather than every one: each pack read on five lines of the page first chose within 2 points
  of the best on 178 of 193 pages, but took 2.1-5.8 s for the ten (each pack's start), the time of two to five
  readings of the whole page.
- **Fraktur.** OSD names it at 2.7-49 on 11 of the 17 pages, and at 1.8 on an Italian print of 1533 in italics and on
  no other page of 320; from 2.5 the page is read with `frk` alone (with English or `deu` beside it no better). The
  magazine's six pages OSD called Latin or Cyrillic, and five of them read unsure of themselves with English, where
  `frk` is the first script tried (73-88 against 43-51 confidence). No Latin page was read with `frk`.

**Time.** The extra readings fall on the pages that need them; an upright page in a script OSD is sure of costs
nothing more (its OSD ran already). On an emulated Celeron with 4 GB (two runs, without and with the rules, in pairs),
a three-page scan of ordinary English pages read in 9.2-10.0 s, as before; three turned pages in 15 s (16-17 before,
read as garbage), three vertical ones in 24-31 s (12), three of the unsure six in 31-33 s (8), three of the Fraktur
magazine's in 32-33 s (15-16): within the read's 55 s, no page late. The OCR step of the last three took 21-29.6 s of
its 30, so on a slower machine their last tries end by time. There the turned reading of a magazine page took most of
the page's time, and the check of OSD's turn, made then only while time allowed another reading, was skipped: the
page read upside down. The check is made whatever time is left.
