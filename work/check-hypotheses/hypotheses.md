# Hypotheses, each with what would settle it

1 came from the survey of the code at 74c2bb9, 4 to 8 are old ideas that the developer wants checked and not dropped
(2026-12-26). The result decides: what is adopted becomes work, what is not leaves its reason in the document
named.

## 1. Chinese and Japanese pages' words are better counted by characters

- Today words are counted by spaces in the pick between extractors (`text_score()`), in the thresholds of the weak
  text and in the published `content.words`; each character is a word in the status rules (`words_of()`); two
  characters are one, on purpose, in `login_words()`. 50 Chinese sentences are 700 words by one way and 1 by the other
  (ran), so between two extractions of a Chinese page the number of headings decides, not the text. The two halves of
  `cover`, the share of the page's words that the text has, both count by spaces.
- **Hypothesis**: `words_of()` for the pick and for both halves of `cover`, in one commit (one half alone would call
  nearly every such page a fragment), makes no pick worse. `login_words()` stays.
- **What settles it**: `tools/measure.py` over the saved Chinese and Japanese pages, each changed pick read. Not one
  may get worse. The published `words` changes a number that others may read: the lead would change it too and say so
  in the changelog; the developer's word on it is asked with the result.
- About 15 places. The reason goes to `docs/extraction.md`.

## 2. Decided: a second read of a page that is being read

- It went to `ROADMAP.md`, mcp-one-answer.

## 3. Decided: a page read past its certificate gets no cookie

- Adopted in 0.5.5: `docs/fetching.md` has the rule and what it costs behind a proxy that opens TLS.

## 4. A big PDF read in two steps (the hybrid read)

- Lay out what the first answer prints, the rest behind it. Found feasible and shelved: only the time to the first
  answer gains, by an estimate, and whoever opens a big PDF mostly means to read it whole. Its form, its measurements
  and what is owed before it are in `hybrid-read.md` beside this file; the window read it comes from is in
  `docs/documents.md` (A PDF read window by window), its code on the branch `keep/window-hybrid-base`. In a terminal its
  helper would outlive the read, which no worker of a read may today.
- **What settles it**: how often a long PDF's read goes past its first answer, counted from agents' logs. If it mostly
  does, the idea is dropped, and the branch and `hybrid-read.md` with it.

## 5. The skill opens a page's tabs itself

- Measured: most of what a click shows is in the HTML already, and 37 of 90 hidden tabs have no panel there; its cost,
  its traps and what it would take are in `clicking.md` beside this file. `ARCHITECTURE.md`
  (What the skill promises, and what it does not do) has no click: that is about an act the caller asks for, not this.
- **What settles it**: count, among the pages that agents were sent to in the test rounds and the rows of
  `docs/sites.md`, how many asked facts stand only behind a click. A few pages of documentation do not pay for the
  browser on every page that has a closed control.

## 6. A browser for a bare Linux: Lightpanda, or the system's Chrome

- A system Chrome or Chromium is found already (`browsers()`), and `--setup` brings a browser of its own. Lightpanda
  is not tried.
- **What settles it**: on a bare Linux container, the pages of the acceptance bench that need a browser read with
  Lightpanda and with `--setup`'s: the texts, the time, the size, and whether the reader's guard can stand before it.
  It is worth having only where `--setup`'s browser cannot be installed.

## 7. A neural engine and preprocessing for OCR

- An idea without a task so far; tesseract is what `--setup` installs (`docs/ocr.md`, The engine).
- **What settles it**: one engine that runs on a CPU, and one preprocessing step (deskew, denoise), over the scans of
  `docs/ocr.md`, Measured: the characters read wrong, the seconds a page on a weak laptop, the megabytes added. The
  bar is set before the run.

## 8. MDX containers unwrapped in a site's own Markdown

- MDX tags (`<Frame>`, `<Note>`, `<Accordion …>`) stand in the text of platform.claude.com's pages. `docs/sites.md`
  calls it by design: a site's own Markdown is passed through. The old plan: well-known MDX containers unwrapped if
  that measures worth it.
- **What settles it**: the saved pages served as Markdown: how many carry such tags, the bytes they take, and whether
  a small model answers better without them. If it is adopted, the row of `docs/sites.md` stops being by design; if
  not, this goes.
