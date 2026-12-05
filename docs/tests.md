# The test rig: what the suites' names do not say

Read this before an agent test under a harness's cut, when a read hangs in a suite, before a run under another code
page, and when a file written by one program is not seen by another. How the suites are run, and what a check must
be, is in `CLAUDE.md`; what CI runs is in `docs/ci.md`.

## A harness's cut, for agent tests

`READ_PAGE_TEST_CUT` makes the skill cut its own answer, CLI and MCP alike, the way a harness would: `middle:8000`
is Cline, `head:16384` Zed, `tail:51200` OpenCode, `file:30000` Claude Code (`references/answer.md`, For testing the
skill). The contract suite runs an answer's `next:` command in every shell the machine has (cmd, bash or sh,
PowerShell 5.1 and 7): one check a shell.

## A read that does not end

A read that does not end in `tests/harness.py`'s `run_read` time is stopped with the stacks of its threads in the
`ReadTimeout` it raises, which a red job's log prints: on POSIX `PYTHONFAULTHANDLER` and a SIGABRT, on Windows the
read's own `READ_PAGE_TEST_STACKS_AFTER` (10 s before). They are read from its stderr and its cache's `stderr.log`.
A read that had ended while a process it started held its output open is said so instead, and that process is not
waited for.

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
