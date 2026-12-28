# One fact a page: which single tool's text holds it. argv: OUT, tools (comma) ; the pages and facts are the project's acceptance bench.
import asyncio, concurrent.futures as cf, json, os, re, shutil, subprocess, sys, threading, time, urllib.parse, urllib.request
OUT, TOOLS = sys.argv[1], sys.argv[2].split(",")
BENCH = os.path.join(ROOT, "tools", "bench")
sys.dont_write_bytecode = True
sys.path[:0] = [BENCH, os.path.dirname(BENCH)]
import accept, cases                                              # noqa: E402
ROOT = os.path.abspath(__file__)
for _ in range(4): ROOT = os.path.dirname(ROOT)
CASES = [dict(c, set=s) for s, cs in (("bench", cases.BENCH), ("holdout", cases.HOLDOUT)) for c in cs if c.get("any") and c["id"] != "v_login"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"

def t_plain(url):
    import html2text, requests
    r = requests.get(url.split("#")[0], headers={"User-Agent": UA, "Accept-Language": "en"}, timeout=30)
    if "html" not in r.headers.get("content-type", ""):
        return r.text if "text" in r.headers.get("content-type", "") else ""
    h = html2text.HTML2Text(); h.body_width = 0
    return h.handle(r.text)

def t_trafilatura(url):
    import trafilatura
    d = trafilatura.fetch_url(url)
    return (trafilatura.extract(d, url=url, output_format="markdown", include_tables=True, include_links=True) if d else "") or ""

def t_mcpfetch(url):
    from mcp_server_fetch import server as f
    async def go():
        await f.check_may_autonomously_fetch_url(url, f.DEFAULT_USER_AGENT_AUTONOMOUS)
        return (await f.fetch_url(url, f.DEFAULT_USER_AGENT_AUTONOMOUS))[0]
    return asyncio.run(go())

def t_markitdown(url):
    from markitdown import MarkItDown
    import requests
    s = requests.Session(); s.headers.update({"User-Agent": UA, "Accept": "text/markdown, text/html;q=0.9, text/plain;q=0.8, */*;q=0.1"})
    get = s.request
    s.request = lambda m, u, **k: get(m, u, **dict(k, timeout=30))
    return MarkItDown(requests_session=s).convert(url).text_content or ""

def t_defuddle(url):
    exe = None
    js = os.path.expanduser("~/.read-page/npm/node_modules/defuddle/dist/cli.js")
    p = subprocess.run(["node", js, "parse", url, "--markdown"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=70)
    if p.returncode and not p.stdout:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[-200:])
    return p.stdout.decode("utf-8", "replace")

_gate, _last = threading.Lock(), [0.0]
def t_jina(url):
    with _gate:
        time.sleep(max(0, _last[0] + 3.3 - time.time())); _last[0] = time.time()
    q = urllib.request.Request("https://r.jina.ai/" + urllib.parse.quote(url, safe=":/?&=#%@+,;~!$'()*"), headers={"User-Agent": "curl/8.9", "Accept": "text/plain"})
    try:
        with urllib.request.urlopen(q, timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %d %s" % (e.code, e.read()[:160].decode("utf-8", "replace")))

FN = {k[2:]: v for k, v in list(globals().items()) if k.startswith("t_")}
def one(tool, c):
    t, text, err = time.time(), "", ""
    try:
        text = FN[tool](c["url"]) or ""
    except BaseException as e:                                     # noqa: BLE001
        err = ("%s: %s" % (type(e).__name__, e))[:200]
    row = {"tool": tool, "id": c["id"], "set": c["set"], "fact": accept.holds(text, c["any"]), "words": len(text.split()), "chars": len(text), "s": round(time.time() - t, 1), "err": err}
    d = os.path.join(OUT, tool); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, c["id"] + ".md"), "w", encoding="utf-8", errors="replace") as fh: fh.write(text)
    with lock, open(os.path.join(OUT, "rows.jsonl"), "a", encoding="utf-8") as fh: fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row
lock = threading.Lock()
os.makedirs(OUT, exist_ok=True)
done = set()
try: done = {(r["tool"], r["id"]) for r in map(json.loads, open(os.path.join(OUT, "rows.jsonl"), encoding="utf-8"))}
except OSError: pass
jobs = [(t, c) for c in CASES for t in TOOLS if (t, c["id"]) not in done]
ex = cf.ThreadPoolExecutor(10); t0 = time.time()
fs = [ex.submit(one, t, c) for t, c in jobs]
cf.wait(fs, timeout=float(os.environ.get("PILOT_S", "270")))
print("pages", len(CASES), "jobs", len(jobs), "done", sum(f.done() for f in fs), "in %.0f s" % (time.time() - t0)); sys.stdout.flush(); os._exit(0)
