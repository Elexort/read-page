"""Pairs of reads of one site: with the cookies that the site's first read left, and with an empty jar.

usage: jar_pairs.py SKILL_DIR OUT_DIR REPS
Every read has a cache of its own but the "jar" arm, which goes on in the cache of the site's first read. The public
readers' keys are taken out of the environment, and no flag lets a reader be asked.
"""
import json
import os
import shutil
import subprocess
import sys
import time

SKILL, OUT, REPS = sys.argv[1], sys.argv[2], int(sys.argv[3])
RP = os.path.join(SKILL, "scripts", "readpage.py")
SITES = {
    "pmc": ["https://pmc.ncbi.nlm.nih.gov/articles/instance/8387230/bin/41586_2021_3819_MOESM1_ESM.pdf",
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/pdf/41586_2021_Article_3819.pdf",
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC5626001/pdf/"],
    "eurlex": ["https://eur-lex.europa.eu/eli/reg/2022/1925/2022-10-12/eng/pdf",
               "https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/pdf",
               "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62012CJ0131"],
    "booking": ["https://www.booking.com/hotel/fr/ritz-paris.html",
                "https://www.booking.com/hotel/gb/the-savoy.html",
                "https://www.booking.com/hotel/de/adlon-kempinski-berlin.html"],
}


def read(url, cache):
    env = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY") and not k.startswith("READ_PAGE_")}
    env["READ_PAGE_CACHE"] = cache
    t = time.time()
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", RP, url, "--json", "--deny-images"], capture_output=True,
                           env=env, timeout=150)
        m = json.loads(r.stdout.decode("utf-8"))
    except Exception as e:                                                     # noqa: BLE001
        return {"err": repr(e)[:300]}
    c, s = m.get("content") or {}, m.get("signals") or {}
    return {"status": m.get("status"), "words": c.get("words"), "engine": c.get("engine"),
            "http": (m.get("url") or {}).get("http_status"), "tried": (m.get("chain") or {}).get("tried"),
            "cookies": s.get("cookies"), "step": s.get("browser_step"), "reason": (s.get("status_reason") or "")[:120],
            "title": ((m.get("page") or {}).get("title") or "")[:60], "s": round(time.time() - t, 1),
            "content": (m.get("files") or {}).get("content")}


os.makedirs(OUT, exist_ok=True)
log = os.path.join(OUT, "pairs.jsonl")
for rep in range(REPS):
    for site, urls in SITES.items():
        base = os.path.join(OUT, "caches", "%s-%d" % (site, rep))
        shutil.rmtree(base, ignore_errors=True)
        rows = [("first", urls[0], read(urls[0], os.path.join(base, "jar")))]
        for i, u in enumerate(urls[1:]):
            arms = [("jar", os.path.join(base, "jar")), ("empty", os.path.join(base, "e%d" % i))]
            if (rep + i) % 2:
                arms.reverse()
            for arm, cache in arms:
                rows.append((arm, u, read(u, cache)))
        with open(log, "a", encoding="utf-8") as fh:
            for arm, u, r in rows:
                line = json.dumps(dict(site=site, rep=rep, arm=arm, url=u, **r), ensure_ascii=False)
                fh.write(line + "\n")
                print(line, flush=True)
print("DONE", flush=True)
