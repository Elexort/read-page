# Roadmap

What read-page has put off: planned work, things that wait for a measurement, ideas, and what waits for the
maintainer's word. An item may stand here with no date and no version. One that is taken into work leaves this file;
done, it is in `CHANGELOG.md`; turned down, it becomes a line of `DECISIONS.md`.

## Next: 0.5.5

- A harness that cuts a result's middle near 10 000 bytes and keeps the whole in a file: its form in
  `READ_PAGE_TEST_CUT` and in the contract suite, and what SKILL.md says of `--chars` and a cut, measured on agents
  under a cut of that shape.
- A video with many dubs still takes its whole 20 s: ask for the chosen tracks alone once the video's info is in.
- A page's date on top or in the header. First count the pages whose first lines lack a date they carry.
- The other scanners that may go quadratic on tags never closed: time each at n and at 4n.
- Why the extractor's pick prefers `main` to defuddle on one article, and whether a rule for it costs another
  page.
- A desktop's copy of a responsive pair given back inside an article alone. Taking `hidden` out wherever a
  desktop width shows the element was measured and not adopted: 98 of 2 158 pages changed, two texts for the worse.
- The status rules read the first `<h1` as a pattern finds it, one inside another tag's attribute too: make them
  read the page's real heading. html2text writes `**word** , text`, with a space before the comma.
- The headline put on top of a text that lacks it: its test for "the text says it already" is loose (four fifths of
  the title's words anywhere in the first thirty lines), so some pages get no headline.

## Planned, each measured first

- Tabs made of radio inputs and CSS alone, button groups outside a table's header, the short panels of a tab box an
  extractor drops.
- A scan's pack chosen by its language, not by its script alone: Ukrainian, Belarusian, Serbian, Bulgarian, Persian,
  Urdu. Turkish and Vietnamese in the choice of a Latin pack.
- A table's caption known in more than five languages.
- A label that spans rows repeated down the rows it spans, in a PDF's table.
- A page whose content only its scripts draw: its own notice brought forward.
- Price cards an extractor drops whole. First count the false finds: menus with prices, offers, ads.
- A title as a sign of a sign-in page.
- Text with no charset declared, taken for windows-1250 when charset_normalizer is present: Czech was wrong in 3 of
  3 lengths, and Greek, Thai and Hebrew were read as Cyrillic.
- A PDF's own outline as its headings.
- Fraktur read at 300 dpi: 27.8 % of the characters wrong falls to 16.2 %, and no other script gains.
- A scan longer than three pages: the first three are read by OCR and the others are named. Reading on was built
  window by window and shelved, because it moved lines: it wants a way that moves none.
- A bar chart read by `--ocr N` lost its rows when the second pass turned its coloured bars black. Check first that
  it still does.
- Two doubts of a review, neither measured: a sentence in brackets that starts with `next` and holds a colon may
  blank the code line under it; defuddle may drop hidden prose that is no tab.
- A rhythm for moving `--setup`'s pins to newer versions, and a CI run on a schedule: neither is set, and CI runs on
  a push alone.
- A line in SKILL.md on handing the reading of many pages to a subagent: an A/B on a small model first, and no
  growth of the file.

## Needs a machine or an account that is not at hand

- The rights of a home folder under the user's profile, and of every folder above a home: another Windows
  account. Open: refuse such a home, or warn.
- A home's ACL on macOS: a Mac.
- A real weak laptop and a real Chinese Windows (its console and locale, tesseract.exe and lynx under it), once
  before a release.
- macOS's own OCR, for macOS 14 and older.

## Ideas, not promised

- **Text in pictures, the middle way.** The pictures of a printed window that look like text are read by OCR within
  a time budget, and the text stands beside the marker, labelled. It was built with the window-by-window PDF read
  and never merged; `--ocr N` reads a picture on demand meanwhile.
- **A hybrid PDF read**: lay out what the first answer prints, the rest behind it. Found feasible and shelved: only
  the time to the first answer gains.
- **Local classifiers** for statuses, walls and text addressed to agents, in place of phrase lists: small models
  trained by others, a second at most on a laptop, 50 to 100 languages, an optional part of `--setup`. Settled so
  far: what is found to be an injection is taken out whole, no generative model is the judge, nothing goes to a
  third party. To be adopted it has to find more than the phrase lists do, at 99 % precision or better for any
  change of a status. Open: whether `--setup` then gets a light form without its heavy parts.
- **A mark of its own on each answer's frame.** Postponed while injections do not get through.
- **The skill opening a page's tab itself.** Measured: most of what a click shows is in the HTML already, and 37 of
  90 hidden tabs have no panel there.
- **A walled page read from the web archive**, or the archive named in its advice. First count how many
  walled pages have a copy, how old it is, and whether the copy is the wall itself. For it: two of three models
  found the right answer in the archive by themselves. Against it: a copy is old, reads like the live page, and
  adds about 20 s.
- **A status of its own for a paywalled page**.
- **Tables**: how a small model reads each form a table can take; other table engines on the 111 tables with known
  cells; a round of agent tasks on documents nobody knows by heart.
- **OCR**: preprocessing, a neural engine.
- **A browser for a bare Linux**: Lightpanda, or the system's Chrome.
- **Test profiles by group of tools.**
- **A round of research tasks by other families of models**, on free models: the stress rounds so far ran on one.
- **The rules of read-url, the skill this one replaced, walked one by one**: each carried over or turned down.
- **Video.** How to read a video better is looked at much later, when everything more important is done. Known so
  far: a video is read through its subtitles alone; local speech recognition was no better where a platform
  has a track (8.9 % of words wrong for the automatic track, 10.9 % for Whisper small, 43 clips) and adds 287 to
  345 MB.
- **`--setup` with its steps overlapped.** Measured at 7 to 19 % sooner on weak machines, under the 15 % set
  beforehand, and not adopted. To be measured again after 1.0.

## Toward a release

- A README for a reader who skims.
- A GitHub Release and an announcement near 1.0, on the maintainer's word.
