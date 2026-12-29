"""The documents for a blind reading of WAY against `light`: O/ten/NN/{truth,A,B}.txt; which is which in O/ten-key.json (not shown to
the readers). python -X utf8 ten.py O WAY   (O/ten.json: their ids; without it all of O/files.json)"""
import csv, glob, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score, truth
O, WAY = sys.argv[1:3]; fs = {f["id"]: f for f in json.load(open(O + "/files.json", encoding="utf8"))}; rnd = random.Random(20261229); key = {}
for n, i in enumerate(json.load(open(O + "/ten.json")) if os.path.exists(O + "/ten.json") else list(fs), 1):
    f = fs[i]; odt = glob.glob("%s/lo/%s/*.odt" % (O, i)) if f["kind"] in ("rtf", "doc") else []
    o = truth.parse(odt[0], "odt") if odt else truth.parse(O + "/" + f["path"], f["kind"]); L = ["TRUTH (made from the file itself, by neither A nor B). Kind of file: " + f["kind"], ""]
    if "sheets" in o:
        data = score.lo_sheets(O + "/lo/" + i, [s["name"] for s in o["sheets"] if s["type"] == "worksheet"])
        for s in o["sheets"]:
            L += ["", "SHEET %s%s: values as the program shows them" % (s["name"], "" if s["state"] == "visible" else " (HIDDEN)")]
            L += ["row %d: " % (k + 1) + " | ".join(truth.sp(c) for c in r).rstrip(" |") for k, r in enumerate(data.get(s["name"]) or []) if any(truth.sp(c) for c in r)]
    else:
        for b in o["blocks"]:
            k = b["k"]
            if k == "t":
                g = [[""] * b["nc"] for _ in range(b["nr"])]
                for c in b["cells"]:
                    g[c["r"]][c["c"]] = truth.sp(c["t"]) + (" {spans %dx%d}" % (c["rs"], c["cs"]) if (c["rs"], c["cs"]) != (1, 1) else "")
                L += ["TABLE"] + ["  | " + " | ".join(r) for r in g] + ["END OF TABLE"]
            else:
                L.append({"h": "HEADING %d: " % b.get("lvl", 0), "li": "  " * b.get("lvl", 0) + "LIST ITEM: ", "img": "[picture]", "slide": "\n=== SLIDE %s%s" % (b.get("n"), " (HIDDEN)" if b.get("hidden") else "")}.get(k, "") + b.get("text", ""))
        for name in ("notes", "comments", "speaker", "charts", "headers", "footers", "alts", "deleted"):
            if o.get(name):
                L += ["", "%s OF THE DOCUMENT:" % name.upper()] + ["- " + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)) for x in o[name]]
        L += ["", "LINKS OF THE DOCUMENT:"] + ["- %s -> %s" % (x.get("text"), x.get("url")) for x in o.get("links") or []]
    d = O + "/ten/%02d" % n; os.makedirs(d, exist_ok=True); open(d + "/truth.txt", "w", encoding="utf8").write("\n".join(L))
    w = [WAY, "light"]; rnd.shuffle(w); key["%02d" % n] = {"id": i, "A": w[0], "B": w[1]}
    for a, x in zip("AB", w):
        open(d + "/%s.txt" % a, "w", encoding="utf8").write(open(O + "/out/%s/%s/content.md" % (x, i), encoding="utf8").read())
    print("%02d" % n, i, [os.path.getsize(d + "/" + y) for y in ("truth.txt", "A.txt", "B.txt")])
json.dump(key, open(O + "/ten-key.json", "w"), indent=1)
