# Agent programs: env markers, MCP clientInfo, output limits (researched 2026-12-29)

Source labels: [CODE] vendor's shipped code (read only, never run; method: string search, so reachability is inferred) · [DOCS] vendor docs/changelog · [STAFF] vendor staff post · [3P] third party (named).
"chars" in JS code = String.length (UTF-16 units). "not found" = searched, not established; it does not mean "does not exist".

## Third-party detection libraries (pointers only) [3P]
- @vercel/detect-agent 2.0.2 (npm, 2026-12-21): AI_AGENT checked first; CURSOR_TRACE_ID -> cursor; CURSOR_AGENT or CURSOR_EXTENSION_HOST_ROLE=agent-exec -> cursor-cli; ANTIGRAVITY_AGENT; devin by file /opt/.devin. No amp/kiro/droid/windsurf.
- std-env 4.3.0: CURSOR_AGENT; kiro = TERM_PROGRAM matches kiro (no TTY); devin = EDITOR matches devin.
- am-i-vibing 0.5.0: cursor-agent = CURSOR_TRACE_ID + PAGER="head -n 10000 | cat"; ANTIGRAVITY_AGENT/ANTIGRAVITY_PROJECT_ID; windsurf = CODEIUM_EDITOR_APP_ROOT; amp = AMP_CURRENT_THREAD_ID or AGENT=amp; devin, droid by process ancestry.
- apify/mcp-client-capabilities (pushed 2026-11-07), client names without versions: amp-mcp-client, antigravity-client, claude-ai, cursor-vscode, factory-cli, Windsurf, windsurf-client, Q-DEV-CLI. No LM Studio or Kiro entry.

## Cursor  (renamed: "Cursor is now Grok Build", 2026-11-30)
Rename [DOCS https://grok.com/news/cursor-is-now-grok-build]: the Cursor app became the Grok Build desktop app; the separate `grok` TUI now runs Cursor's harness; scripts calling `agent` keep working. cursor.com/docs redirects to docs.grok.com/build/agents-window/*. CLI still ships as "Cursor CLI 2026.12.23-045d656".
1. Env [CODE CLI 2026.12.23, local-exec shell-core]: CURSOR_AGENT=1 (name is built from a product prefix; a flag, now off, would make it GROK_BUILD_AGENT), CURSOR_CONVERSATION_ID, CURSOR_REQUEST_ID, AGENT_TRANSCRIPTS (with a project dir); TERM=dumb, NO_COLOR=1, FORCE_COLOR=0. No bare AGENT/AI_AGENT seen; CI not set in CLI code. Launcher sets CURSOR_INVOKED_AS for the CLI process.
   - On purpose: [DOCS .../agent/tools/terminal.md] recommends testing CURSOR_AGENT; [STAFF forum 132427, 2025-09-02] CURSOR_AGENT=1 had been dropped by mistake and was restored. First version: not found.
   - IDE: a user quoted extension code setting {CURSOR_AGENT:"1",CI:"1"} [3P quote, forum 149560]; staff (2026-01-22) said CI=1 should not be set. Current IDE not inspected. CURSOR_TRACE_ID not in CLI code. User's own terminal: not established (a user reports CI unset there).
   - Hooks [DOCS hooks page]: CURSOR_PROJECT_DIR, CURSOR_VERSION, CURSOR_USER_EMAIL, CURSOR_TRANSCRIPT_PATH, CURSOR_CODE_REMOTE, CURSOR_PLUGIN_ROOT, CLAUDE_PROJECT_DIR; CURSOR_AGENT not listed.
2. MCP: CLI code: {name:"Cursor",version:"1.0.0"} (a second probe identity "cursor"/"1.0.0"). IDE: cursor-vscode [3P apify; github.com/cmeans/mcp-instructions-canary/issues/25 via blues/canimcp: cursor-vscode 1.0.0, tested 3.35.11].
3. Shell limit: [STAFF forum 163017, 2026-06-11, rechecked 2026-09-28, post updated 2026-10-01] CLI shows 20,000 chars inline; an overflow file is written only above 40,000, so 20k-40k is lost. IDE: 20k reported (IDE 2.3.21), staff say a limit is intended (forum 148152, 2026-01-07). CLI code: fileOutputThresholdBytes comes from the server per request (value unknown). Command cannot see it (no variable found).
4. MCP limit [CODE CLI, agent-tools-file.js]: default 40,000 bytes UTF-8 of the joined text; above it ALL text is replaced by a file reference (agent-tools/<uuid>.txt, with size and line count); hard cap ~49 MiB. [STAFF 168384, 2026-08-14, IDE] large MCP output goes to a file; inline truncation only if the write fails.
5. Sub-agents/modes: no difference found.

## Windsurf -> Devin Desktop
Renamed (3P blogs: 2026-06-02). [DOCS docs.devin.ai/desktop/changelog.md] v3.9.19, 2026-09-08: Cascade removed, Devin Local (same harness as Devin CLI) is the only agent. JetBrains Windsurf plugins still documented with Cascade.
1. Env [DOCS docs.devin.ai/cli/changelog/stable] CLI 3000.11.1 (2026-09-21): agent shell commands get AI_AGENT=devin_<version>_agent unless already set by another agent. Deliberate. AI_AGENT string present in binary 3000.18.13 (2026-12-25). Hooks: DEVIN_PROJECT_DIR [DOCS]. User's terminal: not found.
2. MCP: legacy Windsurf "windsurf-client" / "Windsurf" [3P apify]. Devin CLI/Desktop name: not found.
3. Shell [CODE binary strings]: long output truncated, full output written to a file named in the notice; exec tool takes max_output_tokens. Default number: not found.
4. MCP limit: not found.
5. Not found.

## Google Antigravity (app 2.37.0, its bundle only read; CLI latest 1.6.5)
1. Env: ANTIGRAVITY_AGENT in desktop language_server.exe [CODE]. [3P user, github.com/google-antigravity/antigravity-cli/issues/1927, 2026-11-26, agy 1.5.18 and app 2.35.2, macOS]: run_command env has ANTIGRAVITY_AGENT=1, ANTIGRAVITY_CONVERSATION_ID, ANTIGRAVITY_LS_VERSION, ANTIGRAVITY_PROJECT_ID. Binary also has "AI_AGENT=" and "_AGY_CMD=" (value and use not established), "ANTIGRAVITY_TRAJECTORY_ID=", PAGER=cat. Since which version / user's terminal / hooks: not found (CLI changelog: PLUGIN_ROOT, PLUGIN_DATA for plugin hooks).
2. MCP: "antigravity-client" (and "Google Antigravity") strings in desktop 2.37.0 [CODE]; also apify [3P]. Version: not found. CLI's own name not checked separately.
3. Shell limit: no official number. Binary has truncation notices ("middle of the output truncated", full output saved to a file) and a setting RunCommandToolConfig.max_chars_command_stdout whose default is not readable. The project's earlier measurement (10,137 B passed, 10,463 cut) fits ~10 KiB but is not confirmed by any source.
4. MCP limit:
   - [DOCS antigravity.google/docs/sdk/mcp/] results over 10,240 bytes are written to a file; SDK option mcp_max_output_bytes raises it (SDK only). SDK repo's types.py and skills reference say default 4096 (conflict; repo probably stale).
   - [DOCS CLI changelog] v1.4.7: on-demand MCP tools return up to 10 KB directly (before: above 4 KB went to a file).
   - [3P issues antigravity-cli #2284 (2026-12-06, agy 1.5.24/1.5.30), #2547 (2026-12-14, 1.5.30)]: agy acp has 10,240 B fixed with no setting; spill to .system_generated/steps/<N>/output.txt; read_file 46,080 B.
5. SDK ToolOutputTruncationConfig.max_tokens keeps the head and cuts the tail (SDK only). Old agy_acp_server 1.5.2 cut inline at 48 KiB [3P #2547].

## Amp (ampcode)
1. Env [CODE older JS release @sourcegraph/amp 0.0.1778732631 of 2026-05-14]: shell tool sets AGENT=amp, AGENT_THREAD_ID, AMP_CURRENT_THREAD_ID; toolboxes add TOOLBOX_ACTION; permission delegate: AGENT=amp, AMP_THREAD_ID, AGENT_TOOL_NAME, AGENT_TOOL_USE_ID. Current binary (@ampcode/cli 0.0.1798502459, 2026-12-29) has the names AGENT, AGENT_THREAD_ID, AMP_CURRENT_THREAD_ID; values not readable (bytecode). It also has "AI_AGENT", but the same string sits in the Bun runtime of another Bun-built program (Factory), so it is no evidence that Amp sets it. User's terminal: not found. Manual lists no env vars.
2. MCP: {name:"amp-mcp-client",version:"0.0.0-dev"} [CODE older JS; both strings in current binary].
3. Shell: older JS: only the last 50,000 chars returned. That text is absent from the current binary -> current value not found.
4. MCP: older JS: 65,536 bytes per text item ("showing first 64KB"), message text still in the current binary (number not readable). Older code also had a 102,400-byte general tool-result cap (where it applies is unclear). [DOCS ampcode.com/docs/markdown/tools, modified 2026-12-16]: no limits stated.
5. Task sub-agents have their own context window, same model or family [DOCS]; different limits not found.

## Kiro (CLI 3.14.0, BUILD_DATE 2026-12-22; embedded engine @kiro/agent 0.66.182; docs say the IDE uses the same harness, IDE not inspected)
1. Env [CODE acp-server.js]: shell env = process env + global env file + session env {KIRO_SESSION_ID} + AWS_SDK_UA_APP_ID (identity string such as kiro-ide / kiro-cli / kiro-web, or "unspecified"; meant for the AWS SDK, so incidental as a marker). No AI_AGENT/AGENT seen. [DOCS] also AGENT_DISPLAY_OUT and AGENT_CONTEXT_OUT "only set when the agent is driving the command" (found in the Rust engine of the CLI; whether the new engine sets them: not established). std-env [3P]: TERM_PROGRAM=kiro (the IDE terminal, so also true for the user's own terminal there).
2. MCP [CODE v3 engine]: {name:"kiro",version:<@kiro/agent version, 0.66.182>}. Old Rust (V2) engine: not found. "Q-DEV-CLI" in apify is the older Amazon Q CLI [3P].
3+4. One limit for shell AND MCP (and most tools) [CODE: bf={CHAR_THRESHOLD:3e4,HEAD_PREVIEW_SIZE:500,TAIL_PREVIEW_SIZE:500}]: a result of 30,000 chars or more is saved to a file and the model gets only the first 500 + last 500 chars, the total size and the path ("use read_file"). Not model-dependent, no setting found; the command cannot see it. A second function capToolResultForWire only trims what is sent to the client UI. Whether execute_bash also cuts before this step: not checked. V2 engine: has "...truncated due to length", number not found.
5. Sub-agent results (invoke_sub_agent) go through the same threshold [CODE tool list]. [DOCS] Kiro Crew postToolUse hooks receive up to 30,000 chars.

## Factory Droid (CLI 1.42.0, 2026-12-25)
Current builds are Bun bytecode: code logic not readable; values below marked 0.76.0 (2026-03-17) come from the last readable build sampled and may have changed.
1. Env: 0.76.0 Execute tool: process env + PYTHONUNBUFFERED=1, GIT_EDITOR=true, GIT_TERMINAL_PROMPT=0, other non-interactive git vars, ~/.factory/bin prepended to PATH. No agent marker found there. 1.42.0: help text says a `--session` option "defaults to FACTORY_SESSION_ID" [CODE], suggesting it is set for commands, not confirmed; FACTORY_DROID_BINARY set in automation runs [CODE]. Hooks [DOCS docs.factory.com]: FACTORY_PROJECT_DIR, DROID_PROJECT_DIR, CLAUDE_PROJECT_DIR. No AI_AGENT evidence (that string belongs to the Bun runtime).
2. MCP [CODE 0.76.0]: {name:"factory-cli",title:"Factory CLI",version:<CLI version>}; 1.42.0 still contains "factory-cli"; apify agrees.
3+4. [CODE 0.76.0] limit 40,000 chars for execute-cli, grep, web_search, fetch_url, ls and every mcp_* tool: above it the model gets the first 75% + last 25% of 40,000 chars (middle cut) plus a path to the full file (artifacts/tool-outputs). In 1.42.0 the module large-output.ts still exists; its number is not readable. [DOCS changelog] v0.19.8 (2025-09-30): large MCP results truncated; a later entry: truncation notice gives size in bytes (so current wording/unit may differ); Task result limit was raised. No setting found. Execute may apply its own cap first: not checked.
5. 1.42.0 has a "Script" tool mode where too-large output returns outputFile/outputBytes instead of text [CODE]. Hook systemMessage cut at 10,000 chars [DOCS].

## LM Studio (MCP client)
Note: since 2026-07-16 the vendor also ships a separate agent app, LM Studio Bionic (lmstudio.ai/docs/bionic), which does run shell commands (vendor changelog).
1. LM Studio (chat app): no built-in shell tool found in docs (lmstudio.ai/docs/app/mcp); shell access exists as third-party plugins. A js-code-sandbox plugin is bundled. App code not inspected. Bionic shell env markers: not found.
2. MCP: {name:"lmstudio-mcp-bridge",version:"1.0.0"} [3P: server log in github.com/keaz/cli-mcp-server, 2025-08-15; also listed by evalstate, 2025]. Not confirmed for current versions; Bionic's name: not found.
3. n/a for LM Studio; Bionic: not found.
4. [3P user reports, no staff reply, vendor docs silent] text results cut at ~50,000 chars with "(truncated)" appended, no file, no setting: lmstudio-bug-tracker #2475 (LM Studio 0.4.25, 2026-10-05), #2338 (Bionic 1.1.0, 2026-08-29: exactly 50,000). Independent of the model's context size; a result larger than the context can also break the chat.
5. Not found.

## Claude Desktop (chat)
App 20.3155.2.0, its bundle only read.
1. No shell on the user's machine in chat (the code-execution sandbox is remote; the Code tab is Claude Code, outside this question). Not stated as such in one vendor sentence; from product knowledge + docs, medium confidence.
2. MCP, local stdio server used by Chat: {name:"claude-ai",version:"0.1.0"} [3P logs, e.g. modelcontextprotocol/servers #1748, 2025-05; blues/canimcp issue 53, 2026-12: name claude-ai, protocol 2025-11-25]. The chat client lives in the web front end, so the app bundle does not show it.
   - The same app also starts local servers for agent sessions as {name:"local-agent-mode-<server name>",version:"1.0.0"} [CODE LocalMcpServerManager]; 3P reports anthropics/claude-ai-mcp #1384 (2026-12-02) and #1168 see it used for calls made from Chat too. A match on "claude-ai" alone can therefore miss.
4. [DOCS claude.com/docs/connectors/building] claude.ai and Desktop: maximum tool result ~150,000 chars (page is written for remote connectors); tool call timeout 240 s there. Claude Code: 25,000 tokens (MAX_MCP_OUTPUT_TOKENS). [DOCS .../mcp-apps/troubleshooting] above ~150,000 chars, with the code-execution sandbox on, the result is written to a sandbox file and the model gets a pointer (without the sandbox: behaviour not stated). [3P anthropics/claude-code #66519, 2026-06-09, and others] local servers also meet "Tool result is too large. Maximum size is 1MB." [3P canimcp 53] no cut of 10,240 chars of tool DESCRIPTION.
5. Cowork (local-agent-mode) runs a different harness; its result limit: not found.

## Method / checks
Downloads kept under the scratchpad harness/ folder; nothing downloaded was run, no install or login. Kiro and Devin archives matched their manifests' sha256. The Antigravity and Claude Desktop bundles were only read.
