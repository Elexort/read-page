"""Draws the twenty files nobody has looked at, by the rule of draw.py with quotas a third as large, from what is left of the pool.
Run once, before any way has read one. python -I -X utf8 draw_unseen.py O   -> O/unseen/{files.json,files/ID/}, a folder like O"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw
O = draw.O; used = {x["id"] for n in ("files", "files-a", "files-first") for x in json.load(open("%s/%s.json" % (O, n), encoding="utf8"))}
draw.SEED = 20261230; draw.KIT = draw.CORPUS = {}
draw.NEED = {"docx": 6, "xlsx": 5, "pptx": 4, "odt": 2, "ods": 1, "odp": 1, "rtf": 1}
draw.QUOTA = {"docx": {"notes": 2, "tracked": 1, "boxes": 1, "merged": 2, "foreign": 2}, "xlsx": {"hsheets": 1, "hrc": 1, "formulas": 2, "merged": 2, "dates": 2, "money": 2},
              "pptx": {"speaker": 2, "tables": 2, "charts": 1}}
real = json.load
draw.json.load = lambda fh, *a: [x for x in real(fh, *a) if not (isinstance(x, dict) and x.get("id") in used)]
out = []
for k in draw.NEED:
    for p in draw.draw(k):
        d = "files/%s" % p["id"]; os.makedirs("%s/unseen/%s" % (O, d), exist_ok=True)
        shutil.copy(p["path"], "%s/unseen/%s/%s.%s" % (O, d, p["id"], k)); p["path"] = "%s/%s.%s" % (d, p["id"], k); out.append(p)
draw.json.load = real
assert len(out) == 20 and not used & {p["id"] for p in out}
json.dump(out, open(O + "/unseen/files.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
for p in out:
    print(p["id"], p["publisher"], p.get("words"), p["features"])
