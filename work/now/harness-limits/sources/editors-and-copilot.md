# Harness facts, group b (checked 2026-12-29)

Confidence tags: [C] read in code, [D] read in docs, [3] third party's word, [I] my inference.
"units" = UTF-16 code units (JS string length).

## 1. Cline
Versions read: repo cline/cline tag v4.1.30 = commit 9989d14323 (VS Code ext 4.1.30, CLI 3.0.77 / tag cli-v3.0.77, SDK 0.2.3; all 2026-12-16). main has later commits, not read.
Note: docs/joining-replit.mdx: Cline accounts/credits wind down (end 2027-01-15); the open-source clients keep working [D].
JetBrains: plugin is not open-sourced (README.md:131) [D]; only the "standalone" build of the extension core is visible (IS_STANDALONE, forced to backgroundExec) [C].

### 1.1 Shell env
- VS Code, foreground terminal (default mode "vscodeTerminal", apps/vscode/src/shared/storage/state-keys.ts:77-80): `CLINE_ACTIVE="true"` (+ `SHELL=<profile shell>` when a shell path is chosen): apps/vscode/src/hosts/vscode/terminal/VscodeTerminalRegistry.ts:25-37 [C]. Set on the terminal, so it is also there when the user types in that "Cline" terminal; inherited by children. Also set in apps/vscode/src/hosts/vscode/hostbridge/workspace/executeCommandInTerminal.ts:15-21 (a UI action, not the model) [C]. Added by commit 3e2bdf8b1 (2025-08-12, package.json then 3.23.0) [C]. The user's own other terminals do not get it.
- VS Code "backgroundExec" mode and JetBrains/standalone: NO CLINE_ACTIVE; env = process.env + `SHELL` (apps/vscode/src/sdk/vscode-run-commands-tool.ts, createShellExecutor({env:{SHELL}}); sdk/packages/core/src/extensions/tools/executors/bash.ts:735) [C].
- CLI / SDK: no identification variable set for commands; env = {...process.env, ...options.env} (bash.ts:733-735) [C]. Incidental ones: commands run by the shared hub daemon inherit `CLINE_NO_INTERACTIVE=1` and `CLINE_BUILD_ENV` (hub/daemon/index.ts:475-500; CLI backend mode is "auto" = hub or local, runtime/host/host.ts:20-30); `CLINE_HOOK_AGENT_RESUME=1` only for resumed sessions (apps/cli/src/main.ts:783, runtime/run-interactive.ts:159) [C]. Not reliable as identification. No AI_AGENT.

### 1.2 MCP
- VS Code (and standalone): clientInfo `{name:"Cline", version:<extension version, e.g. "4.1.30">}` (apps/vscode/src/services/mcp/McpHub.ts:467-475; SdkController.ts:342-350) [C].
- CLI/SDK, stdio server: `{name:"@cline/core", version:"0.0.0"}` hard-coded, whatever the client name (sdk/packages/core/src/extensions/mcp/client.ts:266-270) [C]. CLI/SDK, HTTP/SSE: name = clientName option or "@cline/core", version or "0.0.0" (client.ts:839-846); runtime-builder.ts:230-236 passes no clientName [C].
- Server env: VS Code: MCP SDK getDefaultEnvironment() (small whitelist) + configured env (McpHub.ts ~500): no CLINE_ACTIVE [C]. CLI: full {...process.env, ...configured} (client.ts ~470; Windows shell:true) [C].

### 1.3 Shell output limit (layers)
a) VS Code foreground only: line buffer keeps the LAST 500 lines (MAX_UNRETRIEVED_LINES, integrations/terminal/constants.ts:58; bufferLine in vscode-run-commands-tool.ts shifts the oldest), then appends "... (N earlier lines dropped) ..." [C]. Process-level fullOutput cap 1 MB. (getUnretrievedOutput, VscodeTerminalProcess.ts:595-606, would keep 100+100 lines; the foreground tool path above does not use it.)
b) Executor cap: 48,000 units, middle cut (head 24k + tail 24k), "[... output truncated: N chars total. Refine the command ...]" (executors/output-limits.ts:20-40). The tool description tells the model "~48k" (definitions.ts:469,489) [C].
c) Before every model request: MessageBuilder cuts each string in the tool result to 8,000 units, middle cut, marker "\n\n...[truncated N chars]...\n\n", ~3,984 kept at each end (session/services/message-builder.ts:29, 1130-1200, 1619-1650; wired in runtime/orchestration/session-runtime-orchestrator.ts:439-449) [C]. This is the effective limit. run_commands returns an array of {query,result,...}, so the 8,000 applies per command's result string. run_commands is not in the recovery cache: the rest is lost.
- Changeable by env `CLINE_MESSAGE_BUILDER_MAX_TOOL_RESULT_CHARS` (message-builder.ts:49,97-110) [C]; set by the user in Cline's process env (a command would see it only by inheritance). No settings-file option found. Not model-dependent. Further context compaction can shorten older results (extensions/context/*), not examined in detail.
- Detach: after 300 s or "Proceed While Running" the rest goes to a log file whose path is in the result [C].

### 1.4 MCP result limit
- Tool result = the CallToolResult object; persisted as `JSON.stringify(output)` (session/persisted-tool-result-content.ts:12-23) [C]. So the 8,000 units count compact JSON: `{"content":[{"type":"text","text":"..."}]}` with `\n`, `\"` escaped (each 2 units); structuredContent, if returned, counts too.
- Same middle cut at 8,000. NEW since the earlier note's picture: MCP tools have resultPolicy "cache-oversized" (extensions/mcp/tools.ts:31): the full text is kept in session memory (YAML copy) and the model gets "Full result is temporarily saved to cline://cache/<session>/<uuid>.result.txt. Only read_files can access this cache URI" (message-builder.ts ~275-305; tool-result-cache.ts: max 16 MB, dropped after 5 idle iterations) [C]. Added by #14712, 2026-09-30.
- read_files gets 50,000 units; the env override above also lowers it.
- Earlier note (8,000 / ~3,984, MCP too) still true. "VS Code shows 500 lines" still true as last-500-lines, but 8,000 units applies on top.

### 1.5 Differences
VS Code foreground vs backgroundExec: no 500-line buffer and no CLINE_ACTIVE in background. Sub-agents (spawn_agent): limits not verified.

## 2. Roo Code
Status: repo RooCodeInc/Roo-Code ARCHIVED; README.md:66-68 "The Roo Code Extension was shut down on May 15th" [2026]; names ZooCode (github.com/Zoo-Code-Org/Zoo-Code, community fork, active: pushed 2026-12-29) and Cline as alternatives [D]. ZooCode not examined. Read: tag v3.54.0 (2026-05-15, final).

1. Env: `ROO_ACTIVE="true"`, `PAGER` ("" on Windows, else "cat"), `VTE_VERSION="0"`, etc. (src/integrations/terminal/Terminal.ts:153-181) only for VS Code-integrated terminals (also present when the user types there) [C]. DEFAULT execution is the execa provider (terminalShellIntegrationDisabled ?? true: core/tools/ExecuteCommandTool.ts:169,201; core/webview/ClineProvider.ts:2044), which sets only LANG and LC_ALL="en_US.UTF-8" over process.env, NO ROO_ACTIVE (integrations/terminal/ExecaTerminalProcess.ts ~37-55) [C]. Since-version: not found.
2. MCP: clientInfo `{name:"Roo Code", version:<extension version, fallback "1.0.0">}` (src/services/mcp/McpHub.ts:688-696). Server env: getDefaultEnvironment() + configured env; Windows wraps in cmd.exe /c [C].
3. Shell limit: preview 5 / 10 (default "medium") / 20 KiB UTF-8 bytes by setting terminalOutputPreviewSize (packages/types/src/global-settings.ts:48-59); head 50% + "[...N bytes omitted...]" + tail 50%; full output saved to a file, model gets "Output (size) persisted. Artifact ID: cmd-<id>.txt ... Use read_command_output tool" (integrations/terminal/OutputInterceptor.ts:93-340; ExecuteCommandTool.ts:549-568) [C]. Setting is in VS Code state; the command cannot see it (no env var found). Not model-dependent. Earlier note's 10,240 bytes = the default, unchanged.
4. MCP limit: no truncation found in core/tools/UseMcpToolTool.ts (text pushed whole) [C]; a later generic cut was not found (absence only).
5. Background/agent timeout returns "still running" with partial output. Subtasks: not examined.

## 3. Zed
Read: tag v1.33.0 (stable, 2026-12-16; 1.34.0-pre not read).

1. Env of agent terminal commands: `ZED_TERM="true"`, `TERM_PROGRAM="zed"`, `TERM_PROGRAM_VERSION=<app version>`, `TERM="xterm-256color"`, `COLORTERM="truecolor"` (crates/terminal/src/terminal.rs:650-659; applied via crates/project/src/terminals.rs:647) plus `PAGER=""`, `GIT_PAGER="cat"` for agent commands (crates/acp_thread/src/terminal.rs ~915-962, 992-997) [C]. ZED_TERM etc. are the SAME in the user's own integrated terminal and tasks, so they identify Zed, not the model. PAGER=""+GIT_PAGER=cat is agent-specific but not an identifier. No AI_AGENT/agent marker found. Inherited by children. Since-version of ZED_TERM: not found.
2. MCP: clientInfo `{name:"Zed", version:"0.1.0"}`: version is env!("CARGO_PKG_VERSION") of the context_server crate (crates/context_server/src/context_server.rs:155-160; crates/context_server/Cargo.toml version = "0.1.0"), not Zed's version [C]. Server env: Zed's process env + configured env (crates/context_server/src/transport/stdio_transport.rs:30-45); started through the system shell; no ZED_TERM added.
3. Shell limit: `agent.terminal_output_limit_bytes`, default 16384 UTF-8 bytes (crates/agent_settings/src/agent_settings.rs:29; assets/settings/default.json:1420) [C]. Keeps the HEAD only, cut back to the last newline (crates/acp_thread/src/terminal.rs ~845-865). Message: "Command output too long: showing only the first K bytes, truncated at the L-byte limit. If the part you need appears later in the output, re-run the command with tail_lines - only if it is safe to repeat." then the fenced output (crates/agent/src/tools/terminal_tool.rs process_content ~965-990). Wording CHANGED from the earlier note.
   - If the model passes head_lines or tail_lines, the byte limit is NOT applied at all (terminal_tool.rs:717-721): only the line selection bounds it [C].
   - Source is the terminal buffer: scrollback default 10,000 lines, max 100,000 (terminal.rs:885-886); which applies to agent terminals not verified.
   - Setting is in Zed settings.json; no env var. Not model-dependent.
4. MCP limit: none found: crates/agent/src/tools/context_server_registry.rs run() pushes every text part to the model whole (structuredContent not used; resource/audio dropped) [C]. No generic tool-result cap found in crates/agent (context compaction exists; absence only).
5. External agents (ACP) inside Zed: Zed sends ACP clientInfo name "zed" + app version (crates/agent_servers/src/acp/v1.rs:660-675; acp/v2.rs:255) [C]. Zed forwards its MCP servers to the agent in session/new (v1.rs mcp_servers_for_project), so the MCP client is then the external agent (its own clientInfo and limits) [C/I]. Agent's own shell tool: its own env/limits; no ZED_TERM insertion found in agent_servers / agent_server_store. If the agent uses ACP terminal/create, Zed runs it (ZED_TERM etc.) with the agent's requested output_byte_limit [C].

## 4. Aider
Read: main commit 5dc9490 (2026-05-22); latest release v0.86.0 (2025-08-09), llm.py lines identical.

1. Env: nothing set on purpose for commands. Incidental: aider sets in its own process env at start `OR_APP_NAME="Aider"`, `OR_SITE_URL="https://aider.chat"`, `LITELLM_MODE="PRODUCTION"` (aider/llm.py:12-14, imported by main.py:32) and children inherit them [C]. Same for /run, "!" typed by the user, model-suggested commands (confirmed by user), test and lint commands: model and user runs cannot be told apart. .env values are also loaded into the env. pexpect path (Unix tty) runs `$SHELL -i -c` (run_cmd.py:110-121); else subprocess shell=True.
2. MCP: no MCP client in the source (no "mcp" in aider/*.py or requirements) [C, absence].
3. Shell limit: none. Whole output is collected (run_cmd.py) and, after a user confirmation that shows the token count, added as a chat message (commands.py:1013-1045; coders/base_coder.py ~2465-2485) [C]. Bound only by the model's context. No setting.
4/5. n/a.

## 5. GitHub Copilot CLI
Read: npm @github/copilot 1.0.129 (latest, 2026-12-18; prerelease 1.0.130-x not read), platform package linux-x64 downloaded and only unpacked/searched (JS bundle cli-main.js + native runtime.node; much logic is compiled Rust); changelog.md of github/copilot-cli; docs.github.com.

1. Env: `COPILOT_CLI=1` for shell commands, hooks, language servers (changelog 0.0.421, 2026-03-03; confirmed by collaborator 2026-11-18 in github/copilot-cli issue #2107) [D]. `COPILOT_AGENT_SESSION_ID` for shell commands and MCP servers (changelog 1.0.29, 2026-04-16) [D]. Both set on purpose; inherited by children [I]. Settings `env` adds variables to every process (1.0.116). `AI_AGENT`: not found in the 1.0.129 binary strings. Whether COPILOT_CLI is set for the user's own "!" shell commands: not found.
2. MCP: clientInfo name/version NOT found in the 1.0.129 bundle by string search (built in native code). Issue #2107 author (2026-03-17) says it is `"github-copilot-developer"`, shared with the cloud agent and other hosts [3, unverified, may be outdated]. Server env (local): "PATH and a small set of platform-specific environment variables" inherited, others must be configured (docs how-tos/copilot-cli/customize-copilot/add-mcp-servers) [D]; plus COPILOT_AGENT_SESSION_ID; NOT COPILOT_CLI (issue #2107, 2026-11-18) [D/3].
3+4. Limit for ALL tools incl. shell and MCP: over 20 KiB (20480 UTF-8 bytes) the output is saved to a temp file; model gets path + preview (up to 500 chars per changelog 1.0.15). Env `COPILOT_LARGE_OUTPUT_THRESHOLD_BYTES` (positive number, set before start) [D: docs.github.com/en/copilot/concepts/prompting-and-context/context-management and .../copilot-cli-reference/cli-command-reference]. String in binary: "Output too large to read at once (N). Saved to: <path> ... Preview (first N chars):" [C]. A command sees the variable only if the user set it. Not documented as model-dependent. Also compaction/truncation of older messages when context fills.
5. Sub-agents / background shells: no different limit found.

## 6. GitHub Copilot in VS Code (agent mode)
Read: microsoft/vscode tag 1.151.1 (2026-12-19), Copilot Chat lives in extensions/copilot (0.79.0). microsoft/vscode-copilot-chat is archived (2026-05).

1. Env of the run_in_terminal tool's terminals: `AI_AGENT="github_copilot_vscode_agent"`, `COPILOT_AGENT="1"`, `GIT_PAGER="cat"`, `GIT_MERGE_AUTOEDIT="no"`, `GIT_EDITOR=":"`, `DEBIAN_FRONTEND="noninteractive"` (+ VSCODE_PREVENT_SHELL_HISTORY, VSCODE_AGENT_ZSH_FIXUPS): src/vs/workbench/contrib/terminalContrib/chatAgentTools/browser/toolTerminalCreator.ts:154-196; value in src/vs/platform/chat/common/aiAgentEnv.ts, stated purpose: identification, inherited by children [C]. A terminal profile's own env overrides. Since: COPILOT_AGENT commit 506033584 (2026-05-13, version 1.121.0 line), AI_AGENT commit 95744c7ac (2026-06-05, 1.124.0 line). Set only on agent-created terminals (hidden; if the user reveals one and types, the vars are there); not on the user's own terminals. The agent-host and its SDK agents (Copilot CLI, Claude, Codex) also get AI_AGENT (src/vs/platform/agentHost/...) [C]. TERM_PROGRAM=vscode is the general VS Code terminal marker [I, not re-read].
2. MCP: clientInfo `{name: productService.nameLong, version: productService.version}` (src/vs/workbench/contrib/mcp/common/mcpServerRequestHandler.ts:135-138) [C]; OSS product.json says "Code - OSS"; official builds are "Visual Studio Code" (/"... - Insiders") [I: official product.json is not public]. Local stdio server env: extension host process.env + envFile + configured env (src/vs/workbench/api/node/extHostMcpNode.ts:81-99); no AI_AGENT added there [C].
3. Shell limit, two layers:
   a) terminal tool: 20,000 units (MAX_OUTPUT_LENGTH, chatAgentTools/browser/outputHelpers.ts:9): over it, full text to file, message = header with path + first 500 chars + "[... middle of output truncated ...]" + tail (outputHelpers.ts:23-43; largeOutputFileWriter.ts) [C]. Optional compaction of output (setting, default false, experiment).
   b) then Copilot Chat: any tool result text part with length > `github.copilot.chat.agent.largeToolResultsToDisk.thresholdBytes` (default 8192; compared to JS string length; `.enabled` default true; both experiment-based, so servers may override) is written to a file and the model gets ONLY "Large tool result (NKB) written to file. Use the read_file tool to access the content at: <path>" (+ JSON schema if JSON), NO preview (extensions/copilot/src/extension/prompts/node/panel/toolCalling.tsx:962-1010; defaults configurationService.ts:805-810, package.json:4423-4440) [C]. Exempt: search/explore/execution sub-agent tools and memory. So inline limit by default = 8,192 units.
   c) if disk writing is off/fails: cap at 50% of the model's max prompt tokens (agentPrompt.tsx:91,155), 40% head + 60% tail, "[Tool response was too long and was truncated.]" (toolCalling.tsx:1012-1032). MODEL-dependent.
   - Also: terminal scrollback can lose the beginning ("Output exceeded terminal scrollback").
4. MCP limit: same b) and c), per text part; no separate MCP cap found in VS Code core. structuredContent, when present, is appended as an additional JSON text part (mcpLanguageModelToolContribution.ts:389-392) [C].
5. Async/background mode goes through the same 20,000 cut in run_in_terminal (runInTerminalTool.ts:2529); get_terminal_output not seen calling it (still subject to b). Settings are not exposed to commands (no env var).
