# Firecrawl Local over the same HTML, served on 127.0.0.1; its own cleaning, no browser, no cloud. argv: OUT
import functools, http.server, json, os, subprocess, sys, threading, time
OUT = sys.argv[1]; H = os.path.join(OUT, "html"); HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(os.path.dirname(os.path.dirname(HERE)), "fcl", "root", "bin", "firecrawl-local.exe")
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {".html": "text/html"}
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=H)); threading.Thread(target=srv.serve_forever, daemon=True).start()
ids = sorted(f[:-5] for f in os.listdir(H)); env = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY")}; env.update(FIRECRAWL_CLOUD="off", FIRECRAWL_LOCAL_HOME=os.path.join(OUT, "fcl-home"), FIRECRAWL_LOCAL_BROWSER="never")
P, t, raw = {}, time.time(), []
for k in range(0, len(ids), 64):
    part = ids[k:k + 64]; p = subprocess.run([F, "scrape", "-c", "8", *["http://127.0.0.1:%d/%s.html" % (srv.server_port, i) for i in part]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=170)
    s = p.stdout.decode("utf-8", "replace"); d = json.JSONDecoder(); i = 0; got = []
    while i < len(s):
        while i < len(s) and s[i] in " \r\n\t": i += 1
        if i >= len(s): break
        o, i = d.raw_decode(s, i); got += o if isinstance(o, list) else [o]
    if k == 0: print("shape:", json.dumps(got[0], ensure_ascii=False)[:300], "| err:", p.stderr.decode("utf-8", "replace")[-200:])
    for n, o in enumerate(got):
        x = o.get("data", o) if isinstance(o, dict) else {}; m = x.get("metadata") or {}; u = m.get("sourceURL") or m.get("url") or x.get("url") or ""; key = u.rsplit("/", 1)[-1][:-5] if u.endswith(".html") else part[n]
        P[key] = x.get("markdown") or ""
json.dump({i: P.get(i, "") for i in ids}, open(os.path.join(OUT, "fcl.json"), "w", encoding="utf-8"), ensure_ascii=False); print("firecrawl-local", len(P), "empty", sum(not P.get(i, "").strip() for i in ids), "%.0f s" % (time.time() - t)); sys.stdout.flush(); os._exit(0)
