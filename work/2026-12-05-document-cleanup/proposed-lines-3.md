# Proposed lines, Part 3

Lines for files that are not Part 3's to edit, the pointers that must follow the move, notes for Parts 1 and 2, and
questions. Each DECISIONS and ROADMAP line was checked against the current working tree's `DECISIONS.md` and
`ROADMAP.md` (the fourth agent's, not committed): none of them says it yet.

## DECISIONS.md

Under "PDF and documents":

- **`--setup` installs neither markitdown nor pandoc; the skill's own readers read EPUB, ODT, ODS, ODP and RTF.**
  markitdown read no EPUB better than the readers and cost 16 packages and 74 MB of the environment; pandoc cost 41 MB
  of the download and 226 MB on disk on Windows, and on 52 files lost endnotes, chapter headings, tables and every
  non-Latin RTF, 6-17 times slower as a converter. A machine's own pandoc, then its markitdown, stay the last resort
  for an office file the readers give nothing for (`docs/documents.md`).
- **`find_tables()` with the layout model switched on is not used**: its cells came out scrambled. The model gives
  the box and the grid, the page the words (the line that is there).

Under "OCR":

- **`--setup` fetches the packs of the ten languages with the most web text and of four scripts English reads as
  nothing**, then the vertical packs and Fraktur's, and the user's own. The ten by Common Crawl's pages (Korean in
  place of Italian: English reads Italian at 1.3 % CER and Korean not at all); the four by share of the web times the
  CER their pack saves (Arabic, Greek, Thai, Hebrew, above any Latin-script language left out and Hindi). The
  figures: `docs/ocr.md`.

A new section "Video", or under "One read":

- **A video is read through its subtitles alone.** No local speech recognition: where a platform has an automatic
  track, Whisper small was no better (8.9 % of words wrong for the automatic track, 10.9 % for Whisper small, 43
  clips) and would add 287-345 MB to `--setup`. No OCR of a video's frames: a few dozen slide words a lecture, half
  of them noise. No index of a video and no raw stream: the caller searches the transcript (`docs/video.md`).
- **yt-dlp alone is not pinned**: the sites change under it from week to week. `--setup` and a video read every three
  days take the newest release that has been out three days, never an older one than installed (`docs/pins.md`).

## ROADMAP.md

- The "Video" idea (line 225 or so) repeats the speech-recognition figures. Once DECISIONS has the line above, it can
  keep its plan alone: "How to read a video better is looked at much later, when everything more important is done
  (`DECISIONS.md`: what was measured and turned down)."
- Under "Ideas, not promised", from the old video.md's table of what would add capability (the two lines it held that
  were not decided against):
  - **A video's speakers named** (diarisation) for interviews and hearings: pyannote or WhisperX, tens of MB and a
    Hugging Face token; a heavy dependency, with licence questions.
  - **A transcript translated** (a Japanese video read in Russian): a paid call; a product decision before code.
- Not proposed: the old open question "a hard cap: a video longer than N minutes is not transcribed". Nothing is
  transcribed, so it has no object. The lead may overrule.

## Pointers outside Part 3's files

What the working tree shows now, and what still needs a change by its owner:

- `references/answer.md` (Part 2): already points to `documents.md` and `video.md` without the old anchor. Line 562
  (`--ocr N`'s languages) could point to `documents.md#the-language-packs`, where they are listed.
- `references/engines.md` (Part 1): its links to `documents.md#the-language-packs` and
  `video.md#which-subtitle-track-is-read` resolve. Its old OCR and subtitle text (HEAD 423-454, 477-622) is now in
  `references/documents.md`, `references/video.md` and `docs/ocr.md`.
- `docs/deadline.md` (Part 1), line 144: it points to `docs/documents.md` for the table processes ("The model's time"
  and "How many processes"); it resolves.
- **Part 1, the cut archive**: `docs/deadline.md` 163-167 already says an archive cut in transit is read from the
  members that arrived whole: nothing in Part 1's files should say "a cut ZIP is not mended" (the old engines.md 672).
- **Part 1, `docs/extraction.md`**: the old documents.md 103-108 (trafilatura ignores `include_images=True`; the call
  is kept; picture markers depend on the extractor) was not placed by Part 3. Checked true with the pinned
  trafilatura 2.2.0. It belongs with HTML extraction if Part 1 wants it.
- **Code comments that name old places** (not Part 3's to edit; the lead's or a later change's):
  - `scripts/envsetup.py` 62: "both A/Bs are in references/documents.md" -> `docs/documents.md`, Why no markitdown
    and no pandoc.
  - `scripts/readpage.py` 8699, `doc_text`'s docstring, names `references/documents.md` for the same ->
    `docs/documents.md`.
  - `scripts/ownenv.py` 188 (`OCR_DEFAULT_PACKS`' comment): "references/engines.md" -> `docs/ocr.md`.
  - `zip_images()`'s docstring is stale where it says the pictures have no place in the text: DOCX and PPTX pictures
    stand where the document has them.
- `README.md` 563-564 and `SKILL.md` 131 name the files, not sections: they still hold.
- **`CLAUDE.md`'s map** (the lead's): three lines for the new standing documents, if the map lists every `docs/`
  file:
  - `docs/documents.md`: how a document is recognised, converted, laid out and salvaged - a PDF's tables and their
    processes, the office and the skill's own readers, archives, a document's pictures, Google's export, and why no
    markitdown or pandoc. Read it before changing any of them.
  - `docs/ocr.md`: where OCR runs, a text PDF's scanned and garbled pages, how a page's packs are chosen, the packs
    `--setup` fetches and why, and the measurements behind each rule. Read it before changing OCR or its packs.
  - `docs/video.md`: the yt-dlp call, which subtitle track is read, the subtitle formats, rolling captions, the
    census the rules rest on, yt-dlp's own update, and what is not done for video. Read it before changing a video
    read.

## Questions for the lead

1. **DECISIONS.md, "Without a hash, on purpose: yt-dlp and what it brings".** The code holds yt-dlp and what it brings
   in beyond the lock to the SHA256 pypi.org publishes (`ytdlp_plans`, `--require-hashes`); only where pypi.org does
   not answer does TLS alone stand (`docs/setup.md` says so). The line reads as if no hash were checked. It is a
   decision's line, so Part 3 did not mend it; "not pinned, held to pypi.org's published hashes" would match the code.
2. **`READ_PAGE_OCR_LANGS=chi_tra` is read with `chi_sim` first.** In `ocr_pages`, a page whose packs are `chi_sim` or
   `chi_tra` alone is read in the Han order (`han = ... use in (["chi_sim"], ["chi_tra"])`) even when the user named
   the pack; `chi_tra` reads it again only while `chi_sim`'s reading is under 90. `docs/ocr.md` describes the code as
   it is. Is that intended (chi_sim's confidence tells a traditional page) or should the user's word stand alone?
3. The schema's root description now says which objects are not listed field by field (`video`, `archive`, the
   items of `candidates`, `missing`, `improve`, `chain.skipped`), where it said a test fails on a field missing here.
   Keep, or say nothing of them?
