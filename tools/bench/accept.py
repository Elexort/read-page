"""The acceptance bench: the skill used the way SKILL.md tells an agent to, on the cases of cases.py (BENCH, the pages
it was tuned on, and HOLDOUT, pages no heuristic was tuned on). It reads live pages.

    python -X utf8 tools/bench/accept.py OUT [bench|holdout|all] [ID,ID...] [--script PATH]
    python -X utf8 tools/bench/accept.py --sum OUT

For each case:
- the first call is `readpage.py URL --allow-external` (every case is a public page);
- a status other than ok follows `advice:` (at most three runs);
- a case of `min_chars` (a page known by its kind alone, such as a Google Doc) is right when its status is ok and
  its text holds that many characters;
- when the fact is not in the printed block, the agent jumps by the outline (the last heading at or before the fact's
  line) with `--from`, then follows `next:` ("jump"); "seq" reads on in order instead; a fact only in page.md costs
  `--file page.md` first;
- every answer is held to the contract: stdout + stderr <= 9 980 bytes and 495 lines, LF only;
- the same command once more must come from the cache, and is timed;
- READ_PAGE_DEBUG=1 with a log folder a case (OUT/debug/ID), for a later look at its steps.

The reads run under this Python, from --script (default: the checkout's scripts/readpage.py; an installed copy's
scripts/readpage.py to bench what users have). The paid readers' keys are dropped from the environment of every read, by the skill's
READER_KEY_NAMES (tools/reader_keys.py); READ_PAGE_TEST_KEEP_KEYS=1 keeps them for a run that is to try the readers. OUT/results.jsonl gets a line a case, and a case already
there is skipped, so a run that stopped goes on; a case named on the command line runs again (its first read's time
and debug log stay the first run's).
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

sys.dont_write_bytecode = True               # no __pycache__ in tools/ for the sibling imported below
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.dirname(HERE))
import cases as CASES  # noqa: E402
import reader_keys  # noqa: E402

BUDGET_B, BUDGET_L = 9980, 495
MAX_WALK = 15
SCRIPT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts", "readpage.py")


def cases(which):
    out = []
    if which in ("bench", "all"):
        out += [dict(c, set="bench") for c in CASES.BENCH]
    if which in ("holdout", "all"):
        out += [dict(c, set="holdout") for c in CASES.HOLDOUT]
    return out


def call(url, flags, env):
    t = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, url] + flags, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, env=env, timeout=300)
    except subprocess.TimeoutExpired:
        return {"rc": -9, "wall": round(time.perf_counter() - t, 2), "text": "", "bytes": 0, "lines": 0, "cr": False,
                "err": "KILLED at 300 s", "flags": flags}
    both = p.stdout + p.stderr
    n = both.count(b"\n") + (0 if not both or both.endswith(b"\n") else 1)
    return {"rc": p.returncode, "wall": round(time.perf_counter() - t, 2), "text": p.stdout.decode("utf-8", "replace"),
            "bytes": len(both), "lines": n, "cr": b"\r" in both, "err": p.stderr.decode("utf-8", "replace")[:300],
            "flags": flags}


def parse(text):
    rows = text.split("\n")
    m = re.match(r"read-page · (\w+)", rows[0] if rows else "")
    a = {"status": m.group(1) if m else None, "first": rows[0][:200] if rows else ""}
    d = re.search(r"^files: (.+?) \((.*)\)$", text, re.M)
    a["dir"] = d.group(1) if d else None
    a["advice"] = (re.search(r"^advice: (.*)$", text, re.M) or [None, None])[1]
    a["reason"] = (re.search(r"^reason: (.*)$", text, re.M) or [None, None])[1]
    a["outline"] = []
    if "outline (line, heading):" in rows:
        i = rows.index("outline (line, heading):") + 1
        while i < len(rows) and not rows[i].startswith("── "):
            mm = re.match(r"^\s*(\d+) (.*)$", rows[i])
            if mm:
                a["outline"].append((int(mm.group(1)), mm.group(2)[:60]))
            i += 1
    # the line above the text: `from line N of T`, or `lines A-B of T` and `all N lines` (older answers)
    w = re.search(r"^── (\S+): (?:from line (\d+) of (\d+)|lines (\d+)-(\d+) of (\d+)|all (\d+) lines) ──$", text,
                  re.M)
    nx = re.search(r"^── next: line (\d+) of (\d+)", text, re.M)
    a["next"] = int(nx.group(1)) if nx else None
    a["view"] = w.group(1) if w else None
    if not w:
        a["window"] = None
    elif w.group(2):
        a["window"] = (int(w.group(2)), (a["next"] - 1) if a["next"] else int(w.group(3)))
    elif w.group(4):
        a["window"] = (int(w.group(4)), int(w.group(5)))
    else:
        a["window"] = (1, int(w.group(7)))
    a["body"] = text[w.end():] if w else ""
    return a


MD_LINK = re.compile(r"!?\[([^\]]*)\]\((?:[^()]|\([^)]*\))*\)")       # a title after the address too


def plain(s):
    """The words a reader sees: a link's text without its address, no code ticks or emphasis (the facts were taken
    from a browser's innerText, the text is Markdown)."""
    return re.sub(r"[ \t]+", " ", MD_LINK.sub(r"\1", s).replace("`", "").replace("*", ""))


def holds(body, needles):
    flat = re.sub(r"\s+", " ", plain(body))
    return any(n in body or n in flat for n in needles)


def line_of(path, needles):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = [plain(s) for s in fh.read().split("\n")]
    except (OSError, TypeError):
        return None
    for i, s in enumerate(lines, 1):
        if any(n in s for n in needles):
            return i
    flat = [re.sub(r"\s+", " ", s) for s in lines]          # a needle across a split long line
    for i in range(len(flat) - 1):
        if any(n in flat[i] + " " + flat[i + 1] for n in needles):
            return i + 1
    return None


def walk(url, flags, env, view, first, target, needles, jump):
    """Calls after `first` until the needle is printed: a jump by the outline, or reading on."""
    calls, a, log = 0, first, []
    start = a["next"]
    if jump and a["outline"]:
        before = [n for n, _t in a["outline"] if n <= target]
        if before and (start is None or before[-1] > start):
            start = before[-1]
    while start and calls < MAX_WALK:
        r = call(url, flags + ["--from", str(start), "--file", view], env)
        calls += 1
        a = parse(r["text"])
        log.append({"from": start, "bytes": r["bytes"], "lines": r["lines"], "cr": r["cr"], "wall": r["wall"]})
        if holds(a["body"], needles):
            return calls, True, log
        start = a["next"]
    return calls, False, log


def follow(advice, status, tried):
    adv = advice or ""
    for flag in ("--alternate", "--force-external", "--download"):
        if flag in adv and flag not in tried:
            return flag
    if status == "empty" and "--alternate" not in tried:
        return "--alternate"
    if status == "too_large" and "--download" not in tried:
        return "--download"
    if status == "error" and "retry" not in tried:
        return "retry"
    return None


def one(c, outdir):
    env = dict(os.environ, READ_PAGE_CACHE=os.path.join(outdir, "cache"), READ_PAGE_DEBUG="1",
               READ_PAGE_DEBUG_DIR=os.path.join(outdir, "debug", c["id"]), PYTHONDONTWRITEBYTECODE="1")
    reader_keys.drop(env, SCRIPT)              # the bench spends none of the user's credits (the names of the script it reads)
    url, needles = c["url"], c.get("any") or []
    flags, runs = ["--allow-external"], []
    r = call(url, flags, env)
    runs.append(r)
    a = parse(r["text"])
    tried = []
    for _ in range(2):
        if a["status"] in ("ok", "media_only", "login_required", "not_found"):
            break
        nxt = follow(a["advice"], a["status"], tried)
        if not nxt:
            break
        tried.append(nxt)
        if nxt != "retry":
            flags = flags + [nxt]
        r = call(url, flags, env)
        runs.append(r)
        a = parse(r["text"])
    first = a
    row = {"id": c["id"], "set": c["set"], "url": url, "status": a["status"], "flags": flags[1:], "runs": len(runs),
           "head": a["first"], "advice": a["advice"], "reason": a["reason"], "dir": a["dir"],
           "walls": [x["wall"] for x in runs], "rcs": [x["rc"] for x in runs],
           "bytes": [x["bytes"] for x in runs], "lines": [x["lines"] for x in runs], "cr": any(x["cr"] for x in runs),
           "errs": [x["err"][:160] for x in runs if x["err"]]}
    files = {}
    if a["dir"] and os.path.isfile(os.path.join(a["dir"], "manifest.json")):
        try:
            with open(os.path.join(a["dir"], "manifest.json"), encoding="utf-8") as fh:
                m = json.load(fh)
            cont = m.get("content") or {}
            row.update(engine=cont.get("engine"), cover=cont.get("cover"), chars=cont.get("chars"),
                       tried=(m.get("chain") or {}).get("tried"), skipped=(m.get("chain") or {}).get("skipped"),
                       signals={k: v for k, v in (m.get("signals") or {}).items()
                                if k in ("fragment", "partial", "status_reason", "browser_blocked", "browser_inside")})
            files = m.get("files") or {}
        except (OSError, ValueError):
            pass
    if c.get("min_chars"):
        # a page known by its kind alone (a Google Doc of whatever text): read as ok, and not a stub
        row["ok"] = a["status"] == "ok" and (row.get("chars") or 0) >= c["min_chars"]
        row.update(calls_jump=len(runs), calls_seq=len(runs),
                   where="size %s chars, floor %d" % (row.get("chars"), c["min_chars"]))
    elif c.get("verdict"):
        # an honest status is right; so is the page itself, if some tier got through (a wall's case)
        got = a["status"] == "ok" and bool(needles) and any(
            line_of(files.get(k), needles) for k in ("content", "page") if files.get(k))
        row["ok"] = a["status"] in c["verdict"] or got
        row.update(calls_jump=len(runs), calls_seq=len(runs), where="verdict" + (" (the page itself)" if got else ""))
    else:
        in_window = holds(a["body"], needles) if needles else bool(a["body"].strip())
        cpath, ppath = files.get("content"), files.get("page")
        lc = line_of(cpath, needles) if cpath and needles else None
        lp = line_of(ppath, needles) if ppath and needles else None
        row.update(in_window=in_window, line_content=lc, line_page=lp)
        if in_window:
            row.update(ok=True, where="first answer", calls_jump=len(runs), calls_seq=len(runs))
        elif lc and a["view"] == "content.md":
            j, okj, logj = walk(url, flags, env, "content.md", first, lc, needles, True)
            s, _oks, _logs = walk(url, flags, env, "content.md", first, lc, needles, False)
            row.update(ok=okj, where="content.md line %d" % lc, calls_jump=len(runs) + j, calls_seq=len(runs) + s,
                       walk=logj)
        elif lp:
            r2 = call(url, flags + ["--file", "page.md"], env)
            p2 = parse(r2["text"])
            extra = [{"file": "page.md", "bytes": r2["bytes"], "lines": r2["lines"], "cr": r2["cr"], "wall": r2["wall"]}]
            if holds(p2["body"], needles):
                row.update(ok=True, where="page.md first answer", calls_jump=len(runs) + 1, calls_seq=len(runs) + 1,
                           walk=extra)
            else:
                j, okj, logj = walk(url, flags, env, "page.md", p2, lp, needles, True)
                s, _oks, _logs = walk(url, flags, env, "page.md", p2, lp, needles, False)
                row.update(ok=okj, where="page.md line %d" % lp, calls_jump=len(runs) + 1 + j,
                           calls_seq=len(runs) + 1 + s, walk=extra + logj)
        else:
            row.update(ok=False, where="nowhere", calls_jump=len(runs), calls_seq=len(runs))
    for w in row.get("walk") or []:
        row["bytes"].append(w["bytes"])
        row["lines"].append(w["lines"])
        row["cr"] = row["cr"] or w["cr"]
    # the same command again: the answer must come from the cache
    again = call(url, flags, env)
    ah = parse(again["text"])
    row.update(cache_wall=again["wall"], cache_head=ah["first"], cache_hit="from cache" in ah["first"])
    return row


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100.0 * (len(v) - 1))))] if v else float("nan")


def summary(outdir):
    rows = {}
    with open(os.path.join(outdir, "results.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            rows[r["id"]] = r
    for s in ("bench", "holdout"):
        rs = [r for r in rows.values() if r["set"] == s]
        if not rs:
            continue
        sized = [r for r in rs if str(r.get("where") or "").startswith("size")]
        facts = [r for r in rs if r.get("where") != "verdict" and r not in sized]
        print("== %s: %d cases, %d right (%d facts, %d verdicts, %d by size)" % (
            s, len(rs), sum(bool(r["ok"]) for r in rs), len(facts), len(rs) - len(facts) - len(sized), len(sized)))
        for r in sorted(rs, key=lambda r: r["id"]):
            print("   %-4s %-20s %-14s %-24s jump %s seq %s  %5.1f s  cache %4.2f s%s  %s" % (
                "OK" if r["ok"] else "MISS", r["id"][:20], r["status"], (r.get("where") or "")[:24], r["calls_jump"],
                r["calls_seq"], sum(r["walls"]), r["cache_wall"], "" if r["cache_hit"] else " (no hit)",
                " ".join(r["flags"])))
        fq = [r for r in facts if r["ok"]]
        if fq:
            print("   calls per question (facts found): jump %.2f, seq %.2f; all facts %.2f" % (
                statistics.mean(r["calls_jump"] for r in fq), statistics.mean(r["calls_seq"] for r in fq),
                statistics.mean(r["calls_jump"] for r in facts)))
        ws = [sum(r["walls"]) for r in rs]
        print("   time per case p50 %.1f p90 %.1f max %.1f s" % (q(ws, 50), q(ws, 90), max(ws)))
    allr = list(rows.values())
    b = [x for r in allr for x in r["bytes"]]
    n = [x for r in allr for x in r["lines"]]
    print("== contract over %d answers: max %d bytes (limit %d), max %d lines (limit %d), CR in %d cases, rc %s" % (
        len(b), max(b), BUDGET_B, max(n), BUDGET_L, sum(r["cr"] for r in allr),
        sorted({x for r in allr for x in r["rcs"]})))
    over = [(r["id"], x) for r in allr for x in r["bytes"] if x > BUDGET_B]
    if over:
        print("   OVER BUDGET:", over)
    cw = [r["cache_wall"] for r in allr if r["cache_hit"]]
    print("== cache: %d of %d repeated calls from the cache; p50 %.2f p90 %.2f max %.2f s" % (
        len(cw), len(allr), q(cw, 50), q(cw, 90), max(cw) if cw else 0))
    errs = [(r["id"], r["status"], r.get("reason")) for r in allr if r["status"] == "error"]
    print("== error statuses: %d %s" % (len(errs), errs))


def main():
    global SCRIPT
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="the run's folder: results.jsonl, the cache, the debug logs")
    ap.add_argument("which", nargs="?", default="all", choices=("bench", "holdout", "all"))
    ap.add_argument("ids", nargs="?", help="only these cases, comma-separated (run again if already done)")
    ap.add_argument("--script", default=SCRIPT, help="the readpage.py to bench (default: this checkout's)")
    ap.add_argument("--sum", action="store_true", help="print the summary of OUT's results and stop")
    a = ap.parse_args()
    if a.sum:
        summary(a.out)
        return
    SCRIPT = os.path.abspath(a.script)
    if not os.path.isfile(SCRIPT):
        sys.exit("accept: no %s" % SCRIPT)
    outdir = os.path.abspath(a.out)
    os.makedirs(outdir, exist_ok=True)
    want = set(a.ids.split(",")) if a.ids else None
    todo = cases(a.which)
    if want and not want <= {c["id"] for c in todo}:
        sys.exit("accept: no case %s in %s" % (", ".join(sorted(want - {c["id"] for c in todo})), a.which))
    done = {}
    res = os.path.join(outdir, "results.jsonl")
    if os.path.exists(res):
        with open(res, encoding="utf-8") as fh:
            done = {r["id"]: r for r in (json.loads(line) for line in fh)}
    print("benching %s, %d cases" % (SCRIPT, len(want) if want else len([c for c in todo if c["id"] not in done])),
          flush=True)
    for c in todo:
        if (want and c["id"] not in want) or (not want and c["id"] in done):
            continue
        old = done.get(c["id"])
        if not old:
            shutil.rmtree(os.path.join(outdir, "debug", c["id"]), ignore_errors=True)
        row = one(c, outdir)
        if old:
            # scored again: the first read's time and debug log stay the first run's, since this run may have been
            # answered from the cache
            row.update(walls=old["walls"], rescored=True)
        with open(res, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print("%-4s %-20s %-14s %-22s jump %s seq %s %5.1f s  cache %.2f s" % (
            "OK" if row["ok"] else "MISS", c["id"][:20], row["status"], (row.get("where") or "")[:22],
            row["calls_jump"], row["calls_seq"], sum(row["walls"]), row["cache_wall"]), flush=True)


if __name__ == "__main__":
    main()
