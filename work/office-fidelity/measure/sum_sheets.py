"""Sums of score.py for sheets. python -X utf8 sum_sheets.py O KIND..."""
import json,sys,collections
O=sys.argv[1]; kinds=sys.argv[2:]
for k in kinds:
    for way in sorted({r["way"] for r in json.load(open(O+"/scores-%s.json"%k,encoding="utf8"))}, reverse=True):
        t=collections.Counter(); f=collections.Counter()
        for r in json.load(open(O+"/scores-%s.json"%k,encoding="utf8")):
            if r["way"]!=way: continue
            for part in ("sheets","hidden"):
                for a,b in (r.get(part) or {}).items():
                    if isinstance(b,(int,float)): t[a]+=b; f[a]+=b>0
        print(k,way,", ".join("%s %d (%d files)"%(a,t[a],f[a]) for a in t))
