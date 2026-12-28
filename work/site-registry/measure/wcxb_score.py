# argv: SPLIT name=pred.json ... ; pred: {id: text}; the benchmark's own word_f1, and its "must be there"/"must not be there" snippets, by page type. Markdown's marks are dropped alike for all
import json, os, re, sys, importlib.util
REPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "repo"); SPLIT = sys.argv[1]
sp = importlib.util.spec_from_file_location("ev", os.path.join(REPO, "evaluate.py")); ev = importlib.util.module_from_spec(sp); sp.loader.exec_module(ev)
GT = {}
for f in sorted(os.listdir(os.path.join(REPO, SPLIT, "ground-truth"))):
    d = json.load(open(os.path.join(REPO, SPLIT, "ground-truth", f), encoding="utf-8")); g = d.get("ground_truth") or {}
    if isinstance(g, str): g = json.loads(g)
    if not (g.get("main_content") or "").strip(): continue  # six of the held-out half have no text to compare with
    GT[f[:-5]] = dict(main=g.get("main_content") or "", w=g.get("with") or [], wo=g.get("without") or [], t=ev.get_page_type(d))
LINK = re.compile(r"!?\[([^\]]*)\]\((?:[^()\n]|\([^)\n]*\))*\)"); IMG = re.compile(r"!\[((?:[^\[\]]|\\.)*)\]\((?:[^()\n]|\([^)\n]*\))*\)")  # a picture goes with its alt text, for ours goes so too
MARK = re.compile(r"^\s*\[(?:tab|section|select|img|video|audio|embed|iframe)\b[^\]]*\](?:\s*\S*\.\w{2,4})?\s*$", re.M)
def plain(s):
    s = MARK.sub(" ", s); s = re.sub(r"\[img #[^\]]*\]\s*\S*", " ", s); s = IMG.sub(" ", s)
    for _ in range(2): s = LINK.sub(r"\1", s)
    s = re.sub(r"<https?://[^>]*>|https?://\S+", " ", s); return re.sub(r"[*_`#>|\\~]+", " ", s)
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
T = ["article", "documentation", "service", "forum", "collection", "listing", "product"]
print("%-16s %5s %6s %6s %6s %6s %6s | F1: %s" % ("tool", "n", "F1", "P", "R", "must", "extra", " ".join(x[:7].rjust(7) for x in T)))
for a in sys.argv[2:]:
    name, path = a.split("=", 1); P = json.load(open(path, encoding="utf-8")); P = P.get("predictions", P)
    ids = [i for i in GT if i in P]; rows = []
    for i in ids:
        s = P[i] if isinstance(P[i], str) else (P[i].get("text") or ""); q = plain(s); p, r, f = ev.word_f1(q, GT[i]["main"]); n = norm(q)
        rows.append((GT[i]["t"], f, p, r, sum(norm(x) in n for x in GT[i]["w"]) / len(GT[i]["w"]) if GT[i]["w"] else None, sum(norm(x) in n for x in GT[i]["wo"]) / len(GT[i]["wo"]) if GT[i]["wo"] else None))
    av = lambda v: sum(v) / max(1, len(v))
    print("%-16s %5d %6.3f %6.3f %6.3f %5.1f%% %5.1f%% | %s" % (name, len(rows), av([x[1] for x in rows]), av([x[2] for x in rows]), av([x[3] for x in rows]), 100 * av([x[4] for x in rows if x[4] is not None]), 100 * av([x[5] for x in rows if x[5] is not None]), " ".join("%7.3f" % av([x[1] for x in rows if x[0] == t]) for t in T)))
