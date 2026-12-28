# The project's own check pages with a fact each: whose text holds the fact. argv: OUT TOOL WORKERS
import json, os, subprocess, sys, time, threading, concurrent.futures as cf
ROOT = os.path.abspath(__file__)
for _ in range(4): ROOT = os.path.dirname(ROOT)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, TOOL, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); B = os.path.join(ROOT, "tools", "bench"); sys.dont_write_bytecode = True
sys.path[:0] = [B, os.path.dirname(B)]; import accept, cases                       # noqa: E402,E401
CS = [dict(c, set=s) for s, cs in (("bench", cases.BENCH), ("holdout", cases.HOLDOUT)) for c in cs if c.get("any") and c["id"] not in ("v_login",)]
av = sys.argv; sys.argv = ["q", OUT, os.path.join(HERE, "..", "scrape-evals-src", "hf", "1-0-0.csv"), "0", "1", "none", "1"]; src = open(os.path.join(HERE, "live.py"), encoding="utf-8").read().split("\nlock = threading.Lock()")[0]
g = {"__name__": "q", "__file__": os.path.join(HERE, "live.py")}; exec(compile(src, "live.py", "exec"), g); sys.argv = av
def one(c):
    t = time.time()
    try: s, n = g["FN"][TOOL](c["url"])
    except BaseException as e: s, n = "", repr(e)[:120]                             # noqa: BLE001
    return c, bool(accept.holds(s or "", c["any"])), len(s or ""), n, time.time() - t
R = list(cf.ThreadPoolExecutor(W).map(one, CS)); os.makedirs(OUT, exist_ok=True)
json.dump([dict(id=c["id"], set=c["set"], ok=o, chars=k, note=n, s=round(t, 1)) for c, o, k, n, t in R], open(os.path.join(OUT, "bench-%s.json" % TOOL), "w", encoding="utf-8"), ensure_ascii=False)
print("%-12s holds the fact on %d of %d | tuned-on %d/%d, held-out %d/%d | not: %s" % (TOOL, sum(r[1] for r in R), len(R), sum(r[1] for r in R if r[0]["set"] == "bench"), sum(r[0]["set"] == "bench" for r in R), sum(r[1] for r in R if r[0]["set"] == "holdout"), sum(r[0]["set"] == "holdout" for r in R), " ".join(r[0]["id"] for r in R if not r[1]))); sys.stdout.flush(); os._exit(0)
