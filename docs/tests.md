# The test rig: what the suites' names do not say

Read this before an agent test under a harness's cut, before measuring what a harness shows of an answer, when a read
hangs in a suite, before a run under another code page, and when a file written by one program is not seen by
another. How the suites are run, and what a check must be, is in `CLAUDE.md`; what CI runs is in `docs/ci.md`.

## A harness's cut, for agent tests

`READ_PAGE_TEST_CUT` makes the skill cut its own answer the way a harness does, after the answer is built - the CLI's
printed answer and the MCP result's text alike (its text blocks joined into one, its image blocks left out) -, so
that a model can be taught to go on under each cut. `answer.harness_cut()` does it; the MCP server's `test_cut()`
hands it the result's text.

| Value | Harness | What is printed |
|---|---|---|
| `middle:8000` | Cline's SDK runtime | over N UTF-16 units, about half of N kept at each end, `...[truncated K chars]...` between (Cline's `truncateMiddleByChars`) |
| `head:16384` | Zed | over N bytes, `Command output too long. The first K bytes:` and those K bytes (K <= N), cut at a line's end |
| `tail:51200` | OpenCode | over N bytes, a `...output truncated...` line and the last N bytes, from a line's start |
| `file:30000` | Claude Code | over N bytes, the whole answer in a file of the page's folder (the cache's prune takes it; the temp folder where there is none), and `Output too large (37.6KB). Full output saved to: <path>` with its first 2 000 characters |

An answer under N, or a value that names no cut, is printed as it is; `--json`, `--probe`, `--probe-units` and MCP's
`probe` and `probe_units` are never cut. The skill does not try to see its harness's cut itself (`DECISIONS.md`).

The contract suite runs an answer's `next:` command in every shell the machine has (cmd, bash or sh, PowerShell 5.1
and 7): one check a shell.

## The probes: what a harness shows, and what it counts

Not for reading, and not in SKILL.md: tools for seeing what a harness or an MCP client does to a command's output or
a tool's result. README's Proof section describes them for people; `answer.probe()` and `answer.probe_units()` make
them.

- `readpage.py --probe N` prints N characters of numbered lines and nothing else, with no network: each line its
  number and how many characters stand before it, a head and a tail sentinel, 100 characters a line (`PROBE_LINE`),
  ASCII, so that characters, bytes and UTF-16 units are one count. What reaches the model shows what the harness
  passed on and where it cut. `probe:N` read as an address is a page of the same lines, answered as any page is
  (`readpage.py probe:20000 --from 21 --chars 12000` shows what an answer of that size sends).
- `readpage.py --probe-units N` tells the units apart: the same lines of 100 characters, but each line's label says
  its number and how many characters, UTF-16 units and bytes stand before it (`line 12 | 1100 chars 1190 utf16 1830
  bytes before`), and its filler is ASCII, Cyrillic (2 bytes), CJK (3 bytes) or a character past U+FFFF (2 units,
  4 bytes) by the line's number (1, 2, 3, 4, then again; `PROBE_FILLER`), so the three counts drift apart line by
  line. Take the last line the harness shows and where it cut that line: the label, plus what the shown part adds,
  gives the three counts at the cut, and the one that comes to the harness's limit is the one it counts. Cline's SDK
  counts UTF-16 units and keeps about 3 984 of them at each end, so the label of the last line before its gap says
  about 3 984 utf16, whatever it says of characters and bytes. The ASCII probe cannot tell them apart.
- Over MCP, `read_url(url="probe", probe=N)` and `read_url(url="probe", probe_units=N)` answer with the lines alone,
  and `read_url(url="probe:N", from=..., chars=...)` with the page. In Cline's runtime the probe shows the result's
  JSON form (`docs/mcp.md`, How a client counts a result): of the 3 984 units Cline keeps at the head, the JSON's
  start takes 35 and each line's `\n` one more, so the last line seen before the gap says that many characters fewer
  than 3 984 stand before it.

## A read that does not end

A read that does not end in `tests/harness.py`'s `run_read` time is stopped with the stacks of its threads in the
`ReadTimeout` it raises, which a red job's log prints: on POSIX `PYTHONFAULTHANDLER` and a SIGABRT, on Windows the
read's own `READ_PAGE_TEST_STACKS_AFTER` (10 s before). They are read from its stderr and its cache's `stderr.log`.
A read that had ended while a process it started held its output open is said so instead, and that process is not
waited for.

`READ_PAGE_TEST_STACKS_AFTER=<seconds>`: a read still running that long after it began prints the stack of every
thread to stderr (`faulthandler.dump_traceback_later`; while a page is read, stderr is the cache's `stderr.log`). The
test harness sets it on Windows, where it cannot ask another process for its stacks, so that a read it has to stop
says where it sat.

## Chinese, Japanese, Korean and Russian

`tests/cjk.py` is the suite for them: encodings, raw non-ASCII addresses and file names, the MCP server's stdin, OCR
packs, the languages sent, a Chinese home and cache. `scripts/intl.py` holds the decoding, the IRI-to-URI step and
the user's languages.

On Windows a copy of `python.exe` whose application manifest says `<activeCodePage>zh-CN</activeCodePage>`
(UpdateResourceW, RT_MANIFEST 24, id 1; `zh-TW` is 950, `ja-JP` 932, `ko-KR` 949) has the ANSI code page 936 for
that process. Run the suites with it, `READ_PAGE_SKIP=env`, no `PYTHONUTF8`, and `TEMP` in a Chinese folder, in the
core shape (`PYTHONNOUSERSITE=1`) and with the engines on the path. `fixes`, `deadline` and `cjk` are the suites
that need it.

## A packaged Windows app sees its own files

A packaged Windows app (MSIX; Claude's desktop app is one) gets a private copy of whatever its processes write under
`AppData\Local` or `AppData\Roaming` (`AppData\Local\Packages\<app>\LocalCache\`): no other program sees it.
`AppData\Local\Temp` and the home folder are shared. To find out whether another program sees a file, look from
outside the app, never from inside it.
