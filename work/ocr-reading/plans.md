# OCR: what is planned, and two ideas

Each is measured first, on the scans of `docs/ocr.md`, Measured.

- **A scan's pack chosen by its language**, not by its script alone (`intl.script_pack()`): Ukrainian, Belarusian,
  Serbian, Bulgarian, Persian, Urdu. Turkish and Vietnamese in the choice of a Latin pack.
- **A Han scan is read with `chi_sim` first even for a user who named `chi_tra`**, and with `chi_tra` only while that
  reading's confidence is under 90 (`ocr_pages()`): whether the named pack first is as right, and sooner.
- **Fraktur read at 300 dpi**: 27.8 % of the characters wrong falls to 16.2 %, and no other script gains
  (`docs/ocr.md`, Rendering).
- **A scan longer than three pages** (`OCR_MAX_PAGES`): the first three are read by OCR and the others are named.
  Reading on was built window by window and shelved, because it moved lines: it wants a way that moves none
  (`docs/ocr.md`, The engine).
- **A bar chart read by `--ocr N`** lost its rows when the second pass turned its coloured bars black at its cut of
  120 (`OCR_DARK_ON_LIGHT`). At 100 a made chart read all four rows, and on 33 pictures of text the cut at 100 gained
  4 words and lost 1 in the same time. Check first that it still does.

## Ideas, not promised

- **Text in pictures, the middle way.** The pictures of a printed window that look like text are read by OCR within a
  time budget, and the text stands beside the marker, labelled. It was built with the window-by-window PDF read and
  never merged (the branch `keep/window-hybrid-base`; what it gained and cost: `docs/ocr.md`, Text in pictures beside
  their markers); `--ocr N` reads a picture on demand meanwhile.
- **macOS's own OCR**, for macOS 14 and older, where tesserocr has no wheel (`ownenv.ocr_here()`): needs a Mac.

A neural engine and preprocessing: `check-hypotheses`, 7.
