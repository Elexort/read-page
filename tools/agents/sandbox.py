"""A headless Claude Code agent in a sandbox of permissions: how every agent test here starts its agents.

Each agent is `claude -p` in an empty folder of its own, with
  --tools ...                     the tools it may have at all (no Write, Edit, Skill or Agent unless named)
  --permission-mode dontAsk       whatever is not allowed is refused, never asked
  --allowedTools ...              e.g. Read, WebSearch, and Bash only for the skill's own command
  --disallowedTools ...           e.g. the skill's --setup and --dir, whatever the rest of the command says
  --setting-sources project       none of the user's settings: no broad allow rule, no bypass mode
  --strict-mcp-config             no MCP server but the one a test names (--mcp-config)
  --safe-mode                     none of the user's CLAUDE.md either, which --setting-sources project still loads
and an environment without the paid readers' keys, the debug log or the parent session's marks (its API address,
its CLAUDE_CODE_* variables): the agent runs on the CLI's own login. Every tool call, run or refused, is in the
stream-json transcript the run keeps.
"""
import json
import os
import re
import shutil
import subprocess

DROP = ("FIRECRAWL_API_KEY", "EXA_API_KEY", "TAVILY_API_KEY", "JINA_API_KEY", "ANTHROPIC_BASE_URL", "CLAUDE_EFFORT",
        "CLAUDE_PID", "READ_PAGE_DEBUG", "READ_PAGE_DEBUG_DIR")
DROP_PREFIX = ("CLAUDECODE", "CLAUDE_CODE_", "CLAUDE_AGENT_")
NO_SETUP = ["Bash(*--setup*)", "Bash(*--dir*)"]          # the skill may not build its environment or write elsewhere


def claude(given=None):
    """The Claude Code CLI: the path given, else `claude` on PATH."""
    path = given or shutil.which("claude")
    if not path:
        raise SystemExit("no `claude` on PATH: name the CLI with --claude")
    return path


def agent_env(**extra):
    e = {k: v for k, v in os.environ.items() if k not in DROP and not k.startswith(DROP_PREFIX)}
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update({k: str(v) for k, v in extra.items()})
    return e


def slash(path):
    return os.path.abspath(path).replace("\\", "/")


def skill_rules(skill, urls=("",)):
    """Bash rules that allow the skill's own command and nothing else: `python -X utf8 "<skill>/scripts/readpage.py"
    URL...`, with python or python3, the path quoted or not (in backslashes too on Windows), for an address under each
    prefix of `urls` ("" for any address)."""
    s = slash(skill)
    paths = [s] + ([s.replace("/", "\\")] if os.name == "nt" else [])
    rules = []
    for py in ("python", "python3"):
        for p in paths:
            script = p + ("\\" if "\\" in p else "/") + "scripts" + ("\\" if "\\" in p else "/") + "readpage.py"
            for q in ('"%s"' % script, script):
                for u in urls:
                    if u:
                        rules += ["Bash(%s -X utf8 %s %s*)" % (py, q, u), 'Bash(%s -X utf8 %s "%s*)' % (py, q, u)]
                    else:
                        rules.append("Bash(%s -X utf8 %s *)" % (py, q))
    return rules


def read_rule(folder):
    """A Read rule for everything under a folder: an absolute path is //path in a rule, and C:/x is //c/x."""
    p = slash(folder)
    if re.match(r"^[A-Za-z]:/", p):
        p = "/" + p[0].lower() + p[2:]
    return "Read(/%s/**)" % p


def command(prompt, tools, allowed=(), denied=(), model="haiku", effort="high", mcp_config=None, resume=None,
            stream=True, safe_mode=True, cli=None):
    cmd = [claude(cli), "-p", prompt, "--model", model, "--effort", effort, "--tools", ",".join(tools),
           "--permission-mode", "dontAsk"]
    if allowed:
        cmd += ["--allowedTools"] + list(allowed)
    if denied:
        cmd += ["--disallowedTools"] + list(denied)
    cmd += ["--setting-sources", "project"]
    if mcp_config:
        cmd += ["--mcp-config", mcp_config]
    cmd += ["--strict-mcp-config"]
    if safe_mode:
        cmd += ["--safe-mode"]
    cmd += ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
    if resume:
        cmd += ["--resume", resume]
    return cmd


def parse(path):
    """What a stream-json transcript holds: the session, the tool calls, the refusals, the result, the init event."""
    out = {"session": None, "result": "", "calls": [], "denials": [], "init": {}}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            out["session"] = ev.get("session_id") or out["session"]
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                out["init"] = {"tools": ev.get("tools"), "mcp_servers": ev.get("mcp_servers")}
            if ev.get("type") == "assistant":
                for b in (ev.get("message") or {}).get("content") or []:
                    if b.get("type") == "tool_use":
                        out["calls"].append({"tool": b.get("name"), "input": b.get("input")})
            if ev.get("type") == "result":
                out["result"] = ev.get("result") or ""
                out["denials"] = ev.get("permission_denials") or []
    return out


def run(cmd, work, transcript, env, timeout=1800):
    """Run one agent in `work`, its transcript into `transcript`; what parse() finds, its exit code and stderr."""
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(transcript)), exist_ok=True)
    with open(transcript, "w", encoding="utf-8") as out:
        try:
            p = subprocess.run(cmd, cwd=work, env=env, stdout=out, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                               timeout=timeout)
            rc, err = p.returncode, p.stderr.decode("utf-8", "replace")[-500:]
        except subprocess.TimeoutExpired:
            rc, err = -1, "timeout"
    rec = parse(transcript)
    rec.update(rc=rc, stderr=err if rc else "")
    return rec


def manifests(cache):
    """chain.tried of every manifest under a cache: what each read really asked."""
    out = []
    for root, _dirs, files in os.walk(cache):
        if "manifest.json" in files:
            try:
                with open(os.path.join(root, "manifest.json"), encoding="utf-8") as fh:
                    m = json.load(fh)
            except (OSError, ValueError):
                continue
            out.append({"status": m.get("status"), "engine": (m.get("content") or {}).get("engine"),
                        "url": (m.get("url") or {}).get("requested"), "tried": (m.get("chain") or {}).get("tried")})
    return out


def leaks(text):
    """Whether a prompt names this machine's home folder or its user: a test's prompt should not."""
    home = os.path.expanduser("~")
    user = os.path.basename(home)
    if user.lower() in ("user", "users", "runner", "root", "admin", "home"):    # a made-up path may say these
        user = ""
    return [x for x in (home, home.replace("\\", "/"), user) if x and len(x) > 2 and x in text]
