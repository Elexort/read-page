# caller-size: the report

One answer is now as large as the program that called the skill passes on to its model. The table and the recognising are
`scripts/callers.py`; the size is `answer.limits()`, asked by the command line and the MCP server alike.

## What an agent gets

| | known program | unknown, or its limit moves with the model (`+`), or not known (`?`) |
|---|---|---|
| a page that fits | whole, up to 50 000 characters | whole up to 7 900 characters / 9 980 bytes / 495 lines, as before |
| a longer one | outline and 7 900 characters, then the largest pieces | as before: 3 062 answers on saved pages, none differs |
| the size in `next:` and in the MCP texts | not named | `--chars 7900` / `chars=7900` |

`--chars C`: C characters and C bytes (9 980 at the least), never past a known program's limit; carried on by `next:`.

## Recognition

Of the 23 rows 14 were run (16 programs). Not run: Kiro, Cursor, Devin, Amp, Claude's desktop chat (an account), Zed, Cline
in VS Code, LM Studio (a hand or a real model), Roo Code (shut down). Over MCP all 15 that were run are told by name.
The 14 rows, cases told right / not told / told wrong:

| Cases | by variables alone | with the processes and the tricks |
|---|---|---|
| front, background, sub-agent, `| cat`, `> file`, another folder | 73 / 13 / 0 | 86 / 0 / 0 |
| `setsid`, all streams redirected | 26 / 6 / 0 | 32 / 0 / 0 |
| `env -i` | 0 / 15 / 0 | 14 / 1 / 0 |
| started inside another agent program | 0 / 47 / 7 | 46 / 8 / 0 |
| the same, detached | 0 / 26 / 6 | 0 / 32 / 0 |
| a program in no row inside Claude Code, 5 cases | 5 wrong | 2 wrong |

What was tried for each and what is left untold: `signs/report.md`.

- By: the nearest program above the command that is no shell, with its variable; where the chain ends before any program,
  the variables alone, if they name one. Contradiction or a stranger: nobody. Over MCP: `clientInfo.name` alone.
- Tricks taken: three by-product variables (Droid, Cline's CLI, Aider), Claude Code's shell by its command line (its
  sandbox runs the command under a nameless process), the process by three names (Claude Code's own installer calls the
  file by its version), a chain that goes on past ended Git Bash shells, an emptied environment by its missing home folder.
- Not taken, with figures in `signs/report.md`: who reads the output, what was written last, the innermost, `PATH`, the
  kernel's number. They tell a known program that detaches its command inside another one; that is "nobody" now, which is
  safe. **One case stays wrong in the costly direction**: a program in no row that detaches its command (`setsid`) inside a
  known one is taken for that one.
- Costs 13 ms on Windows, under 1 ms on Linux; a look that fails names nobody.
- The ways for an unknown program, weighed and not built. (a) Measured once by `--probe`: the agent has to spend a call
  and to judge its own output, which weak models did badly in the wording tests, and the number has to be kept by some
  sign of the program, which is what is missing. (b) The agent names its program (`--client`): models often do not know
  the harness they run in, and one that names a larger one loses text. I would take neither; `--chars` stays for them.

## Checked

- **Our answers in every program** (`signs/own.md`): pages of 5 000, 20 000, 28 000 and 100 000 characters, English and
  Russian, read to the end in the shell, over MCP and by sub-agents of 16 programs in containers. Every answer came whole and
  under its limit, each program was named rightly, no `next:` of a recognised one names a size. In Claude Code: 20 000 and
  28 000 English in one answer, both ways; 100 000 in 5 answers in the shell and 3 over MCP (Codex, on the old size: 15).
  This run found what the probes had missed: Gemini CLI cuts at 64 KB beside its characters; the row is mended and checked.
- **In Claude Code on Windows**, the real one: the same pages from the Bash tool of a session's agent and of its own
  sub-agent: whole as printed, no file, no `--chars`. Recognised from Git Bash and PowerShell, piped, redirected, detached.
- **An unknown program's answers**: 3 062 on saved pages, old code against new: none differs.
- **Suites on the tree with `dev` merged** (763fdce), Windows: contract, props, images, reading, office, docreaders, formats,
  fixes, statuses, security, sources, setup_audit, environment, mcp_parallel, mcp_smoke, callers (66 ok), callers_stand: no
  failure. blocks, channel, cjk, deadline, speed, timeouts: green before the merge, not repeated. callers on Linux (WSL):
  67 ok. Lint and vermin (3.8): clean.
- **Review**: Opus, three looks. The first found a hang (`--chars` under about 100), the installer's name of Claude Code, a cap
  put on asked sizes and more; all mended and looked at again; the last look found nothing that holds the merge. Not taken: a
  `+` for Kiro and Claude's chat (point 3 below), lowering the default (point 4), another way to macOS's parent of another
  user (harmless).
- **Not checked**: macOS (the code was read by the reviewer; `tests/callers.py` is in both workflows and tells: look at the
  first CI run); programs on Windows other than Claude Code; interactive sessions; Chinese in the real programs (reckoned
  in the suite only).

## What the developer has to decide

1. **The rule in `CLAUDE.md`** "It is not fitted to one program or one machine". Proposed: "**It suits everyone.** It has to
   work for any agent, on any system and in any shell, a weak model included. What it knows of single programs is one table
   (`scripts/callers.py`) that only makes an answer larger; a program that is not in it loses nothing, and nothing else in
   the skill is fitted to a program or a machine."
2. **Codex.** Its shell passes 40 000 bytes with OpenAI's models and 10 000 with any other, and nothing shows which it is.
   Now `+`: 7 900 characters and `--chars` named. The other way: 39 600 bytes for all, and whoever runs another model in
   Codex gets answers with the middle cut out until the agent asks for less. I recommend the present one.
3. **Rows that no run has checked**, for want of a login: Kiro and Cline in VS Code (constants read in their code), Zed and
   Roo Code (source), Claude's desktop chat (Anthropic's page for connectors; three times our cap). They have numbers now.
   One line to paste in each: `docs/callers.md`, the last section. Cursor's shell has a `+`: there are only users' words.
4. **The default for an unknown program** passes everywhere but in Antigravity's shell, for a text of more than some 210
   lines: it counts a byte more for each line. Antigravity itself is recognised. Lowering the default to 9 690 bytes would
   close it at 3 % of every Russian or Chinese answer. I recommend to leave it.

5. **Gemini CLI with nobody to ask (`gemini -p`) refuses the command under `next:`**: its guard distrusts a path or an address
   that stood in an earlier output. As old as `next:` itself, and rarer now, since pages up to 39 900 characters come whole.
   Its sub-agents and MCP are not touched. Should `README.md` name MCP as the way for Gemini CLI? I recommend one line.

## Decided by me, beyond the brief

- 50 000 characters is the most an answer holds unasked, even where a program passes more (goose and Claude's chat over
  MCP, Aider).
- A size under 7 000 is honoured (the second find): the header and a line or more, from 1 000 characters; `next:` goes on in
  the usual size. `limits()` lets a too small one grow, so the reason of `CHARS_MIN`, a line shown in part, holds.
- The early end of a window (the first find) is left: a list without blank lines, its short lines first. Of 376 saved pages
  over one answer 15 first pieces are under 70 % of the size. The mend saved 4 answers of 1 553 and tore 6 more
  paragraphs. Figures in `docs/answer.md`.
- With pictures in the answer (`inline_images`) the text gives way only where one was left out for the limit.
- A lowered `MAX_MCP_OUTPUT_TOKENS` is followed. Settings kept in files (Claude Code's `bashOutputMaxChars`, Gemini's and
  Qwen's thresholds) cannot be seen: `--chars` is the way back after a cut. `COPILOT_LARGE_OUTPUT_THRESHOLD_BYTES` could be
  followed in the same way, by one word in the table.
- `next:` run later from another program goes on at the same line, in a piece of that program's size: blocks go by line
  numbers, so nothing is lost or repeated.
- `README.md` says in its Usage part what one answer holds; nothing was added under What it promises.

## Lines for the documents

`ARCHITECTURE.md`, the modules' table:

> | `callers.py` | which program called, and how much of an answer it passes on: a table on top, the recognising below |

`ARCHITECTURE.md`, a mechanism:

> **The size of an answer.** `answer.limits(chars, passes)` makes it of the size asked for and of what the calling program
> passes on (`caller_passes()` on the command line, `_CLIENT` in the server); whatever prints a page's text renders within
> it, and `answer.carried()` says what `next:` names. What is known of a program is a row of `callers.TABLE` and stands
> nowhere else in `scripts/`: no `if` for a program. A sign that may name the wrong program is worse than none, for a larger
> answer than the caller passes comes cut; an unknown one gets the size that they all pass. The suites are fixed to "no
> program known" (`READ_PAGE_TEST_CALLER`, `tests/harness.py`). More: `docs/answer.md`, `docs/callers.md`, and
> `docs/adding.md`, A program that calls the skill.

`CLAUDE.md`, the map:

> - `docs/callers.md`: how the limits of the programs that call the skill are measured (`tools/callers/`), and what only a
>   logged-in person can check.

`STATE.md` or the release's list: `python -X utf8 tools/callers/run.py` before each version (`docs/release.md` names it).

## Along the way

- `stand/brief.md` held two paths of this machine with the user's name. They are cut out, but stand in the branch's history
  (3df5421 to 103e22a), which is not pushed: merge it squashed, or have the history rewritten first.
- With `inline_images`, a picture whose marker stands in an outline of first words (a text without headings) is attached
  there too, and again at its place: seen in a test of mine, as old as `content_blocks()`. For `mcp-one-answer`.
- Debt: `rows()` is parsed anew at each asking (under 1 ms, no cache to keep right). `fitted()` in `mcp_server.py` renders up
  to four times, twice that with pictures left out; it belongs to `mcp-one-answer`.
- `docs/deadline.md` had old timeouts of Codex: corrected by the research.
- Claude Code: an Agent call with `run_in_background` waited for its agent all the same, some three hours; work beside an
  agent goes by SendMessage and a file. `SendMessage` to a finished agent resumes it.
