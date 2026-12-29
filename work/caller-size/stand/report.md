# The stand: what each program passes on to its model

2026-12-29, Linux containers, no login, no network, a stand-in model. One command measured all 16 rows in about 20
minutes (three at once): every part gave a result, 13 rows disagree with `scripts/callers.py`, exit code 1. The table
is that run's. How it is run: `docs/callers.md`.

## The table

The largest N of our own text that comes whole; `chars` are UTF-16 units. "Models" is where the limit moves.

| Program, version | Shell | MCP | Past the limit the model sees (shell; MCP) | Taken for |
|---|---|---|---|---|
| Claude Code 2.1.358 | 30 000 bytes | 50 000 chars | file + first 2 000; the same, past some 100 000 a file alone | itself |
| Codex 0.180.0, unknown model | 10 000 bytes | 11 964 bytes | half + half, no file | itself |
| Codex, gpt-5.5 | 40 000 bytes | 47 964 bytes | the same | itself |
| Codex, gpt-6.3-astra ("code mode") | 40 000 bytes | 40 000 bytes | the same | itself |
| Gemini CLI 0.74.1 | 39 928 chars | 39 959 chars | first 8 000 + last 32 000, file | itself |
| Qwen Code 0.34.0 | 29 534 chars | 28 000 chars | first 700 + last 3 100, file; first 2 000 | itself |
| OpenCode 1.19.6 | 51 200 bytes, 1 999 lines | the same | the last 51 200, file; the first 51 200, file | itself |
| OpenCode 2.7.0 | 51 200 bytes, 2 000 lines | the same | half + half, file | **nobody** |
| Kilo Code 7.11.3 | 51 200 bytes, 1 999 lines | the same | as OpenCode 1 | **nobody** |
| Crush 1.2.1, window 1M and 128k | 30 000 screen cells | 51 200 bytes, 1 999 lines | half + half, file | itself |
| Crush, window 32k | 12 772 bytes | 12 800 bytes | the same | itself |
| goose 1.64.0 | 50 000 bytes, 2 000 lines | 200 000 chars | the last 50 lines, file; a file name alone | itself |
| Cline CLI 3.0.77 | 8 000 chars | 7 867 chars | half + half; 100 + 100 | **nobody** |
| Copilot CLI 1.0.129 | 20 440 bytes | 20 480 bytes | file + first 500 | itself; over MCP **nobody** |
| VS Code 1.151.1, its Copilot harness | 20 440 bytes | 20 480 bytes | file + first 500 | **nobody**, both ways |
| VS Code 1.151.1, its Local harness | 8 112 chars, 1 028 lines | 8 192 chars | a file, no text | itself |
| Droid 1.42.0 | 32 738 bytes | 32 768 bytes | half + half, file | itself |
| Antigravity CLI 1.6.5 | 10 095 bytes | 10 240 bytes | half + half, file; a file name alone | itself |
| Aider 0.86.2 | all (400 000) | - | - | itself |

A long command changes no number. A failed one takes some characters (the exit code), but in Claude Code the limit is then
11 013 (5 000 + 5 000 are left). The engine exits with 0 whenever it answers, so this does not touch us.

## Two programs may cut today's default answer (7 900 characters, 9 980 bytes, 495 lines)

- **Antigravity, shell**: each line costs one byte more (three series agree: bytes + lines <= about 10 190). 9 980 bytes
  in more than some 210 lines is cut.
- **Cline, MCP**: it counts the result's JSON, where a newline and a quote are two. 7 900 characters do not fit.
Computed from the measured limits; no real answer was tried.

## Against the sources' report

- **Claude Code**: agrees. Its "25 000 tokens" was not seen: it never asks the server for a count, whatever the size.
- **Codex**: MCP is 11 964, not 12 000 (its own words beside our text). Code mode is one tool, `exec`, that runs
  JavaScript: there an MCP result has the shell's 40 000, not 48 000. With gpt-5.5 the MCP tool has to be found by
  `tool_search` first.
- **Gemini, Qwen**: 40 000 and 30 000 include the program's own words. The numbers of Gemini vary by a few characters.
- **OpenCode 1, Kilo**: the last newline counts as a line, so 1 999. **OpenCode 2**: 2 000; its MCP tools are inside
  `execute`.
- **Crush**: agrees; its MCP lines limit is 1 999.
- **Copilot CLI**: agrees by size (40 bytes are its own words); its MCP name is `copilot-cli`.
- **VS Code**: the report knows one engine. Version 1.151 opens a chat in the Copilot harness, which is Copilot CLI's engine
  and limit; 8 192 is the Local harness alone. Its terminal breaks long lines, each break costs a character, and it holds
  about 1 028 lines.
- **Droid**: 40 000 characters was an old build's; now 32 768 bytes.
- **Antigravity**: had no confirmed number; the users' 10 137 is the same limit at another number of lines.
- **goose, Cline, Aider**: agree.

## Proposed for `scripts/callers.py`

Tried on a copy: with these no row disagrees any more, and every command and MCP client of the run is taken for the right
program (the recognition was recomputed from the processes and variables that the run recorded).

| Row | Cell | New |
|---|---|---|
| Codex | MCP | `11900+ bytes` |
| Gemini CLI | both | `39900 chars` |
| Qwen Code | output | `29500 chars` |
| OpenCode, Kilo Code | both | `51200 bytes, 1999 lines` |
| Kilo Code | process | add `.kilo` |
| Crush | output; MCP | `12770+ bytes`; `12800+ bytes, 1999 lines` |
| Cline (CLI) | process; output; MCP | add `.cline`; `7900 chars`; `7860 chars` |
| Copilot CLI | process; over MCP; output | add `copilot-runtime`; add `copilot-cli`, `vscode-agent-host`; `20400 bytes` |
| Copilot (VS Code) | output | `8070 chars, 1000 lines` |
| Droid | output; MCP | `32700 bytes`; `32768 bytes` |
| Antigravity | output | `10090 bytes`, no `+`; for a page of short lines less, see above |

- `BETWEEN`: add `opencode-pty`, which stands between OpenCode 2 and its command.
- `checked`: `run` for the rows above; Claude Code's `25000 tokens` stays `docs`. The version of Droid is 1.42.0.
- For Cline's MCP a number of characters is not enough: count newlines, quotes and backslashes twice. For Antigravity
  count bytes + lines.
- `AI_AGENT` is not in Copilot CLI's row, but its engine inside VS Code sets it to `github_copilot_vscode_agent`:
  harmless today, for only a row's first variable is asked.

## Can a known file's date tell that this program has just started a command?

Looked at three commands, and at an MCP call after the same pause. "Before" is some 1-120 ms.

| Program | Files written before each command |
|---|---|
| Claude Code | **yes**: `/tmp/claude-<uid>/<folder>/<session>/tasks/*.output`, a new one for each command, 12-17 ms before; not before an MCP call |
| OpenCode 2 | **yes**: `~/.local/share/opencode/shell/<id>/*.out`, 3-8 ms; not before an MCP call |
| Gemini CLI | **yes**: a new folder `/tmp/gemini-shell-*`, 9-24 ms; not before an MCP call |
| Copilot CLI | **weak**: `~/.copilot/logs/*.log`, 0-5 ms, not before the one MCP call looked at; a log may be written for any reason |
| VS Code, Local | **no**: `terminal.log` is written within 10 ms after the start, not before |
| VS Code, Copilot harness; Codex; OpenCode 1; Kilo; goose; Cline; Droid; Antigravity | **no**: databases and transcripts, written before an MCP call as well, so they tell of a message |
| Qwen, Crush | **no**: nothing before all three commands; the transcript or the database comes at about the start or after it |
| Aider | not compared: it has no MCP; its chat history is written 1 ms before |

Even a "yes" says only that some session of the program started some command: with two sessions, or with another agent
inside a command, the date does not say whose. The parent processes tell more and were right for all once the names above
are added, so I would not build on dates. Windows and macOS were not looked at.

## Not measured, and why

- Cursor, Kiro, Devin: each asks for a login before the first request (tried in a container). Amp: its conversation runs on
  its server. For these, Zed, Cline in VS Code, the Antigravity app, Claude's desktop chat and LM Studio `docs/callers.md`
  has the lines to paste. Zed and Cline in VS Code were not tried.
- Droid's sub-agent (its daemon did not answer). Codex, OpenCode 1, Kilo, goose, Cline: no background look, for their rows
  name no such argument; Qwen and Cline: no sub-agent look.
- A nearly full context, a user's changed settings, Windows, macOS.

## The review

By a separate agent on Opus 5.6, twice. Accepted and mended: 14 points of the first look, among them failures taken for
cuts (Copilot CLI while it summarised), and all of the second but two (below). After the second look's fixes I checked them with
simulated programs and the full run above; the reviewer did not see them a third time. After that run I changed two small
things: which line of a version is shown, and the tolerance for a line limit.
- **Not done: a suite for the comparison and the series.** A suite is named in four shared files (`docs/adding.md`), which
  the brief does not give me. It is debt: `limit_of()`, `disagree()` and `series()` had faults that only the reviewer's
  made-up inputs showed.
- Not done, for it was traced and never seen: a side request with fewer results could make the stand take an old result
  for a new one, in a program that gives calls ids of its own (Droid).
- Done otherwise: a last newline that a program drops is counted (so goose's 50 000 is printed as 50 001).

## Found on the way

- `tools/callers/run.py` is about 900 lines, more than the "small code" of the brief: a third is the programs' settings.
- For the map: "`docs/callers.md`: how the limits of the programs that call the skill are measured (`tools/callers/`)".
- Beyond the brief: Antigravity's CLI and both harnesses of VS Code are measured, not only looked at.
