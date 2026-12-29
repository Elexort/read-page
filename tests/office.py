"""Word, PowerPoint and Excel files read from their own XML (scripts/officexml.py). No network, no library.

    python -X utf8 tests/office.py

Every file is made here, part by part: what stands beside a document's words (links, notes, charts, comments, merged cells,
what is hidden, a number as its cell shows it), files that are cut or broken, and files made to take time or memory.
"""
import os
import re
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


def timed(call, *a):
    t = time.time()
    got = call(*a)
    return got, time.time() - t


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

# links, pictures and a note's place, what a first review of this reader found
PIC = GRAPH % ("%s", '<a:blip r:embed="P1"/>')
two = ('<w:r><w:drawing><wp:inline><wp:docPr id="1" name="x"/><a:graphic><a:graphicData><wpg:wgp xmlns:wpg="urn:g" xmlns:pic="urn:p">'
       '%s%s</wpg:wgp></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>' % tuple(
           '<pic:pic><pic:nvPicPr><pic:cNvPr id="3" name="p"%s/></pic:nvPicPr><pic:blipFill><a:blip r:embed="P1"/></pic:blipFill></pic:pic>' % x
           for x in (' descr="A cat"', "")))
opened = field('HYPERLINK "%s"' % "https://example.org/long", r("one")).replace('<w:r><w:fldChar w:fldCharType="end"/></w:r>', "")
md, note = text_of(docx("links2.docx", "".join((
    p('<w:hyperlink r:id="L1">%s</w:hyperlink>' % (PIC % "Logo")), p('<w:hyperlink r:id="L1">%s%s</w:hyperlink>' % (PIC % "Logo", r(" and words"))),
    p(opened), p("two", '<w:r><w:fldChar w:fldCharType="end"/></w:r>', " after"), p("plain"),
    p(field('HYPERLINK \\l "x" \\o "http://tip.example"', r("inside"))), p(two), p('<w:r><w:footnoteReference w:id="9"/></w:r>'),
    "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc("-"), tc("&gt; 5")))),
    rels=[("", "P1", "image", "media/a.png", False), ("", "L1", "hyperlink", "https://example.org/x", True)]), "docx")
check("docx: a link on a picture, on a picture and words, over two paragraphs; none from a tip's words",
      md.startswith("[![Logo](word/media/a.png)](https://example.org/x)\n\n![Logo](word/media/a.png) and words (https://example.org/x)\n\n"
                    "[one](https://example.org/long)\n\n[two](https://example.org/long) after\n\nplain\n\ninside\n\n"), repr(md))
check("... a picture with no words of its own does not take its neighbour's", "![A cat](word/media/a.png)![](word/media/a.png)" in md, repr(md[-200:]))
check("... a cell's \"-\" and \">\" are no list and no quote; a note whose text is not there is told",
      md.endswith("\n\n- | > 5") and note == "notes whose text is not in the file", "%r %r" % (md[-30:], note))
(md, note), secs = timed(text_of, docx("spaces.docx", "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc(p('<w:r><w:t xml:space="preserve">a%sb</w:t></w:r>' % (
    " " * 300000))), tc("2"))), "docx", time.time() + 20)
check("docx: a run of 300 000 spaces in a cell costs no more than its length", md.endswith("b | 2") and secs < 3, "%.1f s %r" % (secs, note))
END = '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
md, note = text_of(docx("unended.docx", "".join((
    p(opened), p("Not the link's."), "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc(p(opened)), tc("12.5")), p("after the table"),
    p(opened, '<w:del w:id="1" w:author="a">%s</w:del>' % END), p("next"), p(opened), p('<w:r><w:footnoteReference w:id="1"/></w:r>'))),
    {"word/footnotes.xml": '<w:footnotes %s><w:footnote w:id="1">%s</w:footnote></w:footnotes>' % (NS, p("Note"))},
    rels=[("", "F1", "footnotes", "footnotes.xml", False)]), "docx")
check("docx: a link's field with no end puts its address on no words; one whose end is in deleted text has it",
      md == "one\n\nNot the link's.\n\none | 12.5\n\nafter the table\n\n[one](https://example.org/long)\n\nnext\n\none\n\n[^1]\n\n[^1]: Note", repr(md))
md, note = text_of(docx("across.docx", "".join((
    "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc(p(opened)), tc(p("12.5", END))), p(opened), "".join(p("w%d" % i) for i in range(30)), p("z", END)))), "docx")
check("... no field's link goes past its cell, nor over more than 20 paragraphs",
      md.startswith("[one](https://example.org/long) | 12.5\n\n[one](") and "[w18](" in md and "\n\nw19\n\n" in md and md.endswith("w29\n\nz"), repr(md))
deep_runs = "<w:smartTag>" * 220 + r("DEEPWORD") + "</w:smartTag>" * 220
clicked_ = (PIC % "Logo").replace('descr="Logo"/>', 'descr="Logo"><a:hlinkClick r:id="L1"/></wp:docPr>')
md, note = text_of(docx("deep.docx", p(deep_runs) + p(clicked_), rels=[("", "P1", "image", "media/a.png", False),
                                                                    ("", "L1", "hyperlink", "https://example.org/x", True)]), "docx")
check("docx: words nested too deep to be looked into are given; a picture that is a link itself has the address",
      md == "DEEPWORD\n\n[![Logo](word/media/a.png)](https://example.org/x)", repr(md))
nest = "".join('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText>HYPERLINK "http://e.org/%d"</w:instrText></w:r><w:r><w:fldChar '
               'w:fldCharType="separate"/></w:r>%s' % (i, r("w" * 20)) for i in range(20000)) + '<w:r><w:fldChar w:fldCharType="end"/></w:r>' * 20000
(md, note), secs = timed(text_of, docx("fields.docx", p(nest)), "docx", time.time() + 30)
check("docx: 20 000 fields one inside another: their words, one link", md.count("](") == 1 and md.count("w" * 20) == 20000 and secs < 8,
      "%.1f s %d %r" % (secs, md.count("]("), note))

# headings, lists and the numbers Word counts by itself: those of the lists below are LibreOffice's for the same file, but where
# it is said that they are Word's rule alone


def level(i, kind="decimal", text=None, start=1, more=""):
    return '<w:lvl w:ilvl="%d">%s<w:numFmt w:val="%s"/>%s<w:lvlText w:val="%s"/></w:lvl>' % (
        i, '<w:start w:val="%d"/>' % start if start is not None else "", kind, more, "%%%d." % (i + 1) if text is None else text)


OUTLINE = [level(k, text=t, more='<w:pStyle w:val="H%d"/>' % (k + 1)) for k, t in enumerate(("%1", "%1.%2", "%1.%2.%3"))]
PATTERNS = {
    0: level(0) + level(1, text="%1.%2") + level(2, "lowerLetter", "(%3)") + level(3, "bullet", "o"),
    1: level(0, "upperRoman", "Article %1") + level(1, "decimalZero", "%1.%2", more="<w:isLgl/>") + level(2, text="%3)", more='<w:lvlRestart w:val="0"/>'),
    2: level(0, start=None) + level(1, "ordinal", "%2"), 3: level(0, "upperLetter", "%1)", 25), 4: "".join(OUTLINE), 5: '<w:numStyleLink w:val="Listed"/>'}
NUMS = {1: (0, ""), 2: (0, ""), 3: (0, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="5"/></w:lvlOverride>'), 4: (1, ""), 5: (2, ""), 6: (3, ""),
        7: (4, ""), 8: (5, ""), 9: (0, '<w:lvlOverride w:ilvl="0">%s</w:lvlOverride>' % level(0, "upperLetter", "&lt;%1&gt;"))}
NUMBERING = "<w:numbering %s>%s%s</w:numbering>" % (NS, "".join('<w:abstractNum w:abstractNumId="%d">%s</w:abstractNum>' % x for x in PATTERNS.items()),
                                                    "".join('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/>%s</w:num>' % (n, a, o) for n, (a, o) in NUMS.items()))


def numbered(n=None, lvl=None):
    return "<w:numPr>%s%s</w:numPr>" % ('<w:ilvl w:val="%d"/>' % lvl if lvl is not None else "", '<w:numId w:val="%d"/>' % n if n is not None else "")


def style(sid, name, ppr="", base="N", kind="paragraph"):
    return '<w:style w:type="%s" w:styleId="%s"><w:name w:val="%s"/>%s<w:pPr>%s</w:pPr></w:style>' % (
        kind, sid, name, '<w:basedOn w:val="%s"/>' % base if base else "", ppr)


STYLES = "<w:styles %s>%s</w:styles>" % (NS, "".join((
    style("N", "Normal", base="").replace("<w:style ", '<w:style w:default="1" ', 1), style("T", "Title"),
    style("H1", "heading 1", numbered(7) + '<w:outlineLvl w:val="0"/>'), style("H2", "heading 2", numbered(7), "H1"),
    style("H3", "heading 3", numbered(None, 2), "H2"), style("Own", "Clause", '<w:outlineLvl w:val="1"/>'), style("Loop", "a loop", base="Loop"),
    style("Bul", "List Bullet", numbered(1, 3)), style("Listed", "Listed", numbered(1), "", "numbering"))))


def q(text, ppr="", sid=""):
    return "<w:p><w:pPr>%s%s</w:pPr>%s</w:p>" % ('<w:pStyle w:val="%s"/>' % sid if sid else "", ppr, r(text) if text else "")


def lists(name, *body):
    return text_of(docx(name, "".join(body), {"word/styles.xml": STYLES, "word/numbering.xml": NUMBERING},
                        [("", "Y1", "styles", "styles.xml", False), ("", "Y2", "numbering", "numbering.xml", False)]), "docx")


CLAUSE = "The tenant shall keep the premises in good repair and shall not make any change to them without the landlord's consent in writing."
md, note = lists("heads.docx", q("The deed", sid="T"), q("Terms", sid="H1"), q("Rent", sid="H2"), q("Due", sid="H3"), q("Repair", sid="H2"), q(CLAUSE, sid="H2"),
                 q("Unnumbered", numbered(0), "H2"), q("Last", sid="H1"), q("By its own style", sid="Own"), q("Body", '<w:outlineLvl w:val="9"/>', "Own"),
                 q("Plain", sid="Loop"), "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc(q("In a cell", sid="H1")), tc("x")))
check("docx: headings by the outline's level of their styles, with their numbers; a long clause in a heading's style is a paragraph",
      md == "# The deed\n\n# 1 Terms\n\n## 1.1 Rent\n\n### 1.1.1 Due\n\n## 1.2 Repair\n\n1.3 %s\n\n## Unnumbered\n\n# 2 Last\n\n## By its own style\n\n"
      "Body\n\nPlain\n\n3 In a cell | x" % CLAUSE, repr(md))
md, note = lists("lists.docx", *([q("i%d" % k, numbered(*x)) for k, x in enumerate(((1, 0), (1, 1), (1, 1), (1, 2), (1, 3), (1, 0), (1, 1)))]
                                 + [q("between"), q("on", numbered(2, 0)), q("own start", numbered(3, 0)), q("goes on", numbered(1, 0)), q("bullet", sid="Bul"),
                                    q("other look", numbered(9, 0))]))
check("docx: a list is nested as its levels are, its numbers as Word shows them; a list of the same pattern goes on, one with a start of its own does not",
      md == "1. i0\n   - 1.1 i1\n   - 1.2 i2\n     - (a) i3\n       - i4\n2. i5\n   - 2.1 i6\n\nbetween\n\n3. on\n5. own start\n6. goes on\n   - bullet\n"
      "- <G> other look", repr(md))
md, note = lists("kinds.docx", *[q("k", numbered(*x)) for x in ((4, 0), (4, 1), (4, 2), (4, 1), (4, 2), (5, 0), (5, 0), (5, 1), (6, 0), (6, 0), (6, 0), (8, 0), (99, 0), (1, 7))])
check("docx: Roman, zero-led and legal numbers, letters past Z; a level that never starts anew (Word's rule); a start of none is nought; a list's style",
      re.findall(r"(?m)^\s*(?:- )?(.*?) ?k$", md) == ["Article I", "1.01", "1)", "1.02", "2)", "0.", "1.", "", "Y)", "Z)", "AA)", "1.", "", ""], repr(md))
check("... a number of a kind not known is left out, and told", note == "1 automatic number(s) of a kind not read here left out", repr(note))
was_ = NUMBERING


def pattern(*levels):
    """The numbering of one list made of these levels."""
    return "<w:numbering %s><w:abstractNum w:abstractNumId='0'>%s</w:abstractNum>%s</w:numbering>" % (NS, "".join(levels), "".join(
        '<w:num w:numId="%d"><w:abstractNumId w:val="0"/>%s</w:num>' % x for x in (
            (1, ""), (2, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="5"/></w:lvlOverride><w:lvlOverride w:ilvl="1"><w:startOverride w:val="5"/></w:lvlOverride>'))))


NUMBERING = pattern(level(0), level(1, text="%1.%2"))
md, note = lists("starts.docx", *[q("k", numbered(*x)) for x in ((2, 0), (2, 0), (2, 1), (2, 1), (2, 0), (2, 1))])
check("docx: a list with starts of its own goes on from them, and a level begins there each time it starts anew (the standard's rule)",
      re.findall(r"(?m)^\s*(?:- )?(.*?) k$", md) == ["5.", "6.", "6.5", "6.6", "7.", "7.5"], repr(md))
NUMBERING = pattern(level(0, start=3), level(1, text="%1.%2"))
md, note = lists("deeper.docx", q("deep", numbered(1, 1)), q("top", numbered(1, 0)), q("under", numbered(None, 1), "One"))
check("docx: a list that opens at a deeper level has the levels above at their start", md == "- 3.1 deep\n4. top\n\nunder", repr(md))
box = "<w:r><w:pict><w:txbxContent>%s</w:txbxContent></w:pict></w:r>"
NUMBERING = pattern(level(0))
md, note = lists("stories.docx", q("a", numbered(1, 0)), q("b", numbered(1, 0)).replace("</w:p>", box % (q("in", numbered(1, 0)) + q("in", numbered(1, 0))) + "</w:p>"), q("c", numbered(1, 0)))
check("docx: a text box counts for itself, and the text round it goes on", md == "1. a\n2. b\n\n1. in\n2. in\n\n3. c", repr(md))
NUMBERING = pattern(level(0).replace('<w:numFmt w:val="decimal"/>', '<mc:AlternateContent><mc:Choice Requires="w14"><w:numFmt w:val="custom" w:format="001"/></mc:Choice></mc:AlternateContent>'),
                    level(1, more="<w:rPr><w:vanish/></w:rPr>"), level(2, "none", "#"), level(-1), level(10 ** 6))
md, note = lists("odd.docx", *[q("k", numbered(1, x)) for x in (0, 1, 2, -1, 10 ** 6)] + [q(CLAUSE, '<w:outlineLvl w:val="0"/>' + numbered(1, 2))])
check("docx: a format of the author's own is not taken for plain digits; a hidden number is not shown; one that looks like Markdown is escaped; no level but nine",
      md == "- k\n\nk\n\n- \\# k\n\nk\n\nk\n\n\\# " + CLAUSE and note.startswith("1 automatic number(s)"), "%r %r" % (md, note))
NUMBERING = pattern(level(0))
no_mark = q("", numbered(1, 0)).replace("</w:pPr>", '<w:rPr><w:moveFrom w:id="1" w:author="a"/></w:rPr></w:pPr>')
md, note = lists("cells.docx", "<w:tbl><w:tr>%s%s</w:tr><w:tr>%s%s</w:tr></w:tbl>" % (tc(q("", numbered(1, 0))), tc("row"), tc(q("", numbered(1, 0))), tc("row")), no_mark, q("on", numbered(1, 0)))
check("docx: a number alone in a cell stands in it; a paragraph moved away takes none", md == "1. | row\n\n2. | row\n\n3. on", repr(md))
NUMBERING = was_
md, note = lists("own.docx", q("a", sid="H1"), q("b", sid="H2"), q("c", numbered(7), "H2"), q("d", numbered(None, 1), "H1"),
                 q("See", sid="H1").replace("<w:r>", '<w:hyperlink r:id="L1"><w:r>', 1).replace("</w:r></w:p>", "</w:r></w:hyperlink></w:p>"))
NUMBERING = NUMBERING.replace("</w:numbering>", '<w:abstractNum w:abstractNumId="50">%s%s</w:abstractNum><w:num w:numId="50"><w:abstractNumId w:val="50"/></w:num></w:numbering>' % (
    level(0), level(1, text="Y%1.%2")))
other, _n = lists("other.docx", q("a", numbered(50), "H2"), q("b", numbered(50), "H2"))
NUMBERING = was_
check("docx: ... and one that names another list too (LibreOffice's rule)", other == "## Y1.1 a\n\n## Y1.2 b", repr(other))
check("docx: a paragraph that names its style's list keeps the style's level, one that names a level has it",
      md.startswith("# 1 a\n\n## 1.1 b\n\n## 1.2 c\n\n# 1.3 d\n\n"), repr(md))
gone_box = ('<w:p><w:del w:id="1" w:author="a"><w:r><w:fldChar w:fldCharType="begin"><w:ffData><w:checkBox><w:checked/></w:checkBox></w:ffData></w:fldChar></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:del>%s</w:p>' % r("kept"))
long_ = field('HYPERLINK "https://example.org/(%s)"' % ("a" * 250), r("Head"))
md, note = lists("last.docx", gone_box, q("X", sid="Own").replace(r("X"), long_))
check("docx: a deleted form's box is gone; a heading's length is its words', not its link's", md == "kept\n\n## [Head](<https://example.org/(%s)>)" % ("a" * 250), repr(md))
NUMBERING = pattern(level(0), level(1, "none", "*%1*"), level(2, text="%2.%3")).replace("</w:num></w:numbering>", '<w:lvlOverride w:ilvl="77">%s</w:lvlOverride></w:num></w:numbering>' % level(77))
clause_ = "a clause whose words go on and on, " * 5 + "to its end."
md, note = lists("marks.docx", q("k", numbered(1, 0)), q("k", numbered(1, 1)), q("k", numbered(1, 2)), q("k", numbered(2, 77)), q(clause_, '<w:outlineLvl w:val="0"/>' + numbered(1, 0)),
                 '<w:p><w:r><w:footnoteReference w:id="1"/></w:r></w:p>')
check("docx: a mark's own signs are escaped; a number over a level that shows none is left out; an override of no level is none",
      md.startswith("1. k\n   - \\*1\\* k\n     - k\n\nk\n\n2. " + clause_) and note.startswith("1 automatic number(s)"), "%r %r" % (md, note))
parts_ = {"word/styles.xml": STYLES, "word/numbering.xml": pattern(level(0)), "word/footnotes.xml": "<w:footnotes %s>%s</w:footnotes>" % (NS, "".join(
    '<w:footnote w:id="%d">%s%s</w:footnote>' % (i, q("note", numbered(1, 0)), p(opened) + p("after", END) if i == 1 else "") for i in (1, 2)))}
md, note = text_of(docx("notes3.docx", q("a", numbered(1, 0)) + q("b", numbered(1, 0)) + "".join('<w:p><w:r><w:footnoteReference w:id="%d"/></w:r></w:p>' % i for i in (1, 2)), parts_,
                        [("", "Y1", "styles", "styles.xml", False), ("", "Y2", "numbering", "numbering.xml", False), ("", "F1", "footnotes", "footnotes.xml", False)]), "docx")
check("docx: the notes count for themselves; a link over two paragraphs of a note has both",
      "[^1]: 1. note\n" in md and "[^2]: 2. note" in md and "[one](https://example.org/long)" in md and "[after](https://example.org/long)" in md, repr(md))
NUMBERING = was_
real_, most_, part_ = docreaders._Clock.tick, 0, False
for k_ in range(1, 40):
    left_ = [k_]

    def tick(self):
        left_[0] -= 1
        if left_[0] == 0:
            raise docreaders.Late()
    docreaders._Clock.tick = tick
    try:
        md, note = lists("late.docx", *[q("item%d" % i, numbered(1, 0)) for i in range(8)])
    finally:
        docreaders._Clock.tick = real_
    if md.count("item") < most_:
        break                                               # (what stood a tick earlier is gone)
    most_, part_ = md.count("item"), part_ or 0 < md.count("item") < 8
    if left_[0] > 0 or "failed" in note or "time ran out" not in note or md != "\n".join("%d. item%d" % (i + 1, i) for i in range(md.count("item"))):
        break
check("docx: the time running out in a list leaves the items before it, and says so", part_ and left_[0] > 0 and md.count("item") == 8, "%d %r %r" % (k_, md, note))
NUMBERING = "<w:numbering %s><w:abstractNum w:abstractNumId='0'>%s</w:abstractNum><w:num w:numId='1'><w:abstractNumId w:val='0'/></w:num></w:numbering>" % (
    NS, level(0, text="%1." * 50000) + level(1, start=int("9" * 4000)) + level(2, "bullet", "-") * 50000)
(md, note), secs = timed(lists, "hostile.docx", "".join(q("k", numbered(1, i % 3)) for i in range(30000)))
check("docx: a list's pattern of 150 000 characters, of 50 000 levels, a start of 4 000 digits cost nothing by the paragraph",
      md.count("k") == 30000 and note.startswith("20000 automatic number(s)") and secs < 8, "%.1f s %r" % (secs, note))
NUMBERING = was_
gone = '<w:p><w:pPr>%s<w:rPr><w:%s/></w:rPr></w:pPr><w:%s><w:r>%s<w:%s>GONE</w:%s></w:r></w:%s></w:p>'
md, note = lists("count.docx", q("a", numbered(1, 0)), q("", numbered(1, 0)), q("b", numbered(1, 0)), gone % (numbered(1, 0), "del", "del", "", "delText", "delText", "del"),
                 gone % (numbered(1, 0), "vanish", "smartTag", "<w:rPr><w:vanish/></w:rPr>", "t", "t", "smartTag"), q("c", numbered(1, 0)),
                 "<w:tbl><w:tr>%s%s</w:tr></w:tbl>" % (tc(q("d", numbered(1, 0)) + q("e", numbered(1, 0))), tc(q("f", numbered(1, 3)))), q("g", numbered(1, 0)))
check("docx: an empty paragraph of a list counts, a deleted or a hidden one does not (Word's rule); a list in a cell keeps its numbers",
      md == "1. a\n3. b\n4. c\n\n5. d 6. e | f\n\n7. g", repr(md))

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

HIGH = '<w:vertAlign w:val="superscript"/>'
md, note = text_of(docx("raised.docx", p("10", r("6", HIGH), " K, ", r("10"), r("\u2212", HIGH), r("23", HIGH), " J, England", r("1,5", HIGH), ", 1",
                                         r("st", HIGH), ", km", r("2", HIGH), ", CO", r("2", '<w:vertAlign w:val="subscript"/>'))
                        + p("By a style 10", r("7", '<w:rStyle w:val="Up"/>'), ", undone 10", r("8", '<w:rStyle w:val="Up"/><w:vertAlign w:val="baseline"/>')),
                        {"word/styles.xml": "<w:styles %s>%s</w:styles>" % (
                            NS, '<w:style w:type="character" w:styleId="Base"><w:rPr>%s</w:rPr></w:style><w:style w:type="character" w:styleId="Up">'
                                '<w:basedOn w:val="Base"/></w:style>' % HIGH)},
                        [("", "Y1", "styles", "styles.xml", False)]), "docx")
check("docx: a raised figure is told from the number or the word it stands at (10^6), by its run and by its style",
      md == "10^6 K, 10^\u221223 J, England^1,5, 1st, km2, CO2\n\nBy a style 10^7, undone 108", repr(md))

# ---------------------------------------------------------------- broken and hostile
md, note = text_of(package("cut.docx", "word/document.xml", {
    "word/document.xml": "<w:document %s><w:body>%s<w:p><w:r><w:t>and th" % (NS, p("KEPT"))}), "docx")
check("docx: XML that breaks gives what came before it, and says so", md.startswith("KEPT") and "its XML breaks" in note, "%r %r" % (md, note))
md, note = text_of(package("bomb.docx", "word/document.xml", {
    "word/document.xml": '<!DOCTYPE x [<!ENTITY a "aaaa">]><w:document %s><w:body>%s</w:body></w:document>' % (NS, p("&a;"))}), "docx")
check("docx: a part with a DOCTYPE is refused", "aaaa" not in md and "DOCTYPE" in note, "%r %r" % (md, note))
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


LEVELS = "".join('<c:lvl>%s</c:lvl>' % "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % x for x in lv) for lv in (
    [(0, "Q1"), (1, "Q2"), (2, "Q1"), (3, "Q2")], [(0, "2023"), (2, "2024")]))


def series(name, cat, vals, code="General"):
    return ('<c:ser><c:tx><c:v>%s</c:v></c:tx>%s<c:val><c:numLit><c:formatCode>%s</c:formatCode>%s</c:numLit></c:val></c:ser>' % (
        name, cat, code, "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % x for x in enumerate(vals))))


def chart(inner, before="", title=""):
    return '<c:chartSpace %s>%s<c:chart>%s<c:plotArea><c:lineChart>%s</c:lineChart></c:plotArea></c:chart></c:chartSpace>' % (NS, before, title, inner)


DAYS = '<c:cat><c:numLit><c:formatCode>yyyy-mm-dd</c:formatCode><c:pt idx="0"><c:v>42735</c:v></c:pt></c:numLit></c:cat>'
CELL_TITLE = "<c:title><c:tx><c:strRef><c:strCache><c:pt idx='0'><c:v>From a cell</c:v></c:pt></c:strCache></c:strRef></c:tx></c:title>"
rows_, officexml.CHART_ROWS = officexml.CHART_ROWS, 3
hit = '<p:sp><p:nvSpPr><p:cNvPr id="2" name="n"%s><a:hlinkClick r:id="L1"/></p:cNvPr><p:nvPr>%s</p:nvPr></p:nvSpPr><p:txBody>%s</p:txBody></p:sp>'
words_ = "<a:p><a:r><a:t>%s</a:t></a:r></a:p>"
md, note = text_of(pptx("deck2.pptx", [("", "".join((
    hit % ("", '<p:ph type="title"/>', words_ % "Linked title"), hit % (' hidden="1"', "", words_ % "First" + words_ % "second"),
    frame % '<a:tbl><a:tr><a:tc hMerge="0"><a:txBody>%s</a:txBody></a:tc><a:tc vMerge="false"><a:txBody>%s</a:txBody></a:tc></a:tr></a:tbl>' % (
        words_ % "here", words_ % "- too"),
    frame % '<c:chart r:id="C1"/>', frame % '<c:chart r:id="C2"/>', frame % '<c:chart r:id="C3"/>',
    frame % '<cx:chart xmlns:cx="http://schemas.microsoft.com/office/drawing/2014/chartex" r:id="C1"/>')))],
    {"ppt/charts/c1.xml": chart(series("s", "<c:cat><c:multiLvlStrRef><c:multiLvlStrCache>%s</c:multiLvlStrCache></c:multiLvlStrRef></c:cat>" % LEVELS,
                                       (1, 2, 3, 4)), title=CELL_TITLE),
     "ppt/charts/c2.xml": chart(series("s", DAYS, (5,)), before="<c:date1904/>"),
     "ppt/charts/c3.xml": chart("".join(series("s%d" % i, DAYS.replace("42735", "%d" % (42735 + i)), (i,)) for i in range(5)))},
    [(0, "L1", "hyperlink", OUT, True)] + [(0, "C%d" % i, "chart", "../charts/c%d.xml" % i, False) for i in (1, 2, 3)]), "pptx")
check("pptx: a title's link and a shape's, on its first words; a hidden shape is counted; hMerge=0 covers nothing",
      md.startswith("## Slide 1: [Linked title](%s)\n\n[First](%s)\n\nsecond\n\nhere | - too\n\n" % (OUT, OUT))
      and "1 hidden shape(s) read with the others" in note, "%r %r" % (md[:300], note))
check("... categories of two levels, a title from a cell; the rows and the series past the cap are told",
      "· From a cell]\n\n | s\n2023 / Q1 | 1\n2023 / Q2 | 2\n2024 / Q1 | 3\n\n[chart" in md and "rows of a chart past its first 3 left out" in note
      and "series of a chart past its first 3 left out: 2" in note, "%r %r" % (md[300:], note))
check("... a chart's days counted from 1904 are its own", "\n2021-01-01 | 5\n" in md and "\n2016-12-31 | 0\n" in md, repr(md[300:]))
check("... a chart of the new kinds is named, not read", md.endswith("[chart · not read]"), repr(md[-60:]))
officexml.CHART_ROWS = rows_
axis = docreaders._xml(("<x %s>%s</x>" % (NS, ("<c:lvl>%s</c:lvl>" % "".join('<c:pt idx="%d"><c:v>v</c:v></c:pt>' % i for i in range(60000))) * 2)
                        ).encode("utf-8"), docreaders._Clock(None))[0]
got, secs = timed(officexml.points, axis)
check("a chart's axis of 2 x 60 000 labels", len(got) == 60000 and secs < 8, "%.1f s" % secs)


def item(text, look="", lvl=0):
    return '<a:p><a:pPr lvl="%d">%s</a:pPr>%s</a:p>' % (lvl, look, "<a:r><a:t>%s</a:t></a:r>" % text if text else "")


def auto(kind="arabicPeriod", start=0):
    return '<a:buAutoNum type="%s"%s/>' % (kind, ' startAt="%d"' % start if start else "")


held = '<p:sp><p:nvSpPr><p:cNvPr id="2" name="n"/><p:nvPr>%s</p:nvPr></p:nvSpPr><p:txBody>%s</p:txBody></p:sp>'
md, note = text_of(pptx("letters.pptx", [("", held % ("", "".join(item("w", auto("alphaLcPeriod")) for _i in range(28))))]), "pptx")
check("pptx: after the 26th letter a bullet, for the letters it goes on with are not known", "- z. w\n- w\n- w" in md and note.startswith("2 automatic"), "%r %r" % (md[-60:], note))
DOT, NONE = '<a:buChar char="x"/>', "<a:buNone/>"
runs_ = (((auto(), 0), (auto(), 0), (NONE, 0), (auto(), 0)), ((auto(), 0), (auto(), None), (auto(), 0)), ((auto(), 0), (auto("alphaLcParenR"), 1), (auto("alphaLcParenR"), 1),
         (auto(), 0), (auto("alphaLcParenR"), 1)), ((auto("romanUcPeriod"), 0), (auto("alphaUcParenBoth"), 1), (auto("circleNumDbPlain"), 0)),
         ((auto(start=4), 0), (auto(start=4), 0), (auto(), 0)), ((auto(), 0), (DOT, 0), (auto(), 0)), ((auto(), 0), (NONE, 1), (auto(), 0)))
md, note = text_of(pptx("numbers.pptx", [("", held % ("", "".join(item("" if lvl is None else "w", look, lvl or 0) for look, lvl in x))) for x in runs_]), "pptx")
check("pptx: the numbers it counts by itself, as LibreOffice shows them: a paragraph with none starts the count anew, an empty one takes no number",
      [re.findall(r"(?m)^\s*(?:- )?(.*?) ?w$", x) for x in md.split("## Slide ")[1:]] == [
          ["1.", "2.", "", "1."], ["1.", "2."], ["1.", "a)", "b)", "2.", "a)"], ["I.", "(A)", ""], ["4.", "5.", "1."], ["1.", "", "1."], ["1.", "", "2."]]
      and note == "1 automatic number(s) of a kind not read here left out", "%r %r" % (md, note))
BODY = "<p:sldLayout %s><p:cSld><p:spTree>%s</p:spTree></p:cSld></p:sldLayout>" % (NS, "".join(
    '<p:sp><p:nvSpPr><p:nvPr><p:ph %s/></p:nvPr></p:nvSpPr><p:txBody><a:lstStyle>%s</a:lstStyle></p:txBody></p:sp>' % x for x in (
        ('type="title"', "<a:lvl1pPr>%s</a:lvl1pPr>" % NONE), ('type="body" idx="1"', "<a:lvl5pPr>%s</a:lvl5pPr>" % DOT), ('type="body" idx="2"', "<a:lvl1pPr>%s</a:lvl1pPr>" % NONE))))
MASTER = "<p:sldMaster %s><p:cSld><p:spTree><p:sp><p:nvSpPr><p:nvPr><p:ph type='body'/></p:nvPr></p:nvSpPr><p:txBody><a:lstStyle><a:lvl3pPr><a:buChar char='x'/></a:lvl3pPr></a:lstStyle></p:txBody></p:sp></p:spTree></p:cSld><p:txStyles><p:bodyStyle><a:lvl1pPr>%s</a:lvl1pPr><a:lvl2pPr>%s</a:lvl2pPr></p:bodyStyle></p:txStyles></p:sldMaster>" % (NS, DOT, DOT)
md, note = text_of(pptx("inherit.pptx", [("", held % ('<p:ph idx="1"/>', item("one") + item("two", lvl=1) + item("deep", lvl=2) + item("three", NONE)) + held % ('<p:ph type="body"/>', item("no idx") + item("its layout's", lvl=4)) + held % ('<p:ph type="body" idx="2"/>', item("four"))
                                          + held % ("", item("five")) + hit % ("", "", item("six", DOT) + item("seven", DOT)) + frame % ("<a:tbl><a:tr><a:tc><a:txBody>%s</a:txBody></a:tc><a:tc><a:txBody>%s</a:txBody></a:tc></a:tr></a:tbl>" % (
                                              item("c1", DOT) + item("c2", DOT), item("c3"))))],
                        {"ppt/slideLayouts/l1.xml": BODY, "ppt/slideMasters/m1.xml": MASTER, "ppt/slideLayouts/_rels/l1.xml.rels": (
                            '<Relationships xmlns="%spackage/2006/relationships"><Relationship Id="m" Type="%sslideMaster" Target="../slideMasters/m1.xml"/></Relationships>' % (OOX, REL))},
                        [(0, "Y1", "slideLayout", "../slideLayouts/l1.xml", False), (0, "L1", "hyperlink", OUT, True)]), "pptx")
check("pptx: a bullet a paragraph has from the master is one, but where the layout or the paragraph takes it away; bullets in a cell",
      md == "## Slide 1\n\n- one\n  - two\n    - deep\n\nthree\n\n- no idx\n  - its layout's\n\nfour\n\nfive\n\n- [six](%s)\n- seven\n\n\u2022 c1 \u2022 c2 | c3" % OUT, repr(md))


up_run = '<a:r><a:rPr baseline="%d"/><a:t>%s</a:t></a:r>'
md, note = text_of(pptx("raised.pptx", [("", sp(["<a:r><a:t>10</a:t></a:r>" + up_run % (30000, "6") + "<a:r><a:t> K, CO</a:t></a:r>"
                                                 + up_run % (-25000, "2")]))]), "pptx")
check("pptx: a raised figure is told from its number, a lowered one is as it was", "10^6 K, CO2" in md, repr(md))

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
    ("0.000965925925925926", "mm:ss.00", "00:01:23.46"), ("0.000965925925925926", "[mm]:ss.00", "01:23.46"), ("0.284722222222222", "[m]", "410"),
    ("0.000965925925925926", "[s].000", "83.456"), ("1.005", "0.00E+00", "1.01E+00"), ("9999", "0.0E+00", "1.0E+04"),
    ("150", "[>100]0.0;0", "150"), ("0.5", "# ?/?", "0.5"), ("5551234", "000-0000", "5551234"), ("1234567", "##0.0E+0", "1234567"), ("5", ";;;", "5"))
md, note = text_of(xlsx("formats.xlsx", [("S", "", "", "".join(row(i, c("A%d" % i, v, style=i)) for i, (v, _f, _s) in enumerate(SHOWN, 1)), "")],
                        [f for _v, f, _s in SHOWN]), "xlsx")
bad = [x + (g,) for x, g in zip(SHOWN, md.split("\n")[1:]) if x[2] != g]
check("xlsx: a number is shown as its cell's format does, a date as ISO writes it, a format of an odd shape as stored (%d)" % len(SHOWN),
      not bad and len(md.split("\n")) == len(SHOWN) + 1, repr(bad or md[-300:]))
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
threads = xlsx("threads.xlsx", [("T", "", "", row(1, c("A1", "5")), "")], parts={
    "xl/c1.xml": "<comments xmlns='urn:x'><commentList><comment ref='A1'><text><t>[Threaded comment] Your version of Excel ...</t></text></comment>"
                 "</commentList></comments>",
    "xl/t1.xml": "<ThreadedComments xmlns='urn:y'><threadedComment ref='A1'><text>Why 5?</text></threadedComment><threadedComment ref='A1'><text>"
                 "Counted.</text></threadedComment></ThreadedComments>",
    "xl/d1.xml": '<xdr:wsDr xmlns:xdr="urn:z" %s><xdr:sp><xdr:txBody>%s%s</xdr:txBody></xdr:sp></xdr:wsDr>' % (
        NS, words_ % "## A box", words_ % "x | y")},
    rels=[("xl/worksheets/sheet1.xml", "K1", "comments", "../c1.xml", False), ("xl/worksheets/sheet1.xml", "K2", "threadedComment", "../t1.xml", False),
          ("xl/worksheets/sheet1.xml", "K3", "drawing", "../d1.xml", False)])
md, _n = text_of(threads, "xlsx")
check("xlsx: a thread of comments in place of the word on the program's version; a text box of the sheet, which is no heading",
      md == "## T\n\\## A box\nx \\| y\n5 [^1]\n[^1]: Why 5? / Counted.", repr(md))
cap, officexml.TEXT_CHARS = officexml.TEXT_CHARS, 30
md, note = text_of(xlsx("long.xlsx", [(x, "", "", "".join(row(i, c("A%d" % i, "%d" % i)) for i in range(1, 30)), "") for x in "PQ"]), "xlsx")
officexml.TEXT_CHARS = cap
check("xlsx: past the cap of the text it stops, and says where", "\n13" in md and "\n14" not in md and 'in sheet "P" at its row' in note
      and "1 sheet(s) after it not read" in note, "%r %r" % (md, note))


def without(path, name, gone=(), put=()):
    """A copy of the file with no parts `gone`, and with other bytes for those of `put`."""
    out = os.path.join(TMP, name)
    with zipfile.ZipFile(path) as z, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as to:
        for i in z.namelist():
            if i not in gone:
                to.writestr(i, dict(put).get(i) or z.read(i))
    return out


whole = xlsx("whole.xlsx", [("A", "", "", row(1, c("A1", "0", "s"), c("B1", "44197", style=1)), ""), ("B", "", "", row(1, c("A1", "7")), "")],
             ["yyyy-mm-dd"], ["<t>word</t>"])
rels_ = "xl/_rels/workbook.xml.rels"
md, note = text_of(without(whole, "w1.xlsx", [rels_]), "xlsx")
check("xlsx: a workbook of which no sheet was read has no text, and says why", (md, note) == ("", "none of its sheets could be read"), "%r %r" % (md, note))
md, note = text_of(without(whole, "w2.xlsx", ["xl/worksheets/sheet1.xml"]), "xlsx")
check("... a sheet whose part is missing says so", md == "## A\n[sheet · not read · A]\n## B\n7", repr(md))
with zipfile.ZipFile(whole) as z:
    unlinked = z.read(rels_).decode("utf-8").replace("sharedStrings.xml", "nowhere.xml").replace("styles.xml", "nostyles.xml").encode("utf-8")
md, note = text_of(without(whole, "w3.xlsx", put=[(rels_, unlinked)]), "xlsx")
check("... strings and formats under their usual names are found though the list is wrong", md == "## A\nword | 2021-01-01\n## B\n7", repr(md))
md, note = text_of(without(whole, "w4.xlsx", ["xl/sharedStrings.xml", "xl/styles.xml"]), "xlsx")
check("... where they are missing it is told", "1 cell(s) whose text the file does not hold" in note and "the format of 1 number(s) is not in the file" in note,
      "%r %r" % (md, note))
with zipfile.ZipFile(whole) as z:
    torn = z.read("xl/worksheets/sheet1.xml").replace(b"</row>", b'</row><row r="2"><c r="A2"><v>3</v></c></row><row r="3"><c')
md, note = text_of(without(whole, "w5.xlsx", put=[("xl/worksheets/sheet1.xml", torn)]), "xlsx")
check("... a sheet whose XML breaks says from which row it is not read, by its name",
      "\n3\n[rows · not read · 3-? · A]\n## B" in md and note.startswith('sheet "A": its XML breaks'), "%r %r" % (md, note))
md, note = text_of(without(whole, "w6.xlsx", put=[("xl/worksheets/sheet1.xml", torn.replace(b"</row><row r=\"2\">", b"</row></sheetData><x>"))]), "xlsx")
check("... one that breaks after its last row has them all", "not read" not in md and "its XML breaks" in note, "%r %r" % (md, note))
md, note = text_of(without(pptx("lone.pptx", [("", sp(["LOST"]))]), "d0.pptx", ["ppt/slides/slide9.xml"]), "pptx")
check("pptx: a presentation of which no slide was read has no text, and says why", (md, note) == ("", "none of its slides could be read"), "%r %r" % (md, note))
md, note = text_of(without(deck, "d1.pptx", ["ppt/slides/slide9.xml"]), "pptx")
check("pptx: a slide whose part is missing keeps its number", md.startswith("## Slide 1\n\n[slide · not read · 1]\n\n## Slide 2"), repr(md))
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
grid = "<a:tbl>%s</a:tbl>" % ("<a:tr>%s</a:tr>" % ("<a:tc><a:txBody>%s</a:txBody></a:tc>" % (words_ % "cell") * 2) * 50)
md, note = out_of_time(60, pptx("late2.pptx", [("", sp(["T"], "title") + sp(["Before it"]) + frame % grid)]), "pptx")
check("... the slide it ran out in keeps what was read of it", md.startswith("## Slide 1: T\n\nBefore it\n\ncell | cell\n") and md.count("cell") < 100
      and "the rest of it" in note, "%r %r" % (md[:80], note))

rich = '<r><t>%s</t></r><r><rPr><vertAlign val="superscript"/></rPr><t>%s</t></r><r><t xml:space="preserve">%s</t></r>'
md, note = text_of(xlsx("raised.xlsx", [("S", "", "", row(1, c("A1", "0", "s"), '<c r="B1" t="inlineStr"><is>%s</is></c>' % (rich % ("England", "1", "")))
                                         + row(2, c("A2", "1", "s"), c("B2", "106")), "")], strings=[rich % ("10", "6", " K"), rich % ("5 m", "3", "")]), "xlsx")
check("xlsx: a raised figure in a cell's text is told from its number", "10^6 K" in md and "England^1" in md and "5 m3" in md and "106" in md, repr(md))

# ---------------------------------------------------------------- a whole read, with no library for these files
env = {"READ_PAGE_SKIP": "env,browser", "READ_PAGE_TRACE": "1", "PYTHONNOUSERSITE": "1"}
got = run_read(book, env=env)
check("cli: a workbook is read by our own reader, in its process", got.manifest.get("status") == "ok" and "rich text" in got.file("content.md")
      and b"event=document.own" in got.err and "formula cell(s)" in got.text, "%s %r" % (got.manifest.get("status"), got.text[:300]))
got = run_read(deck, env=env)
check("cli: a deck's hidden slide and its title are in the outline's line and the text",
      "## Slide 1: The title" in got.file("content.md") and "[slide · hidden in the file · 2]" in got.file("content.md"), repr(got.text[:300]))



def spoiled(path, name, part):
    """A copy of the file one of whose parts does not unpack."""
    with open(path, "rb") as fh:
        data = bytearray(fh.read())
    with zipfile.ZipFile(path) as z:
        i = z.getinfo(part)
    at = i.header_offset + 30 + len(part)
    data[at:at + i.compress_size] = b"\xff" * i.compress_size
    out = os.path.join(TMP, name)
    with open(out, "wb") as fh:
        fh.write(bytes(data))
    return out


for path, name, part, status, held in (
        (whole, "bad.xlsx", "xl/worksheets/sheet1.xml", "error", "[rows · not read · 1-? · A]"),
        (pptx("full.pptx", [("", sp(["A slide whose words were read. " * 12])), ("", sp(["LOST"]))]), "bad.pptx", "ppt/slides/slide8.xml", "ok",
         "[slide · not read · 2]")):
    got = run_read(spoiled(path, name, part), env=env)
    sig = (got.manifest.get("signals") or {}).get("broken_archive") or {}
    check("cli: %s with a part that does not unpack is `%s`, the archive named damaged, the place marked" % (name, status),
          got.manifest.get("status") == status and sig.get("how") == "damaged" and any(part in x for x in sig.get("not_whole") or [])
          and "damaged" in (got.manifest.get("advice") or "") and held in got.file("content.md"),
          "%s %r %r" % (got.manifest.get("status"), sig, got.file("content.md")[-200:]))

# a damaged part that is not packed shows as broken XML before its checksum is reached
stored = os.path.join(TMP, "stored.xlsx")
big = xlsx("big.xlsx", [("A", "", "", row(1, c("A1", "A sheet whose words were read. " * 12, "inlineStr")), ""),
                        ("B", "", "", "".join(row(i, c("A%d" % i, "%d" % (i + 6))) for i in range(1, 9000)), "")])
with zipfile.ZipFile(big) as z, zipfile.ZipFile(stored, "w") as to:
    for n_ in z.namelist():
        to.writestr(n_, z.read(n_))
with open(stored, "rb") as fh:
    data = fh.read()
with open(stored, "wb") as fh:
    fh.write(data.replace(b'><v>7<', b'><<>7<'))
got = run_read(stored, env=env)
check("cli: one whose XML breaks by the damage too", "its XML breaks" in str(got.manifest) and got.manifest.get("status") == "ok" and ((got.manifest.get("signals") or {}).get("broken_archive") or {}).get("how") == "damaged"
      and "[rows · not read · 1-? · B]" in got.file("content.md"), "%s %r" % (got.manifest, got.file("content.md")))
got = run_read(without(whole, "none.xlsx", [rels_]), env=env)
check("cli: a workbook none of whose sheets could be read is `empty`, not its sheets' names", got.manifest.get("status") == "empty"
      and "none of its sheets" in str(got.manifest), repr(got.manifest))

sys.exit(check.done())
