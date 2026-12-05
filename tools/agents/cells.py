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
ids back; OUT/run.log the CLI's version and the names of the variables the asks' environment leaves out, and a
first short ask shows that the CLI answers in it, or the run stops. A run that stopped goes on where it stopped, given
the same cells, REPS and seed. `show` prints a question's answers by cell, or with --blind
in a shuffled order under their ids alone, to be judged before the key is read. `count` counts, by cell, the answers
a pattern matches (case-insensitive): a first sorting, to be checked by reading the answers it counts.

An ask that failed (the CLI's error result, a usage limit or an API error among them, or no answer at all) is no
answer: `run` prints FAIL for it and asks it again when it goes on, `show` and `count` leave it out and say how many
of a cell failed (`n=<answers> failed=<asks that failed>`).
"""
import argparse
import collections
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

sys.dont_write_bytecode = True               # no __pycache__ in tools/ for the sibling imported below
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


def answer_of(raw):
    """(the answer, why there is none): a `claude -p --output-format json` result is an answer when it is not an
    error and holds a text; an error result (a usage limit, an API error) carries its message in `result` too."""
    try:
        r = json.loads(raw)
    except ValueError:
        return "", "no JSON result"
    if not isinstance(r, dict):
        return "", "no JSON result"
    if r.get("error"):
        return "", "the ask failed: %s" % str(r["error"])[:120]
    if r.get("is_error") or r.get("subtype", "success") != "success":
        return "", "an error result: %s" % str(r.get("result") or r.get("subtype"))[:120]
    text = r.get("result")
    if not isinstance(text, str) or not text.strip():
        return "", "no answer in the result"
    return text, ""


def answered(path):
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8", errors="replace") as fh:
        return bool(answer_of(fh.read())[0])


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
    left = 0
    for i, job in enumerate(todo):
        rid = "a%04d" % i
        k = key.get(rid)
        if k and (k["cell"], k["qid"], k["rep"]) != (job["cell"], job["qid"], job["rep"]):
            raise SystemExit("cells: %s holds the answers of other cells, reps or seed: give a new OUT" % a.out)
        left += not answered(os.path.join(raw, rid + ".json"))
    if not left:
        print(len(todo), "asked and answered already; answers in", raw)
        return
    sandbox.log_start(a.out, a.claude, a.model)
    lock = threading.Lock()
    work = tempfile.mkdtemp(prefix="rp-cells-")
    env = sandbox.agent_env()
    pool = threading.BoundedSemaphore(max(1, a.parallel))

    def one(i, job):
        try:
            rid = "a%04d" % i
            path = os.path.join(raw, rid + ".json")
            if rid in key and answered(path):
                return                            # answered already; a failed ask is asked again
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
            why = answer_of(res)[1] if res else "no output: %s" % err[:80]
            print(rid, "%.0f s" % (time.time() - t0), "FAIL " + why if why else "ok", flush=True)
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
    shutil.rmtree(work, ignore_errors=True)
    print(len(todo), "asked; answers in", raw)


def answers(out, qid):
    """([(cell, id, answer)], {cell: [ids of the asks that failed]}) of a question."""
    with open(os.path.join(out, "key.json"), encoding="utf-8") as fh:
        key = json.load(fh)
    got, failed = [], collections.defaultdict(list)
    for rid, k in sorted(key.items()):
        if k["qid"] != qid:
            continue
        try:
            with open(os.path.join(out, "raw", rid + ".json"), encoding="utf-8", errors="replace") as fh:
                a = answer_of(fh.read())[0]
        except OSError:
            a = ""
        if a:
            got.append((k["cell"], rid, a))
        else:
            failed[k["cell"]].append(rid)
    if not got and not failed:
        raise SystemExit("cells: no ask of %s in %s" % (qid, out))
    return got, failed


def show(a):
    got, failed = answers(a.out, a.qid)
    if a.blind:
        random.Random(a.qid).shuffle(got)
    else:
        got.sort()
    for cell, rid, ans in got:
        print("--- %s" % rid if a.blind else "--- %s %s" % (cell, rid))
        print(ans.strip())
        print()
    n = sum(len(v) for v in failed.values())
    if n:
        print("failed asks, left out: %d%s" % (n, "" if a.blind else " (%s)" % "; ".join(
            "%s: %s" % (cell, " ".join(ids)) for cell, ids in sorted(failed.items()))))


def count(a):
    marks = []
    for m in a.marks:
        name, _, pattern = m.partition("=")
        if not pattern:
            raise SystemExit("cells: a mark is NAME=REGEX, not %r" % m)
        marks.append((name, re.compile(pattern, re.I | re.S)))
    n, hits = collections.Counter(), collections.defaultdict(collections.Counter)
    got, failed = answers(a.out, a.qid)
    for cell, _rid, ans in got:
        n[cell] += 1
        for name, rx in marks:
            hits[cell][name] += bool(rx.search(ans))
    for cell in sorted(set(n) | set(failed)):
        print("%-12s n=%-3d failed=%-2d %s" % (cell, n[cell], len(failed.get(cell, [])),
                                             "  ".join("%s %d" % (name, hits[cell][name]) for name, _ in marks)))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw = argparse.RawDescriptionHelpFormatter
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=raw)
    sub = ap.add_subparsers(dest="what")
    r = sub.add_parser("run", help="ask every cell REPS times", description=__doc__, formatter_class=raw)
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
