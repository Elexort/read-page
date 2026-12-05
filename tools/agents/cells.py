"""The wording test's first step: a small model with no tools answers a user's question from the skill's words and an
answer the skill printed, many times a cell, so that two wordings can be compared before any agent reads a page.

    python -X utf8 tools/agents/cells.py run CELLS.json OUT [--reps 8] [--parallel 4] [--seed N] [--model haiku]
                                             [--effort high] [--claude PATH] [--dry]
    python -X utf8 tools/agents/cells.py show OUT QID [--blind]
    python -X utf8 tools/agents/cells.py count OUT QID NAME=REGEX [NAME=REGEX ...]

CELLS.json is a list of cells, each a dict:
  "cell"          the cell's name (a wording and a case), e.g. "xf-v7"
  "prompt"        "skill" (SKILL.md's words, a command and what it printed), "mcp" (the server's instructions, a call
                  and what it returned), or the path of a template of one's own with {instr} {cmd} {out} {q}
  "instructions"  the path of the wording under test: a SKILL.md, or a text of the server's instructions
  "command"       the command or call the agent made, as text; none for a question asked before any read
  "output"        the path of what that command printed (a saved answer); none likewise
  "qid", "question"  the user's question and its id; cells that ask one question are compared with each other
Paths are relative to CELLS.json's folder. A prompt names no folder of this machine: a cell's command is written
with a made-up path (`/home/user/.agents/skills/read-page/...`), and `run` refuses a prompt that names this home.

`run` asks each cell REPS times (`claude -p --tools ""`, none of the user's settings or CLAUDE.md), in an order shuffled
by the seed, and keeps each answer in OUT/raw/<id>.json under an id that does not say its cell; OUT/key.json maps the
ids back. A run that stopped goes on where it stopped, given the same cells, REPS and seed. `show` prints a question's answers by cell, or with --blind
in a shuffled order under their ids alone, to be judged before the key is read. `count` counts, by cell, the answers
a pattern matches (case-insensitive): a first sorting, to be checked by reading the answers it counts.
"""
import argparse
import collections
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox  # noqa: E402

PROMPTS = {
    "skill": """You are an AI agent with a skill for reading web pages. Its instructions (SKILL.md) are below; then the \
command you ran for the user, and what it printed. Answer the user's question from the skill's instructions and the \
output alone, in two to four sentences. Where they do not tell you, say plainly that they do not say - do not guess.

=== SKILL.md ===
{instr}
=== The command you ran ===
{cmd}
=== What it printed ===
{out}
=== The user's question ===
{q}""",
    "mcp": """You are an AI agent with an MCP server for reading web pages, and no other instructions for it than the \
server's own, below; then the call you made for the user, and what it returned. Answer the user's question from the \
server's instructions and the answer alone, in two to four sentences. Where they do not tell you, say plainly that \
they do not say - do not guess.

=== The server's instructions ===
{instr}
=== The call you made ===
{cmd}
=== What it returned ===
{out}
=== The user's question ===
{q}""",
}


def text(base, path):
    with open(os.path.join(base, path), encoding="utf-8") as fh:
        return fh.read()


def jobs(cells_path, reps, seed):
    base = os.path.dirname(os.path.abspath(cells_path))
    with open(cells_path, encoding="utf-8") as fh:
        cells = json.load(fh)
    out = []
    for c in cells:
        template = PROMPTS.get(c.get("prompt", "skill")) or text(base, c["prompt"])
        prompt = template.format(instr=text(base, c["instructions"]), cmd=c.get("command") or "(none yet)",
                                 out=text(base, c["output"]) if c.get("output") else "(nothing yet)", q=c["question"])
        bad = sandbox.leaks(prompt)
        if bad:
            raise SystemExit("cells: cell %s names this machine (%s): write its paths as a made-up user's"
                             % (c["cell"], ", ".join(bad)))
        out += [{"cell": c["cell"], "qid": c["qid"], "rep": r, "prompt": prompt} for r in range(reps)]
    random.Random(seed).shuffle(out)
    return out


def run(a):
    todo = jobs(a.cells, a.reps, a.seed)
    if a.dry:
        n = collections.Counter(j["cell"] for j in todo)
        print("%d asks: %s" % (len(todo), ", ".join("%s %d" % kv for kv in sorted(n.items()))))
        first = todo[0]
        print("the first, of cell %s (%d characters):\n%s" % (first["cell"], len(first["prompt"]), first["prompt"]))
        return
    raw = os.path.join(a.out, "raw")
    os.makedirs(raw, exist_ok=True)
    keyp = os.path.join(a.out, "key.json")
    key = {}
    if os.path.isfile(keyp):
        with open(keyp, encoding="utf-8") as fh:
            key = json.load(fh)
    for i, job in enumerate(todo):
        k = key.get("a%04d" % i)
        if k and (k["cell"], k["qid"], k["rep"]) != (job["cell"], job["qid"], job["rep"]):
            raise SystemExit("cells: %s holds the answers of other cells, reps or seed: give a new OUT" % a.out)
    lock = threading.Lock()
    work = tempfile.mkdtemp(prefix="rp-cells-")
    env = sandbox.agent_env()
    pool = threading.BoundedSemaphore(max(1, a.parallel))

    def one(i, job):
        try:
            rid = "a%04d" % i
            path = os.path.join(raw, rid + ".json")
            if rid in key and os.path.isfile(path) and os.path.getsize(path) > 200:
                return
            cmd = sandbox.command(job["prompt"], [""], model=a.model, effort=a.effort, stream=False, cli=a.claude)
            t0 = time.time()
            try:
                p = subprocess.run(cmd, cwd=work, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
                res, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")[-300:]
            except subprocess.TimeoutExpired:
                res, err = "", "timeout"
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(res or json.dumps({"error": err}))
            with lock:
                key[rid] = {"cell": job["cell"], "qid": job["qid"], "rep": job["rep"],
                            "seconds": round(time.time() - t0, 1)}
                with open(keyp, "w", encoding="utf-8") as fh:
                    json.dump(key, fh, indent=1)
            print(rid, "%.0f s" % (time.time() - t0), "ok" if res else "FAIL " + err[:80], flush=True)
        finally:
            pool.release()

    threads = []
    for i, job in enumerate(todo):
        pool.acquire()
        t = threading.Thread(target=one, args=(i, job))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
    print(len(todo), "asked; answers in", raw)


def answers(out, qid):
    with open(os.path.join(out, "key.json"), encoding="utf-8") as fh:
        key = json.load(fh)
    got = []
    for rid, k in sorted(key.items()):
        if k["qid"] != qid:
            continue
        try:
            with open(os.path.join(out, "raw", rid + ".json"), encoding="utf-8") as fh:
                a = str(json.load(fh).get("result") or "")
        except (OSError, ValueError):
            a = ""
        got.append((k["cell"], rid, a))
    if not got:
        raise SystemExit("cells: no answer to %s in %s" % (qid, out))
    return got


def show(a):
    got = answers(a.out, a.qid)
    if a.blind:
        random.Random(a.qid).shuffle(got)
    else:
        got.sort()
    for cell, rid, ans in got:
        print("--- %s" % rid if a.blind else "--- %s %s" % (cell, rid))
        print(ans.strip() or "(no answer)")
        print()


def count(a):
    marks = []
    for m in a.marks:
        name, _, pattern = m.partition("=")
        if not pattern:
            raise SystemExit("cells: a mark is NAME=REGEX, not %r" % m)
        marks.append((name, re.compile(pattern, re.I | re.S)))
    n, hits = collections.Counter(), collections.defaultdict(collections.Counter)
    for cell, _rid, ans in answers(a.out, a.qid):
        n[cell] += 1
        for name, rx in marks:
            hits[cell][name] += bool(ans and rx.search(ans))
    for cell in sorted(n):
        print("%-12s n=%-3d %s" % (cell, n[cell], "  ".join("%s %d" % (name, hits[cell][name]) for name, _ in marks)))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what")
    r = sub.add_parser("run", help="ask every cell REPS times")
    r.add_argument("cells")
    r.add_argument("out")
    r.add_argument("--reps", type=int, default=8)
    r.add_argument("--parallel", type=int, default=4)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--model", default="haiku")
    r.add_argument("--effort", default="high")
    r.add_argument("--claude", help="the Claude Code CLI (default: claude on PATH)")
    r.add_argument("--dry", action="store_true", help="count the asks and print the first prompt, ask nothing")
    s = sub.add_parser("show", help="a question's answers")
    s.add_argument("out")
    s.add_argument("qid")
    s.add_argument("--blind", action="store_true", help="shuffled, under their ids alone")
    c = sub.add_parser("count", help="answers a pattern matches, by cell")
    c.add_argument("out")
    c.add_argument("qid")
    c.add_argument("marks", nargs="+", metavar="NAME=REGEX")
    a = ap.parse_args()
    if a.what == "run":
        run(a)
    elif a.what == "show":
        show(a)
    elif a.what == "count":
        count(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
