# What a model is told: SKILL.md, the MCP texts, the answer

For a talk with the maintainer after the documents' move: what of it is superfluous. `SKILL.md` was held against
`INSTRUCTIONS` and `TOOLS` of `scripts/mcp_server.py` line by line on 2026-12-27.

**The same in both**, mostly word for word (`tests/contract.py` holds them together): the rules, whose the words are
among them; the statuses; `missing:` and `improve:`; what the first line's engine means; `content.md`, `page.md`, the
markers; how to go on after a cut; "When nothing works".

**Different by the way of calling.** SKILL.md alone: the command, its timeout, no pipes, PowerShell's encoding, exit
codes, reading without Python, `--dir`, `--json`. MCP alone: pictures and sound inside the answer, what to do when a
client gives up before 58 s.

**Different with no reason**, each with the lead's advice:

| What | SKILL.md | MCP | Advice |
|---|---|---|---|
| when to use it, and that it is not for web search | says it, in its description | silent | the same sentence in `read_url`'s description: a model picks a tool by it |
| the kinds of documents | ODT, RTF, a video's subtitles among them | not these | one list for both |
| the sample call with `allow_external` | has it | has the rule alone | agreed: `work/mcp-one-answer/decisions.md`, 2 |
| a sample of an answer | 8 lines | none | small models did well over MCP without it: try SKILL.md without it on them, then drop it |
| the files of `references/` | links six | no way to them | none for MCP; see below |
| `probe`, `probe_units`, for testing a client | silent | every model is shown both | out of the tool's description; a client is tested by the address `probe:N` |

**Who reads `references/`** (2 409 lines): of 48 goose sessions of November 2026 that used the skill, one opened a file
of it (`endpoints.md`). In the blind test in Antigravity the agent opened two (`answer.md`, `engines.md`), and not for
its task but for a report on the skill. To decide: what of the folder is worth keeping, and for whom.

**Measured with the server alone** (84 Haiku agents, 4 or 5 a cell, 2026-12-01; the instructions as they are against
the four lines they were before): with them agents looked for a missing fact in `page.md` before they read on (4 of 4 in
each of two tasks; before, they read on) and named planted headings as the page's words (5 of 5 against 0). No agent of
either kind followed a page's request. A cut of the instructions is held against these.

**In the answer**: the time on the first line goes (agreed). To look through with the maintainer: each row of the
header, the outline's length, the advice.
