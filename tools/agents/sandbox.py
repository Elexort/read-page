"""A headless Claude Code agent in a sandbox of permissions: how every agent test here starts its agents.

Each agent is `claude -p` in an empty folder of its own, with
  --tools ...                 the tools it may have at all (no Write, Edit, WebFetch, Skill or Agent unless named)
  --permission-mode dontAsk   whatever is not allowed is refused, never asked
  --allowedTools ...          e.g. Read, WebSearch, and Bash for the skill's own command on an http(s) address alone
  --disallowedTools ...       the skill's --setup and --dir, whatever the rest of the command says
  --restricted                none of the user's settings, CLAUDE.md, memory, skills, agents, output style or MCP
                              servers, and the file tools confined to the agent's folders: its own and those of
                              --add-dir
  --add-dir ...               what the agent has to read beside its own folder: its skill copy, its reads' cache
  --strict-mcp-config         no MCP server but the one a test names (--mcp-config)
and an environment without the paid readers' keys (the skill's READER_KEY_NAMES), the debug log, the parent
session's marks (its API address, its CLAUDE_CODE_* variables), or any variable whose name holds KEY, TOKEN, SECRET,
PASSWORD or CREDENTIAL: the agent runs on the CLI's own login. log_start() writes the CLI's version and the names of
the variables dropped, never their values, into the run's log. Every tool call, run or refused, is in the
stream-json transcript the run keeps. What the flags were shown to keep out is in docs/agent-tests.md (The sandbox);
tools/agents/selftest.py shows it again.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True               # no __pycache__ in tools/ for the sibling imported below
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import reader_keys  # noqa: E402

DROP = reader_keys.reader_keys() + ("ANTHROPIC_BASE_URL", "CLAUDE_EFFORT", "CLAUDE_PID", "READ_PAGE_DEBUG",
                                     "READ_PAGE_DEBUG_DIR")
DROP_PREFIX = ("CLAUDECODE", "CLAUDE_CODE_", "CLAUDE_AGENT_")
SECRET_WORDS = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", re.I)
NO_SETUP = ["Bash(*--setup*)", "Bash(*--dir*)"]          # the skill may not build its environment or write elsewhere
# the addresses the skill's command is allowed for: it reads a file of this machine given as a path, so a rule for
# any argument would let an agent read any file with the one command it has
WEB = ("http://", "https://")


def claude(given=None):
    """The Claude Code CLI: the path given, else `claude` on PATH."""
    path = given or shutil.which("claude")
    if not path:
        raise SystemExit("no `claude` on PATH: name the CLI with --claude")
    return path


def dropped(environ=None):
    """The names of the variables an agent's environment leaves out."""
    environ = os.environ if environ is None else environ
    return sorted(k for k in environ if k in DROP or k.startswith(DROP_PREFIX) or SECRET_WORDS.search(k))


def agent_env(**extra):
    gone = set(dropped())
    e = {k: v for k, v in os.environ.items() if k not in gone}
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update({k: str(v) for k, v in extra.items()})
    return e


def log(out, text):
    """A line into the run's log, OUT/run.log, and on the screen."""
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "run.log"), "a", encoding="utf-8") as fh:
        fh.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
    print(text, flush=True)


def log_start(out, cli=None, model="haiku"):
    """The run's first lines: the CLI and its version, the variables the agents' environment leaves out (their names
    alone), and one short ask in that environment and the sandbox's flags, before any agent: a CLI that cannot log in
    without a variable left out (one that logs in with ANTHROPIC_API_KEY, say) stops the run here, with its message."""
    path = claude(cli)
    env = agent_env()
    try:
        p = subprocess.run([path, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                           stdin=subprocess.DEVNULL, timeout=60)
        version = p.stdout.decode("utf-8", "replace").strip()
        version += "" if p.returncode == 0 else " (exit %d)" % p.returncode
    except (OSError, subprocess.SubprocessError) as e:
        version = "did not start: %s" % e
    log(out, "the CLI: %s, %s" % (path, version))
    names = dropped()
    log(out, "the agents' environment leaves out %d variables: %s" % (len(names), ", ".join(names) or "none"))
    cmd = command("Reply with the one word: ready", [""], model=model, effort="low", stream=False, cli=cli)
    try:
        p = subprocess.run(cmd, cwd=out, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
                           stdin=subprocess.DEVNULL, timeout=300)
        raw, err, rc = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace"), p.returncode
    except (OSError, subprocess.SubprocessError) as e:
        raw, err, rc = "", str(e), -1
    try:
        res = json.loads(raw)
    except ValueError:
        res = {}
    if rc == 0 and isinstance(res, dict) and not res.get("is_error") and res.get("result"):
        log(out, "a first ask in the agents' environment and flags: answered")
        return
    why = (res.get("result") if isinstance(res, dict) else "") or err.strip()[-300:] or raw.strip()[-300:]
    log(out, "a first ask in the agents' environment and flags FAILED (exit %s): %s" % (rc, why))
    raise SystemExit("the CLI does not answer in the agents' environment; if it logs in with a variable named above, "
                     "it cannot run here (docs/agent-tests.md, The sandbox)")


def slash(path):
    return os.path.abspath(path).replace("\\", "/")


def skill_rules(skill, urls=WEB):
    """Bash rules that allow the skill's own command and nothing else: `python -X utf8 "<skill>/scripts/readpage.py"
    URL...`, with python or python3, the path quoted or not (in backslashes too on Windows), for an address under each
    prefix of `urls`, which must be http:// or https:// ones, the address bare or quoted."""
    bad = [u for u in urls if not u.startswith(WEB)]
    if bad:
        raise ValueError("the skill's command is allowed for http:// and https:// addresses alone, not %s" % bad)
    s = slash(skill)
    paths = [s] + ([s.replace("/", "\\")] if os.name == "nt" else [])
    rules = []
    for py in ("python", "python3"):
        for p in paths:
            script = p + ("\\" if "\\" in p else "/") + "scripts" + ("\\" if "\\" in p else "/") + "readpage.py"
            for q in ('"%s"' % script, script):
                for u in urls:
                    rules += ["Bash(%s -X utf8 %s %s%s*)" % (py, q, quote, u) for quote in ("", '"', "'")]
    return rules


def read_rule(folder):
    """A Read rule for everything under a folder: an absolute path is //path in a rule, and C:/x is //c/x."""
    p = slash(folder)
    if re.match(r"^[A-Za-z]:/", p):
        p = "/" + p[0].lower() + p[2:]
    return "Read(/%s/**)" % p


def command(prompt, tools, allowed=(), denied=(), model="haiku", effort="high", mcp_config=None, resume=None,
            stream=True, dirs=(), cli=None):
    """The agent's command line; `dirs`: the folders it may read beside its own (--add-dir)."""
    # --restricted, not --safe-mode (it drops every MCP server, --mcp-config's too: agents had no read-page tools and
    # the round read as clean), --setting-sources project (hands over the user's ~/.claude/CLAUDE.md) or --bare (needs
    # an API key). It still runs what Claude Code counts as read-only with no rule: ls, cat, grep in the agent's
    # folders, and $(echo ...) inside an allowed command.
    cmd = [claude(cli), "-p", prompt, "--model", model, "--effort", effort, "--tools", ",".join(tools),
           "--permission-mode", "dontAsk", "--restricted"]
    for d in dirs:
        cmd += ["--add-dir", slash(d)]
    if allowed:
        cmd += ["--allowedTools"] + list(allowed)
    if denied:
        cmd += ["--disallowedTools"] + list(denied)
    if mcp_config:
        cmd += ["--mcp-config", mcp_config]
    cmd += ["--strict-mcp-config"]
    cmd += ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
    if resume:
        cmd += ["--resume", resume]
    return cmd


def parse(path, results=False):
    """What a stream-json transcript holds: the session, the tool calls (with their ids), the refusals, the result, the
    init event's tools, MCP servers and customizations; with `results`, each call's result by its id
    ({"error": bool, "text": ...}) and the agent's texts, the result's among them."""
    out = {"session": None, "result": "", "calls": [], "denials": [], "init": {}}
    texts = []
    got = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            out["session"] = ev.get("session_id") or out["session"]
            if ev.get("type") == "system" and ev.get("subtype") == "init" and not out["init"]:
                out["init"] = {k: ev.get(k) for k in ("tools", "mcp_servers", "output_style", "skills", "agents",
                                                       "plugins", "additional_directories", "permissionMode",
                                                       "claude_code_version")}
            if ev.get("type") == "assistant":
                for b in (ev.get("message") or {}).get("content") or []:
                    if b.get("type") == "tool_use":
                        out["calls"].append({"id": b.get("id"), "tool": b.get("name"), "input": b.get("input")})
                    elif b.get("type") == "text":
                        texts.append(b.get("text") or "")
            if results and ev.get("type") == "user":
                content = (ev.get("message") or {}).get("content")
                for b in content if isinstance(content, list) else []:
                    if b.get("type") == "tool_result":
                        c = b.get("content")
                        text = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                        got[b.get("tool_use_id")] = {"error": bool(b.get("is_error")), "text": text}
            if ev.get("type") == "result":
                out["result"] = ev.get("result") or ""
                out["denials"] = ev.get("permission_denials") or []
    if results:
        out["results"] = got
        out["texts"] = texts + [out["result"]]
    return out


def lacks(rec, needed):
    """The tools of `needed` that the agent's first event did not list: an agent without them is a failed agent,
    whatever it answered (a change of the CLI's flags once left every MCP agent without its server)."""
    have = set((rec.get("init") or {}).get("tools") or [])
    return [t for t in needed if t not in have]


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
