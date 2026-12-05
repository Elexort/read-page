"""Speak MCP to a skill copy's server by hand: initialize, list the tools, make calls, print what a client gets.

    python -X utf8 tools/mcpcall.py [SKILL_DIR] ['[["read_url", {"url": "..."}], ["read", {"dir": "...", "from": 9}]]']
                                    [--init] [--python PY] [--env K=V ...]

SKILL_DIR is a skill's folder (default: this checkout). The calls are a JSON list of [tool, arguments]. --init prints
the server's instructions and each tool's description and arguments, with their lengths. Each result's text blocks
are printed as a model is given them (an image block as [image]), and an error result is marked. The server runs
under this Python unless --python names another (it goes on under the skill's environment by itself where there is
one), with no debug log and none of the paid readers' keys; --env adds a variable, e.g. READ_PAGE_CACHE.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True               # no __pycache__ in tools/ for the sibling imported below
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reader_keys  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill", nargs="?", default=os.path.dirname(HERE), help="a skill's folder (default: this checkout)")
    ap.add_argument("calls", nargs="?", default="[]", help='a JSON list of [tool, arguments]')
    ap.add_argument("--init", action="store_true", help="print the instructions and the tools' descriptions")
    ap.add_argument("--python", default=sys.executable, help="the server's Python (default: this one)")
    ap.add_argument("--env", action="append", default=[], metavar="K=V", help="a variable for the server")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    calls = json.loads(a.calls)
    server = os.path.join(a.skill, "scripts", "mcp_server.py")
    if not os.path.isfile(server):
        sys.exit("mcpcall: no scripts/mcp_server.py in %s" % a.skill)
    env = dict(os.environ)
    for k in ("READ_PAGE_DEBUG", "READ_PAGE_DEBUG_DIR") + reader_keys.reader_keys():
        env.pop(k, None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for kv in a.env:
        k, _, v = kv.partition("=")
        env[k] = v
    p = subprocess.Popen([a.python, "-X", "utf8", server], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env=env)
    n = [0]

    def rpc(method, params=None):
        n[0] += 1
        msg = {"jsonrpc": "2.0", "id": n[0], "method": method}
        if params is not None:
            msg["params"] = params
        p.stdin.write((json.dumps(msg) + "\n").encode("utf-8"))
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            sys.exit("mcpcall: the server ended (run it by hand to see why: %s -X utf8 %s)" % (a.python, server))
        return json.loads(line)

    init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                              "clientInfo": {"name": "mcpcall", "version": "0"}})["result"]
    p.stdin.write(b'{"jsonrpc": "2.0", "method": "notifications/initialized"}\n')
    p.stdin.flush()
    tools = rpc("tools/list")["result"]["tools"]
    out = sys.stdout
    if a.init:
        info = init.get("serverInfo") or {}
        text = init.get("instructions") or ""
        out.write("=== %s %s\n" % (info.get("name"), info.get("version")))
        out.write("=== instructions (%d chars, %d bytes)\n%s\n" % (len(text), len(text.encode("utf-8")), text))
        for t in tools:
            out.write("=== %s (%d chars)\n%s\n" % (t["name"], len(t["description"]), t["description"]))
            for k, v in t["inputSchema"]["properties"].items():
                out.write("  %s: %s\n" % (k, v.get("description")))
    for name, args in calls:
        r = rpc("tools/call", {"name": name, "arguments": args}).get("result") or {}
        out.write("=== %s %s%s\n" % (name, json.dumps(args, ensure_ascii=False), " (isError)" if r.get("isError") else ""))
        for b in r.get("content") or []:
            out.write(b.get("text", "") if b.get("type") == "text" else "[%s]" % b.get("type"))
        out.write("\n")
    p.stdin.close()
    p.wait(timeout=30)


if __name__ == "__main__":
    main()
