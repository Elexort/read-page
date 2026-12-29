# Documents: raised figures, a PDF's table that comes one cell a line, three libraries less

You are in charge of the piece: you decide how it is built within the bounds below, start your own reviewer, report once. The
developer approved all of it on 2026-12-29.

## The parts

1. **Raised figures.** A superscript is written flat, so 10⁶ K reads as "106 K": a wrong number told as right. `^` before a raised
   figure that joins a digit (`10^6`) and before a note's figure after a word, as formulas have it already; `m3`, `1st` stay as they
   are. In every reader of documents: Word, Excel, PowerPoint (`officexml.py`), ODF, RTF, EPUB (`docreaders.py`), and in a PDF's text
   if PyMuPDF tells what is raised (measure: how often it is right, what it costs). One rule in one place. A web page's `<sup>` is not
   yours: it comes with the rework of the page's text, which will use the same rule. The measurement and the count:
   `work/office-fidelity/report.md`.
2. **A PDF's table that comes one cell a line.** Question x5 of `local/firecrawl-research/kit/questions.json`, and p4's neighbour: the
   table step laid out another table of the file and not this one; an agent read four places to put one row together. Find why, by the
   file, then how often it happens on others (`corpus/pdf`, `local/firecrawl-research/pdf-library/`), and mend the cause by a rule for
   all, not for this file. Today: whole rows on 73 % of the tables of papers and 99 % of printed ones: neither may fall. The
   time of the table step is bounded (`docs/documents.md`, `docs/deadline.md`): say what the mend costs.
3. **NUL characters** in a PDF's text make `grep` call `content.md` a binary file (p4): out of the text, for every kind of document.
4. **python-docx, openpyxl and python-pptx leave `--setup`**: nothing in `scripts/` uses them since the skill has its own reader. The
   places: `work/office-fidelity/report.md`, To decide; `docs/setup.md` on how the set of packages changes (`tools/setup_lock.py`,
   `scripts/setup-lock.txt`, `envsetup.py`), README's list of what is installed, the setup report, the suites that make their files with
   them (a suite may need them still: they then stay a tool of the tests, not of the skill). What an environment made before does.

## Ask before doing it

A library or a component more; a change of how tables are written; anything that makes a PDF's read slower by more than a tenth.

## How it is judged

- Raised figures: the twenty files of the last blind reading and the corpora: each figure that is raised in the file by its own XML
  comes with `^`, none that is not; the words else the same, old code against new.
- Tables: the measure of `pdf-library/` before and after, and the file of x5: its rows whole in the first read.
- `--setup` in an empty folder (`READ_PAGE_HOME`), removed afterwards, on Windows and in WSL: it ends well, the skill reads the three
  kinds of file by it, and how many MB and seconds less.
- The suites touched, the lint. A review by a separate agent on your model (`general-purpose`, Opus, high), given this file and the change.

## The frame

As in `work/now/discussions/brief.md`, The frame; the worktree and the branch are named `numbers-and-tables`, the folder is this one.
