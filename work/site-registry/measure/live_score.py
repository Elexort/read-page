# argv: OUT CSV [tools]: the core snippet's word triples found in each tool's text, on pages that at least one tool could read
import csv, json, os, re, sys, collections, random
OUT, CSV = sys.argv[1:3]; csv.field_size_limit(10**8); T = {r["id"]: r for r in csv.DictReader(open(CSV, encoding="utf-8", newline=""))}
LINK = re.compile(r"!?\[([^\]]*)\]\((?:[^()\n]|\([^)\n]*\))*\)")
def toks(s): s = re.sub(r"\[img #[^\]]*\]\s*\S*", " ", s); s = LINK.sub(r" \1 ", LINK.sub(r" \1 ", s)); s = re.sub(r"https?://\S+", " ", s).lower().replace("\\", ""); return re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]|[^\W_]+", s)
def tri(w): return [tuple(w[i:i + 3]) for i in range(len(w) - 2)] or [tuple(w)]
rows = [json.loads(x) for x in open(os.path.join(OUT, "rows.jsonl"), encoding="utf-8")]; tools = sys.argv[3].split(",") if len(sys.argv) > 3 else list(dict.fromkeys(r["tool"] for r in rows)); R = collections.defaultdict(dict)
for r in rows:
    if r["tool"] not in tools: continue
    s = open(os.path.join(OUT, "text", r["tool"], r["id"] + ".md"), encoding="utf-8").read(); w = toks(s); have = set(tri(w)); t = tri(toks(T[r["id"]]["truth_text"])); l = toks(T[r["id"]]["lie_text"] or "")
    R[r["id"]][r["tool"]] = dict(rec=sum(x in have for x in t) / len(t), noise=sum(x in have for x in tri(l)) / len(tri(l)) if len(l) >= 3 else None, words=len(w), s=r["s"], note=r["note"])
full = {i: d for i, d in R.items() if len(d) == len(tools)}; alive = {i: d for i, d in full.items() if max(x["rec"] for x in d.values()) >= .5}
print("pages with every tool", len(full), "| readable by at least one", len(alive)); print("%-13s %7s %8s %9s %10s %7s %6s" % ("tool", "recall", ">=80%", "nothing", "menu too", "words", "s"))
md = lambda v: sorted(v)[len(v) // 2] if v else 0
for t in tools:
    d = [x[t] for x in alive.values()]; n = max(1, len(d)); ns = [x["noise"] for x in d if x["noise"] is not None and x["rec"] >= .5]
    print("%-13s %6.1f%% %7.1f%% %8.1f%% %9.1f%% %7d %6.1f" % (t, 100 * sum(x["rec"] for x in d) / n, 100 * sum(x["rec"] >= .8 for x in d) / n, 100 * sum(x["rec"] < .1 for x in d) / n, 100 * sum(v > .5 for v in ns) / max(1, len(ns)), md([x["words"] for x in d]), md([x["s"] for x in d])))
if "readpage" in tools:
    print("ours under 80% though another has it:"); 
    for i, d in alive.items():
        b = max((x["rec"], t) for t, x in d.items() if t != "readpage")
        if d["readpage"]["rec"] < .8 <= b[0]: print("  %-5s ours %.2f %-28s best %.2f %-11s %s" % (i, d["readpage"]["rec"], d["readpage"]["note"][:28], b[0], b[1], T[i]["url"][:90]))
json.dump(R, open(os.path.join(OUT, "scores.json"), "w", encoding="utf-8"), ensure_ascii=False)
