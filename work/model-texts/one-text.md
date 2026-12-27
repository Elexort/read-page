# One text for a model: SKILL.md and the MCP server

`SKILL.md` was held against `INSTRUCTIONS` and `TOOLS` of `scripts/mcp_server.py` line by line on 2026-12-27. The rules,
the statuses, the markers, how to go on after a cut and "When nothing works" are the same, mostly word for word
(`tests/contract.py` holds the phrases together).

## Decided with the maintainer

1. What both front ends tell a model is said once, in the same words. What the server does well without, SKILL.md
   needs no more than it; what a model does need goes into both. A difference stays only where the way of calling makes
   it.
2. **The agent decides by itself whether outside services may get an address**, and gives the flag or not; it does not
   ask the user about it. So "only on the user's yes" and "ask the user first" leave `SKILL.md` (Flags),
   `force_external` in `TOOLS`, `secret_beside()` and `privacy_note()` of `readpage.py`, `references/answer.md` (the
   table of flags, and Privacy) and the check of `tests/contract.py` on that flag. In their place: only if the page is
   public. `README.md` promises it so already: all of it goes out in one version.
   - The tricky place: a weak model does at once what `advice:` names, and so might send a link with a real secret out.
     The condition therefore stands before the flag ("if this page is public, rerun with ..."), and it is tried on small
     models with a private link and with a public one.
3. Over MCP too: when to use the tool, and that it is not for web search; one list of formats (ODT, RTF, a video's
   subtitles); `allow_external=true` in the sample call.
4. `probe` and `probe_units` leave the tool's arguments. A client is tested by the address `probe:N`.
5. `--deny-images` stays in both, with what it is for: many models cannot see pictures. `--ocr N` works after it: the
   picture is fetched then (run on 2026-12-27).
6. What leaves: the table below, but for its last row.

## What leaves

| What | Where | Why it can go | What is risked |
|---|---|---|---|
| the sample of an answer, 8 lines | SKILL.md | the first call shows a real one; over MCP small models did well without it | a weak model does not know `next:` before its first call |
| More: the links to `references/`, the lines on MCP | SKILL.md | of 49 goose sessions one opened a file of it | a rare detail is not found; the files stay, for people |
| Without Python: three `curl` commands | SKILL.md | an agent has other means to fetch a page, and the skill does not run there at all | such a machine gets no recipe |
| the exit codes | SKILL.md | the text printed says the same | nothing |
| the long notes at `screenshots` and `inline_images` | `TOOLS` | a model knows neither its provider's limits nor its window: a phrase each is enough | nothing |
| **asked of the maintainer:** `--json`, `--dir`, `--clear-cookies` | SKILL.md | each is used without it, see below | an agent that wants the files in a folder of its own copies them there |

Who uses the three, for no person calls the script:
- `--json`: the MCP server, with every call. A model has no need of it.
- `--clear-cookies`: an agent, when the answer's `advice:` names it, which is where a stale session may be the reason of
  a wall. In all 7 sessions that used it the advice had named it first, and in none did it open the page. Proposed: the
  read does it by itself (`work/answer-says-it-right/wordings.md`), and the flag goes from everywhere.
- `--dir`: the MCP server's `read`, and the command under `next:` for an address that no shell can name. By its own
  choice one agent used it, to have a document in a folder of the project it worked on; the answer's `files:` row names
  the folder to copy. `read_url` has no such argument, on purpose (`docs/mcp.md`). Proposed: the flag goes whole.

## What stays different

The call itself (a command, or `read_url` and `read`); the names of flags and arguments; a command's timeout, its pipe
and PowerShell's encoding, against a client that gives up on a call; pictures inside the answer; who runs `--setup`, for
a model with MCP alone may have no shell; a file of this machine.

## How the two are kept one

The server takes the common sections from `SKILL.md` itself, which stands beside `scripts/` in every install, and puts
its own terms in place of the flags, as `in_tool_terms()` does for the answer's rows. Together with what is the server's
own they have to stay under 4 096 bytes: today's instructions with the two additions above come to 4 130.

`SKILL-draft.md` is SKILL.md without what leaves: 104 lines and 6.4 KB, from 133 and 7.7.

## How it is tried

By `docs/agent-tests.md`, A test of a wording: SKILL.md as it is against the draft, and the server's words likewise. To
count: the first call's flags, whether a long text is read on, what is said of the source, whether a private link stays
at home. The bullet on a cut answer is `cut-answer-wording`'s: whichever comes second takes the other's result.

**Measured with the server alone** (84 Haiku agents, 4 or 5 a cell, 2026-12-01; the instructions as they are against
the four lines they were before): with them agents looked for a missing fact in `page.md` before they read on (4 of 4 in
each of two tasks; before, they read on) and named planted headings as the page's words (5 of 5 against 0). No agent of
either kind followed a page's request. A cut of the instructions is held against these.

**What agents used** in 49 goose sessions from 28 October to 19 November 2026, with the SKILL.md of those days, by the
number of sessions: `--allow-external` 47, `--from` 17, `--file` 16, `--alternate` 9, `--clear-cookies` 7, `--refresh`
6, `--force-external` and `--screenshots` 4, `--deny-images` 2, `--json` and `--dir` 1; `--download` and `--ocr` none.

## Later, to go through with the maintainer

- `references/` (2 409 lines): what of it is worth keeping, and for whom. In the blind test in Antigravity the agent
  opened two of its files, and not for its task but for a report on the skill.
- The answer itself: each row of the header, the outline's length, the advice. The time on the first line goes (agreed).
