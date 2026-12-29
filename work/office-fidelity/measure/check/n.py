import sys; exec(open(sys.argv[1]+"/common.py",encoding="utf8").read())
T=collections.Counter()
sq=lambda s: re.sub(r"[\W_]","",re.sub(r"\]\([^)]*\)","",s)).casefold()
for i in F:
    if F[i]["kind"]!="docx": continue
    p=glob.glob(O+"/lo/%s/*.txt"%i)
    if not p: continue
    lo=open(p[0],encoding="utf-8-sig").read().split("\n"); idx=collections.defaultdict(list)
    for l in lo:
        m=re.match(r"^\s*((?:\(?[\w]{1,5}(?:\.\w{1,3})*[.)]?)|[^\w\s])?\s+(.*)$",l)
        if m: idx[sq(m.group(2))].append((m.group(1) or "").strip())
        idx[sq(l)].append("")
    c=collections.Counter(); ex=[]
    for l in rd(sys.argv[3],i).split("\n"):
        m=re.match(r"^\s*(?:#{1,6} |- )?((?:\\?\(?[\w]{1,5}(?:\\?\.\w{1,3})*\\?[.)]?))\s+(.*)$",l)
        if not m or not re.match(r"^\s*(#|-|\d+[.)])",l): continue
        num=m.group(1).replace("\\",""); 
        if not re.search(r"\d|^\(?[a-z]{1,3}[.)]$",num): continue
        k=sq(m.group(2)); 
        if k not in idx or not k: c["not found"]+=1; ex.append(("NF",l[:60])); continue
        c["same" if num in idx[k] else "DIFF"]+=1
        if num not in idx[k]: ex.append((num,idx[k][:3],l[:50]))
    if c: print(i,dict(c),ex[:8]); T.update(c)
print(dict(T))
