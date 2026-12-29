# Can the skill tell which program calls it, and how much does each program pass on?

Read 2026-12-29. File and line of every fact: `sources/open-cli.md`, `sources/editors-and-copilot.md`,
`sources/closed.md`; Claude Code's sources and the trials are in this file.

## In short

1. **A shell command cannot reliably tell who reads its output.** Markers are inherited, several programs set none, and
   `AI_AGENT` by the public proposal (and by OpenCode 2 and Devin) keeps the OUTERMOST agent's name, while the limit is
   the innermost's.
2. **Over MCP it can tell the program** (`clientInfo.name` comes from the client that receives the result), but for
   many programs the name does not fix the limit: it depends on the model, the context window or a setting.
3. **Claude Code's shell limit is 30 000 bytes, not characters** (tried). `--chars 30000`, which
   `references/answer.md` names for it, gets even a plain English answer with a few `’` saved to a file, the model
   seeing 2 KB (tried). Its MCP limit counts characters (50 000) and tokens (25 000).
4. **Three programs pass less than 28 000 to a shell or MCP by default and set no usable marker in some mode** (Cline
   CLI, Roo, Zed), so "nothing recognised" must stay at 7 900.
5. **Recommended:** a variable `READ_PAGE_CHARS` (works for every program, bends no rule); on the developer's decision,
   automatic size over MCP for a short list of names; in a shell, at most Claude Code alone, and only if the risk in
   "Safe and unsafe" is accepted.

## The table

How sure: **T** tried here, **C** vendor's source code, **B** strings in the vendor's shipped bundle (never run;
reachability inferred), **D** vendor's docs, **S** vendor's staff, **3** third party, **—** not found. B and b are
`bytes`; ch is characters (in JavaScript programs UTF-16 units); tok is tokens.

| Program (version read) | In a shell, recognised by | Over MCP, `clientInfo.name` | Shell limit that reaches the model | MCP result limit | Source |
|---|---|---|---|---|---|
| **Claude Code** CLI, desktop (2.1.358) | `CLAUDECODE=1`, `AI_AGENT=claude-code_<v>_agent`, `CLAUDE_CODE_CHILD_SESSION=1` **T D** | `claude-code` **T** | **30 000 b**; past it a file + 2 KB preview **T**. Setting `bashOutputMaxChars` 4 000-128 000 (also b **T**), invisible to the command. Failed command: ~10 000 **T D** | 50 000 ch **T D** and 25 000 tok **D** (`MAX_MCP_OUTPUT_TOKENS`); past it a file + 2 KB. A tool may declare up to 500 000 ch (`anthropic/maxResultSizeChars`; 190 000 passed **T**) | code.claude.com/docs/en: env-vars, tools-reference#output-limits, mcp#mcp-output-limits-and-warnings; CHANGELOG 2.1.120, 2.1.154, 2.1.261 |
| Claude Code on the web | the same engine; `CLAUDE_CODE_REMOTE=true` **D** | `claude-code` (inferred) | as above (not tried); the setting may come from the repository | as above | env-vars, claude-code-on-the-web |
| **Codex CLI** (0.180.0) | `CODEX_CI=1`, `CODEX_THREAD_ID`, `CODEX_VERSION`; no `AI_AGENT` **C** | `codex-mcp-client` **C** | unknown model **10 000 B**, OpenAI ~40 000 B; cut in the middle. Bundled gpt-5.6/6.x run "code mode": 10 000 tok by default, ceiling ~48 000 B. Setting `tool_output_token_limit` **C** | unknown model **12 000 B**, OpenAI ~48 000 B **C** | open-cli §1 |
| Codex app | own variables —; engine as CLI | `codex-mcp-client` **C** (app-server) | as CLI | as CLI | open-cli §1 |
| **Gemini CLI** (0.74.1) | `GEMINI_CLI=1` **C D** | `gemini-cli-mcp-client` **C** (its `mcp list` check says `mcp-test-client` **T**) | **40 000 ch**, less when the context is nearly full; file, 20 % head + 80 % tail **C** | one text block: the same; several: 64 KB, head **C** | open-cli §2 |
| **Antigravity** (app 2.37.0, CLI 1.6.5) | `ANTIGRAVITY_AGENT=1` **B 3** | `antigravity-client` **B 3** | **—** no official number; the project's own ~10 KiB stands unconfirmed | 10 240 B, then a file (**D**, written for the SDK; **3** for the CLI) | closed, Antigravity |
| **Cursor**, now "Grok Build" (CLI 2026.12.23) | `CURSOR_AGENT=1` **B D S** | CLI `Cursor` **B**; IDE `cursor-vscode` **3** | **20 000 ch**; 20 000-40 000 is lost with no file **S**; IDE ~20 000 **S** | 40 000 B, then only a file name **B** | closed, Cursor; grok.com/news/cursor-is-now-grok-build; forum.cursor.com/t/163017 |
| **Windsurf**, now Devin Desktop (CLI 3000.18) | `AI_AGENT=devin_<v>_agent`, unless one is set already **D** | old `windsurf-client` **3**; new — | cut, whole in a file; number **—** **B** | — | closed, Windsurf |
| **Copilot CLI** (1.0.129) | `COPILOT_CLI=1`, `COPILOT_AGENT_SESSION_ID` **D** | — (an issue's author: `github-copilot-developer`, shared by hosts **3**) | **20 480 B**, then a file + short preview **D**; `COPILOT_LARGE_OUTPUT_THRESHOLD_BYTES` | the same **D** | editors §5 |
| **Copilot in VS Code** (1.151.1) | `AI_AGENT=github_copilot_vscode_agent`, `COPILOT_AGENT=1` **C** | product's name, `Visual Studio Code` (inferred; OSS build `Code - OSS`) **C** | **8 192 ch**, then a file and NO preview (experiment setting) **C**; before it the terminal's 20 000 cut | the same 8 192 per text block **C** | editors §6 |
| **Cline** (4.1.30; CLI 3.0.77) | VS Code foreground terminal only: `CLINE_ACTIVE=true`; CLI, background, JetBrains: **nothing** **C** | VS Code `Cline`; CLI/SDK over stdio `@cline/core` `0.0.0` **C** | **8 000 ch**, middle cut (env `CLINE_MESSAGE_BUILDER_MAX_TOOL_RESULT_CHARS`) **C** | 8 000 ch of the result's JSON; whole kept at a `cline://cache/` address **C** | editors §1 |
| **Roo Code** (3.54.0, **archived**, shut down 2026-05) | default mode sets **nothing** (`ROO_ACTIVE` in VS Code terminals only) **C** | `Roo Code` **C** | 10 240 B default (5, 10 or 20 KiB), head + tail, file **C** | no cut found **C** | editors §2 |
| **Kilo Code** (7.11.3) | `KILO=1`, `OPENCODE=1`, `AGENT=1` **C T** (MCP env) | `kilo` **C T** | 2 000 lines or **51 200 B**, tail, file **C** | the same, head **C** | open-cli §5 |
| **OpenCode** (1.19.6 and 2.7.0, both live) | `OPENCODE=1`, `AGENT=1`; 2.x adds `AI_AGENT=opencode` unless one is set **C** | `opencode` **C T** | 2 000 lines or **51 200 B**; 1.x tail, 2.x head + tail; file; config `tool_output` **C** | the same (2.x by default hands it to a script) **C** | open-cli §4 |
| **goose** (1.64.0, now `aaif-goose/goose`) | `AGENT=goose`, `GOOSE_TERMINAL=1` **C** | `goose-cli`, `goose-desktop`, or over ACP the HOST's name **C** | 2 000 lines or 50 000 B; past it only the last 50 lines, ≤10 000 B **C** | 200 000 ch per block, then a file name **C** | open-cli §7 |
| **Crush** (1.2.1) | `CRUSH=1`, `AGENT=crush`, `AI_AGENT=crush` **C** | `crush` **C** | 30 000 screen cells a stream, then 0.4 b a token of the context window (6 000-262 144 B) **C** | 2 000 lines / 51 200 B, then the window's cap **C** | open-cli §6 |
| **Amp** (binary of 2026-12-29) | older build: `AGENT=amp`, `AMP_CURRENT_THREAD_ID` **B** | `amp-mcp-client` **B** | current **—** (old: 50 000 ch tail) | old: 65 536 B per block **B** | closed, Amp |
| **Qwen Code** (0.34.0) | `QWEN_CODE=1` **C D** | `qwen-cli-mcp-client-<server>` **C** | 30 000 ch; past it the model sees only ~4 000 **C** | ~28 000 ch, then ~2 000 (inferred from two places) **C** | open-cli §3 |
| **Zed** (1.33.0) | `ZED_TERM=true` (the user's own terminal too) **C** | `Zed`, version `0.1.0` **C** | **16 384 B**, head only; `head_lines`/`tail_lines` lift it **C** | no cut found **C** | editors §3 |
| **Kiro** (CLI 3.14.0) | `KIRO_SESSION_ID` **B** | `kiro` **B** | 30 000 ch and over: 500 + 500 ch and a file **B** | the same **B** | closed, Kiro |
| **Droid** (CLI 1.42.0; numbers from 0.76.0) | no marker found **B** | `factory-cli` **B** | 40 000 ch, middle cut, file (old build) **B** | the same (old build) **B** | closed, Droid |
| **Aider** (0.86.0) | only incidental `OR_APP_NAME=Aider` **C** | no MCP **C** | none: the whole goes in **C** | — | editors §4 |
| **LM Studio** | no shell (Bionic, its agent app: —) **D** | `lmstudio-mcp-bridge` **3** (old log) | — | ~50 000 ch, silently cut **3** | closed, LM Studio |
| **Claude Desktop** (chat) | no shell on the user's machine | `claude-ai` **3**; also `local-agent-mode-<server>` **B 3** | — | ~150 000 ch (**D**, written for remote connectors); reports of a 1 MB error **3** | closed, Claude Desktop; claude.com/docs/connectors/building |

### Sub-agents and wrappers

- Claude Code: a sub-agent's shell showed the same 30 000 b and the same variables **T**. Agent SDK programs run the
  same binary and so send the same name (inferred).
- Codex: a sub-agent's limit follows its own model. Gemini: a sub-agent also caps each part at 64 KB.
- goose over ACP and Zed's external agents: the MCP name and the limit belong to different programs.
- Not examined for the others.

## Variables: what a marker is worth

- **The limit itself is in no command's environment:** no program sets it there. `COPILOT_LARGE_OUTPUT_THRESHOLD_BYTES`,
  Cline's variable and `MAX_MCP_OUTPUT_TOKENS` are seen only when the user set them; the other settings are in files.
- **Since:** Claude Code `AI_AGENT` 2.1.120, `CLAUDECODE` to MCP servers 2.1.154, `CLAUDE_CODE_CHILD_SESSION` 2.1.172;
  Codex `CODEX_CI` 0.87.0, `CODEX_THREAD_ID` 0.95.0, `CODEX_VERSION` 0.154.0; Gemini 0.1.14; Qwen 0.0.8; OpenCode
  1.0.100 (`AI_AGENT` by 2.2.0); Kilo by 7.2.0; Crush 0.53.0; goose `GOOSE_TERMINAL` 1.10.0, `AGENT` in today's shell
  tool 1.60.0; VS Code `AI_AGENT` 1.124; Copilot CLI 0.0.421; Devin CLI 3000.11.1; others not found.
- **On purpose:** `CLAUDECODE`, `AI_AGENT` (Claude Code, Crush, OpenCode 2, Devin, VS Code Copilot), `GEMINI_CLI`,
  `QWEN_CODE`, `CRUSH`, `CURSOR_AGENT`, `COPILOT_CLI`, goose's `AGENT`. Incidental: `CODEX_CI`, `ZED_TERM`,
  Aider's `OR_APP_NAME`, Kiro's variables.
- **Where else than a model's command they are** (examples): `CLAUDECODE` is in hooks, the status line, stdio MCP
  servers and **IDE integrated terminals where the user types** (D). `GEMINI_CLI`, `CLINE_ACTIVE`, `ROO_ACTIVE` are in
  the user's own commands inside the program; `ZED_TERM` in every Zed terminal.
- **MCP server processes often get none** (Codex, Crush, goose, VS Code, Zed), so the server must not look at the
  environment to learn its client. Claude Code's server gets `AI_AGENT=claude-code_<v>_harness` **T**.
- **Libraries:** Vercel `@vercel/detect-agent` 2.0.2 (2026-12-21) and GitHub CLI (`internal/agents/detect.go`) both
  read `AI_AGENT` first, then tool variables; `gh` itself ranks several of them "No first-party docs". Their order is a
  fixed priority, not "who is nearest".
- **Convention:** none ratified. An open proposal (agentsmd/agents.md issue 136, a third party's) asks for `AI_AGENT`,
  with "SHOULD NOT overwrite an inherited one: the outermost agent wins"; `AGENT` is read in incompatible ways.
- A name is not a marker: this session's shell also held variables named after two other programs, set by the
  machine's configuration, not by a running program.

## Nested programs

| Case | What the command sees | What a naive detector does |
|---|---|---|
| Codex started from Claude Code | `CLAUDECODE`, `AI_AGENT=claude-code…` inherited + `CODEX_*` | takes Claude Code (30 000 b); real limit 10 000 or 40 000 B |
| Cline CLI, Droid, Aider, Roo, any home-made agent, started from Claude Code | Claude Code's markers ONLY | takes Claude Code; Cline cuts at 8 000. **Cannot be seen from the environment** |
| Claude Code started from another agent | its own `CLAUDECODE`, `AI_AGENT` (it overwrites the outer one **T**), outer's other variables stay | two agents' markers: must answer "unknown" |
| OpenCode 2 or Devin started from Claude Code | `AI_AGENT=claude-code…` kept | `AI_AGENT` alone names the wrong one |
| Claude Code's MCP server under an outer `AI_AGENT` | the outer value, not overwritten **T** | irrelevant if the server reads `clientInfo` |

Walking the parent processes would find the nearest agent, but needs a way of its own on each system, the programs'
process names change, and it was not examined: not proposed.

## Safe and unsafe

A wrong recognition is not silent in most programs: the cut is told (a marker, a file path, "truncated"), and
`SKILL.md` tells how to go on. It costs calls, and in Kiro, VS Code and Copilot CLI nearly the whole answer. LM Studio
(3rd party) and Gemini's several-block case drop the tail with little or no notice.

**In a shell: nothing is strictly safe**, because an unmarked program inside a marked one looks like the marked one.
The only case worth considering is Claude Code: `AI_AGENT` starts `claude-code_` and ends `_agent`, and no other
agent's variable is set. What remains wrong: an unmarked agent inside its shell (Cline CLI, Aider, Droid, Roo, a
script's own), and a user who lowered `bashOutputMaxChars`. Never enough: `CLAUDECODE` alone (IDE terminals), `AGENT`,
a bare prefix.

Unsafe in a shell, and why: Codex (limit by model), Gemini and Crush (shrinks with context), Cursor, Cline, VS Code,
Copilot CLI, Roo, Zed (small), Qwen, Kiro (past the limit little is left), goose (50 lines left), Amp, Droid,
Antigravity, Devin (limit not known or old). OpenCode and Kilo pass 51 200 B and are otherwise the best candidates
after Claude Code, but their users can lower it in a config the command does not see, and an unmarked inner agent
inherits their variables too.

**Over MCP**, by name:

| Name | Verdict |
|---|---|
| `claude-code` | **Safe up to 28 000 ch** (50 000 ch, 25 000 tok). A lowered `MAX_MCP_OUTPUT_TOKENS` is in the server's environment and can be read |
| `opencode`, `kilo` | safe up to ~31 000 ch (51 200 B and 2 000 lines, and the answer's line limit grows with `--chars`), unless their config lowers it |
| `Cursor`, `cursor-vscode` | ~28 000 ch fits 40 000 B of English and Latin text; names may change with the rename |
| `kiro` | up to ~28 000 ch; near 30 000 almost all is lost |
| `claude-ai` | likely safe at 28 000; the source is remote-connector docs, and a chat's call may come as `local-agent-mode-…` |
| `codex-mcp-client` | **unsafe**: 12 000 B or 48 000 B by model |
| `Cline`, `@cline/core`, `Visual Studio Code` | **unsafe**: 8 000 / 8 192 |
| `crush`, `gemini-cli-mcp-client`, `goose-*`, `qwen-cli-…`, `lmstudio-mcp-bridge`, `Zed`, `antigravity-client`, `factory-cli`, `amp-mcp-client`, others | leave at default: depends on the window or the host, too close, or not known. LM Studio's local models often have small contexts |

## What the greater size takes of a context

Estimate, not measured: characters / 4 (English) to the byte budget / 3 (worst, CJK) tokens.

| `--chars` | tokens | of 32k | 128k | 200k | 1M |
|---|---|---|---|---|---|
| 7 900 (today) | 2 000-3 300 | 6-10 % | 1.6-2.6 % | 1-1.7 % | 0.2-0.3 % |
| 23 000 | 5 800-9 700 | 18-30 % | 4.5-7.6 % | 2.9-4.8 % | 0.6-1 % |
| 28 000 | 7 000-11 800 | 22-37 % | 5.5-9 % | 3.5-6 % | 0.7-1.2 % |

For a page read whole the total is about the same and takes fewer calls. An agent that needed only the outline or the
first block of a long page now pays up to 3.5 times more.

## The smallest way to build it

Order of precedence: `--chars` / `chars` given in the call > `READ_PAGE_CHARS` > what was recognised > 7 900.

1. **`READ_PAGE_CHARS`** (user's setting, empty = unset; `ARCHITECTURE.md`, Settings): read in
   `answer.chars_asked()` when nothing is asked (it already clamps to 7 000-150 000). It reaches a command through the
   program's own `env` settings and an MCP server through its config's `env`. Suits every program, detects nothing.
2. **Over MCP:** `mcp_server.handle()` keeps `params.clientInfo.name` at `initialize`; one small table name → chars,
   used when the call gives no `chars`; the existing `--chars` then goes to the engine and into `next:`. Nothing
   changes in `limits()`. To update: the `chars` descriptions in `TOOLS` and, if needed, `INSTRUCTIONS`.
3. **In a shell (only if the developer accepts the risk):** one function in `answer.py` or `ownenv.py` answering
   "chars for this environment", with the single Claude Code rule above, used by the same default. It covers CLI,
   desktop and cloud sessions.

Size for Claude Code in a shell: **23 000** (`limits()` ties bytes to characters at 9 980/7 900, so 23 000 is
29 055 b, under 30 000). To give 28 000 characters there, `limits()` needs a byte bound of its own (about 29 500), and
`next:` would have to carry or recompute it: a second step. The share of the 247 pages that fit 23 000 was not
measured (between 36 % and 79 %).

Overrides: a call's `--chars 7900` always wins (the way back after a cut, which `SKILL.md` already gives), then the
variable. Nothing recognised, two programs' markers, or an unknown value: **7 900, as today**.

## The project's rules

- "It suits everyone… not fitted to one program or one machine" and "Where nothing but a case of its own will do, the
  developer decides": `READ_PAGE_CHARS` keeps the rule; a table of names (2) and the Claude Code rule (3) are cases of
  their own and need the developer's word. They never make any other program's answer differ.
- "MCP and the command line differ as little as can be": (2) without (3) is a new difference, to be agreed and written
  in `docs/mcp.md`.
- "A loss that the answer does not tell will not do": a wrong recognition is told by the program's own cut in all but
  the cases named above.
- A table goes stale: within this one month Cursor was renamed, Codex's MCP limit and timeout changed, and Zed's
  message changed. Each row needs a date and a source.

## What has changed since about 2026-11-26 (or was not so)

- **Claude Code:** 30 000 is bytes for a command's output. `BASH_MAX_OUTPUT_LENGTH` no longer raises what is shown
  inline for a successful command **T**; the setting `bashOutputMaxChars` (to 128 000) does. So "150 000, Claude Code
  with its limit raised" (`answer.py`, `CHARS_MAX`; `references/answer.md`) is not a shell limit any more.
  **`references/answer.md`: "Claude Code 30 000" should read about 23 000 as `--chars`.** By the same ratio the other
  figures there are bytes too: Codex ~40 000 B → `--chars` ≤31 000. goose and OpenCode also cut at **2 000 lines**,
  and `--chars C` allows C × 495/7 900 lines: over about 31 900 a page of short lines passes it. So ≤31 000, not 50 000.
- **goose** is not simply 50 000: past it only the last 50 lines (≤10 000 B) remain.
- **Codex:** 10 000 / 40 000 B hold; MCP gets 1.2 times that; new models run code mode.
- **Cline:** 8 000 holds, MCP too; the 500 lines are the last 500, in the foreground terminal only.
- **Roo Code** is archived (before the date; `answer.py`'s docstring still names it). 10 240 B was its default.
- **Zed:** 16 384 B holds; the message is now "Command output too long: showing only the first K bytes, truncated at
  the L-byte limit…", so `harness_cut`'s `head:` imitates an older one.
- **VS Code Copilot** (not in the project's texts): 8 192, file without preview. The default answer fits by ~300.
- **Antigravity:** no source confirms or denies the measured 10 137 / 10 463.
- **Timeouts (`docs/deadline.md`):** Claude Code 120 s, up to 600, holds **D**. Codex: a command is not stopped at
  10 s; after 10 s (default `yield_time_ms`) the call returns and the command goes on **C**. Codex MCP: **300 s** now,
  not ~60 **C**. OpenCode 120 s holds (2.x then moves it to the background) **C**. Gemini MCP 10 min holds **C**.
  Cline MCP 60 s holds **C**. Claude's connectors docs give 240 s (remote; local not found) **D**. Cursor's figures and
  Kilo's command timeout were not rechecked.

## What was tried, and how

- This session (Claude Code desktop 2.1.358, Windows, a sub-agent), Bash and PowerShell: 29 800 b (10 430 ch) and
  29 990 ch ASCII came whole; 30 400 b (10 640 ch) went to a file. `read-page … --chars 30000` on a local English
  text with `’` printed 29 897 ch / 30 613 b and was saved to a file.
- Claude Code 2.1.358 in a throwaway podman container of WSL Debian, not logged in, against a stand-in model on
  127.0.0.1 with a placeholder for the key: every Claude Code **T** about variables, limits, nested values and
  `clientInfo`. The stand-in counts no tokens, so the 25 000-token limit was NOT measured.
- Gemini CLI, Qwen Code, OpenCode, Kilo in the same way, their `mcp list` against a probe server.
- The containers and the pulled image are removed. The read above left one folder in the skill's cache; it is removed.
- Nothing else was installed or run; the other facts are read, not observed.

## Not established

Codex app's own variables; Copilot CLI's MCP name; Devin's limits; Amp's and Droid's current limits; Antigravity's
shell limit; LM Studio beyond users' reports; Claude Desktop's limit for a local server; Claude Code on the web
(not tried); whether the Claude desktop app's terminal panel sets `CLAUDECODE` (not tried, it is the developer's
window); Claude Code's cap on several parallel results together (not looked at).
