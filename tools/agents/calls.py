"""The skill's calls in agents' transcripts: what each agent really ran, from the transcript, not from its own account.

    python -X utf8 tools/agents/calls.py TRANSCRIPT [TRANSCRIPT ...] [--width 150]

A transcript is a JSON-lines file: a sandboxed run's (`claude -p --output-format stream-json`, as stress.py and
round.py keep them), or a Claude Code session's or subagent's (`~/.claude/projects/<project>/<session>.jsonl`,
`.../subagents/agent-<id>.jsonl`). For each: the readpage.py commands, from `readpage.py` on, and the MCP server's
calls with their arguments, in order, each once (a call can repeat in a transcript); then how many calls of other
tools it holds.
"""
import argparse
import collections
import json
import os
import re
import sys


def tool_uses(o):
    if isinstance(o, dict):
        if o.get("type") == "tool_use":
            yield o
        for v in o.values():
            for t in tool_uses(v):
                yield t
    elif isinstance(o, list):
        for v in o:
            for t in tool_uses(v):
                yield t


def calls(path):
    """The skill's calls of a transcript, in order and each once, and a count of the other tools' calls."""
    own, other, seen = [], collections.Counter(), set()
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            for tu in tool_uses(rec):
                name, inp = tu.get("name") or "", tu.get("input") or {}
                key = tu.get("id") or json.dumps([name, inp], sort_keys=True)
                if key in seen:
                    continue
                seen.add(key)
                cmd = str(inp.get("command") or "")
                if "readpage.py" in cmd:
                    own.append(re.sub(r"^.*?readpage\.py[\"']?\s*", "", cmd, flags=re.S))
                elif "read-page" in name:
                    own.append("%s %s" % (name.split("__")[-1], json.dumps(inp, ensure_ascii=False)))
                else:
                    other[name] += 1
    return own, other


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcripts", nargs="+")
    ap.add_argument("--width", type=int, default=150, help="a call's characters shown (0: all)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for path in a.transcripts:
        own, other = calls(path)
        print("== %s: %d calls of the skill; other tools: %s" % (
            os.path.basename(path), len(own), ", ".join("%s %d" % kv for kv in other.most_common()) or "none"))
        for c in own:
            c = " ".join(c.split())
            print("   " + (c[:a.width] if a.width else c))


if __name__ == "__main__":
    main()
