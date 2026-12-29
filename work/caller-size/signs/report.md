# The signs by which a program can be told: what was found

16 programs of the stand (14 rows of the table; its versions, 2026-12-29), each started a command in the foreground, in
the background, from a sub-agent, with `| cat`, `> file`, `setsid` (parents gone), `nohup setsid` with all streams
redirected, `env -i`, both together, in tmux, and from a script that takes the output for itself; the same inside another
agent program (a stand-in: a shell copied to a file named `claude`, for Claude Code `codex`, with its variables); and with
no program (shell, login shell, cron-like, tmux, a person's terminal in VS Code) and one that is in no table. Codex and
Claude Code also in their own sandboxes. To see it again: `run.py --only signs`, then `tools/callers/signs.py DIR`.
The rule that uses every sign is `signs.proposed()`. **What was taken of it into `callers.py`, and what not, with the
reason, is in the docstring of `recognised()`.**

## The counts: cases told right / not told / told WRONG

`callers.py` before: a290208, before the search for signs; now: 7f3b423. In all 546 records the row that `callers.py` now
named on the spot is the one reckoned from the record. "Desktop": the parent that takes the orphans is `systemd --user`,
put into the records; in the containers it is a shell. One number stands for both where they are the same.

| Cases | variables alone | `callers.py` before | `callers.py` now | every sign |
|---|---|---|---|---|
| ordinary: front, background, sub-agent, pipe, file, folder | 73 / 13 / 0 | 86 / 0 / 0 | 86 / 0 / 0 | 86 / 0 / 0 |
| `setsid`; and with all streams redirected | 26 / 6 / 0 | 26 / 6 / 0; desktop 0 / 32 / 0 | 32 / 0 / 0 | 32 / 0 / 0 |
| `env -i` | 0 / 15 / 0 | 3 / 12 / 0 | 14 / 1 / 0 | 14 / 1 / 0 |
| `env -i` with `setsid`, all redirected | 0 / 15 / 0 | 0 / 15 / 0 | 0 / 15 / 0 | 0 / 15 / 0 |
| inside another program, attached | 0 / 47 / 7 | 46 / 8 / 0 | 46 / 8 / 0 | 54 / 0 / 0 |
| inside another, `setsid` | 0 / 13 / 3 | 0 / 13 / 3; desktop 0 / 16 / 0 | 0 / 16 / 0 | 16 / 0 / 0 |
| inside another, all redirected | 0 / 13 / 3 | 0 / 13 / 3; desktop 0 / 16 / 0 | 0 / 16 / 0 | 15 / 1 / 0 |
| each inside every other, all redirected, the outer one ended (records joined) | 41 / 154 / 41 | 41 / 154 / 41 | 2 / 232 / 2 | 26 / 210 / 0 |
| the program in no table, inside Claude Code: 5 cases | 5 wrong | 2 wrong; desktop 0 | 2 wrong | 1 wrong |
| a script in a program that takes the output for itself: 16 | 13 wrong | 0 wrong | 0 wrong | 0 wrong |

What `callers.py` now tells wrong: a program in no row that detaches its command (`setsid`, or all streams redirected)
inside a known one. Before, on a desktop, `systemd` in the chain kept it silent there, and all detached commands of known
programs with it. Not told now and told with every sign: the cases inside another program. In Claude Code's own sandbox a
detached command is not told (2 of 6 cases): its chain ends at the process named `3`, whose own command line is not asked,
for it is no shell. Codex's sandbox: 5 of 5. Seven rows were not run (last section).

## The matrix: in how many of its cases a sign names the program alone

| Program (cases) | own variable | nearest process | output's reader | PATH | last written | innermost alive | the least set for all it can be told in (PATH only beside a known reader or parent) |
|---|---|---|---|---|---|---|---|
| Claude Code (17) | 9 | 11 | 12 | 17 | 9 | 6 | variable, process, reader, innermost |
| Codex (15) | 8 | 9 | 10 | 15 | 8 | 5 | the same |
| Droid (15) | 8 (new) | 9 | 10 | 15 | 8 | 5 | the same |
| Antigravity (17) | 9 | 11 | 12 | 17 | 15 | 0 | process, reader, last written |
| Crush (15) | 9 | 10 | 11 | - | 15 | 0 | last written |
| Copilot, VS Code (17) | 9 | 0: two rows | 0: two rows | - | 15 | 0 | last written |
| Gemini (17), Qwen (15), OpenCode 1 (15), 2 (17), goose (15) | 9, 8, 8, 9, 8 | 11, 9, 9, 11, 9 | 12, 10, 10, 12, 10 | - | as the variable | 6, 5, 5, 6, 5 | variable, process, reader, innermost |
| Kilo Code (15) | 0: sets OpenCode's too | 9 | 10 | - | 8 | 5 | the same |
| Copilot CLI (17), in VS Code (17) | 9, 9 | 11, 11 | 12, 12 | - | 9, 9 | 6, 0 | the same |
| Cline CLI (13), Aider (18) | 7, 7 (new) | 7, 10 | 8, 10 | - | 7, 7 | 4, 7 | the same |

The matrix is of the first run, without the cases of the script; Droid's, Cline's and Aider's own variables are "new".

**Where the chain ends early and variables are inherited:** the output's reader tells all 16 while one stream still leads
to the program. With all streams redirected: what was written last tells three (Antigravity, Crush, Copilot in VS Code),
the innermost alive twelve; PATH says it for four, but would say the same of an outer program. **Where variables are
missing too:** nothing that can be relied on.

## The signs I propose, in the order of their worth

1. **The system's own parents end the chain**: `systemd`, `launchd`, `init`.
2. **Who reads our output**: the other end of stdout. That of stderr, when stdout goes to a file or to `| cat`, counts only
   where no other program stands nearer above us: a script may take the output for itself and leave the errors. Its nearest self-or-parent that is not in `BETWEEN` is the reader; a program that we do not
   know there means: none, at once (this keeps the stranger's `setsid` from passing for Claude Code).
   - a file by its name: Claude Code `*/claude*/tasks/*.output`, Droid `*/droid-terminal-*/*.log`, `*/droid-bg-*.out`;
   - a socket: `getsockopt(SO_PEERCRED)` gives its maker's pid (Gemini, Qwen, OpenCode 1, Kilo, Cline; most MCP servers);
   - a pipe: who has `pipe:[N]` open for reading in `/proc/PID/fd`; the parents first, then all;
   - a terminal: who holds `/dev/ptmx` with our `tty-index` in `fdinfo`. In an editor a person has one too: ask the variable;
   - Windows, tried under Claude Code: `GetNamedPipeServerProcessId` names any pipe's maker with no walk, also where Git
     Bash has lost the parents (seen on stdin; Git Bash's own pipes name `bash`); a file by `GetFinalPathNameByHandle`.
3. **Own variables for the three rows that have none**: Droid `DROID_PROTECTED_PID`, Cline CLI `CLINE_WRAPPER_PATH`, Aider
   `OR_APP_NAME=Aider`. They are by-products: with its process above, such a program is told without them, as today.
   OpenCode inside Kilo: `OPENCODE_PID` or `OPENCODE_SESSION_ID`, for Kilo sets `OPENCODE` too.
4. **A command line where the name says nothing**, up to the first process not in `BETWEEN`. Claude Code's sandbox runs
   the command under a process named `3` (`/proc/self/fd/3`): `*/shell-snapshots/snapshot-*`. Cursor's CLI, started as
   `agent` as its installer advises, is named `agent`: `*/cursor-agent/versions/*`.
5. **What was written last.** Several programs' variables, and one holds another's value of a common variable: it is not
   the last. Each program was given `AGENT`, `AI_AGENT` and `GIT_EDITOR` of another's: these it was seen to write over. `AI_AGENT`: `claude-code*`, `crush`, `github_copilot_vscode_agent`. `AGENT`: `crush`, `goose`, `1` (OpenCode,
   Kilo). `GIT_EDITOR`: `true` (Claude Code, Droid), `false` (Crush, Antigravity). Only a value that another of them
   writes counts: a profile's `vim` says nothing. Not `PAGER` and `TERM`, which profiles set.
6. **Who lives innermost**: of those still left, the one whose process is below the others' and has none of them below it.
7. **PATH**, only beside a known reader or parent: `*/.claude/rm-guard/*`, `*/codex-path`, `*/droid-self-kill-guard`,
   `*/antigravity-cli/bin`. Alone it would name the outer program after `env -i`, so it is not used for that.

A known reader or parent whose variable is missing is a hook or a person's terminal, unless `HOME` is unset too (`env
-i`). That holds on Linux and macOS alone: on Windows `HOME` is mostly unset, and the variable has to be asked for.
Lost without each: variables 112 cases, last written 19, nearest process 16, innermost 12, reader 1 (and 16 told wrong), PATH
1; the command line none here, but in Claude Code's sandbox
the process says nothing without it: two cases there are told by it alone.

## Cost, ms, median (highest), 501 processes with 2 508 descriptors

Variables, PATH, a file's name, `SO_PEERCRED`: under 0.01. The chain 0.03 (0.06). A pipe's reader among the parents 0.39
(0.74), among all 6.6 (11.3). The tree of all processes 6.2 (9.8). A terminal's holder 9.2 (12.5). With
`| head` in a terminal both searches for a reader would run: one walk has to serve both, or one limit their sum. The tree
is needed only when no reader was found. Stop a walk at some 10 ms;
after a stopped walk let the chain speak and not the variables alone, for a stranger may be reading. A walk that ended
and found nobody (a sandbox, a closed `/proc/PID/fd`) says nothing: go on with the chain and the variables.

## What nothing tells

- `env -i` with `setsid` and all streams redirected. PATH, and `oom_score_adj` 300 that Copilot CLI gives its commands,
  outlive it, but would name an outer program just as well.
- Who lives innermost looks at the whole machine: a second window of the outer program, open elsewhere, counts as alive.
- A program in no table that inherits a known one's variables and detaches with all streams redirected: named wrongly.
- tmux: its server is the parent, with the variables of whoever started it; a person may be reading.
- In a sandbox with its own pid namespace, who holds a pipe; and `/proc/PID/exe` and `fd` of a program that is not
  dumpable (seen with Cursor's CLI).
- Tried, of no use: signal masks, `coredump_filter`, umask, nice, limits, cgroup, namespaces, the order of the environment (bash
  shuffles it), `SHLVL`, the terminal's size, descriptors left open, variables that hold a pid (`CLAUDE_PID` and the like).

## Over MCP

`clientInfo.name` told all 15 that have MCP. Eight ask `server/discover` before `initialize` (protocol 2026-07-28), with the
same name in `_meta["io.modelcontextprotocol/clientInfo"]`: a server that comes to answer it must read the name there.

## Read and not seen

- Started without a login, the process is `cursor-agent` or `agent`, `kiro-cli`, `devin`, `amp`. Variables: `CURSOR_AGENT`,
  `KIRO_SESSION_ID`, `AMP_CURRENT_THREAD_ID`; Devin `AI_AGENT=devin_*` unless another has set it: add it to the row, which has none.
- Zed sets `ZED_TERM` in a person's terminal too, so the row's variable is no proof; its agent's commands have
  `GIT_PAGER=cat` beside an empty `PAGER`. Cline in VS Code: `CLINE_ACTIVE` only in its terminal, where a person may type;
  in its background mode nothing but `code` with an output that is no terminal. Roo Code (shut down): the same.
- Gemini's sandbox needs podman or docker inside the container, and macOS a Mac: neither was tried.

## Review

Two looks by a separate agent (Opus). Taken: all findings but one, tests of `signs.proposed()`: it is a trial and no part of
the skill; what `recognised()` took of it has its tests in `tests/callers.py`.
