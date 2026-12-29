"""One line a file and way of scores-KIND.json: python -X utf8 show.py O KIND"""
import json, sys
O, k = sys.argv[1:3]
R = json.load(open("%s/scores-%s.json" % (O, k), encoding="utf8"))
for r in R:
    if r.get("crash") or r.get("no truth"): print(r["id"], r["way"], "NO TRUTH" if r.get("no truth") else "CRASH", r.get("status")); continue
    if "sheets" in r:
        print(r["id"], r["way"], r["sec"], r["status"], {a: b for a, b in r["sheets"].items() if b}, r["hidden"] or "", *["%s %s" % (x, r[x]) for x in ("comments", "boxes", "charts", "headers") if r[x][-1]], r["said"] or ""); continue
    w = r["words"]; h = r["headings"]; l = r["lists"]
    print(r["id"], r["way"], r["sec"], r["status"], "W %d lost %d again %d foreign %d" % (w["truth"], w["lost"], w["again"], w["foreign"]), "par %d/%d" % tuple(r["paras"]), "ord %d/%d" % tuple(r["order"]), "H %d/%d lv %d false %d" % (h["as heading"], h["truth"], h["level right"], h["false"]), "L %d/%d lv %d kind %d deep %d" % (l["as items"], l["items"], l["level right"], l["kind right"], l["deep"]), "T", r["tables"], r["merges"],
          *["%s %s" % (x, r[x]) for x in ("notes", "notes word for word", "comments", "boxes", "charts", "headers", "footers", "deleted", "inserted", "hidden", "alts", "speaker", "links") if r[x][-1]], "pics", r["pics"], "" if not r["hidden slides"][0] else r["hidden slides"], r["said"] or "")
