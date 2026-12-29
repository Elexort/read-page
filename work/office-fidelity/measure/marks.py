"""Superscripts and subscripts (which of them make another number or word when written flat), several paragraphs in a cell, slide-number lines, joined words. python -X utf8 marks.py O WAY"""
import json, re, sys, zipfile, collections
import xml.etree.ElementTree as ET
O = sys.argv[1]; W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"; A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"; T = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"; ST = "{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
tot = collections.defaultdict(collections.Counter)
for f in json.load(open(O + "/files.json", encoding="utf8")):
    k = f["kind"]; pairs = []
    if k not in ("docx", "pptx", "odt", "odp", "epub"):
        continue
    z = zipfile.ZipFile(O + "/" + f["path"]); ours = open("%s/out/%s/%s/content.md" % (O, sys.argv[2], f["id"]), encoding="utf8").read(); multi = 0
    for n in z.namelist():
        if k == "docx" and n == "word/document.xml" or k == "pptx" and re.match(r"ppt/slides/slide\d+\.xml$", n):
            r = ET.fromstring(z.read(n)); X = W if k == "docx" else A
            for p in r.iter(X + "p"):
                last = ""
                for run in p.iter(X + "r"):
                    t = "".join(x.text or "" for x in run.iter(X + "t")); pr = run.find(X + "rPr")
                    v = pr is not None and (pr.find(W + "vertAlign") is not None and pr.find(W + "vertAlign").get(W + "val") in ("superscript", "subscript") if k == "docx" else pr.get("baseline") not in (None, "0"))
                    if v and t.strip():
                        pairs.append((last[-12:], t))
                    last += t
            for c in r.iter(X + "tc"):
                multi += sum(bool("".join(x.text or "" for x in p.iter(X + "t")).strip()) for p in c.findall((X + "p") if k == "docx" else (A + "txBody/" + A + "p"))) > 1
        if k in ("odt", "odp") and n == "content.xml":
            r = ET.fromstring(z.read(n)); sup = {s.get(ST + "name") for s in r.iter(ST + "style") for q in s.iter(ST + "text-properties") if re.match(r"(super|sub|-?[1-9]\d*%)", q.get(ST + "text-position") or "")}
            txt = lambda e: "".join(e.itertext())
            for p in r.iter(T + "p"):
                prev = p.text or ""
                for s in p:
                    if s.tag == T + "span" and s.get(T + "style-name") in sup and txt(s).strip():
                        pairs.append((prev[-12:], txt(s)))
                    prev += txt(s) + (s.tail or "")
            for c in r.iter("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table-cell"):
                multi += sum(bool(txt(p).strip()) for p in c.iter(T + "p")) > 1
        if k == "epub" and re.search(r"\.x?html?$", n):
            x = z.read(n).decode("utf8", "replace")
            pairs += [(re.sub(r"<[^>]*>", "", a)[-12:], re.sub(r"<[^>]*>", "", b)) for a, b in re.findall(r"([^<>]{1,40})<su[bp][^>]*>(.*?)</su[bp]>", x, re.S)]
    digit = [(a, b) for a, b in pairs if re.search(r"\d\s?$", a) and re.match(r"\s?[-−–+]?\d", b)]      # 10^6 -> 106
    word = [(a, b) for a, b in pairs if re.search(r"[^\W\d_]$", a) and re.match(r"\[?\d", b)]            # diabetes4
    flat = [(a, b) for a, b in digit if (a.strip()[-6:] + b.strip()) in ours]
    nums = len(re.findall(r"(?m)^\d{1,3}$", ours)) if k == "pptx" else 0; vt = len(re.findall(r"\w\x0b\w", ours)); br = 0
    t = tot[k]; t["files"] += 1; t["with sup/sub"] += bool(pairs); t["number+digit files"] += bool(digit); t["number+digit"] += len(digit); t["flat in ours"] += len(flat); t["word+digit files"] += bool(word); t["word+digit"] += len(word); t["cells of several paragraphs"] += multi; t["files with such cells"] += bool(multi); t["slide-number lines"] += nums; t["files with them"] += bool(nums); t["\\x0b"] += vt
    if digit or word:
        print(f["id"], "number+digit", len(digit), digit[:3], "| word+digit", len(word), word[:3], "flat:", len(flat))
for k, t in tot.items():
    print(k, dict(t))
