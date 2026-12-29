"""Asks again the catalogues that failed (Zenodo's limit of requests), one at a time. python -I -X utf8 collect_again.py O log..."""
import hashlib, json, os, re, runpy, sys, time
O, logs = sys.argv[1], sys.argv[2:]
here = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["collect.py", O]
c = runpy.run_path(os.path.join(here, "collect.py"))
todo = [m for f in logs for m in re.findall(r"(?m)^(\w+) (\S+): catalogue failed", open(f, encoding="utf8").read())]
for kind, src in todo:
    p = os.path.join(O, "pool", kind + ".json"); have = json.load(open(p, encoding="utf8"))
    if any(x["src"] == src for x in have):
        continue
    for t in range(4):
        time.sleep(4 + 15 * t)
        log, got = c["one"](kind, src)
        if "catalogue failed" not in log[0]:
            break
    print("\n".join(log), flush=True)
    seen = {hashlib.sha1(open(x["path"], "rb").read()).hexdigest() for x in have}
    have += [g for g in got if hashlib.sha1(open(g["path"], "rb").read()).hexdigest() not in seen]
    json.dump(have, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)
