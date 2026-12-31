"""The block rule: what the extractor dropped goes back. No network.

    python -X utf8 tests/blocks.py

The extractor only suggests. A block of page.md that is not in the text and is prose, code, a
table or a captioned figure goes back after its neighbour that the extractor kept; menus, lists of
links, fragments and cookie banners stay out, and the header says how much stayed out. The test
has no markup of its own: every paragraph, code block and table of page.md is in the text exactly
once.
"""
import importlib.util
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import blockrule                                             # noqa: E402
from harness import LINEAR_RATIO, Checks, linear_time, run_read, serve     # noqa: E402

check = Checks()

INTRO = ("INTRO-PARA Python is an easy to learn, powerful programming language. It has efficient high-level "
         "data structures and a simple but effective approach to object-oriented programming.")
DROPPED = ("DROPPED-PARA Let us try some simple Python commands. Start the interpreter and wait for the primary "
           "prompt, which should not take long; the operators work just as they do in most other languages.")
KEPT2 = ("KEPT-PARA-TWO Of course, we can use Python for more complicated tasks than adding two and two "
         "together. For instance, we can write an initial part of the Fibonacci series as follows.")
CODE = "```\n>>> DROPPED_CODE = 2 + 2\n>>> 50 - 5*6\n20\n```"
TABLE = "| Operator | Meaning |\n|---|---|\n| + | DROPPED-TABLE addition |\n| - | subtraction |"
MENU = "* [Home](/)\n* [Docs](/docs)\n* [Blog](/blog)\n* [About us](/about)\n* [Download](/dl)"
COOKIE = ("We use cookies to improve your experience. By using this site you accept our cookie policy "
          "and the privacy terms that come with it. [Accept](#) [Settings](#)")
PAGE = "\n\n".join(["[Skip to content](#main)", MENU, "# The Python Tutorial", INTRO,
                    "## 3.1. Using Python as a Calculator", DROPPED, CODE, TABLE, "## 3.2. First Steps", KEPT2,
                    COOKIE, "Share", "© 2001-2026 Python Software Foundation. All rights reserved."])
CONTENT = "\n\n".join(["# The Python Tutorial", INTRO.replace("powerful", "*powerful*"), "## 3.2. First Steps", KEPT2])

WORD = re.compile(r"[぀-ヿ㐀-䶿一-鿿豈-﫿가-힯]|"
                  r"[^\W_぀-ヿ㐀-䶿一-鿿豈-﫿가-힯]+")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")


def words(s):
    return [w.lower() for w in WORD.findall(LINK.sub(r"\1", s))]


def grams(ws, k=5):
    k = min(k, len(ws))
    return [" ".join(ws[i:i + k]) for i in range(len(ws) - k + 1)] if k else []


def once_each(text, page):
    """Every paragraph, code block and table of page.md in `text` exactly once: an independent
    check, words and 5-word runs only. Returns the blocks that are missing or doubled."""
    tw = words(text)
    have = {}
    for g in grams(tw):
        have[g] = have.get(g, 0) + 1
    wrong = []
    for b in blockrule.blocks(page):
        ws = words(b)
        if blockrule.kind(b, ws) not in ("prose", "code", "table", "figure"):
            continue
        gs = grams(ws)
        found = sum(1 for g in gs if have.get(g)) / max(1, len(gs))
        twice = sum(1 for g in gs if have.get(g, 0) > 1 and gs.count(g) == 1) / max(1, len(gs))
        if found < 0.5 or twice > 0.5:
            wrong.append("%s %.0f%%/%.0f%%: %s" % ("doubled" if found >= 0.5 else "missing", found * 100, twice * 100,
                                                   re.sub(r"\s+", " ", b)[:50]))
    return wrong


# ------------------------------------------------ the rule on its own
out, info = blockrule.restore(CONTENT, PAGE)
check("every paragraph, code block and table of page.md is in the text once", not once_each(out, PAGE),
      "; ".join(once_each(out, PAGE))[:150])
pos = [out.find(x) for x in ("INTRO-PARA", "## 3.1.", "DROPPED-PARA", "DROPPED_CODE", "DROPPED-TABLE",
                             "## 3.2.", "KEPT-PARA-TWO")]
check("the dropped section goes back after its neighbour, with its heading, in page order",
      all(p >= 0 for p in pos) and pos == sorted(pos), str(pos))
check("menus, the cookie banner, fragments and the footer stay out",
      not any(x in out for x in ("[Home]", "Home", "cookies", "Skip to content", "Share", "©")), "")
check("what the extractor kept is unchanged", out.startswith("# The Python Tutorial\n\n" + INTRO.replace(
      "powerful", "*powerful*")) and out.rstrip().endswith(KEPT2), out[:40])
check("the manifest numbers: blocks put back and what stayed out",
      info.get("restored") == 4 and info.get("outside", 0) >= len(MENU) and info.get("restored_bytes", 0) > len(DROPPED),
      str(info))
again, info2 = blockrule.restore(out, PAGE)
check("a second pass adds nothing", again == out and not info2.get("restored"), str(info2))
same, info3 = blockrule.restore(PAGE, PAGE)
check("a text that already holds everything is left alone", same == PAGE and not info3.get("restored"), "")

lead = "LEAD-PARA " + " ".join("word%d" % i for i in range(40))
out, info = blockrule.restore(CONTENT, "\n\n".join([lead, PAGE]))
check("a dropped block with no kept block before it goes first", out.startswith("LEAD-PARA"), out[:30])
out, info = blockrule.restore(CONTENT, "\n\n".join([PAGE, DROPPED.replace("DROPPED-PARA", "TWICE-PARA"),
                                                   DROPPED.replace("DROPPED-PARA", "TWICE-PARA")]))
check("a paragraph the page repeats goes back once", out.count("TWICE-PARA") == 1, str(out.count("TWICE-PARA")))
links = " ".join("[link number %d](/l%d)" % (i, i) for i in range(12)) + " and a few words of glue here"
privacy = "PRIVACY-ARTICLE " + ("The privacy policy of a company says what it collects, why, and for how long. " * 8)
out, info = blockrule.restore(CONTENT, "\n\n".join([PAGE, links, privacy]))
check("a paragraph made of links stays out", "link number" not in out, "")
check("a long paragraph about privacy is prose, not a banner", "PRIVACY-ARTICLE" in out, "")
jp_kept = "日本語の段落はここにあります。" * 6
jp_drop = "JP-DROP 吾輩は猫である。名前はまだ無い。どこで生れたかとんと見当がつかぬ。何でも薄暗いじめじめした所で泣いていた。"
out, info = blockrule.restore("# 題\n\n" + jp_kept, "# 題\n\n" + jp_kept + "\n\n" + jp_drop)
check("Japanese counts by character: a dropped paragraph goes back", "JP-DROP" in out, str(info))
inner = "\n".join(("Home", "Products", "Pricing", "Docs", "Blog", "Careers", "Contact", "Sign in") * 4)
out, info = blockrule.restore(CONTENT, inner + "\n\n" + PAGE)
check("a browser's menu (short lines, no markup) stays out", "Careers" not in out, "")
fig = "![Speed of each reader](img/speed.png)\nFigure 2. FIGURE-CAPTION median seconds per page for each reader"
out, info = blockrule.restore(CONTENT, PAGE + "\n\n" + fig)
check("a captioned figure goes back; a bare picture is not a block of text", "FIGURE-CAPTION" in out, "")

# ------------------------------------------------ a block goes back where page.md has it
# NEJM's article: the extractor made one block of each caption and the notes under it, and three captions share whole
# sentences. The third shared most with the first one's block of page.md and took its place: the second table's rows
# stood under the third table's caption
NOTE = ("Surveillance time is the total time in 1000 person-years for the given end point across all participants within each "
        "group at risk for the end point.")
CASES = ("The time period for case accrual is from seven days after the second dose to the end of the surveillance period "
         "that the protocol sets for it.")
CAPS = ["Efficacy after the first dose, by day. Each symbol is one case. %s %s The rest of the notes under the figure." % (NOTE, CASES),
        "Efficacy at least seven days after the second dose. The total population was large.",
        "Efficacy by subgroup in those without evidence of infection."]
TABLES = ["\n".join(["| Group | Cases | Time |", "|---|---|---|"] + ["| ROWS-%s-%d | %d | %d.%d |" % (t, n, n, n, n + 2) for n in range(4)])
          for t in ("TWO", "THREE")]
FIGS = ["![](/img/f1.jpg)", "![](/img/t2.jpg)", "![](/img/t3.jpg)"]
LEAD = "LEAD-PARA " + INTRO
END = "END-PARA A regimen of two doses given three weeks apart was found to be safe and gave the same protection in every group."


def order(text, names):
    at = [text.find(x) for x in names]
    return all(a >= 0 for a in at) and at == sorted(at), str(at)


tab_page = "\n\n".join([LEAD, FIGS[0], CAPS[0], "Table 2", FIGS[1], TABLES[0], CAPS[1], "*", "The " + NOTE + " " + CASES,
                        "Table 3", FIGS[2], TABLES[1], CAPS[2], "*", NOTE + " " + CASES, END])
tab_text = "\n\n".join([LEAD, FIGS[0], CAPS[0], FIGS[1], " ".join([CAPS[1], "The", NOTE, CASES]), FIGS[2],
                        " ".join([CAPS[2], NOTE, CASES]), END])
out, info = blockrule.restore(tab_text, tab_page, base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "f1.jpg", CAPS[0], "t2.jpg", "ROWS-TWO-0", CAPS[1], "t3.jpg", "ROWS-THREE-0", CAPS[2], "END-PARA"])
check("tables whose notes share sentences go back each between its own picture and caption", ok and info["restored"] == 2, at)
bare = [re.sub(r"!\[\]\([^)]*\)\n\n", "", x) for x in (tab_text, tab_page)]
out, info = blockrule.restore(*bare)
ok, at = order(out, [CAPS[0], "ROWS-TWO-0", CAPS[1], "ROWS-THREE-0", CAPS[2], "END-PARA"])
check("... without pictures too: a block takes over no earlier block of page.md that another one holds with more", ok, at)
halves = ["The half number %d of one long block says %s." % (n, " ".join("word%d%d" % (n, k) for k in range(30 - 9 * n))) for n in (0, 1)]
out, info = blockrule.restore("\n\n".join([LEAD] + halves + [END]), "\n\n".join([LEAD, " ".join(halves), DROPPED, END]))
ok, at = order(out, ["LEAD-PARA", "The half number 0", "The half number 1", "DROPPED-PARA", "END-PARA"])
check("... a block of page.md that the text has in two pieces is still held by the last of them, the smaller", ok, at)
out, info = blockrule.restore("\n\n".join([LEAD, FIGS[0], END]), "\n\n".join([LEAD, FIGS[0], DROPPED, END]), base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "f1.jpg", "DROPPED-PARA", "END-PARA"])
check("a block that follows a kept picture goes back after the picture", ok, at)
out, info = blockrule.restore("\n\n".join([LEAD, FIGS[0], KEPT2, FIGS[0], END]), "\n\n".join(
    [LEAD, FIGS[0], DROPPED, KEPT2, FIGS[0], END]), base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "DROPPED-PARA", "KEPT-PARA-TWO", "END-PARA"])
check("... a picture that stands more than once says nothing of a place", ok, at)
out, info = blockrule.restore("\n\n".join([FIGS[0], LEAD, KEPT2, END]), "\n\n".join([LEAD, KEPT2, FIGS[0], DROPPED, END]), base="https://x.org/a")
ok, at = order(out, ["f1.jpg", "LEAD-PARA", "KEPT-PARA-TWO", "DROPPED-PARA", "END-PARA"])
check("... nor does one that the extractor moved: the lead picture on top of the text", ok, at)
out, info = blockrule.restore("\n\n".join([LEAD, FIGS[0] + "\n" + KEPT2, END]), "\n\n".join([LEAD, FIGS[0], DROPPED, KEPT2, END]), base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "DROPPED-PARA", "f1.jpg", "KEPT-PARA-TWO", "END-PARA"])
check("... nor one in the same block of the text as what follows it: a paragraph is not put after the one it stood before", ok, at)
said = "The minister signs the agreement in Jakarta"
out, info = blockrule.restore("\n\n".join([LEAD, "![%s](/img/m.jpg)" % said, said, END]), "\n\n".join(
    [LEAD, "![%s](/img/m.jpg)" % said, DROPPED, END]), base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "m.jpg", "\n\n" + said, "DROPPED-PARA", "END-PARA"])
check("... and after its caption, where the extractor wrote the picture's alt as one", ok, at)
asked, real = [], blockrule.words
blockrule.words = lambda s: (asked.append(len(s or "")), real(s))[1]
try:
    many, long = ["![](/img/n%d.jpg)" % n for n in range(300)], "the same words again " * 2000
    blockrule.restore("\n\n".join([LEAD, " ".join(many), long, END]), "\n\n".join([LEAD] + many + [DROPPED, END]), base="https://x.org/a")
finally:
    blockrule.words = real
check("... whose words are taken once, not once a picture", sum(asked) < 10 * len(long), "%d characters for %d" % (sum(asked), len(long)))
book = "Nishibori E., The first winter in the south, a book of the expedition and its people, page %d"
out, info = blockrule.restore("\n\n".join([LEAD, book % 6 + " and the next one", book % 7, END]), "\n\n".join(
    [LEAD, "1. " + book % 6 + " and the next one\n2. " + book % 7, DROPPED, END]))
ok, at = order(out, ["LEAD-PARA", "page 6", "page 7", "DROPPED-PARA", "END-PARA"])
check("two notes of one book, one block of page.md: what follows it goes back after both", ok, at)
out, info = blockrule.restore("\n\n".join([LEAD, FIGS[1], FIGS[0], END]), "\n\n".join(
    [LEAD, FIGS[0], DROPPED, FIGS[1], DROPPED.replace("DROPPED-PARA", "SECOND-PARA").replace("simple", "hard"), END]), base="https://x.org/a")
ok, at = order(out, ["LEAD-PARA", "DROPPED-PARA", "SECOND-PARA", "END-PARA"])
check("... nor do two that the text has in the other order turn round what followed them", ok, at)

# ------------------------------------------------ a table a converter kept as HTML
# defuddle writes a table one of whose cells spans rows or columns as its HTML, and the block rule did not know it for
# the rows page.md has: japanrailpass.net's price tables came twice, as page.md's rows and as HTML
try:
    import mdtable                                           # noqa: E402
except ImportError:                                          # the code before it: the checks below fail
    mdtable = None
JR_ROWS = (("7-day", "70,000 YEN", "35,000 YEN", "50,000 YEN", "25,000 YEN"),
           ("14-day", "110,000 YEN", "55,000 YEN", "80,000 YEN", "40,000 YEN"))
JR_HTML = ('<table><tbody><tr><th>Type</th><th colspan="2">Green</th><th colspan="2">Ordinary</th></tr>'
           '<tr><td>Duration</td><td>Adult</td><td>Child</td><td>Adult</td><td>Child</td></tr>'
           + "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in row) for row in JR_ROWS) + "</tbody></table>")
JR_MD = ("| Type | Green |  | Ordinary |  |\n| --- | --- | --- | --- | --- |\n| Duration | Adult | Child | Adult | Child |\n"
         + "\n".join("| %s |" % " | ".join(row) for row in JR_ROWS))
JR_PAGE = ("Type | Green | Ordinary  \n---|---|---  \nDuration | Adult | Child | Adult | Child  \n"
           + "\n".join("%s  " % " | ".join(row) for row in JR_ROWS))
JR_NOTE = ("PRICES-NOTE Children are defined as those aged 6 to 11 at the time of use; for online purchases a child "
           "of 11 on the payment date is a child even if 12 at the time of use.")
JR_TEXT = "\n\n".join(["## JAPAN RAIL PASS prices", "Prices of Exchange Orders", JR_HTML, JR_NOTE])
if mdtable is None:
    check("a table defuddle kept as HTML is a Markdown table", False, "no mdtable module")
else:
    got = mdtable.markdown(JR_HTML)
    check("a table defuddle kept as HTML is a Markdown table in defuddle's form: a spanning cell's text in the "
          "first column of its span, the columns it spans over empty", got == JR_MD, repr(got)[:300])
    span = mdtable.markdown("<table><tr><th rowspan='2'>Class</th><th>Price</th></tr><tr><td>Adult</td></tr>"
                            "<tr><td>Green | <a href='/g'>car</a></td><td><b>70,000</b></td></tr></table>",
                            "https://example.org/a/")
    check("... a row span keeps the rows below it in their columns; a cell's links, marks and | are Markdown's",
          span == "| Class | Price |\n| --- | --- |\n|  | Adult |\n| Green \\| [car](https://example.org/g) | **70,000** |",
          repr(span))
    fenced = "```html\n%s\n```" % JR_HTML
    check("... a table inside a code block is code: left as it is", mdtable.tables(fenced) == fenced, "")
    out, info = blockrule.restore(mdtable.tables(JR_TEXT), "\n\n".join(["## JAPAN RAIL PASS prices",
                                                                        "Prices of Exchange Orders", JR_PAGE, JR_NOTE]))
    check("the block rule takes it for page.md's table: each price once, no HTML (it put page.md's rows back "
          "beside the HTML)", out.count("70,000 YEN") == 1 and out.count("110,000 YEN") == 1 and "<table" not in out
          and not info.get("restored"), "%d, %d | %s" % (out.count("70,000 YEN"), out.count("110,000 YEN"), info))

# ------------------------------------------------ trafilatura's cells whose words hold a link
# Baidu Baike writes each cell as `<td><div><span>..</span><span><a>..</a></span>..</div></td>`: trafilatura took a
# short <div> with three children and a link among them for a menu, and the cell came empty - a law's name in its
# `<th rowspan>`, the 募役法's content; the block rule then put page.md's table back beside it
import engines                                               # noqa: E402
try:
    import trafilatura                                       # noqa: E402,F401
except ImportError:
    trafilatura = None


def _baike_cell(*parts):
    return "<div class='para MARK_MODULE' data-tag='paragraph'>%s</div>" % "".join(
        "<span class='text'><a href='/item/%d'>%s</a></span>" % (i, p[1:]) if p.startswith("@")
        else "<span class='text'>%s</span>" % p for i, p in enumerate(parts))


BAIKE_LAWS = (("@青苗法",), ("@募役法", "（", "@免役法", "）"), ("方田均税法",))
BAIKE_TABLE = ("<table><tbody>" + "".join(
    "<tr><th rowspan='2'>%s</th><td>%s</td><td>%s</td></tr><tr><td>%s</td><td>%s</td></tr>" % (
        _baike_cell(*law), _baike_cell("内容"),
        _baike_cell("由官府雇人承担，按贫富等级交纳一定数量的钱，称为", "@免役钱", "。官僚地主也不例外。第%d条" % k),
        _baike_cell("作用"), _baike_cell("增加了政府财政收入，第%d条。" % k)) for k, law in enumerate(BAIKE_LAWS))
    + "</tbody></table>")
BAIKE = ("<html><head><meta charset='utf-8'><title>王安石变法</title></head><body><article><h1>王安石变法</h1>"
         + "".join("<div class='para'><span>王安石变法内容相当广泛，涉及经济、军事和科举三大领域，先后颁布过十三部变法法令。第%d段。"
                   "</span></div>" % i for i in range(10))
         + "<h3>富国之法</h3>" + BAIKE_TABLE + "<div class='para'><span>变法的目的在于富国强兵。</span></div></article>"
         "</body></html>")
if trafilatura is None:
    check.skip("trafilatura keeps a table cell's words that hold a link", "trafilatura is not installed")
else:
    tr_text = engines.trafilatura_text(BAIKE, "https://baike.baidu.com/item/x")
    # a row is told by its cells' bars, not by a bar that leads it: trafilatura 2.0.0, the newest a Python 3.9 gets,
    # writes a row whose first cell is a <div> without its leading bar - the third law's, which holds no link and so
    # keeps its div (CI's ubuntu-22.04 job of Python 3.9 failed on it; 2.3 writes the bar)
    tr_rows = [ln for ln in tr_text.split("\n") if " | 内容 | " in " " + ln]
    check("trafilatura's table keeps a cell whose words hold a link: each law named in its row-spanning <th>, each "
          "内容 whole", len(tr_rows) == 3 and all("免役钱。官僚地主也不例外" in r for r in tr_rows)
          and all(any((" " + r).lstrip("| ").startswith(law + " | 内容 | ") for r in tr_rows)
                  for law in ("青苗法", "募役法（免役法）", "方田均税法")), repr(tr_rows)[:300])
    unwrap = getattr(engines, "cell_divs_unwrapped", None)
    nested = unwrap and unwrap("<table><tr><td><div><p>A</p></div><div>B <a href='/x'>C</a></div></td>"
                                         "</tr></table><div><span>D</span></div>")
    check("... a cell's div that holds a block stays, as does a div outside a cell",
          nested == "<table><tr><td><div><p>A</p></div>B <a href='/x'>C</a> </td></tr></table><div><span>D</span></div>",
          repr(nested))

# ------------------------------------------------ what loses its id before defuddle
import readpage                                              # noqa: E402
CASES_IDS = [
    ('<a href="#next-input-character" id="data-state:next-input-character">t</a>', '<a href="#next-input-character">t</a>'),
    ('<span data-id="x" id="next-y">t</span>', '<span data-id="x">t</span>'),
    ('<a class="footnote-reference brackets" href="#id6" id="id1">1</a>', None),     # docutils: PEP 8
    ('<a id="id1" class="footnote-reference" href="#id6">1</a>', None),               # the class after the id
    ('<sup id="fnref:1"><a href="#fn:1">1</a></sup>', None),
    ('<a role="doc-noteref" id="x1" href="#n1">1</a>', None),
    ('<div id="next-steps"><p>t</p></div>', None),                                    # a block: the block rule's
]
bad = [(src, readpage.inline_ids_off(src)) for src, want in CASES_IDS if readpage.inline_ids_off(src) != (want or src)]
check("an inline element's id goes, a footnote's and a block's stay", not bad, str(bad[:2]))

# ------------------------------------------------ page.md's links are whole addresses
import engines                                               # noqa: E402
BASED = '<head><base href="https://cdn.example.org/docs/"></head><p><a href="guide.html">G</a> <img src="i.png" alt="I"></p>'
if importlib.util.find_spec("html2text"):
    md = engines.html2text_full(BASED, base=engines.page_base(BASED, "https://example.org/a/b"))
    check("html2text resolves links and pictures against <base href>",
          "(https://cdn.example.org/docs/guide.html)" in md and "(https://cdn.example.org/docs/i.png)" in md, md)
else:
    check.skip("html2text resolves links and pictures against <base href>", "no html2text here")
check("without <base href> the base is the page's address",
      engines.page_base("<p>x</p>", "https://example.org/a/b") == "https://example.org/a/b", "")
# html2text's default wrote what a page gives as an entity in ASCII: Emol's `anunci&oacute;` was "anuncio" in page.md, and
# the block rule put each accentless paragraph back beside the extractor's. The page's own letters,
# dashes, quotes and signs now; a non-breaking space stays the space html2text wrote (by its name or its number), a bidi
# mark the nothing, and a U+00A0 the page writes in a <pre> the U+00A0 it was
ENTITIES = ("<p>anunci&oacute; &uuml;ber caf&#233; &mdash; &rsquo;q&rsquo; &ldquo;w&rdquo; &copy; 2026 &rarr; x&middot;y "
            "a&nbsp;b z&lrm;w c&#160;d e&#8206;f</p><pre>p\xa0q</pre>")
ENTITY_KEPT = ("anunció", "über", "café", "—", "’q’", "“w”", "© 2026", "→", "x·y", "a b", "zw", "c d", "ef", "p\xa0q")
ACCENTS = [("ACC-1 La Reserva Federal anunci&oacute; que decidi&oacute; mantener las tasas de inter&eacute;s en el rango "
            "actual, en l&iacute;nea con las expectativas del mercado y con la informaci&oacute;n econ&oacute;mica "
            "m&aacute;s reciente."),
           ("ACC-2 Seg&uacute;n el comunicado, la inflaci&oacute;n sigue por encima del objetivo, y el comit&eacute; "
            "se&ntilde;al&oacute; que la acumulaci&oacute;n de nuevos datos ayudar&aacute; a decidir el pr&oacute;ximo "
            "paso de la pol&iacute;tica monetaria."),
           ("ACC-3 Diez de los doce miembros votaron a favor; dos se inclinaron por un alza de veinticinco puntos base, "
            "seg&uacute;n el &uacute;ltimo informe del banco central &mdash; una se&ntilde;al de divisi&oacute;n en el "
            "comit&eacute;."),
           ("ACC-4 Los analistas consultados por este diario creen que la pr&oacute;xima reuni&oacute;n traer&aacute; un "
            "recorte, aunque el presidente evit&oacute; dar una fecha y repiti&oacute; que la decisi&oacute;n "
            "depender&aacute; de los datos."),
           ("ACC-5 El d&oacute;lar cay&oacute; frente al euro tras el anuncio, y los bonos del Tesoro subieron por "
            "tercera sesi&oacute;n consecutiva, seg&uacute;n los operadores de la bolsa de Nueva York.")]
ACCENTS_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>La Reserva Federal mantiene las tasas - El "
                "Diario</title></head><body><header><nav><a href='/'>Inicio</a> <a href='/eco'>Econom&iacute;a</a> "
                "<a href='/mundo'>Mundo</a></nav></header><main><article><h1>La Reserva Federal mantiene las tasas de "
                "inter&eacute;s</h1>" + "".join("<p>%s</p>" % p for p in ACCENTS) + "</article></main><footer>&copy; "
                "2026 El Diario</footer></body></html>")
if importlib.util.find_spec("html2text"):
    md = engines.html2text_full(ENTITIES)
    check("page.md keeps a page's letters, dashes, quotes and signs written as entities (anunci&oacute; is anunció, "
          "not anuncio); a non-breaking space stays a space and a bidi mark nothing, as before",
          all(s in md for s in ENTITY_KEPT), ascii(md))
    import siteapi                                           # noqa: E402
    frag = siteapi.md(ENTITIES)
    check("... and so does a site API's post, which html2text writes too", all(s in frag for s in ENTITY_KEPT),
          ascii(frag))
    if importlib.util.find_spec("readability"):
        rt = engines.readability_text(ACCENTS_PAGE, "https://example.org/eco/fed")
        check("... and readability's text, which html2text writes", "anunció" in rt and "inflación" in rt
              and "anuncio que" not in rt, ascii(rt[:160]))
    else:
        check.skip("... and readability's text, which html2text writes", "no readability here")
    # html2text writes a space before a character written as an entity when it follows text inside emphasis: a page
    # that writes its accents so had `**Felipe Oyarz ún**` in page.md (emol.com), an English one
    # `**don ’t**`, a page of numbered letters `**П ривет**` (older than unicode_snob, which made the
    # letter right). A letter, a quote, a dash or a soft hyphen written as an entity is the character itself before
    # html2text reads the page; `&lt;`, `&amp;`, a non-breaking space and an ASCII character by its number stay its
    EMPH = ("<p><b>Felipe Oyarz&uacute;n</b>, <em>ni&ntilde;o</em>, <strong>caf&#233;</strong>, <i>&Eacute;tat</i>, "
            "<strong>don&rsquo;t</strong>, <b>It&#8217;s</b>, <b>&#1055;&#1088;&#1080;&#1074;&#1077;&#1090;</b>, "
            "<b>x&mdash;y</b>, <b>&laquo;mot&raquo;</b>, <b>Donau&shy;dampf</b>, <b>a&#x00e9;b</b></p>")
    em = engines.html2text_md(EMPH)
    same = [engines.html2text_md(x).strip() for x in (
        "<p><b>a &lt; b &amp; c</b> <b>x&nbsp;y</b> <b>5&#42;3</b></p>",
        "<p><a href='/x?a=1&amp;b=2' title='caf&eacute;'>caf&eacute;</a> z&lrm;w e&#8206;f</p>",
        "<pre>caf&eacute; &lt;b&gt; x&#160;y</pre>")]
    check("a letter, a quote, a dash or a soft hyphen written as an entity inside emphasis stands in its word, no "
          "space before it; `&lt;`, `&amp;`, a non-breaking space, a bidi mark and `&#42;` are written as before",
          all(s in em for s in ("**Felipe Oyarzún**", "_niño_", "**café**", "_État_", "**don’t**", "**It’s**",
                                "**Привет**", "**x—y**", "**«mot»**", "**Donau\xaddampf**", "**aéb**"))
          and same == ["**a < b & c** **x  y** **5 *3**", '[café](/x?a=1&b=2 "café") zw ef', "café <b> x\xa0y"],
          "%s | %s" % (ascii(em), ascii(same)))
else:
    check.skip("page.md keeps a page's letters, dashes, quotes and signs written as entities", "no html2text here")
# Wanderlog's question: `<h1><div>...</div></h1>` came as a lone `#` and the question as a paragraph;
# html2text writes the same lone `#` for an empty heading, whose next line is no heading's (welt.de's paragraph)
QUESTION = ("<!doctype html><html><head><meta charset='utf-8'><title>Q</title></head><body><main><h1 class='q'>"
            "<div class='mt-1'>QUESTION-TITLE What is the best way from the airport to the city?</div></h1><p>"
            + "An answer of the community, with the trains, the buses and their prices. " * 4 + "</p></main></body></html>")
PARA = ("PARA-FIRST The council voted on Tuesday to close the bridge for repairs from March, and buses will run on the "
        "old road while the work goes on.")
EMPTY_HEADS = ("<h2></h2>", "<h2><span class='icon'></span></h2>",
               "<h1><svg viewBox='0 0 10 10'><path d='M0 0h10v10z'/></svg></h1>", "<h3><a id='top'></a></h3>")
if importlib.util.find_spec("html2text"):
    md = engines.html2text_full(QUESTION)
    check("page.md: a heading whose words stand in a block element inside it is one heading line",
          re.search(r"(?m)^# QUESTION-TITLE What is the best way", md) is not None and not re.search(r"(?m)^#\s*$", md),
          repr(md[:120]))
    promoted = []
    for head in EMPTY_HEADS:
        md = engines.html2text_full("<!doctype html><html><head><title>T</title></head><body><main>%s<p>%s</p><p>%s"
                                    "</p></main></body></html>" % (head, PARA, "The rest of the article goes on with its own words. " * 4))
        if any(ln.startswith("#") and "PARA-FIRST" in ln for ln in md.split("\n")):
            promoted.append(head)
    check("... an empty heading (an icon, a logo, an anchor) before a paragraph leaves the paragraph a paragraph",
          not promoted, str(promoted))
else:
    check.skip("page.md: a heading whose words stand in a block element inside it is one heading line",
               "no html2text")
unwrap = getattr(engines, "headings_unwrapped", lambda s: None)
odd = "<h2>open<p>x</p><h3>A<div>B</div></h3><p>text</p>"
check("... the unwrapping is linear and keeps a heading left open as it is",
      unwrap("<h2><div>A</div><br>B</h2>") == "<h2>A  B</h2>" and unwrap(odd) == "<h2>open<p>x</p><h3>A B</h3><p>text</p>"
      and unwrap("<h1>" * 3000 + "x") == "<h1>" * 3000 + "x", "%r" % (unwrap(odd),))

# ------------------------------------------------ the rewrites before the extractors, in one pass
# A lazy group of their patterns ran to the page's end from every opening never closed, the square of such openings:
# 16 000 unclosed <noscript> held a read 8 s before defuddle (image_spans_kept), `<a ` with no `>` 4.5 s
# (variants_shown), <!-- 4.7 s before trafilatura (cell_divs_unwrapped), and
# so did the visible text's comments and tags (every read weighs it), the crude text's, the chrome rule's pictures, an
# SVG's labels in a text, a Lake document's cards and its host. One pass each; each finds what its pattern found
import random                                                # noqa: E402
import lake                                                  # noqa: E402
import readpage as readpage_m                                # noqa: E402
import sitechrome as sitechrome_m                            # noqa: E402
import tabs as tabs_m                                        # noqa: E402
OLD_SPAN = re.compile(r"(?is)<!--.*?-->|<(script|style|template|textarea|noscript)\b[^>]*>.*?</\1\s*>"
                      r"|<(/?)(span|img)\b[^>]*>|<[^>]*>")
OLD_CELL = re.compile(r"(?is)<!--.*?-->|<(/?)(td|th|div|p|ul|ol|li|dl|table|tr|h[1-6]|pre|blockquote|section|article"
                      r"|header|footer|nav|aside|figure|form|fieldset|details|hr|main|address|a)\b[^>]*>")
OLD_CLASS = re.compile(r"""(?is)(<[a-z][^\s/>]*\s(?:[^>]*?\s)?class\s*=\s*)("[^"]*"|'[^']*')""")
OLD_IMG = re.compile(r"""(?is)<img\b[^>]*?\ssrc\s*=\s*["']([^"']+)""")
OLD_SVG, OLD_LABEL = re.compile(r"(?is)<svg\b.*?</svg>"), re.compile(r"(?is)<text\b[^>]*>(.*?)</text>")
OLD_CARD = re.compile(r"(?is)<card\b([^>]*?)(?:/>|>(.*?)</card\s*>)")
PIECES = ["<", ">", "/>", "<!--", "-->", "<span", "<SPAN ", "</span>", "<img src='a.png'>", "<img ", " src=", "<script>",
          "</script >", "<noscript>", "</noscript>", "<textarea>", "<td>", "<td ", "</td>", "<div>", "</div>", "<th>",
          "<a href='/x'>", "</a>", "<p>", "<li ", "<li>", " class=", "'md:hidden x'", "\"max-lg:hidden\"", "'", "\"",
          "<svg ", "</svg>", "<text>", "</text>", "<card ", "</card>", "<div id='lark-x'>", "</div >", "x", " ", "\n", "y z"]
rnd = random.Random(450)
fuzz = ["".join(rnd.choice(PIECES) for _ in range(rnd.randint(1, 40))) for _ in range(600)]
SCAN_SAMPLES = [
    "<p><span><img src='a.png'> Kimi</span></p>", "<!-- c -->d<!-- e", "<!--->x-->y", "<!-->z", "<>x<a", "<a<b>c",
    "a < b > c", "<", ">", "<<>>", "<noscript>n<span>s</span></noscript><span><img src=x>w</span>",
    "<NOSCRIPT>k</noscript >m", "<script>a</script >b<script>c", "<textarea><img src=y></textarea>t",
    "<template>u<template>v</template>w", "<span/><SPAN>x<IMG SRC=z></Span>", "<spanx>q</spanx><span-a>r</span-a>",
    "<img alt='<div>'>o", "<td><div><a href='/x'>x</a></div></td>", "<TD><DIV><A HREF=y>y</A></DIV></TD><th><div>z</div></th>",
    "<table><tr><td><div><span>a</span><span><a href='/b'>b</a></span></div></td></tr></table><!--",
    "<div class='md:hidden x'>a</div><a class=\"max-lg:hidden\">b</a><b class='y'>c", "<a title='x>y' class='md:hidden'>t</a>",
    "<a  class = 'md:hidden'>u</a><a\tclass='a b'>v</a>", "<div class='a\" class=\"md:hidden'>w</div>",
    "<a class=\"x <b class='md:hidden'>c</b>", "<img src=''><img  src=\"a.png\" alt=x><img alt=y src='b.png'><IMG\nSRC=\"c.png\">",
    "<img src='d.png", "<img class=x>t<img src='e.png'>", "<li class=a>one<li>two</li><LI>three",
    "<svg><text>A</text><text x='1'>B<tspan>C</tspan></text></svg> <svg>x", "<SVG><TEXT>D</TEXT></svg>",
    "<card name='hr'/><card name='codeblock'>inner</card><card>open", "<card/>a<card x/>b<card y>c</card >d",
    "<div id='lark-content'></div>", "<section class='x lake-viewer'>  </section>", "<div class='lark'>full</div>",
    "<div x <section class='lark'></section>", "<article id=\"lake-a b\" >\n</article>"] + fuzz


def old_spans(h):
    return [(m.start(), m.end(), (m.group(3) or "").lower(), bool(m.group(2))) for m in OLD_SPAN.finditer(h)]


def new_spans(h):
    return [(s, e, n if n in ("span", "img") else "", c if n in ("span", "img") else False)
            for s, e, n, c in tabs_m.tag_scan(h, readpage_m._SPAN_RAW, readpage_m._SPAN_NAMES)]


def old_cells(h):
    return [(m.start(), m.end(), (m.group(2) or "").lower(), bool(m.group(1))) for m in OLD_CELL.finditer(h)]


def new_cells(h):
    return [(s, e, "" if n == "!" else n, c) for s, e, n, c in tabs_m.tag_scan(h, (), engines._CELL_NAMES, generic=False)]


def old_svg(h):
    return OLD_SVG.sub(lambda m: "[%s]" % "|".join(OLD_LABEL.findall(m.group(0))), h)


def new_svg(h):
    return readpage_m._svgs_out(h, lambda s: "[%s]" % "|".join(readpage_m._svg_labels(s)))


def old_host(h):
    m = lake._HOST.search(h)
    return m.span() if m else None


def new_host(h):
    m = lake._host(h)
    return m.span() if m else None


SCANS = [("image_spans_kept's", old_spans, new_spans), ("cell_divs_unwrapped's", old_cells, new_cells),
         ("variants_shown's", lambda h: [m.span(2) for m in OLD_CLASS.finditer(h)], lambda h: list(tabs_m.class_values(h))),
         ("the comments'", lambda h: re.sub(r"(?s)<!--.*?-->", " ", h), lambda h: tabs_m.comments_out(h)),
         ("the tags'", lambda h: re.sub(r"<[^>]+>", " ", h), lambda h: tabs_m.tags_out(h)),
         ("the crude text's <li>", lambda h: re.sub(r"(?i)<li[^>]*>", "\n- ", h),
          lambda h: tabs_m.tags_out(h, "\n- ", engines._LI_HEAD, 0)),
         ("the chrome rule's pictures", lambda h: [(m.start(), m.group(1)) for m in OLD_IMG.finditer(h)],
          lambda h: list(sitechrome_m.img_srcs(h))),
         ("an SVG's", old_svg, new_svg),
         ("a Lake document's cards", lambda h: OLD_CARD.sub(lambda m: lake._card(m.group(1), m.group(2)), h),
          lambda h: lake._cards_out(h)),
         ("a Lake page's host", old_host, new_host)]
differ = []
for label, old, new in SCANS:
    def same(x, old=old, new=new):
        try:
            return old(x) == new(x)
        except Exception:                                # noqa: BLE001  - a scan the code before it has not
            return False
    bad = [x for x in SCAN_SAMPLES + ["".join(SCAN_SAMPLES)] if not same(x)]
    if bad:
        differ.append("%s on %r" % (label, bad[0][:60]))
check("the one-pass scans find what their patterns found, on 40 samples and 600 made of their pieces",
      not differ, "; ".join(differ)[:300])
SPAN_PAGE, CELL_PAGE = "<p><span><img src='a.png'> Kimi</span></p>", "<table><tr><td><div><a href='/x'>x</a></div></td></tr></table>"
LINEAR_M2 = [("image_spans_kept, <!--", readpage_m.image_spans_kept, lambda n: SPAN_PAGE + "<!--x " * n),
             ("image_spans_kept, <noscript>", readpage_m.image_spans_kept, lambda n: SPAN_PAGE + "<noscript>x " * n),
             ("image_spans_kept, `<a ` with no `>`", readpage_m.image_spans_kept, lambda n: SPAN_PAGE + "<a " * n),
             ("variants_shown, `<a ` with no `>`", tabs_m.variants_shown, lambda n: "<div class='md:hidden'>x</div>"
              + "<a " * n),
             ("variants_shown, a class never closed", tabs_m.variants_shown, lambda n: "<p class='md:hidden'>x</p>"
              + "<a " * n + "<b class='y"),
             ("cell_divs_unwrapped, <!--", engines.cell_divs_unwrapped, lambda n: CELL_PAGE + "<!--x " * n),
             ("cell_divs_unwrapped, `<td ` with no `>`", engines.cell_divs_unwrapped, lambda n: CELL_PAGE + "<td " * n),
             # every open span was marked at each run of words and each picture, a stack as deep as the page's unclosed
             # spans; a short form's text was read again for each class value before its `>`
             ("image_spans_kept, <span> never closed, words in each", readpage_m.image_spans_kept,
              lambda n: "<img src='a.png'>" + "<span>x " * n),
             ("image_spans_kept, <span><img> never closed", readpage_m.image_spans_kept,
              lambda n: "<span><img src='a.png'>" * n),
             ("variants_shown, tags with no `>` before one text", tabs_m.variants_shown,
              lambda n: "<a class='md:hidden' " * n + ">" + "w " * n + "</a>")]
LINEAR_MORE = [("the visible text, <!--", engines.visible_text, lambda n: "<p>x</p>" + "<!--x " * n),
               ("the visible text, `<a ` with no `>`", engines.visible_text, lambda n: "<p>x</p>" + "<a " * n),
               ("the crude text, `<li ` with no `>`", engines.crude_text, lambda n: "<p>x</p>" + "<li " * n),
               ("the chrome rule's pictures, `<img ` with no `>`", getattr(sitechrome_m, "img_srcs", None) and (
                lambda h: list(sitechrome_m.img_srcs(h))) or (lambda h: [m.group(1) for m in OLD_IMG.finditer(h)]),
                lambda n: "<img src='a.png'>" + "<img " * n),
               ("an SVG, never closed", readpage_m.inline_svg_text, lambda n: "<svg><text>A</text></svg>" + "<svg x " * n),
               ("an SVG's labels, never closed", readpage_m.inline_svg_text, lambda n: "<svg>" + "<text>x " * n + "</svg>"),
               ("a Lake document's cards, never closed", lake.to_html, lambda n: "<card name='hr'/>" + "<card x>y " * n),
               ("a Lake page's host, `<div ` with no `>`", getattr(lake, "_host", None) or lake._HOST.search,
                lambda n: "<p>x</p>" + "<div " * n),
               # the rest of the line was copied at every cut: 25 s of a text of 32 MB in lines of a megabyte
               ("a long line cut into lines that fit", lambda t: list(readpage_m.answer._line_pieces(t, False)),
                lambda n: "word " * (40 * n))]
for name, cases in (("image_spans_kept, variants_shown and cell_divs_unwrapped", LINEAR_M2),
                    ("the visible and the crude text, the chrome rule's pictures, an SVG in a text, a Lake document, a long line",
                     LINEAR_MORE)):
    lin = [(label, linear_time(fn, make, 1000)) for label, fn, make in cases]
    check("n openings never closed take linear time in %s" % name, all(ok for _, (ok, _s) in lin),
          " | ".join("%s: %s" % (label, said) for label, (ok, said) in lin if not ok) or "linear")
# ... and counted, not timed, the same on any machine: the lines of the skill's code that run and the characters of
# the page that a slice or a find reads, at n and 4n. A stack walked at
# every tag and a text read again for every class value grow with the square whatever a machine's speed; a look of a
# pattern is C's own and only the timed check sees it
WORK, SKILL_DIR, IN_SKILL = [0], os.path.normcase(os.path.join(os.path.dirname(HERE), "scripts")) + os.sep, {}


class Counted(str):
    """A page that counts the characters each slice or find of it reads."""

    def __getitem__(self, k):
        if isinstance(k, slice):
            a, b, _step = k.indices(len(self))
            WORK[0] += max(0, b - a)
        return str.__getitem__(self, k)

    def find(self, sub, *span):
        i = str.find(self, sub, *span)
        a = span[0] if span and span[0] is not None else 0
        b = span[1] if len(span) > 1 and span[1] is not None else len(self)
        a, b = a + len(self) if a < 0 else a, b + len(self) if b < 0 else b
        WORK[0] += max(1, (i + len(sub) if i >= 0 else b) - a)
        return i


def skill_lines(frame, event, _arg):
    name = frame.f_code.co_filename
    if name not in IN_SKILL:
        IN_SKILL[name] = os.path.normcase(os.path.abspath(name)).startswith(SKILL_DIR)
    if not IN_SKILL[name]:
        return None
    if event == "line":
        WORK[0] += 1
    return skill_lines


def counted_linear(fn, make, n=250):
    """(whether the work of fn on make(4n) is within LINEAR_RATIO of its work on make(n), what was counted)."""
    work = []
    for size in (n, 4 * n):
        page, was = Counted(make(size)), sys.gettrace()
        WORK[0] = 0
        sys.settrace(skill_lines)
        try:
            fn(page)
        finally:
            sys.settrace(was)
        work.append(WORK[0])
    ratio = work[1] / max(work[0], 1)
    return ratio <= LINEAR_RATIO, "%d: %d, %d: %d (ratio %.1f)" % (n, work[0], 4 * n, work[1], ratio)


counted = [(label, counted_linear(fn, make)) for label, fn, make in LINEAR_M2 + LINEAR_MORE]
check("... and counted, not timed: the lines run and the characters read at n and 4n are linear in each of them",
      all(ok for _, (ok, _s) in counted), " | ".join("%s: %s" % (label, said) for label, (ok, said) in counted
                                                     if not ok) or "linear")

# ------------------------------------------------ tabs, collapsed sections and selects
# a tab set's labels were dropped with the buttons that hold them, and a hidden panel came with no word of it or
# not at all: each is a marker now, its state and its name, a hidden panel's text under its own
import answer                                                # noqa: E402
try:
    import tabs                                              # noqa: E402
except ImportError:                                          # the code before the markers: every check below fails
    tabs = None
WORDS = ("plan allows a number of requests a minute and tokens a day, counted for the whole organization "
         "and reset at midnight in the time zone the account was made in. ")
TABS = ("<!doctype html><html><head><meta charset='utf-8'><title>Rate limits</title></head><body><header><nav>"
        "<a href='/'>Home</a><div role='tablist'><button role='tab' aria-selected='true'>MENU-TAB-A</button>"
        "<button role='tab'>MENU-TAB-B</button></div></nav></header><main><article><h1>Rate limits</h1>"
        "<p>TABS-INTRO Rate limits act as control measures on how often a user can reach the service in a given "
        "time; they are counted per organization, not per user, and whichever is reached first applies.</p>"
        "<div class='tabs-container'><div role='tablist' aria-label='Plans'>"
        "<button role='tab' id='t-free' aria-selected='true' aria-controls='p-free'>Free Plan Limits</button>"
        "<button role='tab' id='t-dev' aria-selected='false' aria-controls='p-dev'>Developer Plan Limits</button>"
        "<button role='tab' id='t-batch' aria-selected='false' aria-controls='p-batch'>Batch Limits</button></div>"
        "<div role='tabpanel' id='p-free' aria-labelledby='t-free'><p>FREE-PANEL The free " + WORDS + "</p></div>"
        "<div role='tabpanel' id='p-dev' aria-labelledby='t-dev' hidden><p>DEV-PANEL The developer " + WORDS
        + "</p></div><div role='tabpanel' id='p-batch' aria-labelledby='t-batch' hidden></div></div>"
        "<h2>Models</h2><table><thead><tr data-role='legend'><th colspan='3'><nav><ul><li><button type='button' "
        "class='rounded active'>Free Plan Limits</button></li><li><button type='button' class='rounded'>"
        "Developer Plan Limits</button></li></ul></nav></th></tr><tr><th>Model</th><th>RPM</th><th>TPD</th></tr>"
        "</thead><tbody>" + "".join("<tr><td>TABLE-ROW-%d model</td><td>%d</td><td>500K</td></tr>" % (i, 30 + i)
                                    for i in range(6)) + "</tbody></table>"
        "<details><summary>Specifications</summary><p>SPEC-PARA The device weighs two kilograms, runs for ten "
        "hours on one charge and takes a charger of any brand that gives sixty five watts.</p></details>"
        "<h3><button aria-expanded='false' aria-controls='faq1'>How do I pay?</button></h3>"
        "<div id='faq1' class='accordion-collapse collapse'><p>FAQ-PARA You pay by card or by bank transfer each "
        "month, and the invoice comes by mail on the first working day after the month ends.</p></div>"
        "<p><label for='region'>Region</label> <select id='region'><option>US</option><option selected>EU</option>"
        "<option>APAC</option></select></p>"
        # a site's language switcher, every option a language by its lang (the WHO's)
        "<p><select onChange='openLink(value)'><option value='' selected='selected'>- Select language -</option>"
        "<option lang='ar' value='ar'>العربية</option><option lang='fr' value='fr'>français</option>"
        "<option lang='ru' value='ru'>русский</option></select></p>"
        "<h2>Code</h2><div role='tablist'><button role='tab' aria-selected='true' aria-controls='c-py'>Python</button>"
        "<button role='tab' aria-selected='false' aria-controls='c-go'>Go</button></div>"
        "<div role='tabpanel' id='c-py'><pre><code>PY-CODE print('hello')</code></pre></div>"
        "<div role='tabpanel' id='c-go' hidden><pre><code>GO-CODE " + "fmt.Println(\"hello, world\")\n" * 220
        + "</code></pre></div><p>TABS-END The limits above are what the service enforces today; they may change "
        "with notice, and the console shows the ones of your own account at any time.</p></article></main>"
        "<footer><p>&copy; 2026 Example Inc.</p></footer></body></html>")
FILE_LINK = ("<div class='frame frame-default frame-type-uploads'><div role='heading' aria-level='4' class='h4'>%s</div>"
             "<ul class='ce-uploads'><li><a href='/fileadmin/pages/214/%s' target='_blank' class='ce-uploads-link'>"
             "<span class='ce-uploads-fileName i-download'></span><span class='ce-uploads__text'>%s</span></a></li></ul>"
             "</div>")
FILES = ("<!doctype html><html><head><meta charset='utf-8'><title>VPI</title></head><body><main><article><h1>VPI und HVPI"
         "</h1><p>FILES-INTRO Der Verbraucherpreisindex misst die Preisentwicklung eines Warenkorbs, der die Ausgaben "
         "der privaten Haushalte abbildet, und wird jeden Monat veröffentlicht.</p>"
         "<p><button aria-expanded='false' aria-controls='share-1'>Share</button></p><div id='share-1' class='collapse'>"
         "<a href='https://www.facebook.com/sharer'>Facebook</a> <a href='https://x.com/share'>X</a></div>"
         "<div class='accordion__card' id='gtc-hd'><h3 class='accordion__header mb-0' id='ah-2'>"
         "<button class='accordion__toggle collapsed' data-bs-toggle='collapse' data-bs-target='#ab-2' "
         "aria-expanded='false' aria-controls='ab-2'><span class='accordion-text'>Historische Daten</span></button></h3>"
         "<div id='ab-2' class='accordion__body collapse' role='region' aria-labelledby='ah-2'>"
         + FILE_LINK % ("Historische Publikationstermine", "VPI_1977_bis_2025.ods", "Historische Publikationstermine (.ods)")
         + FILE_LINK % ("Harmonisierter Verbraucherpreisindex (HVPI)", "3_HVPI_2015.ods",
                        "Harmonisierter Verbraucherpreisindex, Basis 2015 (.ods)")
         + "</div></div><h2>Methodik</h2><p>FILES-AFTER Die Gewichte des Warenkorbs werden jedes Jahr aus der "
         "Volkswirtschaftlichen Gesamtrechnung neu berechnet, und die Preise erheben Mitarbeiter in zwanzig Städten."
         "</p></article></main></body></html>")
if tabs is None:
    check("tabs.py marks tabs, sections and selects", False, "no tabs module")
else:
    marked, tinfo = tabs.mark(TABS)
    page_marked, pinfo = tabs.mark(TABS, page=True)
    md = tabs.unescape_markers(engines.html2text_full(marked))
    pmd = tabs.unescape_markers(engines.html2text_full(page_marked))

    def at(text, s):
        return text.find(s)
    check("an ARIA tab set: the shown tab's marker, its text, the hidden tab's marker, its text, in that order",
          0 <= at(md, "[tab · shown · Free Plan Limits]") < at(md, "FREE-PANEL") < at(
              md, "[tab · hidden, but extracted · Developer Plan Limits]") < at(md, "DEV-PANEL"),
          [ln for ln in md.split("\n") if "[tab" in ln][:4])
    check("... a tab whose panel the page does not hold is named: loads on click, not extracted",
          "[tab · loads on click, not extracted · Batch Limits]" in md, "")
    check("... the tabs of a menu are no tab set of the text", "[tab · shown · MENU-TAB-A]" not in md, "")
    rows = md.find("TABLE-ROW-0")
    check("a table's own tab buttons (Groq's plans): the shown tab named above the table, the other below it",
          0 <= md.rfind("[tab · shown · Free Plan Limits]", 0, rows) < rows
          < md.find("[tab · loads on click, not extracted · Developer Plan Limits]", rows),
          [ln for ln in md.split("\n") if "Plan Limits]" in ln])
    check("a closed <details>: a section marker, its text after it",
          0 <= at(md, "[section · hidden, but extracted · Specifications]") < at(md, "SPEC-PARA"), "")
    check("a collapsed accordion: a section marker in its heading, its region's text after it",
          0 <= at(md, "### [section · hidden, but extracted · How do I pay?]") < at(md, "FAQ-PARA"),
          [ln for ln in md.split("\n") if "pay?" in ln][:2])
    check("a select: the chosen option, the others, the name", "[select · chosen: EU · also US, APAC · Region]" in md,
          [ln for ln in md.split("\n") if "select" in ln][:2])
    check("... a site's language switcher is no select of the page: no marker",
          "Select language" not in md and "[select · chosen: EU" in md,
          [ln for ln in md.split("\n") if "select" in ln.lower()][:3])
    long_m = re.search(r"\[tab · hidden, but extracted · ([\d.]+ KB), too long for here: page\.md from line "
                       r"RPTABLINE[0-9a-f]{10} · Go\]", md)
    check("a hidden panel past %d bytes stays out of the text, its marker says its size and that page.md has it"
          % tabs.PANEL_LIMIT, long_m is not None and "GO-CODE" not in md and "PY-CODE" in md,
          [ln for ln in md.split("\n") if "· Go]" in ln][:1])
    check("... page.md's copy holds it whole under its marker",
          0 <= at(pmd, "[tab · hidden, but extracted · Go]") < at(pmd, "GO-CODE") and "too long" not in pmd, "")
    view = answer.split_long_lines(pmd)
    placed = tabs.place_lines(md, view, pinfo["page_long"])
    n = re.search(r"too long for here: page\.md from line (\d+) · Go\]", placed)
    check("... and the text's marker names the line of page.md where it starts",
          n is not None and "[tab · hidden, but extracted · Go]" in view.split("\n")[int(n.group(1)) - 1],
          n.group(0) if n else [ln for ln in placed.split("\n") if "· Go]" in ln][:1])
    check("the counts for the manifest", tinfo["counts"] == {"tabs": 3, "extracted": 1, "not_extracted": 2, "long": 1,
                                                             "sections": 2, "selects": 1}, str(tinfo["counts"]))
    plain = ("<html><body><main><h1>Plain</h1><p>No tabs here.</p><button aria-expanded='false' aria-controls='m'>"
             "Menu</button><nav id='m'><a href='/a'>A</a> <a href='/b'>B</a></nav><details><summary></summary>"
             "<a href='/c'>C</a></details></main></body></html>")
    check("a page with none of them is left as it is: a menu folded under a button, an icon's popover",
          tabs.mark(plain)[0] == plain, tabs.mark(plain)[1]["counts"])
    # an accordion that leaves several sections open: EUR-Lex's law stood in the third of three open Bootstrap
    # sections (`role=tab` headings, `panel-collapse collapse in`), counted hidden and over 4 KB - its words went to
    # page.md and 552 of 57 000 stayed in the text
    LAW = " ".join("Article %d The controller shall implement measures to ensure the processing is lawful." % i
                   for i in range(1, 80))
    for multi, cls in ((" aria-multiselectable='true'", "panel-collapse collapse in"),
                       ("", "panel-collapse collapse in"), ("", "panel-collapse collapse show")):
        acc = ("<html><body><main><h1>Regulation</h1><div class='panel-group' role='tablist'%s>" % multi
               + "".join("<div class='panel'><div class='panel-heading' role='tab' id='h%d'><p><button "
                         "data-toggle='collapse' aria-expanded='true'>%s</button></p></div><div id='c%d' class='%s' "
                         "role='tabpanel' aria-labelledby='h%d'><p>%s</p></div></div>" % (i, name, i, cls, i, words)
                         for i, (name, words) in enumerate((("Languages", "HTML PDF Official Journal"),
                                                            ("Multilingual display", "English French German"),
                                                            ("Text", "LAW-TEXT " + LAW))))
               + "<div class='panel'><div role='tab' id='h9'>Closed</div><div class='panel-collapse collapse' "
                 "role='tabpanel' aria-labelledby='h9'><p>CLOSED-PANEL</p></div></div></div></main></body></html>")
        m_acc, i_acc = tabs.mark(acc)
        check("an accordion's open sections (%s) are shown: the law stays in the text, no marker calls it "
              "hidden" % (cls.split()[-1] + (", aria-multiselectable" if multi else "")),
              "LAW-TEXT" in m_acc and "Article 79" in m_acc and not i_acc["counts"]["long"]
              and not any("hidden" in k and "Text" in k for k in i_acc["seen"])
              and "[tab · hidden, but extracted · Closed]" in tabs.unescape_markers(engines.html2text_full(m_acc)),
              "%s %s" % (i_acc["counts"], i_acc["seen"]))
    # an accordion whose closed panels carry no class to say so - a script and a stylesheet fold them - read every
    # section open when multiselectable, and its first alone when not, the open one hidden: its headings' aria-expanded
    # says which

    def accordion(multi, expanded, classes):
        return ("<html><body><main><h1>An act</h1><div class='panel-group' role='tablist'%s>" % multi + "".join(
            "<div class='panel-heading' role='tab' id='a%d'><a role='button' aria-controls='q%d'%s>Section %d</a></div>"
            "<div id='q%d' role='tabpanel' aria-labelledby='a%d'%s><p>SECTION-%d %s</p></div>" % (
                i, i, " aria-expanded='%s'" % expanded[i - 1] if expanded else "", i, i, i,
                " class='%s'" % classes[i - 1] if classes[i - 1] else "", i, LAW[:300]) for i in (1, 2, 3))
            + "</div></main></body></html>")

    def states(html):
        return [state for state, _name in re.findall(r"\[tab · ([^·\]]+?) · (Section \d)", tabs.mark(html)[0])]
    HID = "hidden, but extracted"
    got_acc = [states(accordion(m, e, c)) for m, e, c in (
        (" aria-multiselectable='true'", ["false", "false", "true"], ["", "", ""]),
        ("", ["false", "false", "true"], ["", "", ""]),
        (" aria-multiselectable='true'", ["false", "false", "false"], ["", "", ""]),
        (" aria-multiselectable='true'", None, ["panel-collapse collapse in"] * 3),
        (" aria-multiselectable='true'", None, ["accordion-collapse collapse", "accordion-collapse collapse",
                                                "accordion-collapse collapse show"]))]
    check("an accordion's headings that say which section is open (aria-expanded) are believed: the third shown, "
          "multiselectable or not, none when all say closed; where none says, the classes decide as before",
          got_acc == [[HID, HID, "shown"], [HID, HID, "shown"], [HID, HID, HID], ["shown"] * 3,
                      [HID, HID, "shown"]], str(got_acc))
    # ... but a panel's own collapse class is what a stylesheet shows: toggles that keep a template's
    # aria-expanded="false" over panels the server opened (`collapse in`) hid every section, and a long one went to
    # page.md - EUR-Lex's failure again. aria decides for a panel with no such class
    got_cls = [states(accordion(m, e, c)) for m, e, c in (
        (" aria-multiselectable='true'", ["false"] * 3, ["panel-collapse collapse in"] * 3),
        ("", ["false", "true", "false"], ["panel-collapse collapse in"] * 3),
        (" aria-multiselectable='true'", ["true"] * 3, ["collapse", "collapse show", "collapse"]),
        (" aria-multiselectable='true'", ["false", "false", "true"], ["panel-collapse collapse in", "", ""]))]
    check("a panel's own collapse class decides over its heading's aria-expanded: `collapse in` under a stale "
          "`false` is open, `collapse` under `true` closed; aria decides for a panel with no such class",
          got_cls == [["shown"] * 3, ["shown"] * 3, [HID, "shown", HID], ["shown", HID, "shown"]], str(got_cls))
    # a tab list that holds its own panel: ESPN's standings wrap the four `role="tab"` items (links to the other views,
    # in a <nav>) and the one `role="tabpanel"`, which holds both tables, in one `role="tablist"` element. No tab names
    # its panel, one panel is not four, and the list was replaced whole by the markers: the tables were in neither
    # content.md nor page.md, under `[tab · shown · Standings]`
    ESPN = ("<html><body><main><h1>NBA Standings 2026-27</h1><div class='tabs__wrapper' role='tablist'><nav "
            "class='tabs__nav'><ul class='tabs__list'>" + "".join(
                "<li class='tabs__list__item' role='tab' aria-selected='%s' title='%s'><a href='/nba/standings%s'>%s</a>"
                "</li>" % ("true" if i == 0 else "false", name, path, name) for i, (name, path) in enumerate(
                    (("Standings", ""), ("Expanded", "/_/view/expanded"), ("Vs. Division", "/_/view/vs-division"),
                     ("NBA Cup", "/_/view/nba-cup"))))
            + "</ul></nav><div class='tabs__content' tabindex='0' role='tabpanel'><section><table><tr><th>Team</th>"
            "<th>W</th><th>L</th></tr><tr><td>STANDINGS-ROW Philadelphia 76ers</td><td>16</td><td>5</td></tr></table>"
            "</section></div></div><p>After the list.</p></main></body></html>")
    m_espn, i_espn = tabs.mark(ESPN)
    md_espn = tabs.unescape_markers(engines.html2text_full(m_espn))
    check("a tab list that holds its own panel keeps it: the lone panel is the selected tab's, its marker heads "
          "the panel, and the other tabs are their markers",
          "STANDINGS-ROW Philadelphia 76ers" in md_espn
          and -1 < md_espn.find("[tab · shown · Standings]") < md_espn.find("STANDINGS-ROW")
          and md_espn.count("[tab · loads on click, not extracted ·") == 3 and "After the list." in md_espn,
          "%s | %r" % (i_espn["counts"], md_espn[:300]))
    # ... and where the panels inside the list are not one and no tab names its own, nothing says whose they are: the
    # tabs are their markers, and the panels stay where they stand
    TWO = ("<html><body><main><h1>Guide</h1><div role='tablist'><button role='tab' aria-selected='true'>One</button>"
           "<button role='tab'>Two</button><button role='tab'>Three</button><div role='tabpanel'><p>PANEL-A the words of "
           "the first panel.</p></div><div role='tabpanel'><p>PANEL-B the words of the second panel.</p></div></div>"
           "</main></body></html>")
    md_two = tabs.unescape_markers(engines.html2text_full(tabs.mark(TWO)[0]))
    check("... a list that holds panels no tab claims has its tabs replaced, not itself: the panels' words stay",
          "PANEL-A" in md_two and "PANEL-B" in md_two and md_two.count("[tab ·") == 3, repr(md_two[:300]))
    # ... and a lone panel inside the list that a tab elsewhere names is the other widget's: kept, and marked once
    # (it was the other list's `shown` and this list's too)
    OTHER = ("<html><body><main><h1>Guide</h1><div role='tablist'><button role='tab' aria-selected='true' "
             "aria-controls='op'>Other</button><button role='tab' aria-controls='op2'>Other two</button></div>"
             "<div role='tabpanel' id='op2' hidden><p>OTHER-TWO words.</p></div><div role='tablist'><button role='tab' "
             "aria-selected='true'>Tab 1</button><button role='tab'>Tab 2</button><div role='tabpanel' id='op'>"
             "<p>OTHER-PANEL the words of the other widget's panel.</p></div></div></main></body></html>")
    md_other = tabs.unescape_markers(engines.html2text_full(tabs.mark(OTHER)[0]))
    check("... a panel inside the list that a tab elsewhere names is that widget's: its words stay, under one "
          "marker, the other list's",
          "OTHER-PANEL" in md_other and md_other.count("· shown · Other]") == 1
          and "[tab · shown · Tab 1]" not in md_other.split("OTHER-PANEL")[0].split("· shown · Other]")[-1],
          repr(md_other[:400]))
    # ... the page's tabs are walked for that once, when the first such list asks: every list walked the whole page,
    # the lists times its elements. Each list in a section of its own, so that
    # the search for its panels stays in it

    def lone_lists(n):
        return ("<html><body><main><h1>T</h1>" + "".join(
            "<section><div role='tablist'><button role='tab' aria-selected='true'>A%d</button><button role='tab'>B%d"
            "</button><div role='tabpanel'><p>words %d</p></div></div></section>" % (i, i, i) for i in range(n))
            + "</main></body></html>")
    ok, said = linear_time(tabs.mark, lone_lists, 200)
    check("... and a page of lists that each hold a lone panel is marked in linear time", ok, said)
    # a collapsed section that holds only links lost them: statistik.at's "Historische Daten", two .ods files, came as
    # a heading with nothing under it and no marker - its region is links by half or more, which the rule took for a
    # menu folded away, and defuddle drops the site's file lists. A toggle that heads no heading
    # and folds away links (a share menu) is still no section
    marked_f, finfo = tabs.mark(FILES)
    mdf = tabs.unescape_markers(engines.html2text_full(marked_f))
    check("an accordion's section whose region is a list of files is a section: its marker in its heading",
          "### [section · hidden, but extracted · Historische Daten]" in mdf
          and "Basis 2015" in " ".join(finfo.get("links") or []),
          "%s | %s" % ([ln for ln in mdf.split("\n") if "Historische Daten" in ln][:1], finfo.get("links")))
    check("... a toggle that heads no heading and folds away links is a menu: no marker", "[section · hidden, but "
          "extracted · Share]" not in mdf and "Share" in mdf, [ln for ln in mdf.split("\n") if "Share" in ln][:2])
    text_f = "\n\n".join(b for b in blockrule.blocks(mdf) if ".ods" not in b and "Publikationstermine" not in b
                         and "(HVPI)" not in b)
    try:
        out_f, _info_f = blockrule.restore(text_f, mdf, keep=finfo.get("links") or [])
    except TypeError as e:                                   # a block rule with no `keep`
        out_f = "TypeError: %s" % e
    a, b, c = (out_f.find("[section · hidden, but extracted · Historische Daten]"),
               out_f.find("VPI_1977_bis_2025.ods"), out_f.find("3_HVPI_2015.ods"))
    check("the block rule puts such a section's links back under its marker, when the extractor dropped them",
          0 <= a < b < c and out_f.find("FILES-AFTER") > c, "%s | %s" % ((a, b, c), out_f[:120]))
    # a section's or a panel's tree walked from the head of a list took 11.5 s for 80 000 items (a fast machine),
    # a minute on a weak laptop: the read's whole time, spent before any extractor ran
    # Walked once, four times the items take about four times as long (sixteen when walked so), on any machine: the time
    # at n and at 4n (best of three each, n doubled until it takes a moment, so that a fast machine tests the growth
    # too), and the work counted, the lines of the skill's code that run and the characters read
    grown, said_all, marked_once = [], [], True
    for kind, frame in (("details", "<details><summary>All items</summary><ul>%s</ul></details>"),
                        ("tab", "<div role='tablist'><button role='tab' aria-selected='true' aria-controls='a'>A"
                                "</button><button role='tab' aria-controls='b'>B</button></div><div role='tabpanel' "
                                "id='a'><p>x</p></div><div role='tabpanel' id='b' hidden><ul>%s</ul></div>")):
        def items(n, frame=frame):
            return "<html><body><main><p>Intro.</p>%s</main></body></html>" % (
                frame % "".join("<li>item %d</li>" % i for i in range(n)))
        last = {}

        def mark_it(html):
            marked, info_ = tabs.mark(html)
            last["marked"] = info_["counts"]["sections"] + info_["counts"]["tabs"]
            return marked
        ok_time, said_time = linear_time(mark_it, items, 20000)
        marked_once = marked_once and last["marked"] == 1          # the biggest page's, the last one marked
        ok_work, said_work = counted_linear(tabs.mark, items, 500)
        grown.append(ok_time and ok_work)
        said_all.append("%s: time %s; work %s" % (kind, said_time, said_work))
    check("a closed <details> and a hidden tab of thousands of items are marked in time and work that grow as their "
          "size does", all(grown) and marked_once, " | ".join(said_all) + ("" if marked_once else " | not marked once"))

# ------------------------------------------------ inside a read
EN = ("Reading pages reliably is harder than it looks, because servers lie about what they send and "
      "scripts change what a reader sees after the first paint. ")

# ------------------------------------------------ the site's chrome before the text
# trafilatura keeps a <template>'s words (GitHub's "{{ message }}"), and the block rule put back a site search's hint
# of 29 words from page.md, before the text's first block: they stood first in content.md. A hidden notice of 27 words
# is the page's: nothing leaves the text for being hidden (the maintainer's principle, 2026-11-30). Each paragraph its
# own words, as a page's are: a region that holds a third of the text's runs is around the text
NOTICE = ("HIDDEN-NOTICE Your session has expired in another window, and the page you see may be out of date until it "
          "is loaded again from the server.")
REPO1 = ("REPO-FIRST The datasets of this repository were scraped from the official site, because the results were not "
         "published as open data, and they are refreshed every ten minutes while the games last. Each file holds one "
         "table: the medals, the medallists, the countries by medal and colour, and the events with their venues.")
REPO2 = ("REPO-SECOND A recipe folder shows how each table was built, step by step, from the pages of the official "
         "site; the extras folder keeps the older exports, which use the previous column names, so that a notebook "
         "written against them still runs. Please cite the source and the author when you publish what you made.")
CHROME_FLASH = ("<!doctype html><html><head><meta charset='utf-8'><title>Repo</title></head><body><div class='readme'>"
                "<template><p>{{ message }}</p></template><div class='notice' hidden>" + NOTICE + "</div>"
                "<p>" + REPO1 + "</p><p>" + REPO2 + "</p></div></body></html>")
HINT = ("SEARCH-HINT Suche. Zur Auswahl von autovervollständigten Ergebnissen die Auf- und Abwärtspfeile sowie die "
        "Eingabetaste nutzen, und die Escape-Taste schließt die Liste der Vorschläge wieder, ohne etwas auszuwählen.")
PRICES1 = ("CHROME-FIRST The consumer price index shows how the prices of goods and services change in the country; "
           "it measures inflation and serves as the basis of wage talks, of rents tied to it and of maintenance "
           "payments, and the office has published it every month since the first index of the year nineteen fifty.")
PRICES2 = ("CHROME-SECOND The harmonised index follows the rules every member state of the union applies, so that "
           "the rates of different countries can be compared; its basket differs a little from the national one, "
           "which is why the two indices of one month seldom show the same rate, though they move together.")
CHROME_SEARCH = ("<!doctype html><html><head><meta charset='utf-8'><title>Indices</title></head><body><header id='header'>"
                 "<a href='/'>Home</a><form role='search' action='/suche'><label for='q'>" + HINT + "</label>"
                 "<input id='q' type='search' name='q'></form></header><main><article><h1>Consumer prices</h1>"
                 "<p>" + PRICES1 + "</p><h2>Details</h2><p>" + PRICES2 + "</p></article></main></body></html>")
STANDFIRST = ("STANDFIRST The council voted on Tuesday to close the old bridge for a year, and the work that follows "
              "will change how the town's traffic moves through the centre.")
POST1 = ("POST-BODY The bridge was built in the eighteen nineties for carts and horses, and engineers have warned for a "
         "decade that its piers would not bear the weight of today's buses much longer; the repairs will replace two "
         "of them and strengthen the deck, which is the larger part of the cost.")
POST2 = ("POST-MORE During the work a ferry will carry pedestrians and cyclists across the river every quarter of an "
         "hour from six in the morning, and the buses that crossed the bridge will take the ring road, which adds about "
         "ten minutes to the journey from the station to the hospital.")
CHROME_ARTICLE = ("<!doctype html><html><head><meta charset='utf-8'><title>Story</title></head><body><header class='site'>"
                  "<nav><a href='/'>Home</a> <a href='/news'>News</a> <a href='/sport'>Sport</a></nav></header>"
                  "<div class='post'><header class='post-header'><h1>The bridge</h1><p>" + STANDFIRST + "</p></header>"
                  "<p>" + POST1 + "</p><p>" + POST2 + "</p></div></body></html>")
# ------------------------------------------------ code as the page's <pre> has it
# trafilatura 2.0 (the newest a Python 3.9 installs) writes every code line flush left and makes a <pre> with no <code>
# one line; defuddle trims a block's first line and dedents the rest (git's diagrams) and writes a tab as four spaces
CODE_WHY = ("The examples below come from the guide's own pages, and each keeps its spaces, which in Python and in a "
            "Makefile are part of what the code means, so a reader that loses them changes the program. ")
PRES = (("def area(r):", "    if r < 0:", "        raise ValueError(r)", "    return 3.14159 * r * r"),
        ("          A---B---C topic", "         /", "    D---E---F---G master"),
        ("all: build", "\tgo build -o app .", "\tstrip app"),
        ("for i in range(3):", "    print(i)"))
CODE_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Code</title></head><body><main><article>"
             "<h1>Code</h1><p>CODE-INTRO " + CODE_WHY + "</p>"
             "<pre><code>" + "\n".join(PRES[0]).replace("<", "&lt;") + "\n</code></pre><p>CODE-DIAGRAM " + CODE_WHY +
             "</p><pre>" + "\n".join(PRES[1]) + "\n</pre><p>CODE-TABS " + CODE_WHY + "</p><pre><code>" +
             "\n".join(PRES[2]) + "\n</code></pre><p>CODE-PLAIN " + CODE_WHY + "</p><pre>" + "\n".join(PRES[3]) +
             "\n</pre><p>CODE-END " + CODE_WHY + "</p></article></main></body></html>")


def code_blocks(md):
    """The lines of every fenced block of a text, each block a tuple: by its fences, not by blank lines -
    trafilatura 2.2 puts the next paragraph on the line after a closing fence, no blank line between (CI's job with
    trafilatura alone, 2026-11-30)."""
    out, inner, fence = [], None, ""
    for ln in (md or "").split("\n"):
        mark = re.match(r"^(```|~~~)", ln)
        if inner is None:
            if mark:
                inner, fence = [], mark.group(1)
        elif ln.strip().startswith(fence) and not ln.strip()[len(fence):].strip():
            out.append(tuple(x.rstrip() for x in inner))
            inner = None
        else:
            inner.append(ln)
    return out


if not hasattr(blockrule, "code_lines"):
    check("a code block's lines as the page's <pre> has them (blockrule.code_lines)", False, "no code_lines")
else:
    # trafilatura 2.0's text of CODE_PAGE, as it comes
    flat = "\n\n".join(["# Code", "CODE-INTRO " + CODE_WHY, "```\n" + "\n".join(x.strip() for x in PRES[0]) + "\n```",
                        "CODE-DIAGRAM " + CODE_WHY, "A---B---C topic / D---E---F---G master", "CODE-TABS " + CODE_WHY,
                        "```\n" + "\n".join(x.strip() for x in PRES[2]) + "\n```", "CODE-PLAIN " + CODE_WHY,
                        "for i in range(3): print(i)", "CODE-END " + CODE_WHY])
    got, n = blockrule.code_lines(flat, CODE_PAGE)
    check("code that lost its indent and a <pre> made one line come back as the page's <pre> has them, tabs and "
          "all; the prose around stays", code_blocks(got) == [PRES[0], PRES[1], PRES[2], PRES[3]] and n == 4
          and got.count("CODE-") == 5, "%d: %r" % (n, code_blocks(got)))
    check("... a text whose code is the page's already is left as it is",
          blockrule.code_lines(got, CODE_PAGE) == (got, 0), "")
    two = CODE_PAGE.replace("<pre>for i in range(3):\n    print(i)\n</pre>",
                            "<pre>for i in range(3):\n    print(i)\n</pre><pre>for i in range(3):\nprint(i)\n</pre>")
    got2, _n = blockrule.code_lines(flat, two)
    check("... two <pre> that differ in their spaces alone leave that block as the extractor wrote it",
          "for i in range(3): print(i)" in got2 and PRES[0] in code_blocks(got2), "%r" % code_blocks(got2))
    indented = "CODE-INTRO " + CODE_WHY + "\n\n    for i in range(3):\n        print(i)"
    listed = "- a step:\n\n  ```\n  for i in range(3):\n  print(i)\n  ```"
    check("... html2text's indented code, and a fence inside a list item, are left alone",
          blockrule.code_lines(indented, CODE_PAGE) == (indented, 0)
          and blockrule.code_lines(listed, CODE_PAGE) == (listed, 0), "")
    # a page of <pre> tags never closed: each looked for its </pre> to the page's end, 2 000 of them in 94 KB 0.65 s,
    # MAX_HTML's 3 MB minutes; the <pre>s that are closed are read as before
    t_pre = time.perf_counter()
    unclosed = blockrule.pre_texts("<p>An article.</p>" + "<pre>x = 1" * 20000)
    t_pre = time.perf_counter() - t_pre
    mixed = blockrule.pre_texts("<pre>a\n  b</pre><pre>c<pre>d</pre>e</pre><PRE class=x>f</pre ><pre>g")
    check("... a page of 20 000 <pre> tags never closed is looked at in under a second, and closed ones read as before",
          not unclosed and t_pre < 1.0 and mixed == [["a", "  b"], ["cd"], ["f"]],
          "%.2f s %r" % (t_pre, mixed))
    # a <pre>'s comments and tags went by `(?s)<!--.*?-->|<[^>]+>`, whose lazy group ran to the block's end for every
    # `<!--` never closed: one scan now, the same text - linear by a ratio, never seconds
    old_pre_tag = re.compile(r"(?s)<!--.*?-->|<[^>]+>")
    insides = ["a<!-- b -->c<!-- d", "<span>e</span>f<", "g<!-->h-->i", "<>j<k<l>m", "n<!---->o<!-- p >q", "r<!--s"]
    untag = getattr(blockrule, "_untagged", None)
    ok, said = linear_time(blockrule.pre_texts, lambda n: "<pre>" + "<!--" * n + "x</pre>", 2000)
    check("... a <pre>'s comments never closed are read in linear time, and its comments and tags go as before",
          ok and untag is not None and all(untag(x) == old_pre_tag.sub("", x) for x in insides), said)
    # trafilatura 2.2 writes the next paragraph on the line after a closing fence: the code and the paragraph were one
    # block, which the code check did not take
    glued = flat.replace("\n```\n\nCODE-DIAGRAM", "\n```\nCODE-DIAGRAM").replace("\n```\n\nCODE-PLAIN", "\n```\nCODE-PLAIN")
    apart = getattr(blockrule, "fences_apart", lambda s: s)(glued)
    got3, n3 = blockrule.code_lines(apart, CODE_PAGE)
    check("a paragraph on the line after a closing fence is a block of its own: the code check takes the code, "
          "the paragraph stays as it was", glued != flat and code_blocks(got3) == [PRES[0], PRES[1], PRES[2], PRES[3]]
          and n3 == 4 and got3.count("CODE-") == 5 and "```\n\nCODE-DIAGRAM" in got3, "%d: %r" % (n3, code_blocks(got3)))
    check("... a text whose fences have their blank lines is left as it is, and so is the code inside a fence",
          getattr(blockrule, "fences_apart", lambda s: None)(flat) == flat
          and getattr(blockrule, "fences_apart", lambda s: None)("```\na\n```\n") == "```\na\n```\n", "")
    # a docs page about Markdown shows a fence inside a longer one: CommonMark closes a fence only on a line of its own
    # character, as many or more, and nothing else
    shown = {"a four-backtick block showing a fence": "Write it so:\n\n````markdown\n```python\nprint(1)\n```\n````\n\nDone.",
             "a ~~~ block showing a ``` fence": "Write it so:\n\n~~~\n```\nprint(1)\n```\n~~~\n\nDone.",
             "a code line that starts ```python": "Shell:\n\n```\n```python is how a fence opens\nnext line\n```\n"}
    moved = [k for k, md in shown.items() if getattr(blockrule, "fences_apart", lambda s: s)(md) != md]
    nested = "````\n```python\nx = 1\n\ny = 2\n```\n````\n\nAfter."
    check("... a fence shown inside a longer block is code: nothing inside changes, and the block is one block",
          not moved and blockrule.blocks(nested) == [nested[:nested.index("\n\nAfter")], "After."]
          and len(blockrule.blocks("```x``` is inline code\n\nNext.")) == 2, "%s | %r" % (moved, blockrule.blocks(nested)))

# ------------------------------------------------ a price card's lines
# trafilatura kept Shockbyte's plans as headings and dropped each card's short lines - its memory, its price - and the
# block rule put back only prose of 25 words or more, code, tables and figures: `## Dirt`, `## Sand` with nothing under
CARDS = (("Dirt", "1GB RAM", "$3.99$1.59/Monthly"), ("Sand", "2GB RAM", "$7.99$3.19/Monthly"),
         ("Cobblestone", "3GB RAM", "$11.99$4.79/Monthly"))
CARDS_INTRO = ("CARDS-INTRO Every plan runs on the same hardware, with daily backups, a control panel and support at "
               "any hour of the day or night, so the plans below differ in their memory alone.")
CARDS_END = ("CARDS-END A plan can be changed at any time from the control panel, and the price of the new one is "
             "charged from the next month on, without a fee and without losing the world you built.")


def cards_md(heads="##", top=""):
    parts = ["# Minecraft hosting", CARDS_INTRO] + (["## Plans", top] if top else [])
    for name, ram, price in CARDS:
        parts += [heads + " " + name, ram, "60% Off For Life", price, "[Order now](https://example.org/order/%s)" % name]
    return "\n\n".join(parts + ["## Questions", CARDS_END])


def under(text, name, line):
    """`line` stands below heading `name` and above the next heading."""
    lines = text.split("\n")
    at = next((i for i, x in enumerate(lines) if x.lstrip("#").strip() == name and x.startswith("#")), None)
    if at is None:
        return False
    end = next((i for i in range(at + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    return any(line in x for x in lines[at + 1:end])


text ="\n\n".join(["# Minecraft hosting", CARDS_INTRO] + ["## " + c[0] for c in CARDS] + ["## Questions", CARDS_END])
got, info = blockrule.restore(text, cards_md())
check("headings the text keeps empty, three of them, take back their cards' lines with a figure, each under its own "
      "heading; the order button stays out",
      all(under(got, n, ram) and under(got, n, price) and under(got, n, "60% Off For Life") for n, ram, price in CARDS)
      and "Order now" not in got and got.count("60% Off For Life") == 3 and info["restored"] == 9,
      "%s | %r" % (info, got[:200]))
teaser = "\n\n".join(["# News", CARDS_INTRO, "## Chiedilo al Sole", "## Questions", CARDS_END])
teaser_md = "\n\n".join(["# News", CARDS_INTRO, "## Chiedilo al Sole", "Domande generate da 24Ore AI",
                         "## Questions", CARDS_END])
social = "\n\n".join(["# News", CARDS_INTRO, "## Share", "## Follow", "## Questions", CARDS_END])
social_md = "\n\n".join(["# News", CARDS_INTRO, "## Share", "Facebook", "## Follow", "Newsletter weekly",
                         "## Questions", CARDS_END])
check("... one empty heading alone keeps out its line with a figure (a teaser's), and two whose lines hold none theirs",
      blockrule.restore(teaser, teaser_md)[0] == teaser and blockrule.restore(social, social_md)[0] == social, "")
deep = "\n\n".join(["# Minecraft hosting", CARDS_INTRO, "## Plans"] + ["### " + c[0] for c in CARDS]
                   + ["## Questions", CARDS_END])
got, _info = blockrule.restore(deep, cards_md("###", "From $1.59 a month"))
check("... a heading over deeper headings is not empty: its own short line stays out, the cards under it get theirs",
      "From $1.59 a month" not in got and all(under(got, n, price) for n, _r, price in CARDS), "%r" % got[:200])
CARDS_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Hosting</title></head><body><main>"
              "<h1>Minecraft hosting</h1><p>" + CARDS_INTRO + "</p><div class='plans'>" + "".join(
                  "<div class='card'><h2>%s</h2><div class='ram'>%s</div><div class='deal'>60%% Off For Life</div>"
                  "<div class='price'>%s</div><a class='btn' href='/order/%s'>Order now</a></div>" % (n, ram, price, n)
                  for n, ram, price in CARDS) + "</div><h2>Questions</h2><p>" + CARDS_END + "</p></main></body></html>")

try:
    import sitechrome                                        # noqa: E402
except ImportError:
    sitechrome = None
if sitechrome is None:
    check("the site's chrome before the text goes (sitechrome.lead)", False, "no sitechrome module")
else:
    body_md = "\n\n".join([REPO1, REPO2])
    got, info = sitechrome.lead("\n\n".join(["{{ message }}", NOTICE, body_md]), CHROME_FLASH, "https://example.org/")
    check("a template's block before the text goes; a hidden element's stays, the page's own (nothing leaves the "
          "text for being hidden: the maintainer's principle)",
          got == "\n\n".join([NOTICE, body_md]) and info["blocks"] == 1 and info["words"] == 3
          and info["bytes"] == len("{{ message }}\n\n".encode("utf-8")), "%s | %r" % (info, got[:60]))
    got, info = sitechrome.lead("\n\n".join([HINT, "# Consumer prices", PRICES1, PRICES2]), CHROME_SEARCH)
    check("... a site search's hint in the header goes, the article's title stays first",
          got.startswith("# Consumer prices") and info["blocks"] == 1, "%s | %r" % (info, got[:40]))
    text = "\n\n".join([STANDFIRST, POST1, POST2])
    check("... an article's header holding the h1, though no article element holds it: its standfirst stays",
          sitechrome.lead(text, CHROME_ARTICLE)[0] == text, "")
    found = CHROME_FLASH.replace("<div class='notice' hidden>", "<div class='notice' hidden='until-found'>")
    text = "\n\n".join([NOTICE, body_md])
    check("... a hidden='until-found' section is the page's as a hidden one is; a shown template too",
          sitechrome.lead(text, found)[0] == text
          and sitechrome.lead("{{ message }}\n\n" + body_md,
                              CHROME_FLASH.replace("<template>", "<template shadowrootmode='open'>"))[0].startswith("{{"), "")
    text = "{{ message }}"
    check("... a text that is nothing but the chrome stays as it is", sitechrome.lead(text, CHROME_FLASH)[0] == text, "")
    text = "\n\n".join(["{{ message }}", "REPO-FIRST tail"])
    check("... and so does one where more would go than stay", sitechrome.lead(text, CHROME_FLASH)[0] == text, "")
    text = "\n\n".join(["[tab · shown · Plans]", "{{ message }}", body_md])
    check("... a tab's marker first is the skill's own: nothing before it goes, nothing after it",
          sitechrome.lead(text, CHROME_FLASH)[0] == text, "")
    # de.wiktionary's entries began "## bedecktere (Deutsch)", a heading with a link inside, which the table of contents
    # repeats without one: as the page read, "bedecktere ( Deutsch )" was not the heading's literal, and it went
    toc = ("<!doctype html><html><head><meta charset='utf-8'><title>wolkig</title></head><body><nav class='toc'><ul>"
           "<li><a href='#w'><span>wolkig (Deutsch)</span></a></li></ul></nav><main><h1>wolkig</h1><h2 id='w'>wolkig "
           "(<a href='/wiki/Deutsch'>Deutsch</a>)</h2><p>" + REPO1 + "</p><p>" + REPO2 + "</p></main></body></html>")
    text = "\n\n".join(["## wolkig (Deutsch)", body_md])
    check("... a heading of the page's that its table of contents repeats stays, though a link inside it breaks its "
          "literal", sitechrome.lead(text, toc)[0] == text, "%r" % sitechrome.lead(text, toc)[0][:40])
    # NIH's "NIH Websites Are Changing" on every PMC page: a region labelled Alert outside the article. A label
    # is no kind of chrome: the kind took no measured page (PMC's region stands after the .gov banner, which stops the
    # trim), and it took a status page's region labelled Alerts, today's incidents - a labelled region is the page's
    alert = ("<!doctype html><html><head><meta charset='utf-8'><title>Article</title></head><body><section "
             "class='usa-banner'><p>An official website</p></section><div class='ncbi-alerts' role='region' "
             "aria-label='Alert'><h3>ALERT-HEAD Websites Are Changing</h3><ul><li><a href='/u'>Get the latest updates"
             "</a></li></ul></div><main><article><h1>Article</h1><p>" + REPO1 + "</p><p>" + REPO2 + "</p></article>"
             "</main></body></html>")
    text = "\n\n".join(["### ALERT-HEAD Websites Are Changing", "  * [Get the latest updates](/u)", "# Article", body_md])
    got, info = sitechrome.lead(text, alert)
    check("a region labelled Alert, outside the article, is the page's: no label is a kind of chrome",
          got == text and info["blocks"] == 0, "%s | %r" % (info, got[:60]))
    inside = alert.replace("<main><article><h1>Article</h1>", "<main><article><h1>Article</h1><div role='status'>"
                                                              "<p>STATUS-NOTE the article was updated today.</p></div>")
    text = "\n\n".join(["STATUS-NOTE the article was updated today.", "# Article", body_md])
    check("... one inside the article is the article's", sitechrome.lead(text, inside)[0] == text, "")

# ------------------------------------------------ a site's notice before the text (by design)
# nature.com's "grade C" banner ("You are using a browser version with limited support for CSS"), which its framework's
# `u-hide` hides, began the text, and GOG's "you're using an outdated browser" did. A kind of
# chrome for such notices took GOG's banner alone on 1 599 saved texts, and three rounds of review found it taking a
# story's own lede: the maintainer's call (2026-11-30) - one or two sites' chrome is not trimmed, and the notice stays
# in the text, as a tab's or a details' hidden text does
BANNER = ("BANNER-TEXT Thank you for visiting. You are using a browser version with limited support for CSS. To obtain "
          "the best experience, we recommend you use a more up to date browser.")
BANNER_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Story</title></head><body><div class='top'>"
               "<div class='c-grade-c-banner u-hide'><p>" + BANNER + "</p></div><header><a href='/'>Home</a></header>"
               "</div><main><article><h1>Story</h1><p>" + REPO1 + "</p><div role='tablist'><button role='tab' "
               "aria-selected='true' aria-controls='p1'>Summary</button><button role='tab' aria-controls='p2'>Data"
               "</button></div><div role='tabpanel' id='p1'><p>PANEL-ONE the first tab's words, the summary of the "
               "datasets and what they hold for a reader of this page.</p></div><div role='tabpanel' id='p2' hidden><p>"
               "PANEL-TWO the second tab's words, hidden until its tab is pressed: the columns of each table and what "
               "they mean.</p></div><details><summary>Sources</summary><p>DETAILS-TEXT the official pages each table "
               "was scraped from, and the dates of the scrapes, kept under a summary that is closed.</p></details>"
               "<p>" + REPO2 + "</p></article></main></body></html>")
OLD_BROWSER = ("<!doctype html><html><head><meta charset='utf-8'><title>Forum</title></head><body><div id='oldBrowserHolder'"
               " class='old-browser'><p class='old-browser__text'>GOG-BANNER It seems that you're using an outdated "
               "browser. Some things may not work as they should. We suggest you upgrade to a newer browser like "
               "<a href='https://example.org/c'>Chrome</a> or <a href='https://example.org/f'>Firefox</a></p></div>"
               "<div class='forum'><h1>Jerky and sound stuttering</h1><p>" + REPO1 + "</p><p>" + REPO2 + "</p></div>"
               "</body></html>")
ABOUT = ("<!doctype html><html><head><meta charset='utf-8'><title>Browsers</title></head><body><div class='post'>"
         "<h1>Why an outdated browser is a risk</h1><p>ABOUT-TEXT An outdated browser misses the fixes of every year "
         "since it was released, and the sites you use stop testing it.</p></div><main><p>" + REPO1 + "</p></main>"
         "</body></html>")
if sitechrome is not None:
    text = "\n\n".join([BANNER, "# Story", REPO1, "[tab · shown · Summary]", "PANEL-ONE the first tab's words, the "
                        "summary of the datasets and what they hold for a reader of this page.",
                        "[tab · hidden, but extracted · Data]", "PANEL-TWO the second tab's words, hidden until its "
                        "tab is pressed: the columns of each table and what they mean.", REPO2])
    got, info = sitechrome.lead(text, BANNER_PAGE)
    check("a notice about the visitor's browser before the text stays (nature.com's \"grade C\" banner): the text "
          "is whole", got == text and info["blocks"] == 0, "%s | %r" % (info, got[:50]))
    check("... and every tab the skill marks stays, the hidden one's words with it", all(
        w in got for w in ("[tab · shown · Summary]", "PANEL-ONE", "[tab · hidden, but extracted · Data]", "PANEL-TWO")),
        "%r" % got[-200:])
    text = "\n\n".join(["GOG-BANNER It seems that you're using an outdated browser. Some things may not work as they "
                        "should. We suggest you upgrade to a newer browser like [Chrome](https://example.org/c) or "
                        "[Firefox](https://example.org/f)", "# Jerky and sound stuttering", REPO1, REPO2])
    got, info = sitechrome.lead(text, OLD_BROWSER)
    check("... and GOG's outdated-browser banner on a page with no main element, the one the kind took on the corpus",
          got == text and info["blocks"] == 0, "%s | %r" % (info, got[:50]))
    text = "\n\n".join(["# Why an outdated browser is a risk", "ABOUT-TEXT An outdated browser misses the fixes of every "
                        "year since it was released, and the sites you use stop testing it.", REPO1])
    check("... a post about outdated browsers, its h1 with it, is the page's", sitechrome.lead(text, ABOUT)[0] == text,
          "%r" % sitechrome.lead(text, ABOUT)[0][:60])
    # on a page with no <main> a help article's first step and a weather page's warning were taken
    step = ("STEP-ONE First, update your browser to the latest version: an old one lacks the codecs the player needs.")
    steps = ("STEP-TWO Clear the cache from the settings page, then close every window and open the player again; most "
             "stutters stop there. STEP-THREE If they do not, turn off hardware acceleration in the settings.")
    help_page = ("<!doctype html><html><head><meta charset='utf-8'><title>Help</title></head><body><div class='hc-header'>"
                 "<h1>Videos stutter or do not play</h1></div><div class='hc-body'><p>" + step + "</p><p>" + steps +
                 "</p><p>" + REPO1 + "</p></div></body></html>")
    text = "\n\n".join([step, steps, REPO1])
    warn = ("WARNING-TEXT Severe thunderstorm warning until 21:00 for the river valley: hail of three centimetres and "
            "gusts of ninety kilometres an hour; stay indoors and away from trees.")
    weather = ("<!doctype html><html><head><meta charset='utf-8'><title>Forecast</title></head><body><div "
               "class='hazards' role='alert'><p>" + warn + "</p></div><div id='forecast'><h1>Seven-day forecast</h1>"
               "<p>" + REPO1 + "</p><p>" + REPO2 + "</p></div></body></html>")
    text2 = "\n\n".join([warn, REPO1, REPO2])
    check("... a help article's step to update the browser, after its title, and a weather warning in a bare role=alert "
          "region are the page's own, with no <main> too", sitechrome.lead(text, help_page)[0] == text
          and sitechrome.lead(text2, weather)[0] == text2,
          "%r | %r" % (sitechrome.lead(text, help_page)[0][:40], sitechrome.lead(text2, weather)[0][:40]))
    # with no <main>, a course page's region labelled Announcements and a status page's
    # labelled Notifications (today's incidents) went as a site's notice, and a news story's lede about a browser's end
    # went as a notice about the visitor's browser - each the page's first block, with defuddle (the h1 left out)
    ann = ("ANN-ONE Week 3: the seminar moves to room 112 on Thursday. ANN-TWO The first essay is due on 14 October; "
           "submit it through the course page.")
    course = ("<!doctype html><html><head><meta charset='utf-8'><title>HIST 210</title></head><body><div class='top'>"
              "<a href='/'>Home</a></div><h1>HIST 210: River Trade</h1><div role='region' aria-label='Announcements'>"
              "<p>" + ann + "</p></div><div class='content'><h2>About the course</h2><p>" + REPO1 + "</p><p>" + REPO2
              + "</p></div></body></html>")
    inc = ("INC-ONE 09:40 Payments are delayed for some customers in Europe; the team is working on a fix. INC-TWO 08:15 "
           "Logins were slow for twenty minutes and are back to normal.")
    status_page = ("<!doctype html><html><head><meta charset='utf-8'><title>Service status</title></head><body><h1>Service "
                   "status</h1><div role='region' aria-label='Notifications'><p>" + inc + "</p></div><div><h2>Past "
                   "incidents</h2><p>" + REPO1 + "</p><p>" + REPO2 + "</p></div></body></html>")
    text = "\n\n".join([ann, "## About the course", REPO1, REPO2])
    text2 = "\n\n".join([inc, "## Past incidents", REPO1, REPO2])
    check("a region labelled Announcements or Notifications, with no <main>, is the page's",
          sitechrome.lead(text, course)[0] == text and sitechrome.lead(text2, status_page)[0] == text2,
          "%r | %r" % (sitechrome.lead(text, course)[0][:40], sitechrome.lead(text2, status_page)[0][:40]))
    # a status page's incidents in a region labelled Alerts, and a course's own notice in one
    # labelled Notice - with no <main>, the page's first block - are the page's too
    alerts_page = status_page.replace("aria-label='Notifications'", "aria-label='Alerts'")
    note = ("NOTE-ONE The exam of 12 December moves to the Great Hall; bring your student card and a pen. NOTE-TWO The "
            "library closes at six during the exam week.")
    notice_page = course.replace("aria-label='Announcements'><p>" + ann, "aria-label='Notice'><p>" + note)
    text3 = "\n\n".join([note, "## About the course", REPO1, REPO2])
    check("... and one labelled Alerts (a status page's incidents) or Notice (a course's own notice)",
          sitechrome.lead(text2, alerts_page)[0] == text2 and sitechrome.lead(text3, notice_page)[0] == text3,
          "%r | %r" % (sitechrome.lead(text2, alerts_page)[0][:40], sitechrome.lead(text3, notice_page)[0][:40]))
    lede = ("LEDE-TEXT Microsoft ends support for its outdated browser, Internet Explorer, on 15 June; the company asks "
            "businesses still running it to move their old intranet sites to Edge's compatibility mode.")
    news = ("<!doctype html><html><head><meta charset='utf-8'><title>Internet Explorer retires</title></head><body><div "
            "class='headline'>Internet Explorer retires</div><div class='story'>%s<p>" + REPO1 + "</p><h2>What changes "
            "for businesses</h2><p>" + REPO2 + "</p></div></body></html>")
    text = "\n\n".join([lede, REPO1, "## What changes for businesses", REPO2])
    got = [sitechrome.lead(text, news % ("<p>%s</p>" % lede))[0],
           sitechrome.lead(text, news % ("<div class='lede'><p>%s</p></div>" % lede))[0]]
    check("... a news story's lede about a browser's end, before its first heading, is the story's: a paragraph, or a "
          "paragraph's box no banner marks", got == [text, text], "%r" % [g[:30] for g in got])
    # the story's title and lede in a box classed hero-banner - a banner by its class - went as a
    # notice. A box that holds the page's <title> (its longest part, a site's name after "|" left out) is the page's own,
    # as one that holds the h1 is
    hero = ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title></head><body><div class='hero-banner'><div "
            "class='headline'>Internet Explorer retires</div><p>" + lede + "</p></div><div class='story'><p>" + REPO1
            + "</p><h2>What changes for businesses</h2><p>" + REPO2 + "</p></div></body></html>")
    got = [sitechrome.lead(text, hero % title)[0] for title in ("Internet Explorer retires",
                                                                "Internet Explorer retires | Example News")]
    check("... a news story's title and lede in a hero-banner box, which holds the page's <title>, are the story's",
          got == [text, text], "%r" % [g[:30] for g in got])
    closer = ("<!doctype html><html><head><meta charset='utf-8'><title>Forum</title></head><body><div id='top-note'><p>"
              "CLOSE-NOTE You are using an outdated browser; some things may not work.</p><button aria-label='Close'>x"
              "</button></div><div><h1>Topic</h1><p>" + REPO1 + "</p></div></body></html>")
    text = "\n\n".join(["CLOSE-NOTE You are using an outdated browser; some things may not work.", "# Topic", REPO1])
    got, info = sitechrome.lead(text, closer)
    check("... a notice about the visitor's browser that a close control marks as a banner stays too",
          got == text and info["blocks"] == 0, "%s | %r" % (info, got[:40]))
    # the hero's lede went under a <title> worded otherwise - an SEO title, the site's name, one
    # word -, and a story's intro box went in CI's shape for a link whose words say "close"
    text_h = "\n\n".join([lede, REPO1, "## What changes for businesses", REPO2])
    got = [sitechrome.lead(text_h, hero % title)[0] for title in (
        "IE's end: what businesses must do before June | Example News", "Example News", "News")]
    check("... a story's hero whose <title> is worded otherwise - an SEO title, the site's name, one word - is the story's",
          got == [text_h, text_h, text_h], "%r" % [g[:30] for g in got])
    link = "LINK-LEDE Microsoft moves to close the book on its outdated browser"
    more = ("Internet Explorer's last day is 15 June; businesses still running it should move their old intranet sites "
            "to Edge's compatibility mode.")
    intro = ("<!doctype html><html><head><meta charset='utf-8'><title>Internet Explorer retires</title></head><body><div "
             "class='intro'><a href='/ie'>" + link + "</a><span> " + more + "</span></div><div class='story'><p>" + REPO1
             + "</p><h2>What changes for businesses</h2><p>" + REPO2 + "</p></div></body></html>")
    text_i = "\n\n".join(["[%s](/ie) %s" % (link, more), REPO1, "## What changes for businesses", REPO2])
    learn = ("<!doctype html><html><head><meta charset='utf-8'><title>Quickstart | Microsoft Learn</title></head><body>"
             "<div class='unsupported-browser'><p>LEARN-NOTE This browser is no longer supported. Upgrade to Microsoft "
             "Edge to take advantage of the latest features.</p></div><div><h1>Quickstart</h1><p>" + REPO1 + "</p></div>"
             "</body></html>")
    text_n = "\n\n".join(["LEARN-NOTE This browser is no longer supported. Upgrade to Microsoft Edge to take advantage of "
                          "the latest features.", "# Quickstart", REPO1])
    got_i, got_n = sitechrome.lead(text_i, intro), sitechrome.lead(text_n, learn)
    check("... a story's intro box, its link saying \"close\" mid-sentence, is the story's; Microsoft Learn's \"This "
          "browser is no longer supported\" stays", got_i[0] == text_i and got_n[0] == text_n and got_n[1]["blocks"] == 0,
          "%r | %s %r" % (got_i[0][:30], got_n[1], got_n[0][:30]))
    # "addresses the visitor" took a story's "su", "ihren", "на сайте" and "Update:" for the
    # visitor, and a Spanish story's lede in a hero-banner under an SEO title went - the third round to find the kind
    # taking a story's own lede. With no kind left, each story keeps its lede
    stories = ["LEDE-ES Microsoft retira su navegador obsoleto, Internet Explorer, el 15 de junio, y pide a las empresas "
               "migrar.", "LEDE-DE Die Firma stellt ihren veralteten Browser zum Juni ein.",
               "LEDE-RU Microsoft прекратила поддержку устаревшего браузера Internet Explorer, сообщается на сайте "
               "компании.", "LEDE-EN Update: Microsoft ends support for its outdated browser, Internet Explorer."]
    kept = []
    for story in stories:
        page = ("<!doctype html><html><head><meta charset='utf-8'><title>IE: what firms must do before June | Example "
                "News</title></head><body><div class='hero-banner'><div class='headline'>Internet Explorer</div><p>"
                + story + "</p></div><div class='story'><p>" + REPO1 + "</p><h2>More</h2><p>" + REPO2
                + "</p></div></body></html>")
        t = "\n\n".join([story, REPO1, "## More", REPO2])
        kept.append(sitechrome.lead(t, page)[0] == t)
    check("... a story's lede in a hero banner, in Spanish, German, Russian or under an English \"Update:\", is the "
          "story's", all(kept), ascii(kept))
    # a <title> of n unclosed <template>s - the lazy groups of the tag patterns went to the end
    # for each (around() reads the title's template): 32 000 took 56 s, past a read's deadline. tabs' and sitechrome's
    # tags go in one scan
    def titled(n):
        return ("<!doctype html><html><head><title>" + "<template>" * n + "</title></head><body><main><h1>T</h1><p>"
                + REPO1 + "</p></main></body></html>")
    ok, said = linear_time(lambda h: sitechrome.lead("# T\n\n" + REPO1, h), titled, 500)
    check("a <title> of n unclosed <template>s costs the trim of a text's start linear time", ok, said)
    strip = getattr(sitechrome.tabs, "strip_tags", None)
    old_all = re.compile(r"(?s)<!--.*?-->|<(script|style|template)\b.*?</\1\s*>|<[^>]+>")
    old_shown = re.compile(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1\s*>|<[^>]+>")
    samples = ["<p>a</p><script>x</script>b", "<!-- c -->d<!-- e", "<template>t<template>u</template>v",
               "<scripts>w</scripts>", "<style>s<script>q</style>r", "<>x<a", "<a<b>c", "<!--->x-->y",
               "<SCRIPT>k</SCRIPT>", "<script>a</script >b", "<template>p</template>q<!--r", "<style>a</script>b"]
    same = strip is not None and all(strip(x) == old_all.sub(" ", x) and strip(x, ("script", "style"))
                                     == old_shown.sub(" ", x) for x in samples)
    lin = [linear_time(strip, lambda n, s=s: "<p>x</p>" + s * n, 1000) if strip else (False, "no strip_tags")
           for s in ("<template>", "<script>", "<style>", "<!--")]
    check("... the tag patterns are one scan (tabs.strip_tags): what they leave is the old patterns', and n unclosed "
          "<template>, <script>, <style> or comments take linear time", same and all(ok for ok, _ in lin),
          " | ".join(s for _, s in lin))
NAV = "<nav><ul>" + "".join("<li><a href='/section/%d'>Section %d of the guide</a></li>" % (i, i)
                            for i in range(60)) + "</ul></nav>"
HTML = ("<!doctype html><html><head><meta charset='utf-8'><title>Guide</title></head><body>" + NAV +
        "<main><article><h1>Guide</h1><p>ART-INTRO " + EN * 6 + "</p><h2>Details</h2><p>ART-DETAILS " + EN * 6 +
        "</p></article>"
        "<aside class='sidebar'><h3>Note</h3><p>ASIDE-PARA The sidebar holds a whole paragraph of real advice that a "
        "main-content extractor throws away, although the reader of this guide needs it to set things up "
        "correctly on the first try.</p><pre><code>ASIDE_CODE = configure(retries=3, timeout=20)\nrun(ASIDE_CODE)"
        "</code></pre></aside></main>"
        "<footer><p>We use cookies to improve your experience. By using this site you accept our cookie policy."
        "</p><p>&copy; 2026 Example Inc. All rights reserved.</p></footer></body></html>").encode("utf-8")
# defuddle drops any element whose id or class holds a clutter word ("next-" among them),
# an inline link inside a sentence too; the WHATWG specs give every term's link such an id
SPEC = ("<!doctype html><html><head><meta charset='utf-8'><title>Tokenizer</title></head><body><main><article>"
        "<h1>Tokenizer</h1>" + "".join(
            "<h2>State %d</h2><p>SPEC-%d " % (i, i) + EN * 3 + "Consume the <a href='#next-input-character' "
            "id='state-%d:next-input-character'>next input character</a> and <dfn id='next-step-%d'>step on</dfn>.</p>"
            % (i, i) for i in range(6)) +
        "<section id='next-steps'><h2>Afterwards</h2><p>NEXT-SECTION-PARA When the tokenizer reaches the end "
        "of the input it emits an end-of-file token, the tree builder closes every element still open, and "
        "the document is complete; scripts that were deferred run only after this point.</p></section>"
        "<p>A note<a href='#fn:1' id='fnref:1'>1</a> at the end. " + EN * 2 + "</p>"
        "<ol><li id='fn:1'>NOTE-TEXT the footnote itself. <a href='#fnref:1'>↩</a></li></ol>"
        "</article></main></body></html>").encode("utf-8")
# SQLite's syntax diagrams are inline SVG, which defuddle passes through as markup (13.6 KB
# of path data, a third of lang_with.html's text); an SVG in a code block is an example and stays
DIAGRAM = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 80'>" + "".join(
    "<path d='M%d 10 L%d 40 L%d 70' style='stroke-width:2.16;stroke:rgb(0,0,0);'></path>" % (i, i + 5, i + 9)
    for i in range(0, 600, 12)) + "".join("<text x='%d' y='30'>%s</text>" % (40 * i, w) for i, w in enumerate(
        ("WITH", "RECURSIVE", "cte-table-name", "AS", "(", "select-stmt", ")"))) + "</svg>")
SVGPAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>WITH</title></head><body><main><article>"
           "<h1>The WITH clause</h1><p>SVG-INTRO " + EN * 3 + "</p><p><b>with-clause:</b></p>" + DIAGRAM +
           "<p>SVG-AFTER " + EN * 3 + "</p><pre><code>&lt;svg viewBox=\"0 0 10 10\"&gt;&lt;circle r=\"4\"/&gt;"
           "&lt;/svg&gt; SVG-EXAMPLE</code></pre></article></main></body></html>").encode("utf-8")
# page.md was swapped for the text whenever it had fewer characters, and a text's absolute
# links (defuddle writes them so) outgrow page.md's relative ones: the menus and links were lost
LINKY = ("<!doctype html><html><head><meta charset='utf-8'><title>Linky</title></head><body><nav><ul>" + "".join(
    "<li><a href='/n/%d'>NAV-ITEM %d</a></li>" % (i, i) for i in range(8)) + "</ul></nav><main><article><h1>Linky</h1>"
         + "".join("<p>LINKY-%d %s <a href='/docs/reference/section/%d/subsection/details'>see %d</a>.</p>" % (i, EN, i, i)
                   for i in range(60)) + "</article></main></body></html>").encode("utf-8")
# a hidden panel too long for the text, beside little else: its marker came back from page.md with nothing under it,
# and its words, counted as the page's alone, made the whole text a fragment (32 %)
TABS_LONG = ("<!doctype html><html><head><meta charset='utf-8'><title>Plans</title></head><body><main><article>"
             "<h1>Plans</h1><p>LONG-INTRO " + " ".join([EN] * 4) + "</p><div role='tablist'>"
             "<button role='tab' aria-selected='true' aria-controls='q1'>Free Plan</button>"
             "<button role='tab' aria-selected='false' aria-controls='q2'>Developer Plan</button>"
             "<button role='tab' aria-selected='false' aria-controls='q3'>Batch Plan</button></div>"
             "<div role='tabpanel' id='q1'><p>LONG-FREE " + " ".join([EN] * 3) + "</p></div>"
             "<div role='tabpanel' id='q2' hidden><p>LONG-DEV " + " ".join([EN] * 45) + "</p></div>"
             "<p>LONG-OUTRO " + " ".join([EN] * 3) + "</p></article></main></body></html>").encode("utf-8")
# a price table whose header spans columns, inside the article (japanrailpass.net's)
PRICES = ("<!doctype html><html><head><meta charset='utf-8'><title>Prices</title></head><body>" + NAV +
          "<main><article><h1>Types and prices</h1><p>PRICES-INTRO " + EN * 3 + "</p><h2>JAPAN RAIL PASS prices</h2>"
          "<p>Prices of Exchange Orders</p>" + JR_HTML + "<p>" + JR_NOTE + "</p><p>PRICES-END " + EN * 2 + "</p>"
          "</article></main></body></html>").encode("utf-8")
# a results table whose names are words beside a picture, in classes that hide them at some widths alone: formula1.com's
# `<span class="max-lg:hidden">Kimi</span> <span class="max-md:hidden">Antonelli</span><span class="md:hidden">ANT</span>`
# beside the driver's picture, the team's name beside its logo in one span. defuddle dropped every `x:hidden` element and
# put the picture alone in a span's place: each row kept two pictures and no name, and the block rule put page.md's copy
# of the table beside it
F1_ROWS = (("Kimi", "Antonelli", "ANT", "Mercedes", "1:23:58.209"), ("George", "Russell", "RUS", "Mercedes", "+31.476s"),
           ("Oscar", "Piastri", "PIA", "McLaren", "+33.017s"), ("Max", "Verstappen", "VER", "Red Bull Racing", "+34.254s"),
           ("Lando", "Norris", "NOR", "McLaren", "+39.131s"), ("Lewis", "Hamilton", "HAM", "Ferrari", "+57.518s"))
F1 = ("<!doctype html><html><head><meta charset='utf-8'><title>Race result</title></head><body>" + NAV +
      "<main><h1>QATAR GRAND PRIX 2026 - RACE RESULT</h1><p>F1-INTRO " + EN * 2 + "</p><table><thead><tr><th>Pos.</th>"
      "<th>Driver</th><th>Team</th><th>Time</th></tr></thead><tbody>"
      + "".join("<tr><td>%d</td><td><span class='flex gap-px-10 after:block'><span class='photo'><img src='/d%d.webp' "
                "alt=''></span><span><span class='max-lg:hidden'>%s</span> <span class='max-md:hidden'>%s</span>"
                "<span class='md:hidden'>%s</span></span></span></td><td><span class='inline-flex'><span class='crest'>"
                "<img src='/t%d.webp' alt=''></span>%s</span></td><td>%s</td></tr>" % (i + 1, i, a, b, c, i, d, e)
                for i, (a, b, c, d, e) in enumerate(F1_ROWS))
      + "</tbody></table><p>F1-END " + EN * 2 + "</p></main></body></html>")
# a page that writes a block twice, for a phone and for a desktop: X's top bar (`sm:hidden`, its log-in links
# `lg:hidden`) beside the desktop's, Cumhuriyet's subtitle `lg:hidden` beside `hidden lg:block`. Taking every
# conditional class out gave both to defuddle, and the text held them twice: what a desktop hides stays hidden
TWICE_BAR = "<h2>TWICE-BAR Post</h2><div class='lg:hidden'><a href='/i/login'>Log in</a> <a href='/i/signup'>Sign up</a></div>"
TWICE = ("<!doctype html><html><head><meta charset='utf-8'><title>Jack on X</title></head><body><main>"
         "<div class='sm:hidden flex'>" + TWICE_BAR + "</div><div class='flex'>" + TWICE_BAR + "</div><article>"
         "<h1>Jack's first post</h1><h2 class='text-xl lg:hidden'>TWICE-SUB The subtitle a phone shows under the "
         "picture of the street.</h2><h2 class='hidden lg:block'>TWICE-SUB The subtitle a phone shows under the picture "
         "of the street.</h2><p>TWICE-BODY " + EN * 4 + "</p><p>" + EN * 4 + "</p></article></main></body></html>")
# a page's <noscript> notes that it needs JavaScript, which a browser with scripts never shows: NVIDIA's sentence was in
# the text of a whole page; a lazy picture's fallback in a <noscript> is the page's
NOSCRIPT_NVIDIA = ("This site requires Javascript in order to view all its content. Please enable Javascript in order "
                   "to access all the functionality of this web site.")
NOSCRIPT_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Plans</title></head><body><main><article>"
                 "<h1>Membership plans</h1><noscript>" + NOSCRIPT_NVIDIA + "</noscript><p>NOSCRIPT-INTRO " + EN * 3 +
                 "</p><noscript><p>このサイトを正しく表示するには、JavaScriptを有効にしてください。</p></noscript>"
                 "<p>NOSCRIPT-BODY " + EN * 3 + "</p><noscript><img src='/plan.png' alt='NOSCRIPT-PICTURE'></noscript>"
                 "<p>NOSCRIPT-END " + EN * 2 + "</p></article></main></body></html>")
# a site's own Markdown that is its whole page converted, menus first: cms.law's 399 lines before its title;
# and one whose menus stand after a paragraph of its own, which keeps them
SITE_MD_MENUS = "\n\n".join(["[Skip to Main content](#main-content)", "## Main Navigation", "Germany EN", "Subscribe",
                             "Search", "- Expertise\n- [People](https://example.org/people)\n- Offices\n- Insights",
                             "### Sectors [View all Sectors](https://example.org/sectors)",
                             "- [Banking](https://example.org/b)\n- [Energy](https://example.org/e)",
                             "## Select your region", "\n".join("- [Region %d](https://example.org/region-%d)" % (i, i)
                                                                for i in range(40)),
                             "## Site search", "### Recently searched"])
SITE_MD_BODY = ("# Numbers and Figures\n\nSITE-MD-BODY What has happened so far, expressed in numbers: the fines, their "
                "sum and the sectors they fell on, year by year since the regulation applies, country by country.\n\n"
                "## The largest fines\n\nSITE-MD-MORE " + EN * 6 + "\n")
SITE_MD = "---\ntitle: Numbers and  Figures\n---\n\n" + SITE_MD_MENUS + "\n\n" + SITE_MD_BODY
SITE_MD_OWN = ("---\ntitle: Numbers and Figures\n---\n\nSITE-MD-LEAD " + EN + "\n\n" + SITE_MD_MENUS + "\n\n"
               + SITE_MD_BODY)
# the page's question in an h1 outside its main part, as Wanderlog's: the extractor's text leaves it out;
# and a page whose text holds its headline
QUESTION_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Where to stay in the old town? - Example "
                 "Travel</title></head><body><div class='hero'><h1><div>Where to stay in the old town?</div></h1></div>"
                 "<main><div class='answers'><p>QUESTION-BODY " + EN * 4 + "</p><p>" + EN * 4 + "</p><p>" + EN * 4
                 + "</p></div></main></body></html>")
HEADLINE_PAGE = ("<!doctype html><html><head><meta charset='utf-8'><title>Night trains return to the valley line - The "
                 "Daily Example</title></head><body><header><a href='/'>The Daily Example</a></header><main><article>"
                 "<h1>Night trains return to the valley line</h1><p>HEADLINE-BODY " + EN * 4 + "</p><p>" + EN * 4
                 + "</p></article></main></body></html>")
s = serve({"/guide": (200, {"Content-Type": "text/html; charset=utf-8"}, HTML),
           "/banner": (200, {"Content-Type": "text/html; charset=utf-8"}, BANNER_PAGE.encode("utf-8")),
           "/site-md": (200, {"Content-Type": "text/markdown; charset=utf-8"}, SITE_MD.encode("utf-8")),
           "/site-md-own": (200, {"Content-Type": "text/markdown; charset=utf-8"}, SITE_MD_OWN.encode("utf-8")),
           "/noscript": (200, {"Content-Type": "text/html; charset=utf-8"}, NOSCRIPT_PAGE.encode("utf-8")),
           "/casefold": (200, {"Content-Type": "text/html; charset=utf-8"}, (
               "<!doctype html><html><head><meta charset='utf-8'><title>An article</title></head><body><h1>An article"
               "</h1><noscript><p>Please enable JavaScript to view this page.</p></scr" + chr(0x131) + "pt></noscript><p>"
               "CASEFOLD-BODY " + EN * 3 + "</p><p>" + EN * 3 + "</p></body></html>").encode("utf-8")),
           "/prices": (200, {"Content-Type": "text/html; charset=utf-8"}, PRICES),
           "/race-result": (200, {"Content-Type": "text/html; charset=utf-8"}, F1.encode("utf-8")),
           "/twice": (200, {"Content-Type": "text/html; charset=utf-8"}, TWICE.encode("utf-8")),
           "/files": (200, {"Content-Type": "text/html; charset=utf-8"}, FILES.encode("utf-8")),
           "/tabs-long": (200, {"Content-Type": "text/html; charset=utf-8"}, TABS_LONG),
           "/spec": (200, {"Content-Type": "text/html; charset=utf-8"}, SPEC),
           "/svg": (200, {"Content-Type": "text/html; charset=utf-8"}, SVGPAGE),
           "/linky": (200, {"Content-Type": "text/html; charset=utf-8"}, LINKY),
           "/chrome-flash": (200, {"Content-Type": "text/html; charset=utf-8"}, CHROME_FLASH.encode("utf-8")),
           "/chrome-search": (200, {"Content-Type": "text/html; charset=utf-8"}, CHROME_SEARCH.encode("utf-8")),
           "/chrome-article": (200, {"Content-Type": "text/html; charset=utf-8"}, CHROME_ARTICLE.encode("utf-8")),
           "/code": (200, {"Content-Type": "text/html; charset=utf-8"}, CODE_PAGE.encode("utf-8")),
           "/cards": (200, {"Content-Type": "text/html; charset=utf-8"}, CARDS_PAGE.encode("utf-8")),
           "/question": (200, {"Content-Type": "text/html; charset=utf-8"}, QUESTION_PAGE.encode("utf-8")),
           "/accents": (200, {"Content-Type": "text/html; charset=utf-8"}, ACCENTS_PAGE.encode("utf-8")),
           "/headline": (200, {"Content-Type": "text/html; charset=utf-8"}, HEADLINE_PAGE.encode("utf-8")),
           "/tabs": (200, {"Content-Type": "text/html; charset=utf-8"}, TABS.encode("utf-8"))})
try:
    # a read of a page with tabs: whatever extractor wins, the markers stand where the page has them
    r = run_read(s.url("/tabs"), env={"READ_PAGE_SKIP": "browser"})
    body, page = r.file("content.md"), r.file("page.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    check("a read: the tab set's markers in content.md, the shown tab's text after its marker, the hidden "
          "tab's text after its own",
          0 <= body.find("[tab · shown · Free Plan Limits]") < body.find("FREE-PANEL")
          < body.find("[tab · hidden, but extracted · Developer Plan Limits]") < body.find("DEV-PANEL"),
          "%s: %s" % (eng, [ln[:60] for ln in body.split("\n") if "[tab" in ln or "PANEL" in ln][:6]))
    check("a read: a tab the page does not hold is named, not extracted",
          "[tab · loads on click, not extracted · Batch Limits]" in body
          and body.find("[tab · loads on click, not extracted · Developer Plan Limits]") > body.find("TABLE-ROW-5"),
          "%s: %s" % (eng, [ln[:70] for ln in body.split("\n") if "click" in ln][:3]))
    check("a read: a closed section and a collapsed accordion are marked, their text after them; a select names "
          "its choice",
          0 <= body.find("[section · hidden, but extracted · Specifications]") < body.find("SPEC-PARA")
          and 0 <= body.find("[section · hidden, but extracted · How do I pay?]") < body.find("FAQ-PARA")
          and "[select · chosen: EU · also US, APAC · Region]" in body,
          "%s: %s" % (eng, [ln[:70] for ln in body.split("\n") if "[section" in ln or "[select" in ln][:3]))
    m_long = re.search(r"too long for here: page\.md from line (\d+) · Go\]", body)
    check("a read: a hidden panel too long for the text names the line of page.md where it is, and is not "
          "put back by the block rule",
          m_long is not None and "GO-CODE" not in body
          and "[tab · hidden, but extracted · Go]" in page.split("\n")[int(m_long.group(1)) - 1],
          "%s: %s" % (eng, [ln[:90] for ln in body.split("\n") if "· Go]" in ln][:1]))
    check("a read: the manifest counts them", ((r.manifest.get("signals") or {}).get("tabs") or {}).get("tabs") == 3,
          str((r.manifest.get("signals") or {}).get("tabs")))
    r = run_read(s.url("/tabs-long"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    dev = [ln for ln in body.split("\n") if "· Developer Plan]" in ln]
    check("a hidden panel too long for the text: one marker of it in content.md, the one that says where it is - no "
          "copy of page.md's beside the text before it",
          len(dev) == 1 and "too long for here" in dev[0] and "LONG-DEV" not in body, str([x[:70] for x in dev]))
    sig = r.manifest.get("signals") or {}
    check("... and its words count as the text's: no fragment, the answer is content.md",
          not sig.get("fragment") and "maybe a fragment" not in r.text.split("\n")[0]
          and "── content.md: from line 1 of " in r.text,
          "cover %s; %s" % ((r.manifest.get("content") or {}).get("cover"), r.text.split("\n")[0][:90]))
    r = run_read(s.url("/spec"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    if eng != "defuddle":
        check.skip("a link named next-... keeps its words", "not defuddle's text (%s)" % eng)
    else:
        check("a link or term named next-... keeps its words (WHATWG specs lost them 81 times a chapter)",
              body.count("next input character") == 6 and body.count("step on") == 6 and "Consume the:" not in body,
              "%d links, %d terms: %s" % (body.count("next input character"), body.count("step on"),
                                          [ln[:70] for ln in body.split("\n") if "Consume" in ln][:2]))
        check("a section named next-... is back by the block rule, and a footnote is still one",
              "NEXT-SECTION-PARA" in body and "NOTE-TEXT" in body, eng)
    r = run_read(s.url("/svg"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    check("an inline SVG diagram is one line of its labels, not path data; a code block's SVG stays",
          "<path" not in body and "stroke-width" not in body and "SVG-AFTER" in body and "SVG-EXAMPLE" in body
          and ("[diagram: WITH RECURSIVE cte-table-name AS ( select-stmt )]" in body or eng != "defuddle")
          and ("<svg" in body or eng != "defuddle"),
          "%s: %s" % (eng, [ln[:90] for ln in body.split("\n") if "diagram" in ln or "<svg" in ln or "path" in ln][:3]))
    r = run_read(s.url("/prices"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    check("a read of a price table whose header spans columns: each price once in content.md, as a Markdown "
          "table, no HTML (defuddle kept it as HTML and the block rule put page.md's rows beside it)",
          body.count("70,000 YEN") == 1 and body.count("110,000 YEN") == 1 and "<table" not in body
          and "PRICES-NOTE" in body, "%s: %d, %d, html %s | %s" % (
              eng, body.count("70,000 YEN"), body.count("110,000 YEN"), "<table" in body,
              [ln[:60] for ln in body.split("\n") if "YEN" in ln][:4]))
    r = run_read(s.url("/race-result"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    rows_named = [ln for ln in body.split("\n") if ln.startswith("| ") and "Antonelli" in ln]
    if eng != "defuddle":
        check.skip("a results table names each driver and team once", "not defuddle's text (%s)" % eng)
    else:
        check("a results table whose names hide at some widths (`max-lg:hidden`) beside a picture in one span: "
              "each row names its driver and team, the table once",
              len(rows_named) == 1 and "Kimi Antonelli" in rows_named[0] and "Mercedes" in rows_named[0]
              and all("%s %s" % (a, b) in body and d in body for a, b, _c, d, _e in F1_ROWS)
              and body.count("Pos.") == 1,
              "%s: %d tables, %s" % (eng, body.count("Pos."), [ln[:100] for ln in body.split("\n") if "d0.webp" in ln]))
    # a desktop's view: a class that hides at its width stays (`sm:`, `md:`, `lg:`, `xl:`, `max-2xl:` - every condition
    # one a desktop meets), any other goes - a phone's width, 2xl, a state, print, a colour scheme
    toks = ["sm:hidden", "md:hidden", "lg:hidden", "xl:hidden", "2xl:hidden", "max-sm:hidden", "max-md:hidden",
            "max-lg:hidden", "max-xl:hidden", "max-2xl:hidden", "print:hidden", "dark:hidden", "group-hover:hidden",
            "md:dark:hidden", "lg:max-xl:hidden", "sm:md:hidden", "md:before:hidden", "MD:Hidden", "lg:invisible", "flex"]
    left = re.search(r"class='([^']*)'", tabs.variants_shown("<div class='%s'><p>x</p></div>" % " ".join(toks))
                     ).group(1).split()
    leaf = tabs.variants_shown("<td><span class='max-lg:hidden'>Kimi</span> <span class='md:hidden'>ANT</span></td>")
    check("what a desktop hides stays hidden: `sm:`, `md:`, `lg:`, `xl:` and `max-2xl:hidden` stay in a block's "
          "class, a phone's width, 2xl, a state, print and a colour scheme go; a name's short form of two words at most "
          "is shown, as page.md has it",
          left == ["sm:hidden", "md:hidden", "lg:hidden", "xl:hidden", "max-2xl:hidden", "sm:md:hidden",
                   "md:before:hidden", "MD:Hidden", "lg:invisible", "flex"] and ":hidden" not in leaf, "%s | %s" % (
              left, leaf))
    r = run_read(s.url("/twice"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md") or ""
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    if eng != "defuddle":
        check.skip("a block a page writes for a phone and for a desktop is in the text once",
                   "not defuddle's text (%s): the others read no class" % eng)
    else:
        check("a block a page writes for a phone and for a desktop is in defuddle's text once - a top bar, a "
              "subtitle", body.count("TWICE-SUB") == 1 and body.count("TWICE-BAR") <= 1 and body.count("Sign up") <= 1
              and "TWICE-BODY" in body, "%s: sub %d, bar %d, sign up %d" % (
                  eng, body.count("TWICE-SUB"), body.count("TWICE-BAR"), body.count("Sign up")))
    r = run_read(s.url("/files"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    a, b, c, d = (body.find("[section · hidden, but extracted · Historische Daten]"), body.find("VPI_1977_bis_2025.ods"),
                  body.find("3_HVPI_2015.ods"), body.find("FILES-AFTER"))
    check("a read: a collapsed section's two .ods links are in content.md under its marker, once each (the text "
          "had its heading with nothing under it)", 0 <= a < b < c < d and body.count("3_HVPI_2015.ods") == 1
          and body.count("VPI_1977_bis_2025.ods") == 1, "%s: %s | %s" % (
              eng, (a, b, c, d), [ln[:70] for ln in body.split("\n") if "Historische" in ln or ".ods" in ln][:4]))
    # whatever extractor wins, the text is the page's from its first block, and page.md keeps the whole page
    for path, first, gone in (("/chrome-flash", "", ("{{ message }}",)),
                              ("/chrome-search", "CHROME-FIRST", ("SEARCH-HINT",))):
        r = run_read(s.url(path), env={"READ_PAGE_SKIP": "browser"})
        body, page = r.file("content.md"), r.file("page.md")
        eng = str((r.manifest.get("content") or {}).get("engine") or "")
        if eng.split(":")[0] in ("full", "crude"):
            check.skip("a read of %s: the site's chrome before the text goes" % path, "no extractor here (%s)" % eng)
            continue
        lead = [b for b in blockrule.blocks(body) if not b.startswith("#")][:1]
        if not first:
            # a template's words go, a hidden notice's stay: the page's own, whatever hides it
            check("a read of %s: the template's words are in no line of content.md, the hidden notice's are; "
                  "page.md keeps the notice" % path, "{{ message }}" not in body and "HIDDEN-NOTICE" in body
                  and "REPO-FIRST" in body and "HIDDEN-NOTICE" in page, "%s: %r" % (eng, body[:80]))
            continue
        check("a read of %s: content.md's first paragraph is the page's own, the chrome before it is not in the "
              "text; page.md keeps it, the header counts it outside the text" % path,
              lead and lead[0].startswith(first) and not any(g in body for g in gone) and all(g in page for g in gone)
              and any(str(t).startswith("chrome:-") for t in (r.manifest.get("chain") or {}).get("tried") or [])
              and ((r.manifest.get("content") or {}).get("outside") or 0) >= len(gone[0]),
              "%s: %r | %s" % (eng, body[:80], (r.manifest.get("chain") or {}).get("tried")))
    r = run_read(s.url("/code"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    if eng.split(":")[0] in ("full", "crude"):
        check.skip("a read: content.md's code is the page's <pre>", "no extractor here (%s)" % eng)
    else:
        got = code_blocks(body)
        check("a read: every <pre> of the page is a code block of content.md, its lines as the page has them - "
              "the indent, a diagram's first line, a Makefile's tabs", all(p in got for p in PRES),
              "%s: %r" % (eng, [p for p in PRES if p not in got][:2]))
    r = run_read(s.url("/cards"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    held = [c for c in CARDS if re.search(r"(?m)^#+ %s$" % c[0], body)]
    if eng.split(":")[0] in ("full", "crude") or not held:
        # trafilatura - 2.0, a Python 3.9's, and 2.2 alike - drops this page's cards whole, their headings too: no
        # heading is left empty, so this read is checked where defuddle reads it alone (the rule's own checks above
        # run everywhere)
        check.skip("a read: each price card's lines under its heading",
                   "no extractor here (%s)" % eng if held else
                   "trafilatura drops these cards whole, headings too: checked where defuddle reads (%s)" % eng)
    else:
        check("a read: each card whose heading content.md holds has its memory and price under it, once",
              all(under(body, n, ram) and under(body, n, price.split("$")[-1]) and body.count(ram) == 1
                  for n, ram, price in held), "%s: %d held | %r" % (eng, len(held), body[:300]))
    r = run_read(s.url("/chrome-article"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md")
    check("a read: an article's standfirst in a header that holds its h1 is kept, before the body",
          0 <= body.find("STANDFIRST") < body.find("POST-BODY"), "%r" % body[:120])
    for skip in ("browser", "browser,defuddle"):
        # the block rule put the banner back first from page.md, which an HTTP read makes of the whole HTML; trafilatura
        # keeps it where defuddle drops it
        r = run_read(s.url("/banner"), env={"READ_PAGE_SKIP": skip})
        body = r.file("content.md")
        eng = str((r.manifest.get("content") or {}).get("engine") or "")
        if eng.split(":")[0] in ("full", "crude"):
            check.skip("a read (%s off): the browser notice is not first" % skip, "no extractor here (%s)" % eng)
            continue
        tried = [str(t) for t in (r.manifest.get("chain") or {}).get("tried") or []]
        check("a read (%s off): the notice about the visitor's browser stays in content.md, the trim takes none of "
              "it; the article, its hidden tab and its closed details are there" % skip, "BANNER-TEXT" in body
              and all(w in body for w in ("REPO-FIRST", "PANEL-TWO", "DETAILS-TEXT", "REPO-SECOND"))
              and not any(t.startswith("chrome:") for t in tried), "%s %s: %r" % (eng, tried, body[:120]))
    r = run_read(s.url("/site-md"), env={"READ_PAGE_SKIP": "browser"})
    body, page = r.file("content.md"), r.file("page.md")
    check("a site's Markdown that is its whole page converted begins at its title's heading; page.md keeps the "
          "menus, and the header counts them outside the text",
          body.startswith("---\ntitle: Numbers and  Figures\n---\n\n# Numbers and Figures")
          and "Main Navigation" not in body and "SITE-MD-MORE" in body and "Main Navigation" in page
          and "outside the text" in r.text and "server:markdown" in r.text.split("\n")[0],
          "%r | %s" % (body[:90], r.text.split("\n")[:3]))
    # the heading's regex backtracked cubically on a line of long spaces (3.2 KB: a 30 s read);
    # markdown_menus reads a heading line by answer.heading_of, the one linear parser
    def spaced(n):
        return ("---\ntitle: Report\n---\n\n# a" + " " * n + "x\n\n" + SITE_MD_MENUS + "\n\n## Report ##\n\n"
                + EN * 20)
    ok, said = linear_time(readpage.markdown_menus, spaced, 1200)
    cut, cut_info = readpage.markdown_menus(spaced(1200))
    check("... a heading line of long spaces is read in linear time, and the title's heading with its closing #s "
          "is where the text starts", ok and cut_info["blocks"] > 0 and "\n## Report ##" in cut
          and "# a " not in cut, "%s, %s" % (said, cut_info))

    # a padded title in a site's front matter: `^title:[ \t]*(.*?)[ \t]*$` backtracked over the spaces - 32 000 took
    # 2.2 s, three times a read of a site's Markdown: text_page twice, markdown_menus once
    def padded(n):
        return "---\ntitle: a" + " " * n + "x\n---\n# Report\n\nText.\n"
    ok, said = linear_time(lambda s: (readpage.front_matter(s), readpage.text_page(s), readpage.markdown_menus(s)),
                           padded, 2000)
    fm = readpage.front_matter
    check("a front matter's title line of long spaces is read in linear time, and a title is the line's whole "
          "value, its quotes and a CRLF's CR off", ok and fm(padded(8))[0] == "a" + " " * 8 + "x"
          and fm("---\r\ntitle:  \"Numbers and  Figures\"  \r\nlang: en\r\n---\r\n# N\r\n")[0] == "Numbers and  Figures"
          and fm("---\nname: x\nsubtitle: y\n---\n# N\n")[0] == "", said)
    r = run_read(s.url("/site-md-own"), env={"READ_PAGE_SKIP": "browser"})
    check("... a site's Markdown with a paragraph of its own before the menus is left as it came",
          r.file("content.md").startswith("---\ntitle: Numbers and Figures\n---\n\nSITE-MD-LEAD")
          and "Main Navigation" in r.file("content.md"), repr(r.file("content.md")[:90]))
    r = run_read(s.url("/noscript"), env={"READ_PAGE_SKIP": "browser"})
    body, page = r.file("content.md"), r.file("page.md")
    both = body + page
    check("a read: a <noscript> note that the site needs JavaScript is in neither file, in English or Japanese; "
          "the article is whole", "requires Javascript" not in both and "JavaScriptを有効" not in both
          and all(w in body for w in ("NOSCRIPT-INTRO", "NOSCRIPT-BODY", "NOSCRIPT-END")),
          "%r" % [ln for ln in both.split("\n") if "avaScript" in ln][:2])
    r2 = run_read(s.url("/noscript"), "--alternate", env={"READ_PAGE_SKIP": "browser"})
    cands = r2.file("content.md") + r2.file("page.md")
    check("... nor in --alternate's text, every extractor's longest", "requires Javascript" not in cands,
          "%r" % [ln for ln in cands.split("\n") if "avaScript" in ln][:2])
    pic = "<p>a</p><noscript><img src='/plan.png' alt='Plan'></noscript>"
    long_ns = "<noscript><p>JavaScript " + "is a language a fallback page explains at length. " * 9 + "</p></noscript>"
    notes = getattr(readpage, "noscript_note_texts", lambda h: None)
    # bsky.app's profile page: its noscript holds the profile itself beside "Enable JavaScript to use Bluesky"
    profile = ("<noscript><h1>Profile</h1><p>Jay</p><p>jay.example.team</p><p>Founder and chief officer of an example "
               "network, working on a client and its feeds</p><p>Enable JavaScript to use Example.</p></noscript>")
    check("... a <noscript> picture (a lazy picture's fallback), a long one, and one that holds the page's own words "
          "beside the sentence (bsky.app's profile) are no notes", notes(pic) == [] and notes(long_ns) == []
          and notes(profile) == [] and len(notes("<noscript>Enable JavaScript.</noscript>x") or []) == 1
          and len(notes("<noscript>To play this video you need to enable JavaScript in your browser. This video can "
                        "not be played</noscript>y") or []) == 1, "")
    # a chart's fallback: "This interactive chart requires JavaScript. The figures:" and a table of them - the page's
    # own figures, in page.md and wherever an extractor kept them
    chart = ("<noscript><p>This interactive chart requires JavaScript. The figures:</p><table><tr><th>Year</th><th>Rate"
             "</th></tr><tr><td>2023</td><td>4.1%</td></tr><tr><td>2025</td><td>5.2%</td></tr></table></noscript>")
    figures = "<noscript><p>This chart needs JavaScript. In 2025 the rate was 5.2 per cent.</p></noscript>"
    chart_page = ("<!doctype html><html><head><title>Rates</title></head><body><main><h1>Unemployment</h1><p>INTRO "
                  + EN * 3 + "</p>" + chart + "<p>AFTER " + EN * 3 + "</p></main></body></html>")
    md = engines.html2text_full(chart_page) if importlib.util.find_spec("html2text") else ""
    kept = getattr(readpage, "noscript_notes", lambda t, h: (None, None))(md, chart_page)[0] if md else ""
    check("a <noscript> fallback with the page's figures - a table of them, or a sentence - is no note: it stays",
          notes(chart + "x") == [] and notes(figures + "y") == [] and (not md or "5.2%" in kept),
          "page.md kept the table: %s" % (not md or "5.2%" in (kept or "")))
    note = "<noscript>JavaScript is needed.</noscript>"

    def unclosed(n):
        return "<p>" + EN + "</p>" + note + "<noscript><span>x</span>" * n + "<p>" + EN + "</p>"
    ok, said = linear_time(notes, unclosed, 1000)
    check("... the <noscript> tags are paired in one pass: n never closed take linear time (a lazy group scanned to "
          "the page's end for each)", ok and notes(unclosed(4000)) == ["JavaScript is needed."], said)
    # a <noscript> of <style> or <script> tags never closed: `<(style|script)\b.*?</\1\s*>` scanned to the inside's end
    # for each - 8 000 took 1.3 s, once a read
    lin = [linear_time(notes, lambda n, tag=tag: "<p>x</p><noscript>" + ("<%s>" % tag) * n + "</noscript>", 1000)
           for tag in ("style", "script")]
    check("one <noscript> of n <style> or <script> tags never closed is read in linear time",
          all(ok for ok, _ in lin), " | ".join(said for _, said in lin))

    def flat(texts):
        return [" ".join(x.split()) for x in texts or []]
    # its code goes before the note is read: each <style> or <script> to the first closing of its name after it, one
    # never closed left as it is, as the pattern did
    check("... a <noscript>'s code goes before its note is read, each to the first closing of its name; one never "
          "closed stays as it came", flat(notes("<noscript><script>var s = 'JavaScript';</script><style>p{x:1}</style>"
                                                 "Please enable JavaScript to view the comments.</noscript>"))
          == ["Please enable JavaScript to view the comments."]
          and flat(notes("<noscript><style>a{}<script>var x;</SCRIPT >Enable JavaScript.</noscript>"))
          == ["a{} Enable JavaScript."]
          and flat(notes("<noscript><script>x</style>y</script>Turn on JavaScript.</noscript>"))
          == ["Turn on JavaScript."], "")
    # Python's IGNORECASE folds U+017F to s and U+0131, U+0130 to i, so such a tag
    # matched one of the code's and then was no name of its: KeyError, a read `error`. A tag's name is case-insensitive
    # in ASCII alone, as a browser reads it - those are no code's tags. The letters are made here, and the check prints
    # in ASCII: a GBK console has none of them
    long_s, dotless_i, dotted_i = chr(0x17F), chr(0x131), chr(0x130)
    fold = getattr(readpage, "_noscript_code_out", lambda x: None)
    cases = [("<%scr%spt>x</%scr%spt>" % (long_s, "i", long_s, "i"),) * 2,
             ("<script>a</scr%spt>" % dotless_i,) * 2,
             ("<style>c</style><scr%spt>d" % dotless_i, " <scr%spt>d" % dotless_i),
             ("<SCR%sPT>e</SCR%sPT>" % (dotted_i, dotted_i),) * 2]
    got = []
    for inner, _want in cases:
        try:
            got.append(fold(inner))
        except Exception as e:                                      # noqa: BLE001
            got.append("raises %s: %s" % (type(e).__name__, e))
    check("a tag name Python's case folding maps to ASCII (U+017F, U+0131, U+0130) is no <script> or <style>: "
          "it stays, and a closed ASCII one goes", got == [want for _inner, want in cases], ascii(got))
    r = run_read(s.url("/casefold"), env={"READ_PAGE_SKIP": "browser"})
    check("... a read of a page whose <noscript> holds such a closing (</scr + U+0131 + pt>) is ok, its article whole",
          r.manifest.get("status") == "ok" and "CASEFOLD-BODY" in r.file("content.md"),
          ascii("%s: %s" % (r.manifest.get("status"), r.manifest.get("advice"))))
    r = run_read(s.url("/linky"), env={"READ_PAGE_SKIP": "browser"})
    page = r.file("page.md")
    check("page.md is the whole page, menu included, though the text's absolute links are longer",
          "NAV-ITEM 5" in page and page != r.file("content.md"),
          "%d vs %d characters" % (len(page), len(r.file("content.md"))))
    r = run_read(s.url("/guide"), env={"READ_PAGE_SKIP": "browser"})
    body, page = r.file("content.md"), r.file("page.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    if importlib.util.find_spec("html2text"):
        check("page.md's links are whole addresses, as content.md's (an agent joined them itself)",
              "(%s)" % s.url("/section/17") in page and "](/section/" not in page,
              [ln for ln in page.split("\n") if "Section 17" in ln][:1])
    bad = once_each(body, page)
    check("a read: every paragraph, code block and table of page.md is in content.md once", not bad,
          "%s: %s" % (eng, "; ".join(bad)[:140]))
    if eng.split(":")[0] in ("full", "crude"):
        check.skip("a read: the menu stays out of content.md", "no extractor here (%s)" % eng)
    else:
        check("a read: the menu stays out of content.md", "Section 17" not in body, eng)
        a, b, c = body.find("ART-DETAILS"), body.find("ASIDE-PARA"), body.find("ASIDE_CODE")
        check("a read: the sidebar's paragraph and code are back after the article",
              0 <= a < b < c, "%s %s" % (eng, (a, b, c)))
        out_kb = (r.manifest.get("content") or {}).get("outside") or 0
        check("a read: the header says how much stayed out of the text",
              out_kb > 0 and "outside the text" in r.text, "%s B; %s" % (
                  out_kb, [ln for ln in r.text.split("\n")[:8] if "outside" in ln]))
    # an extractor of the user's own and no html2text (`pip install trafilatura`, npm's defuddle, no --setup): page.md is
    # the tag stripper's, lines with no blocks, and the block rule put all of it back before the text (2026-12-29)
    r = run_read(s.url("/guide"), env={"READ_PAGE_SKIP": "browser,html2text"})
    body = r.file("content.md")
    eng = str((r.manifest.get("content") or {}).get("engine") or "")
    if eng.split(":")[0] in ("full", "crude"):
        check.skip("a read with no html2text: the page is in the text once, its menu is not", "no extractor here (%s)" % eng)
    else:
        check("a read with no html2text: the page is in the text once, its menu is not",
              body.count("ART-DETAILS") == 1 and "Section 17" not in body,
              "%s: %d times, menu %s" % (eng, body.count("ART-DETAILS"), "Section 17" in body))
    # ... and a read of a page that writes its accents as entities: page.md has them, and the block rule finds every
    # paragraph in the extractor's text - each once, where Emol's came twice, an accentless copy beside it
    r = run_read(s.url("/accents"), env={"READ_PAGE_SKIP": "browser"})
    body, page = r.file("content.md"), r.file("page.md")
    twice = [k for k in range(1, len(ACCENTS) + 1) if body.count("ACC-%d " % k) != 1]
    check("a read of a page that writes its accents as entities: page.md has them, and content.md each paragraph "
          "once, with them",
          not twice and "anunció" in page and "anunció" in body and "anuncio que" not in body,
          "%s: not once %s | %s" % ((r.manifest.get("content") or {}).get("engine"), twice, ascii(body[:220])))

    # the page's headline on top of a text that says neither it nor the page's title: Wanderlog's
    # question, in an h1 outside the page's main part, was in no line of content.md
    r = run_read(s.url("/question"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md") or ""
    check("a text that leaves out the page's h1 starts with it (defuddle's does; any extractor's holds it once)",
          body.split("\n")[0].lstrip("# ") == "Where to stay in the old town?"
          and body.count("Where to stay in the old town?") == 1 and "QUESTION-BODY" in body, body[:80])
    r = run_read(s.url("/headline"), env={"READ_PAGE_SKIP": "browser"})
    body = r.file("content.md") or ""
    check("... a text that holds it gets no second one",
          body.count("Night trains return to the valley line") == 1 and "HEADLINE-BODY" in body, body[:80])
    import readpage                                            # noqa: E402
    on_top = getattr(readpage, "page_title_on_top", lambda text, html, url, title="": (text, ""))
    seen = []
    for text_t, h1_t, title_t, url_t, want in (
            # a home page's logo: the h1 is the address's own words
            ("Sprawdzamy, co nowego\n", "wp.pl", "Wirtualna Polska - Wszystko co ważne - www.wp.pl",
             "https://www.wp.pl/", "# Wirtualna Polska - Wszystko co ważne - www.wp.pl\n\nSprawdzamy"),
            # a widget's h1 before the article's: no word of the page's title
            ("Myśli, że pisze z modelką.\n", "Redakcja poleca:", "Jak działają agencje? Dziennikarki ujawniają",
             "https://news.example.pl/a", "# Jak działają agencje? Dziennikarki ujawniają\n\nMyśli"),
            # a Chinese headline the title words differently: they share letters, so the h1 is the line
            ("美国芯片巨头面临多重压力。\n", "英伟达深陷多重调查 特朗普盼黄仁勋回归", "英伟达遭会计调查 特朗普盼黄仁勋复出",
             "https://news.example.cn/a", "# 英伟达深陷多重调查 特朗普盼黄仁勋回归\n\n美国"),
            # a Chinese text that holds its headline, no space or mark around it: nothing goes on top
            ("英伟达深陷多重调查特朗普盼黄仁勋回归美国芯片巨头面临多重压力\n", "英伟达深陷多重调查 特朗普盼黄仁勋回归",
             "", "https://news.example.cn/b", "英伟达深陷多重调查特朗普盼黄仁勋回归美国")):
        got = on_top(text_t, "<html><head><title>%s</title></head><body><h1>%s</h1>" % (title_t, h1_t), url_t, title_t)
        seen.append(got[0].startswith(want) or (got[0], want))
    check("the h1 stands on top, the title for a logo or a widget's h1; a text that says it gets nothing",
          all(x is True for x in seen), str([x for x in seen if x is not True])[:200])
    # the site's h1 is no headline: its name or tagline in the site's <header>, in og:site_name, or sharing no word with
    # the title's first part - Lobsters, PEP 686, crates.io's hero for serde, a section's "World" - and nothing goes on
    # top where the text says the title's first part (Node's "## File system")
    def on_top_site(text, html, url, title, site):
        try:
            return on_top(text, html, url, title, site)
        except TypeError:                                    # the step before it took no site's name
            return on_top(text, html, url, title)
    body_p = "\n\n".join("Paragraph %d of the page's own text, the words an extractor kept." % i for i in range(1, 6))
    seen = []
    for html_t, title_t, site_t, text_t, want in (
            ("<header><h1>Node.js v26.13.0 documentation</h1></header><div id='c'>", "File system | Node.js v26.13.0 "
             "Documentation", "", "## File system\n\n" + body_p, "## File system"),
            ("<header><nav></nav><h1>The Rust community's crate registry</h1></header><main>", "serde - crates.io: Rust "
             "Package Registry", "", "### Stats Overview\n\n" + body_p, "# serde - crates.io: Rust Package Registry"),
            ("<header><h1 data-pagefind-ignore>Python Enhancement Proposals</h1></header><main>", "PEP 686 – Make UTF-8 "
             "mode default | peps.python.org", "Python Enhancement Proposals (PEPs)", "Table of Contents\n\n## Abstract"
             "\n\nThis PEP proposes enabling UTF-8 mode by default.\n\n" + body_p,
             "# PEP 686 – Make UTF-8 mode default | peps.python.org"),
            ("<header><h1 id='logo'>Lobsters</h1></header><main>", "What are you doing this weekend? | Lobsters",
             "Lobsters", body_p, "# What are you doing this weekend? | Lobsters"),
            ("<header><h1>The Daily Planet</h1></header><article>", "Superman saves the day | The Daily Planet", "",
             body_p, "# Superman saves the day | The Daily Planet"),
            ("<h1>World</h1><article>", "Bridge saved by a stranger | World | News Example", "", body_p,
             "# Bridge saved by a stranger | World | News Example"),
            ("<header><a href='/'>TS</a></header><main><a href='/d'>Docs</a><h1>Narrowing</h1>",
             "TypeScript: Documentation - Narrowing", "", body_p, "# Narrowing"),
            ("<main><h1>Reactivity Fundamentals</h1>", "Reactivity Fundamentals | Vue.js", "Vue.js", body_p,
             "# Reactivity Fundamentals"),
            ("<h1 id='firstHeading'><span>Africans</span></h1>", "Africans - Wikizionario", "", body_p, "# Africans")):
        got = on_top_site(text_t, "<html><head><title>%s</title></head><body>%s<p>x</p></body></html>" % (
            title_t, html_t), "https://site.example/a", title_t, site_t)
        seen.append(got[0].split("\n")[0] == want or (got[0].split("\n")[0], want))
    check("a site's name, tagline or section in the h1 gives way to the title, nothing goes on top where the text "
          "says the title's first part; TypeScript's, Vue's and a wiki's headwords stay",
          all(x is True for x in seen), str([x for x in seen if x is not True])[:300])
    # a `<header` that a script's string, a comment or a template opens is none: every one before the h1 was counted,
    # and a headline gave way to the title
    seen = []
    for before in ("<script>var t = '<header class=bar>';</script>", "<!-- <header class='site'> -->",
                   "<template><header class='x'></template>"):
        got = on_top_site(body_p, "<html><head><title>Bridge saved by a stranger | News Example</title>%s</head><body>"
                          "<h1>A stranger saved the bridge at dawn</h1><div><p>x</p></div></body></html>" % before,
                          "https://news.example/a/3", "Bridge saved by a stranger | News Example", "")
        seen.append(got[1])
    check("a `<header` a script's string, a comment or a template opens is no site's header: the h1 after it stays",
          seen == ["A stranger saved the bridge at dawn"] * 3, str(seen))
    # ... and an `<h1` there is no headline of the page. A press release of opec.org has no h1 of its own; its search
    # script builds one in strings, and the first `<h1` of the page being that string, the script's own words stood on
    # top of the release: "# '; resultHtml += ' '; //resultHtml += ' '; ...". The page's first
    # h1 is the first one that is a tag of the page
    js_h1 = ("<script>function show(result) { var resultHtml = '<div class=\"card\">';\n"
             "resultHtml += '    <h1 class=\"text-xl font-semibold\">';\n"
             "resultHtml += '        <a href=\"' + linkPrefix + result.filename + '\">';\n"
             "//resultHtml += '        <a href=\"' + linkPrefix + result.html + '\">';\n"
             "resultHtml += '            ' + result.html + '';\nresultHtml += '        </a>';\n"
             "resultHtml += '    </h1>';\nreturn resultHtml; }</script>")
    release = "### 42nd Ministerial Meeting\n\n**Press Statement**\n\n" + body_p
    got_js = on_top_site(release, "<html><head><title>Organization of the Example Exporting Countries</title></head>"
                         "<body>%s<div><h3>42nd Ministerial Meeting</h3><p>x</p></div></body></html>" % js_h1,
                         "https://www.oeec.example/pr-detail/628.html", "Organization of the Example Exporting Countries",
                         "Organization of the Example Exporting Countries")
    seen = []
    for before in (js_h1, "<!-- <h1>The headline of last year</h1> -->", "<template><h1>{{ item.name }}</h1></template>",
                   "<noscript><h1>Please enable JavaScript</h1></noscript>", "<textarea><h1>typed here</h1></textarea>"):
        got = on_top_site(body_p, "<html><head><title>Bridge saved by a stranger | News Example</title></head><body>%s"
                          "<article><h1>A stranger saved the bridge at dawn</h1><p>x</p></article></body></html>" % before,
                          "https://news.example/a/5", "Bridge saved by a stranger | News Example", "")
        seen.append(got[1])
    check("an `<h1` in a script's string, a comment, a template, a <noscript> or a <textarea> is no headline: "
          "nothing goes on top of a page that has no other and whose title is its site's name, and the page's own h1 "
          "after one stays the headline",
          got_js == (release, "") and seen == ["A stranger saved the bridge at dawn"] * 5,
          "%r | %s" % (got_js[1][:60], seen))
    # a link's or a picture's address is no word of the text: Folha's "Erramos?" link held the article's address, whose
    # slug is its headline, and its pictures' addresses its date, so the text "said" its h1 and its title and neither
    # went on top of a text that holds neither - the headline was in no line of a live read.
    # A link's own words still say a name
    f_title = "Marido de Flávia Oliveira comemora gol na GloboNews - 21/11/2026 - Você viu? - F5"
    f_h1 = "Marido de Flávia Oliveira comemora título do Flamengo e rouba a cena na GloboNews; Veja vídeo"
    f_text = "\n".join([
        "[Você viu?](https://f5.folha.uol.com.br/voceviu/)",
        "- Comentarista falava sobre política quando foi surpreendida por grito durante transmissão",
        "- Vascaína, ela caiu na risada e explicou que marido e neto são torcedores do time carioca", "",
        "[img #1 · 768x512 41K · Mulher de pele morena e cabelo preso sorri] img/01-mulher-de-pele-morena-e.jpg", "",
        "Jornalista Flávia Oliveira cai na risada após ser interrompida por marido comemorando gol do Flamengo - "
        "Reprodução/GloboNews", "",
        "A jornalista Flávia Oliveira foi interrompida por uma comemoração inesperada na GloboNews neste sábado (21).", "",
        "- [Erramos?](https://tools.folha.com.br/feedback?url=https://f5.folha.uol.com.br/voceviu/2026/11/marido-de-"
        "flavia-oliveira-comemora-titulo-do-flamengo-e-rouba-a-cena-na-globonews-veja-video.shtml)",
        "- [img #2 · 1024x683 60K · capa] https://f.i.uol.com.br/fotografia/2026/11/21/17952978776920d8a1.jpeg"])
    got_f = on_top_site(f_text, "<html><head><title>%s</title></head><body><article><h1>%s</h1><p>x</p></article>"
                        "</body></html>" % (f_title, f_h1), "https://f5.folha.uol.com.br/voceviu/2026/11/a.shtml",
                        f_title, "F5")[1]
    l_text = "[Bridge saved by a stranger](https://news.example/a/bridge-saved-by-a-stranger)\n\n" + body_p
    got_l = on_top_site(l_text, "<html><head><title>Bridge saved by a stranger | News Example</title></head><body>"
                        "<article><h1>Bridge saved by a stranger</h1><p>x</p></article></body></html>",
                        "https://news.example/a/4", "Bridge saved by a stranger | News Example", "")[1]
    check("a link's or a picture's address says no headline: Folha's h1 goes on top of a text whose links and "
          "pictures held its words; a link whose own words are the headline still says it",
          got_f == f_h1 and got_l == "", "%r | %r" % (got_f, got_l))
    # a title that is the site's name alone says nothing of the page: Medium titles its articles "Medium", and once
    # links' addresses no longer said it, "# Medium" stood on top where the article's h1 belongs; "# wsj.com" and
    # "# liberation.fr" stood on top of articles (measured)
    m_text = ("[img #1 · not downloaded: --deny-images] https://miro.medium.com/v2/resize/1.png\n\nWhen you commit to "
              "owning your search, you end up owning a lot of other things too.\n\n" + body_p + "\n\nPublished on Medium")
    got_m = on_top_site(m_text, "<html><head><title>Medium</title></head><body><article><h1>Two Years, Our Own Index, "
                        "and a Very Busy November</h1><p>x</p></article></body></html>",
                        "https://medium.com/@someone/two-years-25514ba23d86", "Medium", "Medium")[1]
    got_s = on_top_site(body_p, "<html><head><title>liberation.fr</title></head><body><header><h1>Libération</h1>"
                        "</header><div><p>x</p></div></body></html>", "https://www.liberation.fr/politique/a/",
                        "liberation.fr", "")[1]
    check("a title that is the site's name alone is no title: a Medium article's h1 goes on top, and nothing "
          "where the h1 is the site's and the title its name", got_m == "Two Years, Our Own Index, and a Very Busy "
          "November" and got_s == "", "%r | %r" % (got_m, got_s))
    # the text is not cut into content.md's lines yet: a single line of 16 MB is looked at in its first lines alone
    t_big = time.perf_counter()
    got = on_top("这是一个没有空格的很长的句子用来检查切分" * 400000, "<title>标题</title><h1>完全不同的标题</h1>",
                 "http://[::1", "标题")
    t_big = time.perf_counter() - t_big
    check("... a text of one 16 MB line, and an address Python will not split, in a fraction of a second",
          t_big < 2 and got[0].startswith("# 完全不同的标题\n\n这是"), "%.2f s, %r" % (t_big, got[0][:30]))
finally:
    s.close()

sys.exit(check.done())
