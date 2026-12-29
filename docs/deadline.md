# The deadline: a step's bound, and the weak laptop it is sized for

Read this before changing a step's bound, adding a step, or reading the trace of a read that ran out of time. The clock
is `scripts/budget.py`; the bounds are the constants of `scripts/readpage.py` named `*_SECONDS`, `*_TIMEOUT*` and
`*_FUSE`, most of them at its top.

## The harnesses' timeouts

The 55 s of a read and `SKILL.md`'s "a timeout of 2 minutes" rest on these, taken from the harnesses' documents and
forums. They go stale: read them again before a change rests on them.

- A shell command: Claude Code 120 s by default (up to 600), OpenCode and Kilo 120 s (OpenCode 2 then moves it to the
  background), Cursor's agent terminal about 30 s, after which the command goes to the background. Codex does not stop
  it: after 10 s by default the call returns with what there is, and the command goes on.
- An MCP call: Cline and Cursor about 60 s, Claude's desktop app about 60 s by a bug report, Codex 300 s, Gemini CLI 10
  minutes. A cancelled call returns nothing.

## How a step's bound is sized

A bound is a fuse against a stuck tool. A local step's is sized for a weak laptop, not for a median: 4 times the
development machine (an i7-12700K), at p99 with a margin, counting what runs beside it. Fuses should fire about as
often for every kind of step. Where a read on a weak laptop is estimated and not run, a step's CPU time grows 4 times
(a Celeron; 2.5 on a typical cheap laptop) and its network wait does not.

`--download` has no deadline, but only HTTP, the pictures and the steps that ask `budget.unlimited()` lose their own
bound; which steps should is open (`ROADMAP.md`, download-limits).

## What the deadline cannot stop

curl_cffi, urllib, html2text and `tabs.mark()` on a page under `HUGE_HTML`, PyMuPDF's text and tesserocr run in the
read's own process, and nothing ends them from outside. Each has to watch the clock itself, where it can.

What follows a converter looks at no clock either: the signals, the saved files, the pictures' lines, the answer. It takes
as long as the text is: 15 to 20 s on the development machine for 128 MB, the most that a document's reader lets through.
So a step there goes over the text once and copies no more of it than it needs (`line = line[cut:]` in a loop takes the
square of the line's length), and counts its words by `split_words()`, which remembers a long text's.

## The trace of a read

With `READ_PAGE_DEBUG=1` a read writes its steps and decisions to a log file, never to the answer: the kinds of line are
in `scripts/debuglog.py`'s docstring, the ways a step ends in `budget.py`'s.

## A weak laptop

"A weak laptop" and "an emulated Celeron" in the figures of these documents are an emulation on the development
machine's efficiency cores (Gracemont, the core of the Intel N100), made by `tools/weak/weakjob.py`, whose docstring
names the profiles (`docs/tests.md` has the command). What it distorts:

- `e2c` is the one quoted as an emulated Celeron. It runs one thread at twice a real N4020's speed.
- `e2h` starves the threads that Chrome runs below normal priority, and its busy loops hold a woken thread for a time
  slice: use it for Python and node alone. It favours short bursts of I/O, so start-up comes out 2 times slower, not
  3.7: take start-up as 3.7 times the development machine's.
- The memory cap is on commit, not on RAM shared with an OS and a browser: a real 4 GB laptop pages where the job would
  refuse.
- The I/O rate control holds what the job's own threads send to the disk, not the cache's read-ahead or its lazy writer,
  and a file read once stays cached.
- No antivirus scans, no heat limit, and the development machine's link.
