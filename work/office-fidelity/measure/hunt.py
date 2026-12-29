"""The pool had 1 docx with comments or tracked changes of the 4 wanted: more docx of the same catalogues, only those with them kept (10 at most). python -I -X utf8 hunt.py O"""
import hashlib, json, os, random, runpy, sys, time
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.argv = ["collect.py", O]
c = runpy.run_path(os.path.join(here, "collect.py")); import truth
rng = random.Random("20261229-hunt"); cand = []
for q in ("draft", "revised manuscript", "deliverable report", "guidelines", "review comments", "protocol"):
    try:
        z = c["js"]("https://zenodo.org/api/records?q=%s&file_type=docx&size=25&sort=bestmatch" % c["urllib"].parse.quote(q))
    except Exception as e:
        print(q, e); time.sleep(20); continue
    for h in z["hits"]["hits"]:
        u = [x["links"]["self"] for x in h["files"] if x["key"].lower().endswith(".docx") and 8000 < x["size"] < 3000000]
        if u:
            cand.append((u, "zenodo:%s" % h["id"], (h["metadata"].get("license") or {}).get("id", ""), h["metadata"]["title"], h["metadata"].get("language") or "", "hunt-zen"))
    time.sleep(3)
for s in ("uk", "ca", "fr", "hdx"):
    try:
        cand += [x + ("hunt-" + s,) for x in c["SOURCES"][s]("docx")]
    except Exception as e:
        print(s, e)
rng.shuffle(cand); print(len(cand), "candidates", flush=True); got = []; n = [0]


def one(x):
    urls, pub, lic, title, lang, src = x; url = rng.choice(sorted(urls)); n[0] += 1
    if len(got) >= 10 or not url.startswith("http"):
        return
    i = "docx-%s-%s" % (src, hashlib.sha1(url.encode()).hexdigest()[:6]); d = os.path.join(O, "pool", "docx", i); p = os.path.join(d, i + ".docx")
    try:
        b = c["get"](url); os.makedirs(d, exist_ok=True); open(p, "wb").write(b); o = truth.parse(p, "docx")
        ok = o["comments"] or o["deleted"] or o["inserted"]
    except Exception:
        ok = False
    if ok and len(got) < 10:
        got.append({"id": i, "kind": "docx", "src": src, "url": url, "publisher": pub, "licence": lic, "title": title, "lang": lang, "size": len(b), "path": p}); print(i, len(o["comments"]), len(o["deleted"]), len(o["inserted"]), title[:60], flush=True)
    elif os.path.isdir(d):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
        os.rmdir(d)


with ThreadPoolExecutor(3) as ex:
    list(ex.map(one, cand))
print("tried", n[0])
json.dump(got, open(os.path.join(O, "pool", "docx-hunt.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
