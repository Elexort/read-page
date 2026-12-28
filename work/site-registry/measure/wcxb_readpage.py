# read-page over the benchmark's saved HTML. argv: SPLIT OUT WORKERS [N SEED] ; each page is served as a local file, extraction alone, no request to its site
import concurrent.futures as cf, gzip, json, os, random, subprocess, sys, time
ROOT = os.path.abspath(__file__)
for _ in range(4): ROOT = os.path.dirname(ROOT)
SPLIT, OUT, WORKERS = sys.argv[1], sys.argv[2], int(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 0
REPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "repo")
RP = os.environ.get("PILOT_RP", os.path.join(ROOT, "scripts", "readpage.py")); PY = os.environ.get("PILOT_PY", sys.executable)
clean = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY") and not k.startswith("READ_PAGE_")}
clean["READ_PAGE_CACHE"] = os.path.join(OUT, "cache")
os.makedirs(os.path.join(OUT, "html"), exist_ok=True)
ids = sorted(f[:-8] for f in os.listdir(os.path.join(REPO, SPLIT, "html")) if f.endswith(".html.gz"))
if N: random.Random(int(sys.argv[5])).shuffle(ids); ids = ids[:N]
def one(i):
    h = os.path.join(OUT, "html", i + ".html")
    if not os.path.exists(h):
        with gzip.open(os.path.join(REPO, SPLIT, "html", i + ".html.gz")) as f, open(h, "wb") as g: g.write(f.read())
    t = time.time()
    try:
        p = subprocess.run([PY, "-X", "utf8", RP, h, "--json", "--deny-images", *os.environ.get("PILOT_FLAGS", "").split()], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=clean, timeout=150)
        m = json.loads(p.stdout.decode("utf-8"))
    except Exception as e: return i, {"err": repr(e)[:200], "s": time.time() - t}      # noqa: BLE001
    f = (m.get("files") or {}); c, g = f.get("content"), f.get("page"); rd = lambda x: open(x, encoding="utf-8").read() if x and os.path.exists(x) else ""
    return i, {"text": rd(c), "page": rd(g), "status": m.get("status"), "engine": (m.get("content") or {}).get("engine"), "tried": m.get("tiers_tried") or (m.get("content") or {}).get("tried"), "s": round(time.time() - t, 1)}
res = {}; t0 = time.time(); ex = cf.ThreadPoolExecutor(WORKERS); fs = [ex.submit(one, i) for i in ids]
for f in cf.as_completed(fs):
    i, r = f.result(); res[i] = r
json.dump(res, open(os.path.join(OUT, "res.json"), "w", encoding="utf-8"), ensure_ascii=False)
import collections
print("pages", len(res), "in %.0f s" % (time.time() - t0), collections.Counter(r.get("status") or r.get("err", "")[:60] for r in res.values()).most_common(6), collections.Counter(str(r.get("engine")).split(" +")[0] for r in res.values()).most_common(8))
