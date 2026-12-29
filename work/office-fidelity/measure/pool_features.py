"""How often each feature is met in the whole pool (not only in the drawn files). python -X utf8 pool_features.py O"""
import collections, glob, json, os, re, sys, zipfile
O = sys.argv[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(O); import draw
T = collections.defaultdict(collections.Counter)
for p in glob.glob(O + "/pool/**/*.*", recursive=True):
    k = p.rsplit(".", 1)[-1].lower()
    if k in ("docx", "xlsx", "pptx"):
        try:
            z = zipfile.ZipFile(p); names = z.namelist(); ft = draw.features(p, k)[0]
        except Exception as e:
            continue
        t = T[k]; t["files"] += 1
        for a, b in ft.items():
            t[a] += bool(b)
        rd = lambda n: z.read(n).decode("utf8", "replace")
        if k == "docx":
            x = rd("word/document.xml"); st = rd("word/styles.xml") if "word/styles.xml" in names else ""; ids = set(re.findall(r'<w:style [^>]*w:styleId="([^"]*)"[^>]*>(?:(?!</w:style>).)*?<w:name w:val="heading \d"', st, re.S)); t["headings by style"] += any('<w:pStyle w:val="%s"' % i in x for i in ids); t["automatic lists"] += "<w:numPr>" in x; t["links"] += "<w:hyperlink r:id" in x or "HYPERLINK" in x; t["embedded objects"] += "<w:object" in x; t["emf/wmf"] += any(re.search(r"\.(emf|wmf)$", n) for n in names); t["charts/diagrams"] += any(re.search(r"(charts/chart|diagrams/data)\d*\.xml$", n) for n in names)
        if k == "xlsx":
            wb = rd("xl/workbook.xml"); t["hidden sheet"] += bool(re.search(r'state="(hidden|veryHidden)"', wb)); s = rd("xl/styles.xml") if "xl/styles.xml" in names else ""; t["percent format defined"] += bool(re.search(r'numFmtId="(9|10)"[^>]*applyNumberFormat|formatCode="[^"]*%', s)); t["comments"] += any("comments" in n for n in names)
        if k == "pptx":
            sl = "".join(rd(n) for n in names if re.match(r"ppt/slides/slide\d+\.xml", n)); t["titles"] += bool(re.search(r'<p:ph [^>]*type="(title|ctrTitle)"', sl)); t["links"] += "hlinkClick" in sl; t["charts/diagrams"] += any(re.search(r"(charts/chart|diagrams/data)\d*\.xml$", n) for n in names); t["slide numbers"] += 'type="sldNum"' in sl; t["hidden slide"] += bool(re.search(r'<p:sld [^>]*show="0"', sl))
for k, t in T.items():
    print(k, dict(t))
