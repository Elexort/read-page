# Agent programs: identification and output limits (read 2026-12-29)
Confidence: [code] read in source at the named tag; [docs] read in docs; [3rd] third party; "not found" = not established.

## 1. OpenAI Codex CLI / app — openai/codex, tag rust-v0.180.0 (commit cc8ab2e); paths under codex-rs/
### Shell env (model tool `exec_command`; `shell_command` is now only a serde alias of it, protocol/src/openai_models.rs:335-339)
[code] core/src/unified_exec/process_manager.rs:95-106,1587-1600; core/src/exec_env.rs:41-52; protocol/src/shell_environment.rs:6-8,41-52
- CODEX_CI=1 (no comment on purpose; first tag with it rust-v0.87.0 in core/src/unified_exec/*), plus NO_COLOR=1 TERM=dumb PAGER/GIT_PAGER/GH_PAGER=cat COLORTERM="" LANG/LC_CTYPE/LC_ALL=C.UTF-8
- CODEX_THREAD_ID=<uuid> (from 0.95.0); CODEX_SESSION_ID + CODEX_VERSION="0.180.0" (0.148.0 / 0.154.0; doc comment "Exposes the shared root-session identity and harness version to shell commands"); CODEX_TOOL_CALL_ID (0.163.0); CODEX_PERMISSION_PROFILE when a named profile is active.
- CODEX_SANDBOX=seatbelt (macOS seatbelt only, core/src/sandboxing/mod.rs:286); CODEX_SANDBOX_NETWORK_DISABLED=1 when network is off (:280). Comments at core/src/spawn.rs:21-40.
- No AGENT / AI_AGENT in *.rs (grep).
- User "!" shell (core/src/tasks/user_shell.rs:155-175): THREAD_ID, SESSION_ID, VERSION set; CODEX_CI and TOOL_CALL_ID not (the unified-exec table is not applied there).
- Hooks (hooks/src/engine/command_runner.rs:525-546): env_clear (non-unix branch) then session env snapshot + hook env (PLUGIN_ROOT, CLAUDE_PLUGIN_ROOT... for plugin hooks, discovery.rs:334-339). No CODEX_* marker added there (not found).
- MCP server child (rmcp-client/src/utils.rs:15-55,163-180): NOT inherited wholesale: only DEFAULT_ENV_VARS (unix: HOME LOGNAME PATH SHELL USER __CF_USER_TEXT_ENCODING LANG LC_ALL TERM TMPDIR TZ; windows: WINDOWS_CORE_ENV_VARS), CA vars, and configured env/env_vars. No CODEX_* marker.
- Inheritance: default shell_environment_policy inherits all (ignore_default_excludes default true, config/src/shell_environment_policy.rs:136), so other programs' vars pass through; only NON_INHERITABLE_ENV_VARS (Codex's auth tokens) are scrubbed (protocol/src/shell_environment.rs:20-37). User config can restrict (inherit none/core, include_only, exclude, set). Nested programs inherit CODEX_*.
- npm launcher (codex-cli/bin/codex.js:215-232) also sets CODEX_MANAGED_PACKAGE_ROOT and CODEX_MANAGED_BY_{NPM,BUN,PNPM,VITE_PLUS}=1 in the Codex process (inherited by shell commands).
- Codex desktop app: closed source; what env it sets itself: not found. In app-server the name "Codex Desktop" is recognised as the client (app-server/src/request_processors/initialize_processor.rs:99).
### MCP clientInfo
[code] codex-mcp/src/rmcp_client.rs:1531-1536: name "codex-mcp-client", title "Codex", version = crate version ("0.180.0"), protocol 2025-06-18. Same for CLI, exec, app-server (hence app).
### Output limits
Per-model `truncation_policy`; 1 token = 4 bytes estimate (utils/string/src/truncate.rs:6). Cut is in the MIDDLE (head+tail kept), with "Warning: truncated output (original token count: N)" (utils/output-truncation/src/lib.rs:54-73; core/src/unified_exec/output.rs). Nothing is saved to a file.
- Model not in catalogue: Bytes(10_000) (models-manager/src/model_info.rs:~130). Bundled models.json OpenAI models: tokens 10000. A server-fetched catalogue may override (not checked).
- Setting `tool_output_token_limit` (config.toml) replaces the model's limit; for byte-mode models it is N*4 bytes (model_info.rs:33-45). Command sees neither env var nor the value (only via ~/.codex/config.toml).
- Shell, direct mode (core/src/tools/context.rs:598-672): cut = min(model policy, max_output_tokens arg the model passes, default 10000 tokens (unified_exec/mod.rs:76,254)). Unknown model: 10 000 bytes of combined stdout+stderr; OpenAI: 40 000 bytes. Header included in the final budget policy*1.2 (history.rs record_item_with_metadata ~l.900-925). Collection cap before that: 1 MiB head+tail (mod.rs:77).
- CODE MODE: bundled gpt-5.6/6.x models have tool_mode "code_mode_only" (models.json:21,198,...; gpt-5.5 null). The model writes JS; nested exec_command returns raw text to the script (up to 1 MiB; context.rs:520-545), and what the script prints is cut at `// @exec: {"max_output_tokens"}` default 10 000 tokens (code-mode-protocol/src/runtime.rs:17; core/src/tools/code_mode/mod.rs:366-376), then history again at policy*1.2 = 12 000 tokens ≈48 000 bytes (CodeModeToolOutput has no override; history.rs ~910-920), so a raised pragma does not pass ~48k bytes at default settings. Nested MCP results follow the same route.
- MCP result, direct mode (context.rs McpToolOutput::response_payload ~l.270-300): cut at policy*1.2 → unknown model 12 000 bytes; OpenAI 12 000 tokens ≈48 000 bytes; header "Wall time: ...\nOutput:" counts in it. No max_output_tokens argument. Middle cut. The 1 MiB truncate_mcp_tool_result (mcp_tool_call.rs:1268-1280) is for UI events only. Images are not counted as text (content items; audio has an estimate).
- User "!" shell record: model truncation_policy (core/src/user_shell_command.rs:13-22).
- MCP resource reads: same policy*1.2 (handlers/mcp_resource.rs:521).
### Sub-agents / exec / app-server
Same code; limit follows the sub-agent's own model. `codex exec` sets originator "codex_exec" (exec/src/lib.rs:322; HTTP header, not an env var or MCP name). No separate limit found.
### vs earlier note
10 000 bytes (unknown model) and ~40 000 (OpenAI) still hold for direct shell; new: MCP gets 1.2x (12 000 B / ~48 000 B); OpenAI catalogue models now mostly use code mode.

## 2. Google Gemini CLI — google-gemini/gemini-cli, tag v0.74.1 (commit b562fd5); paths under packages/
### Shell env
[code] core/src/services/shellExecutionService.ts:74-84 (doc comment: set "so downstream executables and scripts can identify that they were executed from within Gemini CLI"), :601-610; core/src/utils/shell-utils.ts:75-76
- GEMINI_CLI=1, GEMINI_CLI_IN_SHELL=1, TERM=xterm-256color, PAGER=cat, GIT_PAGER=cat. Docs: docs/tools/shell.md:135, docs/reference/commands.md:601. Commit 3dd6e431df (2025-07-24, #4791). No AGENT / AI_AGENT (grep).
- "!" user shell: same service, same vars (cli/src/ui/hooks/useExecutionLifecycle.ts:469).
- Hooks (core/src/hooks/hookRunner.ts:347-357): GEMINI_PROJECT_DIR, GEMINI_PLANS_DIR, GEMINI_CWD, GEMINI_SESSION_ID, CLAUDE_PROJECT_DIR; GEMINI_CLI not set there.
- MCP stdio child (core/src/tools/mcp-client.ts:2575-2622): GEMINI_CLI=1 + inherited env with secret redaction FORCED (names with KEY/TOKEN/AUTH/... dropped) + configured env.
- Inheritance: nested programs inherit all; shell env redaction off by default (on if settings security.environmentVariableRedaction or GITHUB_SHA/SURFACE=Github; services/environmentSanitization.ts). Other agents' vars are not cleared.
### MCP clientInfo
[code] core/src/tools/mcp-client.ts:2013-2017: name "gemini-cli-mcp-client", version = CLI version.
### Shell output to model (function `run_shell_command`)
- Raw buffer cap 16 MB (shellExecutionService.ts:52).
- core/src/scheduler/tool-executor.ts:210-270: if string length > threshold → whole output saved to <project temp>/tool-outputs/session-*/…txt, model gets first 20% + last 80% of threshold with path (utils/fileUtils.ts:814-830). Unit: JS string length (UTF-16 units). Threshold = min(4*(model token limit - last prompt tokens), truncateToolOutputThreshold) (config.ts:3881-3888); setting `tools.truncateToolOutputThreshold`, default 40 000, <=0 disables (then 64 KB bytes cap, utils/constants.ts:18). Not visible to the command except via settings.json. So near a full context the limit shrinks.
- The string includes "Output: " / Error / Exit Code lines and an untrusted-content wrapper (tools/shell.ts:1162-1190, 1410).
- Optional: `summarizeToolOutput` setting replaces output with an LLM summary (shell.ts:1374-1393; off by default). Experimental context management (experimental.generalistProfile / contextManagement, default off): different path, distillation above 10 000 tokens*4 = 40 000 chars, saved to file (context/toolDistillationService.ts; config.ts:1228-1235); read_file exempt.
- "!" command record: first 10 000 chars only (head) + "... (truncated)" (useExecutionLifecycle.ts:48-57).
### MCP result
- Same threshold (40 000 chars, head 20%/tail 80%, file) ONLY when the result is exactly ONE part with text (tool-executor.ts:271-330). Several content blocks: no 40k cut; only a total cap of 64*1024 BYTES over text parts, head kept, rest dropped, full saved to file (tool-executor.ts:336-440; utils/tool-utils.ts:178-205). Each text block is wrapped with an untrusted-content tag (mcp-tool.ts:585). Images/audio pass as separate parts (not counted).
### Sub-agents / non-interactive
Sub-agent executor additionally caps each part at 64 KB (core/src/agents/local-executor.ts:1283-1295). No separate non-interactive limit found.
### read_file
2000 lines default, 2000 chars per line, 20 MB (core/src/utils/constants.ts:10-12).
(version note) GEMINI_CLI string first seen in tag v0.1.14 (tools/shell.ts; absent v0.1.13).

## 3. Qwen Code — QwenLM/qwen-code, tag v0.34.0 (commit ac7a7ae); paths under packages/core/src unless said
### Shell env
[code] services/shellExecutionService.ts:1035-1046 (and :2090 pty path); services/shellContextEnv.ts:120-245; utils/sanitize-child-env.ts
- QWEN_CODE=1 (docs/developers/tools/shell.md:173, docs/users/features/commands.md:544: so scripts can detect they run inside the CLI), TERM=xterm-256color, pager vars.
- QWEN_CODE_SESSION_ID, QWEN_CODE_PROJECT_DIR, QWEN_CODE_CLI, QWEN_CODE_MODEL (active model id), QWEN_CODE_MODEL_IDENTITY, QWEN_CODE_AGENT_ID ("" for the main agent), QWEN_CODE_PROMPT_ID, QWEN_CODE_TOOL_CALL_ID. File comment: purpose is to let downstream scripts identify session/agent/prompt. No AGENT/AI_AGENT (grep). No GEMINI_CLI set.
- QWEN_CODE first seen in tag v0.0.8 (absent v0.0.7).
- "!" user shell: same ShellExecutionService (docs say QWEN_CODE=1). monitor and autofix-pr tools also set it.
- Hooks (hooks/hookRunner.ts:2030-2038): inherited env + GEMINI_PROJECT_DIR, CLAUDE_PROJECT_DIR, QWEN_PROJECT_DIR + the QWEN_CODE_* context vars; QWEN_CODE=1 not added there.
- MCP stdio child (tools/mcp-client.ts:3704-3718): whole process.env minus 5 internal secret vars, plus config env. QWEN_CODE=1 is not added, but the CLI writes QWEN_CODE_SESSION_ID, QWEN_CODE_PROJECT_DIR, QWEN_CODE_MODEL, QWEN_CODE_MODEL_IDENTITY into process.env (config/config.ts:3384,3827,7189-7190, 6453), so MCP servers normally inherit them.
- Inheritance: everything passes to nested programs except those 5 secrets; QWEN_CODE_AGENT_ID/PROMPT_ID/TOOL_CALL_ID are overwritten; others' agent vars not cleared.
### MCP clientInfo
[code] tools/mcp-client.ts:720-722, 514-523: name "qwen-cli-mcp-client-<serverName>", version "0.0.1" (hard-coded). Second path connectToMcpServer (:3008): name "qwen-code-mcp-client", "0.0.1".
### Shell output to model (`run_shell_command`)
- tools/shell.ts:137,157-163: threshold 30 000 JS chars; if the user set tools.truncateToolOutputThreshold, that value (settings default shown as 25 000, config/config-constants.ts:7; explicit = passed to config). Appended metadata is reserved from the budget.
- Past it (shell.ts:4420-4455; tools/truncation.ts:155-420): full output saved to <project temp>/<tool>_<hex>.output; model gets a header, path and a PREVIEW of at most min(4000, budget) chars, head 1/5 + tail 4/5, "... [CONTENT TRUNCATED] ...". So past 30 000 chars the model sees ~4 000, not 30 000.
- Not visible to the command (settings.json only). Line cap 1000 does not apply to shell.
### MCP result
- Per-tool nominal 500 000 chars (tools/mcp-tool.ts:1323-1395), BUT the scheduler's earlier gate (core/coreToolScheduler.ts:7640-7648, 9175-9260, GATE_HEADROOM=3000 :394) persists any result without outputBudgetApplied whose text > truncateToolOutputThreshold+3000 = 28 000 chars; MCP tools do not set that flag. Model then gets a stub: path, sizes, preview up to 2000 chars (truncation.ts:32, 867-900). => effective MCP limit 28 000 chars by default. [code; inferred from the two sites, not run]
### Further layers
- Per-turn batch budget 200 000 chars over all tool results (config-constants.ts:14; coreToolScheduler applyBatchOutputBudget).
- Near auto-compaction the budget shrinks further if the threshold is not explicitly set (core/llm-chat.ts:7200-7265, pressureToolOutputBudget).
- "!" command record: first 10 000 chars + "... (truncated)" (packages/cli/src/ui/hooks/shellCommandProcessor.ts:35-50).
- Sub-agent results/code mode have own paths (code_mode shell result capped 4000 on overflow, shell.ts:4450-4462); no other sub-agent difference checked.
- read_file: 1000 lines default (config-constants.ts:8).

## 4. OpenCode — anomalyco/opencode. TWO live lines:
npm `opencode-ai` latest = 1.19.6 (tag v1.19.6, f4e363c, 2026-11-17); npm `@opencode/cli` latest = 2.7.0 (tag v2.7.0, 0bca64a, 2026-12-29), which the README now installs.
### 4a. v1.19.6 (paths under packages/opencode/src)
- Env [code] index.ts:75-77: CLI start-up sets process.env AGENT="1", OPENCODE="1", OPENCODE_PID; so shell tool (tool/shell.ts:416-428: process.env + plugin "shell.env"), "!" shell (session/prompt.ts:550-570, extendEnv), and local MCP servers (mcp/index.ts:347-357: whole process.env + config environment) all get them, and nested programs inherit. No AI_AGENT, no session id. AGENT/OPENCODE present at v1.0.100, absent v1.0.0; OPENCODE_PID present by v1.3.0 (absent v1.2.0). Desktop app path not checked. Hooks = in-process plugins.
- MCP clientInfo: {name "opencode", version = app version} (mcp/index.ts:76).
- Shell (tool/shell.ts:225-255,476-600): 2000 lines OR 50*1024 BYTES, TAIL kept, full output saved to file (tool-output dir), "...output truncated...\n\nFull output saved to: …". Not re-truncated by the generic wrapper (tool/tool.ts:131-133). Setting `tool_output.max_lines` / `max_bytes` in opencode config (tool/truncate.ts); not exposed to the command as env.
- MCP result (session/tools.ts:~464 -> tool/truncate.ts): text parts joined, same 2000 lines / 50 KiB but HEAD kept, file + hint (Grep/Read, or delegate to explore agent via Task).
- "!" shell output: no truncation seen on the way into history (session/prompt.ts:520-575) [not exhaustively traced]; compaction cuts tool outputs to 2000 chars (session/compaction.ts:30).
- Read tool: 2000 lines, 2000 chars/line, 50 KiB (tool/read.ts:13-16).
### 4b. v2.7.0 (paths under packages/core/src)
- Shell tool env [code] tool/plugin/shell.ts:630-636: AGENT="1", OPENCODE="1", AI_AGENT="opencode" (only if not already set: `||=`, so an outer agent's value survives), OPENCODE_SESSION_ID (advertised in tool description :68). Base env = process.env or per-session env (shell.ts). Also from shell.ts:70-82: PAGER=cat, COLORTERM="", ..., OPENCODE_TERMINAL=1. PTY terminal for the user: OPENCODE_TERMINAL=1 (pty.ts:183-189).
- These are set only in the shell TOOL's hook; not found for the user's "!" shell (session/shell.ts:20-40 -> Shell.create, gets OPENCODE_TERMINAL only) nor for MCP servers (mcp/stdio.ts: config env, host process.env merged by extendEnv; CLI-wide AGENT/OPENCODE assignment not found in packages/cli).
- MCP clientInfo: name "opencode", version = app version ("unknown" fallback) (packages/server/src/routes.ts:231-236; core/src/mcp/client.ts:492).
- Shell limit (shell.ts:845-920; tool-output.ts:14-15,236-261): 2000 lines / 50*1024 bytes; head half + tail half (middle cut), "full output saved to <file>"; config `tool_output.max_bytes/max_lines`, ceiling 64 MiB. "!" shell uses the same result().
- MCP: tools default to Code Mode (core/src/tool/mcp.ts:92-99; codemode:false per server/tool to opt out): the model writes a script, the result goes to the script, what the script returns is bounded by tool-output.ts truncate (same 50 KiB/2000 lines, head+tail, file) (session/runner/step.ts:168). Direct MCP tools: same truncate. In Code Mode a shell call gets up to 1 MiB raw inside the script (tool/plugin/shell.ts:39,715-720).
- vs earlier note: 50 000 is 51 200 BYTES and also 2000 lines.
(since) v2 AGENT/AI_AGENT in the shell tool: absent in v2.0.0, present in v2.2.0 (v2.1.x not probed).

## 5. Kilo Code — Kilo-Org/kilocode, tag v7.11.3 (commit aa27ed1, 2026-12-23); CLI + VS Code extension share packages/opencode (OpenCode v1 fork); paths under packages/opencode/src
- Env [code] index.ts:105-107: AGENT="1", OPENCODE="1", KILO_PID; kilocode/cli/setup.ts:100: KILO="1" (all process-wide, so shell tool, "!" shell, MCP children, nested programs). Shell tool env: tool/shell.ts:615-622 -> kilocode/process/env.ts = whole process.env + plugin shell.env, minus backend credentials (KILO_SERVER_PASSWORD/USERNAME, KILO_CONFIG*, ...). "!" shell: session/prompt.ts:787-795 same + TERM=dumb. MCP stdio: mcp/index.ts:~340 env = same filtered process.env + config.
  VS Code extension additionally passes KILO_CLIENT="vscode", KILOCODE_FEATURE="vscode-extension", KILO_PLATFORM="vscode", KILO_APP_NAME="kilo-code", KILOCODE_VERSION, ... to the CLI server (packages/kilo-vscode/src/services/cli-backend/server-manager.ts:136-190), so they are inherited by commands. No AI_AGENT (grep). AGENT/KILO present at v7.2.0, not at v7.0.0.
- MCP clientInfo: name "kilo", version = CLI version (mcp/index.ts:113).
- Shell limit: as OpenCode v1: 2000 lines / 51 200 bytes, TAIL kept, full output saved to file (tool/shell.ts:253-280,~780-800; tool/truncate.ts:14-15,75-90; config tool_output.max_lines/max_bytes).
- MCP result: session/tools.ts (truncate.output calls ~:487,:614) -> same limits, HEAD kept, file.
- Read tool: 2000 lines, 2000 chars/line, 50 KiB (tool/read.ts:24-29).

## 6. Crush — charmbracelet/crush, tag v1.2.1 (commit 1cda8eb); paths under internal/
### Env
- [code] shell/shell.go:40-52: CRUSH=1, AGENT=crush, AI_AGENT=crush; doc comment: set so tools can detect "am I being invoked by an AI agent?". Added to the agent's bash tool (:118-121; agent/tools/bash.go:370-390), hooks (hooks/input.go:83; plus CRUSH_EVENT, CRUSH_SESSION_ID, CRUSH_CWD, CRUSH_PROJECT_DIR, CRUSH_TOOL_NAME..., CLAUDE_PROJECT_DIR), interactive terminals (shell/pty.go:1246). Absent in tag v0.51.0, present v0.53.0.
- They override whatever outer values existed (appended after os.Environ()).
- "!" commands (workspace/app_workspace.go:150-165, backend/agent.go:600 -> shell.Run): marker list not added there (shell/run.go:258-267,346-351); they see it only if inherited.
- MCP stdio child (agent/tools/mcp/transport.go:100): Crush's own environment (CRUSH_X aliases override X) + config env; markers not added.
- Other vars: herdr vars stripped; otherwise inherited. Custom tools get CRUSH_TOOL_*, CRUSH_SESSION_ID, CRUSH_VERSION.
### MCP clientInfo
[code] agent/tools/mcp/init.go:731-737: name "crush", version = Crush version, title "Crush".
### Shell (`bash`)
- agent/tools/bash.go:66,585-654: 30 000 terminal CELLS (display width, not bytes/chars) for stdout and for stderr SEPARATELY; head 15 000 + tail 15 000, middle replaced by "... [N lines truncated, full output: <file>] ..." (file in data dir shell-output/). Not configurable (no setting found).
- Then a generic cap on every tool result (agent/capped_tool.go:22-100; agent/agent.go:944): bytes = min(max(contextWindow_tokens*4/10, 6000), 262 144), head/tail halves, spilled to file. So it depends on model: 32k window => 12 800 bytes; below 75k window the cap is < 30 000.
- "!" command output: 2000 lines / 50 KiB, head+tail, file (shell/truncate.go:21-83).
### MCP result
- agent/tools/mcp/tools.go:60 + content.go:218-231 -> shell.TruncateForPersist: 2000 lines / 51 200 bytes, head+tail halves, "... lines omitted, full output: <file>"; then the same generic context-window cap above. Images go as media (if model supports).
### read tool (`view`)
200 lines default, 2000 chars per line, 200 KB file limit (agent/tools/view.go:91-93,216).

## 7. goose — moved to aaif-goose/goose, tag v1.64.0 (commit 360f14e)
### Env
- [code] crates/goose/src/agents/platform_extensions/developer/shell.rs:709-733: AGENT=goose, GOOSE_TERMINAL=1, AGENT_SESSION_ID=<id> (removed if no session). Docs documentation/docs/guides/environment-variables.md:568-589: AGENT = "Generic agent identifier for cross-tool compatibility". No AI_AGENT.
  History: GOOSE_TERMINAL in the old developer extension at v1.10.0 (commit ab0b078314, 2025-08, #3911); in the new shell.rs AGENT/GOOSE_TERMINAL absent in v1.50.0-v1.58.0, present v1.60.0+ (v1.59 not probed). AGENT_SESSION_ID present in v1.50.0 too.
- "!" commands go through the same shell tool (agents/state_machine_builder.rs:142; oi-kit-agent/src/bang_command.rs:62-81) -> same vars.
- Recipe retry/check commands: AGENT, GOOSE_TERMINAL set (agents/retry.rs:40-62). Hooks: only PLUGIN_ROOT added (hooks/mod.rs:1103-1120). `goose term init` scripts export AGENT_SESSION_ID into the user's own shell (goose-cli/src/commands/term.rs:42).
- MCP stdio child: goose's environment inherited + extension envs + PATH; AGENT not added (crates/oi-kit-agent/src/mcp/stdio.rs:38-48). Nested programs inherit; others' vars not cleared (AGENT is overwritten in the shell).
### MCP clientInfo
[code] crates/goose/src/agents/extension_manager/mod.rs:101-120, oi-kit-agent/src/mcp/client.rs:320-334: name = the ACP host's clientInfo.name if goose is driven over ACP (acp/server.rs:513), else "goose-cli" / "goose-desktop"; version = host's, else GOOSE_MCP_CLIENT_VERSION, else goose version. Desktop UI is an ACP client sending its package.json name "goose-app" (ui/desktop/src/acp/acpConnection.ts:159-162; ui/desktop/package.json:2), so the desktop app likely appears as "goose-app" [code, inferred]. So the name is NOT fixed.
### Shell output to model
- developer/shell.rs:167-175,1008-1060: limit 2000 lines or 50 000 BYTES (stdout+stderr interleaved). Past it the model gets only the LAST 50 lines, capped at 10 000 bytes, plus a note with the path of the saved full output (temp dir; 8 rotating slots; capture limit 10 MiB, env GOOSE_SHELL_CAPTURE_LIMIT_BYTES). Not configurable otherwise.
- Then the generic handler (below) — irrelevant at these sizes.
### MCP (and every) tool result
- agents/large_response_handler.rs:5-60 (called from agents/state_machine/ops_toolcalling.rs:127): per TEXT block, > 200 000 characters (Unicode scalars) => block replaced by a message with a temp-file path, NO preview. Setting GOOSE_MAX_TOOL_RESPONSE_SIZE (env var or goose config; a command sees it only if set as env var). No other cut found before the model.
- Sub-agents/code mode: not separately checked beyond the above.

## Cross-cutting
- Sub-agent / non-interactive differences were examined only where stated (Codex, Gemini, Qwen); for OpenCode, Kilo, Crush, goose: not found / not separately traced.
- All "[code]" facts are from reading source; nothing was run.
