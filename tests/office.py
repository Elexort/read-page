"""Word, PowerPoint and Excel files read from their own XML (scripts/officexml.py). No network, no library.

    python -X utf8 tests/office.py

Every file is made here, part by part: what stands beside a document's words (links, notes, charts, comments, merged cells,
what is hidden, a number as its cell shows it), files that are cut or broken, and files made to take time or memory.
"""
import os
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import docreaders                                  # noqa: E402  (before tests/ is on the path: a suite has its name)
import officexml                                   # noqa: E402

sys.path.insert(1, HERE)
from harness import Checks, mkdtemp, run_read      # noqa: E402

check = Checks()
TMP = mkdtemp(prefix="rp-office-")
OOX = "http://schemas.openxmlformats.org/"
NS = ('xmlns:w="%swordprocessingml/2006/main" xmlns:r="%sofficeDocument/2006/relationships" xmlns:a="%sdrawingml/2006/main" '
      'xmlns:p="%spresentationml/2006/main" xmlns:c="%sdrawingml/2006/chart" xmlns:mc="%smarkup-compatibility/2006" '
      'xmlns:wp="%sdrawingml/2006/wordprocessingDrawing" xmlns:dgm="%sdrawingml/2006/diagram" '
      'xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office"' % ((OOX,) * 8))
REL = OOX + "officeDocument/2006/relationships/"


def package(name, main, parts, rels=()):
    """A file of parts {name: XML} whose main part is `main`; `rels`: (part, id, kind, target, outside)."""
    by, path = {"": [("rId1", "officeDocument", main, False)]}, os.path.join(TMP, name)
    for part, rid, kind, target, ext in rels:
        by.setdefault(part, []).append((rid, kind, target, ext))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for part, body in parts.items():
            z.writestr(part, body)
        for part, rows in by.items():
            folder, base = os.path.split(part)
            z.writestr("%s_rels/%s.rels" % (folder + "/" if folder else "", base),
                       '<Relationships xmlns="%spackage/2006/relationships">%s</Relationships>' % (OOX, "".join(
                           '<Relationship Id="%s" Type="%s" Target="%s"%s/>' % (
                               i, REL + k, t, ' TargetMode="External"' if ext else "") for i, k, t, ext in rows)))
    return path


def docx(name, body, parts=None, rels=()):
    main = "word/document.xml"
    return package(name, main, dict({main: "<w:document %s><w:body>%s</w:body></w:document>" % (NS, body)},
                                    **(parts or {})), [(r[0] or main,) + tuple(r[1:]) for r in rels])


def r(text, look=""):
    return "<w:r>%s<w:t>%s</w:t></w:r>" % ("<w:rPr>%s</w:rPr>" % look if look else "", text)


def p(*runs):
    return "<w:p>%s</w:p>" % "".join(x if x.startswith("<") else r(x) for x in runs)


def tc(inner, look=""):
    return "<w:tc><w:tcPr>%s</w:tcPr>%s</w:tc>" % (look, inner if inner.startswith("<") else p(inner))


def field(code, *result):
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText>%s</w:instrText></w:r><w:r><w:fldChar '
            'w:fldCharType="separate"/></w:r>%s<w:r><w:fldChar w:fldCharType="end"/></w:r>' % (code, "".join(result)))


def text_of(path, kind, *a):
    return docreaders.read(path, kind, *a)


# ---------------------------------------------------------------- Word
OUT = "https://example.org/paper?id=1"
md, note = text_of(docx("links.docx", "".join((
    p("See ", '<w:hyperlink r:id="L1">%s</w:hyperlink>' % r("the paper"), "."),
    p(field('HYPERLINK "%s" \\o "tip"' % OUT.replace("&", "&amp;"), r("a field"), r("&#39;s words"))),
    p(field('HYPERLINK \\l "_Toc1"', r("inside the file"))),
    p('<w:hyperlink w:anchor="here">%s</w:hyperlink>' % r("an anchor")),
    p(field("IF " + field("PAGE", r("7")) + " = 1", r("RESULT"))),
    p('<w:fldSimple w:instr=" HYPERLINK &quot;mailto:a@example.org&quot; ">%s</w:fldSimple>' % r("write")),
)), rels=[("", "L1", "hyperlink", OUT, True)]), "docx")
check("docx: a link's words carry its address, by a relation, a field and a simple field; one inside the file its words",
      md == "See [the paper](%s).\n\n[a field's words](%s)\n\ninside the file\n\nan anchor\n\nRESULT\n\n[write](mailto:a@example.org)"
      % (OUT, OUT), repr(md))

NOTE = '<w:footnotes %s><w:footnote w:id="-1"><w:p/></w:footnote><w:footnote w:id="1">%s</w:footnote><w:footnote w:id="2">' \
       '%s%s</w:footnote></w:footnotes>'
md, note = text_of(docx("notes.docx", p("First", '<w:r><w:footnoteReference w:id="2"/></w:r>', " and second",
                                       '<w:r><w:endnoteReference w:id="5"/></w:r>', " and third",
                                       '<w:r><w:footnoteReference w:id="1"/></w:r>'),
                        {"word/footnotes.xml": NOTE % (NS, p("Ibid."), p(r("L"), r("e texte ", "<w:i/>"), '<w:hyperlink r:id="F1">'
                                                                         '%s</w:hyperlink>' % r("here")), p("Its second.")),
                         "word/endnotes.xml": '<w:endnotes %s><w:endnote w:id="5">%s</w:endnote></w:endnotes>' % (NS, p("END"))},
                        [("", "N1", "footnotes", "footnotes.xml", False), ("", "N2", "endnotes", "endnotes.xml", False),
                         ("word/footnotes.xml", "F1", "hyperlink", OUT, True)]), "docx")
check("docx: a note is tied to its place by its label, a short one and each paragraph kept, its words whole",
      md == "First[^1] and second[^2] and third[^3]\n\n[^1]: Le texte [here](%s)\n\n    Its second.\n\n[^2]: END\n\n[^3]: Ibid." % OUT,
      repr(md))

table = "<w:tbl>%s</w:tbl>" % "".join("<w:tr>%s</w:tr>" % x for x in (
    tc("A title over two", '<w:gridSpan w:val="2"/>') + tc("x | y"),
    tc("Tall", '<w:vMerge w:val="restart"/>') + tc(p("one") + p("two")) + tc("3"),
    tc("Tall", "<w:vMerge/>") + tc("<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc("in"), tc("ner"))) + tc("6"),
    "<w:trPr><w:del/></w:trPr>" + tc("GONE") + tc("GONE") + tc("GONE")))
md, note = text_of(docx("table.docx", table + "<w:tbl><w:tr>%s</w:tr></w:tbl>" % tc(p("A frame") + p("round a text"))), "docx")
check("docx: a merged cell's text stands once, a table inside a cell is read, a bar of a cell's own is escaped, a deleted "
      "row is out; one column is its paragraphs",
      md == "A title over two |  | x \\| y\n\nTall | one two | 3\n\n | in \\| ner | 6\n\nA frame\n\nround a text", repr(md))

CHART = ('<c:chartSpace %s><c:chart><c:title><c:tx><c:rich><a:p><a:r><a:t>Share</a:t></a:r></a:p></c:rich></c:tx></c:title><c:plotArea>'
         '<c:barChart><c:ser><c:tx><c:strRef><c:strCache><c:pt idx="0"><c:v>2020</c:v></c:pt></c:strCache></c:strRef></c:tx>'
         '<c:cat><c:strRef><c:strCache><c:pt idx="0"><c:v>North | East</c:v></c:pt><c:pt idx="1"><c:v>South</c:v></c:pt></c:strCache>'
         '</c:strRef></c:cat><c:val><c:numRef><c:numCache><c:formatCode>0.0%%</c:formatCode><c:pt idx="0"><c:v>0.69230000000000003</c:v>'
         '</c:pt><c:pt idx="1"><c:v>0.3</c:v></c:pt></c:numCache></c:numRef></c:val></c:ser></c:barChart><c:valAx><c:title><c:tx>'
         '<c:rich><a:p><a:r><a:t>of all</a:t></a:r></a:p></c:rich></c:tx></c:title></c:valAx></c:plotArea></c:chart></c:chartSpace>' % NS)
XY = ('<c:chartSpace %s><c:chart><c:plotArea><c:scatterChart>%s</c:scatterChart></c:plotArea></c:chart></c:chartSpace>' % (NS, "".join(
    '<c:ser><c:tx><c:v>%s</c:v></c:tx><c:xVal><c:numLit><c:pt idx="0"><c:v>%s</c:v></c:pt></c:numLit></c:xVal><c:yVal><c:numLit>'
    '<c:pt idx="0"><c:v>%s</c:v></c:pt></c:numLit></c:yVal></c:ser>' % x for x in (("s1", 1, 10), ("s2", 2, 20)))))
GRAPH = '<w:r><w:drawing><wp:inline><wp:docPr id="1" name="x" descr="%s"/><a:graphic><a:graphicData>%s</a:graphicData></a:graphic>' \
        '</wp:inline></w:drawing></w:r>'
DATA = ('<dgm:dataModel %s><dgm:ptLst><dgm:pt modelId="0" type="doc"/>%s</dgm:ptLst><dgm:cxnLst>%s</dgm:cxnLst></dgm:dataModel>' % (
    NS, "".join('<dgm:pt modelId="%s"><dgm:t><a:p><a:r><a:t>%s</a:t></a:r></a:p></dgm:t></dgm:pt>' % x
                for x in (("3", "Second"), ("1", "First"), ("2", "Under first"))),
    "".join('<dgm:cxn srcId="%s" destId="%s" srcOrd="%s"/>' % x for x in (("0", "3", 1), ("0", "1", 0), ("1", "2", 0)))))
md, note = text_of(docx("charts.docx", p("Before.", GRAPH % ("", '<c:chart r:id="C1"/>')) + p(GRAPH % ("", '<c:chart r:id="C2"/>'))
                        + p(GRAPH % ("", '<dgm:relIds r:dm="D1"/>')) + p("After."),
                        {"word/charts/chart1.xml": CHART, "word/charts/chart2.xml": XY, "word/diagrams/data1.xml": DATA},
                        [("", "C1", "chart", "charts/chart1.xml", False), ("", "C2", "chart", "charts/chart2.xml", False),
                         ("", "D1", "diagramData", "diagrams/data1.xml", False)]), "docx")
check("docx: a chart is its stored figures as it shows them, after its paragraph, its axis and title named",
      "Before.\n\n[chart · its stored figures · axes: of all · Share]\n\n | 2020\nNorth \\| East | 69.2%\nSouth | 30.0%\n\n" in md, repr(md))
check("... series whose points stand at places of their own are tables of their own",
      "[chart · its stored figures]\n\n | s1\n1 | 10\n\n | s2\n2 | 20\n\n" in md, repr(md))
check("... a SmartArt diagram's texts are a list in its own order and depth", "- First\n  - Under first\n- Second\n\nAfter." in md, repr(md))

ALT = '<mc:AlternateContent><mc:Choice Requires="wps">%s</mc:Choice><mc:Fallback>%s</mc:Fallback></mc:AlternateContent>'
OLE = '<w:r><w:object><v:shape><v:imagedata r:id="P1"/></v:shape><o:OLEObject ProgID="%s" r:id="E1"/></w:object></w:r>'
md, note = text_of(docx("apart.docx", "".join((
    p("Pic ", GRAPH % ("A dog", '<a:blip r:embed="P1"/>'), GRAPH % ("C:\\Users\\x\\a.png", '<a:blip r:embed="P1"/>')),
    p("Box.", "<w:r>%s</w:r>" % ALT % ("<w:drawing><w:txbxContent>%s</w:txbxContent></w:drawing>" % p("ONCE"),
                                        "<w:pict><w:txbxContent>%s</w:txbxContent></w:pict>" % p("ONCE"))),
    p(OLE % "AcroExch.Document.11"), p(OLE % "Equation.3"),
    '<w:altChunk r:id="H1"/>',
    p("Tick ", '<w:r><w:fldChar w:fldCharType="begin"><w:ffData><w:checkBox><w:default w:val="0"/><w:checked/></w:checkBox></w:ffData>'
      '</w:fldChar></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>', " and ", '<w:r><w:sym w:font="Symbol" w:char="F06D"/></w:r>', "g"),
    p("<w:r><w:ruby><w:rt>%s</w:rt><w:rubyBase>%s</w:rubyBase></w:ruby></w:r>" % (r("kan"), r("漢"))),
    p("Seen", r(" SECRET WORDS", "<w:vanish/>"), r(" shown", '<w:vanish w:val="0"/>'), "<w:del>%s</w:del>" % r("OLD"),
      "<w:ins>%s</w:ins>" % r(" NEW"), '<w:r><w:commentReference w:id="1"/></w:r>'),
    p("# not a heading"), p("1. typed by hand"))),
    rels=[("", "P1", "image", "media/a.png", False), ("", "E1", "oleObject", "embeddings/o1.bin", False),
          ("", "H1", "aFChunk", "part.html", False)]), "docx")
check("docx: a picture stands in its line with its words for who does not see it, none that are a path of a machine",
      "Pic ![A dog](word/media/a.png)" in md and "Users" not in md, repr(md[:200]))
check("... a text box's older copy is not read a second time", md.count("ONCE") == 1, repr(md))
check("... a file inside the document is told, an equation's object is its picture alone",
      "[file · not read · AcroExch.Document.11 · word/embeddings/o1.bin]" in md and "Equation" not in md
      and "[file · not read · word/part.html]" in md, repr(md))
check("... a form's ticked box, a sign of the Symbol font, a reading aid", "Tick ☒ and μg" in md and "漢(kan)" in md, repr(md))
check("... hidden words and deleted ones are out, and the note counts the hidden, the changes and the comments",
      "Seen shown NEW" in md and note == "1 reviewer comment(s) left out; 2 tracked change(s) read as accepted; 2 hidden word(s) left out",
      "%r %r" % (md[-120:], note))
check("... a line that looks like a heading is none, a number typed by hand stays as typed",
      "\\# not a heading" in md and "\n\n1. typed by hand" in md, repr(md[-80:]))

strict = docx("strict.docx", p("STRICT-FACT"))
with zipfile.ZipFile(strict) as z:
    parts = dict((i, z.read(i).replace(b"http://schemas.openxmlformats.org/wordprocessingml/2006/", b"http://purl.oclc.org/ooxml/wordprocessingml/")
                  .replace(b"http://schemas.openxmlformats.org/officeDocument/2006/", b"http://purl.oclc.org/ooxml/officeDocument/"))
                 for i in z.namelist())
with zipfile.ZipFile(strict, "w") as z:
    for i, b in parts.items():
        z.writestr(i, b)
check("docx: Strict OOXML is read", text_of(strict, "docx")[0] == "STRICT-FACT", repr(text_of(strict, "docx")))
md, note = text_of(package("other.docx", "word/main2.xml", {"word/main2.xml": "<w:document %s><w:body>%s</w:body></w:document>" % (NS, p("MAIN2"))}),
                   "docx")
check("docx: the main part is the one the package names", md == "MAIN2", repr(md))

# ---------------------------------------------------------------- broken and hostile
md, note = text_of(package("cut.docx", "word/document.xml", {
    "word/document.xml": "<w:document %s><w:body>%s<w:p><w:r><w:t>and th" % (NS, p("KEPT"))}), "docx")
check("docx: XML that breaks gives what came before it, and says so", md.startswith("KEPT") and "its XML breaks" in note, "%r %r" % (md, note))
md, note = text_of(package("bomb.docx", "word/document.xml", {
    "word/document.xml": '<!DOCTYPE x [<!ENTITY a "aaaa">]><w:document %s><w:body>%s</w:body></w:document>' % (NS, p("&a;"))}), "docx")
check("docx: a part with a DOCTYPE is refused", "aaaa" not in md and "DOCTYPE" in note, "%r %r" % (md, note))


def timed(call, *a):
    t = time.time()
    got = call(*a)
    return got, time.time() - t


deep = "<w:tbl><w:tr><w:tc>" * 1500 + p("DEEP") + "</w:tc></w:tr></w:tbl>" * 1500
(md, note), secs = timed(text_of, docx("deep.docx", deep), "docx", time.time() + 20)
check("docx: tables nested 1 500 deep are read as their text", "DEEP" in md and "failed" not in note and secs < 10,
      "%.1f s %r %r" % (secs, md[:60], note))
wide = "<w:tbl>%s</w:tbl>" % ("<w:tr>%s%s</w:tr>" % (tc("a", '<w:gridSpan w:val="999999999"/>'), tc("b")) * 3000)
(md, note), secs = timed(text_of, docx("wide.docx", wide), "docx", time.time() + 20)
check("docx: a cell that says it takes a billion columns costs a table's width, and the document's cells have a cap",
      len(md) < 8 << 20 and "read as one column" in note and secs < 15, "%.1f s %d %r" % (secs, len(md), note))
many = "".join(p("PARA-%d" % i) for i in range(60000))
(md, note), secs = timed(text_of, docx("late.docx", many), "docx", time.time() - 1)
check("docx: out of time, it stops at once and says so", secs < 3 and "time ran out" in note, "%.1f s %r" % (secs, note))
loop = '<w:footnotes %s><w:footnote w:id="1">%s</w:footnote></w:footnotes>' % (NS, p("SELF", '<w:r><w:footnoteReference w:id="1"/></w:r>'))
md, note = text_of(docx("loop.docx", p("x", '<w:r><w:footnoteReference w:id="1"/></w:r>'), {"word/footnotes.xml": loop},
                        [("", "N1", "footnotes", "footnotes.xml", False)]), "docx")
check("docx: a note that calls itself is given once", md == "x[^1]\n\n[^1]: SELF[^1]", repr(md))
keep, officexml.Word.text = officexml.Word.text, lambda self: 1 / 0
md, note = text_of(docx("breaks.docx", p("PLAIN-", "FACT") + p("&lt;two&gt;")), "docx")
officexml.Word.text = keep
check("docx: a reader that breaks gives the plain text and says so", md == "PLAIN-FACT\n\n<two>" and "plain text instead" in note, "%r %r" % (md, note))


# ---------------------------------------------------------------- PowerPoint
def sp(text, holder="", extra="", para=""):
    return '<p:sp><p:nvSpPr><p:cNvPr id="2" name="n"/><p:nvPr>%s</p:nvPr></p:nvSpPr><p:txBody>%s</p:txBody>%s</p:sp>' % (
        '<p:ph type="%s"/>' % holder if holder else "",
        "".join("<a:p>%s</a:p>" % (x if x.startswith("<") else "<a:r><a:t>%s</a:t></a:r>" % x) for x in text), extra)


def pptx(name, slides, parts=None, rels=()):
    main, all_ = "ppt/presentation.xml", dict(parts or {})
    all_[main] = "<p:presentation %s><p:sldIdLst>%s</p:sldIdLst></p:presentation>" % (NS, "".join(
        '<p:sldId id="%d" r:id="S%d"/>' % (256 + i, i) for i in range(len(slides))))
    own = [(main, "S%d" % i, "slide", "slides/slide%d.xml" % (9 - i), False) for i in range(len(slides))]
    for i, (look, tree) in enumerate(slides):
        all_["ppt/slides/slide%d.xml" % (9 - i)] = "<p:sld %s %s><p:cSld><p:spTree>%s</p:spTree></p:cSld></p:sld>" % (NS, look, tree)
    return package(name, main, all_, own + [("ppt/slides/slide%d.xml" % (9 - r_[0]),) + tuple(r_[1:]) for r_ in rels])


click = '<a:r><a:rPr><a:hlinkClick r:id="L1"/></a:rPr><a:t>%s</a:t></a:r>'
cells = "<a:tbl>%s</a:tbl>" % "".join("<a:tr>%s</a:tr>" % x for x in (
    '<a:tc gridSpan="2"><a:txBody><a:p><a:r><a:t>Over two</a:t></a:r></a:p></a:txBody></a:tc><a:tc hMerge="1"><a:txBody><a:p><a:r>'
    '<a:t>COVERED</a:t></a:r></a:p></a:txBody></a:tc>',
    "".join("<a:tc><a:txBody><a:p><a:r><a:t>%s</a:t></a:r></a:p></a:txBody></a:tc>" % x for x in ("a|b", "2"))))
frame = "<p:graphicFrame><a:graphic><a:graphicData>%s</a:graphicData></a:graphic></p:graphicFrame>"
deck = pptx("deck.pptx", [
    ("", sp(["Body first"]) + sp(["The", "title"], "title") + sp(["4"], "sldNum") + sp(["<a:r><a:t>See </a:t></a:r>" + click % "the " + click % "source"])
     + frame % cells + frame % '<c:chart r:id="C1"/>' + frame % '<p:oleObj progId="Excel.Sheet.12" r:id="E1"/>'
     + '<p:grpSp>%s</p:grpSp>' % sp(["Grouped<a:br/>"]) .replace("<a:t>Grouped<a:br/></a:t></a:r>", "<a:t>Grouped</a:t></a:r><a:br/><a:r><a:t>line</a:t></a:r>")
     + '<p:pic><p:nvPicPr><p:cNvPr id="3" name="x" descr="A map"/></p:nvPicPr><p:blipFill><a:blip r:embed="P1"/></p:blipFill></p:pic>'),
    ('show="0"', sp(["Draft slide"]))],
    {"ppt/charts/chart1.xml": CHART, "ppt/notesSlides/n1.xml": "<p:notes %s><p:cSld><p:spTree>%s%s</p:spTree></p:cSld></p:notes>" % (
        NS, sp(["1"], "sldNum"), sp(["Say this.", "And this."], "body")),
     "ppt/comments/c1.xml": "<p:cmLst %s><p:cm/><p:cm/></p:cmLst>" % NS},
    [(0, "L1", "hyperlink", OUT, True), (0, "C1", "chart", "../charts/chart1.xml", False), (0, "E1", "package", "../embeddings/b.xlsx", False),
     (0, "P1", "image", "../media/m.png", False), (0, "N1", "notesSlide", "../notesSlides/n1.xml", False),
     (0, "K1", "comments", "../comments/c1.xml", False)])
md, note = text_of(deck, "pptx")
check("pptx: slides in the deck's order, a title on its slide's line, the slide's number out, a link over two runs, a group, "
      "a picture with its words",
      md.startswith("## Slide 1: The title\n\nBody first\n\nSee [the source](%s)\n\n" % OUT)
      and "\n\nGrouped\nline\n\n![A map](ppt/media/m.png)\n\nnotes: Say this.\nAnd this.\n\n## Slide 2" in md, repr(md))
check("... a covered cell is empty, a bar escaped, a chart's figures and an embedded file stand in their places",
      "\n\nOver two | \na\\|b | 2\n\n[chart · its stored figures · axes: of all · Share]" in md
      and "[file · not read · Excel.Sheet.12 · ppt/embeddings/b.xlsx]" in md and "COVERED" not in md, repr(md))
check("... a hidden slide is told where it stands, the reviewers' comments are counted",
      md.endswith("## Slide 2\n\n[slide · hidden in the file · 2]\n\nDraft slide") and note == "2 reviewer comment(s) left out",
      "%r %r" % (md[-90:], note))


# ---------------------------------------------------------------- Excel
def xlsx(name, sheets, formats=(), strings=(), parts=None, rels=(), book=""):
    """`sheets`: (name, attributes, what stands before the rows, rows, what stands after them)."""
    main, all_ = "xl/workbook.xml", dict(parts or {})
    all_[main] = "<workbook xmlns='%sspreadsheetml/2006/main' %s>%s<sheets>%s</sheets></workbook>" % (OOX, NS, book, "".join(
        '<sheet name="%s" sheetId="%d" r:id="S%d" %s/>' % (s[0], i + 1, i, s[1]) for i, s in enumerate(sheets)))
    own = [(main, "S%d" % i, "worksheet", "worksheets/sheet%d.xml" % (i + 1), False) for i in range(len(sheets))]
    own += [(main, "ST", "styles", "styles.xml", False), (main, "SS", "sharedStrings", "sharedStrings.xml", False)]
    all_["xl/styles.xml"] = "<styleSheet><numFmts>%s</numFmts><cellXfs>%s</cellXfs></styleSheet>".replace(
        "<styleSheet>", "<styleSheet xmlns='%sspreadsheetml/2006/main'>" % OOX) % (
        "".join('<numFmt numFmtId="%d" formatCode="%s"/>' % (200 + i, f.replace("&", "&amp;").replace('"', "&quot;"))
                for i, f in enumerate(formats)),
        "".join('<xf numFmtId="%d"/>' % n for n in [0] + [200 + i for i in range(len(formats))]))
    all_["xl/sharedStrings.xml"] = "<sst xmlns='%sspreadsheetml/2006/main'>%s</sst>" % (OOX, "".join("<si>%s</si>" % s for s in strings))
    for i, s in enumerate(sheets):
        all_["xl/worksheets/sheet%d.xml" % (i + 1)] = "<worksheet xmlns='%sspreadsheetml/2006/main' %s>%s<sheetData>%s</sheetData>%s</worksheet>" \
            % (OOX, NS, s[2], s[3], s[4])
    return package(name, main, all_, own + list(rels))


def c(ref, v, kind="", style=0, f=""):
    body = "<is><t>%s</t></is>" % v if kind == "inlineStr" else "%s<v>%s</v>" % ("<f>%s</f>" % f if f else "", v)
    return '<c r="%s" s="%d"%s>%s</c>' % (ref, style, ' t="%s"' % kind if kind else "", body)


def row(n, *cells_, **look):
    return '<row r="%d"%s>%s</row>' % (n, "".join(' %s="%s"' % x for x in look.items()), "".join(cells_))


SHOWN = (    # (stored, format, shown): as LibreOffice shows them; the last ones are shapes this does not show, given as stored
    ("3.3300000000000003E-2", "0.00%", "3.33%"), ("0.0333", '0.0"%"', "0.0%"), ("2012", "General", "2012"), ("0.1", "General", "0.1"),
    ("0.30000000000000004", "General", "0.3"), ("1234567.891", "#,##0.0", "1,234,567.9"), ("-1234.5", "#,##0.00;(#,##0.00)", "(1,234.50)"),
    ("-0.4", "0", "0"), ("-0.4", "#,##0;(#,##0)", "(0)"), ("1.005", "0.00", "1.01"), ("2.5", "0", "3"), ("1234.5", '[$€-407] #,##0.00', "€ 1,234.50"),
    ("1234.5", '#,##0.00 "руб."', "1,234.50 руб."), ("0", '_(* #,##0_);_(* (#,##0);_(* "-"_);_(@_)', "-"), ("1234567", '#,##0.0,,"M"', "1.2M"),
    ("1234567", "0.00E+00", "1.23E+06"), ("7", "00000", "00007"), ("5", 'General" km"', "5 km"), ("0.0333", "0.0000_ ", "0.0333"),
    ("44197", "dd/mm/yyyy", "2021-01-01"), ("44197.5", "m/d/yy h:mm", "2021-01-01 12:00"), ("41000", "mmm-yy", "2012-04"), ("0.75", "h:mm", "18:00"),
    ("1.5", "[h]:mm:ss", "36:00:00"), ("44197", '"Q"0', "Q44197"),
    ("150", "[>100]0.0;0", "150"), ("0.5", "# ?/?", "0.5"), ("5551234", "000-0000", "5551234"), ("1234567", "##0.0E+0", "1234567"), ("5", ";;;", "5"))
md, note = text_of(xlsx("formats.xlsx", [("S", "", "", "".join(row(i, c("A%d" % i, v, style=i)) for i, (v, _f, _s) in enumerate(SHOWN, 1)), "")],
                        [f for _v, f, _s in SHOWN]), "xlsx")
bad = [x + (g,) for x, g in zip(SHOWN, md.split("\n")[1:]) if x[2] != g]
check("xlsx: a number is shown as its cell's format does, a date as ISO writes it, a format of an odd shape as stored (%d)" % len(SHOWN),
      not bad and len(md.split("\n")) == len(SHOWN) + 1, repr(bad))
for v, f, s in SHOWN[:3]:
    check("... %s under %s is %s" % (v, f, s), (officexml.number_format(f) or officexml.unformatted)(float(v)) == s)

HYPER = '<hyperlinks><hyperlink ref="B2" r:id="L1"/><hyperlink ref="B3" r:id="L2"/><hyperlink ref="A2" location="S!A1"/></hyperlinks>'
book = xlsx("book.xlsx", [
    ("Data", "", '<cols><col min="3" max="4" hidden="1"/><col min="9" max="16384" hidden="1"/></cols>', "".join((
        row(1, c("A1", "0", "s"), c("B1", "Name | alias", "inlineStr"), c("C1", "Secret", "inlineStr")),
        row(2, c("A2", "1", "s"), c("B2", "the site", "inlineStr"), c("E2", "0")),
        row(3, c("A3", "x", "inlineStr"), c("B3", "example.org/b", "inlineStr"),
            c("D3", "a call", "str", f='HYPERLINK("https://example.org/f","a call")')),
        row(5, c("A5", "hid 1", "inlineStr"), hidden="1"), row(6, c("A6", "hid 2", "inlineStr"), hidden="1"), row(7, hidden="1"),
        row(8, c("A8", "seen", "inlineStr"), c("B8", "", "", 0, "1+1").replace("<v></v>", "")),
        row(9, c("A9", "1", "b"), c("B9", "#DIV/0!", "e"), "<c><v>7</v></c>"))), HYPER),
    ("Draft", 'state="hidden"', "", row(1, c("A1", "d", "inlineStr"), hidden="1"), "")],
    strings=("<t>#</t>", "<r><t>rich </t></r><r><t>text_x000D_</t></r><rPh><t>AID</t></rPh>"),
    parts={"xl/comments1.xml": "<comments xmlns='urn:x'><commentList><comment ref='E2'><text><r><t>From the </t></r><r><t>2019 survey.</t></r></text></comment>"
           "<comment ref='B4'><text><t>On an empty cell</t></text></comment></commentList></comments>"},
    rels=[("xl/worksheets/sheet1.xml", "L1", "hyperlink", OUT, True), ("xl/worksheets/sheet1.xml", "L2", "hyperlink", "http://example.org/b/", True),
          ("xl/worksheets/sheet1.xml", "K1", "comments", "../comments1.xml", False)])
md, note = text_of(book, "xlsx")
rows = md.split("\n")
check("xlsx: a column named # is no heading, a bar of a cell's own is escaped, a string's runs are joined, its reading aid out",
      "\\# | Name \\| alias | Secret" in rows and any(x.startswith("rich text | ") for x in rows), repr(md))
check("... a cell's link carries its address, by the sheet's list and by a formula, not one whose words are the address",
      "[the site](%s)" % OUT in md and "[a call](https://example.org/f)" in md and "x | example.org/b | " in md, repr(md))
check("... a comment is a note of its cell, and names the cell where it is empty",
      " | 0 [^1]" in md and "[^1]: From the 2019 survey." in rows and "[^2]: (B4) On an empty cell" in rows, repr(md))
check("... hidden rows are marked where they stand, hidden columns at the heading, those with something in them alone",
      rows[:2] == ["## Data", "[columns · hidden in the file · C-D · Data]"]
      and "[rows · hidden in the file · the next 2 · Data]\nhid 1\nhid 2\nseen" in md, repr(md))
check("... a hidden sheet is told once", md.endswith("## Draft\n[sheet · hidden in the file · Draft]\nd"), repr(md[-80:]))
check("... a formula with no stored result is told, a truth, an error and a cell with no address read",
      "TRUE | #DIV/0! | 7" in rows and "1 formula cell(s) with no stored result" in note, "%r %r" % (rows, note))
md, _n = text_of(xlsx("mac.xlsx", [("S", "", "", row(1, c("A1", "42735", style=1)), "")], ["yyyy-mm-dd"], book='<workbookPr date1904="1"/>'), "xlsx")
check("xlsx: days counted from 1904", md == "## S\n2021-01-01", repr(md))
runs = "".join(row(i, c("A%d" % i, "%d" % i), **({"hidden": "1"} if i % 2 else {})) for i in range(1, 301))
md, _n = text_of(xlsx("runs.xlsx", [("S", "", "", runs, "")]), "xlsx")
check("xlsx: a sheet of 150 runs of hidden rows says it once, at the heading",
      md.count("hidden in the file") == 1 and md.startswith("## S\n[rows · hidden in the file · 150 of the rows below · S]\n1\n"), repr(md[:90]))
blank = "".join('<row r="%d" spans="1:9" s="1">%s</row>' % (i, "".join('<c r="%s%d" s="0"/>' % (x, i) for x in "ABCDEFGHI")) for i in range(2, 120000))
(md, note), secs = timed(text_of, xlsx("blank.xlsx", [("S", "", "", row(1, c("A1", "1")) + blank + row(120000, c("B120000", "2")), "")]), "xlsx",
                         time.time() + 30)
check("xlsx: a million empty cells are passed over", md == "## S\n1\n | 2" and secs < 6, "%.1f s %r %r" % (secs, md[:60], note))
far = row(1, "".join(c("%s1" % docreaders.column_name(i), "%d" % i) for i in range(1, 1031)))
md, note = text_of(xlsx("far.xlsx", [("S", "", "", far, "")]), "xlsx")
check("xlsx: the cells past the 1 024th join the last, and it is told", md.endswith(" | 1023 | 1024 1025 1026 1027 1028 1029 1030")
      and "past column 1024 of 1 row(s)" in note, "%r %r" % (md[-60:], note))


def out_of_time(ticks, path, kind):
    """text_of() whose time runs out at the `ticks`-th look at the clock."""
    seen, tick = [0], docreaders._Clock.tick

    def one(self):
        seen[0] += 1
        if seen[0] > ticks and self.until is not None:
            seen[0] = -1 << 40                              # (once: what was read is then written)
            raise docreaders.Late()
    docreaders._Clock.tick = one
    try:
        return text_of(path, kind, time.time() + 60)
    finally:
        docreaders._Clock.tick = tick


tens = "".join(row(i, c("A%d" % i, "%d" % i)) for i in range(1, 11))
md, note = out_of_time(15, xlsx("late.xlsx", [(x, "", "", tens, "") for x in ("One", "Two", "Three", "Four")]), "xlsx")
check("xlsx: out of time, what came before stands, the sheet and its row are named, and how many are not read",
      md.startswith("## One\n1\n") and md.endswith("## Two\n1\n2\n3\n4\n5") and 'in sheet "Two" at its row 6' in note
      and "2 sheet(s) after it not read" in note, "%r %r" % (md, note))
md, note = out_of_time(20, docx("late2.docx", p("KEPT") + p("KEPT-2") + many), "docx")
check("docx: out of time, what came before stands", md.startswith("KEPT\n\nKEPT-2\n\n") and len(md) < 500 and "time ran out" in note,
      "%r %r" % (md[:80], note))
md, note = out_of_time(12, pptx("late.pptx", [("", sp(["S%d-%d" % (i, k) for k in range(5)])) for i in range(5)]), "pptx")
check("pptx: out of time, what came before stands, the slide is named", "S0-4" in md and "S4" not in md and "in slide " in note, "%r %r" % (md, note))

# ---------------------------------------------------------------- a whole read, with no library for these files
env = {"READ_PAGE_SKIP": "env,browser", "READ_PAGE_TRACE": "1", "PYTHONNOUSERSITE": "1"}
got = run_read(book, env=env)
check("cli: a workbook is read by our own reader, in its process", got.manifest.get("status") == "ok" and "rich text" in got.file("content.md")
      and b"event=document.own" in got.err and "formula cell(s)" in got.text, "%s %r" % (got.manifest.get("status"), got.text[:300]))
got = run_read(deck, env=env)
check("cli: a deck's hidden slide and its title are in the outline's line and the text",
      "## Slide 1: The title" in got.file("content.md") and "[slide · hidden in the file · 2]" in got.file("content.md"), repr(got.text[:300]))

sys.exit(check.done())
