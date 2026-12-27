# How the MCP server is built

How `scripts/mcp_server.py` works today: why it is a thin adapter over `readpage.py`, what a model is told, how the
clients count a result and so what one result may hold, and the protocol's details. Read it before changing the
server, its instructions or its tools. What a user of the server needs is `references/mcp.md`; how the answer itself
is built is `docs/answer.md`.

## A thin adapter

An agent without a shell cannot run `readpage.py`, but it can call a tool. The server adds no second implementation
of the reading:

- `tool_read_url()` runs `readpage.py` in a child process (`run_cli()`) with an argument list - `--json` and the flags
  first, the address last, after `--` - reads the manifest it prints, and renders the answer itself from that
  manifest and the folder's files (`answer.render()`, inside `fitted()`).
- `tool_read()` reads the folder's files. A `read` of `content.md` or `page.md` whose block may have a picture with
  no file yet runs `readpage.py` as a CLI continuation (`window_fetch()`: `--dir`, the saved copy), which downloads
  the block's pictures and rewrites their markers; its answer is not used. No child starts for a file of this machine,
  for a read that denied its pictures, or when no picture without its file could come.
- No second copy of the limits either: the answer's size lives in `scripts/answer.py`, the download caps and the
  timeouts in `readpage.py`, and the server imports them (`LIMITS`), so a CLI run and an MCP call cannot disagree.

The server uses the standard library alone, no MCP SDK, and speaks `PROTOCOL` (`2025-06-18`). `ownenv.use()` puts it
under the skill's own environment when `--setup` has made one. `tests/mcp_smoke.py` checks it at the protocol level,
`tests/contract.py` its answer, and `tests/mcp_sdk_client.py` it through the official Python SDK.

## How it differs from the command line

MCP and the command line differ as little as can be, and each difference is agreed with the maintainer (`CLAUDE.md`,
Rules). These are agreed. Whatever else differs today is to go: `ROADMAP.md`, mcp-one-answer; what of the setup and of
the service flags MCP should offer is open: `ROADMAP.md`, mcp-setup.

- **Names.** A flag is an argument with no dashes in front and underscores inside: `--allow-external` is
  `allow_external`. The server words the header's rows so too (The answer's rows in the tools' terms, below).
- **What a model is told**: instructions of at most 4 096 characters in place of SKILL.md, in the tools' own terms.
- **Files of this machine.** The command line reads any file; `read_url` and `read` open only the skill's own folders,
  the cache's pages and a folder with the skill's manifest, and no argument chooses where files are written: a model
  under a page's influence must not reach its user's files through the server.
- **Pictures and other files.** An agent with a shell opens the file that the answer names. One without cannot, so the
  server puts a picture itself into the answer (`inline_images`, the screenshots asked for, an address that is a single
  image), scaled to what clients take, and has a second tool, `read`, for the files of a page's folder. A sound goes in
  with `READ_PAGE_MCP_MEDIA=audio` alone, for few clients play one.
- **The size of a block.** The size asked for is the same, but the server counts the JSON of all the blocks of a result,
  as Cline does, so a block over MCP is as a rule somewhat shorter.
- **A read that hangs.** Both end by the 55 s deadline, with what they have by then. The server also stops a read that
  is still running at 58 s and says so, for a client gives up on a call at about 60 s, and then the model would learn
  nothing; a command is stopped by its harness. With `download` neither limit holds.
- **What the server keeps.** It has the settings, the keys and the code that it was started with: after `--setup`, an
  update of the skill or a changed variable it is started again. A command takes them anew each time.

## What a model is told

A model that reads with the server alone never reads SKILL.md: it has the server's `INSTRUCTIONS`, sent at
`initialize`, and the tools' descriptions in `TOOLS`.

- Claude Code (2.1.332) puts the instructions under "MCP Server Instructions" and keeps 4 096 characters of them: a
  longer text ends `… [truncated]`. Measured with a codeword after 4 KB of filler: the model never saw it, though the
  server had sent it whole. So the instructions stay under 4 096 bytes - a byte count is never less than the
  characters - and `tests/contract.py` holds them there. "When nothing works", their last part, would be the first
  lost. They are near the limit: what they gain next has to make its room.
- They carry SKILL.md's procedure in the tools' own terms: its rules (answer from the text; whose the words are;
  nothing invented; no signing in or clicking; `allow_external` for a public page alone), every status and its step,
  what `missing:` and `improve:` ask (`readpage.py --setup`, beside `mcp_server.py`, is a shell command: the user's to
  run, or the model's if it has a shell, on the user's yes; a key is a paid service's), what the first line's engine
  tells (a public service's copy or this machine's own work, and that `chain.tried` in `manifest.json` names every
  service asked), `content.md` and `page.md`, the markers, the time (and what to do when a client gives up on a call
  sooner) and "When nothing works". A phrase SKILL.md has too is in its words: `tests/contract.py` checks it in both,
  so an edit of one that leaves the other behind fails.
- The descriptions say whose the words are, short, for the clients that drop the instructions: `read_url`'s that the
  text, the outline's headings and the pictures are the page's, `read`'s that the text is; the call under `next:` is
  always a read of the same page, with nothing after it.
- Measured on 84 Haiku agents with the server alone (2026-12-01; these words against the four lines the instructions
  were before, 4 or 5 agents a cell): no page's request was followed under either (`docs/answer.md`). With these
  words agents searched `page.md` for a missing fact before reading on (4 of 4 in each of two tasks, where under the
  old ones they read on, two of them first trying `grep` in a shell they did not have) and named the outline's
  planted headings to the user as the page's words (5 of 5, against 0). Under the old ones agents turned `--refresh`
  into `refresh=true` by themselves, so `in_tool_terms()` showed no gain on Haiku. Not measured: what an agent does
  when its client gives up on a call before 58 s.

### The answer's rows in the tools' terms

`in_tool_terms()` rewords a copy of the manifest before the answer is rendered from it: `advice`, `missing`,
`improve`, `signals.document_note`, `screenshots_failed`, `env_failed`, `screenshot_unsupported`, the `ocr` notes and
`ignored`, and `status_reason` only where it is the advice's own copy (a read that stopped before any rule of its
own). `tool_terms()` turns a flag into the argument (`_SWITCH`: `--refresh` to `refresh=true`; `_VALUED`: `--ocr 3`
to `ocr=3`, `--file page.md` to `file="page.md"`, `--screenshots` to `screenshots=true`) and SKILL.md's "When nothing
works" into the instructions'. `readpage.py --setup` and its `--ocr-langs` stay, a shell command for the user.

Only the skill's own words are so worded:

- a flag where it stands alone, not inside a word, a host's name or an address (`files--refresh.lan` must not become
  `filesrefresh=true.lan`);
- nothing inside a quote of a page's or a site's words, an address or a path (`_KEPT`): `reason:` quotes a page's
  loading line, which may say "retry with --force-external", and must stay the page's words - reworded, it reached an
  MCP agent as the tool's own `force_external=true`, outside the frame.

The folder's `manifest.json` and the CLI's answer keep the CLI's words: only the server's answer is reworded.

## How a client counts a result

What a client gives the model of a tool's result decides what must fit, so the clients' code was read:

- **Cline's SDK runtime** - its CLI, and the VS Code windows on that bundle (cline/cline cbc7d14): an MCP tool
  returns the result object as the server sent it (`sdk/packages/core/src/extensions/mcp/tools.ts:29-46`,
  `extensions/mcp/client.ts:929-946`; the VS Code bundle's `apps/vscode/src/services/mcp/McpHub.ts:1721-1741` the
  same), the runtime keeps it as the call's output (`sdk/packages/agents/src/agent-runtime.ts:2601-2621`,
  `2676-2682`), and the message to the model takes `toPersistedToolResultContent(output)`
  (`sdk/packages/core/src/runtime/config/agent-message-codec.ts:296-302`), which makes an object its JSON,
  `JSON.stringify(output)` with no spaces (`sdk/packages/core/src/session/persisted-tool-result-content.ts:9-24`).
  That string is measured in UTF-16 units against 8 000 (`DEFAULT_MAX_TOOL_RESULT_CHARS`,
  `sdk/packages/core/src/session/services/message-builder.ts:29`) and past it cut in the middle, about 3 984 kept at
  each end, `...[truncated N chars]...` between and the cache notice after (`message-builder.ts:273-298`,
  `1619-1641`). So everything in the object counts: the JSON's own characters (35 before the first block's text),
  every escape of the text (`\n`, `\"`, `\\` two characters each; a block of 495 short lines gains 495), and
  `structuredContent`. The preview that would put `[image attached]` in an image's place
  (`tool-result-cache.ts:101-148`) is given that string, not the object, so an image block reaches the model as its
  base64 inside the text, cut, and no picture is seen.
- **Cline's legacy VS Code bundle** (the `legacy-extension` branch, 3.89.x,
  `apps/vscode/src/core/task/tools/handlers/UseMcpToolHandler.ts:176-213`): the text blocks joined by a blank line,
  an image passed as an image when the model takes them, `structuredContent` not read; cut at 400 KB.
- **Codex** (openai/codex bee5dc5, `codex-rs/protocol/src/models.rs:2488-2525`): with `structuredContent` the model
  gets that alone, serialised, in place of the text; without it the blocks.

What the server does with it:

- `result()`: a result is its blocks and `isError`, with no `structuredContent`: Cline would count such a copy against
  its 8 000 characters, and Codex would give the model the copy alone. The tools declare no `outputSchema`, so the
  protocol asks for none.
- `counted()` measures the blocks of one result as Cline's runtime sees them: the JSON of
  `{"content": [...], "isError": ...}` with no spaces, an image block as `IMAGE_STANDIN` (`[image attached]`, the
  most the server can do, though Cline itself shows the base64), the characters in UTF-16 units; the lines on the text
  of the blocks joined.
- `fitted()` renders the text inside the room the other blocks and the JSON leave it: rendered once, counted, and
  when over, rendered again from the size it has, since a block ends at a paragraph; at least half its block stays,
  four passes at most, a picture converted once. An outline (a quote no line holds) and a single image get one pass.
- With Cline, `inline_images` and `screenshots` are best left off and a picture's words read with `ocr`:
  `references/mcp.md` says so to the user.

What the MCP probe shows of that form in Cline's runtime: `docs/tests.md`, The probes.

## What one result may carry, and who enforces it

The limits someone enforces, the worst adequate case among clients with a 1M context; three groups, the first one
reached cuts:

| Limit | Value | Who enforces it |
|---|---|---|
| the text | 7 900 characters, 9 980 bytes and 495 lines, as on the CLI - the blocks of one result together, as Cline counts them: their JSON, with the notes after the text and `[image attached]` for each image | Cline (8 000 characters a tool result, MCP too), Codex, Roo Code (`answer.py`) |
| one picture | PNG or JPEG; a long side over `IMG_SIDE` (1 568 px) scaled down, proportions kept; at most `IMG_BYTES` (3.75 MB), a heavier PNG becomes one JPEG at q95 | xAI takes only PNG and JPEG; Claude on Bedrock 5 MB of base64; 8 000 px, and about 2 000 px when a request has more than 20 pictures |
| the whole answer | `ANSWER_TOKENS` (25 000): the text, plus `ceil(w/28)*ceil(h/28)` and `PATH_LINE_TOKENS` (150) for the path line a picture costs | Claude Code: measured, going over keeps the pictures but tells the model "OUTPUT TRUNCATED" |
| | `ANSWER_PICTURES` (256) | Qwen 3.6-plus, for the whole request |
| | `ANSWER_BYTES` (20 MB) | Gemini, the whole request with its text |

- `content_picture()` keeps the decorations out (`DECOR_REPEAT` 3 uses, `DECOR_SIDE` 48 px, `DECOR_BYTES` 1 KB) and
  the logos, icons, avatars and badges of `NAMED_SIDE` (100 px) or less by their name, `alt` or address (`NAMED`). A
  wrong guess costs one `read` of the file, which the marker names.
- `content_blocks()` takes the screenshots asked for first, then the content pictures, the biggest first, while the
  answer stays inside the three whole-answer limits, and places each right after its marker.
- `inline_image()` converts: Pillow for GIF, WebP, AVIF, BMP and scaling, PyMuPDF for SVG. MuPDF is kept silent
  (`readpage.pymupdf_quiet()`): MuPDF writes its errors on file descriptor 1, the server's stdout and its protocol,
  where an SVG with a broken picture would put lines that are no JSON-RPC. Only libjpeg's own warning of a broken
  JPEG, which the C library writes itself, reaches stderr.

## Media types

An `image` block is the only media type most hosts render: `audio` is rarely shown, a `resource` blob is usually
undecodable, `resource_link` is not rendered at all, and video has no block type. So pictures go as blocks and
everything else as text with a path; audio goes as a block only with `READ_PAGE_MCP_MEDIA=audio`.

## Protocol notes

- `initialize` answers with the server's own version, `PROTOCOL`, whatever the client offered. An older client is not
  downgraded: the spec allows answering with a supported version, but such a client will usually disconnect. One
  protocol era only.
- A JSON-RPC batch (a top-level array) is not part of 2025-06-18: `main()` answers it with `-32600` and goes on.
- Calls at once: each `read_url` and `read` call runs in a thread of its own (`answer_call()`), at most `CALLS` (4) at
  a time (`_SLOTS`), and each `read_url` in a child process, so that every call's stdout is its own: threads reading
  in one process were not an option, since `redirect_stdout` is global and caught another call's manifest. An answer
  goes out whole, on one line, under a lock (`write()`). Two calls for the same page do not write one folder at once:
  the second waits and gets the cached answer, if the first ends within the second's 58 s.
- `notifications/cancelled` (`cancel()`) kills that call's process tree, the browser and curl it started too, and
  the call gets no answer, as the spec asks; a call still waiting for a slot never starts. On Windows the tree is
  killed whole (`readpage.kill_tree()`, taskkill /T); on POSIX the child's process group gets SIGTERM - the read kills
  curl and the converters, which run in sessions of their own, itself, then goes - and the tree is killed after 2 s.
- `HARD_SECONDS` (58): every read ends by its own 55 s deadline, under the about 60 s at which clients cancel a call;
  `run_cli()` kills a read still running at 58 s (none with `download`) and says so. If that read had already printed
  its answer and only its exit hung, the answer is what the call gets.
- A file on this machine: `read_url` takes a path or a `file://` URL (`readpage.local_path()`) only inside the skill's
  own folders, `owned_dir()` after links are resolved - a page folder of its cache, or a folder with its manifest
  (`generator: read-page`); `read` takes only such a folder. So a model under a page's influence cannot read a home
  folder through the server.
- An address that starts with `-` is refused, and the child gets every address after `--`: a model's argument is
  never read as a flag, or `url="--setup"` would run the installer with no yes of the user's.
- A warm process for the next call (`spare_start()`, `spare_take()`): the server keeps one `readpage.py --serve-once`
  (`readpage.serve_once()`) with Python started and the imports done, curl_cffi among them: 0.28 s of a call on
  a fast machine, 0.55 s on an emulated Celeron (`docs/fetching.md`, Nothing kept warm between reads). A call takes it
  and a new one starts; each serves one call and exits, so nothing of one read reaches the next. It ends with the
  server: it reads an empty line and exits.
- UTF-8: before anything is read or written, and before any import, the server reconfigures its standard input
  (`utf-8-sig`) and output (UTF-8, LF), so a client config without `-X utf8` on a machine whose code page is not
  UTF-8 still delivers the arguments intact; a UTF-8 BOM before the first line (a file saved with one, piped in) is
  dropped, so the first message still parses. Under a POSIX locale that is not UTF-8 a folder the answer names is
  found again when a model sends it back, whether its name's bytes are the locale's or UTF-8 (`ownenv.fs_path()`);
  the reader's child, always in UTF-8 mode, makes the latter.

## Two tools, not more

`search`, `screenshot` and `click` belong to a browser-automation tool, not to a reader, and the privacy model here
does not cover them.
