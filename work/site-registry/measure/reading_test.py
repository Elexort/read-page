# The agents' reading test by tokens: which canaries each tool's text holds. argv: TOOL
import json, os, re, subprocess, sys, concurrent.futures as cf
ROOT = os.path.abspath(__file__)
for _ in range(4): ROOT = os.path.dirname(ROOT)
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = json.load(open(os.path.join(S, "repo", "answers.json"), encoding="utf-8"))["tests"]
clean = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY") and not k.startswith("READ_PAGE_")}; clean["READ_PAGE_CACHE"] = os.path.join(S, "cache")
def one(t):
    p = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "scripts", "readpage.py"), "https://agentreadingtest.com/tasks/%s/" % t, "--json", "--deny-images"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=clean, timeout=150)
    m = json.loads(p.stdout.decode("utf-8")); f = (m.get("files") or {}).get("content"); s = open(f, encoding="utf-8").read() if f and os.path.exists(f) else ""
    return t, m, s
for t, m, s in cf.ThreadPoolExecutor(5).map(one, A):
    cs = A[t].get("canaries", []); print("%-20s %-10s %-12s %6d ch | %s" % (t, m.get("status"), (m.get("content") or {}).get("engine"), len(s), " ".join(("+" if c["token"] in s else "-") + c["token"][7:] + "(%s)" % c.get("points") for c in cs)))
