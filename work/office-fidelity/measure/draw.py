"""Draws the files by the rule of README.md, before either way has read one. python -I -X utf8 draw.py O kind..."""
import glob, json, os, random, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import truth
O = sys.argv[1] if len(sys.argv) > 1 else "."; SEED = 20261229; C = O + "/../"      # the corpora beside O
NEED = {"docx": 20, "xlsx": 18, "pptx": 16, "epub": 8, "odt": 8, "ods": 8, "odp": 8, "rtf": 8, "doc": 6, "xls": 6, "ppt": 6}
QUOTA = {"docx": {"notes": 5, "tracked": 4, "boxes": 4, "merged": 5, "foreign": 6}, "xlsx": {"hsheets": 4, "hrc": 4, "formulas": 6, "merged": 6, "dates": 5, "money": 5},
         "pptx": {"speaker": 6, "tables": 6, "charts": 3}}
KIT = {"docx": ["docx1", "docx2"], "xlsx": ["xlsx1"], "pptx": ["pptx1"], "epub": ["epub1", "epub2"]}
CORPUS = {"odt": (4, "doc/odt/*.odt", None), "rtf": (4, "doc/rtf/*.rtf", None), "ods": (4, "odf/files/ods/*.ods", "lo-"), "odp": (4, "odf/files/odp/*.odp", "lo-"), "xlsx": (3, "odf/xlsx-cut/files/xlsx/*.xlsx", None),
          "epub": (2, "doc/*.epub;doc/epub2/*.epub", "ru-synth")}


def features(path, kind):
    """(features, words) by the parser of this measurement; None when the file does not parse"""
    if kind in ("rtf", "doc", "xls", "ppt"):
        return {}, 999
    try:
        o = truth.parse(path, kind)
    except Exception as e:
        return {"error": repr(e)[:100]}, 999
    f = {k: len(o[k]) for k in ("notes", "comments", "boxes", "speaker", "charts", "links") if o[k]}
    if o["deleted"] or o["inserted"] or o["comments"]:
        f["tracked"] = 1
    ts = [b for b in o["blocks"] if b["k"] == "t"]
    if ts:
        f["tables"] = len(ts)
    if any(c["rs"] > 1 or c["cs"] > 1 for b in ts for c in b["cells"]):
        f["merged"] = 1
    words = sum(len(truth.text_of(b).split()) for b in o["blocks"])
    if "sheets" in o:
        S = o["sheets"]; words = 999
        cells = sum(len(s["cells"]) for s in S); f["cells"] = cells
        if any(s["state"] != "visible" for s in S): f["hsheets"] = 1
        if any(s["hrows"] or s["hcols"] for s in S): f["hrc"] = 1
        if any(s["formulas"] for s in S): f["formulas"] = 1
        if any(s["merges"] for s in S): f["merged"] = 1
        if any(s["nocache"] for s in S): f["nocache"] = 1
        fm = [v for s in S for v in s["cells"].values() if v[0] in ("n", "date", "percentage", "currency", "float")]
        if any(re.match(r"^(1[4-9]|2[0-2]|4[5-7])$", v[2]) or re.search(r"(?i)[ymd]{2}", re.sub(r'"[^"]*"|\[[^\]]*\]', "", v[2])) or v[0] == "date" for v in fm): f["dates"] = 1
        if any(v[2] in ("9", "10") or re.search(r"[%$€£¥]", v[2]) or v[0] in ("percentage", "currency") for v in fm): f["money"] = 1
        if cells > 400000 or cells < 10:
            words = 0
    return f, words


def draw(kind):
    rng = random.Random("%d-draw-%s" % (SEED, kind)); picked = []
    kit = {x["file"]: x for x in json.load(open(O + "/kit/files/files.json", encoding="utf8"))}
    for n in KIT.get(kind, []):
        x = kit[n + "." + kind]; picked.append({"id": "%s-kit-%s" % (kind, n), "kind": kind, "src": "kit", "url": x["url"], "publisher": x["url"].split("/")[2], "licence": "", "title": x["title"], "lang": "eng", "path": O + "/kit/files/" + n + "." + kind})
    if kind in CORPUS:
        n, pat, no = CORPUS[kind]; fs = sorted(f for p in pat.split(";") for f in glob.glob(C + p) if not (no and os.path.basename(f).startswith(no)))
        for f in rng.sample(fs, n):
            b = os.path.splitext(os.path.basename(f))[0]
            picked.append({"id": "%s-corpus-%s" % (kind, b), "kind": kind, "src": "corpus", "url": "see the corpus's SOURCES.md or index.md", "publisher": "corpus", "licence": "", "title": b, "lang": "", "path": f.replace("\\", "/")})
    pool = json.load(open("%s/pool/%s.json" % (O, kind), encoding="utf8")); pool.sort(key=lambda x: x["id"]); rng.shuffle(pool)
    if kind == "docx" and os.path.exists(O + "/pool/docx-hunt.json"):
        pool += json.load(open(O + "/pool/docx-hunt.json", encoding="utf8"))            # after the shuffle: they fill the quota of comments and changes
    for p in picked + pool:
        p["features"], p["words"] = features(p["path"], kind)
        if p["lang"] not in ("", "eng") or re.search(r"[^\x00-\u024f]", p["title"] or "") or p["src"] in ("fr", "eu-es", "eu-it", "eu-cz", "eu-gr", "eu-pl", "de"):
            p["features"]["foreign"] = 1
    pool = [p for p in pool if p["words"] >= 80]
    who = lambda p: p["publisher"]; full = lambda p: sum(who(x) == who(p) for x in picked) >= 3
    for feat, n in QUOTA.get(kind, {}).items():
        for p in pool:
            if sum(bool(x["features"].get(feat)) for x in picked) >= n or len(picked) >= NEED[kind]:
                break
            if p["features"].get(feat) and p not in picked and not full(p):
                picked.append(p)
    # the rest: turn by turn from the sources, so that no source fills it
    by = {}
    while len(picked) < NEED[kind]:
        left = [p for p in pool if p not in picked and not full(p)]
        if not left:
            break
        for p in picked:
            by.setdefault(p["src"], set()).add(p["id"])
        picked.append(min(left, key=lambda p: (len(by.get(p["src"], ())), pool.index(p))))
    print(kind, len(picked), "pool", len(pool), {f: sum(bool(x["features"].get(f)) for x in picked) for f in ("notes", "tracked", "boxes", "merged", "foreign", "tables", "speaker", "charts", "hsheets", "hrc", "formulas", "nocache", "dates", "money", "error") if any(x["features"].get(f) for x in picked)})
    return picked


if __name__ == "__main__":
    out = []
    for k in sys.argv[2:]:
        for p in draw(k):
            d = "%s/files/%s" % (O, p["id"]); os.makedirs(d, exist_ok=True); shutil.copy(p["path"], "%s/%s.%s" % (d, p["id"], k)); p["path"] = "%s/%s.%s" % (d, p["id"], k); out.append(p)
    json.dump(out, open(O + "/files.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for p in out:
        print(p["id"], p.get("words"), p["features"], (p["title"] or "")[:60])
