"""The truth of a document from its own XML, by a parser of this measurement alone (stdlib). Shares no code with either way.
parse(path, kind) -> {"blocks", "notes", "comments", "deleted", "headers", "speaker", "links", "boxes", "hidden", "nav", "math", "charts", "sheets"...}
A block: {"k": "h"|"p"|"li"|"t"|"img"|"slide"|"sheet", "text", "lvl", ...}; a table: {"cells": [{"r","c","rs","cs","t"}], "nr", "nc"}."""
import io, json, posixpath, re, sys, zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
V = "{urn:schemas-microsoft-com:vml}"


def sp(s):
    return re.sub(r"\s+", " ", s or "").strip()


def new():
    return {"blocks": [], "notes": [], "comments": [], "deleted": [], "inserted": [], "headers": [], "footers": [], "speaker": [], "links": [],
            "boxes": [], "hidden": [], "nav": [], "math": [], "charts": [], "alts": [], "hidden_slides": []}


class Zip:
    def __init__(self, path):
        self.z = zipfile.ZipFile(io.BytesIO(open(path, "rb").read())); self.names = {n.replace("\\", "/"): n for n in self.z.namelist()}

    def xml(self, name):
        if name not in self.names:
            return None
        b = self.z.read(self.names[name])
        b = b.replace(b"http://purl.oclc.org/ooxml/wordprocessingml/main", W[1:-1].encode()).replace(b"http://purl.oclc.org/ooxml/drawingml/main", A[1:-1].encode()) \
             .replace(b"http://purl.oclc.org/ooxml/presentationml/main", P[1:-1].encode()).replace(b"http://purl.oclc.org/ooxml/spreadsheetml/main", S[1:-1].encode()) \
             .replace(b"http://purl.oclc.org/ooxml/officeDocument/relationships", R[1:-1].encode())
        return ET.fromstring(b)

    def rels(self, name):
        d, b = posixpath.split(name); x = self.xml("%s/_rels/%s.rels" % (d, b) if d else "_rels/%s.rels" % b); out = {}
        for r in (x if x is not None else []):
            t = r.get("Target") or ""
            if r.get("TargetMode") != "External":
                t = t.lstrip("/") if t.startswith("/") else posixpath.normpath(posixpath.join(d, t))
            out[r.get("Id")] = (r.get("Type", "").rsplit("/", 1)[-1], t, r.get("TargetMode") == "External")
        return out


def alltext(el, tags=(A + "t",)):
    return sp(" ".join(t.text or "" for t in el.iter() if t.tag in tags))


def chart_text(x):
    """what a chart shows as words: titles, series and category names (not its numbers)"""
    if x is None:
        return ""
    c = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
    out = [t.text or "" for t in x.iter(A + "t")]
    for s in x.iter(c + "strCache"):
        out += [v.text or "" for v in s.iter(c + "v")]
    return sp(" ".join(dict.fromkeys(out)))


# ------------------------------------------------------------------ Word
class Docx:
    def __init__(self, path):
        self.z = Zip(path); self.o = new()
        rr = self.z.rels(""); self.main = next(t for k, t, e in rr.values() if k == "officeDocument"); self.base = posixpath.dirname(self.main)
        self.rel = self.z.rels(self.main); self.part = {}
        for k, t, e in self.rel.values():
            self.part.setdefault(k, []).append(t)
        self.styles, self.default = {}, None
        st = self.z.xml((self.part.get("styles") or ["x"])[0])
        for s in (st.iter(W + "style") if st is not None else []):
            ppr = s.find(W + "pPr"); g = lambda q: (ppr.find(q) if ppr is not None else None)
            n = g(W + "numPr"); rpr = s.find(W + "rPr")
            self.styles[s.get(W + "styleId")] = {
                "name": (s.find(W + "name").get(W + "val") if s.find(W + "name") is not None else ""),
                "base": (s.find(W + "basedOn").get(W + "val") if s.find(W + "basedOn") is not None else None),
                "out": (int(g(W + "outlineLvl").get(W + "val")) if g(W + "outlineLvl") is not None else None),
                "num": ((n.find(W + "numId").get(W + "val") if n.find(W + "numId") is not None else None, n.find(W + "ilvl").get(W + "val") if n.find(W + "ilvl") is not None else "0") if n is not None else None),
                "vanish": rpr is not None and rpr.find(W + "vanish") is not None and rpr.find(W + "vanish").get(W + "val") not in ("0", "false")}
        self.fmt = {}
        nu = self.z.xml((self.part.get("numbering") or ["x"])[0])
        if nu is not None:
            ab = {a.get(W + "abstractNumId"): {l.get(W + "ilvl"): (l.find(W + "numFmt").get(W + "val") if l.find(W + "numFmt") is not None else "decimal") for l in a.iter(W + "lvl")} for a in nu.iter(W + "abstractNum")}
            for n in nu.iter(W + "num"):
                self.fmt[n.get(W + "numId")] = ab.get(n.find(W + "abstractNumId").get(W + "val"), {})
        self.notes = {}
        for kind in ("footnotes", "endnotes"):
            x = self.z.xml((self.part.get(kind) or ["x"])[0])
            for n in (x if x is not None else []):
                if n.get(W + "type") in (None, "normal"):
                    self.notes[kind[:-1], n.get(W + "id")] = self.plain(n)
        self.comm = {}
        x = self.z.xml((self.part.get("comments") or ["x"])[0])
        for n in (x if x is not None else []):
            self.comm[n.get(W + "id")] = self.plain(n)
        self.recent = []
        body = self.z.xml(self.main).find(W + "body")
        self.walk(body, self.o["blocks"], False)
        for kind, key in (("header", "headers"), ("footer", "footers")):
            for t in dict.fromkeys(self.part.get(kind, [])):
                x = self.z.xml(t)
                s = self.plain(x) if x is not None else ""
                if s and s not in self.o[key]:
                    self.o[key].append(s)

    def plain(self, el):
        """paragraphs' text of a note, a comment, a header: no deletions, a drawing once"""
        keep, self.o = getattr(self, "o", None), new(); rec, self.recent = getattr(self, "recent", []), []
        b = []; self.walk(el, b, False); got = self.o; self.o, self.recent = keep, rec
        out = []
        for x in b:
            out += [x["text"]] if "text" in x else [c["t"] for c in x.get("cells", [])]
        return sp(" ".join(out + got["boxes"]))

    def up(self, sid, key):
        seen = set()
        while sid in self.styles and sid not in seen:
            seen.add(sid); s = self.styles[sid]
            if key == "head":
                m = re.match(r"(?i)^(?:heading|titre|überschrift|título|заголовок) ?([1-9])$", s["name"] or "")
                if m:
                    return int(m.group(1))
                if s["out"] is not None:
                    return s["out"] + 1 if s["out"] < 9 else None
                if (s["name"] or "").lower() == "title":
                    return 0
            elif s[key] is not None and s[key] is not False:
                return s[key]
            sid = s["base"]
        return None

    def runs(self, el, out, dele=False):
        for ch in el:
            t = ch.tag
            if t in (W + "pPr", W + "rPr", W + "sdtPr", W + "instrText"):
                if t == W + "instrText":
                    m = re.search(r'HYPERLINK\s+"([^"]+)"', ch.text or "")
                    if m:
                        self.o["links"].append({"url": m.group(1), "text": ""})
                continue
            if t in (W + "del", W + "moveFrom"):
                b = []; self.runs(ch, b, True); s = sp("".join(b))
                if s:
                    self.o["deleted"].append(s)
            elif t == W + "ins" and not dele:
                b = []; self.runs(ch, b); out += b
                if sp("".join(b)):
                    self.o["inserted"].append(sp("".join(b)))
            elif t == W + "r":
                rpr = ch.find(W + "rPr"); v = rpr.find(W + "vanish") if rpr is not None else None
                b = []; self.runs(ch, b, dele)
                if v is not None and v.get(W + "val") not in ("0", "false"):
                    self.o["hidden"].append(sp("".join(b)))
                else:
                    out += b
            elif t in (W + "t", W + "delText"):
                if dele == (t == W + "delText") or dele:
                    out.append(ch.text or "")
            elif t in (W + "tab", W + "br", W + "cr", W + "ptab"):
                out.append(" ")
            elif t == W + "noBreakHyphen":
                out.append("-")
            elif t == W + "sym":
                try:
                    c = int(ch.get(W + "char"), 16); out.append("" if c >= 0xF000 else chr(c))
                except (TypeError, ValueError):
                    pass
            elif t in (W + "footnoteReference", W + "endnoteReference") and not dele:
                k = t[len(W):].replace("Reference", "")
                body = self.notes.get((k, ch.get(W + "id")))
                if body is not None:
                    self.o["notes"].append({"type": k, "text": body, "ctx": sp("".join(out))[-60:]})
                    out.append("\ue010")
            elif t == W + "commentReference":
                b = self.comm.get(ch.get(W + "id"))
                if b:
                    self.o["comments"].append({"text": b, "ctx": sp("".join(out))[-60:]})
            elif t == W + "hyperlink":
                n0 = len(out); self.runs(ch, out, dele); r = self.rel.get(ch.get(R + "id"))
                if r and r[2]:
                    self.o["links"].append({"url": r[1] + ("#" + ch.get(W + "anchor") if ch.get(W + "anchor") else ""), "text": sp("".join(out[n0:]))})
            elif t in (M + "oMath", M + "oMathPara"):
                self.o["math"].append(alltext(ch, (M + "t",))); out.append("\ue011")
            elif t == MC + "AlternateContent":
                c = ch.find(MC + "Choice"); c = c if c is not None else ch.find(MC + "Fallback")
                if c is not None:
                    self.runs(c, out, dele)
            elif t in (W + "drawing", W + "pict", W + "object"):
                self.drawing(ch, out)
            else:
                self.runs(ch, out, dele)

    def drawing(self, el, out):
        for a in el.iter():
            if a.tag.endswith("}docPr") and (a.get("descr") or a.get("title")):
                self.o["alts"].append(sp(a.get("descr") or a.get("title")))
            if a.tag.endswith("}chart") and a.get(R + "id") in self.rel:
                self.o["charts"].append(chart_text(self.z.xml(self.rel[a.get(R + "id")][1]))); out.append("\ue013")
            if a.tag.endswith("}relIds") and a.get(R + "dm") in self.rel:
                x = self.z.xml(self.rel[a.get(R + "dm")][1])
                self.o["charts"].append(alltext(x) if x is not None else "")

        def boxes(e):
            for c in e:
                if c.tag == MC + "AlternateContent":
                    k = c.find(MC + "Choice"); boxes(k if k is not None else c.find(MC + "Fallback") if c.find(MC + "Fallback") is not None else [])
                elif c.tag == W + "txbxContent":
                    b = []; self.walk(c, b, True)
                    s = sp(" ".join(x["text"] if "text" in x else " ".join(y["t"] for y in x.get("cells", [])) for x in b))
                    if s:
                        self.o["boxes"].append(s); self.pending.append((s, b))
                elif c.tag in (A + "blip", V + "imagedata"):
                    self.pics += 1; out.append("\ue012")
                else:
                    boxes(c)
        boxes(el)

    pending, pics = [], 0

    def para(self, p):
        out = []; self.runs(p, out); return "".join(out)

    def walk(self, el, blocks, inbox):
        for ch in el:
            if ch.tag == W + "p":
                mark = ch.find(W + "pPr"); keep, self.pending = self.pending, []; pk, self.pics = self.pics, 0
                raw = self.para(ch); text = sp(re.sub("[\ue010-\ue013]", " ", raw)); box, self.pending = self.pending, keep; pics, self.pics = self.pics, pk
                g = lambda q: mark.find(q) if mark is not None else None
                sid = g(W + "pStyle").get(W + "val") if g(W + "pStyle") is not None else None
                lvl = self.up(sid, "head")
                if g(W + "outlineLvl") is not None:
                    v = int(g(W + "outlineLvl").get(W + "val")); lvl = v + 1 if v < 9 else None
                n = g(W + "numPr"); num = None
                if n is not None:
                    i, l = n.find(W + "numId"), n.find(W + "ilvl"); num = (i.get(W + "val") if i is not None else "0", l.get(W + "val") if l is not None else "0")
                else:
                    num = self.up(sid, "num")
                if num and num[0] in (None, "0"):
                    num = None
                if text:
                    b = {"k": "p", "text": text}
                    if lvl is not None:
                        b.update(k="h", lvl=lvl, num=bool(num), style=(self.styles.get(sid) or {}).get("name"))
                    elif num and self.fmt.get(num[0], {}).get(num[1], "decimal") != "none":
                        b.update(k="li", lvl=int(num[1]), num=self.fmt.get(num[0], {}).get(num[1], "decimal") != "bullet")
                    if inbox:
                        b["box"] = 1
                    blocks.append(b)
                for i in range(pics):
                    blocks.append({"k": "img", "ctx": text[-60:]})
                for s, bb in box:
                    for x in bb:
                        x["box"] = 1
                    blocks.extend(bb)
            elif ch.tag == W + "tbl":
                blocks.append(self.table(ch))
            elif ch.tag in (W + "sdt", W + "sdtContent", W + "customXml", W + "ins", W + "smartTag", W + "moveTo"):
                self.walk(ch, blocks, inbox)
            elif ch.tag == MC + "AlternateContent":
                c = ch.find(MC + "Choice"); self.walk(c if c is not None else [], blocks, inbox)

    def table(self, el):
        cells, r, width, nested = [], -1, 0, [0]; open_ = {}

        def kids(e, tag):
            for c in e:
                if c.tag == tag:
                    yield c
                elif c.tag in (W + "sdt", W + "sdtContent", W + "customXml", W + "ins"):
                    yield from kids(c, tag)
        for tr in kids(el, W + "tr"):
            pr = tr.find(W + "trPr")
            if pr is not None and pr.find(W + "del") is not None:
                self.o["deleted"].append(self.plain(tr)); continue
            r += 1; c = int(pr.find(W + "gridBefore").get(W + "val")) if pr is not None and pr.find(W + "gridBefore") is not None else 0
            for tc in kids(tr, W + "tc"):
                q = tc.find(W + "tcPr"); f = lambda n: q.find(W + n) if q is not None else None
                cs = int(f("gridSpan").get(W + "val")) if f("gridSpan") is not None else 1
                vm = f("vMerge"); cont = vm is not None and vm.get(W + "val") in (None, "continue")
                b = []; self.walk(tc, b, False)
                txt = []
                for x in b:
                    if x["k"] == "t":
                        nested[0] += 1; txt += [y["t"] for y in x["cells"]]
                    elif "text" in x:
                        txt.append(x["text"])
                t = sp(" ".join(txt))
                if cont and c in open_ and not t:
                    open_[c]["rs"] = r - open_[c]["r"] + 1
                else:
                    cell = {"r": r, "c": c, "rs": 1, "cs": cs, "t": t, "pics": sum(x["k"] == "img" for x in b)}
                    cells.append(cell); open_[c] = cell
                c += cs
            width = max(width, c)
        return {"k": "t", "cells": cells, "nr": r + 1, "nc": width, "nested": nested[0]}


# ------------------------------------------------------------------ PowerPoint
def pptx(path):
    z, o = Zip(path), new(); main = next(t for k, t, e in z.rels("").values() if k == "officeDocument"); rel = z.rels(main)
    n = 0
    for s in z.xml(main).iter(P + "sldId"):
        part = rel[s.get(R + "id")][1]; x = z.xml(part)
        if x is None:
            continue
        n += 1; sr = z.rels(part); o["blocks"].append({"k": "slide", "n": n, "hidden": x.get("show") in ("0", "false")})

        def paras(tx):
            for p in tx.iter(A + "p"):
                out = []
                for r in p:
                    if r.tag == A + "br":
                        out.append(" ")
                    elif r.tag in (A + "r", A + "fld"):
                        out.append("".join(t.text or "" for t in r.iter(A + "t")))
                        for h in r.iter(A + "hlinkClick"):
                            q = sr.get(h.get(R + "id"))
                            if q and q[2]:
                                o["links"].append({"url": q[1], "text": sp(out[-1])})
                    elif r.tag == MC + "AlternateContent" or r.tag.startswith("{http://schemas.microsoft.com/office/drawing/2010/main}"):
                        ts = [t.text or "" for t in r.iter(M + "t")]
                        if ts:
                            o["math"].append(sp(" ".join(ts[:len(ts)])))
                pr = p.find(A + "pPr")
                yield sp("".join(out)), int(pr.get("lvl") or 0) if pr is not None else 0, pr is not None and (pr.find(A + "buChar") is not None or pr.find(A + "buAutoNum") is not None)

        def tree(e):
            for c in e:
                if c.tag == P + "grpSp":
                    tree(c)
                elif c.tag == MC + "AlternateContent":
                    k = c.find(MC + "Choice"); tree(k if k is not None else [])
                elif c.tag == P + "sp":
                    ph = c.find(P + "nvSpPr/" + P + "nvPr/" + P + "ph"); kind = (ph.get("type") or "body") if ph is not None else ""
                    tx = c.find(P + "txBody")
                    if tx is None:
                        continue
                    ps = [q for q in paras(tx) if q[0]]
                    if kind in ("sldNum", "dt", "ftr", "hdr"):
                        o["footers"] += [q[0] for q in ps]; continue
                    if kind in ("title", "ctrTitle"):
                        if ps:
                            o["blocks"].append({"k": "h", "lvl": 1, "text": sp(" ".join(q[0] for q in ps)), "slide": n})
                        continue
                    for t, l, bu in ps:
                        o["blocks"].append({"k": "li" if bu or (kind == "body" and ph.get("idx")) and len(ps) > 1 else "p", "sure": bu, "lvl": l, "text": t, "slide": n})
                elif c.tag == P + "pic":
                    d = next((a for a in c.iter(P + "cNvPr")), None)
                    if d is not None and d.get("descr"):
                        o["alts"].append(sp(d.get("descr")))
                    o["blocks"].append({"k": "img", "slide": n, "ctx": ""})
                elif c.tag == P + "graphicFrame":
                    tb = next(c.iter(A + "tbl"), None)
                    if tb is not None:
                        cells, r = [], -1; w = 0
                        for tr in tb.iter(A + "tr"):
                            r += 1; k = 0
                            for tc in tr.iter(A + "tc"):
                                if tc.get("hMerge") not in ("1", "true") and tc.get("vMerge") not in ("1", "true"):
                                    cells.append({"r": r, "c": k, "rs": int(tc.get("rowSpan") or 1), "cs": int(tc.get("gridSpan") or 1), "t": sp(" ".join(q[0] for q in paras(tc)))})
                                k += 1
                            w = max(w, k)
                        o["blocks"].append({"k": "t", "cells": cells, "nr": r + 1, "nc": w, "slide": n, "nested": 0})
                    for a in c.iter():
                        if a.tag.endswith("}chart") and a.get(R + "id") in sr:
                            o["charts"].append(chart_text(z.xml(sr[a.get(R + "id")][1])))
                        if a.tag.endswith("}relIds") and a.get(R + "dm") in sr:
                            q = z.xml(sr[a.get(R + "dm")][1]); o["charts"].append(alltext(q) if q is not None else "")
        tree(x.find(P + "cSld/" + P + "spTree"))
        for k, t, e in sr.values():
            if k == "notesSlide":
                y = z.xml(t); nt = []
                for c in (y.iter(P + "sp") if y is not None else []):
                    ph = c.find(P + "nvSpPr/" + P + "nvPr/" + P + "ph")
                    if ph is not None and (ph.get("type") or "body") == "body" and c.find(P + "txBody") is not None:
                        nt.append(sp(" ".join("".join(t.text or "" for t in p.iter(A + "t")) for p in c.iter(A + "p"))))
                if sp(" ".join(nt)):
                    o["speaker"].append({"slide": n, "text": sp(" ".join(nt))})
            elif k == "comments":
                y = z.xml(t)
                for c in (y.iter() if y is not None else []):
                    if c.tag == P + "text" and sp(c.text):
                        o["comments"].append({"text": sp(c.text), "ctx": "", "slide": n})
                    elif c.tag.endswith("}cm") and "2018" in c.tag and alltext(c):
                        o["comments"].append({"text": alltext(c), "ctx": "", "slide": n})
    return o


# ------------------------------------------------------------------ OpenDocument (also what LibreOffice makes of RTF, DOC, PPT)
NS = {"draw": "drawing", "number": "datastyle", "svg": "svg-compatible", "fo": "xsl-fo-compatible"}


def q(ns, n):
    return "{urn:oasis:names:tc:opendocument:xmlns:%s:1.0}%s" % (NS.get(ns, ns), n)


XL = "{http://www.w3.org/1999/xlink}href"


class Odf:
    def __init__(self, path, kind):
        z = Zip(path); self.o = new(); x = z.xml("content.xml"); st = z.xml("styles.xml"); self.lists, self.st = {}, {}
        for root in (st, x):
            for s in (root.iter(q("text", "list-style")) if root is not None else []):
                self.lists[s.get(q("style", "name"))] = {l.get(q("text", "level")): l.tag == q("text", "list-level-style-number") and bool(l.get(q("style", "num-format"))) for l in s if l.get(q("text", "level"))}
            for s in (root.iter(q("style", "style")) if root is not None else []):
                self.st[s.get(q("style", "name"))] = s
        self.slide = None; body = x.find(q("office", "body"))[0]
        tr = next(body.iter(q("text", "tracked-changes")), None)
        for d in (tr.iter(q("text", "deletion")) if tr is not None else []):
            t = sp(" ".join(self.inline(p) for p in d.iter() if p.tag in (q("text", "p"), q("text", "h"))))
            if t:
                self.o["deleted"].append(t)
        if kind == "odp":
            n = 0
            for pg in body.iter(q("draw", "page")):
                n += 1; self.slide = n; s = self.st.get(pg.get(q("draw", "style-name"))); pr = s.find(q("style", "drawing-page-properties")) if s is not None else None
                self.o["blocks"].append({"k": "slide", "n": n, "hidden": pr is not None and pr.get(q("presentation", "visibility")) == "hidden"})
                for c in pg:
                    if c.tag == q("presentation", "notes"):
                        t = []
                        for f in c.iter(q("draw", "frame")):
                            if f.get(q("presentation", "class")) == "notes" or f.get(q("presentation", "class")) is None:
                                t += [self.inline(p) for p in f.iter() if p.tag in (q("text", "p"), q("text", "h"))]
                        if sp(" ".join(t)):
                            self.o["speaker"].append({"slide": n, "text": sp(" ".join(t))})
                    else:
                        self.shape(c, self.o["blocks"])
        else:
            self.walk(body, self.o["blocks"], 0, None)
            for mp in (st.iter(q("style", "master-page")) if st is not None else []):
                for c in mp:
                    key = "headers" if "header" in c.tag else "footers"; t = sp(" ".join(self.inline(p) for p in c.iter() if p.tag in (q("text", "p"), q("text", "h"))))
                    if t and t not in self.o[key]:
                        self.o[key].append(t)

    def shape(self, c, blocks):
        tag = c.tag
        if tag in (q("draw", "g"), q("draw", "a")):
            if tag == q("draw", "a") and c.get(XL):
                self.o["links"].append({"url": c.get(XL), "text": ""})
            for k in c:
                self.shape(k, blocks)
        elif tag == q("draw", "frame") and c.get(q("presentation", "class")) in ("title",):
            t = sp(" ".join(self.inline(p) for p in c.iter() if p.tag in (q("text", "p"), q("text", "h"))))
            if t:
                blocks.append({"k": "h", "lvl": 1, "text": t, "slide": self.slide})
        elif tag == q("office", "annotation"):
            self.note(c, "")
        elif tag.startswith(q("draw", "")[:-1]):
            b, first = [], True
            for k in c:
                if k.tag in (q("svg", "title"), q("svg", "desc")):
                    self.o["alts"].append(sp(k.text))
                elif k.tag == q("draw", "image"):
                    if first and not (c.find(q("table", "table")) is not None):
                        blocks.append({"k": "img", "ctx": "", "slide": self.slide})
                    first = False
                elif k.tag == q("draw", "text-box"):
                    self.walk(k, b, 0, None)
                elif k.tag == q("table", "table"):
                    b.append(self.table(k))
                elif k.tag in (q("text", "p"), q("text", "h"), q("text", "list")):
                    self.walk([k], b, 0, None)
            for y in b:
                if self.slide:
                    y["slide"] = self.slide
                else:
                    y["box"] = 1
            if not self.slide and b:
                s = sp(" ".join(y["text"] if "text" in y else " ".join(u["t"] for u in y.get("cells", [])) for y in b))
                if s:
                    self.o["boxes"].append(s)
            blocks += b

    def note(self, el, ctx):
        t = sp(" ".join(self.inline(p) for p in el.iter() if p.tag in (q("text", "p"), q("text", "h"))))
        if t:
            self.o["comments"].append({"text": t, "ctx": ctx[-60:]})

    def inline(self, el, late=None):
        """a paragraph's own text; what hangs on it (frames) goes to `late`"""
        out = [el.text or ""]
        for c in el:
            t = c.tag
            if t == q("text", "s"):
                out.append(" " * int(c.get(q("text", "c")) or 1))
            elif t in (q("text", "tab"), q("text", "line-break")):
                out.append(" ")
            elif t == q("text", "note"):
                b = c.find(q("text", "note-body")); s = sp(" ".join(self.inline(p) for p in b.iter() if p.tag in (q("text", "p"), q("text", "h"))))
                self.o["notes"].append({"type": c.get(q("text", "note-class")), "text": s, "ctx": sp("".join(out))[-60:]})
                out.append("\ue010")
            elif t == q("office", "annotation"):
                self.note(c, sp("".join(out)))
            elif t in (q("text", "ruby"),):
                out.append(self.inline(c.find(q("text", "ruby-base"))))
            elif t == q("text", "a"):
                s = self.inline(c, late)
                if c.get(XL) and not c.get(XL).startswith("#"):
                    self.o["links"].append({"url": c.get(XL), "text": sp(s)})
                out.append(s)
            elif t.startswith(q("draw", "")[:-1]):
                if late is not None:
                    late.append(c)
            elif t in (q("text", "tracked-changes"), q("office", "annotation-end"), q("text", "bookmark"), q("text", "soft-page-break")):
                pass
            else:
                out.append(self.inline(c, late))
            out.append(c.tail or "")
        return "".join(out)

    def walk(self, el, blocks, depth, lst):
        for c in el:
            t = c.tag
            if t in (q("text", "p"), q("text", "h")):
                late = []; s = sp(re.sub("[\ue010-\ue013]", " ", self.inline(c, late)))
                if s:
                    b = {"k": "p", "text": s}
                    if t == q("text", "h"):
                        b.update(k="h", lvl=int(c.get(q("text", "outline-level")) or 1))
                    elif depth:
                        b.update(k="li", lvl=depth - 1, num=self.lists.get(lst, {}).get(str(depth), False))
                    if self.slide:
                        b["slide"] = self.slide
                    blocks.append(b)
                for f in late:
                    n = len(blocks); self.shape(f, blocks)
                    for y in blocks[n:]:
                        if y["k"] == "img":
                            y["ctx"] = s[-60:]
            elif t == q("text", "list"):
                name = c.get(q("text", "style-name")) or lst
                for li in c:
                    self.walk(li, blocks, depth + 1, name) if li.tag == q("text", "list-item") else self.walk(li, blocks, 0, name)
            elif t == q("table", "table"):
                blocks.append(self.table(c))
            elif t in (q("text", "section"), q("text", "index-body"), q("text", "index-title"), q("text", "table-of-content"), q("text", "bibliography"), q("text", "illustration-index"),
                       q("text", "alphabetical-index"), q("text", "table-index"), q("text", "user-index"), q("text", "numbered-paragraph")):
                if t == q("text", "section") and c.get(q("text", "display")) == "none":
                    self.o["hidden"].append(sp(" ".join(self.inline(p) for p in c.iter(q("text", "p"))))); continue
                self.walk(c, blocks, depth, lst)
            elif t.startswith(q("draw", "")[:-1]):
                self.shape(c, blocks)

    def table(self, el):
        cells, r, width, nested = [], 0, 0, 0

        def rows(e):
            for c in e:
                if c.tag == q("table", "table-row"):
                    yield c
                elif c.tag in (q("table", "table-header-rows"), q("table", "table-rows"), q("table", "table-row-group")):
                    yield from rows(c)
        for tr in rows(el):
            c = 0
            for tc in tr:
                rep = int(tc.get(q("table", "number-columns-repeated")) or 1)
                if tc.tag == q("table", "table-cell"):
                    b = []; self.walk(tc, b, 0, None); txt = []
                    for x in b:
                        if x["k"] == "t":
                            nested += 1; txt += [y["t"] for y in x["cells"]]
                        elif "text" in x:
                            txt.append(x["text"])
                    for i in range(min(rep, 200)):
                        cells.append({"r": r, "c": c + i, "rs": int(tc.get(q("table", "number-rows-spanned")) or 1), "cs": int(tc.get(q("table", "number-columns-spanned")) or 1), "t": sp(" ".join(txt))})
                elif tc.tag != q("table", "covered-table-cell"):
                    continue
                c += rep
            width = max(width, c); r += int(tr.get(q("table", "number-rows-repeated")) or 1)
        return {"k": "t", "cells": cells, "nr": r, "nc": width, "nested": nested}


# ------------------------------------------------------------------ EPUB
class Html(HTMLParser):
    VOID = {"br", "img", "hr", "input", "meta", "link", "col", "area", "base", "wbr", "source", "embed", "param", "track"}

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True); self.root = {"tag": "", "a": {}, "k": []}; self.stack = [self.root]

    def handle_starttag(self, tag, attrs, closed=False):
        e = {"tag": tag.split(":")[-1], "a": {k: v or "" for k, v in attrs}, "k": []}; self.stack[-1]["k"].append(e)
        if tag not in self.VOID and not closed:
            self.stack.append(e)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, True)

    def handle_endtag(self, tag):
        tag = tag.split(":")[-1]
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]; break

    def handle_data(self, d):
        self.stack[-1]["k"].append(d)


def htext(e, skip=()):
    if isinstance(e, str):
        return e
    if e["tag"] in ("script", "style", "head", "rt", "rp") or e["tag"] in skip:
        return ""
    if e["tag"] == "br":
        return " "
    s = "".join(htext(k, skip) for k in e["k"])
    return " " + s + " " if e["tag"] in BLOCK else s


BLOCK = {"p", "div", "li", "td", "th", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "section", "article", "aside", "ul", "ol", "dl", "dt", "dd", "table", "figure", "figcaption", "pre", "header", "footer", "nav", "hr",
         "body", "html", "tbody", "thead", "tfoot", "caption", "address", "main", "center", "math"}


def epub(path):
    z, o = Zip(path), new()
    c = ET.fromstring(z.z.read("META-INF/container.xml")); opf = next(e.get("full-path") for e in c.iter() if e.tag.endswith("}rootfile")); x = ET.fromstring(z.z.read(opf)); d = posixpath.dirname(opf)
    from urllib.parse import unquote
    man = {i.get("id"): i for i in x.iter() if i.tag.endswith("}item")}; docs, ids = [], {}
    for r in (r for r in x.iter() if r.tag.endswith("}itemref")):
        i = man.get(r.get("idref"))
        if i is None or "html" not in (i.get("media-type") or ""):
            continue
        name = posixpath.normpath(posixpath.join(d, unquote(i.get("href"))))
        if name not in z.names:
            continue
        b = z.z.read(z.names[name]); m = re.match(rb'<\?xml[^>]*encoding=["\']([\w-]+)', b.lstrip(b"\xef\xbb\xbf"))
        h = Html(); h.feed(b.decode(m.group(1).decode() if m else "utf-8", "replace").lstrip("\ufeff")); docs.append((name, "nav" in (i.get("properties") or "").split(), h.root))

        def index(e, n=name):
            if isinstance(e, dict):
                for a in ("id", "name"):
                    if e["a"].get(a):
                        ids.setdefault((n, e["a"][a]), e)
                for k in e["k"]:
                    index(k)
        index(h.root)

    def href(e, name):
        u = unquote(e["a"].get("href", "")); f, _, a = u.partition("#")
        return (posixpath.normpath(posixpath.join(posixpath.dirname(name), f)) if f else name), a

    def inline(e, name, out, pics):
        for k in e["k"] if isinstance(e, dict) else []:
            if isinstance(k, str):
                out.append(k); continue
            t = k["tag"]
            if t in ("script", "style", "rt", "rp", "head"):
                continue
            if t == "br":
                out.append(" ")
            elif t in ("img", "image"):
                pics.append(1)
                if k["a"].get("alt"):
                    o["alts"].append(sp(k["a"]["alt"]))
            elif t == "math":
                o["math"].append(sp(htext(k)))
            elif t == "a":
                n0 = len(out); inline(k, name, out, pics); s = sp("".join(out[n0:])); h = k["a"].get("href", "")
                if re.match(r"(?i)https?:|mailto:", h):
                    o["links"].append({"url": h, "text": s})
                elif h and (re.match(r"^[\[(]?(\d{1,4}|[*†‡§]+|[ivxlc]{1,6}|[a-z])[\])]?\.?$", s) or "noteref" in k["a"].get("epub:type", "")):
                    tg = ids.get(href(k, name))
                    if tg is not None:
                        body = tg
                        if len(sp(htext(tg)).split()) < 3:       # the mark itself: its paragraph holds the note
                            body = parent_of(tg) or tg
                        w = sp(htext(body))
                        bare = re.escape(s.strip("[]()."))
                        if "noteref" in k["a"].get("epub:type", "") or (3 <= len(w.split()) <= 900 and re.match(r"^[\[(]?%s[\])]?[.:]?(?!\w)" % bare, w)):
                            o["notes"].append({"type": "footnote", "text": w, "ctx": sp("".join(out[:n0]))[-60:], "mark": s})
            else:
                if t in BLOCK:
                    out.append(" ")
                inline(k, name, out, pics)

    parents = {}

    def link(e):
        for k in e["k"]:
            if isinstance(k, dict):
                parents[id(k)] = e; link(k)

    def parent_of(e):
        while id(e) in parents:
            e = parents[id(e)]
            if e["tag"] in ("p", "li", "div", "td", "aside", "dd", "tr"):
                return e
        return None
    for _, _, r in docs:
        link(r)

    def walk(e, name, blocks, depth, num):
        run, pics = [], []

        def flush():
            s = sp("".join(run)); run.clear()
            if s:
                blocks.append({"k": "li" if depth else "p", "lvl": depth - 1, "num": num, "text": s} if depth else {"k": "p", "text": s})
            for _ in pics:
                blocks.append({"k": "img", "ctx": s[-60:]})
            pics.clear()
        for k in e["k"]:
            if isinstance(k, str):
                run.append(k); continue
            t = k["tag"]
            if t in ("script", "style", "head"):
                continue
            if re.match(r"h[1-6]$", t):
                flush(); out = []; inline(k, name, out, pics); s = sp("".join(out))
                if s:
                    blocks.append({"k": "h", "lvl": int(t[1]), "text": s})
                flush()
            elif t == "table":
                flush(); blocks.append(htable(k, name))
            elif t in ("ul", "ol"):
                flush()
                for li in k["k"]:
                    if isinstance(li, dict):
                        walk(li, name, blocks, depth + 1, t == "ol")
            elif t == "nav":
                flush(); o["nav"].append(sp(htext(k)))
            elif t in BLOCK and t != "math" and any(isinstance(y, dict) and has_block(y) for y in k["k"]) or t in ("body", "html", "section", "article"):
                flush(); walk(k, name, blocks, depth if t not in ("aside",) else 0, num)
            elif t in BLOCK and t != "math":
                flush(); inline(k, name, run, pics); flush()
            else:
                w = {"k": [k]}
                if has_block(k) and t not in ("a", "span", "b", "i", "em", "strong", "small", "sup", "sub", "math"):
                    flush(); walk(k, name, blocks, depth, num)
                else:
                    inline(w, name, run, pics)
        flush()

    def has_block(y):
        return y["tag"] in BLOCK - {"math"} or any(isinstance(k, dict) and has_block(k) for k in y["k"])

    def htable(t, name):
        cells, taken, r, w = [], set(), -1, 0

        def rows(e):
            for k in e["k"]:
                if isinstance(k, dict):
                    if k["tag"] == "tr":
                        yield k
                    elif k["tag"] in ("tbody", "thead", "tfoot"):
                        yield from rows(k)
        nested = 0
        for k in t["k"]:
            if isinstance(k, dict) and k["tag"] == "caption":
                o["blocks"].append({"k": "p", "text": sp(htext(k))})
        for tr in rows(t):
            r += 1; c = 0
            for td in tr["k"]:
                if isinstance(td, dict) and td["tag"] in ("td", "th"):
                    while (r, c) in taken:
                        c += 1
                    f = lambda n: int(re.sub(r"\D", "", td["a"].get(n, "")) or 1) or 1
                    rs, cs = min(f("rowspan"), 500), min(f("colspan"), 100); out = []; pics = []; inline(td, name, out, pics)
                    cells.append({"r": r, "c": c, "rs": rs, "cs": cs, "t": sp("".join(out)), "pics": len(pics)})
                    taken |= {(r + i, c + j) for i in range(rs) for j in range(cs)}; c += cs
            w = max(w, c)
        return {"k": "t", "cells": cells, "nr": r + 1, "nc": w, "nested": nested}
    for name, nav, root in docs:
        if nav:
            o["nav"].append(sp(htext(root)))
        else:
            # a link back from a note to its mark is no note itself
            walk(root, name, o["blocks"], 0, False)
    return o


# ------------------------------------------------------------------ Excel, ODS: what the file itself says of its sheets (values as shown come from LibreOffice)
def col(n):
    c = 0
    for ch in n:
        c = c * 26 + ord(ch) - 64
    return c - 1


def xlsx(path):
    z, o = Zip(path), new(); main = next(t for k, t, e in z.rels("").values() if k == "officeDocument"); rel = z.rels(main); wb = z.xml(main); o["sheets"] = []
    ss = []
    t = next((t for k, t, e in rel.values() if k == "sharedStrings"), None); x = z.xml(t) if t else None
    for si in (x if x is not None else []):
        ss.append("".join((e.text or "") for r in si for e in ([r] if r.tag == S + "t" else r.iter(S + "t") if r.tag == S + "r" else [])))
    fm, xf = {}, []
    t = next((t for k, t, e in rel.values() if k == "styles"), None); x = z.xml(t) if t else None
    if x is not None:
        fm = {f.get("numFmtId"): f.get("formatCode") for f in x.iter(S + "numFmt")}
        cx = x.find(S + "cellXfs"); xf = [f.get("numFmtId") or "0" for f in cx] if cx is not None else []
    pr = wb.find(S + "workbookPr"); o["date1904"] = pr is not None and pr.get("date1904") in ("1", "true")
    for sh in wb.iter(S + "sheet"):
        typ, part, ext = rel.get(sh.get(R + "id"), ("", "", 0)); d = {"name": sh.get("name"), "state": sh.get("state") or "visible", "type": typ, "cells": {}, "merges": [], "hrows": [], "hcols": [], "nocache": [], "formulas": 0, "comments": [], "boxes": []}
        o["sheets"].append(d); x = z.xml(part) if typ == "worksheet" else None
        if x is None:
            continue
        for c in x.iter(S + "col"):
            if c.get("hidden") in ("1", "true"):
                d["hcols"].append((int(c.get("min")) - 1, min(int(c.get("max")), 16384) - 1))
        r = -1
        for row in x.iter(S + "row"):
            r = int(row.get("r")) - 1 if row.get("r") else r + 1; k = -1
            if row.get("hidden") in ("1", "true"):
                d["hrows"].append(r)
            for c in row.iter(S + "c"):
                m = re.match(r"([A-Z]+)(\d+)", c.get("r") or ""); k = col(m.group(1)) if m else k + 1
                v, f, ty, i = c.find(S + "v"), c.find(S + "f"), c.get("t") or "n", c.find(S + "is")
                if f is not None:
                    d["formulas"] += 1
                val = None
                if ty == "inlineStr" and i is not None:
                    val = "".join(e.text or "" for e in i.iter(S + "t"))
                elif v is not None and v.text is not None:
                    val = ss[int(v.text)] if ty == "s" else v.text
                if val is None:
                    if f is not None and (v is None or ty != "str"):
                        d["nocache"].append((r, k))
                    continue
                if val == "":
                    continue
                n = xf[int(c.get("s") or 0)] if int(c.get("s") or 0) < len(xf) else "0"
                d["cells"][r, k] = (("s" if ty in ("s", "str", "inlineStr") else ty), val, fm.get(n, n), f is not None)
        d["merges"] = [m.get("ref") for m in x.iter(S + "mergeCell")]; sr = z.rels(part)
        for k, t, e in sr.values():
            if k == "comments":
                y = z.xml(t)
                for c in (y.iter(S + "comment") if y is not None else []):
                    d["comments"].append((c.get("ref"), sp("".join(a.text or "" for a in c.iter(S + "t")))))
            elif k == "threadedComment":
                pass
            elif k == "drawing":
                y = z.xml(t)
                for p in (y.iter() if y is not None else []):
                    if p.tag.endswith("}txBody") and alltext(p):
                        d["boxes"].append(alltext(p))
                d["pics"] = sum(1 for p in y.iter(A + "blip")) if y is not None else 0
                for k2, t2, e2 in z.rels(t).values():
                    if k2 == "chart":
                        o["charts"].append(chart_text(z.xml(t2)))
            elif k == "hyperlink" and e:
                o["links"].append({"url": t, "text": ""})
        hf = x.find(S + "headerFooter")
        if hf is not None:
            o["headers"] += [sp(re.sub(r'&("[^"]*"|\d+|[A-Z])', " ", e.text or "")) for e in hf if e.text]
    return o


def ods(path):
    z, o = Zip(path), new(); x = z.xml("content.xml"); st = {}; o["sheets"] = []
    for s in x.iter(q("style", "style")):
        p = s.find(q("style", "table-properties"))
        if p is not None:
            st[s.get(q("style", "name"))] = p.get(q("table", "display"))
    h = Odf.__new__(Odf); h.o, h.st, h.lists, h.slide = o, {}, {}, None
    for t in x.find(q("office", "body"))[0].iter(q("table", "table")):
        d = {"name": t.get(q("table", "name")), "state": "hidden" if st.get(t.get(q("table", "style-name"))) == "false" else "visible", "type": "worksheet", "cells": {}, "merges": [], "hrows": [], "hcols": [], "nocache": [], "formulas": 0, "comments": [],
             "boxes": [], "shown": {}, "pics": 0}
        if t.find(q("table", "table-source")) is not None and "file:" in (d["name"] or ""):
            continue                                             # the cache of another file's sheet
        o["sheets"].append(d); r = c = 0
        for e in t.iter(q("table", "table-column")):
            n = int(e.get(q("table", "number-columns-repeated")) or 1)
            if e.get(q("table", "visibility")) in ("collapse", "filter"):
                d["hcols"].append((c, c + n - 1))
            c += n
        sh = t.find(q("table", "shapes"))
        for f in (sh.iter() if sh is not None else []):
            if f.tag in (q("draw", "text-box"), q("draw", "custom-shape")):
                s = sp(" ".join(h.inline(p) for p in f.iter(q("text", "p"))))
                if s:
                    d["boxes"].append(s)
        for tr in t.iter(q("table", "table-row")):
            n = int(tr.get(q("table", "number-rows-repeated")) or 1); hid = tr.get(q("table", "visibility")) in ("collapse", "filter"); c = 0; row = {}
            for tc in tr:
                if tc.tag not in (q("table", "table-cell"), q("table", "covered-table-cell")):
                    continue
                k = int(tc.get(q("table", "number-columns-repeated")) or 1); f = tc.get(q("table", "formula")); an = tc.find(q("office", "annotation"))
                if an is not None:
                    d["comments"].append(("%d,%d" % (r, c), sp(" ".join(h.inline(p) for p in an.iter(q("text", "p"))))))
                txt = sp(" ".join(h.inline(p) for p in tc if p.tag in (q("text", "p"), q("text", "h"))))
                ty = tc.get(q("office", "value-type"))
                if f:
                    d["formulas"] += 1
                    if ty is None and not txt:
                        d["nocache"].append((r, c))
                if (txt or ty) and tc.tag == q("table", "table-cell"):
                    raw = tc.get(q("office", "value")) or tc.get(q("office", "date-value")) or tc.get(q("office", "time-value")) or tc.get(q("office", "boolean-value")) or txt
                    for i in range(min(k, 1024)):
                        row[c + i] = ("s" if ty in ("string", None) else ty, raw, "", bool(f), txt)
                a, b = int(tc.get(q("table", "number-columns-spanned")) or 1), int(tc.get(q("table", "number-rows-spanned")) or 1)
                if a > 1 or b > 1:
                    d["merges"].append("%d,%d,%d,%d" % (r, c, b, a))
                c += k
            for i in range(min(n, 2000) if row else 0):
                for k, v in row.items():
                    d["cells"][r + i, k] = v[:4]; d["shown"][r + i, k] = v[4]
            if hid:
                d["hrows"] += list(range(r, r + min(n, 5000)))
            r += n
    return o


def parse(path, kind):
    if kind == "docx":
        return Docx(path).o
    if kind in ("odt", "odp"):
        return Odf(path, kind).o
    return {"pptx": pptx, "epub": epub, "xlsx": xlsx, "ods": ods}[kind](path)


def text_of(b):
    return b["text"] if "text" in b else " ".join(c["t"] for c in b.get("cells", []))


if __name__ == "__main__":
    o = parse(sys.argv[1], sys.argv[2])
    for b in o["blocks"][:int(sys.argv[3]) if len(sys.argv) > 3 else 60]:
        print(json.dumps(b, ensure_ascii=False)[:300])
    print({k: len(v) for k, v in o.items() if isinstance(v, list)})
