# OCR: where it runs, and how a page's packs are chosen

Read this before changing what reads a scan or a picture, which packs `--setup` fetches, or which packs a page is read
with. What an agent is told of OCR is in `references/documents.md` (Scanned pages and OCR); how a step's time bound is
sized: `docs/deadline.md`.

## Where OCR runs

- A scanned PDF (`doc_text()` finds under 20 characters a page): `read()` renders its first pages for `ocr_pages()`.
- A text PDF's scanned pages, and its pages whose text layer is no text: `pdf_scans()`, which calls `ocr_pages()`.
- A picture: `ocr_picture()`, from `--ocr N` (`ocr_answer()`) and from the MCP server's tool `read`.

`render_pdf_pages()` has its own default of 3 pages, which a scanned PDF relies on: it moves with `OCR_MAX_PAGES`.

## The engine

`tesserocr`, which `--setup` installs, reads in the read's own process; the `tesseract` command is the fallback.
`ocr_pages()` and `ocr_picture()` each have both ways. Every start of tesserocr goes through `ownenv.tess_dir()`
(`docs/languages.md`). The command gives no layout, so it never reads with the vertical packs. It gives confidences
only as TSV, asked of a turned page, so an upright page gets no second reading for being unsure.

Not the browser's `TextDetector`: Chrome, Edge and Chromium have it only behind an experimental flag, and on Windows
its `detect()` answers that text detection is not implemented.

## How a scanned page's packs are chosen

`_ocr_plan()` takes the packs from `READ_PAGE_OCR_LANGS`, else the page's text, else the script tesseract's OSD saw,
with the user's own packs. `_picture_plan()` also asks OSD about a picture that may be in the user's own alphabet.
`ocr_pages()` then reads a page again where it may do better: an unsure turn, a Han page, vertical columns, an unsure
script, a Latin page's language. Each rule's measure stands at its constant.

- Never every pack at once: it was slower and never better than the page's own pack.
- An added reading has to fit the page's time. On an emulated Celeron with 4 GB, a scan of three turned, vertical,
  unsure or Fraktur pages takes 15-33 s, the OCR step up to 29.6 of its 30 s.
- A pack is named by what chooses it: `ownenv.OCR_DEFAULT_PACKS` (fetched for all), `ownenv._OCR_PACK` (the user's
  locale), `OCR_SCRIPT_PACKS` (OSD's script), `intl.script_pack()` and `intl.LATIN_WORDS` (a text). The default packs
  and their sizes also stand in `README.md`, `references/documents.md` and `ownenv._size_note()`.

## Measured

What a change of the OCR is compared with (`ROADMAP.md`, ocr-reading), and where `README.md`'s OCR figures come from:
the characters read wrong (CER) and the seconds a page, with tesserocr 2.13 and tessdata_fast, pages at 150 dpi, one
engine started a reading, for an English user. Neither the pages nor a script of the measurement is in git.

**Made pages**: Wikipedia's article on the Moon in 24 languages, an A4 page in two fonts each, clean and as a mediocre
office scan (skew, blur, noise, JPEG), each an image-only PDF. On ten of the languages, 40 pages:

| packs | CER | s a page |
|---|---|---|
| English alone | 46.7 % | 0.95 |
| all ten at once (Korean 35.3 %) | 5.6 % | 5.22 |
| chosen per page | 1.4 % | 2.15 |

**Real scans**: proofread pages of Wikisource with their scans from Commons, the text being the proofread wikitext
without its markup; some are turned by 90, 180 and 270 degrees. CER without and with the rules for turned, vertical,
unsure and Fraktur pages:

| pages | n | CER without -> with | s a page with |
|---|---|---|---|
| turned copies of 14 pages | 42 | 67.0 -> 21.6 % | 2.20 |
| vertical: Japanese, Chinese, Korean | 13, 7, 7 | 95.1 -> 53.3, 121.1 -> 66.9, 101.4 -> 94.1 % | 2.83 |
| made vertical (the Moon article in columns) | 10 | 95.1 -> 13.8 % | 5.15 |
| script OSD is unsure of or wrong about | 6 | 90.2 -> 46.4 % | 4.75 |
| Fraktur | 17 | 31.5 -> 20.7 % | 2.84 |
| other horizontal, German in Antiqua among them | 42 | 21.6 -> 21.6 % | 1.55 |
| made, 24 languages | 176 | 5.4 -> 4.9 % | 1.71 |
