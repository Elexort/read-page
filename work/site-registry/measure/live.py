# Core text of public pages, by tool. argv: OUT CSV N SEED tools(comma) WORKERS ; the pages: a random sample of firecrawl/scrape-content-dataset-v1 (MIT)
import concurrent.futures as cf, csv, json, os, random, subprocess, sys, tempfile, threading, time
ROOT = os.path.abspath(__file__)
for _ in range(4): ROOT = os.path.dirname(ROOT)
OUT, CSV, N, SEED, TOOLS, WORKERS = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(","), int(sys.argv[6])
HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**8)
rows = [r for r in csv.DictReader(open(CSV, encoding="utf-8", newline="")) if not (r["error"] or "").strip() and len((r["truth_text"] or "").split()) >= 30]
random.Random(SEED).shuffle(rows); rows = rows[:N]
RP = os.environ.get("PILOT_RP", os.path.join(ROOT, "scripts", "readpage.py"))
PY = os.environ.get("PILOT_PY", sys.executable)
FCL = os.path.join(HERE, "..", "fcl", "root", "bin", "firecrawl-local.exe")
clean = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY") and not k.startswith("READ_PAGE_")}

def readpage(url, *flags):
    env = dict(clean, READ_PAGE_CACHE=os.path.join(OUT, "rp-cache" + ("-x" if flags else "")))
    p = subprocess.run([PY, "-X", "utf8", RP, url, "--json", "--deny-images", *flags], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=150)
    m = json.loads(p.stdout.decode("utf-8"))
    f = (m.get("files") or {}).get("content")
    text = open(f, encoding="utf-8").read() if f and os.path.exists(f) else ""
    return text, "%s %s" % (m.get("status"), (m.get("content") or {}).get("engine"))
def t_readpage(url): return readpage(url)
def t_readpage_x(url): return readpage(url, "--allow-external")
def t_fcl_x(url): return t_fcl(url, "auto")
def t_fcl(url, cloud="off"):
    env = dict(clean, FIRECRAWL_CLOUD=cloud, FIRECRAWL_LOCAL_HOME=os.path.join(OUT, "fcl-home"), FIRECRAWL_NO_TELEMETRY="1")
    p = subprocess.run([FCL, "scrape", url, "--markdown"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=120)
    return p.stdout.decode("utf-8", "replace"), "rc %d %s" % (p.returncode, p.stderr.decode("utf-8", "replace")[-120:].strip())
_py = {}
def lib(name):
    def f(url):
        if "pilot" not in _py:
            import importlib.util
            src = open(os.path.join(HERE, "tools.py"), encoding="utf-8").read().split("\nFN = ")[0].replace("import accept, cases", "accept = cases = None #").replace("CASES = [", "CASES = [] #")
            g = {"__name__": "pilot", "__file__": os.path.join(HERE, "tools.py")}; av = sys.argv; sys.argv = ["", OUT, ""]
            exec(compile(src, "tools.py", "exec"), g); sys.argv = av; _py["pilot"] = g
        return _py["pilot"]["t_" + name](url), ""
    return f
FN = dict(readpage=t_readpage, readpage_x=t_readpage_x, fcl=t_fcl, fcl_x=t_fcl_x, **{n: lib(n) for n in ("plain", "trafilatura", "mcpfetch", "markitdown", "defuddle", "jina")})
lock = threading.Lock()
def one(tool, r):
    t, text, note = time.time(), "", ""
    try: text, note = FN[tool](r["url"]); text = text or ""
    except BaseException as e: note = ("%s: %s" % (type(e).__name__, e))[:200]      # noqa: BLE001
    d = os.path.join(OUT, "text", tool); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, r["id"] + ".md"), "w", encoding="utf-8", errors="replace").write(text)
    with lock, open(os.path.join(OUT, "rows.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"tool": tool, "id": r["id"], "url": r["url"], "chars": len(text), "s": round(time.time() - t, 1), "note": note}, ensure_ascii=False) + "\n")
os.makedirs(OUT, exist_ok=True); done = set()
try: done = {(x["tool"], x["id"]) for x in map(json.loads, open(os.path.join(OUT, "rows.jsonl"), encoding="utf-8"))}
except OSError: pass
jobs = [(t, r) for r in rows for t in TOOLS if (t, r["id"]) not in done]
ex = cf.ThreadPoolExecutor(WORKERS); t0 = time.time(); fs = [ex.submit(one, t, r) for t, r in jobs]
cf.wait(fs, timeout=float(os.environ.get("PILOT_S", "600")))
print(",".join(TOOLS), "| pages", len(rows), "jobs", len(jobs), "done", sum(f.done() for f in fs), "in %.0f s" % (time.time() - t0)); sys.stdout.flush(); os._exit(0)
