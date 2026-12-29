# Our own answers, read in every program

The series `own` of `tools/callers/run.py` on `scripts/` of 7f3b423, 2026-12-29: 16 programs in containers, the stand-in model,
no login. Aider and the two sandboxes were run separately; Aider again after a mend of how the stand counts its answers. Pages of plain words, paragraphs of 300-600 characters, 5 000 to 100 000 characters; each read to its end (more
than the two steps asked for), in a sub-agent the two largest. In the shell a local file, over MCP from 127.0.0.1, for the
server refuses a file outside its cache.

**All that was asked holds, but for the command under `next:` in Gemini CLI's shell (finding 1).** Every other answer came
whole, no paragraph of a page is missing, each program was named rightly, no `next:` of a recognised program names a size.
Codex and Crush (a `+` in the table) got 7 858 characters at the most and `--chars 7900` / `chars=7900` under `next:`.

"en / ru": answers that the English and the Russian page took; 1 is the whole page at once. `it`: the program's own row.

| Program | way | named | 5 000 en / ru | 20 000 | 28 000 | 100 000 | largest answer, of the table's limit | came |
|---|---|---|---|---|---|---|---|---|
| Claude Code | shell | it | 1/1 | 1/2 | 1/3 | 5/7 | 29668 of 30000 bytes | whole, less the last newline |
|  | mcp | it | 1/1 | 1/1 | 1/1 | 3/4 | 49400 of 50000 chars | whole |
|  | sub | it | - | - | 1/3 | 5/7 | 29668 of 30000 bytes | whole, less the last newline |
|  | sandbox | it | 1/1 | 1/2 | 1/3 | 5/7 | 29680 of 30000 bytes | whole, less the last newline |
| Codex | shell | it | 1/1 | 3/4 | 4/6 | 15/21 | 7858 chars | whole |
|  | mcp | it | 1/1 | 3/5 | 4/6 | 15/21 | 7807 chars | whole |
|  | sub | it | - | - | 4/6 | 15/21 | 7858 chars | whole |
|  | sandbox | it | 1/1 | 3/4 | 4/6 | 15/21 | 7858 chars | whole |
| Gemini CLI | shell | it | 1/1 | 1/1 | 1/1 | - | 28361 of 39900 chars, 51076 of 65400 bytes | whole |
|  | mcp | it | 1/1 | 1/1 | 1/1 | 4/4 | 39161 of 39900 chars, 64671 of 65400 bytes | whole |
|  | sub | it | - | - | 1/1 | 4/4 | 39175 of 39900 chars, 64685 of 65400 bytes | whole |
| Qwen Code | shell | it | 1/1 | 1/1 | 1/1 | 5/5 | 29110 of 29500 chars | whole |
|  | mcp | it | 1/1 | 1/1 | 2/2 | 5/5 | 27636 of 28000 chars | whole |
| OpenCode | shell | it | 1/1 | 1/1 | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
|  | mcp | it | 1/1 | 1/1 | 1/2 | 3/5 | 50094 of 51200 bytes | whole |
|  | sub | it | - | - | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
| OpenCode 2 | shell | OpenCode | 1/1 | 1/1 | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
|  | mcp | OpenCode | 1/1 | 1/1 | 1/2 | 3/5 | 50094 of 51200 bytes | whole |
|  | sub | OpenCode | - | - | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
| Kilo Code | shell | it | 1/1 | 1/1 | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
|  | mcp | it | 1/1 | 1/1 | 1/2 | 3/5 | 50094 of 51200 bytes | whole |
|  | sub | it | - | - | 1/2 | 3/5 | 50108 of 51200 bytes | whole |
| Crush | shell | it | 1/1 | 3/4 | 4/6 | 15/21 | 7858 chars | whole |
|  | mcp | it | 1/1 | 3/5 | 4/6 | 15/21 | 7807 chars | whole |
|  | sub | it | - | - | 4/6 | 15/21 | 7858 chars | whole |
| goose | shell | it | 1/1 | 1/1 | 1/2 | 3/5 | 49435 of 50000 bytes | whole, less the last newline |
|  | mcp | it | 1/1 | 1/1 | 1/1 | 3/3 | 49400 of 200000 chars | whole |
|  | sub | it | - | - | 1/2 | 3/5 | 49435 of 50000 bytes | whole, less the last newline |
| Cline (CLI) | shell | it | 1/1 | 3/4 | 4/5 | 15/15 | 7786 of 7900 chars | whole |
|  | mcp | it | 1/1 | 3/4 | 4/5 | 15/15 | 7914 of 8000 json | whole |
| Copilot CLI | shell | it | 1/1 | 2/3 | 3/4 | 6/10 | 20145 of 20400 bytes | whole |
|  | mcp | it | 1/1 | 2/3 | 3/4 | 6/10 | 20272 of 20480 bytes | whole |
|  | sub | it | - | - | 3/4 | 6/10 | 20145 of 20400 bytes | whole |
| Droid | shell | it | 1/1 | 1/2 | 1/3 | 4/7 | 32347 of 32700 bytes | whole |
|  | mcp | it | 1/1 | 1/2 | 1/3 | 4/7 | 32391 of 32768 bytes | whole |
| Antigravity | shell | it | 1/1 | 3/5 | 4/6 | 12/21 | 9682 of 9790 bytes | whole |
|  | mcp | it | 1/1 | 3/4 | 4/6 | 11/20 | 10106 of 10240 bytes | whole |
|  | sub | it | - | - | 4/6 | 12/21 | 9682 of 9790 bytes | whole |
| Copilot (VS Code) | shell | it | 1/1 | 3/4 | 4/5 | 14/15 | 7938 of 8070 chars | whole, long lines broken |
|  | mcp | it | 1/1 | 3/4 | 4/5 | 14/15 | 8068 of 8192 chars | whole, less the last newline |
|  | sub | it | - | - | 4/5 | 14/15 | 7938 of 8070 chars | whole, long lines broken |
| VS Code, Copilot harness | shell | Copilot CLI | 1/1 | 2/3 | 3/4 | 6/10 | 20164 of 20400 bytes | whole |
|  | mcp | Copilot CLI | 1/1 | 2/3 | 3/4 | 6/10 | 20241 of 20480 bytes | whole, less the last newline |
|  | sub | Copilot CLI | - | - | 3/4 | 6/10 | 20164 of 20400 bytes | whole |
| Aider | shell | it | 1/1 | 1/1 | 1/1 | 3/3 | 49414 chars | whole |

A program that counts bytes needs more answers for Russian, which has two bytes a letter. A first answer to a page that does
not fit is a piece of some 7 900 characters on purpose, so 28 000 characters of Russian take three in Claude Code. A program
that is in no row gets what Codex gets: not run here, `tests/callers.py` holds it. Nine rows have no program on the stand
(`docs/callers.md`, the last section).

## Findings

1. **Gemini CLI 0.74.1 with nobody to ask (`gemini -p`, even with `--yolo`) refuses the command under `next:`** in its main
   conversation: "Tool execution denied by policy." The fault is not in `scripts/`: it is Gemini's guard against injected
   commands. By its code (read in the package by the reviewer and me) a word of a command is not trusted when it stood in an
   earlier tool's output and is an http(s) address, a path outside the working folder, or a shell script or a program;
   a person who is present is asked instead (not seen). `next:` holds two such words: the full path of `readpage.py` and
   the page's address or path. Tried one after another in a conversation, with local pages:
   - the command of the first read is let through, and so are further first reads as long as no answer had a `next:`;
   - after one answer with `next:` every command that names the script by its full path is refused, the first read of
     another page too;
   - with the script so named, a relative path for the page, a page inside the working folder and `cd` to the page's folder
     change nothing; `cd` to the script's folder is refused too, for that folder stood in `next:`.
   By the code a spelling that stood in no output would pass, for a file; not tried, and I would not build on it: it would
   be a way past a guard. For a page's address there is none.
   Its sub-agent read all pages to the end, and MCP is not touched (`read` goes on). So in `-p` a page over 39 900
   characters (Russian: 65 400 bytes, some 36 000) ends with its first piece in the shell. For the developer to
   decide: whether `README.md` or `references/` says so and names MCP for Gemini CLI.
2. **Gemini CLI cuts at 64 KB beside its characters**: Russian answers of 39 300 characters lost their last 3 100. Mended in
   7f3b423 on this finding (`65400 bytes`), and this run confirms it: 64 685 bytes came whole. The probes had missed it, for
   none of them is as dense at that size.
3. Droid loads the tools of an MCP server one by one when its model asks for them by name; a model that has loaded
   `read_url` alone has to load `read` before it can follow `next:`. It is told both names. Nothing to mend.

## Not checked

Chinese, three bytes a character (only that Qwen Code's shell passes 29 500 of them whole); an interactive session of any
program; Windows and macOS; pages with pictures; the skill with its environment installed; programs that want a login.

## Review

By a separate agent (Opus), which compared sent with received by code of its own, in all programs, and found the same. Taken: a page
of Aider's that never came was not told, a gap between two answers was not looked for, the version of the stand did not
count `own.py`, the printed line and the document were unclear, gaps in the tests. Not taken: `own.sizes()` beside
`run.counts()`, two counts of nearly the same units: one is of an answer in the table's units, the other of a probe.
