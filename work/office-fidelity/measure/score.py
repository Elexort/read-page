"""Counts what a text holds of a document's truth. python -X utf8 score.py O WAY[,WAY...] [kind...] -> O/scores[-kinds].json; the
rules are in the functions' own words. A WAY is a folder of O/out; "WAY:core" is its core.md, the reader's text before long lines
are cut (a workbook's values are judged on it). FORM says how a way writes an Office file."""
import collections, csv, datetime, functools, glob, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import truth
csv.field_size_limit(10 ** 8)
WORD = re.compile(r"[^\W_]+")
CJK = re.compile(r"([\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af])")


def toks(s):
    s = unicodedata.normalize("NFKC", s).replace("\u00ad", "").replace("\u200b", "").casefold()
    return WORD.findall(CJK.sub(r" \1 ", s))


# ------------------------------------------------------------ a text -> its parts. Every way of writing is taken apart alike.
PIC = re.compile(r"\[img #\d+ ·[^\]\n]*\](?: img/\S+| [^\s|]+\.(?:png|jpe?g|gif|emf|wmf|svgz?|tiff?|bmp|webp)\b)?|!\[(?:[^\]\\]|\\.)*\]\([^)\s]*\)|\[(?:img|a picture)[^\]\n]*\](?: img/\S+)?")
LINK = re.compile(r"\[((?:[^\[\]\\\n]|\\.|\[[^\[\]\n]*\])*)\]\(<?([^\s<>]*?)>?(?:\s+\"[^\"]*\")?\)")


PLAIN = [False]                    # the Office readers of 0.5.5 write bare text: a * or a \ there is the document's own
# how a way writes docx, pptx, xlsx: "bare" text, or "md" = Markdown whose tables are rows of cells joined by " | ", a "|" in a cell
# written "\\|"; any way not named here writes Markdown with Markdown's tables
FORM = {"before": "bare", "ours": "bare"}


def form(way, kind):
    if kind not in ("docx", "pptx", "xlsx"):
        return ""
    way = way.split(":")[0]
    return FORM.get(way) or ("" if way in ("light", "bare") else "md")


def clean(s, urls=None):
    """a line's words: Markdown's and HTML's signs taken off, a picture's marker out, a note's mark one sign"""
    s = PIC.sub(" \ue012 ", s)
    if PLAIN[0]:
        if urls is not None:
            urls += re.findall(r"https?://[^\s<>|)\]]+", s)
        return re.sub(r"\[\^[^\]\s]+\]", "\ue010", s)

    def link(m):
        if urls is not None:
            urls.append(html.unescape(re.sub(r"\\(.)", r"\1", m.group(2))))
        return "\ue010" if re.match(r"^(?:\\?[\[(])?(?:\d{1,4}|\\?[*†‡]+)\\?[\])]?$", m.group(1)) and m.group(2).startswith("#") else m.group(1)
    for _ in range(2):
        s = LINK.sub(link, s)
    if urls is not None:
        urls += re.findall(r"https?://[^\s<>|)\]]+", s)
    s = re.sub(r"\[\^[^\]\s]+\]", "\ue010", s)
    s = re.sub(r"(?i)<br\s*/?>", " ", s); s = re.sub(r"(?i)</?(?:sup|sub|a|u|b|i|s|em|strong|span|ins|del|mark|small|p|div|img|code|kbd|ruby|rt|rp|font|center)(?:\s[^<>]*)?/?>", "", s)
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>~$&\"'^=:/@%])", lambda m: chr(0xE100 + ord(m.group(1))), s)
    s = re.sub(r"(?<=[A-Za-z0-9)])\*(?=[A-Z0-9(])(?!\*)", " ", s) if not re.search(r"\*\*|\*\w[^*]*\w\*(?!\w)", s) else s      # =D2*D1: a sign of the text, nothing it could close
    s = re.sub(r"[*`]|~~|(?<![^\W_])_+(?=\S)|(?<=\S)_+(?![^\W_])", "", s)
    return html.unescape(re.sub("[\ue100-\ue17f]", lambda m: chr(ord(m.group(0)) - 0xE100), s))


def cells(line, piped):
    if piped:
        s = line.strip(); s = s[1:]; s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
        return [x.strip() for x in re.split(r"(?<!\\)\|", s)]
    return line.split(" | ")


def barecells(ln):
    """a row of cells joined by " | " with every "|" of a cell escaped"""
    return [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", ln)]


def parts(md, kind, way):
    """-> list of {"k": h|li|t|p|note|say, "text", "lvl", "rows", "line"} and the addresses"""
    out, urls = [], []; lines = md.split("\n"); i = 0; stack = []
    how = form(way, kind); plain = bool(how)            # tables there are rows of cells joined by " | "
    PLAIN[0] = how == "bare" or how == "md" and kind == "xlsx"; tail = False
    while i < len(lines):
        ln = lines[i]; s = ln.strip(); n = i; i += 1
        if s in ("## Pictures not in the text",) or tail and PIC.match(s):
            tail = True; continue
        tail = False
        q = re.sub(r"^(?:>\s?)+", "", s); quoted = q != s
        if not s or re.match(r"^(?:```|---+$|\*\*\*+$)", s):
            stack = stack if not s else []; continue
        if re.match(r"^\|.*\|$", q) and i < len(lines) and re.match(r"^(?:>\s?)*\|(?:\s*:?-+:?\s*\|)+$", lines[i].strip()):
            rows = [cells(q, True)]; i += 1
            while i < len(lines) and re.match(r"^\|.*\|$", re.sub(r"^(?:>\s?)+", "", lines[i].strip())):
                rows.append(cells(re.sub(r"^(?:>\s?)+", "", lines[i].strip()), True)); i += 1
            out.append({"k": "t", "rows": [[clean(c, urls) for c in r] for r in rows], "line": n}); continue
        if re.match(r"(?i)^<table", q):
            buf = [ln]
            while i < len(lines) and "</table>" not in buf[-1].lower():
                buf.append(lines[i]); i += 1
            h = truth.Html(); h.feed("\n".join(buf)); rows, up = [], {}
            for tr in (e for e in walk(h.root) if e["tag"] == "tr"):
                row, c = [], 0
                for td in tr["k"]:
                    if isinstance(td, dict) and td["tag"] in ("td", "th"):
                        while up.get(c, 0) > 0:
                            up[c] -= 1; row.append(""); c += 1
                        t = truth.sp(truth.htext(td)); cs, rs = int(td["a"].get("colspan") or 1), int(td["a"].get("rowspan") or 1)
                        for x in range(cs):
                            row.append(t if x == 0 else ""); up[c] = rs - 1; c += 1
                while up.get(c, 0) > 0:
                    up[c] -= 1; row.append(""); c += 1
                rows.append([clean(x, urls) for x in row])
            out.append({"k": "t", "rows": rows, "line": n}); continue
        m = re.match(r"^(#{1,6})\s+(.*)$", q)
        if m:
            t = m.group(2)
            own = re.match(r"^Slide (\d+)(?:: (.+))?$", t) if kind in ("pptx", "odp", "ppt") else None
            out.append({"k": "say" if own else "h", "lvl": len(m.group(1)), "text": clean(t, urls), "line": n, "slide": int(own.group(1)) if own else None}); stack = []
            if own and own.group(2):                                          # the slide's title on the slide's own line
                out.append({"k": "h", "lvl": 1, "text": clean(own.group(2), urls), "line": n})
            continue
        if re.match(r"^\[(?:sheet|rows|columns|slide|file) · [^\]\n]*\]$", s):      # what the reader says of the file
            out.append({"k": "say", "text": "", "line": n}); continue
        m = re.match(r"^\[\^([^\]\s]+)\]:\s*(.*)$", s)
        if m:
            b = [m.group(2)]
            while i < len(lines) and (re.match(r"^\s{2,}\S", lines[i]) or not lines[i].strip() and i + 1 < len(lines) and re.match(r"^\s{2,}\S", lines[i + 1])):
                b.append(lines[i].strip()); i += 1
            out.append({"k": "note", "label": m.group(1), "text": clean(" ".join(b), urls), "line": n}); continue
        if plain and " | " in ln and not ln.startswith("|"):
            row = [clean(c, urls) for c in (cells(ln, False) if how == "bare" else barecells(ln))]
            if out and out[-1]["k"] == "t" and out[-1].get("plain"):
                out[-1]["rows"].append(row)
            else:
                out.append({"k": "t", "rows": [row], "plain": 1, "line": n})
            continue
        if plain and s == "Notes" and kind == "docx":
            out.append({"k": "say", "text": "", "line": n}); continue
        m = re.match(r"^(\s*)((?:[-*+])|(?:\(?[\w]{1,5}(?:\.\w{1,3})*[.)]))\s+(\S.*)$", re.sub(r"^(?:>\s?)+", "", ln) if quoted else ln)
        if m and (re.match(r"^[-*+]$", m.group(2)) or re.match(r"^\d+[.)]$", m.group(2))):
            ind = len(m.group(1).expandtabs(4))
            while stack and stack[-1] >= ind:
                stack.pop()
            stack.append(ind); out.append({"k": "li", "lvl": len(stack) - 1, "num": m.group(2) not in "-*+", "text": clean(m.group(3), urls), "mark": m.group(2), "line": n, "quoted": quoted}); continue
        t = re.sub(r"^notes: ", "", s) if kind in ("pptx", "odp", "ppt") else q
        out.append({"k": "p", "text": clean(t, urls), "line": n, "quoted": quoted, "speaks": t != s and kind in ("pptx", "odp", "ppt") or quoted})
    return out, urls


def walk(e):
    for k in e["k"]:
        if isinstance(k, dict):
            yield k; yield from walk(k)


def ptext(p):
    return p["text"] if "text" in p else " \n ".join(" \n ".join(r) for r in p["rows"])


# ------------------------------------------------------------ words
def grams(t, n=3):
    return {tuple(t[i:i + n]) for i in range(len(t) - n + 1)}


class Has:
    """is this small text (a note, a comment, a header) in the output: 8 of 10 of its three-word pieces stand in it; a text under three words, as a whole"""

    def __init__(self, tk):
        self.g = grams(tk); self.s = " " + " ".join(tk) + " "

    def __call__(self, text):
        t = toks(text)
        if not t:
            return None
        if len(t) < 5:
            return " " + " ".join(t) + " " in self.s
        g = [tuple(t[i:i + 3]) for i in range(len(t) - 2)]
        return sum(x in self.g for x in g) >= .8 * len(g)


def lis(seq):
    import bisect
    a = []
    for x in seq:
        i = bisect.bisect_left(a, x); a[i:i + 1] = [x]
    return len(a)


def rate(vals):
    v = [x for x in vals if x is not None]
    return [sum(map(bool, v)), len(v)]


def flow(ps):
    """the tokens with the marks of lists: "0. Intro" typed by hand is an item for Markdown, its number the document's own word"""
    return [t for p in ps if p["k"] != "say" for t in toks(p.get("mark", "") + " " + ptext(p))]


def words(o, ps, kind, res, detail):
    body = [truth.text_of(b) for b in o["blocks"]] + [n["text"] for n in o["notes"] if kind != "epub"]
    tk = [t for s in body for t in toks(s)]; out = [t for p in ps if p["k"] != "say" for t in toks(ptext(p))]
    have, want = collections.Counter(out), collections.Counter(tk)
    full = flow(ps); lost = want - collections.Counter(full); extra = have - want
    side = collections.Counter(t for k in ("headers", "footers", "deleted", "hidden", "nav", "math", "charts", "alts") for s in o[k] for t in toks(s)) + collections.Counter(t for k in ("comments", "speaker") for s in o[k] for t in toks(s["text"]))
    extra2 = extra - side; known = set(want) | set(side)
    odd = {w: n for w, n in extra2.items() if w not in known}
    # numbers that the program itself shows before a heading, a list's item or a note are no foreign words
    odd = {w: n for w, n in odd.items() if not re.match(r"^\d{1,3}$|^[a-z]$|^[ivxl]{1,5}$", w)}
    res["words"] = {"truth": len(tk), "lost": sum(lost.values()), "again": sum(n for w, n in extra2.items() if w in known), "foreign": sum(odd.values())}
    detail["lost"] = sorted(lost.items(), key=lambda x: -x[1])[:60]; detail["foreign"] = sorted(odd.items(), key=lambda x: -x[1])[:60]
    # whole paragraphs that are not there
    has = Has(full); gone = [s for b in o["blocks"] if "text" in b for s in [b["text"]] if len(toks(s)) >= 3 and not has(s)]
    res["paras"] = [sum(1 for b in o["blocks"] if "text" in b and len(toks(b["text"])) >= 3) - len(gone), sum(1 for b in o["blocks"] if "text" in b and len(toks(b["text"])) >= 3)]; detail["paras gone"] = [s[:160] for s in gone[:40]]
    # order: five-word pieces that stand once in both, how many of them in the same order
    seq = [t for b in o["blocks"] for t in toks(truth.text_of(b))]
    f = lambda q: {g: i for g, i, n in ((tuple(q[i:i + 5]), i, 0) for i in range(len(q) - 4))}
    c1, c2 = (collections.Counter(tuple(q[i:i + 5]) for i in range(len(q) - 4)) for q in (seq, out)); a, b = f(seq), f(out)
    both = sorted((a[g], b[g]) for g in a if c1[g] == 1 and c2.get(g) == 1)
    res["order"] = [lis([y for x, y in both]), len(both)]
    return out


# ------------------------------------------------------------ headings, lists
NUM = re.compile(r"^\s*(?:(?:chapter|section|annex|appendix|kapitel)\s+)?(?:[\dA-Z]{1,3}(?:\.\d{1,3})*[.)]?|[IVXLC]+[.)])\s+")


def key(s):
    return " ".join(toks(s))


def headings(o, ps, kind, res, detail):
    want = [b for b in o["blocks"] if b["k"] == "h" and key(b["text"])]
    got = collections.defaultdict(list)
    for p in ps:
        if p["k"] == "h":
            got[key(p["text"])].append(p)
            k2 = key(NUM.sub("", p["text"]))
            if k2 and k2 != key(p["text"]):
                got[k2].append(p)
    used, ok, lvl, pairs = set(), 0, 0, []
    for b in want:
        g = next((p for k in (key(b["text"]), key(NUM.sub("", b["text"]))) for p in got.get(k, []) if id(p) not in used), None)
        if g:
            used.add(id(g)); ok += 1; pairs.append((b["lvl"], g["lvl"]))
        else:
            detail.setdefault("headings not", []).append(b["text"][:80])
    # the level: the same step for the whole document counts as right (a title at level 0 is written #, all others one lower)
    if pairs:
        step = collections.Counter(y - x for x, y in pairs).most_common(1)[0][0]; lvl = sum(y - x == step or x == 0 and y == 1 for x, y in pairs)
    false = [p["text"][:80] for p in ps if p["k"] == "h" and id(p) not in used and key(p["text"])]
    res["headings"] = {"truth": len(want), "as heading": ok, "level right": lvl, "false": len(false)}; detail["false headings"] = false[:20]


def lists(o, ps, kind, res, detail):
    want = [b for b in o["blocks"] if b["k"] == "li" and b.get("sure", True) and key(b["text"])]
    got = collections.defaultdict(list)
    for p in ps:
        if p["k"] == "li":
            got[key(p["text"])].append(p)
    ok = lv = nm = 0; base = None
    for b in want:
        g = got.get(key(b["text"]))
        if not g:                                                          # an item of several paragraphs: its first words
            continue
        p = g.pop(0); ok += 1; lv += p["lvl"] == b["lvl"]; nm += bool(p.get("num")) == bool(b.get("num"))
    res["lists"] = {"items": len(want), "as items": ok, "level right": lv, "kind right": nm, "deep": sum(b["lvl"] > 0 for b in want)}


# ------------------------------------------------------------ tables: a row is whole when one row of the output has every cell in its own column; a merged cell's other columns may be empty or repeat it
def norm(c):
    t = toks(c)
    return " ".join(t) if t else re.sub(r"[\s\ue010-\ue013]", "", unicodedata.normalize("NFKC", c))


def trim(r):
    r = list(r)
    while r and not r[-1]:
        r.pop()
    return r


def tables(o, ps, kind, res, detail):
    outs = [[norm(c) for c in r] for p in ps if p["k"] == "t" for r in p["rows"]]
    by, bag = collections.defaultdict(list), collections.defaultdict(list)
    for i, r in enumerate(outs):
        by[tuple(trim(r))].append(i); bag[" ".join(sorted(x for c in r for x in c.split()))].append(i)
    # a column that no row fills (only merged cells pass over it) may be left out of the table: both sides are looked at without such columns too
    def squeeze(rows):
        n = max((len(r) for r in rows), default=0); keep = [c for c in range(n) if any(c < len(r) and r[c] for r in rows)]
        return [tuple(trim([r[c] if c < len(r) else "" for c in keep])) for r in rows]
    by2 = collections.Counter(r for p in ps if p["k"] == "t" for r in squeeze([[norm(c) for c in r] for r in p["rows"]]))
    alltok = Has([t for p in ps for t in toks(ptext(p))])
    st = collections.Counter(); m = collections.Counter(); merge = collections.Counter(); bad = []
    for b in o["blocks"]:
        if b["k"] != "t" or b["nc"] < 2:
            continue
        st["tables"] += 1; lay = b.get("nested") or any(len(c["t"].split()) > 250 for c in b["cells"]); st["layout"] += bool(lay)
        grid = [[("", False)] * b["nc"] for _ in range(b["nr"])]
        for c in b["cells"]:
            for i in range(c["rs"]):
                for j in range(c["cs"]):
                    if c["r"] + i < b["nr"] and c["c"] + j < b["nc"]:
                        grid[c["r"] + i][c["c"] + j] = (norm(c["t"]), (i, j) != (0, 0))
        sq = squeeze([["" if c else t for t, c in r] for r in grid])
        for r, r2 in zip(grid, sq):
            if sum(bool(t) and not cov for t, cov in r) < 2:
                continue                                                   # a row of one cell or none has no columns to mix up
            cov = any(c and t for t, c in r); blank = trim([("" if c else t) for t, c in r]); rep = trim([t for t, c in r])
            hc = [] ; kinds = "merged" if cov else "plain"; st["rows " + kinds] += 1
            # each covered cell empty or repeated, also mixed (down repeated, across empty)
            hit = None
            for v, name in ((blank, "blank"), (rep, "repeated")):
                if by.get(tuple(v)):
                    by[tuple(v)].pop(); hit = name; break
            if hit is None and by2.get(r2):
                by2[r2] -= 1; hit = "blank"
            if hit is None and cov:
                n = len(r)
                for i, q in enumerate(outs):
                    q2 = q + [""] * (n - len(q))
                    if len(trim(q)) <= n and all(x == t or c and not x for x, (t, c) in zip(q2, r)):
                        hit = "mixed"; break
            if hit:
                st["whole " + kinds] += 1; merge[hit] += cov; continue
            full = [t for t, c in r if t and not c]; key_ = " ".join(sorted(x for t in full for x in t.split()))
            seqs = [q for q in outs if [x for x in q if x] == full] if len(outs) < 20000 else []
            if seqs:
                st["shifted " + kinds] += 1; why = "shifted"
            elif all(alltok(t) in (True, None) for t in full):
                st["broken " + kinds] += 1; why = "broken"
            else:
                st["words lost " + kinds] += 1; why = "lost"
            bad.append(why + ": " + " | ".join(t for t, c in r)[:200])
    res["tables"] = dict(st); res["merges"] = dict(merge); detail["rows"] = bad[:40]


# ------------------------------------------------------------ what hangs on the text
def orphans(md):
    """marks of notes for which no note of that label stands (they tie nothing)"""
    own = set(re.findall(r"(?m)^\[\^([^\]\s]+)\]:", md)); return [m for m in re.findall(r"\[\^([^\]\s]+)\](?!:)", md) if m not in own]


def tied(items, ps, detail, name):
    """[there, tied, all]: tied = a mark stands within 3 signs after the words it hangs on, and the text stands under a label or by the mark"""
    flow = " ".join(ptext(p) for p in ps if p["k"] not in ("note",)); there = tie = n = 0; has = Has([t for p in ps for t in toks(ptext(p))]); bodies = [Has(toks(p["text"])) for p in ps if p["k"] == "note"]
    sq = lambda s: re.sub(r"[^\w\ue010]", "", unicodedata.normalize("NFKC", s).replace("\u00ad", "")).casefold()
    f = sq(re.sub(r"(?<=\w)\[(\d{1,4})\]", "\ue010", flow)); miss = []
    for x in items:
        h = has(x["text"])
        if h is None:
            continue
        n += 1; there += bool(h); c = sq(x["ctx"].replace("\ue010", ""))[-14:]
        if h and (c and c + "\ue010" in f or not c and "\ue010" in f) and (any(b(x["text"]) for b in bodies) or name == "notes epub"):
            tie += 1
        if not h:
            miss.append(x["text"][:120])
    detail[name + " lost"] = miss[:10]
    return [there, tie, n]


def hung(o, ps, kind, res, detail, urls, answer):
    out = flow(ps); has = Has(out)
    line = " " + " ".join(out) + " "; k = [bool(toks(n["text"])) and " " + " ".join(toks(n["text"])) + " " in line for n in o["notes"]]
    res["notes word for word"] = [sum(k), len(k)]
    res["notes"] = tied(o["notes"], ps, detail, "notes " + kind); res["comments"] = tied(o["comments"], ps, detail, "comments")
    for k in ("boxes", "charts", "headers", "footers", "deleted", "inserted", "hidden", "alts"):
        res[k] = rate(has(s) for s in o[k]); detail[k + " lost"] = [s[:160] for s in o[k] if has(s) is False][:10]
    # a chart's words: its names may stand in another order than in its XML
    n = {t for x in o["charts"] for t in toks(x)} - set(toks(" ".join(out)))
    res["charts"] = rate(not (set(toks(x)) & n) for x in o["charts"]); detail["charts lost"] = [x[:160] for x in o["charts"] if set(toks(x)) & n][:10]
    # speaker notes: there, and under their slide (after its first words, before the next slide's)
    sl = collections.defaultdict(list)
    for b in o["blocks"]:
        if b.get("slide"):
            sl[b["slide"]].append(truth.text_of(b))
    res["speaker"] = rate(has(s["text"]) for s in o["speaker"]); detail["speaker lost"] = [s["text"][:120] for s in o["speaker"] if has(s["text"]) is False][:10]
    un = lambda u: re.sub(r"/$", "", html.unescape(u)).replace("%20", " ").casefold()
    have = " ".join(un(u) for u in urls); said = lambda x: un(x["url"]) in have or (       # words that are the address itself need no second one
        (x.get("text") or "").strip().rstrip("/") == re.sub(r"(?i)^(https?://|mailto:)", "", x["url"]).rstrip("/"))
    res["links"] = rate(said(x) for x in o["links"] if re.match(r"(?i)https?:|mailto:", x["url"]))
    detail["links lost"] = [x for x in o["links"] if not said(x)][:5]


# ------------------------------------------------------------ sheets
DAY = datetime.datetime(1899, 12, 30)


def number(s):
    t = re.sub(r"[\s\u00a0\u202f'’]", "", s).strip("$€£¥%()[]*").replace("−", "-"); t = re.sub(r"[A-Za-z$€£¥]+$|^[A-Za-z$€£¥]+", "", t)
    neg = bool(re.match(r"^\(.*\)$", s.strip()))
    if re.match(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$", t):
        t = t.replace(",", "")
    elif re.match(r"^-?\d{1,3}(\.\d{3}){2,}(,\d+)?$", t) or re.match(r"^-?\d+,\d+$", t) or re.match(r"^-?\d{1,3}(\.\d{3})+,\d+$", t):
        t = t.replace(".", "").replace(",", ".")
    try:
        v = float(t)
        return (-v if neg and v > 0 else v) / (100 if "%" in s else 1)
    except ValueError:
        return None


def isdate(fmt, ty):
    f = re.sub(r'"[^"]*"|\\.|\[[^\]]*\]', "", fmt or "")
    return ty in ("date", "time", "d") or re.match(r"^(1[4-9]|2[0-2]|4[5-7])$", fmt or "") or bool(re.search(r"(?i)[ymdhs]", re.sub(r"(?i)general|standard|e[+-]", "", f))) and not re.search(r"[0#?]", re.sub(r"(?i)s+[.,]0+", "", f))


def judge(shown, raw, got):
    """a cell -> how the output has it: "as shown", "same, other look: date|percent|more digits|look", "wrong", "missing" """
    a, b = truth.sp(shown), truth.sp(got)
    f = lambda s: re.sub(r"[\s\u00a0\u202f]", "", unicodedata.normalize("NFKC", s)).casefold()
    if f(a) == f(b) or norm(a) == norm(b) and not re.search(r"\d", a):
        return "as shown"
    if not b:
        return "missing"
    if f(a) == f(b).lstrip("-") and number(a) == 0:
        return "as shown"                                        # Excel shows -0.0%, LibreOffice 0.0%
    ty, val, fmt = (raw or ("s", shown, "", 0))[:3]
    if raw and ty in ("n", "date", "time", "d") and isdate(fmt, ty):
        dg = lambda s: sorted(str(int(x)) for x in re.findall(r"\d+", s))
        if dg(a) == dg(b) and not re.search(r"\d{4}-\d\d-\d\d", b):
            return "as shown"
        return "date other look" if sameday(val, b) else "wrong"
    if ty == "b" or ty == "boolean":
        return "same other look" if b.lower() in ("true", "false", "1", "0") and (b.lower() in ("true", "1")) == (str(val).lower() in ("1", "true")) else "wrong"
    if ty in ("n", "float", "percentage", "currency"):
        try:
            v = float(val)
        except ValueError:
            v = None
        g, sh = number(b), number(a)
        if v is not None and g is not None:
            if "%" in a and "%" not in b and close(g, v):
                return "percent as a fraction"
            if close(g, v) or sh is not None and close(g, sh):
                if re.match(r"^0\d", a) and not re.match(r"^0\d", b):
                    return "leading zeros lost"
                if re.search(r"[^\W\d_]|[$€£¥₽]", re.sub(r"(?i)e[+-]?\d+$", "", a)) and not re.search(r"[^\W\d_]|[$€£¥₽]", re.sub(r"(?i)e[+-]?\d+$", "", b)):
                    return "unit or currency sign lost"
                if b.endswith(".0") and "." not in a and "," not in a[-2:]:
                    return "a whole number with .0"
            if close(g, v):
                return "more digits" if sh is not None and not close(sh, v) else "same other look"
            if sh is not None and abs(g - sh) <= 1e-9 + 1e-9 * abs(sh):
                return "same other look"
        return "wrong"
    return "text differs" if norm(a) != norm(b) else "as shown"


def close(a, b):
    return abs(a - b) <= 1e-9 * max(1, abs(a), abs(b)) or float("%.12g" % a) == float("%.12g" % b)


@functools.lru_cache(300000)
def canon(s):
    """the signs under which a cell's text is looked for: itself, its number, its day"""
    t = truth.sp(s); out = {re.sub(r"\s", "", unicodedata.normalize("NFKC", t)).casefold()}; n = number(t)
    if n is not None:
        out.add("n%.9g" % n)
    m = re.match(r"^(\d{4})-(\d\d)-(\d\d)", t)
    if m:
        out.add("d" + "".join(m.groups()))
    return frozenset(out)


def rawcanon(raw):
    if not raw:
        return frozenset()
    out = set(canon(raw[1])) if raw[0] != "s" else set()
    if raw[0] in ("n", "date", "d") and isdate(raw[2], raw[0]):
        try:
            out.add("d" + (DAY + datetime.timedelta(days=float(raw[1]), milliseconds=500)).strftime("%Y%m%d"))
        except (ValueError, OverflowError):
            pass
    return frozenset(out)


def sameday(val, b):
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)(?:[ T](\d\d):(\d\d)(?::(\d\d))?)?", b)
    try:
        d = datetime.datetime.fromisoformat(val[:19]) if re.match(r"\d{4}-", val) else DAY + datetime.timedelta(days=float(val))
    except (ValueError, OverflowError):
        return norm(val) == norm(b)
    if m:
        return (d + datetime.timedelta(milliseconds=500)).strftime("%Y%m%d") == "".join(m.group(1, 2, 3))
    m = re.search(r"^(\d{4})-(\d\d)$", b)                      # a month, under a format that shows no day
    if m:
        return d.strftime("%Y%m") == "".join(m.groups())
    m = re.search(r"^(\d+):(\d\d)(?::(\d\d))?", b)
    return bool(m) and abs((d - DAY).total_seconds() - int(m.group(1)) * 3600 - int(m.group(2)) * 60 - int(m.group(3) or 0)) < 61


def lo_sheets(folder, names):
    """LibreOffice's csv of each sheet, by name; its file name has the sheet's name with some signs changed"""
    fs = glob.glob(glob.escape(folder) + "/*.csv"); out = {}
    if len(names) == 1 and len(fs) == 1:
        return {names[0]: list(csv.reader(open(fs[0], encoding="utf8", newline=""), delimiter="|"))}
    stem = os.path.basename(folder) + "-"; sq = lambda s: re.sub(r"[\W_]", "", s).casefold()
    fm = {sq(os.path.basename(f)[len(stem):-4]): f for f in fs}
    for n in names:
        f = fm.get(sq(n))
        if f:
            out[n] = list(csv.reader(open(f, encoding="utf8", newline=""), delimiter="|"))
    return out


def sheets(o, ps, kind, res, detail, md, answer, lo, way=""):
    whole = md
    data = lo_sheets(lo, [s["name"] for s in o["sheets"] if s["type"] == "worksheet"]); st = collections.Counter(); hid = collections.Counter(); ex = collections.defaultdict(list)
    secs, cur = [], None
    names = {key(s["name"]) or s["name"].strip(): s["name"] for s in o["sheets"]}
    for p in ps:
        if p["k"] == "h" and p["lvl"] == 2 and (key(p["text"]) or p["text"].strip()) in names:
            cur = (names[key(p["text"]) or p["text"].strip()], []); secs.append(cur)
        elif cur:
            cur[1].extend(p["rows"] if p["k"] == "t" else [[p["text"]]] if p["k"] in ("p", "li", "h") else [])
    # every line is a row: a row that content.md cut in two (over 1,998 characters) is two lines, and only it is lost, not the table below it
    secs, cur, first = [], None, []
    how = form(way, "xlsx") if kind == "xlsx" else ""
    if how == "md":                                                           # what the reader adds to a cell: a comment's mark, a link's address
        md = re.sub(r"(?m) ?\[\^\d+\](?= ?\||$)", "", md); md = re.sub(r"\[([^\[\]\n]*)\]\(<?[a-z]+:[^\s()]*>?\)", r"\1", md); md = re.sub(r"(?m)^\[(?:sheet|rows|columns)[^\]\n]*\]$", "", md); md = re.sub(r"[ ]?\n\[row · goes on (?:from|in) column \d+\] ", " ", md)
    md = re.sub(r"[ ]?\n\[row · goes on (?:from|in) column \d+\] ", " ", md)      # (a row cut between its cells is one row, an ODS's too)
    for ln in md.split("\n"):
        n = clean(ln[3:]).strip() if ln.startswith("## ") else None
        if n is not None and (key(n) or n) in names and names[key(n) or n] not in dict(secs):
            cur = (names[key(n) or n], []); secs.append(cur)
        elif ln.strip() and not re.fullmatch(r"\s*\|(\s*:?-{3,}:?\s*\|)+\s*", ln):
            (cur[1] if cur else first).append([clean(c) for c in (barecells(ln) if how == "md" else ln.split(" | "))] if PLAIN[0] else [clean(c) for c in cells(ln, True)] if ln.lstrip().startswith("|") else [clean(ln)])
    seen = [s["name"] for s in o["sheets"] if s["type"] == "worksheet" and s["state"] == "visible" and any(truth.sp(c) for r in data.get(s["name"]) or [] for c in r)]
    if not secs and len(seen) == 1:                                           # a workbook of one sheet: its name may be left out
        secs = [(seen[0], first)]; st["sheet's name left out"] += 1
    sec = dict(secs)
    for s in o["sheets"]:
        if s["type"] != "worksheet":
            st["sheets of charts"] += 1; continue
        grid = data.get(s["name"])
        if grid is None:
            if s["cells"]:
                st["no truth"] += 1
            continue
        rows = [(i, r) for i, r in enumerate(grid) if any(truth.sp(c) for c in r)]
        hidden = s["state"] != "visible"; got = sec.get(s["name"])
        if not rows:
            continue
        st["sheets"] += 1
        if hidden:
            hid["hidden sheets"] += 1; hid["hidden sheets given"] += bool(got); hid["hidden sheets told"] += ("[sheet · hidden in the file · %s]" % s["name"].strip()) in whole
        if got is None:
            st["sheets absent" + (" (hidden)" if hidden else "")] += 1
            if not hidden:
                ex["absent"].append(s["name"])
                st["cells"] += sum(bool(truth.sp(c)) for _, r in rows for c in r); st["cells missing"] += sum(bool(truth.sp(c)) for _, r in rows for c in r)
            continue
        G = [[truth.sp(c.replace("\ue010", " ").replace("\ue012", " ")) for c in r] for r in got]; G = [r for r in G if any(r)]
        # rows side by side: the next output row, of up to 60, that shares the most cells (a cell is the same in any of its looks)
        T = {(i, c): canon(v) | rawcanon(s["cells"].get((i, c))) for i, r in rows for c, v in enumerate(r) if truth.sp(v)}
        U = [[canon(x) if x else frozenset() for x in g] for g in G]; US = [frozenset().union(*u) if u else frozenset() for u in U]; UN = [sum(bool(u) and x not in ("0", "-", "0.0", "0.00") for u, x in zip(us, g)) for us, g in zip(U, G)]   # (a sheet may not show its zeros)
        j, pair = 0, []
        for i, r in rows:
            cs = [(c, truth.sp(v), s["cells"].get((i, c))) for c, v in enumerate(r) if truth.sp(v)]; best = (0, None)
            for q in range(j, min(j + 60, len(G))):
                sc = sum(not T[i, c].isdisjoint(US[q]) for c, v, raw in cs) / max(len(cs), UN[q])
                if sc > best[0]:
                    best = (sc, q)
                if sc > .99:
                    break
            pair.append((i, cs, best[1] if best[0] >= .34 else None))
            if best[0] >= .34:
                j = best[1] + 1
        # a sheet's columns in the output: the column where most of its values stand
        votes = collections.defaultdict(collections.Counter)
        for i, cs, q in pair:
            if q is not None:
                for c, v, raw in cs:
                    for y, g in enumerate(U[q]):
                        if g and not T[i, c].isdisjoint(g):
                            votes[c][y] += 1
        col = {}
        for c in sorted(votes):
            col[c] = max(votes[c], key=lambda y: (votes[c][y], -abs(y - c)))
        eq = lambda sh, raw, g: bool(g) and (judge(sh, raw, g) not in ("wrong", "missing", "text differs"))
        hr = set(s["hrows"]); hc = {c for a, b in s["hcols"] for c in range(a, min(b, a + 2000) + 1)}
        for i, cs, q in pair:
            for c, v, raw in cs:
                h = "row" if i in hr else "col" if c in hc else ""
                if q is None:
                    verdict, g = "missing", ""
                else:
                    y = col.get(c, c); g = G[q][y] if y < len(G[q]) else ""; verdict = judge(v, raw, g)
                    if verdict in ("wrong", "missing", "text differs") and any(eq(v, raw, x) for x in G[q]):
                        verdict = "in another column"
                if h:
                    hid["cells in a hidden " + h] += 1; hid["given of a hidden " + h] += verdict != "missing"
                    if verdict == "missing":
                        continue
                st["cells"] += 1; st["cells " + verdict] += 1
                if raw and raw[3]:
                    st["formula cells"] += 1
                if verdict not in ("as shown",) and len(ex[verdict]) < 14:
                    ex[verdict].append("%s!R%dC%d shown %r, stored %r, got %r" % (s["name"], i + 1, c + 1, v[:40], (raw or ("", ""))[1][:24], g[:40]))
        nc = [x for x in s["nocache"]]
        for i, c in nc:
            st["formulas with no stored value"] += 1
            q = next((q for a, cs, q in pair if a == i), None); y = col.get(c, c); g = G[q][y] if q is not None and y < len(G[q]) else ""
            st["... given empty"] += not g
        used = {q for _, _, q in pair if q is not None}; st["output rows not matched"] += len(G) - len(used)
        if len(G) > len(used):
            ex["rows not matched"] += [" | ".join(r)[:120] for k, r in enumerate(G) if k not in used][:5]
        st["merges"] += len(s["merges"])
    st["sheets with hidden rows or columns told"] = len({x for x in re.findall(r"(?m)^\[(?:rows|columns) · hidden in the file · [^\n]* · ([^\n]*)\]$", whole)})
    has = Has([t for p in ps for t in toks(ptext(p))])
    res["comments"] = rate(has(t) for s in o["sheets"] for _, t in s["comments"]); res["boxes"] = rate(has(t) for s in o["sheets"] for t in s["boxes"]); res["charts"] = rate(has(t) for t in o["charts"]); res["headers"] = rate(has(t) for t in o["headers"])
    res["sheets"] = dict(st); res["hidden"] = dict(hid); detail["cells"] = dict(ex)


def score(f, way, O):
    k = f["kind"]; d = "%s/out/%s/%s" % (O, way.split(":")[0], f["id"]); run = json.load(open(d + "/run.json")); res = {"id": f["id"], "kind": k, "way": way, "sec": run["sec"], "rc": run["rc"]}; detail = {}
    p = d + ("/core.md" if way.endswith(":core") else "/content.md"); md = open(p, encoding="utf8").read() if os.path.exists(p) else ""; answer = open(d + "/answer.txt", encoding="utf8").read() if os.path.exists(d + "/answer.txt") else ""
    head = answer.split("── content.md")[0]; m = re.match(r"read-page · (\S+)", head); res["status"] = m.group(1) if m else ""; res["said"] = [x[:300] for x in head.split("\n") if re.match(r"(advice|document|note|status|limit|reason)", x)]
    if not md.strip():
        res["empty"] = 1
    lo = O + "/lo/" + f["id"]; t, kind = O + "/" + f["path"], k
    if k in ("rtf", "doc"):
        t, kind = lo + "/" + f["id"] + ".odt", "odt"
    elif k == "ppt":
        t, kind = lo + "/" + f["id"] + ".odp", "odp"
    elif k == "xls":
        t, kind = lo + "/" + f["id"] + ".xlsx", "xlsx"
    if not os.path.exists(t):
        res["no truth"] = 1; return res, detail
    o = truth.parse(t, kind); ps, urls = parts(md, k, way)
    if "sheets" in o:
        sheets(o, ps, kind, res, detail, md, head, lo, way)
    else:
        bad = orphans(md)
        if bad and not PLAIN[0]:
            res["orphan marks"] = len(bad); md = re.sub(r"\[\^([^\]\s]+)\](?!:)", lambda m: "" if m.group(1) in bad else m.group(0), md); ps, urls = parts(md, k, way)
        words(o, ps, kind, res, detail); headings(o, ps, kind, res, detail); lists(o, ps, kind, res, detail); tables(o, ps, kind, res, detail); hung(o, ps, kind, res, detail, urls, head)
        res["pics"] = [len(re.findall(r"\[img #", md.split("## Pictures not in the text")[0])), len(re.findall(r"\[img #", md)), sum(b["k"] == "img" for b in o["blocks"]) + sum(c.get("pics", 0) for b in o["blocks"] if b["k"] == "t" for c in b["cells"])]
        res["hidden slides"] = [sum(1 for b in o["blocks"] if b["k"] == "slide" and b.get("hidden")), bool(re.search(r"(?i)hidden", answer))]
    return res, detail


def one(a):
    f, way, O = a
    try:
        return score(f, way, O)
    except Exception as e:
        import traceback
        return {"id": f["id"], "kind": f["kind"], "way": way, "crash": traceback.format_exc()[-700:]}, {}


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    O = sys.argv[1]; WAYS = sys.argv[2].split(","); K = sys.argv[3:]; fs = [f for f in json.load(open(O + "/files.json", encoding="utf8")) if not K or f["kind"] in K]
    jobs = [(f, w, O) for f in fs for w in WAYS if os.path.exists("%s/out/%s/%s/%s" % (O, w.split(":")[0], f["id"], "core.md" if w.endswith(":core") else "run.json"))]
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, jobs, chunksize=2))
    json.dump([a for a, b in out], open(O + "/scores%s.json" % ("-" + "-".join(K) if K else ""), "w", encoding="utf8"), ensure_ascii=False, indent=1, default=str)
    json.dump({"%s %s" % (a["way"], a["id"]): b for a, b in out}, open(O + "/details%s.json" % ("-" + "-".join(K) if K else ""), "w", encoding="utf8"), ensure_ascii=False, indent=1, default=str)
    for a, b in out:
        if a.get("crash"):
            print(a["id"], a["way"], a["crash"].strip().split("\n")[-1])
    print(len(out), "scored")
