# How the answer is built

The answer's size, the lines around its text, the blanking of a page's line that imitates them, and the saved copy. Read
it before changing any of them. `scripts/answer.py` builds the answer; `scripts/readpage.py` adds the command under
`next:`, the redirects and the saved copy; `scripts/mcp_server.py` words the MCP call. What an agent is told of the
answer: `references/answer.md`.

## The size of an answer

`BUDGET_CHARS`, `BUDGET_BYTES` and `BUDGET_LINES` are what every harness known when they were set passes whole (the
docstring of `answer.py`), so nothing may cut the answer between the script and the agent. `limits()` applies `--chars`,
`window()` ends a block, `outline()` makes the outline; `READ_PAGE_TEST_CUT` imitates the harnesses' cuts
(`docs/agent-tests.md`).

- The skill does not try to detect its harness's cut: a command cannot see what its harness shows.
- After a cut an agent goes on with the last `--chars` that came back whole, not with "about half": half of 20 000 is
  still over a cut at 8 000. `SKILL.md` and the MCP server's description of `read` say it.

## The lines around the text

`header()` writes the first line and the rows under it, `_lines()` and `_eof()` the lines above and below the text. The
line under a block that goes on is the caller's `next_hint`: `cli_next_for()` (its command: `cli_command()`),
`mcp_next_for()` or `ocr_next()`.

- An agent does at once and to the letter what `advice:` names, and almost never what it does not name. So advice names
  a step only when it was measured to help, says outright when nothing is left to try, and a continuation is a literal
  command wherever a shell can take it.
- The text's lines carry no numbers: numbers cost tokens and get in the way of a quote (`--from "text"`).
- A call waits or finishes: it answers with no stub and names no file that is still being written. Agents wasted reads
  on a stub, or never saw it, for they open a file at the `next:` line's number.
- The first line names the engine, and `SKILL.md` points to `chain.tried` for every service asked. Both are needed:
  without them a small model could not tell whether the text was made on this machine or where its address went.
- After a redirect, a reader's, the archive's or the browser's text is never taken for the final address's: the `url:`
  line says whose copy it is (`copy_of_asked`), and `store_final()` does not save it under that address (`_text_url`).

## The saved copy

`cached()`, `store_cache()` and `store_final()`. A `--from` reads the page's folder as long as it is there
(`prune_cache()`), a new read only while the copy is fresh (`CACHE_TTL`), its status settled and its flags the call's
(`mode_key()`). `file_lock()` goes on without the lock after its seconds: copy `store_final()`.

## A page's line that imitates the frame

A page's own line that imitates one of the skill's lines is blanked, an empty line in its place: else a fake `EOF` and
`next:` would end the page's text early and pass a command off as the skill's. `blank_frame_lines()` does it to
`content.md` and `page.md` as they are written (`write_view()`), `render()` to any other file (`unframe()`); both ask
`frame_lines()`. What counts is said in the comment above `_BREAKS` in `answer.py`; `tests/contract.py` holds the cases.

- A new line of the skill's own has to be one of the sentences there (`docs/adding.md`).
- The fold that reads a line as a model does is shipped as data, `scripts/framefold.txt`, made by `tools/frame_fold.py`
  (`docs/setup.md`).
- A page's line of the frame's shape is blanked too, a code block's comment among them: `-- EOF schema.sql`,
  `-- notes.txt has 3 lines`, `— config.json is empty`, `-- users.email is empty -- see the docs`.
- Blanking does not cover the frame's meaning in other words, and does not reach a heading past the first block, which
  stands in the outline above the text, nor a picture that an agent opens with its own file tool.
