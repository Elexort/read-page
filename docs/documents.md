# Documents: how the skill reads them

Read this before changing how a document is recognised, converted, laid out or salvaged: a PDF's text and its
tables, `--alternate` on a PDF, the office readers, the skill's own readers in `scripts/docreaders.py`, archives and
their members' names, a document's pictures, Google's export. What a user of the skill sees of all this is in
`references/documents.md`; OCR is in `docs/ocr.md`, video in `docs/video.md`. Each step's timeout, beside every other
step's, is in `docs/deadline.md`; the versions `--setup` pins, and the figures measured with them, in `docs/pins.md`.

## Recognising a document

`detect_kind(body, ct, path)` in `scripts/readpage.py`: the magic bytes win (`%PDF`, `PK`, `{\rtf`), then
`Content-Type`, then the extension; where the bytes and the header disagree, `signals.type_conflict` says so.
`zip_subtype()` names an archive from its own table of contents, and an archive's `mimetype` member decides between
EPUB (`application/epub+zip`) and ODT.

A file on this machine is read by `read_local_file()` and goes through the same converters, with no network step.
Why MCP's `read` opens only the skill's own folders is in `docs/mcp.md` (Protocol notes).

**A document behind a browser step** (`browser_step()`). An address that looks like a document and answers with a
page of a few words and a script - PMC's supplementary PDFs answer "Preparing to download ...", a proof of work the
page's script solves before it sets a cookie - is loaded in the browser first. It was passed when the page went on to
a download, or left its words for an empty document with no download the browser told of; then the server is asked
again with the browser's cookies, and its answer counts when it is the document. `signals.browser_step` keeps what the
page said. No step a person takes is taken: a challenge to solve, a form, a click stay what they are. The browser,
its guard and the other challenges it passes are in `docs/fetching.md`.

## The converters

| Kind | Converter | Code |
|---|---|---|
| PDF | PyMuPDF (`pymupdf`, about 0.02 s a page), else `pdftotext -enc UTF-8` | `doc_text()` |
| a PDF's tables | pymupdf4llm's layout model, in processes of their own | `pdf_tables()`, `scripts/pdftables.py` |
| PDF with `--alternate` | pymupdf4llm's Markdown, in the same processes | `pdf_markdown()` |
| DOCX, PPTX, XLSX | python-docx, python-pptx, openpyxl (0.17-0.4 s a document) | `office_fast()`, `office_plain()`, `docx_para()`, `_xlsx_lines()`, `docx_notes()` |
| EPUB, ODT, ODS, ODP, RTF | the skill's own readers, the standard library alone, in a process of their own | `own_doc()`, `scripts/docreaders.py` |
| a plain ZIP | the members' list, then up to 30 members through the converters above | `zip_text()` |
| an archive that does not open whole | its whole members, read from their own headers | `zip_whole()`, `zip_salvage()`, `zip_mend()` |
| what the readers above give nothing for | a machine's own pandoc (its output cleaned by `clean_pandoc()`), then its markitdown | `doc_text()` |

`--setup` installs neither pandoc nor markitdown (`scripts/envsetup.py`, beside `TOP`); the measurements that decided
it are below, in [Why no markitdown and no pandoc](#why-no-markitdown-and-no-pandoc).

## PDF

- **The text layer.** `doc_text()` reads each page with PyMuPDF. A PDF whose text averages under 20 characters a
  page has no text layer: it is a scan (`docs/ocr.md`). Otherwise each page is looked at for a scan or a text layer
  that is no text (`pdf_scans()`, `docs/ocr.md`).
- **Page markers.** `pdf_join()` puts `[page · 12]` where a form feed stood, `[page · printed iv · 4]` where the
  page's label (`pdf_labels()`) is another number, and what more there is to say of a page before its number
  (`[page · recognized by OCR, may be misread · 5]`); `PDF_PAGE_MARK` matches them. The text keeps the lines it had,
  and one more a page; a PDF of one page with nothing to say of it is its text alone. The advice names a PDF's pages
  (tables left, scans), and before the markers an agent could find none of them, nor cite a figure's page.
- **The outline of a long PDF with no headings** names each block by its page and its first words past its running
  header: `answer.page_marks()` takes a line that `RUNNING_PAGES` (3) pages or more start or end with, among each
  page's first and last `RUNNING_LOOK` (2) lines, for a running header or footer.
- **A PDF that does not open whole** (`pdf_broke()`): cut when it ends without its `%%EOF` in its last `PDF_END_LOOK`
  (1 024) bytes, where readers look for it; damaged when it ends so and no page of it opens. The pages that opened are
  read; `pdf_advice()` writes what gets the rest. A cut file's pages that opened with nothing on them - no picture, no
  drawing (`pdf_drawn()`) - are no scan: MuPDF 1.26 opens the page tree in a PDF's first 200 bytes as its 8 empty
  pages, where 1.28 opens none.

## A PDF's tables

PyMuPDF's text has a table one cell a line, and a reader has to guess which number belongs to which row. The pages
that look like they hold a table go to pymupdf4llm's layout model (`scripts/pdftables.py`), and its tables stand in
place of the blocks they cover; the rest of the page is PyMuPDF's text. `READ_PAGE_SKIP=tables` turns the step off.
It runs on every read, for nothing lighter that was measured reads a table (Measured, below).

### Which pages are asked

`pdf_tables()` asks the pages with a caption line (`PDF_TABLE_CAPTION`, `pdftables.CAPTION`: Table 3, TABLE IV,
Таблица 2), `PDF_TABLE_NUMBERS` (12) lines that are one number (`PDF_TABLE_NUMBER`: its thousands may be grouped by a
space, a no-break space or a thin one, "452 939"; a year beside a number is no such line), or `PDF_TABLE_RULES` (8)
horizontal rulings. A page over `PDF_TABLE_PATHS` (8 000) vector paths or with `PDF_TABLE_WORDS` (2 000) words in one
block is not asked in a read's time and is named `heavy`; `--download` asks it. Measured on 398 pages of 29 PDFs and
made pages: 20 010 separate strokes (a scatter plot drawn point by point) held the model 20-27 s, while no page of
the corpus has over 4 975 paths; 2 000 words of 3 pt numbers in a block took 0.56 s, 3 000 1.8 s, 6 000 9.6 s, and the
corpus's largest block has 976. The counts do not catch every slow page, so a process still at work when the time is
up is killed: a page of 5 010 strokes, 20 s in the model, ends a read in 2.2 s at a deadline of 2 s and in 10.8 s at
55. After the time ran out, pages are judged by their text alone (`more`): one with rulings only may look like a
table and not be named.

### How a table is made

The model gives a table's box and its grid of cells; the page gives the words (`pdftables.page_tables()`). The
model's own cell text takes a character where more than half of it is inside a cell: it cut a word at a grid line
("1 Intr | oduction"), scattered a header's letters over two rows ("Cbid CN dl"), and dropped points and commas that
straddled a line ("5121" for "5.1.2.1", "$32200" for "$32,200"). So:

- Each cell gets PyMuPDF's whole words of the text blocks the table stands for: a block is the table's when half its
  words' centres are inside the box, and a caption's lines never are. Each word goes to the cell that holds its
  centre, else the nearest (`fill()`).
- A line of prose or a note that the grid's column lines cut at a mere space, where a cell holds two lines or more,
  stays text before or after the table (`cut_lines()`, `CUT_LINES`).
- Cells one header spans are joined by the gap between their words, `SPAN_GAP` (0.35) of a word's height; a word on
  its side by its line's direction, so a word on its side is no word of a phrase (`mend()`).
- **Rows** (`split_rows()`): two rows of the page that the grid holds as one are two rows again where one cell's
  lines are items of one kind (numbers, or one last or first word: "Correct Answer →" over "Incorrect Answer →") and
  the other cells' lines start beside them - or each line of every cell stands beside one of its lines, an empty cell
  no bar, and a cell of words holds two of them (`SPLIT_ROWS_ALIGNED`). In the header row only where its anchor is
  numbers alone (`SPLIT_FIRST_ROW`). Never by an anchor whose later lines are all in parentheses beside a name or a
  header that wraps (`ASIDE`): a value over its share, "1 234" over "(12%)", a year over its note's number, "2019"
  over "(1)", are one row.
- **Columns** (`split_cols()`): columns of the page that the grid holds as one are columns again where a row names
  each part with a word that is no number, the rows under it are numbers alone, and each part's words share an edge
  (`COL_EDGE`, 1 pt). A cell of two numbers under one name, "27.3 (0.4)" under "BLEU", stays one.
- A table whose box runs through a word of the page is left as text (`box_cuts()`, `BOX_CUTS`).
- A table stands in place of its blocks only when its cells hold exactly their words: a check against a word lost or
  put in twice, not against a word in the wrong cell.

`find_tables()` with the model switched on is not used: its cells came out scrambled (610.01 as "61001 .", PyMuPDF
1.28.2).

### Measured

The corpus: 94 tables of 9 arXiv papers whose cells are known (their HTML on ar5iv, 889 rows) and 17 tables printed to
PDF from HTML (250 rows); the score counts the rows that come out as a table row with each cell its own, with no time
limit.

| Method | papers' rows | printed rows |
|---|---|---|
| PyMuPDF's text | 0 % | 0 % |
| PyMuPDF's line-based `find_tables()` | 2 % (9 % with `refine`), with tables made of figures | 65 % |
| pdfplumber | 0-17 %, with thousands of rows that are no table | 48-65 % |
| pymupdf4llm without the model | 2 % | 64 % |
| pymupdf4llm with the model, its own cells | 68 % | 99 % |
| the model's grid, the page's words (what is built) | 74 % | 100 % |

Only this score, cell by cell, tells a table that can be read. A second one, the rows whose cells stand in order on
one line, is no measure of it: pdfplumber's line strategy scored 89 % of the papers' rows there, but its text glues
the words of a visual line together ("ScalingupConvNetsiswidelyused"), and its text strategy made 6 840 rows of no
table. `find_tables()` made tables of figures (the attention maps of "Attention", a letter a column).

With the page's words: 89 % and 100 % of the rows whole on one line, no word lost or added (the model's own cells:
187 words of PyMuPDF's text missing and 277 added on 29 PDFs), 142 caption lines of 142 (137), no line of prose cut
into cells. The box test leaves 7 rows unwhole that tables taking prose into cells would have made whole.
`split_rows`: 876 -> 892 of the corpus's 1 051 truth rows start a table row with their first three cells, nothing
else moved; its two rules for aligned lines and the header row made none of the 111 tables worse, and put GPT-3's
Table H.1's three pairs of rows and the WHO situation report's two countries apart. `split_cols`: the papers' rows
with each cell its own 654 -> 726 of 889 (GPT-3's Table H.1, its 30 columns in the model's 14: 1 -> 59 of 65); no
other table changed.

Under the default 10 s, the same on a quiet machine (GPT-3's 30 pages with tables took the model 8.5 s); on a busy
one 65-70 % and 73-78 % (not every page that looks like a table fitted; the model's own cells gave 62 % and 70 %
there). Two weak models asked for one cell of a printed table they cannot know by heart: one was right on 5 of 32 from
PyMuPDF's text and 16 of 32 with the tables, the other, a third of whose calls were lost to a rate limit, on 3 of 20
and 13 of 21; on the papers, whose numbers are widely quoted, the first was right on 32 of 37 either way.

### The model's time

`PDF_TABLES_SECONDS` (10) a read, all its PDFs together (the PDF, the PDFs of a ZIP, an archived copy), of the model's
own work: the step's seconds, its processes side by side, so two processes in them do twice the pages.
All the time the read has left was tried in its place and turned down: a PDF of 200 pages took 24 to 26 s.

- **The pace.** Each process says its pace every `pdftables.TICK` (0.5 s) and with every answer: its seconds at work,
  less those it waited for a page, over its CPU seconds, one CPU second a second at most however many threads spent
  it. `tables_pace()` takes theirs together, less the crowding they make among themselves on few CPUs:
  (processes + 1) over the CPUs, 1 at least. Two model processes on two E-cores wait 35-40 % of the time by each
  other alone (a pace of 1.50-1.61; one alone 1.07-1.08, two on two P-cores 1.09-1.10), which, taken for other work,
  kept such a step 15-17 s for the tables one process laid out in 10. Processes that other work slows by a tenth or
  more (`PDF_TABLES_SLOW`, 1.1) get as many times 10 s, within the read's deadline less `PDF_TABLES_RESERVE` (1.5)
  tails. Four reads at once on an emulated Celeron laid out none of a paper's four pages of tables in a fixed 10 s
  (the model's load alone took 11-14 s at a fifth of a CPU); by the pace all four, the step 18.8-23.2 s, the slowest
  of the four reads 30.2-34.9 s (29.0-31.9 before). A read with a CPU to itself keeps 10 s.
- **A hybrid CPU.** Windows runs a program that is not in the foreground as background (EcoQoS) and keeps its threads
  on the E-cores, which no affinity shows. Each process says the logical CPUs its working thread ran on
  (`pdftables.seen()`); where nine in ten (`PDF_TABLES_SLOW_SHARE`) of every running process's last
  `PDF_TABLES_PLACES` places are below the fastest class, the CPUs of those classes are the CPUs the read plans for
  (`tables_kept()`): EcoQoS puts a working thread on a P-core now and then. The 10 s are then a fastest core's: as
  many times as those cores take, measured once a read (`tables_speed()`, `hostmem.core_speed`) - the fastest short
  loop of Python on every physical core of the fastest class (`hostmem.CORE_SPEED_CORES`, eight at most), timed by its
  thread's own cycles with its power throttling off, against the fastest of five on the slower CPU of the processes'
  class they were on least. An i7-12700K's E-core takes 2.0-2.5 times a P-core's time; a run that shares its core with
  other work, which the pace counts already, does not move it, nor other work on half the P-cores; with every P-core
  thread busy it reads about 1.1. The read does not opt out of the throttling, for the user's foreground program keeps
  the fast cores: it takes a slower read for more tables (GPT-3's, another app in the foreground: 44 tables in 16.9 to
  17.4 s, against 17 in 12.9 to 13.1 s when one process did them).

### How many processes

The pages go to as many model processes as the CPUs and the memory hold, a page each from one queue, the tables in
page order, `PDF_TABLES_AHEAD` (2) pages sent before their answers so a process never waits for one.

- **The CPUs**: 85 % of those the read may use (its affinity, within a Linux cgroup's CPU quota), rounded half up,
  `(17 * cpus + 10) // 20`: 1-3 all of them, from 4 one stays free for the system (4 -> 3, 8 -> 7, 20 -> 17). Logical
  CPUs, an HT sibling running a process too. On a hybrid CPU that keeps the read off its fastest cores, the cores its
  processes really get (above). Never more processes than pages. Each process runs onnxruntime with the CPUs over the
  processes the read plans, `pdftables.THREADS_CAP` (8) at most; one alone, the CPUs, 8 at most. numpy's OpenBLAS runs
  on one thread in each: its threads' untouched buffers were 612 of a process's 731 MB of commit on 20 CPUs.
- **The memory**, the one guard: the processes together take at most `PDF_TABLES_MEM_SHARE` (80 %) of the free
  physical memory by what a process really uses (its peak working set) and, on Windows, 80 % of the commit left by
  what it reserves (its private commit). The commit limit, past which every program's allocations fail, is the
  danger, so the pagefile is counted as it is now, never as it might grow. All of it within a job's or a cgroup's
  room, the smallest up the cgroup tree (`scripts/hostmem.py`, the standard library alone). Windows answers for the
  read's own job, not for one around it, and in the environment every read has a job of its own (`docs/setup.md`, A
  read's start), so a limit that a sandbox around it sets is not seen there; a job that holds each process to less
  than one model process takes starts none, and a job's figure that does not answer is traced.
- **What a process takes**: `TABLES_PROC_RAM` and `TABLES_PROC_COMMIT`, 512 MB of each (640 MB of commit on Linux,
  which charges a process's private writable mappings, touched or not: 554 MB of VmData at GPT-3's last table page
  with 8 onnxruntime threads), or its own figure where that is larger. One that has laid a page out has the rest still
  to take, as it grows over its pages: in a run of eight processes over GPT-3's pages each had 232-261 MB after its
  first page and 300-371 at its last; one process alone over all 33 reached 450. A cgroup's room is counted by what
  is resident, a Windows job's by the larger of that and the commit, which a job charges. The figures hold for the
  versions the lock pins (`TABLES_PROC_MEASURED`); `docs/pins.md` says how they move.
- **Every read on the machine** counts its processes together through `tables-procs.json` in the cache's root
  (`tables_note()`, under its lock): each process by its pid and its start - Windows soon gives a pid to another
  process - with what it takes; those that ended are dropped. A read that starts a process takes its room in the note
  at once, under the lock (`tables_fit()`): two reads deciding together both counted it free.
- **When one starts.** Two start at once when two fit; more once the first say what they take after a page, as many
  as fit then, only while the pages left outlast a new process's load spread over those running, at most twice those
  that have laid a page out, and none while they wait for the CPU already (their pace over `PDF_TABLES_CROWDED`,
  1.5). One that runs out of memory gives its page back, and no more start.
- **When one fails.** A page a process ended at goes to another once, and is named when it ends that one too. Two
  processes that end while their model loads start no more, and the step stops with every page named. At the step's
  end one still loading, with no page, is killed; at the read's end the processes are told they have no more and are
  waited for together, `TABLES_CLOSE_SECONDS` (2) in all, then killed (`tables_close()`). A process watches the
  read's process and ends with it; where the OS does not let it (a sandbox that refuses SYNCHRONIZE on Windows),
  stdin's end ends it.

Measured against one process (two runs each): GPT-3's 33 table pages on a machine of 20 CPUs in 10.8-11.0 -> 7.0-7.3 s
with 8 processes; on 4 big cores 10.9-11.1 -> 7.6-7.7 s; on an emulated N100's four slow cores 12.6-12.8 ->
14.7-15.4 s, with 43 tables on 29 pages instead of 17 on 16; on two slow cores as before (12.8-12.9 s, 15 tables); on
a Celeron's budget 12.7-15.2 -> 15.7-16.4 s (16 tables instead of 13-14); a PDF of two table pages as before
everywhere. Four reads at once at 4 GB - a browser page, a paper with four table pages, a scan, a video - the same on
the four slow cores, and on the Celeron's budget the paper's read 27.9-35.8 s against 29.6-29.9 (the machine's
spread), all their tables laid out; the job's commit 1.0-1.6 GB of 4. A process start costs 0.15-0.22 s on a 20-core
Windows machine beside the model's own load of 0.7-0.8 s.

Processes are counted by logical CPUs, not by physical cores: by the cores (3 processes of 2 threads on four cores
with HT) GPT-3's 33 pages took 11 % longer than by logical CPUs (7 of 1 thread), and 200 pages of a datasheet 39 %
longer. A short PDF is no special case. Tried and not taken: an optimized model saved to disk, a stricter test before
the model, int8 weights, and onnxruntime's arena (9 % faster, twice the memory).

## A PDF read window by window: turned down; the hybrid read: shelved

The first was measured to bring a table-heavy PDF's first answer sooner; the second was found feasible, and its
gain is an estimate. Neither is in the skill. The window read was turned down: it made tables worse and moved lines of
`content.md` after the first answer, so that an outline's line numbers were no longer true, and a read to the end took
longer. Whether the hybrid read is worth its price is a hypothesis to check (`ROADMAP.md`, check-hypotheses). The
window read's code, text in pictures with it (`docs/ocr.md`), is the branch `keep/window-hybrid-base`; the test of a
detached helper on GitHub's runners is the branch `ci-detach`.

**The window read** laid out only the pages an answer printed, the others as later answers reached them. Measured on
2026-12-01 against the read of every page, on six text PDFs, a fast machine, `e4` and an emulated Celeron
(`docs/deadline.md`): the first answer came 1.4 to 6.4 times sooner (IRENA's statistics on the Celeron 16.9 -> 3.6 s),
but after it `content.md` held 1 of GPT-3's 44 tables, lines moved as pages were laid out, and a read to the end took
2 to 4 times as long (GPT-3 30 -> 118 s, IRENA 40 -> 134 s): each continuation started the layout model again (1.1 to
2.7 s). Laying out 3 s ahead after an answer won much of it back on the fast machine and next to none on the Celeron,
where the model's start took the 3 s; with 3 s of its own, counted from the end of the block's work, a read to the
end was sooner there on three PDFs (WHO's 142 -> 102 s) and slower on two (IRENA's 183 -> 202 s).

**The hybrid read**, the form those measurements point to: the first answer lays out its own window and prints only
what is final - its lines and `next: line k`, no total; an outline row past the laid-out pages carries its page, not a
line (`p.18  ## 13. Yield by variety`), with a line saying how to jump (`--from "13. Yield by variety"`) - while a
helper lays out the rest as the read of every page does and publishes `content.md` once, whole, the same bytes.
Measured for it on 2026-12-01:

- **A helper outlives its command.** Started with no inherited handles, in a process group or session of its own, it
  lived on while the command returned at once, in Git Bash, PowerShell, cmd, WSL's bash and a headless Claude Code
  agent's shell (past the agent's own end), and on GitHub's Linux, macOS and Windows runners, 3 of 3 each. Not tried:
  goose, Cline, Codex's sandbox, Cursor, a container; where a harness kills a command's children, the next call does
  the work itself. A read that stays on after its answer cannot work: a shell tool waits for the command's output to
  close.
- **How long a helper has.** After an answer, a Haiku agent's next tool call came 1.8 to 2.2 s later at the median
  (100 calls of 270 sandboxed runs), its own read of `content.md` 3.2 to 3.5 s later, over MCP 1.4 to 1.6 s. The
  rest of GPT-3's tables takes 4.5 s more on a fast machine and 10 s or more on the Celeron: an agent that asks the
  skill again can be made to wait, one that opens the file early itself is the one hole, and an agent with MCP alone
  has none.
- **The file while it is not whole.** 44 sandboxed Haiku agents, two made PDFs of 19 pages with the asked cell on page
  17 or 18, the file held back 8 or 20 s: none left the skill, whether the first answer named the file as today, named
  no file until it was whole, or named a stub. A stub is out all the same: agents wasted reads on it or never saw it
  (`docs/answer.md`, The lines around the text). Naming no file cost a wait inside a call that does
  work. The one failure in each of the two new arms had one cause: a sandbox refused the agent's `grep`, it took
  that for every command refused, and never ran the one under `next:`. A first answer that names no file needs
  `--json` to wait too (of 16 agents, 2 looked for the folder through it and 1 by a guessed path), the command
  under `next:` enough alone, and a line saying the files come with the next answer (not tested).
- **What it would not do.** Write a table later into the lines its plain text held: no page of 219 laid out in 40
  PDFs needs more lines than its plain text, but the rest of each range would be blank, 86 % of IRENA's `content.md`
  and 41 % of GPT-3's. Reserve a scan's lines ahead (`docs/ocr.md`, The engine): a scan's pages would be appended in
  order instead. Put a picture's text under its marker, which added 2 to 42 lines: a file beside the picture moves
  none.

Owed before a helper is switched on, for the CLI and for MCP: tests that every printed answer is wholly laid
out, that no printed line number goes stale, and that the final `content.md` is byte for byte the read of every
page's; agent rounds on jumping from an outline row with no line number, and in a sandbox that allows the skill's
command alone. A helper that outlives its read reverses the rule that no worker of a read does (one left behind
crashed the interpreter's exit on Windows). Over MCP
the server would keep the read's child until its piece is done, the child dying with the server.

## `--alternate` on a PDF

`pdf_markdown()`: pymupdf4llm's Markdown of the document - headings, its tables in its own way - in the model's
process, within what the read has left. A warm-up call of `PDF_MARKDOWN_WARMUP` (2) pages gives the model's rate
here (`PDF_MARKDOWN_PAGE`, 0.5 s, before any call said one); then calls of `PDF_MARKDOWN_CALL` (10) pages at most,
each to fit what is left, so the time's end costs one small call; with `--download` one call. The calls' headings are
levelled by the heading sizes of every call so far, as one call over the whole document would level them. A page too
heavy for a read's time and the pages no call reached stay PyMuPDF's text and are named. The text layer is judged
first (a scan goes to OCR), and the Markdown is taken only when it kept half of the document's words. pymupdf4llm
1.28.2 does not import without onnxruntime: then `--alternate` is PyMuPDF's text and says so.

Measured: 0.2-0.5 s a page. On five PDFs (three papers, a tax form, a NIST standard) 9-145 headings against none, the
same words within 4 % (the form +14 %). Levelled calls give a paper the Markdown of one call (Attention: no line
differs; GPT-3, BERT and the W-4 the same), NIST 800-63B's first page two headings a level higher (its largest
heading is on page 3). 600 pages of tables: 111 laid out in a 49.7 s read, the rest named; at one go it took 114-262
s. Four reads of GPT-3 at once on two slow cores (0.9 s a page and more) laid out none in 51 s with one long call,
26-27 of its 75 pages each in 50 s with calls of ten.

## The office readers

A table of these three comes as rows of cells joined by ` | `, where a page's, a PDF's and one from the skill's own
readers is a Markdown table: no reason is known, and one form for all is undecided (`ROADMAP.md`, table-form).

`office_fast()` feeds the bytes to python-docx, openpyxl or python-pptx (the libraries check the file's extension,
and the download is `raw.zip`).

- `office_plain()` gives a macro-enabled file, a template or a slideshow (`.docm .dotx .dotm .ppsx .ppsm .potx .potm`)
  the plain content type, and Strict OOXML the transitional namespaces, in memory; only the XML parts are carried, so
  a package's media are never unpacked and zipped again.
- **DOCX**: the body in its own order (`blocks()` in `office_fast()`): paragraphs, tables where they stand, the text of
  a content control (`w:sdt`) and of a text box after its anchor (Word's VML copy of a drawing's text box, its
  fallback, read once); a picture's `![](word/media/...)` in its paragraph, which `doc_pictures()` makes a marker.
  `docx_para()` reads a paragraph's runs inside a hyperlink, an insertion, a smart tag, a field or a content control
  where they stand (python-docx's text reads a paragraph's own runs and its links' alone), and its formulas (OMML)
  through `docreaders.omml_text()`, each one line in backticks, as an ODT's MathML is read: on 136 formulas all
  present, every construct and character kept, 42 % of the length of pandoc's TeX of them. `docx_notes()` reads
  `word/footnotes.xml` and `word/endnotes.xml` through `zipfile`, which python-docx does not see; a `w:t` is matched in
  linear time.
- **XLSX** (`_xlsx_lines()`): openpyxl takes a sheet's size from its `<dimension ref>` and pads every row to it - a
  sheet that says `A1:XFD1048576` made each of its million rows 16 384 cells, one that says `A1` was read as one cell -
  so the size is set aside (`reset_dimensions`): a row is its own cells, those past `XLSX_WIDTH` (1 024,
  `docreaders.WIDTH`) joined to its last, and the converter's clock is looked at every `XLSX_CLOCK_ROWS` (256) rows.
  A workbook cut short says where it lost its rows and sheets (`_xlsx_cut()`, below).
- **PPTX**: `## Slide N`, a group's shapes and a table's cells, a picture where the slide has it, the notes.

## The skill's own readers: EPUB, ODT, ODS, ODP, RTF

`scripts/docreaders.py` reads them with the standard library alone, in a process of its own (`own_doc()`:
`-I -S -B -X utf8`): a few KB of hostile file took gigabytes or minutes, and in the read's own process nothing could
stop it. A process start costs about 0.1 s on Windows. All the read's documents of these kinds share the
converter's `CONVERTER_TIMEOUT` (10 s); none with `--download`. The reader stops a little before the time, writes what
it read, and is killed at the time.

- **EPUB**: the spine in order through the OPF; each part through a tolerant tree builder.
- **ODT**: `content.xml` with `styles.xml`.
- **ODS, ODP**: the same reader, in the same process, with its caps and clock; the body decides which. A spreadsheet's
  `content.xml` is read as it unpacks, a MB at a time, and its rows are read as each one ends and then dropped, so a
  sheet costs what its rows hold, not what its XML holds (Excel writes an ODS cell in about 120 bytes). The plain
  reader, `docreaders.odf_plain` (paragraphs in order), is what is left when the reader breaks.
- **RTF**: the style sheet and outline levels, `\listtext`, `\cellx` columns, `HYPERLINK` fields, the font's code page
  before `\ansicpg`, `\uN` with its fallback. Pictures: an inline `\pict`, Word's `\*\shppict`, a floating shape's
  `\sp pib`, in hex or `\binN`, are written out (`rtf-pict-NNNN.png`, `.jpg`; `rtf_images()` takes them into `img/`),
  their alt text Word's `wzDescription` (a floating shape's too); Word's `\nonshppict` is the same picture as WMF and is
  passed over. A reader that breaks gives `docreaders.rtf_plain()`.

**Their caps** (the top of `docreaders.py`): `PART_BYTES` 32 MB a part unpacked; `TOTAL_BYTES` 128 MB an archive;
`RTF_BYTES` 128 MB; `SHEET_BYTES` 512 MB of a spreadsheet's `content.xml`, never held: its tree holds `HELD` (100 000)
elements at most past its styles, an open row `WIDTH` (1 024) cells, the text of the rest kept apart, so a row of
800 000 cells that took 365 MB takes 30; `CELLS` 250 000 a table's grid (spans and repeats included), `DOC_CELLS`
1 000 000 a document's tables, `ROWS` 20 000 a text's table; `SHEET_CELLS` 2 000 000 cells a sheet stores,
`DOC_SHEET_CELLS` 4 000 000 a workbook; of what repeats copy, 250 000 a sheet and 1 000 000 a workbook (not the 64 an
ODT's table is held to); `TABLE_BYTES` 32 MB of a table's text and `DOC_TABLE_BYTES` 128 MB of a document's, a
repeated cell counted as often as it repeats (one 64 KB cell repeated in 1 024 columns and 1 000 rows, 1 KB of file,
was 16 GB); `TAG_MAX` 8 KB a tag; `DEPTH` 100 of nesting; `PICTURES` 1 000 an RTF's pictures, `PICTURE_BYTES` 32 MB
each.

**Their memory**: `MEMORY`, 2 GB, where the OS can hold a process to it (`_limit_memory()`): RLIMIT_AS on Linux; on
Windows a Job Object's process memory limit, which the process puts itself in (its start 143 -> 154 ms, median of 20
under the environment's Python, ctypes' import most of it). A limit the OS refuses is in the read's trace,
`memory=not held`. None on macOS: its kernel does not hold to RLIMIT_AS, a process reserves far more address space
than it uses, and none can put itself in a job or a cgroup, so the kill at the read's time is all there is.

**Measured.** ODS and ODP against the plain reader they had in the read's own process, on LibreOffice-shaped files:
a workbook of 3 sheets of 200 rows kept 678 table rows (0 before) and the rows a sheet stores once as repeated (+423
words), in 0.045 s; a deck of 12 slides kept 12 slide headings, 10 table rows, 3 pictures and its 12 slides' notes as
notes (none before), in 0.003 s; a sheet of rows repeated a million times and cells 100 000 times gives 4 MB in 0.14 s
and says it is cut. On real files - 34 workbooks (17 from data.gov.uk, data.london.gov.uk, OpenDataNI and
data.gouv.fr, 15 of them written by Excel; 17 of LibreOffice's own tests) and 16 decks (9 talks from Zenodo, 7 of
LibreOffice's tests) - against each file's `content.xml` read apart: every deck's words, slides and notes kept; the
workbooks' cells all kept and in their order: a workbook of 2.7 MB whose `content.xml` is 142 MB read whole in 7.1 s
and 57 MB (the 32 MB cap of a text's part had cut it at 21 % of its words), one of 41 MB in 2.3 s and 67 MB, three
government workbooks' text boxes as paragraphs, a comment of 45 words on why a sheet's figures are missing.

## Why no markitdown and no pandoc

`--setup` installs neither; these are the measurements, for a change that would bring either back.

**markitdown.** On 12 EPUBs (Standard Ebooks' Pride and Prejudice, Frankenstein, Sherlock Holmes and Alice; IDPF's
EPUB 3 samples Moby-Dick, The Waste Land, a children's book, Accessible EPUB 3, A Shared Culture; Pro Git; a Russian
one), against the words and headings of each book's own spine: markitdown and the cleaned pandoc both read
99.7-105 % of the words (Pro Git 104.8 against 102.9 %: markitdown also printed the table of contents); the same
headings but for the table of contents and title pages markitdown kept (Moby-Dick 147 against 146, Pro Git 689 both);
the same tables (Pro Git 61, Pride and Prejudice 6, Sherlock 8); pictures placed the same (Pro Git 187 against 188,
Alice 55 both); 0.8-3.6 s a book against markitdown's 3.2-4.4 (its start alone about 2.5 s). What only markitdown
read - a DOCX whose text sits in a content control or a text box, a plain ZIP of documents - the office readers and
`zip_text()` read. A YouTube video's caption track fetched directly gave markitdown's words on four videos (3 294,
41, 385, 3 422) in 0.8-1.2 s against 4.8-5.3, with timestamps (`docs/video.md`). The environment lost 16 packages and
74 MB (741 -> 667 MB); onnxruntime, sympy and numpy stay, for pymupdf4llm through pymupdf-layout.

**pandoc.** `pypandoc_binary` was 41 MB of `--setup`'s download on Windows, 35 on Linux, 26 on macOS, and 226 MB on
disk on Windows, 162 on Linux, for EPUB, ODT and RTF alone. `docreaders.py` against pandoc 3.9 on 52 files, each read
twice through the CLI: 15 EPUBs (Standard Ebooks, IDPF's samples, Pro Git, calibre's demo, Gutenberg's EPUB 2 in
English and Russian), 18 ODTs (LibreOffice's guides 4.2-7.5, gov.uk's files saved by Word 2010 and 2013, Google Docs
exports), 19 RTFs (Word, WordPad, TextEdit, LibreOffice and unnamed producers; English, Russian, Chinese, Greek,
Hebrew, Italian):

| | ours | pandoc | the files |
|---|---|---|---|
| words (EPUB, ODT) | 962 624, 278 527 | 962 855, 279 809 | 962 646, 278 597 |
| headings | 2 440 | 2 313 | |
| table rows | 2 282 | 1 970 | |
| footnote definitions | 77 | 74 | |
| pictures placed in the text | 1 126 | 760 | |

Ours matches the files' own words within 0.03 %; pandoc's ODT count holds 7 688 leftover HTML tags and misses about
9 000 real words. pandoc lost Frankenstein's endnotes, 62 of the 66 chapter headings of Gutenberg's Pride and
Prejudice, whole tables of gov.uk's reports (a form's cells, 27 rows of figures), 573 figure captions of LibreOffice's
Calc guide (which it wrote 356 times as "(Figure )"), and every non-Latin RTF: Greek, Hebrew and Chinese came out as
Latin-1 mojibake (it decodes `\'hh` as cp1252 whatever the font's code page), Russian without its spaces. As a
converter ours is 6-17 times faster; through the CLI, a document's median 0.74 s against 1.27 (EPUB), 0.64 against
0.88 (ODT), 0.60 against 0.80 (RTF).

**A machine's own pandoc** stays the last resort for an office file the office readers cannot read, and its Markdown
goes through `clean_pandoc()`: its `gfm` wrapped every line of a poem in a `div` (+39 % noise words) and left Pro
Git's examples as raw `<pre><code>`, while `gfm-raw_html` turned a table with merged cells into `[TABLE]`.

## Archives

### A plain ZIP

`zip_text()`: the members listed, then the text of up to 30 of them (`ZIP_TEXT`, `ZIP_DOCS`), one level deep, none
over 20 MB unpacked, 60 MB in all, each unpacked under a name of the skill's own, never its path. No OCR runs for an
archive's documents (`pdf_scans()` names their pages).

### A member's name

The UTF-8 flag says UTF-8. A name without it is CP437 to `zipfile`, but Windows' own zipper writes the machine's code
page - its OEM one (CP437, CP850, CP866 on a Russian machine, CP737 on a Greek one) or its CJK one - and so do many
Chinese tools. `docreaders.fix_zip_names()` reads the archive's names in the code page whose reading reads as names,
in this order:

1. UTF-8, when every name decodes into letters of one script (macOS and Linux zippers; GBK's 目录 decodes too, to
   "Ŀ¼");
2. Shift-JIS, when its reading is kana and kanji alone, no character glued to a Latin letter - with kana, or on a
   machine of no other CJK code page (a Shift-JIS name is CP437's Latin letters to a rule about them: データ.csv was
   "âfü[â^.csv");
3. the reading that is plainly the common characters of its script, as a page's encoding is guessed;
4. the machine's CJK code page (Windows' ANSI one, else the locale's);
5. its OEM code page (Windows' GetOEMCP, else the locale's language);
6. CP437's Latin letters;
7. CP866's Cyrillic or CP737's Greek words (each lower case, Capitalised or UPPER, with its vowels; a Greek one with
   one accent and its final sigma at its end);
8. then kana for Shift-JIS, GB2312's characters for GBK, Big5, Hangul.

A name is cut at a NUL and has "/" for a backslash, as `zipfile` makes one (`docreaders.zip_name()`), for the
listing, the readers, the pictures and a cut archive alike. Measured on 185 names of seven scripts under eight
machines' code pages: 1 458 of 1 536 right (703 of 960 under five of the machines before these rules).

### An archive cut, damaged, or no ZIP

- `zip_whole()`: an archive `zipfile` cannot open is read by `zip_salvage()` member by member from the members' own
  headers; the whole ones - stored or deflated, their CRC right - go into an archive of their own that the readers
  above take as any. Linear: each member is read once. `zip_mend()` does the same for an archive `zipfile` opens whose
  members do not all unpack. An archive none of whose members is where its table of contents says (a wrong offset in
  its end record) is read from the members' own headers. A member whose size follows its data (a data descriptor) is
  read to where its deflated data ends, and one too big to read so ends the reading; a size past the end of the file
  is a cut member, and a header where a deflated member's data ends starts the next member whatever its own header
  said. The read's clock is looked at every member.
- **Cut in transit.** An archive the HTTP step cut (`f["partial"]`, some bytes arrived) is read the same way, from
  the members that arrived whole; when they hold few words, the transfer's cut (`cut_said()`) decides its status and
  advice. Measured: a DOCX's text was whole from 10 % of its bytes. A PDF cut in transit is not read
  (`cut_transfer()`: `too_large` while it was still arriving, `error` when the server stopped sending or the
  connection broke): it needs its cross-reference table at the end. With PyMuPDF 1.28.2 three arXiv papers open no
  page from 10, 25, 50 or 75 % of their bytes (one of them none at 90 %), and a PDF of 2002 opened none at 99 %. A PDF
  that arrived whole and is itself cut is `pdf_broke()`'s ([PDF](#pdf)).
- **The caps** (`ZIP_WHOLE_PART`, `ZIP_WHOLE_TOTAL`, `ZIP_WHOLE_MEMBERS`, `ZIP_WHOLE_SPENT`): 32 MB a member, 128 MB in
  all, 10 000 members (folder entries count), 256 MB of every byte unpacked to judge them, kept or not. Measured: a
  DOCX cut in its picture reads its whole text, an XLSX cut in its third sheet its first two; 10 000 members in 0.3 s;
  a member that unpacks to 256 MB in 0.2 s and 98 MB; 2 000 members of 32 MB of zeros (62 MB of file) 0.98 s, where
  they took 58 s; 200 members whose CRC fails at their end, each unpacked whole, 9 s for a 6.5 MB file before every
  byte counted.
- **An office package is made to hold together** from the parts it has: its relationships to parts it lacks are
  taken out (python-docx gives up on them), and so are the sheets and slides of the workbook's or the presentation's
  list whose relationship went, and a workbook's external links and pivot caches whose part or own relationships went
  (openpyxl stops at one). What it lacks of its index - `[Content_Types].xml` by its parts' names, its root
  relationships, a workbook's list of sheets - is written from its parts (openpyxl writes all three last), and an
  override of `[Content_Types].xml` for a part it lacks is taken out (openpyxl reads the shared strings it names).
- **The member the cut fell in** is read as far as it arrived (`_PART_IN_PART`): an OpenDocument file's `content.xml`,
  a workbook's sheet up to its last whole row, its shared strings up to the last whole entry. A cell whose string
  did not arrive reads `[lost]` (openpyxl stops at the first such cell).
- **The markers** (`_xlsx_cut()` for a workbook, `docreaders.py` for an ODS) are `tabs.marker()`'s, the grammar of
  every marker. A sheet's total rows come from its `<dimension ref="A1:G78954"/>`, which Excel and openpyxl write at
  its top; a lost sheet's name from `workbook.xml` and its relationships, which Excel writes at the top too. An ODS's
  `content.xml` names no sheet's size; its lost sheets come from `settings.xml`, which LibreOffice writes before
  `content.xml` and which lists the sheets by name, not in the workbook's order - hence `order unknown` - or are
  counted from `meta.xml`; a count past 10 000, LibreOffice's own limit, is not believed, and 50 are named at most (a
  `meta.xml` that said 999 999 sheets made a marker of each).
- **The status and the advice**: `zip_reason()` and `zip_advice()`. Under 40 words of the whole members' own is
  `error`, more is `ok`; the markers of the pictures and their list are not the document's words. A transfer cut on
  its way is said as such (`cut_said`), and `--download` is named when it was still arriving as its time ran out.
- **No ZIP at all**: a file whose name or type says ZIP is named by its bytes (an OLE2 file is a Word, Excel or
  PowerPoint 97-2003 file or an encrypted Office package). A machine's pandoc and markitdown are not asked of any of
  these: they read archives as `zipfile` does, and markitdown spent 4 s to say "no converter for this file type".

**Measured**, against the whole workbook. The markers on 9 Excel workbooks cut at 21 points each (189 cuts): the rows
marker right on all 78 cuts that fell in a sheet's rows (its first row the one after the last that arrived, its last
the sheet's); the 47 cuts that took sheets whole named them where they stood 36 times and 11 times not at all
(`workbook.xml` or its relationships had not arrived: cuts in the first 5-20 % of a small file); no marker where
nothing was lost. On the ODS corpus's 32 spreadsheets cut the same way, the 326 cuts that fell in `content.xml` (one
of 135 MB left out: the reader's time runs out before most of its cuts): the rows marker right on all 259 that fell in
a sheet, none on the other 67; the sheets lost named from `settings.xml` on all 34 cuts that had it, counted from
`meta.xml` on all 19 that had that alone, none named on the 172 that had neither (Excel's, mostly), none wrong.

What a cut keeps, on the 9 Excel workbooks cut at 21 points through their bytes, counting the cells right and the
lookups by row label and column heading that can be answered:

| What the read gives | cells right | cells marked | cells wrong, said nothing | lookups |
|---|---|---|---|---|
| whole members alone | 34 % | | | 32 % |
| lost strings as empty cells | 40 % | | 15 % | |
| lost strings as `[lost]` | 40 % | 15 % | | |
| with the strings that arrived | 44 % | | | |
| with the rows of the sheet the cut fell in (what is built) | 53 % | 18 % | none | 42 % |

Whole members alone showed none of the cells where the cut took the shared strings (47 % of the cuts) or fell in them
(8 %). On 30 workbooks of the ODS corpus cut the same way, 28 % -> 54 % of their cells (Excel's ODS, `content.xml`
first: 10 % -> 54 %). Through the CLI, 45 real cuts are `ok` 42 times, 16 before.

## A document's pictures

- `zip_images()` reads a package's media (`word/media/...`, `.../images/...`) into `img/`: copies once (the same
  declared size and CRC is not unpacked again), a picture of 2 x 2 pixels or less dropped, `PAGE_LIMIT` (250 MB) of
  pictures an archive, every byte read counting, kept or not (40 copies of a 63 MB picture in 2.5 MB of EPUB were each
  unpacked and hashed, and so was a counter pixel that is a gigabyte of zeros).
- **Where the markers stand**: `doc_pictures()` puts a picture's marker where the text names it (`![](word/media/
  image1.png)` from `office_fast()`, an EPUB's or an ODT's `![alt](path)` from `docreaders.py`, an RTF's
  `rtf-pict-NNNN`), and lists the others after the text in document order (`images[].in`: `list`). A picture left out
  keeps no link for the picture phase: a tracking pixel's link goes, a copy's is its picture's marker, one over the
  size limit or that does not unpack is a marker that says so, and so is a picture the text names that the archive
  does not hold (`not in the document`), numbered after the others. A name inside the document never stays a link for
  the picture phase, which would resolve it against the document's address and ask its server for a file under a
  name the reader made up.
- **The order** is a step of the read (`picture-order`, `PICTURE_ORDER_SECONDS`, 10 s, less near the deadline): a
  DOCX by the flow of `a:blip` references in `document.xml`, resolved through `document.xml.rels`
  (`docx_image_order()`); an EPUB by the spine of its package document and the `<img>` of each chapter (a chapter the
  spine names again is scanned once); tags read as `[^<>]{0,8192}`, a part up to `ZIP_PART` (32 MB). With no time left
  there is no order (`images_ordered` unset), not a guess. A 40 000-tag container took 68.9 s before the tags were
  read so, and takes 0.00 s.

## Google Docs, Sheets, Slides

`google_export()` rewrites a `docs.google.com` or `drive.google.com` address of a document, a spreadsheet or a
presentation to its `/export?format=docx`, `xlsx` or `pptx` before anything is fetched; `chain.tried` holds
`google:export`. The `/edit` page is a JavaScript shell (663 KB, 200 OK, no text); the export of the same document is
the document (734 KB, 11 pictures in `word/media`). Where the export answers with HTML, an error or a bounce to
`accounts.google.com`, the page itself is fetched (`google:page`), and a bounce from both reads as `login_required`
(`LOGIN_URL`). Measured: 11 326 characters in 2.4 s, `chain.tried = ["google:export", "document:docx"]`.
`references/endpoints.md` lists the export addresses.
