"""Which program called the skill, and an answer as large as that program passes on. No network.

    python -X utf8 tests/callers.py

The table of scripts/callers.py, the recognition on faked and on real parent processes, the size of an answer in each
program's own unit, and both front ends. Every other suite is fixed to "no program known" (tests/harness.py).
"""
import json
import os
import shutil
import subprocess
import struct
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import answer                                      # noqa: E402
import callers                                     # noqa: E402
from harness import SCRIPT, Checks, cline_form, mcp_said, mkdtemp, serve    # noqa: E402

check = Checks()
SERVER = os.path.join(os.path.dirname(SCRIPT), "mcp_server.py")
os.environ.pop("READ_PAGE_TEST_CALLER", None)            # harness.py sets it
ROWS = callers.rows()
CLEAN = {k: v for k, v in os.environ.items() if k not in ("READ_PAGE_TEST_CALLER",) and not any(
    k == s.partition("=")[0] for r in ROWS for s in r.variables)}


def row(name):
    return callers.named(name)


# ---------------------------------------------------------------- the table
lines = [ln for ln in callers.TABLE.strip().split("\n")[1:]]
check("every line of the table is read: seven cells, its limits in the units the code knows",
      len(ROWS) == len(lines) and len({r.name for r in ROWS}) == len(ROWS), "%d of %d" % (len(ROWS), len(lines)))
check("each row says when it was checked", all(r.checked[:2] == "20" and len(r.checked) > 10 for r in ROWS),
      [r.name for r in ROWS if r.checked[:2] != "20"])
twins = [(a.name, b.name) for a in ROWS for b in ROWS if a.name < b.name and (
    set(a.process) & set(b.process) and not (a.variables and b.variables and a.variables[0] != b.variables[0])
    or set(c.lower() for c in a.clients) & set(c.lower() for c in b.clients))]
check("no two rows are recognised by the same", not twins, twins)
broken = callers.TABLE.replace("30000 bytes ", "30000 bites ", 1)
check("a row spoilt by hand is left out, the others stay", len(callers.rows(broken)) == len(ROWS) - 1, "")


# ---------------------------------------------------------------- who it is, on faked chains
def chain(*names):
    """python (this read), then these, the nearest first; a tuple is a runtime with the names it goes by."""
    out = [(1, "python", ["python", "readpage.py", "readpage"])]
    for i, n in enumerate(names, 2):
        out.append((i, n[0], list(n)) if isinstance(n, tuple) else (i, n, [n]))
    return out


CLAUDE = {"CLAUDECODE": "1", "AI_AGENT": "claude-code_2_agent"}
for what, parents, env, want in (
        ("a shell, Claude Code", chain("bash", "claude", "explorer"), CLAUDE, "Claude Code"),
        ("our own Python twice (the environment's child)", chain(("python", "python", "readpage.py", "readpage"), "bash",
                                                                 "claude"), CLAUDE, "Claude Code"),
        ("Claude Code from npm, under node", chain("sh", ("node", "node", "cli.js", "cli", "claude-code")), CLAUDE,
         "Claude Code"),
        ("a program that sets no variable, inside Claude Code",
         chain("bash", ("node", "node", "cline", "cline"), "bash", "claude"), CLAUDE, "Cline (CLI)"),
        ("Codex inside Claude Code", chain("bash", "codex", "bash", "claude"), dict(CLAUDE, CODEX_THREAD_ID="x"), "Codex"),
        ("Claude Code inside Codex", chain("bash", "claude", "bash", "codex"), dict(CLAUDE, CODEX_THREAD_ID="x"),
         "Claude Code"),
        ("a program we do not know, inside Claude Code", chain("bash", "myagent", "bash", "claude"), CLAUDE, None),
        ("a script of the agent's that starts us", chain(("python", "python", "loop.py", "loop"), "bash", "claude"), CLAUDE,
         None),
        ("the terminal of a program, where a person types", chain("bash", "claude"), {}, None),
        ("a plain terminal", chain("bash", "windowsterminal", "explorer"), {}, None),
        ("a terminal that inherited the variables", chain("bash", "tmux"), CLAUDE, None),
        ("a chain that ends early, one program's variables", chain("bash"), CLAUDE, "Claude Code"),
        ("a chain that ends early, two programs' variables", chain("bash"), dict(CLAUDE, CRUSH="1"), None),
        ("a chain that ends early, no variable", chain("sh"), {}, None),
        ("Claude Code, a variable of Crush that nothing explains", chain("bash", "claude"), dict(CLAUDE, CRUSH="1"), None),
        ("Kilo sets OpenCode's variable too", chain("sh"), {"KILO": "1", "OPENCODE": "1", "AGENT": "1"}, "Kilo Code"),
        ("OpenCode alone", chain("sh"), {"OPENCODE": "1", "AGENT": "1"}, "OpenCode"),
        ("VS Code with Copilot's variable", chain("bash", "code"), {"COPILOT_AGENT": "1"}, "Copilot (VS Code)"),
        ("VS Code with Cline's variable", chain("bash", "code"), {"CLINE_ACTIVE": "true"}, "Cline (VS Code)"),
        ("VS Code with none", chain("bash", "code"), {}, None),
        ("Claude Code under its installer's file, named by its version", chain("bash", ("2.1.358", "2.1.358", "claude")),
         CLAUDE, "Claude Code"),
        ("Claude Code's sandbox: a process of no name, the shell by its command line",
         chain(("bash", "bash", "/bin/bash -c source /home/a/.claude/shell-snapshots/snapshot-bash-1.sh && eval 'x'"), "3",
               "bwrap", "bash", "claude"), CLAUDE, "Claude Code"),
        ("a program we do not know, under Claude Code's shell", chain("bash", "myagent", (
            "bash", "bash", "bash -c source /home/a/.claude/shell-snapshots/snapshot-bash-1.sh"), "claude"), CLAUDE, None),
        ("env -i under Claude Code", chain("env", "bash", "claude"), {"HOME": ""}, "Claude Code"),
        ("Droid by its process, its by-product of a variable gone", chain("bash", "droid"), {}, "Droid"),
        ("Droid detached inside Claude Code", chain("sh"), dict(CLAUDE, DROID_PROTECTED_PID="1"), None),
        ("a command detached under systemd", chain("bash", "systemd"), CLAUDE, "Claude Code"),
        ("a look that failed", chain("bash", "(not told)"), CLAUDE, None)):
    got, why = callers.recognised(parents, dict({"HOME": "/home/a"}, **env))
    check("caller: %s: %s" % (what, want or "not known"), (got.name if got else None) == want, why)

# ---------------------------------------------------------------- the names a process goes by
for path, want in (("C:\\Program Files\\Git\\bin\\BASH.EXE", "bash"), ("/usr/local/bin/claude", "claude"),
                   ("/Applications/Visual Studio Code.app/Contents/Frameworks/Code Helper (Plugin)", "code")):
    check("a process's name: %s" % want, callers._bare(path) == want, callers._bare(path))
for argv, want in ((["node", "/usr/lib/node_modules/@google/gemini-cli/dist/index.js"], "gemini-cli"),
                   (["node", "--no-warnings", "/usr/local/bin/gemini"], "gemini"),
                   (["node", "C:\\Users\\a\\AppData\\Roaming\\npm\\node_modules\\@openai\\codex\\bin\\codex.js"], "codex"),
                   (["python", "-X", "utf8", "-m", "aider"], "aider"),
                   (["/opt/venv/bin/python", "/opt/venv/bin/aider", "--yes"], "aider")):
    check("what an interpreter runs: %s" % want, want in callers._goes_by(argv), callers._goes_by(argv))
check("a folder's name is no program's: node /home/me/claude/build.js",
      "claude" not in callers._goes_by(["node", "/home/me/claude/build.js"]), "")

# ---------------------------------------------------------------- on real processes
probe = "import sys; sys.path.insert(0, %r); import callers, json; print(json.dumps(callers.chain()))" % os.path.dirname(SCRIPT)
got = json.loads(subprocess.run([sys.executable, "-B", "-c", probe], capture_output=True, timeout=60).stdout or b"[]")
check("the chain of a real process: itself, then its parent, on this system", len(got) >= 2 and os.getpid() in
      [p for p, _n, _m in got[1:3]], [(p == os.getpid(), n) for p, n, _m in got])
t0 = time.perf_counter()
for _ in range(20):
    callers.recognised(callers.chain(), CLAUDE)
took = (time.perf_counter() - t0) / 20 * 1000
check("asking costs little", took < 100, "%.1f ms" % took)
real = callers._windows, callers._macos, callers._linux


def fails(*_a):
    raise ValueError("a structure of another system")


callers._windows = callers._macos = callers._linux = fails
got = callers.recognised(callers.chain(), CLAUDE)
callers._windows, callers._macos, callers._linux = real
check("a look at the processes that fails names nobody, and raises nothing", got[0] is None, got[1])
if os.name != "nt":                                 # a program behind a link, as Claude Code's own installer puts it
    d = mkdtemp()
    shutil.copy("/bin/sleep", os.path.join(d, "2.1.358"))
    os.symlink(os.path.join(d, "2.1.358"), os.path.join(d, "claude"))
    p = subprocess.Popen([os.path.join(d, "claude"), "20"])
    look = callers._macos if sys.platform == "darwin" else callers._linux
    for _ in range(50):                             # until the new program is there
        _parent, called, argv, _born = look(p.pid, None) or (0, [], list, None)
        called = called + argv()[:1]                # asked while it runs: a Mac tells the link's name there alone
        if "claude" in [callers._bare(n) for n in called]:
            break
        time.sleep(0.1)
    p.kill()
    p.wait()
    check("a program behind a link goes by the link's name too", "claude" in [callers._bare(n) for n in called], called)

EN = "The river rose again after a week of rain, and farmers moved their cattle to the higher ground (%d). "
RU = "Уровень воды в реке снова поднялся, и жители перевели скот на высокие места (%d). "


def page(text, size, start=0):
    out, k = [], start
    while sum(map(len, out)) < size:
        k += 1
        out.append("<p>" + "".join(text % (100 * k + i) for i in range(4)) + "</p>")
    return (200, {"Content-Type": "text/html; charset=utf-8"},
            ("<!doctype html><html><head><meta charset='utf-8'><title>River</title></head><body><main><article><h1>River</h1>"
             + "".join(out) + "<p>LAST-MARKER, the end of the text.</p></article></main></body></html>").encode("utf-8"))


def png(shade, side=1000):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    rows_ = b"".join(b"\0" + bytes([(shade * 17 + y) % 256]) * side for y in range(side))
    return (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(
        ">IIBBBBB", side, side, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows_)) + chunk(b"IEND", b""))


PICTURES = dict(("/p%d.png" % i, png(i)) for i in range(12))
gallery = page(RU, 20000)
parts = gallery[2].split(b"</p>")
for i in range(12):
    parts[1 + i * (len(parts) - 3) // 12] += b"</p><p><img src='/p%d.png' alt='Plan %d' width=1000 height=1000>" % (i, i)
PICTURES["/gallery"] = gallery[:2] + (b"</p>".join(parts),)

srv = serve({"/20": page(EN, 20000), "/28": page(EN, 27000), "/100": page(EN, 100000), "/ru28": page(RU, 27000), **PICTURES})
cache = mkdtemp()
base = dict(CLEAN, READ_PAGE_CACHE=cache, READ_PAGE_TEST_PUBLIC_HOST="127.0.0.1", READ_PAGE_SKIP="env,browser",
            PYTHONDONTWRITEBYTECODE="1")
# a program that starts the skill as an agent's shell tool does, called as an installed one is: a package under Python
STARTS = "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:]).returncode)"
home = mkdtemp()


def program(package):
    d = os.path.join(home, "node_modules", "@x", package, "dist")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.py"), "w") as fh:
        fh.write(STARTS)
    return os.path.join(d, "index.py")


def under(package, env, *argv):
    r = subprocess.run([sys.executable, "-B", program(package), sys.executable, "-X", "utf8", SCRIPT] + list(argv),
                       env=dict(base, **env), capture_output=True, timeout=120)
    return r.stdout.decode("utf-8", "replace")


said = under("claude-code", CLAUDE, srv.url("/28"))
check("a page of 28 000 characters comes whole under Claude Code", "LAST-MARKER" in said and "── EOF " in said
      and len(said.encode("utf-8")) <= 30000, "%d bytes" % len(said.encode("utf-8")))
said = under("claude-code", CLAUDE, srv.url("/100"))
first_next = said.rstrip("\n").split("\n")[-1]
check("a longer one: a moderate first piece with the outline, and a next: without --chars",
      "outline (" in said and 5000 < answer.u16(said) <= answer.FIRST_CHARS and "--from " in first_next
      and "--chars" not in said, "%d, %s" % (answer.u16(said), first_next[-60:]))
n = first_next.split("--from ")[1].split(" ")[0]
said = under("claude-code", CLAUDE, srv.url("/100"), "--from", n)
size = len(said.encode("utf-8"))
check("... then the largest piece it passes on", 26000 < size <= 30000 and "--chars" not in said, "%d bytes" % size)
under("claude-code", CLAUDE, srv.url("/ru28"))
said = under("claude-code", CLAUDE, srv.url("/ru28"), "--from", "3")
size = len(said.encode("utf-8"))
check("Russian: in bytes, as it counts", 26000 < size <= 30000, "%d bytes, %d characters" % (size, len(said)))
said = under("claude-code", CLAUDE, srv.url("/100"), "--from", n, "--chars", "50000")
check("--chars past what it passes on: as much as it does, and said so", len(said.encode("utf-8")) <= 30000
      and "ignored: --chars 50000 (your tool passes on less" in said, said.split("\n")[1][:120])
said = under("claude-code", CLAUDE, srv.url("/100"), "--from", n, "--chars", "7900")
check("--chars after a cut: that size, and next: keeps it", answer.u16(said) <= 7900 and "--chars 7900 " in said,
      said.rstrip("\n").split("\n")[-1][-60:])
said = under("myagent", CLAUDE, srv.url("/20"))
check("a program that we do not know, started inside a known one: the size that every program passes, --chars named",
      answer.u16(said) <= 7900 and "--chars 7900 " in said, "%d" % answer.u16(said))
check("the answer does not say whom it took for the caller", "claude" not in "\n".join(
    ln for ln in said.lower().split("\n") if "/" not in ln), "")

said = under("goose", {"GOOSE_TERMINAL": "1"}, srv.url("/100"), "--chars", "45000")
check("a size asked that the program does pass is given", 40000 < answer.u16(said) <= 45000 and "ignored:" not in said,
      "%d" % answer.u16(said))

# ---------------------------------------------------------------- the size, in each program's own unit
most = [answer.limits(100000, p)["chars"] for p in ({"chars": 200000}, {}, None, {"chars": 30000})]
check("the bound of our own is for a size that nobody asked for", most == [100000, 100000, 100000, 29700]
      and not answer.over(100000, {}) and answer.over(100000, {"chars": 30000}) and answer.limits(None, {})["chars"] < 50000,
      most)
os.environ["MAX_MCP_OUTPUT_TOKENS"] = "4000"
got = callers.client("claude-code").result
del os.environ["MAX_MCP_OUTPUT_TOKENS"]
check("a limit that the user has lowered", got["tokens"] == 4000 and row("Claude Code").result["tokens"] == 25000, got)
TEXTS = {"English": EN, "Russian": RU, "Chinese": "河水在一周的大雨之后再次上涨，当地农民把牲畜转移到了更高的地方（%d）。",
         "emoji": "\U0001f600 up \U0001f600 %d. ", "short lines": None}


def text_of(name, size=130000):
    if TEXTS[name] is None:
        return "\n".join("- item %d" % i for i in range(9000))
    out, k = [], 0
    while sum(map(len, out)) < size:
        k += 1
        out.append("".join(TEXTS[name] % (10 * k + i) for i in range(4)) + "\n")
    return "\n".join(out)


def in_unit(said, unit):
    return {"chars": answer.u16(said), "json": answer.u16(json.dumps(said, ensure_ascii=False)),
            "bytes": len(said.encode("utf-8")), "lines": said.count("\n") + 1,
            "tokens": len(said.encode("utf-8")) / answer.TOKEN_BYTES}[unit]


bad, seen = [], 0
for r in ROWS:
    for passes in (r.output, r.result):
        if not passes or "json" in passes:
            continue                               # json is counted by the server (below)
        for name in TEXTS:
            text, at, got_lines = text_of(name), 1, 0
            while at:
                said, after = answer.render({"status": "ok", "cache": "hit"}, text, "content.md", at,
                                            lambda k, t, v: "── next: line %d of %d ──\nread on from %d" % (k, t, k),
                                            **answer.limits(None, passes))
                seen += 1
                if any(in_unit(said, u) > most for u, most in passes.items()) or after is not None and after <= at:
                    bad.append((r.name, name, at))
                    break
                at = after
lines_, long_head, small = "\n".join("a line of the text, %d" % i for i in range(3000)), {
    "status": "ok", "cache": "hit", "advice": "x " * 190, "dir": "/tmp/" + "d" * 200, "ignored": ["--a%d" % i for i in range(9)],
    "signals": {"fragment": True, "partial": True}, "url": {"final": "https://example.com/" + "u" * 200}}, []
for c in (1, 10, 50, 80, 99, 200, 700, 3000):
    for manifest in ({"status": "ok"}, long_head):
        for at in (1, 40):
            said, after = answer.render(manifest, lines_, "content.md", at, lambda k, t, v: "── next: line %d ──" % k,
                                        **answer.limits(c))
            if not at < after < 400 or "a line of the text, %d\n" % (at - 1) not in said or answer.u16(said) > 7000:
                small.append((c, at, after, answer.u16(said)))
t0 = time.perf_counter()
said, after = answer.render(long_head, "\n".join("%d" % i for i in range(40000)), "content.md", 1,
                            lambda k, t, v: "── next: line %d ──" % k, **answer.limits(1))
took = time.perf_counter() - t0
check("... of a text of 40 000 lines too, in a moment", took < 15, "%.1f s" % took)
check("a glance, however small, ends: a line of the text or more, and where it goes on", not small, small[:4])
check("no answer passes a known program's limit in its own unit, whatever the text, and paging gets to the end",
      not bad, "%d answers; %s" % (seen, bad[:4]))
check("a limit that depends on what we cannot see is no number", row("Codex").output is None and row("Codex").result is None,
      "")


# ---------------------------------------------------------------- MCP
def session(client, *calls):
    p = subprocess.Popen([sys.executable, "-X", "utf8", SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env=base)
    out = []
    try:
        for k, (method, params) in enumerate([("initialize", {"clientInfo": {"name": client, "version": "1"}})] + list(calls), 1):
            p.stdin.write((json.dumps({"jsonrpc": "2.0", "id": k, "method": method, "params": params}) + "\n").encode())
            p.stdin.flush()
            out.append(json.loads(p.stdout.readline())["result"])
    finally:
        p.stdin.close()
        p.wait(60)
    return out[1:]


def read_url(path, **more):
    return "tools/call", {"name": "read_url", "arguments": dict(more, url=srv.url(path))}


tools, whole, long_, ru = session("claude-code", ("tools/list", {}), read_url("/28"), read_url("/100"), read_url("/ru28"))
said = json.dumps(tools)
check("MCP, a known client: its tools do not say how to raise the size, chars is the way back after a cut",
      "20 000" not in said and "chars=7900" in said and "only after an answer that came back cut" in said, "")
check("... a page of 28 000 characters whole, English and Russian", "LAST-MARKER" in mcp_said(whole)
      and "LAST-MARKER" in mcp_said(ru), "%d, %d" % (len(mcp_said(whole)), len(mcp_said(ru))))
check("... a longer one: a first piece, and a next: without chars", answer.u16(mcp_said(long_)) <= answer.FIRST_CHARS
      and "chars=" not in mcp_said(long_), mcp_said(long_).rstrip("\n").split("\n")[-1][-60:])
pics, at, calls = set(), None, 0
while calls < 12 and at != 0:
    (got,) = session("claude-code", read_url("/gallery", inline_images=True, **({"from": at} if at else {})))
    calls += 1
    pics |= set(b["data"] for b in got["content"] if b.get("type") == "image")
    last = mcp_said(got).rstrip("\n")
    at = int(last.split("from=")[-1].split(")")[0].split(",")[0]) if "\n── next: " in last else 0
(got,) = session("claude-code", read_url("/28", inline_images=True))
check("... pictures asked for: the text gives them room, so that all 12 come; without any the page comes whole",
      len(pics) == 12 and at == 0 and "LAST-MARKER" in mcp_said(got), "%d pictures in %d calls" % (len(pics), calls))
glances = session("some-client", read_url("/100", chars=1), read_url("/100", chars=50))
# the text begins with its heading; what else the outline above it has room for hangs on how long the folder's path is
check("MCP, a glance: chars=1 and 50 from the first line", all("from line 1 of" in mcp_said(g) and "\n# River\n" in mcp_said(g)
                                                              and "\n── next: line " in mcp_said(g) and cline_form(g) < 7900
                                                              for g in glances), mcp_said(glances[0])[-300:])
tools, long_ = session("some-client", ("tools/list", {}), read_url("/100"))
check("MCP, a client that we do not know: told of the size, chars=7900 under next:", "20 000" in json.dumps(tools)
      and "chars=7900)" in mcp_said(long_) and cline_form(long_) <= 7900, mcp_said(long_).rstrip("\n").split("\n")[-1][-60:])
(long_,) = session("@cline/core", read_url("/100"))
check("MCP, Cline: its limit counts the result's JSON", 7000 < cline_form(long_) <= 8000 and "chars=" not in mcp_said(long_),
      "%d" % cline_form(long_))
srv.close()
sys.exit(check.done())
