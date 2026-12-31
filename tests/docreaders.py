"""EPUB, ODT, ODS, ODP and RTF read with the standard library (scripts/docreaders.py, 2026-11-20): what
each reader keeps - headings, lists, tables, notes, links, pictures, code, code pages, a sheet's
repeated rows, a slide's notes, an RTF's pictures - and how it answers a hostile file: a cut
archive, broken XML, an entity bomb, a zip bomb, deep nesting, garbage. The hostile files of an
independent review (2026-11-21) are built here, small, and each is read in a child Python killed
past its time or its memory, so the old code fails them in seconds. Then the CLI, which reads these
formats with these readers alone (pandoc left --setup on 2026-11-21), and the readers' own process:
stopped at its time, one clock for a ZIP's documents, its memory held (RLIMIT_AS, a Job Object).
Also what readpage does beside them: a cut archive read from its members' own headers, members'
names in a code page, a DOCX's formulas (OMML). No network.

    python -X utf8 tests/docreaders.py
"""
import io
import json
import os
import re
import subprocess
import sys
import time
import tracemalloc
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, HERE)
sys.path.insert(0, SCRIPTS)

from harness import Checks, run_read, mkdtemp     # noqa: E402
import docreaders                        # noqa: E402
import pictures                          # noqa: E402

check = Checks()
TMP = mkdtemp(prefix="rp-docreaders-")


def path(name):
    return os.path.join(TMP, name)


CONTAINER = ('<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:'
             'container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/'
             'oebps-package+xml"/></rootfiles></container>')


def epub(name, parts, version="3.0", nav=True, extra=(), raw=False, opf=None, container=None):
    """parts: [(file name, body html)], or their whole text with raw=True; a nav document (left out
    of the text) when nav=True; `opf` / `container`: their raw text instead of the usual ones."""
    items, spine = [], []
    for i, (n, _b) in enumerate(parts):
        items.append('<item id="p%d" href="%s" media-type="application/xhtml+xml"/>' % (i, n))
        spine.append('<itemref idref="p%d"/>' % i)
    if nav:
        items.append('<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>')
        spine.insert(0, '<itemref idref="nav"/>')
    with zipfile.ZipFile(path(name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container if container is not None else CONTAINER)
        z.writestr("OEBPS/content.opf", opf if opf is not None else (
            '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="%s"><metadata/>'
            '<manifest>%s</manifest><spine>%s</spine></package>' % (version, "".join(items), "".join(spine))))
        if nav:
            z.writestr("OEBPS/nav.xhtml", xhtml('<nav epub:type="toc"><ol><li><a href="c1.xhtml">NAV-ONLY-WORD'
                                                '</a></li></ol></nav>'))
        for n, b in parts:
            z.writestr("OEBPS/" + n, b if raw else xhtml(b))
        for n, data in extra:
            z.writestr(n, data)
    return path(name)


def xhtml(body):
    return ('<?xml version="1.0" encoding="utf-8"?><html xmlns="http://www.w3.org/1999/xhtml" '
            'xmlns:epub="http://www.idpf.org/2007/ops"><head><title>HEAD-ONLY-WORD</title></head><body>%s'
            '</body></html>' % body)


NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
      'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
      'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
      'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
      'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
      'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
      'xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"')


def odt(name, body, styles="", extra=(), raw=None):
    content = raw if raw is not None else (
        '<?xml version="1.0" encoding="UTF-8"?><office:document-content %s><office:automatic-styles>%s'
        '</office:automatic-styles><office:body><office:text>%s</office:text></office:body>'
        '</office:document-content>' % (NS, styles, body))
    with zipfile.ZipFile(path(name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.text")
        if isinstance(content, (str, bytes)):
            z.writestr("content.xml", content)
        else:
            with z.open("content.xml", "w") as fh:
                for piece in content:
                    fh.write(piece)
        for n, data in extra:
            z.writestr(n, data)
    return path(name)


def rtf(name, data):
    with open(path(name), "wb") as fh:
        fh.write(data)
    return path(name)


def timed(fn, *a):
    t0 = time.time()
    out = fn(*a)
    return out, time.time() - t0


def attempt(fn, *a):
    """fn(*a), or the exception it raised: an API the old code lacks fails a check, not the suite."""
    try:
        return fn(*a)
    except Exception as e:                                     # noqa: BLE001
        return e


def peak_alloc(fn, *a):
    """fn(*a) under tracemalloc: (its result, seconds, the peak of what Python allocated, in MB)."""
    tracemalloc.start()
    t0 = time.time()
    try:
        out = fn(*a)
    finally:
        dt = time.time() - t0
        peak = tracemalloc.get_traced_memory()[1] / float(1 << 20)
        tracemalloc.stop()
    return out, dt, peak


# One docreaders.read() in a child Python (-I -B): it ends itself past `mb` MB of peak memory (a
# watcher thread), and the parent kills it past `wall` seconds; it prints its seconds, note and peak.
CHILD = r"""
import json, os, sys, threading, time
sys.path.insert(0, sys.argv[1])
LIMIT = float(sys.argv[6]) * (1 << 20)


def peak():
    try:                                   # Linux: this process's own high-water mark (ru_maxrss
        with open("/proc/self/status") as fh:     # keeps the parent's across exec)
            for ln in fh:
                if ln.startswith("VmHWM:"):
                    return float(ln.split()[1]) * 1024
    except OSError:
        pass
    try:
        import resource
    except ImportError:
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD), ("peak", ctypes.c_size_t)] + \
                [("x%d" % i, ctypes.c_size_t) for i in range(7)]
        k32, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        c = Counters()
        c.cb = ctypes.sizeof(c)
        psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return float(c.peak)
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return float(r) if sys.platform == "darwin" else r * 1024.0


def watch():
    while True:
        if peak() > LIMIT:
            os._exit(3)
        time.sleep(0.02)


threading.Thread(target=watch, daemon=True).start()
import docreaders
t0 = time.time()
if sys.argv[3] in ("zip", "mend"):         # readpage's reading of an archive that does not open whole,
    import readpage                        # or whose members do not all unpack
    if sys.argv[3] == "zip":
        got, info = readpage.zip_whole(sys.argv[2], os.path.dirname(sys.argv[5]))
    else:
        info = readpage.zip_mend(sys.argv[2], sys.argv[5] + ".zip")
        info["reason"] = readpage.zip_reason(info)
    md, note = json.dumps({"how": info["how"], "members": info["members"], "whole": len(info["whole"]),
                           "broken": info["broken"][-3:], "more": info["more"],
                           "all": info.get("all_members")}), info["reason"]
elif sys.argv[3] == "rtf-pictures":        # an RTF, its pictures written to RP_TEST_PICS
    md, note = docreaders.read(sys.argv[2], "rtf", t0 + float(sys.argv[4]), None, os.environ["RP_TEST_PICS"])
else:
    md, note = docreaders.read(sys.argv[2], sys.argv[3], t0 + float(sys.argv[4]))
with open(sys.argv[5], "w", encoding="utf-8", errors="replace") as fh:
    fh.write(md)
print(json.dumps({"secs": round(time.time() - t0, 3), "note": note[:300], "peak": round(peak() / (1 << 20))}))
"""


def hostile(name, kind, secs=3.0, wall=15.0, mb=300):
    """docreaders.read() of path(name) in a child Python, given `secs`, killed past `wall` seconds or
    `mb` MB: (markdown, info) - info has secs, note and peak (MB), or `killed`."""
    out = path(name + ".md")
    cmd = [sys.executable, "-I", "-B", "-c", CHILD, SCRIPTS, path(name), kind, str(secs), out, str(mb)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=wall)
    except subprocess.TimeoutExpired:
        return "", {"killed": "past %d s" % wall}
    if p.returncode == 3:
        return "", {"killed": "past %d MB after %.1f s" % (mb, time.time() - t0)}
    try:
        info = json.loads(p.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
        with open(out, encoding="utf-8") as fh:
            return fh.read(), info
    except (ValueError, IndexError, OSError):
        return "", {"killed": "rc %s: %s" % (p.returncode, p.stderr.decode("utf-8", "replace")[-200:])}


def fine(info, secs, mb=100):
    """A hostile read that ended by itself, inside `secs` and `mb`."""
    return "killed" not in info and info["secs"] < secs and info["peak"] < mb


def show(info, md=""):
    return "%s, %d chars" % (json.dumps(info)[:220], len(md))


# "Linear, not quadratic" is a ratio, never a number of seconds: a slow runner (macOS on Intel took 3.2 s
# for what takes 0.3 s here) makes every time longer, not the ratio between two sizes on the same machine.
# 4 times the size takes about 4 times as long when the work is linear, 16 times when it is quadratic;
# a ratio over 8 fails. A time under FLOOR is noise, so the smaller read counts as FLOOR at least. A
# ratio that fails is measured again, the best of two (a busy machine slows one read, not both). The
# reader's own time budget is BUDGET, which no machine reaches: it is a guard against a hang, not a bound.
RATIO, FLOOR, BUDGET = 8.0, 0.05, 60.0


def judge(hi, lo):
    """Whether `hi` seconds, the larger input, is within RATIO times `lo` seconds, the smaller."""
    return hi <= RATIO * max(lo, FLOOR)


def scaled(make, kind, small, big, mb=250):
    """The files make(big) and make(small) - make(size) writes one and returns its path - read in a child with
    a budget that cannot cut it: (markdown of the big one, its info plus `small` seconds, `ratio`, `linear`)."""
    def read(n):
        return hostile(make(n), kind, BUDGET, BUDGET + 30, mb)
    md, hi = read(big)
    _, lo = read(small)
    runs = [(hi, lo)]
    if "killed" not in hi and "killed" not in lo and not judge(hi["secs"], lo["secs"]):
        runs.append((read(big)[1], read(small)[1]))
        runs = [r for r in runs if "killed" not in r[0] and "killed" not in r[1]] or runs
    hi = min((r[0] for r in runs), key=lambda i: i.get("secs", 1e9))
    lo = min((r[1] for r in runs), key=lambda i: i.get("secs", 1e9))
    if "killed" in hi or "killed" in lo:
        return md, hi if "killed" in hi else lo
    info = dict(hi)
    info.update(small=lo["secs"], ratio=round(hi["secs"] / max(lo["secs"], FLOOR), 1),
                linear=judge(hi["secs"], lo["secs"]))
    return md, info


def fine_scaled(info, mb=100):
    """A scaled read that ended by itself, in linear time, inside `mb` MB."""
    return "killed" not in info and info["linear"] and info["peak"] < mb


def scaled_call(fn, make, small, big):
    """fn(make(small)) and fn(make(big)) in this process: (the big result, "big/small seconds (ratio)", linear)."""
    def run(arg):
        t0 = time.perf_counter()
        out = fn(arg)
        return out, time.perf_counter() - t0
    big_arg, small_arg = make(big), make(small)
    out, hi = run(big_arg)
    lo = run(small_arg)[1]
    if not judge(hi, lo):
        hi, lo = min(hi, run(big_arg)[1]), min(lo, run(small_arg)[1])
    return out, "%.3fs / %.3fs (ratio %.1f)" % (hi, lo, hi / max(lo, FLOOR)), judge(hi, lo)


# ------------------------------------------------ EPUB
p = epub("book.epub", [
    ("c1.xhtml", '<h1><strong>CHAPTER-ONE</strong></h1><p>First <em>FACT-A</em> and <a href="http://example.org/x">'
                 'a link</a> and <a href="c2.xhtml#s">an inside one</a>.<a epub:type="noteref" href="#n1">1</a></p>'
                 '<aside epub:type="footnote" id="n1"><p>NOTE-ONE text.<a epub:type="backlink" href="#r">BACK</a>'
                 '</p></aside><ul><li>item one<ul><li>INNER-ITEM</li></ul></li><li>item two</li></ul>'
                 '<ol start="3"><li>three</li><li>four</li></ol>'
                 '<pre><code class="language-python">x = 1\n  y = 2</code></pre><p>use <code>git log</code>'
                 '</p><img src="../OEBPS/images/pic one.png" alt="A PICTURE"/>'),
    ("c2.xhtml", '<h2 id="s">CHAPTER-TWO</h2><table><thead><tr><th>Name</th><th>Q1</th><th>Q2</th></tr></thead>'
                 '<tbody><tr><td rowspan="2">Harbor</td><td colspan="2">SPAN-BOTH</td></tr><tr><td>7</td><td>8'
                 '</td></tr></tbody></table><nav epub:type="toc"><ol><li>TOC-IN-PAGE</li></ol></nav>'
                 '<p>See <a href="notes.xhtml#e1" epub:type="noteref">2</a> and <a href="#gone" '
                 'epub:type="noteref">9</a>.</p>'),
    ("notes.xhtml", '<section epub:type="endnotes"><ol><li id="e1" epub:type="endnote"><p>ENDNOTE-TEXT here.</p>'
                    '</li></ol></section>'),
    ("layout.xhtml", '<table><tr><td><h2>LAYOUT-HEADING</h2><p>under it</p></td></tr></table>'),
])
md, note = docreaders.read(p, "epub")
check("epub: the spine in order, the nav document and <head> left out",
      md.index("CHAPTER-ONE") < md.index("CHAPTER-TWO") < md.index("ENDNOTE-TEXT")
      and "NAV-ONLY-WORD" not in md and "HEAD-ONLY-WORD" not in md and note == "", repr(note))
check("epub: headings by level, a bold heading not bold twice",
      "# CHAPTER-ONE\n" in md and "## CHAPTER-TWO" in md and "**CHAPTER-ONE**" not in md, "")
check("epub: emphasis, an outside link as a link, an inside one as its words",
      "*FACT-A*" in md and "[a link](http://example.org/x)" in md and "an inside one" in md
      and "c2.xhtml" not in md, "")
check("epub: a footnote called and kept, its backlink gone",
      "[^1]" in md and "[^1]: NOTE-ONE text." in md and "BACK" not in md, "")
check("epub: an endnote in another part is a definition where the book keeps it",
      "[^2]: ENDNOTE-TEXT here." in md, "")
check("epub: a call whose note is missing keeps what the book showed", "[^3]" not in md and " 9." in md, "")
check("epub: nested and numbered lists",
      "- item one\n  - INNER-ITEM\n- item two" in md and "3. three\n4. four" in md, "")
check("epub: code fenced with its language, inline code in backticks",
      "```python\nx = 1\n  y = 2\n```" in md and "`git log`" in md, "")
check("epub: a picture's path is the one inside the archive",
      "![A PICTURE](OEBPS/images/pic%20one.png)" in md, "")
check("epub: a table keeps its grid - merged cells leave their places empty",
      "| Name | Q1 | Q2 |" in md and "| Harbor | SPAN-BOTH |  |" in md and "|  | 7 | 8 |" in md, "")
check("epub: a table of contents inside a page is not repeated", "TOC-IN-PAGE" not in md, "")
check("epub: a one-column layout table gives its blocks, headings and all", "## LAYOUT-HEADING" in md, "")
p2 = epub("old.epub", [("text one.xhtml", "<p>EPUB-TWO-TEXT <b>bold</b></p>")], version="2.0", nav=False)
md2, _n = docreaders.read(p2, "epub")
check("epub 2: no nav document, a part named with a space", "EPUB-TWO-TEXT **bold**" in md2, repr(md2[:80]))

# ------------------------------------------------ ODT
STY = ('<style:style style:name="B" style:family="text"><style:text-properties fo:font-weight="bold"/>'
       '</style:style><style:style style:name="HS" style:family="paragraph" style:default-outline-level="2">'
       '<style:text-properties fo:font-weight="bold"/></style:style>'
       '<text:list-style style:name="N"><text:list-level-style-number text:level="1" style:num-format="1"/>'
       '<text:list-level-style-bullet text:level="2" text:bullet-char="-"/></text:list-style>')
p = odt("doc.odt", (
    '<text:h text:outline-level="1">ODT-HEAD</text:h><text:p text:style-name="HS">NOT-A-HEADING</text:p>'
    '<text:p>Menu <text:span text:style-name="B">Extras</text:span><text:span text:style-name="B">→Options'
    '</text:span> and <text:a xlink:href="https://example.org/">a link</text:a>.<text:note text:note-class='
    '"footnote"><text:note-citation>1</text:note-citation><text:note-body><text:p>ODT-NOTE text.</text:p>'
    '</text:note-body></text:note><text:span><text:tracked-changes/>kept</text:span>'
    '<office:annotation><text:p>COMMENT-WORD</text:p></office:annotation></text:p>'
    '<text:list text:style-name="N"><text:list-item><text:p>first</text:p><text:list><text:list-item>'
    '<text:p>SUB-ITEM</text:p></text:list-item></text:list></text:list-item><text:list-item><text:p>second'
    '</text:p></text:list-item></text:list>'
    '<table:table><table:table-header-rows><table:table-row><table:table-cell><text:p>Region</text:p>'
    '</table:table-cell><table:table-cell table:number-columns-spanned="2"><text:p>Quarters</text:p>'
    '</table:table-cell><table:covered-table-cell/></table:table-row></table:table-header-rows><table:table-row>'
    '<table:table-cell><text:p>North</text:p></table:table-cell><table:table-cell><text:p>1</text:p>'
    '</table:table-cell><table:table-cell><text:p>2</text:p></table:table-cell></table:table-row></table:table>'
    '<text:p><draw:frame draw:name="F1"><draw:image xlink:href="Pictures/p.png"/><svg:title>ODT PICTURE'
    '</svg:title></draw:frame><draw:frame><draw:text-box><text:p>CAPTION-TEXT</text:p></draw:text-box>'
    '</draw:frame><draw:frame><draw:object xlink:href="./Object 1"/><draw:image xlink:href="./Object'
    'Replacements/Object 1"/></draw:frame></text:p>'), STY,
    extra=[("Object 1/content.xml", '<math xmlns="http://www.w3.org/1998/Math/MathML"><semantics><mi>x</mi>'
                                    '<annotation encoding="StarMath 5.0">x over 2 = FORMULA</annotation>'
                                    '</semantics></math>')])
md, note = docreaders.read(p, "odt")
check("odt: a text:h is a heading; a text:p in a heading's style is a bold paragraph",
      "# ODT-HEAD" in md and "**NOT-A-HEADING**" in md and "# NOT-A-HEADING" not in md, "")
check("odt: two bold spans side by side are one bold run", "**Extras→Options**" in md and "****" not in md, "")
check("odt: a link, a footnote at the end, a comment left out",
      "[a link](https://example.org/)" in md and "[^1]" in md and "[^1]: ODT-NOTE text." in md
      and "COMMENT-WORD" not in md and "kept" in md, "")
check("odt: a numbered list holding a bulleted one", "1. first\n   - SUB-ITEM\n2. second" in md, repr(md[:0]))
check("odt: a table with a merged cell keeps its grid",
      "| Region | Quarters |  |" in md and "| North | 1 | 2 |" in md, "")
check("odt: a picture with its title, a text box's text after its paragraph, a formula's source",
      "![ODT PICTURE](Pictures/p.png)" in md and "CAPTION-TEXT" in md and "`x over 2 = FORMULA`" in md
      and "ObjectReplacements" not in md, "")

CELL_ = "<table:table-cell>%s</table:table-cell>"
ITEMS_ = "<text:list>%s</text:list>"
md, note = docreaders.read(odt("form.odt", "<table:table>%s</table:table>" % "".join(
    "<table:table-row>%s</table:table-row>" % "".join(CELL_ % x for x in row_) for row_ in (
        ("<text:p>Name</text:p>", "", "<text:p>Owner</text:p>", ""),
        (ITEMS_ % "<text:list-item><text:p>one</text:p></text:list-item><text:list-item><text:p>two</text:p></text:list-item>", "",
         ITEMS_ % "<text:list-item><text:p>alone</text:p></text:list-item>", "")))), "odt")
check("odt: a form's empty column stands between the two it parts; a cell's list items are told apart",
      md == "| Name |  | Owner |\n| --- | --- | --- |\n| \u2022 one \u2022 two |  | alone |", repr(md))

md, note = docreaders.read(odt("cells.odt", "<table:table><table:table-row>%s%s</table:table-row></table:table>" % (
    CELL_ % (ITEMS_ % ("<text:list-item><text:h>Head</text:h><table:table><table:table-row>%s%s</table:table-row></table:table></text:list-item><text:list-item>"
                       "<text:p>- typed</text:p></text:list-item>" % (CELL_ % "<text:p>t1</text:p>", CELL_ % "<text:p>t2</text:p>"))), CELL_ % "<text:p>x</text:p>")), "odt")
check("odt: a heading and a table in an item of a cell's list are their words", md.startswith("| \u2022 Head t1 t2 \u2022 - typed | x |"), repr(md))
md, note = docreaders.read(odt("wide.odt", "<table:table><table:table-row>%s%s%s</table:table-row></table:table>" % (
    CELL_ % "<text:p>a</text:p>", '<table:table-cell table:number-columns-repeated="60"/>' * 2, CELL_ % "<text:p>b</text:p>")), "odt")
check("odt: a table wider than a form keeps the columns with text alone", md.startswith("| a | b |"), repr(md[:80]))

# ------------------------------------------------ ODS and ODP, as LibreOffice writes them
NS_PRES = NS + (' xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"')


def odf(name, mimetype, body, extra=(), raw=None):
    """An OpenDocument file whose office:body holds `body` (a spreadsheet's or a presentation's), or
    whose content.xml is `raw`."""
    with zipfile.ZipFile(path(name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), mimetype)
        z.writestr("content.xml", raw if raw is not None else (
            '<?xml version="1.0" encoding="UTF-8"?><office:document-content %s office:version="1.3">'
            '<office:body>%s</office:body></office:document-content>' % (NS_PRES, body)))
        for n, data in extra:
            z.writestr(n, data)
    return path(name)


def cells(*texts, empty_after=1021):
    return "".join('<table:table-cell office:value-type="string"><text:p>%s</text:p></table:table-cell>' % t
                   for t in texts) + '<table:table-cell table:number-columns-repeated="%d"/>' % empty_after


ODS_BODY = ('<office:spreadsheet><table:table table:name="Sales"><table:table-column table:number-columns-repeated="3"/>'
            '<table:table-row>%s</table:table-row><table:table-row>%s</table:table-row>'
            '<table:table-row table:number-rows-repeated="100">%s</table:table-row>'
            '<table:table-row table:number-rows-repeated="1048000"><table:table-cell table:number-columns-repeated="1024"/>'
            '</table:table-row></table:table>'
            '<table:table table:name="Empty"><table:table-row table:number-rows-repeated="1048576">'
            '<table:table-cell table:number-columns-repeated="1024"/></table:table-row></table:table>'
            '<table:table table:name="Notes"><table:table-row><table:table-cell><text:p>ONE-COLUMN-NOTE</text:p>'
            '<office:annotation><text:p>COMMENT-WORD</text:p></office:annotation></table:table-cell></table:table-row>'
            '</table:table></office:spreadsheet>'
            % (cells("Region", "Q1", "Q2"), cells("North", "12", "24"), cells("Zero", "0", "0")))
p = odf("sheet.ods", "application/vnd.oasis.opendocument.spreadsheet", ODS_BODY)
md, note = docreaders.read(p, "ods")
check("ods: each sheet a heading and its table; rows repeated as the sheet says, empty ones and empty sheets left out",
      "## Sales" in md and "| Region | Q1 | Q2 |" in md and "| North | 12 | 24 |" in md
      and md.count("| Zero | 0 | 0 |") == 100 and "Empty" not in md, "%r %r" % (md[:120], note))
check("ods: a sheet of one column is its paragraphs, a cell's comment a note of its cell",
      "## Notes" in md and "ONE-COLUMN-NOTE [^1]" in md and "[^1]: COMMENT-WORD" in md, repr(md[-80:]))
ODP_BODY = (
    '<office:presentation><draw:page draw:name="page1">'
    '<draw:frame presentation:class="title"><draw:text-box><text:p>SLIDE-ONE-TITLE</text:p></draw:text-box></draw:frame>'
    '<draw:frame presentation:class="outline"><draw:text-box><text:list><text:list-item><text:p>first point</text:p>'
    '</text:list-item><text:list-item><text:p>second point</text:p></text:list-item></text:list></draw:text-box>'
    '</draw:frame><draw:frame><draw:image xlink:href="Pictures/chart.png"/><svg:title>THE CHART</svg:title></draw:frame>'
    '<presentation:notes><draw:page-thumbnail draw:page-number="1"/><draw:frame presentation:class="notes">'
    '<draw:text-box><text:p>SPEAKER-NOTE text.</text:p></draw:text-box></draw:frame></presentation:notes></draw:page>'
    '<draw:page draw:name="page2"><draw:frame><table:table><table:table-row><table:table-cell><text:p>CELL-A</text:p>'
    '</table:table-cell><table:table-cell><text:p>CELL-B</text:p></table:table-cell></table:table-row><table:table-row>'
    '<table:table-cell><text:p>CELL-C</text:p></table:table-cell><table:table-cell><text:p>CELL-D</text:p>'
    '</table:table-cell></table:table-row></table:table></draw:frame>'
    '<draw:custom-shape><text:p>SHAPE-TEXT</text:p></draw:custom-shape>'
    '<draw:g><draw:frame><draw:text-box><text:p>GROUPED-TEXT</text:p></draw:text-box></draw:frame></draw:g>'
    '</draw:page></office:presentation>')
p = odf("deck.odp", "application/vnd.oasis.opendocument.presentation", ODP_BODY)
md, note = docreaders.read(p, "odp")
at = [md.find(x) for x in ("## Slide 1: SLIDE-ONE-TITLE\n", "- first point\n- second point",
                           "![THE CHART](Pictures/chart.png)", "notes: SPEAKER-NOTE text.", "## Slide 2")]
check("odp: a slide a heading, its title, its list, its picture, then its notes",
      min(at) >= 0 and at == sorted(at), "%s %r %r" % (at, md[:200], note))
check("odp: a table in a frame is a table; a shape's and a group's text are kept",
      "| CELL-A | CELL-B |" in md and "| CELL-C | CELL-D |" in md and "SHAPE-TEXT" in md and "GROUPED-TEXT" in md,
      repr(md[-160:]))

p = odf("late-title.odp", "application/vnd.oasis.opendocument.presentation", "", raw=(
    '<?xml version="1.0" encoding="UTF-8"?><office:document-content %s office:version="1.3"><office:automatic-styles>'
    '<style:style style:name="dp1" style:family="drawing-page"><style:drawing-page-properties '
    'presentation:visibility="hidden"/></style:style></office:automatic-styles><office:body><office:presentation>'
    '<draw:page draw:style-name="dp1"><draw:frame><draw:text-box><text:p>TEXT-FIRST</text:p></draw:text-box></draw:frame>'
    '<draw:frame presentation:class="title"><draw:text-box><text:p>LATE</text:p><text:p>TITLE</text:p></draw:text-box>'
    '</draw:frame></draw:page></office:presentation></office:body></office:document-content>' % NS_PRES))
md, note = docreaders.read(p, "odp")
check("odp: a title the file has after the slide's text heads the slide, and a hidden slide is told",
      md == "## Slide 1: LATE TITLE\n\n[slide · hidden in the file · 1]\n\nTEXT-FIRST", repr(md))

# ------------------------------------------------ ODS as real files have them (2026-11-26: 33 workbooks and 16 decks
# from data.gov.uk, data.gouv.fr, Zenodo and LibreOffice's own tests, each against its content.xml read apart)
NS_ODS = NS_PRES + ' xmlns:dc="http://purl.org/dc/elements/1.1/"'


def ods(name, sheets, styles=""):
    """An ODS whose content.xml has `styles` (its automatic styles) and `sheets` (its body's pieces, written as
    they come: a big one is never one string)."""
    with zipfile.ZipFile(path(name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.spreadsheet")
        with z.open("content.xml", "w") as fh:
            fh.write(('<?xml version="1.0" encoding="UTF-8"?><office:document-content %s office:version="1.3">'
                      '<office:automatic-styles>%s</office:automatic-styles><office:body><office:spreadsheet>'
                      % (NS_ODS, styles)).encode("utf-8"))
            for piece in sheets:
                fh.write(piece.encode("utf-8"))
            fh.write(b"</office:spreadsheet></office:body></office:document-content>")
    return path(name)


def excel_rows(n):
    """Rows as Excel writes them to ODS - a style on every row and cell, a value twice - 300 bytes of XML each: a
    workbook of 2.7 MB had a content.xml of 142 MB."""
    for k in range(n):
        yield ('<table:table-row table:style-name="ro1"><table:table-cell table:style-name="ce17" office:value-type='
               '"string"><text:p>Region %d of the survey, by its official name</text:p></table:table-cell>'
               '<table:table-cell table:style-name="ce18" office:value-type="float" office:value="%d"><text:p>%d'
               '</text:p></table:table-cell></table:table-row>' % (k, 3 * k, 3 * k))


def stored_rows(n, width):
    for r in range(n):
        yield "<table:table-row>%s</table:table-row>" % "".join(
            '<table:table-cell office:value-type="float"><text:p>%d</text:p></table:table-cell>' % (r * width + c)
            for c in range(width))


ods("big-xml.ods", [
    '<table:table table:name="Big">'] + list(excel_rows(120000)) + [
    '<table:table-row><table:table-cell><text:p>LAST-ROW-OF-BIG</text:p></table:table-cell>'
    '<table:table-cell><text:p>end</text:p></table:table-cell></table:table-row></table:table>'
    '<table:table table:name="After"><table:table-row><table:table-cell><text:p>SECOND-SHEET-FACT</text:p>'
    '</table:table-cell><table:table-cell><text:p>2</text:p></table:table-cell></table:table-row></table:table>'])
md, info = hostile("big-xml.ods", "ods", secs=60, wall=120, mb=800)
check("ods: a sheet whose content.xml is over 32 MB is read whole, its rows as they come (it was cut at 32 MB)",
      fine(info, 60, 200) and "Region 119999 of the survey" in md and "LAST-ROW-OF-BIG" in md
      and "SECOND-SHEET-FACT" in md and "limit" not in info.get("note", ""), show(info, md))
ods("stored.ods", ['<table:table table:name="Stored">'] + list(stored_rows(25000, 12)) + ['</table:table>'])
md, info = hostile("stored.ods", "ods", secs=60, wall=120, mb=800)
check("ods: a sheet of 300 000 cells it stores itself is read whole; the 250 000 are what repeats copy",
      fine(info, 60, 300) and "| 299988 |" in md and "| 299999 |" in md and "cut" not in info.get("note", ""),
      show(info, md))
# what a sheet's tree holds is bounded, not only what its rows store: an open row was built whole until it ended - one
# of 800 000 styled cells, 68 MB of XML in a 225 KB file, took 365 MB -, and an element that is no table (named
# ranges) whole, up to SHEET_BYTES; with no memory limit (macOS) and no clock (--download) GB
ods("wide-row.ods", ['<table:table table:name="Wide"><table:table-row>'] + [
    '<table:table-cell table:style-name="ce1" office:value-type="float" office:value="1"/>' * 1000] * 800 + [
    '<table:table-cell office:value-type="string"><text:p>WIDE-ROW-LAST-CELL</text:p></table:table-cell>'
    '</table:table-row></table:table>'])
md, info = hostile("wide-row.ods", "ods", secs=BUDGET, wall=BUDGET + 30, mb=150)
check("a row of 800 000 cells keeps 1 024 of them in the tree, the rest's text joined to its last (it held all: "
      "365 MB)", fine(info, BUDGET, 100) and "WIDE-ROW-LAST-CELL" in md, show(info, md[-80:]))
ods("named-ranges.ods", ["<table:named-expressions>"] + [
    "".join('<table:named-range table:name="R%d" table:base-cell-address="S.A1" table:cell-range-address="S.A1:S.B2"/>'
            % (k * 1000 + j) for j in range(1000)) for k in range(300)] + [
    '</table:named-expressions><table:table table:name="After"><table:table-row><table:table-cell office:value-type='
    '"string"><text:p>AFTER-THE-NAMED-RANGES</text:p></table:table-cell></table:table-row></table:table>'])
md, info = hostile("named-ranges.ods", "ods", secs=BUDGET, wall=BUDGET + 30, mb=150)
check("300 000 named ranges before a sheet are held 100 000 at most, the sheet after them read and the rest said "
      "left out (they were held whole: 173 MB)", fine(info, BUDGET, 120) and "AFTER-THE-NAMED-RANGES" in md
      and "left out" in info.get("note", ""), show(info, md[-80:]))
# a cut workbook's lost sheets, as the file names them: a meta.xml that says 999 999 sheets made a marker of each, 56
# MB from a file of 10 KB, and a settings.xml whose list never ends was searched again from each opening - quadratic:
# 10.7 s at 398 KB, and the readers' process stopped with the workbook's text. The copy of an archive
# cut in its content.xml (what zip_salvage writes), read as "ods+cut"
def cut_ods(name, extra):
    rows = "".join("<table:table-row><table:table-cell><text:p>CUT-SHEET-ROW %d</text:p></table:table-cell>"
                   "<table:table-cell><text:p>%d</text:p></table:table-cell></table:table-row>" % (k, k) for k in range(300))
    content = ('<?xml version="1.0" encoding="UTF-8"?><office:document-content %s><office:body><office:spreadsheet>'
               '<table:table table:name="First">%s</table:table><table:table table:name="Second">%s' % (NS_ODS, rows, rows))
    with zipfile.ZipFile(path(name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.spreadsheet")
        for member, text in extra:
            z.writestr(member, text)
        z.writestr("content.xml", content[:-200])
    return path(name)


said313 = []
for count in (9999, 999999):
    cut_ods("lost-count.ods", [("meta.xml", '<?xml version="1.0"?><office:document-meta %s><office:meta><meta:document-'
                                'statistic meta:table-count="%d"/></office:meta></office:document-meta>' % (NS_ODS, count))])
    md, info = hostile("lost-count.ods", "ods+cut", secs=BUDGET, wall=BUDGET + 30, mb=300)
    said313.append((count, fine(info, 10, 300) and "CUT-SHEET-ROW 299" in md, md.count("[sheet · lost in the cut"),
                    "[sheet · lost in the cut · 9947 more of the 9999]" in md, show(info, md[-100:])))
check("a cut workbook whose meta.xml says 9 999 sheets names 50 lost sheets and counts the rest, and one that says "
      "999 999 (past LibreOffice's 10 000) is not believed (it made a marker of each: 56 MB)",
      said313[0][1:4] == (True, 51, True) and said313[1][1:3] == (True, 0), str(said313)[:300])
cut_ods("lost-list.ods", [("settings.xml", '<?xml version="1.0"?><office:document-settings %s><office:settings>%s'
                           '</office:settings></office:document-settings>' % (
                               NS_ODS, '<config:config-item-map-named config:name="Tables">' * 8000))])
md, info = hostile("lost-list.ods", "ods+cut", secs=BUDGET, wall=BUDGET + 30, mb=300)
check("a cut workbook whose settings.xml list never ends is read in linear time, its text whole (each opening was "
      "searched to the end: 10.7 s, and the reader stopped)", fine(info, 3, 300) and "CUT-SHEET-ROW 299" in md,
      show(info, md[-80:]))
odt("big.odt", "".join("<text:p>%s</text:p>" % ("a word of the long text " * 20) for _k in range(70000)))
md, info = hostile("big.odt", "odt", secs=60, wall=120, mb=800)
check("an ODT over its 32 MB is said to be cut at its size limit, not to be XML that breaks",
      "a word of the long text" in md and "32 MB" in info.get("note", "") and "breaks" not in info.get("note", ""),
      show(info, md))
HIDE = ('<style:style style:name="ta1" style:family="table"><style:table-properties table:display="true"/>'
        '</style:style><style:style style:name="ta2" style:family="table"><style:table-properties '
        'table:display="false"/></style:style>')


def ods_row(*texts):
    return "<table:table-row>%s</table:table-row>" % "".join(
        "<table:table-cell><text:p>%s</text:p></table:table-cell>" % t for t in texts)


p = ods("linked.ods", [
    '<table:table table:name="Own" table:style-name="ta1">%s</table:table>' % ods_row("OWN-SHEET-FACT", "3"),
    '<table:table table:name="&apos;file:///C:/work/other.ods&apos;#$Sheet1" table:style-name="ta2" '
    'table:print="false"><table:table-source table:mode="copy-results-only" xlink:href="../other.ods" '
    'table:table-name="Sheet1"/>%s</table:table>' % ods_row("CACHED-COPY-OF-ANOTHER-FILE", "1"),
    '<table:table table:name="Linked" table:style-name="ta1"><table:table-source table:mode="copy-all" '
    'xlink:href="../shown.ods"/>%s</table:table>' % ods_row("LINKED-SHEET-SHOWN", "4"),
    '<table:table table:name="HiddenOwn" table:style-name="ta2">%s</table:table>' % ods_row("HIDDEN-OWN-FACT", "5")],
    styles=HIDE)
md, note = docreaders.read(p, "ods")
check("ods: an external link's cache - a hidden sheet copied from another file - is left out; a sheet linked "
      "and shown stays, and so does a hidden sheet of its own",
      "OWN-SHEET-FACT" in md and "LINKED-SHEET-SHOWN" in md and "HIDDEN-OWN-FACT" in md
      and "CACHED-COPY" not in md and "other.ods" not in md, repr(md[:300]))
check("ods: a hidden sheet is told to be hidden at its heading, a sheet in sight is not",
      re.search(r"## HiddenOwn\n+\[sheet · hidden in the file · HiddenOwn\]\n+\| HIDDEN-OWN", md) is not None
      and md.count("hidden in the file") == 1, repr(md[-200:]))
FILTERED = ods_row("%s", "b", "c").replace("<table:table-row>", '<table:table-row table:visibility="%s">')
p = ods("filtered.ods", [
    '<table:table table:name="Filter"><table:table-column/><table:table-column table:visibility="collapse"/>'
    '<table:table-columns><table:table-column/><table:table-column table:visibility="collapse" '
    'table:number-columns-repeated="1000"/></table:table-columns>' + ods_row("ROW-ONE", "b", "c") +
    FILTERED % ("filter", "ROW-TWO") + FILTERED % ("collapse", "ROW-THREE") + ods_row("ROW-FOUR", "b", "c") +
    FILTERED % ("collapse", "ROW-FIVE") + '<table:table-row table:visibility="collapse" '
    'table:number-rows-repeated="1000"><table:table-cell/></table:table-row></table:table>'])
md, note = docreaders.read(p, "ods")
check("ods: hidden rows and columns that hold text are told at the sheet's heading, the empty ones are not",
      "[rows · hidden in the file · 2-3, 5 · Filter]" in md and "[columns · hidden in the file · B · Filter]" in md
      and "ROW-TWO" in md, repr(md))
p = ods("shapes.ods", [
    '<table:table table:name="Intro"><table:shapes><draw:frame draw:name="logo"><draw:image '
    'xlink:href="Pictures/logo.png"/><svg:title>THE LOGO</svg:title></draw:frame><draw:custom-shape><text:p>'
    'PAGE-BOX-ONE</text:p><text:p>PAGE-BOX-TWO</text:p></draw:custom-shape></table:shapes>'
    '<table:table-row><table:table-cell><text:p>Heading cell</text:p><draw:frame><draw:text-box><text:p>addresses'
    '</text:p><text:p>Projects scheduled</text:p><text:list><text:list-item><text:p>Item one</text:p>'
    '</text:list-item></text:list></draw:text-box></draw:frame></table:table-cell><table:table-cell><text:p>B1'
    '</text:p></table:table-cell></table:table-row>%s</table:table>' % ods_row("A2", "B2"),
    '<table:table table:name="Boxes only"><table:shapes><draw:frame><draw:text-box><text:p>ONLY-IN-A-BOX</text:p>'
    '</draw:text-box></draw:frame></table:shapes></table:table>'])
md, note = docreaders.read(p, "ods")
at = [md.find(x) for x in ("## Intro", "![THE LOGO](Pictures/logo.png)", "PAGE-BOX-ONE", "addresses",
                           "| Heading cell | B1 |", "## Boxes only", "ONLY-IN-A-BOX")]
check("ods: a sheet's shapes and text boxes - on its page or in a cell - are its paragraphs and pictures before its "
      "table, their words apart (they were lost, or glued into the cell: addressesProjects)",
      min(at) >= 0 and at == sorted(at) and "PAGE-BOX-TWO" in md and "Projects scheduled" in md
      and "addressesProjects" not in md and "- Item one" in md, "%s %r" % (at, md[:400]))
p = ods("comments.ods", [
    '<table:table table:name="Table_2_5">%s<table:table-row><table:table-cell office:value-type="float" '
    'office:value="1997"><office:annotation><dc:creator>Author</dc:creator><dc:date>2019-05-01T00:00:00</dc:date>'
    '<text:p>Author:</text:p><text:p>FIGURES-REMOVED: wrong routing in 1997.</text:p></office:annotation><text:p>'
    '1997</text:p></table:table-cell><table:table-cell><text:p>n/a</text:p></table:table-cell></table:table-row>'
    '<table:table-row><table:table-cell><text:p>1998</text:p></table:table-cell><table:table-cell><office:annotation>'
    '<text:p>ON-AN-EMPTY-CELL</text:p></office:annotation></table:table-cell></table:table-row></table:table>'
    % ods_row("Year", "UK"),
    '<table:table table:name="Next">%s</table:table>' % ods_row("NEXT-SHEET", "1")])
md, note = docreaders.read(p, "ods")
at = [md.find(x) for x in ("| 1997 [^1] | n/a |", "| 1998 | [^2] |", "[^1]: Author: FIGURES-REMOVED: wrong routing in 1997.",
                           "[^2]: ON-AN-EMPTY-CELL", "## Next")]
check("ods: a cell's comment is a note of its cell, after its sheet's table (comments were left out: a sheet's "
      "note on why its figures are missing went)", min(at) >= 0 and at == sorted(at) and "2019-05-01" not in md,
      "%s %r" % (at, md[:500]))

# ------------------------------------------------ RTF
R = (b"{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fswiss\\fcharset0 Arial;}{\\f1\\fcharset204 Times;}"
     b"{\\f2\\fcharset134 SimSun;}{\\f3\\fcharset2 Symbol;}}"
     b"{\\stylesheet{\\s0 Normal;}{\\s1\\outlinelevel0 heading 1;}{\\s2 heading 2;}}"
     b"{\\*\\listtable{\\list\\listtemplateid1{\\listlevel\\levelnfc0}{\\listlevel\\levelnfc23}\\listid7}}"
     b"{\\*\\listoverridetable{\\listoverride\\listid7\\listoverridecount0\\ls1}}"
     b"{\\info{\\title INFO-TITLE}}{\\header HEADER-WORD\\par}"
     b"\\pard\\s1 RTF-HEADING\\par\\pard\\s2 Second level\\par"
     b"\\pard\\plain\\f1 \\'cf\\'f0\\'e8\\'e2\\'e5\\'f2 \\uc1\\u1052\\'cc\\u1080\\'e8\\u1088\\'f0 \\f2 \\'d6\\'d0\\'ce\\'c4"
     b"\\f0  {\\v HIDDEN-WORD}{\\*\\bkmkstart b}{\\pict\\pngblip 89504e47}\\par"
     b"\\pard\\ls1\\ilvl0{\\listtext 1.\\tab}first item\\par\\pard\\ls1\\ilvl1{\\listtext\\f3 \\'b7\\tab}inner item\\par"
     b"\\pard\\ls1\\ilvl0{\\listtext 2.\\tab}second item\\par"
     b"\\pard\\trowd\\cellx3000\\cellx6000\\cellx9000\\intbl{\\b TASK}\\cell NUMBER\\cell STRING\\cell\\row"
     b"\\trowd\\cellx6000\\cellx9000\\intbl Wide label\\cell -\\cell\\row"
     b"\\pard See{\\super\\chftn}{\\footnote\\pard\\plain{\\super\\chftn} RTF-NOTE text.}"
     b" and {\\field{\\*\\fldinst{HYPERLINK \"https://example.org/r\"}}{\\fldrslt{the site}}}"
     b" and {\\field{\\*\\fldinst{HYPERLINK \\\\l \"_Toc1\"}}{\\fldrslt{inside}}}.\\par"
     b"\\pard after \\bin3 {}}x\\par}")
md, note = docreaders.read(rtf("doc.rtf", R), "rtf")
check("rtf: headings from the style sheet, by outline level and by name",
      "# RTF-HEADING" in md and "## Second level" in md, "")
check("rtf: a font's code page (cp1251, GBK) and \\u with its fallback skipped",
      "Привет Мир" in md and "中文" in md and "Ìèð" not in md, repr(md[:200]))
check("rtf: hidden text, the info group, a header, a picture's data, a bookmark left out",
      not any(w in md for w in ("HIDDEN-WORD", "INFO-TITLE", "HEADER-WORD", "89504e47", "bkmk")), "")
check("rtf: lists from \\listtext, numbered and bulleted, nested",
      "1. first item\n   - inner item\n2. second item" in md, "")
form, _n = docreaders.read(rtf("form.rtf", b"{\\rtf1\\pard\\trowd\\cellx3000\\cellx6000\\cellx9000\\intbl Name\\cell\\cell Owner\\cell\\row"
                               b"\\trowd\\cellx3000\\cellx6000\\cellx9000\\intbl A\\cell\\cell B\\cell\\row\\pard\\par}"), "rtf")
check("rtf: a form's empty column stands", form == "| Name |  | Owner |\n| --- | --- | --- |\n| A |  | B |", repr(form))
check("rtf: a table on its columns - a cell over two columns, a '-' left as it is",
      "| **TASK** | NUMBER | STRING |" in md and "| Wide label |  | - |" in md, "")
check("rtf: a footnote at the end, a hyperlink as a link, an inside link as its words",
      "See[^1]" in md and "[^1]: RTF-NOTE text." in md and "[the site](https://example.org/r)" in md
      and "inside" in md and "_Toc1" not in md, "")
check("rtf: \\binN data jumped over, braces in it and all", "after x" in md, repr(md[-60:]))
md, note = docreaders.read(rtf("signs.rtf", b"{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0\\fcharset0 Arial;}{\\f1\\fcharset2 Symbol;}"
                               b"{\\f2\\fcharset2 Wingdings;}}3,9{\\field{\\*\\fldinst SYMBOL 180 \\\\f \"Symbol\" \\\\s 12}{\\fldrslt}}10 "
                               b"{\\field{\\*\\fldinst SYMBOL 0x6d \\\\f \"Symbol\"}{\\fldrslt {\\f1 m}}}g "
                               b"{\\f1 a\\'b3b} {\\f2\\'e0} {\\field{\\*\\fldinst SYMBOL 65 \\\\f \"Arial\"}} end\\par}"), "rtf")
check("rtf: a sign of the Symbol font, in a SYMBOL field or typed, is its character, once",
      md == "3,9\u00d710 \u03bcg \u03b1\u2265\u03b2 \u2192 A end", repr(md))
md, note = docreaders.read(rtf("garbage.rtf", b"{\\rtf1 " + bytes(range(256)) * 400 + b"}"), "rtf")
check("rtf: binary data after {\\rtf1 is not taken for text",
      md == "" and note.startswith("not text"), repr(note))

# ------------------------------------------------ raised figures: one rule for every reader (docreaders.raised)
RAISED = (          # {what is raised}; as it is read
    ("10{6} K", "10^6 K"), ("10{\u2212}{23}", "10^\u221223"), ("2019{3}", "2019^3"), ("5%{1}", "5%^1"), ("SO4{2-}", "SO4^2-"),
    ("England{1,5} and", "England^1,5 and"), ("word.{12} Next", "word.^12 Next"), ("**bold**{2}", "**bold**^2"), ("mc{2}", "mc^2"),
    ("Smith {1}, Jones {2}", "Smith ^1, Jones ^2"), ("the {14}C", "the ^14C"), ("\u8aac\u660e{1}", "\u8aac\u660e^1"), ("Total{ 1}", "Total ^1"),
    ("2{3}3{2}", "2^(3)3^2"), ("10{1/2}", "10^(1/2)"), ("word{1)}", "word^1)"),
    ("10{*6*} K", "10^6 K"), ("Hepatitis B{2,3}", "Hepatitis B^2,3"), ("(a / b){2/3}", "(a / b)^(2/3)"),
    # a letter at a number or a bracket: a power, a table's note; not what may be an ordinal
    ("use 2{N} times", "use 2^N times"), ("by 2{\u03c6}.", "by 2^\u03c6."), ("10{i} to 10{i+1} as", "10^i to 10^(i+1) as"), ("2{*n*}", "2^n"), ("10{\u2212n}", "10^\u2212n"),
    ("2{k\u22121} + 1", "2^(k\u22121) + 1"), ("(1 + r){n}", "(1 + r)^n"), ("35.8{a}", "35.8^a"), ("8.63{b}", "8.63^b"), ("the 2{e} time", "the 2e time"),
    ("1{a} and 3{o}", "1a and 3o"), ("20{th}", "20th"), ("*2*{*nd*}", "*2**nd*"), ("x{n}", "xn"), ("England{a}", "Englanda"),
    # as a line has them without a sign: a unit's power, a letter's, a sign's; what is no figure; a figure with nothing before it
    ("5 m{3}", "5 m3"), ("km{2}", "km2"), ("\u043a\u043c{2}", "\u043a\u043c2"), ("x{2}", "x2"), ("s{-1}", "s-1"), ("Ca{2+}", "Ca2+"), ("1{st}", "1st"),
    ("1{er}", "1er"), ("word{\\*}", "word\\*"), ("{1} Source", "1 Source"), ("a\n{4} b", "a\n4 b"), ("a | {3} x", "a | 3 x"), ("Note: {1} x", "Note: 1 x"),
    ("1. {2} x", "1. 2 x"), ("no {} figure", "no {} figure"))
got = [(a, docreaders.raised_figures(a.replace("{", docreaders.UP).replace("}", docreaders.UP_END) if "{}" not in a else a)) for a, _b in RAISED]
check("a raised figure has ^ where it would join a number or a word, and none where a line is written without",
      [g for _a, g in got] == [b for _a, b in RAISED], str([x for x, y in zip(got, RAISED) if x[1] != y[1]]))
got = [docreaders.raised_figures("its measures." + docreaders.up(t) + " and") for t in ("2 [Note]", "2,3 (see below)", "[Note]", "2 Note", "2nd [Note]")]
check("... a note's figure raised together with a word in brackets has it too (the Bank of Japan's `measures.2 [Note]`)",
      got == ["its measures." + t + " and" for t in ("^2 [Note]", "^2,3 (see below)", "[Note]", "2 Note", "2nd [Note]")], str(got))
RAISES = '<style:style style:name="%s" style:family="text"><style:text-properties style:text-position="%s"/></style:style>'
md, note = docreaders.read(odt("raised.odt", '<text:p>10<text:span text:style-name="U">6</text:span> K in CO<text:span text:style-name="D">2'
                               '</text:span>, 5 km<text:span text:style-name="U">2</text:span></text:p>',
                               RAISES % ("U", "super 58%") + RAISES % ("D", "sub 58%")), "odt")
check("odt: a raised figure is told from the number it stands at, a lowered one is as it was", md == "10^6 K in CO2, 5 km2", repr(md))
SIGNS = "<text:p>%s</text:p>" % '<text:span text:style-name="U">%s</text:span> The authors contributed equally</text:p><text:p>'
md, note = docreaders.read(odt("signs.odt", SIGNS % "#" + SIGNS % "+" + SIGNS % "-" + SIGNS % "&gt;", RAISES % ("U", "super 58%")), "odt")
check("odt: a raised sign that begins a line is escaped as any other: no heading, list or quote of it",
      [ln[:3] for ln in md.split("\n\n") if ln] == ["\\# ", "\\+ ", "\\- ", "\\> "], repr(md))
md, note = docreaders.read(rtf("raised.rtf", b"{\\rtf1\\ansi 10{\\super 6} K, 10{\\up6\\fs16 -3} and England\\super 1\\nosupersub  has {\\b 7}{\\sub 2}; "
                               b"3{\\super\\plain 4}\\par}"), "rtf")
check("rtf: the same, by \\super and by \\up", md == "10^6 K, 10^-3 and England^1 has **7**2; 34", repr(md))
md, note = docreaders.read(epub("raised.epub", [("c1.xhtml", '<p>10<sup>6</sup> K, 1<sup>st</sup>, 10<span style="vertical-align: super">7</span>, '
                                                 'H<sub>2</sub>O, 10<sup><i>8</i></sup> K, England<sup><b>1</b></sup>, 10<sup><i>-6</i></sup></p>')]), "epub")
check("epub: the same, by <sup> and by its style, an italic figure too", md == "10^6 K, 1st, 10^7, H2O, 10^8 K, England^1, 10^-6", repr(md))

# ------------------------------------------------ hostile files
data = open(path("book.epub"), "rb").read()
open(path("cut.epub"), "wb").write(data[:len(data) // 2])
(md, note), secs = timed(docreaders.read, path("cut.epub"), "epub")
check("hostile: a cut archive is named, not a crash", md == "" and "not a whole archive" in note, repr(note))
p = odt("broken.odt", "<text:p>BEFORE-BREAK</text:p><text:p>after</text:bogus>")
md, note = docreaders.read(p, "odt")
check("hostile: XML that breaks keeps what came before it", "BEFORE-BREAK" in md and "breaks" in note, repr(note))
LAUGHS = ('<!DOCTYPE l [<!ENTITY a "aaaaaaaaaa">' + "".join(
    '<!ENTITY %s "%s">' % (chr(98 + i), ("&%s;" % chr(97 + i)) * 10) for i in range(8)) + ']>')
p = odt("laughs.odt", "", raw='<?xml version="1.0"?>%s<office:document-content %s><office:body><office:text>'
        '<text:p>&i;</text:p></office:text></office:body></office:document-content>' % (LAUGHS, NS))
(md, note), secs = timed(docreaders.read, p, "odt")
check("hostile: an entity bomb is refused (a DOCTYPE)", md == "" and "DOCTYPE" in note and secs < 2,
      "%.2fs %r" % (secs, note))
head = ('<?xml version="1.0"?><office:document-content %s><office:body><office:text><text:p>BOMB-START'
        % NS).encode()


def bomb():
    yield head
    for _ in range(64):
        yield b" " * (1 << 20)
    yield b"</text:p></office:text></office:body></office:document-content>"


p = odt("bomb.odt", None, raw=bomb())
(md, note), secs = timed(docreaders.read, p, "odt")
check("hostile: a part that unpacks past the limit is read up to it, quickly",
      "over the size limit" in note and secs < 5, "%.2fs %r" % (secs, note[:80]))
os.environ["READ_PAGE_CACHE"] = os.path.join(TMP, "cache")        # readpage's own folders: ours
import readpage                              # noqa: E402
got, secs = timed(attempt, docreaders.odf_plain, p)
check("the plain OpenDocument reader (when a reader breaks) reads a part past the limit up to it, and says so",
      isinstance(got, tuple) and "BOMB-START" in got[0] and secs < 5 and "size limit" in got[1],
      "%.2fs %r" % (secs, got if not isinstance(got, tuple) else (got[0][:40], got[1])))
p = epub("deep.epub", [("c1.xhtml", "<div><span>" * 50000 + "DEEP" + "</span></div>" * 50000)], nav=False)
(md, note), secs = timed(docreaders.read, p, "epub")
check("hostile: 50 000 nested elements in a page, read in seconds", "DEEP" in md and secs < 10, "%.2fs" % secs)
(md, note), secs = timed(docreaders.read, rtf("braces.rtf", b"{\\rtf1 " + b"{" * 300000 + b"x" + b"}" * 300000 +
                                               b" END}"), "rtf")
check("hostile: 300 000 nested RTF groups, read in seconds", "END" in md and secs < 10, "%.2fs" % secs)
src = zipfile.ZipFile(path("book.epub"))
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for i in src.infolist():
        z.writestr(i, src.read(i))
src.close()                                                 # Windows keeps the folder of a file left open
raw = bytearray(buf.getvalue())
k = raw.find(b"OEBPS/c2.xhtml") + 30
raw[k:k + 40] = bytes(b ^ 0x5A for b in raw[k:k + 40])
open(path("damaged.epub"), "wb").write(bytes(raw))
md, note = docreaders.read(path("damaged.epub"), "epub")
check("hostile: a damaged part is named, in quotes, the others read", "CHAPTER-ONE" in md
      and "could not be unpacked (\"OEBPS/c2.xhtml\")" in note,
      repr(note))
try:
    readpage.zip_images(path("damaged.epub"), TMP)
    check("hostile: a damaged part does not stop the pictures' order (was: internal error)", True, "")
except Exception as e:                                         # noqa: BLE001
    check("hostile: a damaged part does not stop the pictures' order (was: internal error)", False, repr(e))

# ------------------------------------------------ hostile files: each small, each read in a child
TRAP = "<p>Before the trap: the book's own words.</p>"
TRAP_ODT = "<text:p>Before the trap: the document's own words.</text:p>"
TRAP_RTF = b"{\\rtf1\\ansi Before the trap: the document's own words.\\par "

# what a table builds is capped per table and per document, not per cell or row
row = "<tr>" + '<td rowspan="512" colspan="64">x</td>' * 5 + "</tr>"
epub("spans.epub", [("c1.xhtml", TRAP + "<table>" + row * 20 + "</table>")], nav=False)
md, info = hostile("spans.epub", "epub")
check("an EPUB table whose every cell spans 512 rows and 64 columns stays small (1 KB took 494 MB)",
      fine(info, 3, 80) and "Before the trap" in md and len(md) < 1000000, show(info, md))
row = ('<table:table-row table:number-rows-repeated="64">' + '<table:table-cell table:number-columns-repeated="64">'
       '<text:p>x</text:p></table:table-cell>' * 8 + '</table:table-row>')
odt("repeats.odt", TRAP_ODT + "<table:table>" + row * 313 + "</table:table>")
md, info = hostile("repeats.odt", "odt")
check("an ODT table of rows and cells repeated 64 times each stays small (4.5 KB took 40 s, 164 MB out)",
      fine(info, 3, 120) and "Before the trap" in md and len(md) < 3000000 and "cut" in info.get("note", ""),
      show(info, md))
# a sheet repeats what it holds without the ODT's 64: what it builds is the grid's caps alone
row = ('<table:table-row table:number-rows-repeated="1000000">' + '<table:table-cell table:number-columns-repeated='
       '"100000"><text:p>x</text:p></table:table-cell>' * 8 + '</table:table-row>')
odf("repeats.ods", "application/vnd.oasis.opendocument.spreadsheet",
    '<office:spreadsheet>' + ''.join('<table:table table:name="S%d">%s</table:table>' % (k, row * 50)
                                     for k in range(20)) + '</office:spreadsheet>')
md, info = hostile("repeats.ods", "ods")
check("an ODS of 20 sheets of rows and cells repeated a million and 100 000 times stays small, and says it is cut",
      fine(info, 3, 150) and len(md) < 6000000 and "cut" in info.get("note", ""), show(info, md))
# the caps count cells, and a repeat copies a cell's text: one cell of 64 KB repeated in 1 024 columns and 1 000
# rows, 1 KB of file, is 16 GB of text (2 GB in 8 s here, and macOS has no limit to stop it)
row = ('<table:table-row table:number-rows-repeated="1000"><table:table-cell table:number-columns-repeated="1024">'
       '<text:p>%s</text:p></table:table-cell></table:table-row>' % ("x" * 65536))
odf("big-cells.ods", "application/vnd.oasis.opendocument.spreadsheet",
    '<office:spreadsheet><table:table table:name="Big">%s</table:table></office:spreadsheet>' % row)
md, info = hostile("big-cells.ods", "ods", wall=60, mb=400)
check("an ODS that repeats a 64 KB cell 1 024 times in 1 000 rows stays small, and says it is cut",
      fine(info, 10, 400) and len(md) < 80000000 and "cut" in info.get("note", ""), show(info, md))
md, info = scaled(lambda n: rtf("cellx.rtf", TRAP_RTF + b"\\trowd\\cellx9000000" +
                                b"".join(b"\\cellx%d" % (20 * (k + 1)) for k in range(n)) +
                                b"\\intbl a\\cell\\row" * n + b"\\pard after\\par}"), "rtf", 750, 3000)
check("an RTF row of 3 000 borders over 3 000 rows is read in linear time (4 000 took 15.9 s)",
      fine_scaled(info, 120) and "Before the trap" in md and "after" in md, show(info, md))
odt("spaces.odt", "<text:p>a%sb</text:p>" % ('<text:s text:c="200"/>' * 50000))
md, info = hostile("spaces.odt", "odt")
check("50 000 runs of 200 spaces in an ODT do not make 10 MB of them", fine(info, 3) and len(md) < 2000000,
      show(info, md))

# no scan is quadratic - tags that never close, a long spine, the tree builder's rules
md, info = scaled(lambda n: epub("noteref.epub", [("c1.xhtml", xhtml(TRAP) + "<a " * n)], nav=False, raw=True),
                  "epub", 2500, 10000)
check("a chapter ending in 10 000 unclosed <a is read in linear time (100 KB took 87.5 s)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))
md, info = scaled(lambda n: epub("opf.epub", [("c1.xhtml", TRAP)], nav=False,
                                 opf='<?xml version="1.0"?><package><manifest>' + "<item " * n),
                  "epub", 10000, 40000)
check("an OPF of 40 000 unclosed <item is read in linear time (400 KB took 20.6 s)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))
md, info = scaled(lambda n: epub("container.epub", [("c1.xhtml", TRAP)], nav=False,
                                 container='<?xml version="1.0"?><container>' + "<rootfile " * n),
                  "epub", 7500, 30000)
check("a container of 30 000 unclosed <rootfile is read in linear time (400 KB took 12.4 s)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))


def spine(n):
    items = "".join('<item id="i%d" href="p%d.xhtml" media-type="application/xhtml+xml"/>' % (k, k) for k in range(n))
    refs = "".join('<itemref idref="i%d"/>' % k for k in range(n))
    return epub("spine.epub", [("p0.xhtml", TRAP)], nav=False,
                opf='<?xml version="1.0"?><package><manifest>%s</manifest><spine>%s</spine></package>' % (items, refs))


md, info = scaled(spine, "epub", 7500, 30000)
check("a spine of 30 000 distinct parts is read in linear time (40 000 took 13.9 s)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))
md, info = scaled(lambda n: epub("button.epub", [("c1.xhtml", TRAP + "<p>open<button>" + "<span>" * n + "<hr>" * (n // 10))],
                                 nav=False), "epub", 12500, 50000)
check("an open <p> under a <button>, 50 000 deep, then 5 000 tags that close a <p> (each walked the stack)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))
md, info = scaled(lambda n: epub("stray.epub", [("c1.xhtml", TRAP + "<p>" + ("a" * 30 + "</x>") * n + "</p>")], nav=False),
                  "epub", 50000, 200000)
check("200 000 stray end tags in a 6 MB paragraph: its text is not copied again at each of them",
      fine_scaled(info) and "aaaa" in md, show(info, md))
md, info = scaled(lambda n: epub("feeds.epub", [("c1.xhtml", TRAP + "<p>" + "<a " * n + "></p>")], nav=False),
                  "epub", 350000, 1400000)
# (it was 3 s and 200 MB, then 6 s and 250 MB: a macOS 26 runner peaked at 201 MB in 1.2 s, a macOS Intel runner took
# 4.1 s and then 3.2 s of a 3 s budget, 2026-11-21. Before the fix the read took 2.5 s on Python 3.13 and 19.7 s on
# 3.9: 1 MB and 4 MB are read on the same machine, a ratio near 4 is linear, near 16 is not)
check("one tag 4 MB long is not scanned again at every 64 KB the parser is fed (4 MB in under 8 times 1 MB)",
      fine_scaled(info, 250) and "Before the trap" in md, show(info, md))

# a run of unclosed ![ is linear, and a book's own Markdown characters stay text
md, info = scaled(lambda n: epub("pics.epub", [("c1.xhtml", TRAP + "<p>" + "![" * n + "</p>")], nav=False),
                  "epub", 2500, 10000)
check("a paragraph of 10 000 unclosed ![ is read in linear time (40 KB took 32.7 s)",
      fine_scaled(info) and "Before the trap" in md, show(info, md))
got, note, linear = scaled_call(lambda s: pictures.links(s[0]) + pictures.links(s[1]),
                                lambda n: ("![" * n, "![](" * n), 2000, 8000)
check("the picture pass is linear on 8 000 unclosed ![ and on 8 000 ![]( (16 KB took 2.2 and 4.5 s)",
      got == [] and linear, note)
got, note, linear = scaled_call(pictures.links, lambda n: "x\n" + "\n" * n + "![a](b.png)", 7500, 30000)
check("30 000 blank lines cost the picture pass's fence scan nothing (it was quadratic)",
      len(got) == 1 and linear, note)
p = epub("literal.epub", [("c1.xhtml", '<p><a href="http://example.org/spi"><img src="images/spi.png" alt="SPI"/>'
                                          '</a></p><p>A literal ![x](y), *****, [z] and _w_.</p>')], nav=False)
md, note = docreaders.read(p, "epub")
links = pictures.links(md)
check("a book's literal ![x](y), *****, [z] and _w_ stay text (they became a picture and emphasis)",
      "!\\[x\\](y)" in md and "\\*\\*\\*\\*\\*" in md and "\\[z\\]" in md and "\\_w\\_" in md and len(links) == 1,
      repr(md[-120:]))
check("a linked picture keeps its address", "[![SPI](OEBPS/images/spi.png)](http://example.org/spi)" in md,
      repr(md[:120]))

# long RTF lists - one join, a level within RTF's 0-8
md, info = scaled(lambda n: rtf("list.rtf", TRAP_RTF + b"\\ls1 " + b"An item of a long list, forty-some characters\\par " * n +
                                b"}"), "rtf", 10000, 40000)
check("an RTF list of 40 000 items is read in linear time (100 000 took 60 s, past the deadline)",
      fine_scaled(info) and md.count("- An item") == 40000, show(info, md))
rtf("ilvl.rtf", TRAP_RTF + b"\\ls1 " + b"".join(b"\\ilvl%d item\\par " % k for k in range(2000)) + b"}")
md, info = hostile("ilvl.rtf", "rtf")
check("\\ilvl0 to \\ilvl1999 do not indent 2 000 levels deep (4 000 gave 16 MB of spaces)",
      fine(info, 2) and md.count("item") == 2000 and len(md) < 200000, show(info, md))
md, info = scaled(lambda n: rtf("counters.rtf", TRAP_RTF + b"".join(b"\\pard\\ls%d{\\listtext 1.\\tab}x\\par " % k
                                                                    for k in range(n)) + b"}"), "rtf", 5000, 20000)
check("20 000 numbered lists of their own are counted in linear time (each looked at every other)",
      fine_scaled(info) and md.count("1. x") == 20000, show(info, md))

# the DOCTYPE guard through a newline, a BOM, UTF-16, a space; in a formula and in styles.xml
BODY = ("<office:document-content %s><office:body><office:text>%s<text:p>&i;</text:p></office:text></office:body>"
        "</office:document-content>" % (NS, TRAP_ODT))
for label, content in (("a newline", '<?xml version="1.0"?>\n' + LAUGHS + BODY),
                       ("a BOM", "﻿" + '<?xml version="1.0"?>' + LAUGHS + BODY),
                       ("UTF-16", ('<?xml version="1.0" encoding="UTF-16"?>' + LAUGHS + BODY).encode("utf-16")),
                       ("a space", " " + LAUGHS + BODY)):
    odt("doctype.odt", "", raw=content)
    md, info = hostile("doctype.odt", "odt", mb=200)
    check("a DOCTYPE after %s is refused before expat reads it" % label,
          fine(info, 2) and md == "" and "DOCTYPE" in info.get("note", ""), show(info, md))
odt("formula.odt", TRAP_ODT + '<text:p><draw:frame><draw:object xlink:href="./Object 1"/></draw:frame></text:p>',
    extra=[("Object 1/content.xml", '<?xml version="1.0"?>\n' + LAUGHS.replace("<!DOCTYPE l", "<!DOCTYPE math") +
            '<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>&i;</mi></math>')])
md, info = hostile("formula.odt", "odt", mb=200)
check("a formula that declares a DOCTYPE is left out, and the note says so (it went silently)",
      fine(info, 2) and "Before the trap" in md and "DOCTYPE" in info.get("note", ""), show(info, md))
odt("styles.odt", TRAP_ODT, extra=[("styles.xml", '<?xml version="1.0"?>\n' + LAUGHS +
                                       "<office:document-styles %s>&i;</office:document-styles>" % NS)])
md, info = hostile("styles.odt", "odt", mb=200)
check("a styles.xml that declares a DOCTYPE is left out, and the note says so (it went silently)",
      fine(info, 2) and "Before the trap" in md and "DOCTYPE" in info.get("note", ""), show(info, md))
p = odt("plain.odt", "", raw='<?xml version="1.0"?>\n' + LAUGHS + BODY)
got = attempt(docreaders.odf_plain, p)
check("the plain OpenDocument reader refuses the DOCTYPE too, and says so",
      isinstance(got, tuple) and got[0] == "" and "DOCTYPE" in got[1], repr(got))
for kind, mime in (("ods", "spreadsheet"), ("odp", "presentation")):
    odf("doctype." + kind, "application/vnd.oasis.opendocument." + mime, "", raw='<?xml version="1.0"?>\n' + LAUGHS + BODY)
    md, info = hostile("doctype." + kind, kind, mb=200)
    check("an %s that declares a DOCTYPE is refused, in the readers' process" % kind.upper(),
          fine(info, 2) and md == "" and "DOCTYPE" in info.get("note", ""), show(info, md))

# one bad element loses that element, not the document; what is lost is named
p = epub("table.epub", [("c1.xhtml", "<p>Chapter one.</p>"),
                           ("c2.xhtml", "<table>" + "<div>" * 1500 + "DEEP-CELL" + "</div>" * 1500 + "</table>")])
md, note = docreaders.read(p, "epub")
check("a table holding 1 500 nested <div> keeps the book, the cell's words too (was: the reader failed)",
      "Chapter one." in md and "DEEP-CELL" in md, repr(note))
p = epub("ul.epub", [("c1.xhtml", "<p>Chapter one.</p>"), ("c2.xhtml", "<ul>" * 1500 + "<li>DEEP-ITEM</li>" +
                                                                 "</ul>" * 1500)])
md, note = docreaders.read(p, "epub")
check("1 500 <ul> nested in each other keep the book (was: the reader failed)",
      "Chapter one." in md and "DEEP-ITEM" in md, repr(note))
for label, body in (("lists", "<text:list><text:list-item>" * 1200 + "<text:p>DEEP</text:p>" +
                     "</text:list-item></text:list>" * 1200),
                    ("cells", "<table:table><table:table-row><table:table-cell>" * 1200 + "<text:p>DEEP</text:p>" +
                     "</table:table-cell></table:table-row></table:table>" * 1200),
                    ("draw:a", "<text:p>" + "<draw:a>" * 1200 + "DEEP" + "</draw:a>" * 1200 + "</text:p>")):
    md, note = docreaders.read(odt("nested.odt", TRAP_ODT + body), "odt")
    check("ODT %s nested 1 200 deep keep the document (was: the reader failed)" % label,
          "Before the trap" in md and "DEEP" in md, repr(note))
p = epub("bogus.epub", [("c1.xhtml", "<p>Chapter one.</p>"), ("c2.xhtml", "<p>two</p><![bogus[ x ]]><p>AFTER</p>")])
md, note = docreaders.read(p, "epub")
check("a bogus <![x[ section keeps the book (Python 3.8 and 3.13.2: the reader failed)",
      "Chapter one." in md and "AFTER" in md, repr(note))
for esc in (b"\\u1114112", b"\\u-70000"):
    md, note = docreaders.read(rtf("u.rtf", TRAP_RTF + b"one bad escape " + esc + b" ends it\\par AFTER}"), "rtf")
    check("an RTF escape %s out of Unicode's range is one U+FFFD (was: the reader failed)" % esc.decode(),
          "Before the trap" in md and "AFTER" in md and "�" in md, repr(note))
real = docreaders._Html.blocks


def broken(self, el, depth=0):
    if self.doc.endswith("c2.xhtml"):
        raise ValueError("a part that breaks")
    return real(self, el, depth)


docreaders._Html.blocks = broken
try:
    md, note = docreaders.read(path("book.epub"), "epub")
finally:
    docreaders._Html.blocks = real
check("a part whose reading breaks is named, and the parts around it are read",
      "CHAPTER-ONE" in md and "ENDNOTE-TEXT" in md and "c2.xhtml" in note, repr(note))

# RTF runs that pile up, emphasis many levels deep, the first loop's clock, the --download promise
rtf("runs.rtf", b"{\\rtf1\\ansi " + b"x\\b x\\b0 " * 400000 + b"}")
md, info = hostile("runs.rtf", "rtf")
check("800 000 runs before one \\par take little memory (2 million took 904 MB)", fine(info, 4, 80), show(info, md))
got, note, linear = scaled_call(docreaders._marks, lambda n: "a" + "\x0e/*\x0f" * n + "\x0e*\x0f" * n + "b", 5000, 20000)
check("20 000 levels of emphasis side by side are joined in one pass (it was one pass a level)",
      got == "ab" and linear, "%s %r" % (note, got[:20]))
got, note, linear = scaled_call(docreaders._one_line, lambda n: "\xa0 " * n + "x", 10000, 40000)
check("a run of 40 000 no-break spaces is one line in linear time (it was quadratic)", got.endswith("x") and linear,
      note)
epub("parts.epub", [("p%05d.xhtml" % k, "<p>part %d</p>" % k) for k in range(20000)], nav=False)
(md, note), secs = timed(docreaders.read, path("parts.epub"), "epub", time.time() - 1)
check("a book out of time stops at once, and does not promise --download for 0 parts read",
      secs < 2 and "time ran out" in note and "--download" not in note, "%.2fs %r" % (secs, note))   # 0.38 s on a macOS Intel runner
# the archive's background read (archived_text -> doc_text) wrote the read's own word on a broken archive
seen = {}


def other_thread():
    readpage._ZIPS["read"] = {"how": "cut"}
    seen["other"] = readpage._ZIPS.get("read")


readpage._ZIPS.clear()
worker = __import__("threading").Thread(target=other_thread)
worker.start()
worker.join()
check("another thread's broken archive is its own, not the read's (they were shared)",
      readpage._ZIPS.get("read") is None and seen.get("other"), "%r" % readpage._ZIPS.get("read"))

# an archive's parts are read with a size cap of their own
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("mimetype", b"application/epub+zip" + b" " * (60 << 20))
    z.writestr("OEBPS/content.opf", "<package/>")
got, secs, peak = peak_alloc(readpage.zip_subtype, buf.getvalue())
check("an archive's mimetype that unpacks to 60 MB is read up to its first bytes", got == "epub" and peak < 10,
      "%s %.2fs, %.0f MB" % (got, secs, peak))

# ------------------------------------------------ the CLI: these readers, with a machine's own pandoc there or not
for name, fact in (("book.epub", "ENDNOTE-TEXT"), ("doc.odt", "ODT-NOTE"), ("doc.rtf", "RTF-NOTE"),
                   ("sheet.ods", "ONE-COLUMN-NOTE"), ("deck.odp", "SPEAKER-NOTE")):
    r = run_read(path(name), env={"READ_PAGE_SKIP": "browser", "READ_PAGE_TRACE": "1"})
    text = r.file("content.md")
    # our reader's own words: another engine that reads the file must not pass for it (a reader that failed on
    # every EPUB passed here where PyMuPDF read the book)
    check("cli: %s is read by our reader, its notes too" % name,
          r.manifest.get("status") == "ok" and fact in text and re.search(rb"event=document\.own \S+ words=[1-9]",
                                                                          r.err) is not None,
          "%s %r %s" % (r.manifest.get("status"), text[:60], (re.findall(rb"event=document\.own [^\n]*", r.err)
                                                            or [b""])[0][:120]))

# ------------------------------------------------ the readers in a process of their own, on one clock
readpage.budget.start(readpage.budget.SECONDS)
DOCS = getattr(readpage, "_DOCS", {})             # the read's converter clock (the old code had none)
DOCS["spent"] = 0.0
got = attempt(readpage.own_doc, path("doc.rtf"), "rtf")
check("a document is read in a process of its own", isinstance(got, tuple) and "RTF-NOTE" in got[0],
      repr(got)[:120])
# its process starts with -I, without this folder on its path: a part that declares its encoding (nearly every
# EPUB's, `<?xml ... encoding="utf-8"?>`) had the reader fail on `import intl`, and the read fell to another
# engine or to nothing (2026-11-22)
got = attempt(readpage.own_doc, path("book.epub"), "epub")
check("an EPUB whose parts declare their encoding is read in the reader's own process (was: No module named "
      "'intl')", isinstance(got, tuple) and "ENDNOTE-TEXT" in got[0] and "reader failed" not in got[1],
      repr(got)[:160])
os.environ["READ_PAGE_TEST_DOC_SLEEP"] = "30"
DOCS["spent"] = readpage.CONVERTER_TIMEOUT - 1.5
got, secs = timed(attempt, readpage.own_doc, path("doc.rtf"), "rtf")
check("a reader still at work when the converter's time is up is stopped, and the note says so",
      isinstance(got, tuple) and got[0] == "" and "did not finish" in got[1] and secs < 4, "%.1fs %r" % (secs, got))
DOCS["spent"] = readpage.CONVERTER_TIMEOUT
got, secs = timed(attempt, readpage.own_doc, path("doc.rtf"), "rtf")
check("with the read's converter time spent on other documents, the next is not read, and named so",
      isinstance(got, tuple) and got[0] == "" and "not read" in got[1] and secs < 0.5, "%.1fs %r" % (secs, got))
with zipfile.ZipFile(path("two.zip"), "w") as z:
    z.write(path("doc.rtf"), "one.rtf")
    z.write(path("doc.rtf"), "two.rtf")
r = run_read(path("two.zip"), env={"READ_PAGE_SKIP": "pandoc,browser", "READ_PAGE_TEST_DOC_SLEEP": "30"})
text = r.file("content.md")
check("a ZIP's documents share the converter's 10 s: the first is stopped at them, the second not read",
      r.seconds < 18 and "did not finish" in text and "two.rtf" in text and "not read" in text,
      "%.1fs %r" % (r.seconds, text[-300:]))
os.environ.pop("READ_PAGE_TEST_DOC_SLEEP")
HOW = "a Job Object" if os.name == "nt" else "RLIMIT_AS"
if sys.platform == "darwin":
    check.skip("the readers' process cannot take more memory than its limit", "macOS holds to no such limit")
else:
    # Windows had no limit (RLIMIT_AS is Linux's): a Job Object's process memory limit is
    code = ("import sys; sys.path.insert(0, %r); import docreaders; set_ = docreaders._limit_memory(200 << 20); "
            "small = bytearray(100 << 20); print('SET' if set_ else 'NOT SET', flush=True); x = bytearray(400 << 20)"
            % SCRIPTS)
    p = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code], capture_output=True, timeout=60)
    check("the readers' process cannot take more memory than its limit (%s), and takes what is under it" % HOW,
          p.returncode != 0 and b"MemoryError" in p.stderr and b"SET" in p.stdout and b"NOT" not in p.stdout,
          "%r %r" % (p.stdout[-40:], p.stderr[-160:]))
    r = run_read(path("doc.rtf"), env={"READ_PAGE_SKIP": "browser", "READ_PAGE_TRACE": "1"})
    check("... and the read's trace says the process's memory is held (a limit the OS refused went unsaid)",
          b"event=document.own" in r.err and b"memory=held" in r.err,
          repr([ln for ln in r.err.splitlines() if b"document.own" in ln][:1]))


def out_of_memory(*_a, **_k):
    raise MemoryError()


real_odt = docreaders.odt_md
docreaders.odt_md = out_of_memory
try:
    md, note = docreaders.read(path("doc.odt"), "odt")
finally:
    docreaders.odt_md = real_odt
check("a reader that runs out of memory says so, and its plain text is the answer (the note read \"MemoryError: ;\")",
      "ran out of memory" in note and "plain text" in note and md.strip(), repr(note))


# ------------------------------------------------ a cut archive read from its members' headers
class Unseekable(io.RawIOBase):
    """What zipfile writes to when it cannot seek: each member's CRC and sizes after its data."""
    def __init__(self):
        self.buf = io.BytesIO()

    def writable(self):
        return True

    def write(self, b):
        return self.buf.write(b)


def cut_archive(name, members, descriptor=False, chunk=1 << 20):
    """An archive of `members` - [(name, bytes, or (a block, times) written in pieces)] - with its
    table of contents cut off; deflated, and with descriptor=True each member's sizes after its data."""
    sink = Unseekable() if descriptor else io.BytesIO()
    with zipfile.ZipFile(sink, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in members:
            if isinstance(data, tuple):
                with z.open(n, "w", force_zip64=True) as fh:
                    for _ in range(data[1]):
                        fh.write(data[0])
            else:
                z.writestr(n, data)
        cut = sink.tell() if not descriptor else len(sink.buf.getvalue())
    raw = (sink.buf if descriptor else sink).getvalue()
    with open(path(name), "wb") as fh:
        fh.write(raw[:cut])                    # where its table of contents would start
    return name


md, info = scaled(lambda n: cut_archive("many.zip", [("m%05d.txt" % k, b"x") for k in range(n)]), "zip", 2500, 10000)
got = json.loads(md) if md.startswith("{") else {}
check("a cut archive of 10 000 members is read in linear time, every member whole",
      fine_scaled(info, 150) and got.get("whole") == 10000 and got.get("how") == "cut"
      and "rest were not" not in info.get("note", ""), show(info, md))
cut_archive("more.zip", [("m%05d.txt" % k, b"x") for k in range(12000)])
md, info = hostile("more.zip", "zip", wall=60, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("... 12 000 members: the first 10 000 are looked at, and the reason says the rest were not",
      fine(info, 30, 150) and got.get("members") == 10000 and "rest were not" in info.get("note", ""), show(info, md))
cut_archive("folders.zip", [("d%06d/" % k, b"") for k in range(100000)] + [("last.txt", b"LAST")])
md, info = hostile("folders.zip", "zip", wall=60, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("... folder entries count to the 10 000 too: 100 000 of them are not walked to their end",
      fine(info, 30, 150) and got.get("whole") == 0 and "rest were not" in info.get("note", ""), show(info, md))
ZEROS =(b"\x00" * (1 << 20), 256)                # 256 MB of zeros, 256 KB deflated
cut_archive("bomb.zip", [("bomb.bin", ZEROS), ("after.txt", b"AFTER-THE-BOMB")])
md, info = hostile("bomb.zip", "zip", wall=60, mb=200)
got = json.loads(md) if md.startswith("{") else {}
check("a member that unpacks to 256 MB is not unpacked past 32 MB, and the member after it is whole",
      fine(info, 20, 200) and got.get("whole") == 1 and "over the size limit" in info.get("note", ""), show(info, md))
cut_archive("bomb-dd.zip", [("first.txt", b"FIRST"), ("bomb.bin", ZEROS), ("after.txt", b"AFTER")], descriptor=True)
md, info = hostile("bomb-dd.zip", "zip", wall=60, mb=200)
got = json.loads(md) if md.startswith("{") else {}
check("... the same with its size after its data: the reading stops there, the members before it whole",
      fine(info, 20, 200) and got.get("whole") == 1 and "not read to its end" in info.get("note", ""), show(info, md))
cut_archive("dd.zip", [("one.txt", b"ONE " * 1000), ("two.txt", b"TWO " * 1000)], descriptor=True)
md, info = hostile("dd.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("members whose sizes follow their data are read whole, by where their data ends",
      fine(info, 10, 150) and got.get("whole") == 2, show(info, md))
cut_archive("total.zip", [("big%d.bin" % k, (b"\x00" * (1 << 20), 30)) for k in range(5)])
md, info = hostile("total.zip", "zip", wall=60, mb=200)
got = json.loads(md) if md.startswith("{") else {}
check("five members of 30 MB: four are taken (128 MB in all), the fifth is over the limit, one at a time in memory",
      fine(info, 30, 200) and got.get("whole") == 4 and "over the size limit" in info.get("note", ""), show(info, md))


def raw_archive(name, members, toc=True, cut=None):
    """An archive written field by field, so its sizes and CRCs can say what its data does not: members
    are (name, packed bytes, CRC, unpacked size, method) or with an extra field and a packed size of
    their own last; toc=False leaves the table of contents out; `cut` keeps that many bytes."""
    import struct
    out, central = bytearray(), bytearray()
    for m in members:
        nm, packed, crc, usize, method = m[:5]
        extra = m[5] if len(m) > 5 else b""
        csize = m[6] if len(m) > 6 else len(packed)
        nm = nm.encode("utf-8") if isinstance(nm, str) else nm
        off = len(out)
        out += struct.pack("<4sHHHHHIIIHH", b"PK\x03\x04", 20, 0, method, 0, 0x21, crc, csize & 0xFFFFFFFF,
                           usize & 0xFFFFFFFF, len(nm), len(extra)) + nm + extra + packed
        central += struct.pack("<4sHHHHHHIIIHHHHHII", b"PK\x01\x02", 20, 20, 0, method, 0, 0x21, crc,
                               csize & 0xFFFFFFFF, usize & 0xFFFFFFFF, len(nm), 0, 0, 0, 0, 0, off) + nm
    if toc:
        start = len(out)
        out += central + struct.pack("<4sHHHHIIH", b"PK\x05\x06", 0, 0, len(members), len(members), len(central),
                                     start, 0)
    with open(path(name), "wb") as fh:
        fh.write(out if cut is None else out[:cut])
    return name


def deflated(data):
    import zlib
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(data) + c.flush()


def crc_of(data):
    import zlib
    return zlib.crc32(data) & 0xFFFFFFFF


# What is unpacked to judge the members counts whether a member is kept or not: members past the size limit
# and members whose CRC is wrong were each unpacked to 32 MB and thrown away, uncounted, in the read's own process
FIRST = ("first.txt", b"FIRST-WHOLE words", crc_of(b"FIRST-WHOLE words"), 17, 0)
OVER, UNDER = (32 << 20) + 4096, (32 << 20) - 4096
over_z, under_z = deflated(b"\0" * OVER), deflated(b"\0" * UNDER)
raw_archive("over.zip", [FIRST] + [("m%05d.bin" % k, over_z, crc_of(b"\0" * OVER), OVER, 8) for k in range(600)],
            toc=False)
md, info = hostile("over.zip", "zip", wall=90, mb=250)
got = json.loads(md) if md.startswith("{") else {}
check("600 members that unpack past the size limit (20 MB of file) stop at what an archive may unpack (each "
      "was unpacked to 32 MB: 13 s)", fine(info, 6, 250) and got.get("whole") == 1 and got.get("members", 999) <= 12
      and "not looked at" in info.get("note", ""), show(info, md))
raw_archive("crc.zip", [FIRST] + [("m%05d.bin" % k, under_z, 7, UNDER, 8) for k in range(600)], toc=False)
md, info = hostile("crc.zip", "zip", wall=90, mb=250)
got = json.loads(md) if md.startswith("{") else {}
check("... 600 members of 32 MB whose CRC is wrong, the same", fine(info, 6, 250) and got.get("whole") == 1
      and got.get("members", 999) <= 12 and "not looked at" in info.get("note", ""), show(info, md))
OFFICE_TYPES = ('<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                '</Types>').encode()
DOC = b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'
raw_archive("mend.docx", [("[Content_Types].xml", OFFICE_TYPES, crc_of(OFFICE_TYPES), len(OFFICE_TYPES), 0),
                          ("word/document.xml", DOC, 1, len(DOC), 0)]
            + [("word/media/z%05d.bin" % k, under_z, 7, UNDER, 8) for k in range(200)])
md, info = hostile("mend.docx", "mend", wall=90, mb=250)
got = json.loads(md) if md.startswith("{") else {}
check("an office file zipfile opens, its 200 members of 32 MB with a wrong CRC: mended within what an archive "
      "may unpack (each was unpacked whole: 9 s)", fine(info, 6, 250) and got.get("whole") == 1
      and "not looked at" in (got.get("more") or ""), show(info, md))
for name in ("over.zip", "crc.zip", "mend.docx"):
    os.unlink(path(name))                      # 20 MB each
# an office package's index parts were kept in memory until the new archive closed: four .rels of 30 MB, 120 MB
cut_archive("rels.zip", [("[Content_Types].xml", b"<Types/>")] + [("r%d/_rels/x.rels" % k, (b" " * (1 << 20), 30))
                                                                  for k in range(4)])
md, info = hostile("rels.zip", "zip", wall=60, mb=170)
got = json.loads(md) if md.startswith("{") else {}
check("four .rels of 30 MB are written one at a time, not held in memory together (181 MB)",
      fine(info, 20, 170) and got.get("whole") == 5, show(info, md))


# A file cut inside its table of contents has every member whole: it is cut, not damaged, and nothing is missing
def zipped(name, members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in members:
            z.writestr(n, data)
    return buf.getvalue()


NOTES = [("notes/part%d.txt" % k, ("PART-%d-FACT " % k + "words of the note " * 20).encode()) for k in range(3)]
whole = zipped("notes.zip", NOTES)
toc_at, toc_start = whole.rfind(b"PK\x05\x06"), zipfile.ZipFile(io.BytesIO(whole)).start_dir
with open(path("cut-toc.zip"), "wb") as fh:
    fh.write(whole[:(toc_start + toc_at) // 2])
md, info = hostile("cut-toc.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("a ZIP cut inside its table of contents is cut, every member found and whole (it was \"damaged\")",
      fine(info, 10, 150) and got.get("how") == "cut" and got.get("whole") == 3 and got.get("all") is True,
      show(info, md))
last = zipfile.ZipFile(io.BytesIO(whole)).infolist()[2].header_offset
with open(path("cut-head.zip"), "wb") as fh:
    fh.write(whole[:last + 12])
md, info = hostile("cut-head.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("... one cut 12 bytes into its last member's header is cut too, not damaged",
      fine(info, 10, 150) and got.get("how") == "cut" and got.get("whole") == 2 and not got.get("all"), show(info, md))
raw_archive("cut-extra.zip", [FIRST, ("named-last.txt", b"LAST", crc_of(b"LAST"), 4, 0, b"\x99\x99\x10\x00" + b"x" * 16)],
            toc=False, cut=30 + 9 + 17 + 30 + 14 + 6)
md, info = hostile("cut-extra.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("... one cut in a member's header after its name names that member, cut",
      fine(info, 10, 150) and got.get("how") == "cut" and ["named-last.txt", "cut"] in (got.get("broken") or []),
      show(info, md))
# ZIP64 sizes past what a file can hold: the reading seeked there and failed, and the first member, whole, was lost
huge = __import__("struct").pack("<HHQQ", 1, 16, 2 ** 64 - 1, 2 ** 64 - 1)
raw_archive("zip64-huge.zip", [FIRST, ("huge.bin", b"x" * 100, crc_of(b"x" * 100), 0xFFFFFFFF, 0, huge, 0xFFFFFFFF)],
            toc=False)
md, info = hostile("zip64-huge.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("a member whose ZIP64 size runs past the end of the file is cut, and the member before it whole (it was "
      "\"damaged, before its first member\")", fine(info, 10, 150) and got.get("whole") == 1
      and got.get("how") == "cut" and ["huge.bin", "cut"] in (got.get("broken") or []), show(info, md))
# a deflated member whose header gives a packed size far larger than its data: the members after it were lost
alpha = b"alpha words " * 50
raw_archive("lie.zip", [("a.txt", deflated(alpha), crc_of(alpha), len(alpha), 8, b"", len(deflated(alpha)) + 10 ** 9),
                        ("b.txt", deflated(b"beta words " * 50), crc_of(b"beta words " * 50), 550, 8)], toc=False)
md, info = hostile("lie.zip", "zip", wall=30, mb=150)
got = json.loads(md) if md.startswith("{") else {}
check("a deflated member whose header says too large a size: the member after it is read too",
      fine(info, 10, 150) and got.get("whole") == 2, show(info, md))
# a small member whose size follows its data was read a megabyte ahead: 10 000 of them took 14 times as long
cut_archive("dd10k.zip", [("m%05d.txt" % k, b"x") for k in range(10000)], descriptor=True)
cut_archive("plain10k.zip", [("m%05d.txt" % k, b"x") for k in range(10000)])
md, dd = hostile("dd10k.zip", "zip", wall=60, mb=150)
_md, plain_ = hostile("plain10k.zip", "zip", wall=60, mb=150)
check("10 000 members whose sizes follow their data take about the time of 10 000 that do not",
      "killed" not in dd and "killed" not in plain_ and (json.loads(md) if md.startswith("{") else {}).get("whole") == 10000
      and dd["secs"] <= 4 * max(plain_["secs"], FLOOR), "%s against %s" % (show(dd, md), show(plain_)))


# ------------------------------------------------ an RTF's pictures
def tiny_png(w, h, rgb=(10, 120, 200)):
    import struct
    import zlib

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + bytes(rgb) * w for _ in range(h)))) + chunk(b"IEND", b""))


def hexed(b):
    """A picture's data as Word writes it: hex digits, 128 to a line."""
    h = b.hex().encode()
    return b"\n".join(h[i:i + 128] for i in range(0, len(h), 128))


JPEG = b"\xff\xd8\xff\xe0" + b"\x00\x10JFIF" + b"\x00" * 200 + b"\xff\xd9"
RP = (b"{\\rtf1\\ansi Before the picture.\\par "
      b"{\\*\\shppict{\\pict{\\*\\picprop{\\sp{\\sn wzDescription}{\\sv A CHART}}}{\\*\\blipuid 0123456789abcdef}"
      b"\\picw100\\pich80\\pngblip\n" + hexed(tiny_png(30, 20)) + b"}}{\\nonshppict{\\pict\\wmetafile8\\picw100 "
      + hexed(b"\x01\x00\x09\x00\x00\x03") + b"}} after it.\\par "
      b"{\\pict\\jpegblip\\bin%d " % len(JPEG) + JPEG + b"}\\par "
      b"{\\pict\\wmetafile8 010009000003}\\par "
      b"{\\shp{\\*\\shpinst{\\sp{\\sn shapeType}{\\sv 75}}{\\sp{\\sn pib}{\\sv {\\pict\\pngblip "
      + hexed(tiny_png(40, 30, (200, 30, 30))) + b"}}}}}Floating.\\par "
      b"{\\pict\\pngblip\\bin999999999 }}")
pics = path("rtf-pictures")
md, note = attempt(docreaders.read, rtf("pictures.rtf", RP), "rtf", None, None, pics) if \
    "pictures" in docreaders.read.__code__.co_varnames else ("", "no pictures")
on_disk = sorted(os.listdir(pics)) if os.path.isdir(pics) else []
check("rtf pictures: a PNG and a JPEG are written out, each where it stands, with its alt text",
      "Before the picture.\n\n![A CHART](rtf-pict-0001.png) after it." in md and "![](rtf-pict-0002.jpg)" in md
      and on_disk[:2] == ["rtf-pict-0001.png", "rtf-pict-0002.jpg"]
      and open(os.path.join(pics, "rtf-pict-0001.png"), "rb").read() == tiny_png(30, 20), "%r %r" % (md[:160], on_disk))
check("rtf pictures: Word's WMF copy of a PNG is no second picture; a WMF alone is named where it stands",
      md.count("WMF") == 1 and "[a picture in WMF, not shown]" in md and "1 in WMF" in note, "%r %r" % (md, note))
check("rtf pictures: a floating shape's picture (\\sp pib) is written too; one over the size limit is left out, named",
      "![](rtf-pict-0003.png)" in md.split("Floating.")[0] and len(on_disk) == 3 and "over 32 MB" in note, repr(note))
md, _note = docreaders.read(path("pictures.rtf"), "rtf")
check("rtf pictures: with no folder given they are passed over, as before", "![" not in md and "WMF" not in md, repr(md))
FLOAT = (b"{\\rtf1\\ansi A floating shape: {\\shp{\\*\\shpinst{\\sp{\\sn shapeType}{\\sv 75}}{\\sp{\\sn pib}{\\sv "
         b"{\\pict\\pngblip " + hexed(tiny_png(20, 20)) + b"}}}{\\sp{\\sn wzDescription}{\\sv A FLOATING CHART}}}} after it."
         b"\\par}")
md, note = attempt(docreaders.read, rtf("floating.rtf", FLOAT), "rtf", None, None, path("floating-pictures")) if \
    "pictures" in docreaders.read.__code__.co_varnames else ("", "no pictures")
check("rtf pictures: a floating shape's alt text, a property beside its picture's, is its picture's (it was lost)",
      "![A FLOATING CHART](rtf-pict-0001.png)" in md, "%r %r" % (md[:160], note))
many = b"{\\rtf1\\ansi " + b"".join(b"Picture %d: {\\pict\\pngblip %s}\\par " % (k, hexed(tiny_png(4, 4)))
                                    for k in range(1200)) + b"}"
rtf("many.rtf", many)
os.environ["RP_TEST_PICS"] = path("many-pictures")
md, info = hostile("many.rtf", "rtf-pictures", wall=60, mb=200)
check("rtf pictures: 1 200 pictures give 1 000, and the note says the rest were left out, in seconds",
      fine(info, 10, 200) and md.count("![](rtf-pict-") == 1000 and "past 1000" in info.get("note", ""), show(info, md))
r = run_read(path("many.rtf"), env={"READ_PAGE_SKIP": "browser"})
check("cli: ... and the read takes them in seconds (each was read with a 100 MB buffer: 17 ms a picture, 17 s)",
      r.seconds < 10 and len(r.manifest.get("images") or []) == 1000, "%.1f s, %d pictures, %s" % (
          r.seconds, len(r.manifest.get("images") or []), r.manifest.get("status")))
said = (r.manifest.get("signals") or {}).get("document_note") or ""
check("cli: ... the reader's word on the pictures it left out is the answer's `document:` line, not a missing "
      "converter", "past 1000" in said and "document: " in r.text and "converter" not in json.dumps(
          r.manifest.get("missing") or []), "%r %s" % (said, json.dumps(r.manifest.get("missing"))[:120]))
r = run_read(path("pictures.rtf"), env={"READ_PAGE_SKIP": "browser"})
text, imgs = r.file("content.md"), r.manifest.get("images") or []
files = [e.get("file") or "" for e in imgs]
check("cli: an RTF's pictures are in img/, each its marker where it stands (none were extracted)",
      len(imgs) == 3 and all(os.path.isfile(os.path.join(r.dir, f)) for f in files)
      and re.search(r"Before the picture\.\n\n\[img #1 · 30x20 [^\]]* · A CHART\] img/01-a-chart\.png after it\.", text)
      and "[img #3 · 40x30" in text.split("Floating.")[0] and not os.path.isdir(os.path.join(r.dir, "_rtf-pictures")),
      "%s %r" % (files, text[:200]))

# ------------------------------------------------ OMML
from xml.etree import ElementTree as ET  # noqa: E402
OM = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


def omml(xml):
    return ET.fromstring('<m:oMath %s>%s</m:oMath>' % (OM, xml))


if hasattr(docreaders, "omml_text"):
    deep = omml("<m:f><m:num><m:r><m:t>1</m:t></m:r></m:num><m:den>" * 3000 + "<m:r><m:t>x</m:t></m:r>"
                + "</m:den></m:f>" * 3000)
    got, secs = timed(attempt, docreaders.omml_text, deep)
    check("OMML: fractions nested 3 000 deep are read, past 100 levels as their text (no recursion error)",
          isinstance(got, str) and got.startswith("1/(1/(") and got.rstrip(")").endswith("1" * 2900 + "x")
          and got.count("1/(") >= 40 and secs < 2, "%.2fs %r" % (secs, got[:40] if isinstance(got, str) else got))
    got, note, linear = scaled_call(docreaders.omml_text, lambda n: omml(
        "<m:sSup><m:e><m:r><m:t>x</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup>"
        "<m:r><m:t>+</m:t></m:r>" * n), 5000, 20000)
    check("OMML: a formula of 20 000 terms is read in linear time", got.count("x^2+") == 20000 and linear, note)
    got, note, linear = scaled_call(docreaders.omml_text, lambda n: omml(
        "<m:sSup><m:e><m:d><m:e>" * 50 + "<m:r><m:t>%s</m:t></m:r>" % ("a+" * n) + "</m:e></m:d></m:e><m:sup>"
        "<m:r><m:t>2</m:t></m:r></m:sup></m:sSup>" * 50), 125000, 500000)
    check("OMML: a run of 1 MB 50 levels deep is read in linear time (each level looked at its whole part)",
          linear and got.count("a+") == 500000, note)
    # one letter past ASCII in the run, as a formula has: the operator (∫) makes the n-ary's text a string of two
    # bytes a character, and a run of ASCII alone left the fraction's one byte wide - half the bytes to copy at
    # each level (2.0 times here, 6.3 on macOS; 1.0 with both wide). The body searched at each level costs 20 times.
    run = "<m:r><m:t>%s</m:t></m:r>" % ("x" * 3999999 + "α")
    nary = omml("<m:nary><m:e>" * 99 + run + "</m:e></m:nary>" * 99)
    frac = omml("<m:f><m:num><m:r><m:t>1</m:t></m:r></m:num><m:den>" * 99 + run + "</m:den></m:f>" * 99)
    _n, t_nary = timed(docreaders.omml_text, nary)
    _f, t_frac = timed(docreaders.omml_text, frac)
    _n, t2 = timed(docreaders.omml_text, nary)
    t_nary = min(t_nary, t2)
    check("OMML: a 4 MB run 99 n-ary operators deep costs what 99 fractions do (its body was searched at each level)",
          t_nary <= 3 * max(t_frac, FLOOR), "%.3fs against %.3fs" % (t_nary, t_frac))
else:
    check("OMML: a formula is read at all", False, "no docreaders.omml_text")

# ------------------------------------------------ member names in a code page, with no UTF-8 flag
def raw_zip(name, members):
    """An archive whose members' names are the bytes given and carry no UTF-8 flag - what Windows' own
    zipper and many Chinese tools write: each is written under an ASCII stand-in of its length, whose
    bytes are then replaced in the member's header and in the table of contents."""
    buf, stand = io.BytesIO(), []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for k, (raw, data) in enumerate(members):
            s = ("~%04d" % k).ljust(len(raw), "~").encode("ascii")
            stand.append((s, raw))
            z.writestr(s.decode("ascii"), data)
    out = buf.getvalue()
    for s, raw in stand:
        out = out.replace(s, raw)
    with open(path(name), "wb") as fh:
        fh.write(out)
    return path(name)


def names_of(p, prior=""):
    with zipfile.ZipFile(p) as z:
        codec = attempt(docreaders.fix_zip_names, z, prior) if hasattr(docreaders, "fix_zip_names") else None
        return codec, z.namelist(), [z.read(n) for n in z.namelist()] if not isinstance(codec, Exception) else []


GBK_NAMES = ["说明.txt", "数据/报告（终稿）.csv"]
p = raw_zip("gbk.zip", [(n.encode("gbk"), ("FACT %d" % k).encode()) for k, n in enumerate(GBK_NAMES)] +
            [(b"plain-ascii.txt", b"ASCII")])
codec, names, datas = names_of(p)
check("names: GBK with no UTF-8 flag read as GBK (it was CP437: \"╦╡├≈.txt\"), each member still unpacks",
      codec == "gb18030" and names[:2] == GBK_NAMES and "plain-ascii.txt" in names and datas[:1] == [b"FACT 0"],
      "%r %r" % (codec, names))
for label, members, prior, want in (
        ("UTF-8 with no flag (a macOS or Linux zipper)", [("中文说明.txt".encode("utf-8"), b"x")], "", ["中文说明.txt"]),
        ("a CP437 name of accented letters stays", [("Größe.txt".encode("cp437"), b"x"), (b"ascii.txt", b"y")], "",
         ["Größe.txt", "ascii.txt"]),
        ("Shift-JIS, kana telling it from GBK (表 ends in a backslash byte)",
         [("テスト.txt".encode("cp932"), b"x"), ("表示.txt".encode("cp932"), b"y")], "", ["テスト.txt", "表示.txt"]),
        ("Big5", [("說明文件.txt".encode("big5"), b"x")], "", ["說明文件.txt"]),
        ("Korean on a machine whose code page is Korean", [("보고서.txt".encode("cp949"), b"x")], "cp949", ["보고서.txt"]),
        ("GBK on a machine whose code page is Chinese", [("说明.txt".encode("gbk"), b"x")], "gb18030", ["说明.txt"]),
        # the machine's own code page is a tie-break, not the first word: a reading that is plainly the common
        # characters of its script wins over one that is rare ones (GBK read as Big5: "佽隴.txt")
        ("GBK on a machine whose code page is Big5 (Taiwan)",
         [(n.encode("gbk"), b"x") for n in GBK_NAMES], "big5", GBK_NAMES),
        ("Korean on a machine whose code page is Chinese (read as GBK it was \"焊绊辑.txt\")",
         [("보고서.txt".encode("cp949"), b"x"), ("회의록.txt".encode("cp949"), b"y")], "gb18030",
         ["보고서.txt", "회의록.txt"]),
        ("Korean with no code page of the machine to go by",
         [("보고서.txt".encode("cp949"), b"x"), ("회의록.txt".encode("cp949"), b"y")], "", ["보고서.txt", "회의록.txt"]),
        ("Big5 on a machine whose code page is Chinese", [("說明文件.txt".encode("big5"), b"x")], "gb18030",
         ["說明文件.txt"])):
    codec, names, datas = names_of(raw_zip("names.zip", members), prior)
    check("names: %s" % label, names == want and len(datas) == len(want), "%r %r" % (codec, names))


def names_on(p, prior, oem):
    """names_of() on a machine whose CJK code page is `prior` and whose OEM code page is `oem`."""
    with zipfile.ZipFile(p) as z:
        codec = attempt(docreaders.fix_zip_names, z, prior, oem)
        if isinstance(codec, Exception):
            return codec, [], []
        return codec, z.namelist(), [z.read(n) for n in z.namelist() if not n.endswith("/")]


for label, members, prior, oem, want in (
        # a Shift-JIS name alone was CP437 to the rule for accented letters, on a Japanese machine too
        ("katakana alone (データ.csv was \"âfü[â^.csv\")", [("データ.csv".encode("cp932"), b"x")], "", "", ["データ.csv"]),
        ("... on a Japanese machine", [("データ.csv".encode("cp932"), b"x")], "cp932", "", ["データ.csv"]),
        ("ソフト.txt alone on a Japanese machine", [("ソフト.txt".encode("cp932"), b"x")], "cp932", "", ["ソフト.txt"]),
        ("表.txt alone, its second byte a backslash (\"ò\\\\.txt\")", [("表.txt".encode("cp932"), b"x")], "", "",
         ["表.txt"]),
        ("kanji alone on a Japanese machine (議事録 was \"ïcÄûÿ^\")", [("議事録.txt".encode("cp932"), b"x")],
         "cp932", "", ["議事録.txt"]),
        ("GBK that happens to decode as UTF-8 (目录 was \"Ŀ¼\")", [("目录.txt".encode("gbk"), b"x")], "", "",
         ["目录.txt"]),
        # Windows' own zipper writes the OEM code page: CP866 on a Russian machine, CP737 on a Greek one
        ("Russian in CP866 on a Russian machine", [("Отчёт за май.txt".encode("cp866"), b"x")], "", "cp866",
         ["Отчёт за май.txt"]),
        ("... upper case (it read as Latin letters: \"æÅêæÄè.TXT\")", [("СПИСОК.TXT".encode("cp866"), b"x")], "",
         "cp866", ["СПИСОК.TXT"]),
        ("... on a machine of another code page (it stayed \"ÄΓτ±Γ\")", [("Отчёт.txt".encode("cp866"), b"x")],
         "", "", ["Отчёт.txt"]),
        ("Greek in CP737 (it was read as Korean)", [("Αναφορά.txt".encode("cp737"), b"x")], "", "", ["Αναφορά.txt"]),
        ("Latin names stay, on a Japanese machine too",
         [("Müller.doc".encode("cp437"), b"x"), ("Bâle.txt".encode("cp437"), b"y")], "cp932", "",
         ["Müller.doc", "Bâle.txt"]),
        # a decoded name is cut at a NUL and has "/" for a backslash, as zipfile makes a name
        ("a folder written with backslashes is a folder (文件夹\\ was a file)",
         [("文件夹\\".encode("gbk"), b""), ("文件夹\\说明.txt".encode("gbk"), b"x")], "", "", ["文件夹/", "文件夹/说明.txt"]),
        ("a name is cut at a NUL (说明\\x00evil.txt reached the listing whole)",
         [("说明\x00evil.txt".encode("gbk"), b"x"), ("数据.csv".encode("gbk"), b"y")], "", "", ["说明", "数据.csv"])):
    codec, names, datas = names_on(raw_zip("names.zip", members), prior, oem)
    check("names: %s" % label, names == want and len(datas) == len([w for w in want if not w.endswith("/")])
          and not isinstance(codec, Exception), "%r %r" % (codec, names))
with zipfile.ZipFile(raw_zip("names.zip", [("文件夹\\".encode("gbk"), b""), ("文件夹\\a.txt".encode("gbk"), b"x")])) as z:
    attempt(docreaders.fix_zip_names, z, "", "")
    dirs = [i.is_dir() for i in z.infolist()]
check("names: ... and zipfile takes it for one", dirs == [True, False], str(dirs))
CHAP = "第一章.xhtml"
p = raw_zip("gbk.epub", [(b"mimetype", b"application/epub+zip"), (b"META-INF/container.xml", CONTAINER.encode()),
                         (b"OEBPS/content.opf", ('<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" '
                                                 'version="3.0"><manifest><item id="c" href="%s" media-type="application/'
                                                 'xhtml+xml"/></manifest><spine><itemref idref="c"/></spine></package>'
                                                 % CHAP).encode("utf-8")),
                         (("OEBPS/" + CHAP).encode("gbk"), xhtml("<p>GBK-CHAPTER-FACT 第一章的内容。</p>").encode("utf-8"))])
md, note = docreaders.read(p, "epub")
check("names: an EPUB whose chapter is named in GBK, its OPF in UTF-8, is read (the chapter was not found)",
      "GBK-CHAPTER-FACT" in md, "%r %r" % (md[:80], note))
sys.exit(check.done())
