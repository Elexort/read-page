# How the MCP server is built

The MCP server, `scripts/mcp_server.py`: what checks it and how it differs from the command line. Read it before
changing the server, its instructions or its tools. How it starts the engine is in `ARCHITECTURE.md` (The parts); what
a user of the server needs is `references/mcp.md`.

- Its checks: `tests/mcp_smoke.py` (the protocol), `tests/mcp_parallel.py` (calls at once, cancelling, which pictures go
  into the answer), `tests/contract.py` (the answer, the instructions' size and the phrases they share with `SKILL.md`),
  and, by hand and with the network, `tests/mcp_sdk_client.py` (through the official Python SDK).
- The one thing it keeps warm between calls is a spare `readpage.py --serve-once` (`spare_start()`,
  `readpage.serve_once()`). It serves one call and exits, so nothing of one read reaches the next.

## How it differs from the command line

MCP and the command line differ as little as can be, and each difference is agreed with the developer (`CLAUDE.md`,
Rules). These are agreed. Whatever else differs today is to go: `ROADMAP.md`, mcp-one-answer; what of the setup and of
the service flags MCP should offer is open: `ROADMAP.md`, mcp-setup.

- **Names.** A flag is an argument with no dashes in front and underscores inside: `--allow-external` is
  `allow_external`. The server words the header's rows so too (`in_tool_terms()`).
- **What a model is told**: instructions in place of SKILL.md, in the tools' own terms, under 4 096 bytes, for Claude
  Code cuts them there.
- **Files of this machine.** The command line reads any file; `read_url` and `read` open only a page's own files
  (`page_file()`) in its folder of the cache (`page_home()`), and no argument chooses where files are written: a model
  under a page's influence must not reach its user's files through the server. An agent that is to read other files has
  been given a terminal by its user; one without it is not meant to read them. A manifest makes no folder the skill's,
  for anybody can write one. On Windows a network path is refused by its letters (`on_network()`) before anything looks
  at it.
- **Pictures and other files.** An agent with a shell opens the file that the answer names. One without cannot, so the
  server puts a picture itself into the answer (`inline_images`, the screenshots asked for, an address that is a single
  image), scaled to what clients take, and has a second tool, `read`, for the files of a page's folder. A sound goes in
  with `READ_PAGE_MCP_MEDIA=audio` alone, for few clients play one.
- **The size of a block.** Both follow the calling program's limit, but a program passes on more or less of a tool's result
  than of a command's output, and the server knows it by another sign: `clientInfo.name` of `initialize` (`meet()`), for
  its environment says nothing of the client. What the server learns there also shapes its tools' descriptions
  (`tools()`), which a static `SKILL.md` cannot do. For a client that counts a result's JSON, as Cline does, and for one
  that is not known the server counts that, so a block is as a rule somewhat shorter there.
- **A read that hangs.** Both end by the 55 s deadline, with what they have by then. The server also stops a read that
  is still running at 58 s and says so, for a client gives up on a call at about 60 s, and then the model would learn
  nothing; a command is stopped by its harness. With `download` neither limit holds.
- **What the server keeps.** It has the settings, the keys and the code that it was started with: after `--setup`, an
  update of the skill or a changed variable it is started again. A command takes them anew each time.
