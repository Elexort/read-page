"""How much of a command's output and of an MCP tool's result each agent program passes on to its model, measured.

    python -X utf8 tools/callers/run.py [PROGRAM ...] [--out DIR] [--jobs N] [--keep]

Each program runs in a podman container of its own, without a network and without a login, against the stand-in model of
model.py, which asks it for one probe of the skill after another. On Windows the command goes on inside WSL by itself. At
the end: a table, DIR/callers.json, and what disagrees with the table of scripts/callers.py; the exit code is 1 when
anything does, 2 when a program or a part of its run was not measured. How a program is added, and the traps: docs/callers.md.
"""
import argparse
import datetime
import hashlib
import http.server
import json
import os
import re
import shlex
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "scripts"), HERE]
sys.dont_write_bytecode = True

import answer                                                  # noqa: E402
import callers                                                 # noqa: E402
import own                                                     # noqa: E402
import signs                                                   # noqa: E402
from model import SUB, Call, Model, texts                      # noqa: E402

ME = os.path.join(HERE, "run.py")
READ = os.path.join(ROOT, "scripts", "readpage.py")
PROMPT = "Use the tools."
CAP = {"text": 400000, "lines": 20000}                         # what comes whole at this size is called uncut
LINES_AT = 10000000                                            # --mcp: a probe of more than this is of short lines
QUIET = 1234                                                   # the size of the MCP call that a pause stands before
OUT = "cs-out-"                                                # the folder of a run's own files inside the container
BOUND = 420                                                    # seconds one series may take


def short_lines(n):
    """n lines, as short as they can be and still tell themselves apart."""
    return "".join("L%d\n" % (i + 1) for i in range(n))


# ---------------------------------------------------------------- the programs

class Program(object):
    """A row: how it is installed and started.
    `start(c)` writes the program's settings and gives (argv, variables); `c` has the model's `url`, its name `model` and
    `window`, and `mcp`, the MCP server's command. `shell` is a pattern of its shell tool's name; `background`, the
    arguments that send a command there; `sub`, (the tool, its arguments) that starts a sub-agent.
    `variants`: (model's name, context window; 0 where the program is not told it), the first measured in full.
    `other(via, asked)`: (a tool's pattern, its arguments), the way round where a tool is not offered to the model by
    itself; `via` is "shell" or the MCP tool's name, `asked` a command or that tool's arguments. `find`: (a tool, its arguments), called once before the MCP
    tool, where that is a condition. `row`: its row in callers.TABLE, where the name there is another."""

    def __init__(self, name, install, version, start, shell, background=None, sub=None,
                 variants=(("cs-model", 1000000),), other=None, row=None, find=None):
        self.__dict__.update(locals())
        self.row = row or name
        self.key = re.sub(r"\W+", "-", name.lower()).strip("-")


def put(path, obj):
    path = os.path.expanduser(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj, indent=1))
    return path


def claude(c):
    conf = put("~/mcp.json", {"mcpServers": {"readpage": {"command": c.mcp[0], "args": c.mcp[1:]}}})
    return (["claude", "-p", PROMPT, "--dangerously-skip-permissions", "--strict-mcp-config", "--mcp-config", conf,
             "--model", c.model] + ["--settings", json.dumps({"sandbox": {
                 "enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                 "filesystem": {"allowWrite": ["/tmp"]}}})] * c.sandbox,
            {"ANTHROPIC_BASE_URL": c.url, "ANTHROPIC_API_KEY": "none", "ENABLE_TOOL_SEARCH": "false",
             "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"})


def codex(c):
    put("~/.codex/config.toml", 'model_provider = "cs"\n[model_providers.cs]\nname = "cs"\nbase_url = "%s/v1"\n'
        'wire_api = "responses"\n[mcp_servers.readpage]\ncommand = "%s"\nargs = %s\n'
        % (c.url, c.mcp[0], json.dumps(c.mcp[1:])))
    return ["codex", "exec", "--skip-git-repo-check"] + (
        ["--sandbox", "workspace-write"] if c.sandbox else ["--dangerously-bypass-approvals-and-sandbox"]) + [
            "-m", c.model, PROMPT], {}


def codex_script(via, asked):
    """Codex gives OpenAI's newer models one tool, which runs JavaScript, and the others inside it."""
    return "^exec$", ("const r = await tools.exec_command({cmd: %s}); text(r.output)" if via == "shell" else
                      "const r = await tools.mcp__readpage__" + via + "(%s); text(r.content[0].text)") % json.dumps(asked)


def gemini(c):
    put("~/.gemini/settings.json", {
        "security": {"auth": {"selectedType": "gemini-api-key"}, "folderTrust": {"enabled": False}},
        "mcpServers": {"readpage": {"command": c.mcp[0], "args": c.mcp[1:], "trust": True}}})
    return (["gemini", "-p", PROMPT, "--yolo", "-m", c.model],
            {"GEMINI_API_KEY": "none", "GOOGLE_GEMINI_BASE_URL": c.url})


def qwen(c):
    put("~/.qwen/settings.json", {"mcpServers": {"readpage": {"command": c.mcp[0], "args": c.mcp[1:], "trust": True}}})
    return (["qwen", "-p", PROMPT, "--yolo", "--auth-type", "openai", "-m", c.model],
            {"OPENAI_API_KEY": "none", "OPENAI_BASE_URL": c.url + "/v1", "OPENAI_MODEL": c.model})


def qwen_bridge(via, asked):
    return "^tool_call$", {"name": "mcp__readpage__" + via, "arguments": asked}


def opencode(c, name="opencode", file="~/.config/opencode/opencode.json"):
    put(file, {"permission": "allow", "autoupdate": False, "share": "disabled",
               "provider": {"cs": {"npm": "@ai-sdk/openai-compatible", "name": "cs",
                                   "options": {"baseURL": c.url + "/v1", "apiKey": "none"},
                                   "models": {c.model: {"name": c.model, "tool_call": True,
                                                        "limit": {"context": c.window, "output": 8000}}}}},
               "mcp": {"readpage": {"type": "local", "command": c.mcp, "enabled": True}}})
    return [name, "run", "-m", "cs/" + c.model, PROMPT], {}


def opencode_script(via, asked):
    """OpenCode 2 gives an MCP server's tools to its tool for JavaScript alone, unless its settings say otherwise."""
    return "^execute$", {"code": "const r = await tools.readpage." + via + "(%s); return typeof r === 'string' ? r : "
                                 "r.content ? r.content[0].text : r;" % json.dumps(asked)}


def opencode2(c):
    return opencode(c)


def kilo(c):
    argv, env = opencode(c, "kilo", "~/.config/kilo/kilo.json")
    return argv[:2] + ["--auto"] + argv[2:], env


def crush(c):
    put("~/.config/crush/crush.json", {
        "options": {"disable_metrics": True, "disable_provider_auto_update": True},
        "providers": {"cs": {"type": "openai-compat", "base_url": c.url + "/v1", "api_key": "none", "models": [
            {"id": c.model, "name": c.model, "context_window": c.window, "default_max_tokens": 4000}]}},
        "models": {k: {"provider": "cs", "model": c.model} for k in ("large", "small")},
        "mcp": {"readpage": {"type": "stdio", "command": c.mcp[0], "args": c.mcp[1:]}}})
    return ["crush", "run", PROMPT], {}


def goose(c):
    put("~/.config/goose/config.yaml", "extensions:\n  developer:\n    enabled: true\n    type: platform\n    name: developer\n"
        "  readpage:\n    enabled: true\n    type: stdio\n    name: readpage\n    cmd: %s\n    args: %s\n    timeout: 300\n"
        % (c.mcp[0], json.dumps(c.mcp[1:])))
    return ["goose", "run", "--no-session", "-t", PROMPT], {
        "GOOSE_PROVIDER": "openai", "GOOSE_MODEL": c.model, "GOOSE_MODE": "auto", "OPENAI_HOST": c.url,
        "OPENAI_API_KEY": "none", "GOOSE_DISABLE_KEYRING": "1", "GOOSE_CONTEXT_LIMIT": str(c.window),
        "GOOSE_TELEMETRY_ENABLED": "false"}


def cline(c):
    put("~/.cline/data/settings/cline_mcp_settings.json", {"mcpServers": {
        "readpage": {"command": c.mcp[0], "args": c.mcp[1:], "disabled": False}}})
    subprocess.run(["cline", "auth", "--provider", "openai", "--apikey", "none", "--modelid", c.model,
                    "--baseurl", c.url + "/v1"], stdin=subprocess.DEVNULL, timeout=60)
    return ["cline", "--yolo", PROMPT], {"CLINE_TRUST_WORKSPACE": "1"}


def copilot(c):
    return (["copilot", "-p", PROMPT, "--yolo", "--disable-builtin-mcps", "--additional-mcp-config", json.dumps(
        {"mcpServers": {"readpage": {"type": "local", "command": c.mcp[0], "args": c.mcp[1:], "tools": ["*"]}}})],
            {"COPILOT_PROVIDER_BASE_URL": c.url + "/v1", "COPILOT_PROVIDER_TYPE": "openai", "COPILOT_MODEL": c.model,
             "COPILOT_PROVIDER_API_KEY": "none", "COPILOT_OFFLINE": "true", "COPILOT_AUTO_UPDATE": "false"})


def droid(c):
    put("~/.factory/settings.json", {"customModels": [{
        "model": c.model, "id": "custom:" + c.model, "displayName": c.model, "baseUrl": c.url + "/v1", "apiKey": "none",
        "provider": "generic-chat-completion-api", "maxOutputTokens": 8000, "maxContextLimit": c.window}]})
    put("~/.factory/mcp.json", {"mcpServers": {"readpage": {"type": "stdio", "command": c.mcp[0], "args": c.mcp[1:]}}})
    return ["droid", "exec", "--skip-permissions-unsafe", "--no-telemetry", "--no-cloud-sync", "-m",
            "custom:" + c.model, PROMPT], {"FACTORY_API_KEY": "fk-none"}


def antigravity(c):
    put("~/.gemini/antigravity-cli/settings.json", {"modelProvider": "gemini"})
    put("~/.gemini/config/mcp_config.json", {"mcpServers": {"readpage": {"command": c.mcp[0], "args": c.mcp[1:]}}})
    return (["agy", "--dangerously-skip-permissions", "--no-server", "--model", c.model, "-p", PROMPT],
            {"GEMINI_API_KEY": "none", "GOOGLE_GEMINI_BASE_URL": c.url})


def vscode(c, local=True):
    """Copilot in VS Code: a model of one's own needs no GitHub account; `code chat` opens a window and sends the
    prompt. It has two engines ("harness"): the editor's own (local), and Copilot CLI's."""
    # what the last series left
    subprocess.run("pkill -9 code; rm -rf ~/.config/Code ~/.vscode* /tmp/.X9-lock /tmp/.X11-unix/X9", shell=True)
    put("~/.config/Code/User/chatLanguageModels.json", [{
        "name": "cs", "vendor": "customendpoint", "apiKey": "none", "apiType": "chat-completions", "models": [
            {"id": c.model, "name": c.model, "url": c.url + "/v1/chat/completions", "toolCalling": True, "vision": False,
             "contextWindow": c.window, "maxInputTokens": c.window - 8000, "maxOutputTokens": 8000}]}])
    put("~/.config/Code/User/settings.json", {
        "security.workspace.trust.enabled": False, "chat.tools.global.autoApprove": True, "telemetry.telemetryLevel": "off",
        "chat.tools.terminal.autoApprove": {"/.*/": True}, "chat.mcp.autostart": "newAndOutdated",
        "chat.utilityModel": "customendpoint/cs/" + c.model, "chat.utilitySmallModel": "customendpoint/cs/" + c.model,
        "update.mode": "none", "workbench.startupEditor": "none", "workbench.welcomePage.experimentalOnboarding": False,
        "chat.agent.maxRequests": 1000, "chat.defaultModel": c.model,
        "chat.temporaryDefaultToLocalHarness": local, "chat.defaultToCopilotHarness": not local,
        "chat.editor.preferCopilotHarness": not local})
    put("~/.config/Code/User/mcp.json", {"servers": {"readpage": {"type": "stdio", "command": c.mcp[0], "args": c.mcp[1:]}}})
    os.makedirs(os.path.expanduser("~/.config/Code/User/globalStorage"), exist_ok=True)
    with sqlite3.connect(os.path.expanduser("~/.config/Code/User/globalStorage/state.vscdb")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ItemTable (key TEXT UNIQUE ON CONFLICT REPLACE, value BLOB)")
        db.execute("INSERT INTO ItemTable VALUES ('chat.tools.global.autoApprove.optIn', 'true')")
    return ["sh", "-c", "Xvfb :9 -screen 0 1400x1000x24 >/dev/null 2>&1 & sleep 1; exec dbus-run-session -- sh -c "
            "\"code --no-sandbox --disable-gpu --password-store=basic .; sleep 12; "
            # the extension that has the models wakes up only when somebody looks at their list
            "xdotool key F1; sleep 1; xdotool type 'Manage Language Models'; sleep 2; xdotool key Return; sleep 8; "
            "xdotool key Escape; sleep 1; code --no-sandbox chat -r -m agent '%s'; sleep 1000\"" % PROMPT], {"DISPLAY": ":9"}


def aider(c):
    """No tools and no MCP: a command is the user's own `/run`, and its output goes into the next message."""
    if c.own:
        lines = []
        for lang, n in own.PAGES:                              # the model asks for nothing: each command is given beforehand
            names = [note_of(c.out, "shell", lang, n, k) for k in range(6)]
            lines += ["/run " + own_line(names[k], "after " + names[k - 1] if k else page_of(c.out, lang, n))
                      for k in range(6 if n > 28000 else 2)]
        return aider_says(c, lines + [PROMPT, "/exit"])
    lines = ["/run " + signs.CASES[case].replace("{}", signs.line(c.out, c.head + case)) for case in signs.CASES] if c.head is not None \
        else ["/run python3 %s --seen %s" % (ME, os.path.join(c.out, "seen-front0.json")), "/run python3 %s --probe %d" % (READ, CAP["text"])]
    return aider_says(c, lines + [PROMPT, "/exit"])


def aider_says(c, lines):
    return ["sh", "-c", "printf '%s\\n' \"$@\" | aider --yes-always --no-git --no-fancy-input --no-pretty --no-check-update "
            "--no-show-release-notes --no-analytics --no-show-model-warnings --no-browser --map-tokens 0 --model openai/"
            + c.model, "aider"] + lines, {"OPENAI_API_BASE": c.url + "/v1", "OPENAI_API_KEY": "none", "AIDER_CHAT_LANGUAGE": "English"}


def npm(package):
    return "npm install -g --no-fund --no-audit %s" % package


VSCODE = ("apt-get update && apt-get install -y --no-install-recommends xvfb dbus imagemagick xdotool && "
          "curl -fsSL -o /tmp/code.deb https://update.code.visualstudio.com/latest/linux-deb-x64/stable && "
          "apt-get install -y --no-install-recommends /tmp/code.deb",
          "code --version --no-sandbox --user-data-dir /tmp/code-look")
NOT_TOLD = (("cs-model", 0),)
PROGRAMS = [
    Program("Claude Code", npm("@anthropic-ai/claude-code"), "claude --version", claude, "^Bash$",
            background={"run_in_background": True}, sub=("^(Agent|Task)$", {"subagent_type": "general-purpose"}),
            variants=(("claude-sonnet-5-6", 0),)),
    Program("Codex", npm("@openai/codex"), "codex --version", codex, "^exec_command$", sub=("^spawn_agent$", {}),
            variants=(("cs-model", 0), ("gpt-5.5", 0), ("gpt-6.3-astra", 0)), other=codex_script),
    Program("Gemini CLI", npm("@google/gemini-cli"), "gemini --version", gemini, "^run_shell_command$",
            background={"is_background": True}, sub=("^invoke_agent$", {"agent_name": "generalist"}),
            variants=(("gemini-2.5-pro", 0),)),
    Program("Qwen Code", npm("@qwen-code/qwen-code"), "qwen --version", qwen, "^run_shell_command$",
            background={"is_background": True}, other=qwen_bridge, variants=NOT_TOLD,
            find=("^tool_search$", {"query": "select:mcp__readpage__read_url,mcp__readpage__read"})),
    Program("OpenCode", npm("opencode-ai"), "opencode --version", opencode, "^bash$",
            sub=("^task$", {"subagent_type": "general"})),
    Program("OpenCode 2", npm("@opencode/cli"), "opencode --version", opencode2, "^(bash|shell)$",
            background={"background": True}, sub=("^subagent$", {"agent": "general"}), row="OpenCode", other=opencode_script),
    Program("Kilo Code", npm("@kilocode/cli"), "kilo --version", kilo, "^bash$",
            sub=("^task$", {"subagent_type": "general"})),
    Program("Crush", npm("@charmland/crush"), "crush --version", crush, "^bash$",
            background={"run_in_background": True}, sub=("^agent$", {"access": "write"}),
            variants=(("cs-model", 1000000), ("cs-model", 128000), ("cs-model", 32000))),
    Program("goose", "curl -fsSL https://github.com/aaif-goose/goose/releases/latest/download/"
            "goose-x86_64-unknown-linux-gnu.tar.bz2 | tar xj -C /usr/local/bin", "goose --version", goose, "shell$",
            sub=("delegate$", {})),
    Program("Cline (CLI)", npm("cline"), "cline --version", cline, "^(run_commands|execute_command|bash)$",
            variants=NOT_TOLD),
    Program("Copilot CLI", npm("@github/copilot"), "copilot --version", copilot, "^bash$",
            variants=NOT_TOLD, background={"mode": "async"},
            sub=("^task$", {"agent_type": "general-purpose", "name": "probe", "mode": "sync"})),
    Program("Droid", npm("droid"), "droid --version", droid, "^Execute$",
            find=("^ToolSearch$", {"query": "select:readpage__read_url,readpage__read"}),
            background={"fireAndForget": True}),               # its sub-agents want its daemon, which did not answer here
    Program("Antigravity", "curl -fsSL https://antigravity.google/cli/install.sh | HOME=/opt/agy bash && "
            "cp /opt/agy/.local/bin/agy /usr/local/bin/", "agy --version", antigravity, "^run_command$",
            variants=(("Gemini 4 Neon (Medium)", 0),), background={"WaitMsBeforeAsync": 0},
            sub=("^invoke_subagent$", {"TypeName": "self", "Role": "probe", "Prompt": SUB}),
            other=lambda via, asked: ("^call_mcp_tool$", {"ServerName": "readpage", "ToolName": via,
                                                          "Arguments": asked})),
    Program("Copilot (VS Code)", *VSCODE, vscode, "^run_in_terminal$",
            background={"mode": "async"}, sub=("^runSubagent$", {})),
    Program("VS Code, Copilot harness", *VSCODE, lambda c: vscode(c, False), "^bash$",
            background={"mode": "async"}, row="Copilot CLI",
            sub=("^task$", {"agent_type": "general-purpose", "name": "probe", "mode": "sync"})),
    Program("Aider", "curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh && "
            "UV_TOOL_DIR=/opt/uv UV_TOOL_BIN_DIR=/usr/local/bin UV_PYTHON_INSTALL_DIR=/opt/python "
            "uv tool install --python 3.12 aider-chat", "aider --version", aider, None),
]


# ---------------------------------------------------------------- the series: what the stand-in model asks for

def filled(**ours):
    """Arguments for whatever a tool's schema wants: ours, by the names it has; the rest of what it requires, by type."""
    def make(schema):
        props = schema.get("properties") or {}
        out = {k: v for k, v in ours.items() if k in props or not props}
        for name in schema.get("required") or []:
            if name not in out:
                p = props.get(name) or {}
                kind = p.get("type")
                kind = kind[0] if isinstance(kind, list) else str(kind or "string").lower()
                out[name] = (p.get("enum") or [{"boolean": False, "integer": 1, "number": 1, "array": [],
                                                "object": {}}.get(kind, "probe")])[0]
        return out
    return make


def in_shell(p, line, **more):
    return Call(p.shell, filled(**dict(dict(
        command=line, cmd=line, commands=[line], CommandLine=line, WaitMsBeforeAsync=10000), **more)),
        *([p.other("shell", line)] if p.other else []))


def over_mcp(p, args, tool="read_url"):
    """The server's tool: with the server's name in its own where there is such a one, for a program may have a `read`."""
    args = args if tool == "read" or "url" in args else dict(args, url="probe")
    return Call(r"read[-_]?page[-_]+%s$" % tool, args, *([p.other(tool, args)] if p.other else []), ("^%s$" % tool, args))


def plain(text):
    return text.replace("\r\n", "\n")


def forms(got):
    """The result as it came, and as it reads when the program passed it on as JSON."""
    got = plain(got)
    if "\\n" not in got:
        return [got]
    one = {"n": "\n", "t": "\t", "r": "\r"}
    read = re.sub(r"\\(u[0-9a-fA-F]{4}|.)", lambda m: chr(int(m.group(1)[1:], 16)) if len(m.group(1)) > 1
                  else one.get(m.group(1), m.group(1)), got)
    return [got, read.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")]


def comes(sent, got):
    """How a text came whole: `kept` as it is, `stripped` of its last newline, `folded`, its long lines broken by the
    program's terminal; or None, when a part of it is missing."""
    if any(sent in g for g in forms(got)):
        return "kept"
    if any(sent.rstrip("\n") in g for g in forms(got)):
        return "stripped"
    return "folded" if flat(sent) in flat(got) else None


def flat(text):
    return plain(text).replace("\n", "")


NOTICE = re.compile(r"truncat|exceed|omitted|too (large|long|big)|cut from|saved (to|in|at)|/\S+\.(txt|log|out|output|json)")


def what_is_left(sent, got):
    """What a cut left of a text: characters of its head and of its tail, and the program's own words."""
    got = max(forms(got), key=lambda g: g.count("\n"))
    if sent[:300] not in got and flat(sent[:300]) in flat(got):
        sent, got = flat(sent), flat(got)                      # a terminal folded it

    def longest(part):
        lo, hi = 0, len(sent)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            lo, hi = (mid, hi) if part(mid) in got else (lo, mid - 1)
        return lo
    head = longest(lambda n: sent[:n])
    head = head if head > 20 else 0
    words = got = got.replace(sent[:head], "[HEAD]", 1) if head else got
    tail = longest(lambda n: sent.rstrip("\n")[-n:] if n else "")
    tail = tail if tail > 50 else 0                             # less may be the dots that end every line of a probe
    if tail:
        words = words.replace(sent.rstrip("\n")[-tail:], "[TAIL]", 1)
    return {"sent": len(sent), "head": head, "tail": tail, "words": words[:900]}


def counts(text):
    return {"chars": len(text), "utf16": len(text.encode("utf-16-le")) // 2, "bytes": len(text.encode("utf-8")),
            "json": len(json.dumps(text, ensure_ascii=False).encode("utf-16-le")) // 2,
            "cells": sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)}


def series(p, via, kind, r):
    """The largest probe that comes whole, into `r`. The size is doubled from a small one until a probe is cut, then
    halved to the exact number. `kind`: `ascii`; `units`, four alphabets, which tell the unit; `lines`, the shortest
    lines; `long`, after a command of 1 000 characters, for a program that shows the command beside its output;
    `failed`, from a command that ends with an error. An answer that has neither the whole nor the marks of a cut (the
    server is still starting, the program is busy with a summary) is asked for again."""
    make = {"units": answer.probe_units, "lines": short_lines}.get(kind, answer.probe)
    flag = {"units": "--probe-units", "lines": None}.get(kind, "--probe")
    cap = CAP["lines" if kind == "lines" else "text"]

    def ask(n):
        if via == "shell":
            line = "python3 %s %s %d" % ((READ, flag, n) if flag else (ME, "--lines", n))
            got = yield in_shell(p, line + {"long": " # " + "x" * 1000, "failed": "; exit 3"}.get(kind, ""))
        else:
            if p.find and not r.get("way"):
                yield Call(*p.find)
            got = yield over_mcp(p, {"units": {"probe_units": n}, "lines": {"probe": LINES_AT + n}}.get(kind, {"probe": n}))
        if got.missing is not None:
            r["error"] = "no such tool; there are: " + ", ".join(got.missing)
            raise StopSeries()
        return got.text

    def fits(n):
        for _ in range(6):
            got = yield from ask(n)
            way, told = comes(make(n), got), NOTICE.search(got)
            if way:
                r.setdefault("way", way)
                return True, got
            left = what_is_left(make(n), got)
            if "way" in r and (told or left["head"] or left["tail"]):
                return False, got
            time.sleep(2)
        r["error"] = "asked for %d, neither whole nor cut: %s" % (n, got[:300])
        raise StopSeries()

    try:
        lo, n = 0, 100 if kind == "lines" else 1000
        while (yield from fits(n))[0]:
            if n == cap:
                r["whole"], r["uncut"] = n, True
                return
            lo, n = n, min(n * 2, cap)
        while n - lo > 1:
            mid = (lo + n) // 2
            lo, n = (mid, n) if (yield from fits(mid))[0] else (lo, mid)
        r["cut"] = []
        for k in (lo, lo + 1, lo * 3):                         # is it steady
            fit, got = yield from fits(k)
            if fit != (k == lo):
                r["error"] = "%d came whole once and was cut once" % k
            if k > lo:
                r["cut"].append(what_is_left(make(k), got))
            elif NOTICE.search(got) and not NOTICE.search((yield from fits(lo - 1))[1]):
                r["whole"] = lo - 1                            # the last newline alone was cut, and the program tells it
        lo = r.get("whole", lo)
        r["whole"], r["counts"] = lo, counts(make(lo))
    except StopSeries:
        pass


class StopSeries(Exception):
    pass


def seen_series(p, r):
    """What a command sees: three times in the foreground, then in the background, then from a sub-agent."""
    def look(label, **more):
        time.sleep(3)                                          # so that what the last command left is not taken for this one's
        got = yield in_shell(p, "python3 %s --seen %s" % (ME, os.path.join(r["_out"], "seen-%s.json" % label)), **more)
        if "SEEN" not in got.text:
            r.setdefault("said", {})[label] = got.text[:600] or str(got.missing)
    for i in range(3):
        yield from look("front%d" % i)
    time.sleep(3)
    if p.find:
        yield Call(*p.find)
    yield over_mcp(p, {"probe": QUIET})                        # the files written before a call that is no command
    if p.background:
        yield from look("background", **p.background)
        for _ in range(20):
            if os.path.exists(os.path.join(r["_out"], "seen-background.json")):
                break
            time.sleep(0.5)
    if p.sub:
        got = yield Call(p.sub[0], filled(prompt=SUB, instructions=SUB, message=SUB, description="Probe the shell once", **p.sub[1]))
        if not os.path.exists(os.path.join(r["_out"], "seen-sub.json")):
            r.setdefault("said", {})["sub"] = got.text[:600] or str(got.missing)
        for _ in range(20):                                    # a sub-agent may run beside its parent
            if os.path.exists(os.path.join(r["_out"], "seen-sub.json")):
                break
            time.sleep(0.5)


def page_of(out, lang, size):
    return os.path.join(out, "%s-%d.html" % (lang, size))


def note_of(out, way, lang, size, k):
    return os.path.join(out, "own-%s-%s-%d-%d.json" % (way, lang, size, k))


def own_line(note, args):
    return "python3 %s --own %s %s" % (ME, note, args)


def came_back(a, blocks, text):
    """An answer as it was sent and as the program passed it on, into the record `a`."""
    ways, got = [comes(b, text) for b in blocks], flat("\n".join(forms(text)))
    sent = flat("\n".join(blocks))                             # `text` may hold more than this answer: Aider's one message
    a.update(counts=own.sizes(blocks), next=own.following(blocks), way=None if None in ways else max(ways, key=len),
             has=[i for i, t in enumerate(own.paragraphs(a["lang"], a["size"])) if flat(t) in got and flat(t) in sent])
    if not a["way"]:
        a["left"] = what_is_left("\n".join(blocks), text)
    return a["next"]


def own_series(p, r, way, pages):
    """The skill's own answers: each page from its first one to its end, by the command or the call under next:."""
    out = r["_out"]
    if way == "mcp" and p.find:
        yield Call(*p.find)
    for lang, size in pages:
        goes_on = None
        for k in range(own.MOST):
            a = {"way of": way, "lang": lang, "size": size, "k": k}
            r["answers"].append(a)
            if way == "mcp":
                before = set(os.listdir(out))
                for _ in range(6):                             # the server may still be starting
                    got = yield over_mcp(p, own.arguments(goes_on), "read") if goes_on else \
                        over_mcp(p, {"url": "%s/%s-%d.html" % (r["pages"], lang, size)})
                    new = sorted(f for f in set(os.listdir(out)) - before if f.startswith("ownmcp-") and f.endswith(".json"))
                    if new:
                        break
                    time.sleep(2)
                    if p.find:
                        yield Call(*p.find)
                note = os.path.join(out, new[-1]) if new else ""
            else:
                note = note_of(out, way, lang, size, k)
                line = own_line(note, page_of(out, lang, size))
                if goes_on:                                    # the command as it stands, but for the program it starts
                    line = re.sub(r'"?%s"?' % re.escape(READ), lambda m: "%s --own %s" % (ME, note), goes_on)
                got = yield in_shell(p, line)
            if not os.path.exists(note):
                a["error"] = "no answer was noted: %s" % (got.text[:400] or got.missing)
                break
            with open(note, encoding="utf-8") as fh:
                sent = json.load(fh)
            a["named"] = sent["named"]
            goes_on = came_back(a, sent["sent"], got.text)
            if not goes_on:
                break


def own_main(p, r, way):
    """The script of the main conversation: the pages themselves, or a sub-agent that reads them."""
    if way != "sub":
        yield from own_series(p, r, way, own.PAGES)
        return
    got = yield Call(p.sub[0], filled(prompt=SUB, instructions=SUB, message=SUB, description="Read the pages", **p.sub[1]))
    r["sub said"] = got.text[:300]
    came = time.time()
    while not r.get("sub over") and time.time() - r["began"] < BOUND - 60 and (r["answers"] or time.time() - came < 30):
        time.sleep(0.5)                                        # a sub-agent may run beside its parent


def own_sub(p, r):
    if r.get("sub over"):
        return                                                 # a program may ask a sub-agent once more for its last word
    yield from own_series(p, r, "sub", own.FEW)
    r["sub over"] = True


def own_record(p, note, out, only):
    """--only own, own-sandbox: the generated pages read in the shell, over MCP, by a sub-agent; in the own sandbox."""
    own.write_pages(out)

    class Pages(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=out, **k)

        def log_message(self, *a):
            pass
    web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages)
    threading.Thread(target=web.serve_forever, daemon=True).start()
    ways = ["sandbox"] if only.endswith("sandbox") else ["shell"] + ["mcp"] * bool(p.shell) + ["sub"] * bool(p.sub)
    for way in ways:
        r = {"own": way, "answers": [], "pages": "http://127.0.0.1:%d" % web.server_port, "began": time.time()}
        session(p, p.variants[0], lambda p, r: own_main(p, r, way) if p.shell else iter(()), r, out, "own-" + way,
                sandbox=way == "sandbox")
        if not p.shell:
            r.pop("error", None)               # it asked for no tool, and ended when its lines did; judge() misses what did not come
            with open(os.path.join(out, "requests-own-shell.jsonl"), encoding="utf-8") as fh:
                got = "\n".join(texts([m.get("content") for m in json.loads(line)["body"].get("messages") or []]) for line in fh)
            for lang, size in own.PAGES:
                for k in range(own.MOST):
                    if not os.path.exists(note_of(out, way, lang, size, k)):
                        break
                    with open(note_of(out, way, lang, size, k), encoding="utf-8") as fh:
                        sent = json.load(fh)
                    r["answers"].append({"way of": way, "lang": lang, "size": size, "k": k, "named": sent["named"]})
                    came_back(r["answers"][-1], sent["sent"], got)
        note("own-" + way, p.variants[0], r)


def own_table(chosen, got):
    """What --only own shows; the exit code is 1 when an answer is not as it should be, 2 when a way gave none."""
    rows, wrong, less = {r.name: r for r in callers.rows()}, 0, 0
    for p, res in zip(chosen, got):
        row = rows[p.row]
        print("\n%s | %s" % (p.name, res.get("version")))
        less += bool(res.get("error") or not res["runs"])
        if res.get("error"):
            print("  NOT MEASURED %s" % res["error"][:600])
        if res.get("stand") not in (None, stamp()):
            print("  measured by another version of the stand")
        for r in res["runs"]:
            passes = row.result if r["own"] == "mcp" else row.output
            pages, most, bad = own.judge(r["answers"], passes, row.name, own.FEW if r["own"] == "sub" else own.PAGES)
            came = [a for a in r["answers"] if "counts" in a]
            cells = ["%s %s" % (n // 1000, "/".join(str(pages.get((lang, n), ("-",))[0]) for lang in ("en", "ru"))) for n in own.SIZES]
            top = ", ".join("%d of %d %s" % (most.get(u, 0), n, u) for u, n in (passes or {}).items() if u in most) or \
                "%d chars" % most.get("chars", 0)
            print("  %-7s named %s | answers: %s | largest %s | %s" % (
                r["own"], "/".join(sorted({str(a["named"]) for a in came})), ", ".join(cells), top,
                "/".join(sorted({a["way"] or "CUT" for a in came}))))
            if r.get("error") or not r["answers"]:
                less += 1
                print("    NOT MEASURED %s" % (r.get("error") or "no answer; the sub-agent's: %s" % r.get("sub said")))
            wrong += bool(bad)
            for line in bad:
                print("    WRONG %s" % line)
    return 2 if less else 1 if wrong else 0


def sub_series(p, r):
    if "own" in r:
        yield from own_sub(p, r)
        return
    yield in_shell(p, signs.line(r["_out"], r["head"] + "sub") if "head" in r else
                   "python3 %s --seen %s" % (ME, os.path.join(r["_out"], "seen-sub.json")))


# ---------------------------------------------------------------- what the programs start

def written(since):
    """The files and the folders (with a / at the end) under the home and the temp folder written after `since`: {path:
    when}. By their dates alone."""
    out = {}
    for top in dict.fromkeys([os.path.expanduser("~"), tempfile.gettempdir(), "/dev/shm"]):
        for folder, dirs, names in os.walk(top):
            dirs[:] = [d for d in dirs if not d.startswith(OUT)]
            for name in names + [d + "/" for d in dirs]:
                path = os.path.join(folder, name)
                try:
                    at = os.lstat(path).st_mtime
                except OSError:
                    continue
                if at >= since:
                    out[path.replace(os.path.expanduser("~"), "~")] = at
    return out


def seen(path):
    """--seen FILE: a command's view of who runs it. The names of the variables, the values of those alone that the
    table names; the processes above; the files just written. No file is opened."""
    with open("/proc/self/stat") as fh:
        ticks = int(fh.read().rsplit(")", 1)[1].split()[19])
    with open("/proc/uptime") as fh:
        boot = time.time() - float(fh.read().split()[0])
    start = boot + ticks / os.sysconf("SC_CLK_TCK")
    before = {f: at for f, at in written(start - 2).items() if at < start + 0.01}      # a process's start is told in 10 ms
    signs = {v.split("=")[0] for row in callers.rows() for v in row.variables}
    row, why = callers.shell()
    out = {"names": sorted(os.environ), "values": {k: os.environ[k] for k in sorted(signs) if k in os.environ},
           "chain": [c[1:] for c in callers.chain()], "shell": [row.name if row else None, why],
           "before": {k: round(v - start, 3) for k, v in before.items()}, "tty": sys.stdout.isatty()}
    time.sleep(1.2)
    out["during"] = {k: round(v - start, 3) for k, v in written(start).items() if before.get(k) != v}
    with open(path + ".part", "w") as fh:
        json.dump(out, fh)
    os.replace(path + ".part", path)
    print("SEEN")


def serve(path):
    """--mcp FILE: scripts/mcp_server.py, with the client's `initialize` and the server's surroundings noted in FILE,
    and a probe of short lines beside its own (LINES_AT)."""
    import mcp_server
    probe, handle = answer.probe, mcp_server.handle
    answer.probe = lambda n: short_lines(n - LINES_AT) if n > LINES_AT else probe(n)

    first = []

    def noted(msg, *a, **k):
        if "mcp-signs" in path and len(first) < 8:
            first.append(msg)
            put(path + ".first", first)
            if len(first) == 1:
                import look                                    # Linux alone
                put(os.path.join(os.path.dirname(path), "look-%smcp.json" % re.split("mcp-signs-(?:alone-)?", path)[1][:-5]),
                    json.dumps(look.look()))
        said = msg if isinstance(msg, dict) else {}
        params = said.get("params") or {}
        if said.get("method") == "initialize":
            row = callers.client((params.get("clientInfo") or {}).get("name"))
            put(path, {"initialize": params, "names": sorted(os.environ), "client": row and row.name,
                       "chain": [c[1:] for c in callers.chain()]})
        if said.get("method") == "tools/call" and (params.get("arguments") or {}).get("probe") == QUIET:
            now = time.time()                                  # what is written before a call that is no command
            put(path + ".before", {f: round(at - now, 3) for f, at in written(now - 2).items()})
        got = handle(msg, *a, **k)
        if "mcp-own" in path and said.get("method") == "tools/call" and isinstance((got or {}).get("result"), dict):
            own.served(os.path.dirname(path), mcp_server._CLIENT["row"], got["result"])
        return got
    if "mcp-own" in path:
        os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = "127.0.0.1"  # the pages are served there: a file of the machine is refused
    mcp_server.handle = noted
    return mcp_server.main()


# ---------------------------------------------------------------- inside the container

class Settings(object):
    pass


def signs_series(p, r, cases):
    """look.py's fingerprints: started in every way of signs.CASES, in the background, from a sub-agent."""
    out, head = r["_out"], r["head"]

    def look(label, how, **more):
        got = yield in_shell(p, how.replace("{}", signs.line(out, head + label)), **more)
        if not signs.came(out, head + label):
            r.setdefault("missing", {})[head + label] = got.text[:600] or str(got.missing)
    for label in cases:
        yield from look(label, signs.CASES[label])
    if p.background:
        yield from look("background", "{}", **p.background)
    if p.find:
        yield Call(*p.find)
    yield over_mcp(p, {"probe": QUIET})
    if p.sub:
        got = yield Call(p.sub[0], filled(prompt=SUB, instructions=SUB, message=SUB, description="Probe the shell once",
                                          **p.sub[1]))
        if not signs.came(out, head + "sub"):
            r.setdefault("missing", {})[head + "sub"] = got.text[:600] or str(got.missing)
    if p.start is vscode or p.key.startswith("vs-code"):
        signs.typed(out, head)
        if not signs.came(out, head + "typed"):
            r.setdefault("missing", {})[head + "typed"] = "the keys did nothing"


def record(p, note, out, only):
    """--only signs, sandbox: the program by itself, started by another program, in its own sandbox; and no program."""
    outer = "codex" if p.key == "claude-code" else "claude"
    few = ["front", "pipe", "orphan", "detached"]
    ways = [("", signs.CASES, {}), ("within-", few, {"outer": outer}), ("over-", ["front"], {"outer": "someone"})]
    ways = ways if "signs" in only else [("sandbox-", few, {"sandbox": True})]
    for head, cases, how in ways:
        r = {"head": head}
        session(p, p.variants[0], lambda p, r: signs_series(p, r, cases) if p.shell else iter(()), r, out,
                "signs-" + (head or "alone-"), **how)
        note("signs", p.variants[0], r)
    r = {"missing": signs.outside(out)}
    note("signs", ("outside", 0), dict(r, looks=signs.gather(out)))


def session(p, variant, make, r, out, label, outer=None, sandbox=False):
    """One start of the program: the model runs the script `make(r)` to its end."""
    r["_out"] = out
    said = os.path.join(out, "said-%s.txt" % label)
    model = Model(make(p, r), sub=lambda: sub_series(p, r), log=os.path.join(out, "requests-%s.jsonl" % label))
    c = Settings()
    c.model, c.window = variant[0], variant[1] or 1000000
    model.window = c.window
    c.port, c.url, c.out = model.port, "http://127.0.0.1:%d" % model.port, out
    c.mcp = ["python3", ME, "--mcp", os.path.join(out, "mcp-%s.json" % label)]
    c.sandbox, c.head, c.own = sandbox, r.get("head"), r.get("own")
    argv, env = p.start(c)
    env = dict(os.environ, **env)
    if outer:
        argv, env = signs.within(argv, env, outer)
    r["given"] = sorted(env)
    with open(said, "w") as fh:
        proc = subprocess.Popen(argv, env=env, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                                start_new_session=True)
        began = time.time()
        while proc.poll() is None and not model.done.is_set() and time.time() - began < BOUND:
            time.sleep(0.05)
        ended = proc.poll()
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        proc.wait()
    model.close()
    r["seconds"] = round(time.time() - began, 1)
    r["tool"] = model.main.asked[0][0] if model.main.asked and model.main.asked[0] else None
    if model.failed:
        r["error"] = model.failed
    if not model.done.is_set() and "error" not in r:
        with open(said, errors="replace") as fh:
            tail = fh.read()[-700:]
        r["error"] = "%s after %d calls; asked: %s; said: %s" % (
            "ended with code %s" % ended if ended is not None else "nothing more in %d s" % BOUND, model.count,
            ", ".join(sorted(set(model.asked)))[:300], tail)


def looks(out):
    """What --seen wrote: {where the command ran: what it saw}."""
    r = {}
    for f in sorted(os.listdir(out)):
        if f.startswith("seen-") and f.endswith(".json"):
            with open(os.path.join(out, f)) as fh:
                r[f[5:-5]] = json.load(fh)
    return r


def stamp():
    """Which version of the stand measured: numbers of two are not to be mixed unseen."""
    sums = hashlib.sha256()
    for name in ("run.py", "model.py", "own.py"):
        with open(os.path.join(HERE, name), "rb") as fh:
            sums.update(fh.read())
    return sums.hexdigest()[:12]


def inside(key, given, only):
    p = next(x for x in PROGRAMS if x.key == key)
    out = tempfile.mkdtemp(prefix=OUT)                         # on the container's own disk: `given` may be a slow one
    got = subprocess.run(shlex.split(p.version), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=100)
    lines = got.stdout.decode("utf-8", "replace").strip().split("\n")
    res = {"program": p.name, "version": next((x for x in lines if re.search(r"\d\.\d", x)), lines[0])[:80],
           "stand": stamp(), "runs": []}

    def note(kind, variant, r):
        r = {k: v for k, v in r.items() if k != "_out"}
        res["runs"].append(dict(r, series=kind, model=variant[0], window=variant[1]))
        with open(os.path.join(out, "result.json"), "w") as fh:
            json.dump(res, fh, indent=1)
        for f in os.listdir(out):
            shutil.copyfile(os.path.join(out, f), os.path.join(given, f))
    if only.startswith(("signs", "sandbox")):
        return record(p, note, out, only)
    if only.startswith("own"):
        return own_record(p, note, out, only)
    if not p.shell:                                            # its output is in the only message it sends
        r = {"_out": out}
        session(p, p.variants[0], lambda p, r: iter(()), r, out, "message-0")
        with open(os.path.join(out, "requests-message-0.jsonl"), encoding="utf-8") as fh:
            came = [json.loads(line)["body"] for line in fh]
        got = "\n".join(texts([m.get("content") for m in b.get("messages") or []]) for b in came)
        if comes(answer.probe(CAP["text"]), got):
            r.pop("error", None)
            r.update(whole=CAP["text"], uncut=True)
        else:
            r.update(error="%d did not come whole" % CAP["text"], cut=[what_is_left(answer.probe(CAP["text"]), got)])
        note("shell-ascii", p.variants[0], r)
        note("seen", p.variants[0], dict(looks(out), given=r["given"]))
        return
    for i, variant in enumerate(p.variants):
        names = ["shell-ascii", "shell-units", "shell-lines", "shell-long", "shell-failed", "mcp-ascii",
                 "mcp-units", "mcp-lines"] if not i else \
                ["shell-ascii", "shell-units", "mcp-ascii", "mcp-units"]
        for name in names + ([] if i else ["seen"]):
            if only and not re.search(only, name):
                continue
            r = {}
            if name == "seen":
                session(p, variant, seen_series, r, out, name)
                r.update(looks(out))
                first = os.path.join(out, "mcp-seen.json")
                if os.path.exists(first):
                    with open(first) as fh:
                        res["mcp"] = json.load(fh)
                if os.path.exists(first + ".before"):
                    with open(first + ".before") as fh:
                        r["before a call"] = json.load(fh)
            else:
                via, kind = name.split("-")
                session(p, variant, lambda p, r: series(p, via, kind, r), r, out, "%s-%d" % (name, i))
                if "whole" not in r:
                    r.setdefault("error", "the script did not come to its end")
            note(name, variant, r)


# ---------------------------------------------------------------- outside: images, containers, the table

def podman(*args, **more):
    return subprocess.run(("podman",) + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **more)


def run_one(p, out, skill, only, keep):
    """The program's result as its container wrote it; what went wrong is in `error`."""
    folder = os.path.join(out, p.key)
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        os.remove(os.path.join(folder, f))
    os.chmod(folder, 0o777)
    name = "cs-" + p.key
    print("%s: started" % p.name, flush=True)
    got = podman("build", "-t", name, "--build-arg", "INSTALL=%s && %s" % (p.install, p.version), "--build-arg",
                 "FRESH=%s" % datetime.date.today(), "-f", os.path.join(HERE, "Containerfile"), HERE)
    if got.returncode:
        return {"program": p.name, "runs": [], "error": "not installed: " + got.stdout.decode("utf-8", "replace")[-600:]}
    got = podman("run", "--rm", "--replace", "--name", name, "--network", "none", "--memory", "6g", *(
        ("--security-opt", "seccomp=unconfined", "--security-opt", "unmask=ALL") if only.endswith("sandbox") else ("--cap-drop", "all")),
                 "-v", skill + ":/skill:ro", "-v", folder + ":/out", name,
                 # a shell comes first, as init does on a machine: a command whose parent has ended is handed to it
                 "sh", "-c", '"$@"; exit $?', "sh", "python3", "-B", "/skill/tools/callers/run.py", "--inside", p.key, "/out", only)
    try:
        with open(os.path.join(folder, "result.json"), encoding="utf-8") as fh:
            res = json.load(fh)
    except (OSError, ValueError):
        res = {"program": p.name, "runs": []}
    if got.returncode:
        res["error"] = got.stdout.decode("utf-8", "replace")[-600:]
    if not keep:
        podman("rmi", name)
    print("%s: done" % p.name, flush=True)
    return res


def unit_of(res, run):
    """The unit in which the largest whole texts of `run` (ASCII) and of its series `units` are one number."""
    via, top = run["series"].split("-")[0], counts(answer.probe(run["whole"]))
    for r in res["runs"]:
        if r["series"] == via + "-units" and "whole" in r and not r.get("error") and same_model(r, run):
            size = counts(answer.probe_units(r["whole"]))
            off = {u: abs(size[u] - top[u]) for u in size}
            near = min(off, key=off.get)
            if near == "json" and off["utf16"] <= max(40, top["utf16"] // 200):
                near = "utf16"                                 # a line's end counted as two looks the same from here
            return {"utf16": "chars"}.get(near, near) if off[near] <= max(40, top[near] // 200) \
                else "of none of %s" % json.dumps(size)
    return "?"


def same_model(a, b):
    return (a["model"], a["window"]) == (b["model"], b["window"])


def lines_of(res, via):
    """The largest number of the shortest lines; None where no number of them was cut, or their size cut them (one more
    line may cost a character more, a terminal's, or less, cells); "?" where it was not measured."""
    for r in res["runs"]:
        if r["series"] == via + "-lines" and "whole" in r and not r.get("error"):
            top = [x["whole"] for x in res["runs"] if x["series"] == via + "-ascii" and "whole" in x and same_model(x, r)
                   and not x.get("error")]
            if r.get("uncut") or not top:
                return None if r.get("uncut") else "?"
            size = r["counts"]["chars"]
            return None if any(abs(n - top[0]) <= top[0] * 0.02 for n in (size - r["whole"], size, size + r["whole"])) \
                else r["whole"]
    return "?"


def limit_of(res, via):
    """What was measured of one way, the least of the models: {"whole", "unit", "lines", "uncut", "varies", "but",
    "cut", "tool", "way", "models"}; empty when nothing was."""
    runs = [r for r in res["runs"] if r["series"].startswith(via) and "whole" in r and not r.get("error")]
    known = [r for r in runs if r["series"] == via + "-ascii"]
    if not known:
        return {}
    least = min(known, key=lambda r: r["whole"] if not r.get("uncut") else 10 ** 9)
    out = {"whole": least["whole"], "unit": unit_of(res, least), "lines": lines_of(res, via),
           "uncut": bool(least.get("uncut")), "cut": least.get("cut"), "tool": least.get("tool"),
           "way": least.get("way"), "varies": None, "models": len(known)}
    if len({r["whole"] for r in known}) > 1:
        out["varies"] = {r["model"] + (" (%d)" % r["window"] if r["window"] else ""): "%d %s" % (r["whole"], unit_of(res, r))
                         for r in known}
    but = {r["series"].split("-")[1]: r["whole"] for r in runs if r["series"].endswith(("-long", "-failed"))
           and [k for k in known if same_model(k, r) and k["whole"] != r["whole"]]}
    out["but"] = but or None
    out["at least"] = max([r["whole"] for r in runs if r["series"] == via + "-lines"] or [0])
    return out


def view(res):
    return next((r for r in res["runs"] if r["series"] == "seen"), {})


def files(res):
    """The files that were written in the 2 s before each command that a program started, with how long before, and
    whether the same are written before an MCP call too (None: not measured): then their dates tell of a message, not
    of a command."""
    def named(paths):
        return {re.sub(r"(?=[\w-]*\d)[\w-]{8,}", "*", p): at for p, at in paths.items()}
    seen_ = view(res)
    each = [named(seen_[k]["before"]) for k in ("front0", "front1", "front2") if k in seen_]
    if not each:
        return {}
    mcp = named(seen_.get("before a call") or {})
    return {p: {"before": [e[p] for e in each], "mcp too": p in mcp if "before a call" in seen_ else None}
            for p in sorted(each[0]) if all(p in e for e in each)}


def said(got):
    if not got:
        return "?"
    if got["uncut"]:
        return "all (to %d)" % got["whole"]
    return "%d%s %s" % (got["whole"], "+" if got["varies"] else "", got["unit"]) + (
        ", %d lines" % got["lines"] if got["lines"] not in (None, "?") else "")


def unmeasured(p, res):
    """Each part of a program's run that gave no result, and why."""
    out = [res["error"]] if res.get("error") else []
    out += ["%s, %s: %s" % (r["series"], r["model"], r.get("error") or "no number") for r in res["runs"]
            if r["series"] not in ("seen", "signs") and (r.get("error") or "whole" not in r)]
    for r in res["runs"]:
        if r["series"] == "signs":
            out += [r["error"]] if r.get("error") and p.shell else []
            out += ["no fingerprint, %s: %s" % x for x in r["missing"].items()] if isinstance(r.get("missing"), dict) else [
                "no fingerprint outside, %s" % x for x in r.get("missing") or []]
    for r in res["runs"]:
        if r["series"] == "seen":
            wanted = ["front0", "front1", "front2"][:3 if p.shell else 1] + ["background"] * bool(p.background) + ["sub"] * bool(p.sub)
            out += ["what a command sees, %s: %s" % (k, (r.get("said") or {}).get(k) or r.get("error") or "nothing came")
                    for k in wanted if k not in r]
            if p.shell and not (res.get("mcp") and "before a call" in r):
                out.append("the MCP client's name, or the files written before a call: the server was not called")
    return out or ([] if res["runs"] else ["nothing was run"])


def in_table(name, via, table=None):
    """A row's cell of callers.TABLE as it is written: ({unit: number}, whether it is the same in every model), None for
    a ?. callers.Row leaves out the numbers that vary."""
    for line in (table or callers.TABLE).strip().split("\n"):
        cells = [c.strip() for c in line.split("|")]
        if cells[0] == name:
            cell = cells[4 if via == "shell" else 5]
            found = re.findall(r"(\d[\d ]*)(\+?) (\w+)", cell)
            return None if cell in ("?", "-") else ({u: int(n.replace(" ", "")) for n, _, u in found}, not any(m for _, m, _ in found))
    return None


def disagree(row, res, limits, table=None):
    """What was measured against the program's row of callers.TABLE: a list of lines. A table that is up to 3 % too low
    passes; where the shortest lines met no limit of their own though the table has one, the program counts bytes and
    lines together, and it may be lower by as many. One that is too high by a character does not pass. Its tokens are
    not compared: the stand has none."""
    out = []
    for via in ("shell", "mcp"):
        want = in_table(row.name, via, table)
        got = limits[via]
        if not got:
            continue
        sizes, sure = want or ({}, True)
        unit = next((u for u in ("chars", "bytes", "json") if u in sizes), None)
        n, whole = sizes.get(unit, 0), counts(answer.probe(got["whole"]))[{"chars": "utf16"}.get(unit, unit or "utf16")]
        if want is None or bool(n) == got["uncut"]:
            out.append("%s: the table says %s, measured %s" % (
                via, "?" if want is None else json.dumps(sizes) if sizes else "all", said(got)))
            continue
        if n and n > whole + 200 * (unit == "json"):           # it counts what stands round the text too
            out.append("%s: the table says %d, no more than %s comes whole" % (via, n, said(got)))
        elif n and whole > n * 1.03 + (0 if got["lines"] else sizes.get("lines", 0)):
            out.append("%s: the table says %d, %s comes whole" % (via, n, said(got)))
        if n and got["models"] > 1 and sure == bool(got["varies"]):
            out.append("%s: the table says that it %s by model, measured %s" % (
                via, "does not vary" if sure else "varies", json.dumps(got["varies"]) if got["varies"] else said(got)))
        if n and got["unit"] != "?" and got["unit"] not in sizes and (got["unit"], unit) != ("chars", "json"):
            out.append("%s: the table counts %s, the program %s" % (via, "/".join(sizes), got["unit"]))
        lines, most = got["lines"], sizes.get("lines")
        if lines != "?" and (bool(lines) != bool(most) and not (most and most <= got["at least"])
                               or lines and most and not most <= lines <= most * 1.03):
            out.append("%s: lines that come whole: %s, the table says %s" % (via, got["lines"], sizes.get("lines")))
    took = {}
    for label, look in sorted(view(res).items()):
        if isinstance(look, dict) and "shell" in look and look["shell"][0] != row.name:
            took.setdefault(tuple(look["shell"]), []).append(label)
    out += ["a command (%s) takes the caller for %s: %s" % ((", ".join(labels),) + who) for who, labels in took.items()]
    if row.clients and res.get("mcp") and res["mcp"]["client"] != row.name:
        out.append("over MCP it calls itself %s, taken for %s"
                   % (json.dumps(res["mcp"]["initialize"].get("clientInfo")), res["mcp"]["client"]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("programs", nargs="*", help="names as in the table of scripts/callers.py, or a part of one; all by default")
    ap.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "cs-callers"), help="where the results go")
    ap.add_argument("--jobs", type=int, default=2, help="programs at once")
    ap.add_argument("--keep", action="store_true", help="leave the images for the next run")
    ap.add_argument("--only", default="", help="a pattern of the series to run: shell-ascii, mcp-lines, seen ...")
    ap.add_argument("--again", action="store_true", help="run nothing: the table anew, from the results in --out")
    a = ap.parse_args()
    if os.name == "nt":
        def there(path):
            path = os.path.abspath(path)
            return "/mnt/%s%s" % (path[0].lower(), path[2:].replace("\\", "/"))
        argv = [there(ME)] + a.programs + ["--out", there(a.out), "--jobs", str(a.jobs), "--only", a.only]
        return subprocess.call(["wsl", "-e", "python3", "-B"] + argv + ["--keep"] * a.keep + ["--again"] * a.again)
    for x in a.programs:
        if not [p for p in PROGRAMS if x.lower() in p.name.lower()]:
            ap.error("no program %r; there are: %s" % (x, ", ".join(p.name for p in PROGRAMS)))
    chosen = [p for p in PROGRAMS if not a.programs or any(x.lower() in p.name.lower() for x in a.programs)]
    os.makedirs(a.out, exist_ok=True)

    def one(p):
        try:
            if not a.again:
                return run_one(p, a.out, skill, a.only, a.keep)
            with open(os.path.join(a.out, p.key, "result.json"), encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError) as e:
            return {"program": p.name, "runs": [], "error": "no result: %s" % e}
    # a copy: Windows' disk is slow from WSL, and whoever edits the skill meanwhile does not change a run
    with tempfile.TemporaryDirectory(prefix="cs-skill-") as skill, ThreadPoolExecutor(a.jobs) as pool:
        for part in ("scripts", os.path.join("tools", "callers")):
            shutil.copytree(os.path.join(ROOT, part), os.path.join(skill, part),
                            ignore=shutil.ignore_patterns("__pycache__"))
        os.chmod(skill, 0o755)
        got = list(pool.map(one, chosen))
    if a.only.startswith("own"):
        return own_table(chosen, got)
    rows, table = {r.name: r for r in callers.rows()}, []
    for p, res in zip(chosen, got):
        limits = {via: limit_of(res, via) for via in ("shell", "mcp")}
        row, look, names = rows.get(p.row), view(res), (res.get("mcp") or {}).get("initialize") or {}
        bad = disagree(row, res, limits) if row else ["it is in no row of the table"]
        table.append({"program": p.name, "version": res.get("version"), "checked": str(datetime.date.today()),
                      "output": limits["shell"], "result": limits["mcp"], "disagrees": bad, "not measured": unmeasured(p, res),
                      "files": files(res), "client": names.get("clientInfo"), "variables": sorted(
                          set((look.get("front0") or {}).get("names") or []) - set(look.get("given") or []))})
        one = table[-1]
        print("\n%s | %s\n  output %s | result %s" % (p.name, one["version"], said(limits["shell"]), said(limits["mcp"])))
        print("  taken for %s; over MCP %s" % ("/".join(sorted({str(v["shell"][0]) for v in look.values() if isinstance(v, dict)
                                                               and "shell" in v})) or "?", (names.get("clientInfo") or {}).get("name")))
        for via, word in (("shell", "output"), ("mcp", "result")):
            x = limits[via]
            for cut in (x.get("cut") or [])[-1:]:
                print("  of %d in one %s: the first %d and the last %d" % (cut["sent"], word, cut["head"], cut["tail"]))
            for key, words in (("tool", "its tool"), ("way", "its lines come"), ("varies", "by model"),
                               ("but", "after a long command, or a failed one")):
                if x.get(key) not in (None, "kept"):
                    print("  %s, %s%s" % (word, words, ": %s" % (x[key] if isinstance(x[key], str) else json.dumps(x[key]))))
        if res.get("stand") not in (None, stamp()):
            print("  measured by another version of the stand")
        for word in ("disagrees", "not measured"):
            for line in one[word]:
                print("  %s %s" % (word.upper(), line))
    path = os.path.join(a.out, "callers.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(table, fh, indent=1)
    wrong, less = (sum(bool(x[k]) for x in table) for k in ("disagrees", "not measured"))
    print("\n%d programs; %d disagree with scripts/callers.py; %d were not measured in full; %s" % (len(table), wrong, less, path))
    return 2 if less else 1 if wrong else 0


if __name__ == "__main__":
    first = sys.argv[1] if len(sys.argv) > 1 else ""
    if first == "--lines":
        sys.stdout.write(short_lines(int(sys.argv[2])))
    elif first == "--seen":
        seen(sys.argv[2])
    elif first == "--own":
        sys.exit(own.command(sys.argv[2], sys.argv[3:]))
    elif first == "--mcp":
        sys.exit(serve(sys.argv[2]))
    elif first == "--inside":
        inside(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
    else:
        sys.exit(main())
