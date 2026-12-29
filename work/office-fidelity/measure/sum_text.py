"""Sums of score.py by kind and way: "got/there are (files short/files that have it)". python -X utf8 sum_text.py O kind..."""
import collections, json, sys
O = sys.argv[1]
for k in sys.argv[2:]:
    for way in sorted({r["way"] for r in json.load(open(O + "/scores-%s.json" % k, encoding="utf8"))}, reverse=True):
        rs = [r for r in json.load(open(O + "/scores-%s.json" % k, encoding="utf8")) if r["way"] == way and "words" in r]
        if not rs:
            continue
        t = collections.OrderedDict()

        def add(n, g, a):
            if a:
                x = t.setdefault(n, [0, 0, 0, 0]); x[0] += g; x[1] += a; x[2] += g < a; x[3] += 1
        for r in rs:
            w = r["words"]; add("words", w["truth"] - w["lost"], w["truth"]); add("order", *r["order"])
            h = r["headings"]; add("headings", h["as heading"], h["truth"]); add("level", h["level right"], h["truth"])
            l = r["lists"]; add("items", l["as items"], l["items"]); add("depth of deep", l["deep"] if l["as items"] else 0, l["deep"])
            tb = r["tables"]
            for z in ("plain", "merged"):
                add("rows " + z, tb.get("whole " + z, 0), tb.get("rows " + z, 0))
            add("notes tied", r["notes"][1], r["notes"][2]); add("notes given", r["notes"][0], r["notes"][2])
            add("comments", r["comments"][0], r["comments"][-1])
            for z in ("boxes", "charts", "headers", "footers", "deleted", "alts", "speaker", "links"):
                add(z, *r[z][:2])
            add("pics placed", min(r["pics"][0], r["pics"][2]), r["pics"][2])
        print(k, way, len(rs), "files |", "; ".join("%s %d/%d (%d/%d)" % ((n,) + tuple(x)) for n, x in t.items()), "| foreign", sum(r["words"]["foreign"] for r in rs), "| false headings", sum(r["headings"]["false"] for r in rs))
