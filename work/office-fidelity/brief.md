# What a Word, Excel or PowerPoint file holds beside its words comes through

Item `office-fidelity` of `ROADMAP.md`. You are in charge of the whole piece. You work on the branch `office-fidelity` in
a checkout of your own and commit there; the lead merges.

## What it is for

On 114 real files the skill keeps nearly every word of an Office document and loses what stands around them: percentages
come as fractions, long table rows are cut inside a cell, half of the links' addresses, notes' places, charts, headings
and lists are gone, hidden sheets and comments are not told, and a `.doc`, `.xls` or `.ppt` is answered with "there is no
text to read". A researcher then quotes a wrong number or a draft. The developer approved three portions of mends on
2026-12-29, each measured before and after.

The measurement and its prototype are in the maintainer's notes of this machine: the lead's message names the folder
(`M` below). `M/report.md` is the base of this work: its table of 21 faults has, for each, the place in the code, the size,
what can go wrong with it, and the figures before and after. Read it whole, then `M/proto/` and `M/check/`.

## The three portions, in this order, each finished before the next

- **A. False answers and hidden things told**: rows 1 (the old formats are named, not read), 4 (a hidden sheet is told at
  its heading; hidden rows and columns too), 5 (slide titles), 10, 11, 13.
- **B. Numbers and sources**: rows 2 (values as shown), 3 (long rows), 6 (charts, SmartArt), 7 (links), 8 (notes tied), 9,
  12 (cell comments).
- **C. Word's headings, lists and automatic numbers**: rows 14, 16, with 18 and 21: as one reader of the document's XML,
  if that costs less than mends beside python-docx; then see whether python-docx can leave the environment.

Not in it: reading `.doc`, `.xls`, `.ppt` (row 17: `old-office-formats`); one form for all tables (`table-form`, open with
the developer: leave the form of each kind as it is, but escape what breaks it). Rows 15, 19, 20: say in the report what
you advise; do 15 if it is as small as the report says.

## Constraints and tricky places

- **A wrong number is worse than an ugly one, and none is better than a wrong one**: a number format that the code does
  not surely know gives the stored value; an automatic number that is not sure is left out. The list of formats is
  checked against LibreOffice (in WSL Debian it is installed), and so are Word's numbers.
- **Row 3 changes `answer.split_long_lines()`, which every page's lines pass**: old code against new on the saved pages
  (`docs/tests.md`). No line of `content.md` may move after the first answer. Another branch (`caller-size`) changes the
  same file's sizes: keep your change in that one function.
- Files are untrusted: bounds on every count and size, no quadratic scan, a broken or hostile file never raises and never
  outlives its time; what is left out for a limit is told. The prototype has none of this. `ARCHITECTURE.md`, A child
  process and The deadline; `docs/documents.md`.
- Python 3.8, the standard library for what works without `--setup` today; a file read today without `--setup` is still
  read. The environment changes only through the pinned lock (`docs/setup.md`), if at all.
- What the answer now tells (hidden, commented, not shown) is said once, short, where the agent meets it; new markers and
  signals are named in every place that `docs/adding.md` lists.
- What `README.md` and `references/documents.md` promise is kept, and says what is new; what is still left out is said
  there too (`docs/documents.md` as well). `CHANGELOG.md` under Unreleased.

## How it is judged

- First, bring what is needed to repeat the measurement into `work/office-fidelity/measure/` (report, scripts, the list of
  files with addresses and licences), without this machine's paths and without any address that is not of a public
  document; the files themselves go into the corpus folder outside git that the lead's message names, with an index.
- After each portion: the same measurement on the same 114 files, before and after, by kind; and **twenty files that
  nobody has looked at**, drawn by the same rule, once at the very end.
- Every number that differs from LibreOffice's is looked at by hand.
- Tests that fail without each mend (`tests/formats.py`, `tests/docreaders.py`, `office_fixtures.py`); the suites that the
  change touches; the lint; a review by a separate Opus agent after each of B and C, and of what you changed after it.

The report: `report.md` here, short, by portions, with the figures; ready lines for `ARCHITECTURE.md`, `ROADMAP.md`. Your
state: `state.md` here. The repository is public: nothing personal in it.
