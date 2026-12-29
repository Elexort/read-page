# Can the skill tell which program calls it, and how much text does each program pass on?

## What it is for

One answer of the skill holds 7 900 characters today, the smallest output that any agent program passes on whole
(`scripts/answer.py`, its docstring; `references/answer.md`, How much one answer holds; `docs/answer.md`, The size of an
answer). `--chars` raises it, but the agent has to know its program's limit and ask. The developer's idea: find out which
program calls the skill and fit the size to it at once. The developer decides by what you find; we do not know yet whether
it can be done safely or for how many programs. On 247 pages of real research 36 % fit into one answer of today's size and
79 % into one of 28 000 characters.

## What to find out

For each program below, from its own source code or its own documentation (the file and the line, or the address, and the
version; "from memory" is not a source, a third party's word is named as such):

1. **The trace in a command's environment**: which variables its shell tool sets for the command it runs (`CLAUDECODE`,
   `AI_AGENT` and their like), with what values; whether they are set on purpose for this or by chance; since which
   version; whether they are also there where something else than the model runs the command (a terminal inside the program,
   a hook, a nested program: Codex started from Claude Code inherits its variables). Look at the libraries that already do
   this (for example Vercel's `detect-agent`), and at any convention that several programs follow.
2. **The name over MCP**: `clientInfo.name` and `version` in `initialize`, as the program sends them.
3. **The limit of a shell command's output** that reaches the model: how much, in what unit (characters, bytes, tokens,
   lines), whether it depends on the model or on a setting, whether that setting can be seen by the command (an environment
   variable, a file), what happens past it (cut in the middle, at the end, a path to a file).
4. **The limit of an MCP tool's result**, the same.
5. What happens when the skill is loaded inside a sub-agent or a wrapper of that program, if it differs.

The programs: Claude Code (command line, desktop app, web), Codex CLI and app, Gemini CLI, Antigravity, Cursor, Windsurf,
GitHub Copilot (CLI, VS Code), Cline, Roo Code, Kilo Code, OpenCode, goose, Crush, Amp, Qwen Code, Zed, Kiro, Droid
(Factory), Aider, LM Studio and Claude Desktop (MCP alone). A program whose limits cannot be found is told as such; do not
guess. The limits that `scripts/answer.py`, `references/answer.md` and `docs/deadline.md` state were read about 2026-11-26:
check them again and say what has changed.

## What to answer

- `report.md` in this folder: a table, a row a program: recognised in a shell by what, over MCP by what, the shell's limit,
  MCP's limit, the source of each, how sure. Under it: which recognitions are safe (a wrong one would let the answer be
  cut), which are not and why; what a nested program does to them; what share of a model's context the greater size
  takes; the smallest way to build it in this project (where: `limits()` in `scripts/answer.py`, `mcp_server.py`), what a
  user or an agent could still override, and what the safe behaviour is when nothing is recognised.
- The project's rule stands beside the idea: the skill suits every agent and is not fitted to one program (`CLAUDE.md`,
  Rules). Say where the idea would bend it and where not.
- Where a claim can be tried on this machine without touching the developer's settings or logins, try it: the names (never
  the values of anything that looks like a key, a token, an account or an address) of the variables in a command that
  Claude Code runs; how long an output of this session's shell comes back whole.

Constraints: change nothing but this folder; the repository is public, so nothing personal in it: no user name, no paths
of this machine, no account ids. No program is installed or started for this but in a container of WSL Debian, and none
is logged in. No keys, no paid services.
