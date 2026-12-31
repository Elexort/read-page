"""Word, Excel and PowerPoint files (DOCX, XLSX, PPTX) as text, from their own XML with the standard library alone.

docreaders.read() calls read() here, in the readers' process: held to its memory and killed at the read's time, for the
files are strangers' (docs/documents.md). What stands beside a file's words comes with them: a number as its cell shows it,
a link's address, a note tied to its place, a chart's figures, what the file hides. The helpers of Markdown, the clock and
the bounds of an archive's parts are docreaders'.

A Word or PowerPoint text is Markdown, but for its tables: a row is a line of cells joined by " | " (row_line()). A
workbook's rows are such lines too, its cells' text as it is. A "|" inside a cell is written "\\|" in all three."""
import datetime
import html
import json
import posixpath
import re
import urllib.parse
import zipfile
from decimal import ROUND_HALF_UP, Decimal
from xml.parsers import expat

import docreaders as dr

BODY_BYTES = 64 * 1024 * 1024      # a document's main part, a tree of six times that in memory
SHARED_BYTES = 256 * 1024 * 1024   # a workbook's shared strings and one sheet's XML, read as they unpack
SHEET_XML = 1024 * 1024 * 1024
TEXT_CHARS = 128 * 1024 * 1024     # the text of all of a workbook's rows
HANGS = 100000                     # links and comments of one sheet that are tied to its cells
TAIL_BYTES = 16 * 1024 * 1024      # what of a sheet's XML after its rows is looked at for links
HIDDEN_RUNS = 100                  # runs of hidden rows marked where they stand; a sheet with more says it at its heading
LEVELS = 9                         # of a list
CLAUSE_CHARS = 120                 # a sentence longer than this in a heading's style is a paragraph (a numbered clause)
LINK_PARAGRAPHS = 20               # paragraphs one link's field may go on over
CHART_ROWS = 200                   # categories of one chart given; how many more is said
CHART_CELLS = 2000                 # the cells of one chart's table
POINTS = 2000                      # texts of one diagram

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
V = "{urn:schemas-microsoft-com:vml}"
OF = "{urn:schemas-microsoft-com:office:office}"
DGM = "{http://schemas.openxmlformats.org/drawingml/2006/diagram}"
STRICT = re.compile(rb"http://purl\.oclc\.org/ooxml/(\w+)/")       # Strict OOXML's namespaces, made the usual ones
STRICT_TO = rb"http://schemas.openxmlformats.org/\1/2006/"
MAIN = {"docx": "word/document.xml", "xlsx": "xl/workbook.xml", "pptx": "ppt/presentation.xml"}


def read(path, kind, until=None, finish=None, lost=None):
    """(text, note) of a DOCX, an XLSX or a PPTX. `lost`: a file that says what an archive cut short lost of a workbook
    ({"sheets", "cut_rows"} of readpage.zip_salvage())."""
    clock = dr._Clock(until, finish)
    with zipfile.ZipFile(path) as z:
        pkg = Package(z, clock, kind)
        if kind == "docx":
            text, said = Word(pkg).text()
        elif kind == "pptx":
            text, said = Deck(pkg).text()
        else:
            cut = {}
            if lost:
                with open(lost, encoding="utf-8") as fh:
                    cut = json.load(fh)
            text, said = Book(pkg, cut).text()
        return text, dr._join(said, pkg.note(), clock.said())


def plain(path, kind, until=None):
    """(text, note) of a file whose reader broke: the words of its paragraphs, with no structure."""
    clock = dr._Clock(until)
    ends = re.compile(r"</(?:\w{1,32}:)?(?:p|si|is)>")
    want = re.compile({"docx": r"word/document\.xml$", "pptx": r"ppt/slides/slide\d+\.xml$",
                       "xlsx": r"xl/(?:sharedStrings|worksheets/sheet\d+)\.xml$"}[kind])
    text = re.compile(r"<(?:\w{1,32}:)?t(?:\s[^<>]{0,1000})?>([^<]*)<")
    with zipfile.ZipFile(path) as z:
        zf, out = dr._Zip(z), []
        for name in sorted((n for n in zf.names if want.match(n)), key=lambda n: (len(n), n)):
            data = zf.read(name)
            for piece in ends.split(data.decode("utf-8", "replace") if data else ""):
                clock.tick()
                said = html.unescape("".join(text.findall(piece))).strip()
                if said:
                    out.append(said)
        return "\n\n".join(out), zf.note()


def on(el, name):
    """Whether a switch of Word's (<w:vanish/>, <w:vanish w:val="0"/>) is on; None where `el` has no such child."""
    k = el.find(W + name) if el is not None else None
    if k is None:
        return None
    return (k.get(W + "val") or "1").lower() not in ("0", "false", "off", "none")


def val(el, name, ns=W):
    """The value of `el`'s child `name`, or None."""
    k = el.find(ns + name) if el is not None else None
    return k.get(W + "val" if ns is W else "val") if k is not None else None


def row_line(cells):
    """A table's row: its cells joined by " | ", each on one line, a "|" of a cell's own escaped."""
    return no_heading(" | ".join(dr._one_line(c.replace("\t", " ")).replace("|", "\\|") for c in cells))


def no_heading(row):
    """A row whose first cell is "#" is no heading."""
    return re.sub(r"^(#{1,6})(?= )", r"\\\1", row) if row[:1] == "#" else row


class Package(object):
    """A file's parts and the relations between them."""

    def __init__(self, z, clock, kind):
        self.zf, self.clock, self.kind = dr._Zip(z), clock, kind
        self.why, self.known, self.embedded = [], {}, []
        self.main = next((t for k, t, ext in self.rels("").values() if k == "officeDocument" and not ext
                          and self.zf.name(t)), MAIN[kind])

    def xml(self, name, limit=dr.PART_BYTES):
        """The part's tree: None for a part that is not there or is no XML; one that breaks gives what came before."""
        data = self.zf.read(name, limit)
        if data is None:
            return None
        if b"purl.oclc.org/ooxml/" in data:
            data = STRICT.sub(STRICT_TO, data)
        root, why = dr._xml(data, self.clock)
        if why:
            self.why.append("%s: %s" % (name, why))
        return root

    def rels(self, part):
        """{id: (kind, target, whether it is outside the file)} of a part's relations; "" for the file's own."""
        if part not in self.known:
            folder, base = posixpath.split(part)
            root = self.xml(posixpath.join(folder, "_rels", base + ".rels")) if part or \
                self.zf.name("_rels/.rels") else None
            out = {}
            for r in root if root is not None else ():
                t, ext = r.get("Target") or "", r.get("TargetMode") == "External"
                if not ext:
                    t = posixpath.normpath(posixpath.join("/" + folder, t)).lstrip("/")
                    if self.zf.name(t) is None and "%" in t:
                        t = urllib.parse.unquote(t)
                out[r.get("Id")] = ((r.get("Type") or "").rsplit("/", 1)[-1], t, ext)
            self.known[part] = out
        return self.known[part]

    def near(self, part, kind, default=None):
        """The part of a kind that `part` names first; `default`, its usual name, where it names none that is there."""
        got = next((t for k, t, ext in self.rels(part).values() if k == kind and not ext), None)
        return got if self.zf.name(got) or not self.zf.name(default) else default

    def note(self):
        return dr._join("; ".join(self.why[:3]), self.zf.note())


# ---------------------------------------------------------------- a number as its format shows it

_PIECE = re.compile(r'"[^"]*"|\\.|_.|\*.|\[[^\]]*\]')      # of a number format: words, an escaped sign, a space, a fill, a bracket
_DIGITS = re.compile(r"[0#?][0#?,]*(?: ##0)?(?:\.[0#?]+)?,*(?:[eE][+-]?0+)?")
_ELAPSED = re.compile(r"(?i)\[(?:h+|m+|s+)\]")
# the formats a file names by their number alone (ECMA-376, 18.8.30); 27-36 and 50-58 are East Asian dates, whose
# look depends on the program's language: they are given as dates
BUILTIN = {0: "General", 1: "0", 2: "0.00", 3: "#,##0", 4: "#,##0.00", 9: "0%", 10: "0.00%", 11: "0.00E+00", 12: "# ?/?",
           13: "# ??/??", 14: "yyyy-mm-dd", 15: "d-mmm-yy", 16: "d-mmm", 17: "mmm-yy", 18: "h:mm AM/PM", 19: "h:mm:ss AM/PM",
           20: "h:mm", 21: "h:mm:ss", 22: "yyyy-mm-dd h:mm", 32: "h:mm", 33: "h:mm:ss", 37: "#,##0 ;(#,##0)",
           38: "#,##0 ;[Red](#,##0)", 39: "#,##0.00;(#,##0.00)", 40: "#,##0.00;[Red](#,##0.00)",
           41: '_(* #,##0_);_(* \\(#,##0\\);_(* "-"_);_(@_)', 42: '_("$"* #,##0_);_("$"* \\(#,##0\\);_("$"* "-"_);_(@_)',
           43: '_(* #,##0.00_);_(* \\(#,##0.00\\);_(* "-"??_);_(@_)',
           44: '_("$"* #,##0.00_);_("$"* \\(#,##0.00\\);_("$"* "-"??_);_(@_)',
           45: "mm:ss", 46: "[h]:mm:ss", 47: "mm:ss.0", 48: "##0.0E+0", 49: "@"}
BUILTIN.update((n, "yyyy-mm-dd") for n in (27, 28, 29, 30, 31, 34, 35, 36, 50, 51, 52, 53, 54, 55, 56, 57, 58))


def unformatted(v):
    """A number with no format: 15 digits at most (what a program keeps of it), a whole one without ".0"."""
    if v != v or v in (float("inf"), float("-inf")):
        return str(v)
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    s = "%.15g" % v
    return s.upper() if "e" in s else s


def rounded(x, n):
    """x >= 0 to n places, a half going up as the programs do; x counts to its 15 digits (1.005 is a half)."""
    s = "%.*f" % (n, x)
    far = abs(x) * 10 ** n
    if far < 1e15 and abs(far - int(far) - 0.5) > 1e-4:
        return s                                       # no half near: the fast way gives the same
    d = Decimal("%.15g" % x)
    return "{:f}".format(d.quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP)) if d.adjusted() + n < 27 else s


def sections(code):
    """A number format's parts between its semicolons, each a list of its pieces: (piece, whether it is one of _PIECE)."""
    out, at = [[]], 0
    for m in _PIECE.finditer(code):
        for k, bit in enumerate(code[at:m.start()].split(";")):
            if k:
                out.append([])
            if bit:
                out[-1].append((bit, False))
        out[-1].append((m.group(0), True))
        at = m.end()
    for k, bit in enumerate(code[at:].split(";")):
        if k:
            out.append([])
        if bit:
            out[-1].append((bit, False))
    return out


class Section(object):
    """One part of a number format: the words before and after its digits, and how many digits. `sure` is False where it
    holds anything but the plain shapes - digit places, separators, a scale, an exponent, a percent sign, words, a
    currency, a colour - and the number is then given as it is stored: a wrong number is worse than an ugly one."""

    def __init__(self, pieces):
        self.sure, self.digits, pre, post = True, None, [], []
        for text, special in pieces:
            into = post if self.digits else pre
            if special:
                c = text[0]
                if c == '"':
                    into.append(text[1:-1])
                elif c == "\\":
                    into.append(text[1])
                elif c == "_":
                    into.append(" ")
                elif c == "[":
                    m = re.match(r"\[\$([^\]-]*)(?:-[0-9A-Fa-f,]*)?\]$", text)
                    if m:
                        into.append(m.group(1))
                    elif not re.match(r"(?i)\[(?:black|blue|cyan|green|magenta|red|white|yellow|colou?r ?\d+)\]$", text):
                        self.sure = False              # a condition, digits of another script
                continue
            m = None if self.digits else re.search(r"(?i)general", text) or _DIGITS.search(text)
            if m:
                pre.append(text[:m.start()])
                self.digits = m.group(0)
                post.append(text[m.end():])
            else:
                into.append(text)
            bare = text[:m.start()] + text[m.end():] if m else text
            if re.search(r"[0#?@/.,A-Za-z]", bare):
                self.sure = False                      # a second run of digits, a fraction, a text's place, "General"
        self.pre, self.post = "".join(pre), "".join(post)
        self.percent = 0
        own = "".join(t for t, special in pieces if not special)
        if "%" in own:
            self.percent = own.count("%")
            self.sure = self.sure and self.percent == 1 and self.digits is not None
        self.free = (self.digits or "").lower() == "general"         # General" km": the number as it is, words beside it
        d = "" if self.free else self.digits or ""
        head, self.exp = re.match(r"([^eE]*)([eE][+-]?0+)?$", d).groups()
        self.scale = len(head) - len(head.rstrip(","))
        whole, _, places = head.rstrip(",").partition(".")
        self.least, self.most = places.count("0"), len(places)
        self.zeros, self.commas, self.spaces = whole.count("0"), "," in whole, " " in whole
        if self.exp and len(re.findall(r"[0#?]", whole)) != 1:
            self.sure = False                          # ##0.0E+0: the exponent goes by threes

    def show(self, x, v):
        """The number x (>= 0, of the stored v) as this part shows it."""
        if self.free:
            return (self.pre + unformatted(x) + self.post).strip(), x != 0
        if self.digits is None or v == 0 and "0" not in self.digits:
            return (self.pre + self.post).strip()      # words alone: a "-" for a nought
        if self.percent:
            x *= 100
        x /= 1000 ** self.scale
        if self.exp:
            d = Decimal("%.15g" % x)
            e = d.adjusted() if x else 0
            a = rounded(float(d.scaleb(-e)), self.most)
            if a.startswith("10"):                     # (9.999 to two places)
                a, e = rounded(1.0, self.most), e + 1
            body = "%sE%s%0*d" % (a, "-" if e < 0 else "+" if "+" in self.exp else "", self.exp.count("0"), abs(e))
        else:
            body = rounded(x, self.most)
            a, _, b = body.partition(".")
            if self.most > self.least:
                b = b[:self.least] + b[self.least:].rstrip("0")
            a = a.zfill(self.zeros)
            if self.zeros == 0 and a == "0" and b:
                a = ""                                 # ".5" of a format with no place for the nought
            if self.commas or self.spaces:
                a = re.sub(r"(?<=\d)(?=(?:\d{3})+$)", "," if self.commas else " ", a)
            body = a + ("." + b if b else "")
        return re.sub(r"\s+", " ", self.pre + body + self.post).strip(), bool(re.search(r"[1-9]", body))


DAY0 = datetime.datetime(1899, 12, 30)


def date_look(code):
    """What of a date the format shows: (its day part - "", "%Y", "%Y-%m" or "%Y-%m-%d" -, its time part - "", "m", "s"
    or how many places of a second); None for a format that is no date's."""
    bare = "".join("" if special and t[0] == "[" else " " if special else t for t, special in sections(code)[0]).lower()
    bare = re.sub(r"am/pm|a/p", " ", bare)
    places = re.search(r"s[.,](0+)", bare)
    bare = re.sub(r"s[.,]0+", "s", bare)
    if not re.search(r"[ymdhsge]", bare) or re.search(r"[0#?@]|[^\W\d_ymdhsgeb]", bare, re.A):
        return None
    runs = [m.group(0) for m in re.finditer(r"([a-z])\1*", bare)]
    seen, month = set(), ""
    for k, r in enumerate(runs):
        if r[0] == "m" and (k and runs[k - 1][0] == "h" or k + 1 < len(runs) and runs[k + 1][0] == "s"):
            seen.add("minute")                         # an "m" beside an hour or a second
        else:
            seen.add(r[0])
            month = r if r[0] == "m" else month
    year = bool(seen & {"y", "e", "g", "b"})
    time = min(3, len(places.group(1))) if places else "s" if "s" in seen else "m" if seen & {"h", "minute"} else ""
    day = "%Y-%m-%d" if "d" in seen or month and time else "%Y-%m" if month else "%Y" if year else ""
    if len(month) == 5 and not year and "d" not in seen:
        return None                                    # a month's first letter alone
    return (day, time) if day or time else None


def shown_date(v, look, late):
    """A day's number as ISO writes what the format shows of it; None where the number is no day. `late`: the workbook
    counts its days from 1904."""
    day, time = look
    if v < 0 or v >= 2958466 or day and not late and v < 61:
        return None                                    # (before March 1900 the programs count differently)
    ms = round((v - int(v)) * 86400000)
    if isinstance(time, int):
        ms = _to_places(ms, time)
    try:
        t = DAY0 + datetime.timedelta(days=(1462 if late else 0) + int(v), milliseconds=ms)
    except (OverflowError, ValueError):
        return None
    clock = "" if not time else t.strftime("%H:%M" if time == "m" else "%H:%M:%S")
    if isinstance(time, int):
        clock += "." + ("%03d" % (t.microsecond // 1000))[:time]
    return " ".join(x for x in ("%04d%s" % (t.year, t.strftime(day[2:])) if day else "", clock) if x)


def _to_places(ms, n):
    """Thousandths of a second rounded to n places of a second."""
    unit = 10 ** (3 - n)
    return (ms + unit // 2) // unit * unit


def shown_span(v, code):
    """A length of time: [h]:mm:ss in hours, minutes and seconds, [m]:ss in minutes and seconds, [s] in seconds."""
    bare = re.sub(r'"[^"]*"', "", code).lower()
    places = re.search(r"s\]?[.,](0{1,3})", bare)
    n = len(places.group(1)) if places else 0
    ms = _to_places(round(abs(v) * 86400000), n)
    sec, first = ms // 1000, _ELAPSED.search(bare).group(0)
    tail = "." + ("%03d" % (ms % 1000))[:n] if n else ""
    if first[1] == "s":
        s = "%0*d" % (len(first) - 2, sec) + tail
    elif first[1] == "m":
        s = "%0*d" % (len(first) - 2, sec // 60) + (":%02d" % (sec % 60) + tail if "s" in bare else "")
    else:
        s = "%d:%02d" % (sec // 3600, sec // 60 % 60) + (":%02d" % (sec % 60) + tail if "s" in bare else "")
    return ("-" if v < 0 and ms else "") + s


def number_format(code, late=False):
    """A function that shows a stored number (a float) as the format `code` does; None for one that shows it as it is."""
    code = code or ""                                  # (a space at its end may belong to a "_" before it)
    if not code.strip() or len(code) > 1000 or code.strip().lower() in ("general", "@"):
        return None
    if _ELAPSED.search(re.sub(r'"[^"]*"', "", code)):
        return lambda v: shown_span(v, code) if abs(v) < 1e7 else unformatted(v)
    look = date_look(code)
    if look:
        return lambda v: shown_date(v, look, late) or unformatted(v)
    raw = sections(code)[:4]
    if any(re.match(r"\[[<>=]", t) for sec in raw for t, special in sec if special):
        return None                                    # parts chosen by a condition, not by the sign
    secs = [Section(x) for x in raw]

    def show(v):
        k = 1 if v < 0 and len(secs) > 1 else 2 if v == 0 and len(secs) > 2 else 0
        sec = secs[k]
        if not sec.sure or not (sec.digits or v == 0 or sec.pre or sec.post):
            return unformatted(v)                            # (a part with nothing in it hides the number)
        got = sec.show(abs(v), v)
        if not isinstance(got, tuple):
            return got if v == 0 or len(secs) > 1 else unformatted(v)
        return ("-" if v < 0 and not k and got[1] else "") + got[0]
    return show


# ---------------------------------------------------------------- charts and diagrams

def words(el):
    """The text of a DrawingML element."""
    def said(p):
        for r in p.iter():
            if r.tag in (A + "r", A + "fld"):
                t = "".join(x.text or "" for x in r.iter(A + "t"))
                yield dr.up(t) if raises(r) else t
    return " ".join("".join(said(p)) for p in el.iter(A + "p")) if el is not None else ""


def raises(run):
    """Whether a DrawingML run is raised: its shift from the line, in thousandths of its size or as "30%"."""
    look = run.find(A + "rPr")
    return look is not None and dr._int((look.get("baseline") or "0").split("%")[0].split(".")[0]) > 0


def points(el, late=False):
    """{index: text} of a chart's stored points, a number as its format shows it. Categories of several levels are
    joined, the outer level first, whose label stands at the first point it covers."""
    levels = [x for x in el.iter(C + "lvl")] if el is not None else []
    out = {}
    if levels:
        outer = [sorted(_points(x, None).items(), reverse=True) for x in reversed(levels[1:])]
        over = [""] * len(outer)
        for k, v in sorted(_points(levels[0], None).items()):
            for n, level in enumerate(outer):
                while level and level[-1][0] <= k:
                    over[n] = level.pop()[1]
            out[k] = " / ".join(x for x in over + [v] if x)
        return out
    for cache in (C + "numCache", C + "strCache", C + "numLit", C + "strLit"):
        for box in el.iter(cache) if el is not None else ():
            return _points(box, box.findtext(C + "formatCode") if cache[len(C):][:3] == "num" else None, late)
    return out


def _points(box, code, late=False):
    out, made = {}, {}
    for p in box.iter(C + "pt"):
        v, own = p.findtext(C + "v") or "", p.get("formatCode") or code
        if code is not None:
            if own not in made:
                made[own] = number_format(own, late)
            try:
                x = float(v)
                v = made[own](x) if made[own] else unformatted(x)
            except (ValueError, OverflowError):
                pass
        out[dr._int(p.get("idx"))] = dr._one_line(v)
    return out


def titled(el):
    """A chart's or an axis' title: its own words, or those of the cell it takes them from."""
    return dr._one_line(words(el) or " ".join(points(el).values())) if el is not None else ""


def chart(pkg, part):
    """A chart as lines: a marker with its axes and its title, then a row a category, a column a series, the figures the
    file keeps of it. Series whose points stand at places of their own (a scatter) are tables of their own."""
    root = pkg.xml(part)
    where = root.find(C + "chart") if root is not None else None
    late, axes = val(root, "date1904", C), []              # (its days are counted as the workbook's it came from)
    late = root is not None and root.find(C + "date1904") is not None and late not in ("0", "false")
    for el in where.iter() if where is not None else ():
        if el.tag[len(C):] in ("catAx", "valAx", "dateAx", "serAx"):
            name = titled(el.find(C + "title"))
            if name and name not in axes:
                axes.append(name)
    title = titled(where.find(C + "title")) if where is not None else ""
    groups = []                                            # [categories, [(a series' name, its points)]]
    for s in where.iter(C + "ser") if where is not None else ():
        pkg.clock.tick()
        cats = next((points(x, late) for x in (s.find(C + "cat"), s.find(C + "xVal")) if x is not None), {})
        vals = next((points(x, late) for x in (s.find(C + "val"), s.find(C + "yVal")) if x is not None), {})
        name = " ".join(points(s.find(C + "tx")).values()) or dr._one_line(s.findtext(C + "tx/" + C + "v") or "")
        if not vals:
            continue
        for g in groups:
            if not cats or not g[0] or g[0] == cats:
                g[0] = g[0] or cats
                break
        else:
            g = [cats, []]
            groups.append(g)
        g[1].append((name, vals))
        size = points(s.find(C + "bubbleSize"))
        if size:
            g[1].append(((name + " (size)").strip(), size))
    if not groups:
        return [dr.state_marker("chart", dr.UNREAD, title)]
    out = [dr.state_marker("chart", dr.STORED, title, "axes: " + ", ".join(axes[:4]).replace("[", "(").replace("]", ")")
                           if axes else "")]
    if len(groups) > CHART_ROWS:
        pkg.clock.cut("series of a chart past its first %d left out" % CHART_ROWS, len(groups) - CHART_ROWS)
    for cats, cols in groups[:CHART_ROWS]:
        keys = sorted(set(cats) | set(k for _n, v in cols for k in v))
        most = max(2, min(CHART_ROWS, CHART_CELLS // (len(cols) + 1)))
        rows = [row_line([""] + [dr._esc(n) for n, _v in cols])] if any(n for n, _v in cols) else []
        for k in keys[:most]:
            rows.append(row_line([dr._esc(cats.get(k, "%d" % (k + 1)))] + [v.get(k, "") for _n, v in cols]))
        if len(keys) > most:
            pkg.clock.cut("rows of a chart past its first %d left out" % most, len(keys) - most)
        out.append("\n".join(rows))
    return out


def diagram(pkg, part):
    """A SmartArt diagram's texts as a list, nested as the diagram's own tree is."""
    root, texts, kids, below, tops = pkg.xml(part), {}, {}, set(), []
    for pt in root.iter(DGM + "pt") if root is not None else ():
        pkg.clock.tick()
        t = dr._one_line(words(pt))
        if t and pt.get("type") not in ("pres", "parTrans", "sibTrans"):
            texts[pt.get("modelId")] = t
        tops.append(pt.get("modelId"))
    for c in root.iter(DGM + "cxn") if root is not None else ():
        if c.get("type", "parOf") == "parOf":
            kids.setdefault(c.get("srcId"), []).append((dr._int(c.get("srcOrd")), c.get("destId")))
            below.add(c.get("destId"))
    seen = set()

    def items(ids, depth):
        out = []
        for i in ids:
            if i in seen or len(seen) > 20 * POINTS:
                continue
            seen.add(i)
            under = items([x for _n, x in sorted(kids.get(i, ()), key=lambda x: x[0])], depth + 1) if depth < 20 else []
            if i in texts:
                out.append(("- ", [para(dr._esc(texts.pop(i))), dr._list(under)]))
            else:
                out.extend(under)
        return out
    got = items([i for i in tops if i not in below], 0)
    got += [("- ", [para(dr._esc(t))]) for t in texts.values()]          # (a text no tree holds)
    if len(got) > POINTS:
        pkg.clock.cut("texts of a diagram past %d left out" % POINTS, len(got) - POINTS)
    return [x for x in [dr._list(got[:POINTS])] if x]


def drawn(pkg, part, el):
    """The blocks a graphic stands for: a chart's figures, a diagram's texts; none for a picture."""
    rels = pkg.rels(part)
    if el.tag == C + "chart":
        kind, target, ext = rels.get(el.get(R + "id"), ("", "", True))
        return [] if ext else chart(pkg, target)
    if el.tag == DGM + "relIds":
        kind, target, ext = rels.get(el.get(R + "dm"), ("", "", True))
        return [] if ext else diagram(pkg, target)
    if el.tag.endswith("/chartex}chart"):
        return [dr.state_marker("chart", dr.UNREAD, "")]
    return []


def alt_of(el, was=""):
    """A picture's words for who does not see it: none where they are a path of its author's machine."""
    alt = dr._one_line(el.get("descr") or el.get("alt") or "")
    return was if not alt or re.match(r"(?i)[a-z]:[\\/]|\\\\|/|file:", alt) else alt


def says(text, href):
    """Whether a link's words are its address."""
    text, href = text.strip().rstrip("/"), href.strip().rstrip("/")
    return text in (href, href.partition("://")[2], href.partition("mailto:")[2])


def link(text, href):
    """A Markdown text with the address it links to; the text alone where it says the address itself."""
    return text if says(dr._unesc(text), href) else dr._link(text, href)


def clicked(pkg, part, el):
    """The address outside the file that a click on a DrawingML element opens, or ""."""
    k = el.find(A + "hlinkClick") if el is not None else None
    _kind, href, ext = pkg.rels(part).get(k.get(R + "id"), ("", "", False)) if k is not None else ("", "", False)
    return href if ext else ""


def embedded(pkg, part, rid, what):
    """The marker of a file that lies inside the document."""
    _kind, target, _ext = pkg.rels(part).get(rid, ("", "", False))
    return dr.state_marker("file", dr.UNREAD, target, dr._one_line(what or "").replace("[", "(").replace("]", ")"))


def para(s):
    """Text as a paragraph. A list or a number that its author typed stays as typed: it says what it looks like."""
    return dr._escape(dr._lines(s), lists=False)


def in_cell(s):
    """Text as a paragraph of a table's cell: no line of its own, so a "-" or a ">" needs no escape."""
    return dr._apart(dr._lines(s))


def chosen(el):
    """What an mc:AlternateContent shows: its choice, the copy for older programs only where there is none."""
    k = el.find(MC + "Choice")
    return k if k is not None else el.find(MC + "Fallback")


# ---------------------------------------------------------------- lists and their numbers

def roman(n):
    out = ""
    for v, s in ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
                 (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        out += s * (n // v)
        n %= v
    return out


def spelled(n, kind):
    """A list's number as its kind writes it; None for a kind this does not know, for a number a program may write
    otherwise: no number is better than a wrong one."""
    if kind == "none":
        return ""
    if kind in ("decimal", "decimalZero") and 0 <= n < 10 ** 9:
        return ("%d" if kind == "decimal" else "%02d") % n
    if kind in ("lowerLetter", "upperLetter") and 0 < n <= 260:
        s = chr(97 + (n - 1) % 26) * ((n - 1) // 26 + 1)       # z, aa, bb
        return s if kind == "lowerLetter" else s.upper()
    if kind in ("lowerRoman", "upperRoman") and 0 < n < 4000:
        return roman(n) if kind == "lowerRoman" else roman(n).upper()
    return None


def cell_item(item, text):
    """A cell's paragraph with its bullet or number."""
    return text if item is None else dr._esc(item[1]) + " " + text if item[1] else dr.BULLET + text


def list_block(items):
    """[(depth, mark, text)] of paragraphs side by side as one nested Markdown list. `mark`: "" for a bullet, else the
    number as the document shows it: `1.` stays an ordered item, `(a)` or `2.1` stands at the head of a bullet's text. `text`
    is not yet a paragraph (para())."""
    root, at = [], []
    for depth, mark, text in items:
        while at and at[-1][0] >= depth:
            at.pop()
        sign = mark + " " if re.match(r"\d{1,9}[.)]$", mark) else "- "
        inner = []
        (at[-1][1] if at else root).append((sign, para(dr._esc(mark) + " " + text if mark and sign == "- " else text), inner))
        at.append((depth, inner))

    def md(box):
        return dr._list([(sign, [text, md(inner)]) for sign, text, inner in box])
    return md(root)


# ---------------------------------------------------------------- Word

class Styles(object):
    """What Word's paragraph styles say of a paragraph: its level in the outline, its list."""

    def __init__(self, root):
        self.own, self.default, self.lists, self.known, self.looks = {}, None, {}, {}, {}
        for s in root.iter(W + "style") if root is not None else ():
            sid, kind, ppr = s.get(W + "styleId"), s.get(W + "type"), s.find(W + "pPr")
            if kind == "paragraph":
                self.own[sid] = (ppr, (val(s, "name") or "").lower(), val(s, "basedOn"))
                if s.get(W + "default") in ("1", "true"):
                    self.default = sid
            elif kind == "character":
                self.looks[sid] = (val(s.find(W + "rPr"), "vertAlign"), val(s, "basedOn"))
            elif kind == "numbering" and ppr is not None:
                self.lists[sid] = val(ppr.find(W + "numPr"), "numId")

    def raised(self, rpr):
        """Whether a run's own look, or its style's, raises it."""
        look, sid = val(rpr, "vertAlign"), val(rpr, "rStyle")
        for _ in range(20):
            if look or sid not in self.looks:
                break
            look, sid = self.looks[sid]
        return look == "superscript"

    def style(self, sid):
        """(level in the outline 1-9 or 0, list's id or None, level in the list or None, what else says that level: the
        paragraph's own style, the one that names the list, that list)."""
        if sid not in self.known:
            level = num = lvl = named = None
            seen, at = set(), sid
            while at in self.own and at not in seen and len(seen) < 50:
                seen.add(at)
                ppr, name, base = self.own[at]
                if level is None:
                    level = self.outline(ppr)
                if level is None:
                    m = re.match(r"heading ([1-9])$", name)
                    level = int(m.group(1)) if m else 1 if name == "title" else None
                own = ppr.find(W + "numPr") if ppr is not None else None
                if num is None and own is not None:
                    num, named = val(own, "numId"), at
                    lvl = val(own, "ilvl") if lvl is None else lvl
                at = base
            self.known[sid] = (level or 0, num, dr._int(lvl, None), (sid, named, num))
        return self.known[sid]

    @staticmethod
    def outline(ppr):
        """The level a paragraph's properties name: 1-9, 0 for "body text", None where they name none."""
        n = dr._int(val(ppr, "outlineLvl"), -1)
        return None if n < 0 else n + 1 if n < 9 else 0

    def of(self, ppr):
        """(level in the outline, (list's id, level, style) or None) of a paragraph."""
        level, num, lvl, named = self.style(val(ppr, "pStyle") or self.default)
        own = ppr.find(W + "numPr") if ppr is not None else None
        if own is not None:                            # (one that names a list and no level has its style's level)
            num = val(own, "numId") or num
            if val(own, "ilvl") is not None:
                lvl, named = dr._int(val(own, "ilvl"), 0), None
        direct = self.outline(ppr)
        return level if direct is None else direct, (num, lvl, named) if num not in (None, "0") else None


class Numbers(object):
    """The numbers Word gives the paragraphs of its lists, counted as it counts them: the lists made of one pattern (an
    abstractNum) go on from one another, but for one that names its own start."""

    def __init__(self, root, styles):
        self.styles, self.patterns, self.nums, self.linked = styles, {}, {}, {}
        self.stories, self.unknown = {}, 0
        self.story("body")
        for a in root.findall(W + "abstractNum") if root is not None else ():
            aid = a.get(W + "abstractNumId")
            self.patterns[aid] = dict(x for x in map(self.level, a.findall(W + "lvl")[:LEVELS]) if 0 <= x[0] < LEVELS)
            if val(a, "numStyleLink"):
                self.linked[aid] = val(a, "numStyleLink")       # (its levels are those of a list's style)
        for n in root.findall(W + "num") if root is not None else ():
            starts, own = {}, {}
            for o in n.findall(W + "lvlOverride")[:LEVELS]:
                k = dr._int(o.get(W + "ilvl"), 0)
                if val(o, "startOverride") is not None:
                    starts[k] = dr._int(val(o, "startOverride"), 1)
                if o.find(W + "lvl") is not None and 0 <= k < LEVELS:
                    own[k] = self.level(o.find(W + "lvl"))[1]
            self.nums[n.get(W + "numId")] = (val(n, "abstractNumId"), starts, own)

    @staticmethod
    def level(x):
        """(its index, (kind, text, start, after which level it starts anew, plain digits throughout, its style))."""
        text = "" if on(x.find(W + "rPr"), "vanish") else val(x, "lvlText") or ""
        kind = val(x, "numFmt") or ("decimal" if x.find(MC + "AlternateContent") is None else "?")     # (a format of the author's own)
        kind, text = (kind, text) if len(text) < 200 else ("?", "%1")
        return dr._int(x.get(W + "ilvl"), 0), (
            kind, text, dr._int(val(x, "start"), 0),
            dr._int(val(x, "lvlRestart"), None), on(x, "isLgl"), val(x, "pStyle"))

    def story(self, name):
        """Goes over to the counts of the body, of the text boxes, of the notes: each has its own. The one gone from."""
        was = getattr(self, "name", name)
        self.name = name
        self.counts, self.begun = self.stories.setdefault(name, ({}, set()))
        return was

    def pattern(self, num):
        """(the pattern of a list, its levels, its own starts)."""
        aid, starts, own = self.nums.get(num, (None, {}, {}))
        if aid in self.linked:
            aid = self.nums.get(self.styles.lists.get(self.linked[aid]), (None,))[0]
        levels = self.patterns.get(aid)
        return aid, dict(list(levels.items()) + list(own.items())) if levels and own else levels, starts

    def mark(self, num, lvl, named):
        """(level in the list, mark) of a paragraph: "" for a bullet, for a number of a kind not known too; None for a
        paragraph that shows none."""
        aid, levels, starts = self.pattern(num)
        if not levels:
            return None
        if named is not None:                          # a style's list: its level is the one that names the style
            by = dict((v[5], k) for k, v in (self.pattern(named[2])[1] or {}).items() if v[5])
            lvl = by.get(named[0], by.get(named[1]) if lvl is None else lvl)
        lvl = lvl or 0
        if lvl not in levels:
            return None
        kind, text = levels[lvl][:2]
        start = starts.get(lvl, levels[lvl][2])            # (each time the level starts anew, the standard says)
        count = self.counts.setdefault(aid, {})
        if lvl in starts and (num, lvl) not in self.begun:
            count.pop(lvl, None)
        self.begun.add((num, lvl))
        for k in levels:
            if k < lvl and k not in count:             # a list that opens at a deeper level: those above stand at their start
                count[k] = starts.get(k, levels[k][2])
        count[lvl] = count[lvl] + 1 if lvl in count else start
        for k in [k for k in count if k > lvl]:
            back = levels[k][3] if k in levels else None
            if back is None or back and lvl < back:
                del count[k]
        if kind == "bullet":
            return (lvl, "") if text else None
        parts = re.split(r"%([1-9])", text)
        for i in range(1, len(parts), 2):
            k = int(parts[i]) - 1
            sort = levels[k][0] if k in levels else "?"
            if levels[lvl][4] and sort not in ("none", "decimalZero"):
                sort = "decimal"                       # ("Article II", then "2.01")
            # (what stands for a level above that shows no number is not known)
            parts[i] = spelled(count[k], sort) if k in count and (k == lvl or k < lvl and sort != "none") else None
            if parts[i] is None:
                self.unknown += 1
                return lvl, ""
        got = dr._one_line("".join(parts))
        return (lvl, got) if got else None


_WRAPS = frozenset(W + t for t in ("sdt", "sdtContent", "customXml", "ins", "moveTo", "smartTag"))
_BLOCKS = frozenset((W + "tbl", W + "altChunk", MC + "AlternateContent"))
_GONE = frozenset(W + t for t in ("del", "moveFrom", "pPr", "rPr", "delText", "delInstrText", "sdtPr", "rt"))
_ADDRESS = re.compile(r"\]\((?:<[^<>]*>|[^()\s]*)\)")   # of a Markdown link
_QUOTED = re.compile(r'"([^"]*)"|\\(\w)|([^\s"\\]\S*)')


def field_link(code):
    """The address of a HYPERLINK field outside the document, or ""."""
    code = code.strip()
    if not re.match(r"(?i)HYPERLINK\b", code):
        return ""
    href, place, after = "", "", ""
    for quoted, switch, bare in _QUOTED.findall(code[9:][:dr.TAG_MAX]):
        if switch:
            after = switch.lower()
            continue
        if after == "l":
            place = quoted or bare
        elif after not in ("o", "t") and not href:         # (a tip's words, a window's name)
            href = quoted or bare
        after = ""
    return href + ("#" + place if place and href and "#" not in href else "") if href else ""


class Word(object):
    """A Word document in its own order. Its text is shown with the tracked changes accepted."""

    def __init__(self, pkg):
        self.pkg, self.clock, self.part = pkg, pkg.clock, pkg.main
        self.notes, self.label, self.hidden, self.celled, self.carried, self.ended = [], {}, 0, False, [], set()
        self.styles = Styles(pkg.xml(pkg.near(pkg.main, "styles", "word/styles.xml")))
        self.numbers = Numbers(pkg.xml(pkg.near(pkg.main, "numbering", "word/numbering.xml")), self.styles)

    def text(self):
        root = self.pkg.xml(self.part, BODY_BYTES)
        body = root.find(W + "body") if root is not None else None
        if body is None:
            return "", "the document's text could not be read"
        out, said = [], []
        try:
            self.pair(body)
            for block in self.blocks(body, 0):
                out.append(block)
            for block in self.note_defs():
                out.append(block)
        except dr.Late:
            said.append("the time ran out in the text: what comes after its last words here is not read; --download has no "
                        "time limit")
            self.clock.finishing()
        said.append(self.draft(body))
        if self.hidden:
            said.append("%d hidden word(s) left out" % self.hidden)
        if self.numbers.unknown:
            said.append("%d automatic number(s) of a kind not read here left out" % self.numbers.unknown)
        return "\n\n".join(out), dr._join(*said)

    def pair(self, story):
        """The fields of a text that have an end: only of these is it known which words are the link's."""
        self.carried, self.ended, begun = [], set(), []
        for x in story.iter(W + "fldChar"):
            kind = x.get(W + "fldCharType")
            if kind == "begin":
                begun.append(x)
            elif kind == "end" and begun:
                self.ended.add(begun.pop())

    @staticmethod
    def draft(body):
        """What says that a file is still being worked on: its reviewers' comments, which are left out, and its tracked
        changes, which the text shows as accepted."""
        comments = sum(1 for _ in body.iter(W + "commentReference"))
        changes = sum(1 for t in ("ins", "del", "moveTo", "moveFrom") for _ in body.iter(W + t))
        return dr._join("%d reviewer comment(s) left out" % comments if comments else "",
                        "%d tracked change(s) read as accepted" % changes if changes else "")

    # -- the notes: the call where it stands, the note's text under the same label at the end
    def note(self, kind, nid):
        if (kind, nid) not in self.label:
            self.label[kind, nid] = "%d" % (len(self.label) + 1)
            self.notes.append((kind, nid))
        return "[^%s]" % self.label[kind, nid]

    def note_defs(self):
        roots, i, lost = {}, 0, 0
        while i < len(self.notes):                         # (a note may call another)
            kind, nid = self.notes[i]
            i += 1
            if kind not in roots:
                part = self.pkg.near(self.pkg.main, kind + "s", "word/%ss.xml" % kind)
                root = self.pkg.xml(part)
                roots[kind] = (part, dict((n.get(W + "id"), n) for n in root) if root is not None else {})
            self.part, box = roots[kind]
            if nid in box:
                self.numbers.story(kind)
                self.pair(box[nid])
                got = dr._note_def(self.label[kind, nid], list(self.blocks(box[nid], 0)))
                if got:
                    yield got
            else:
                lost += 1
        self.part = self.pkg.main
        if lost:
            self.clock.cut("notes whose text is not in the file", lost)

    # -- blocks
    def blocks(self, el, depth):
        """The paragraphs and tables inside `el`, one after another."""
        if depth > dr.DEPTH - 30:                          # (what a paragraph's own runs and drawings take is left to them)
            text = para(dr._esc(dr._space("".join(t.text or "" for t in el.iter(W + "t")))))
            if text:
                yield text
            return
        items = []                                         # the open list's: (depth, mark, text)
        try:
            for ch in el:
                self.clock.tick()
                if ch.tag != W + "p":
                    if items and (ch.tag in _WRAPS or ch.tag in _BLOCKS):
                        yield list_block(items)
                        items = []
                    for block in self.block(ch, depth):
                        yield block
                    continue
                after = []
                text = self.inline(ch, after, depth)
                level, mark = self.place(ch, text)
                if mark is not None and not level and not self.celled:
                    if text.strip():
                        items.append((mark[0], mark[1], text))
                elif text.strip() or self.celled and mark and mark[1]:     # (a cell may hold its row's number alone)
                    if items:
                        yield list_block(items)
                        items = []
                    yield self.paragraph(text, level, mark[1] if mark else None)
                if after:
                    if items:
                        yield list_block(items)
                        items = []
                    for block in after:
                        yield block
        except dr.Late:
            if items:
                yield list_block(items)
            raise
        if items:
            yield list_block(items)

    def place(self, p, text):
        """(level in the outline, (depth, mark) in a list or None) of a paragraph. Each paragraph of a list counts, an empty
        one too, as Word counts them; not a hidden one, nor one whose end is deleted, for it is one with the next."""
        ppr = p.find(W + "pPr")
        level, num = self.styles.of(ppr)
        if num is None:
            return level, None
        look = ppr.find(W + "rPr") if ppr is not None else None
        if look is not None and (look.find(W + "del") is not None or look.find(W + "moveFrom") is not None or
                                 not text.strip() and on(look, "vanish")):
            return level, None
        return level, self.numbers.mark(*num)

    def paragraph(self, text, level, mark):
        """A paragraph out of a list, or in a table's cell: a heading, a numbered one, a plain one."""
        if self.celled:
            return cell_item(mark if mark is None else (0, mark), in_cell(text)).strip()
        head = dr._esc(mark) + " " if mark else ""
        if level and len(_ADDRESS.sub("]", text)) <= (CLAUSE_CHARS if text.rstrip()[-1:] in ".;:\u3002" else dr.TITLE_CHARS):
            return dr._heading(level, head + text)
        return para(head + text)

    def block(self, ch, depth):
        """The blocks of what stands beside the paragraphs."""
        if ch.tag == W + "tbl":
            for block in self.table(ch, depth):
                yield block
        elif ch.tag in _WRAPS:
            for block in self.blocks(ch, depth + 1):
                yield block
        elif ch.tag == MC + "AlternateContent":
            if chosen(ch) is not None:
                for block in self.blocks(chosen(ch), depth + 1):
                    yield block
        elif ch.tag == W + "altChunk":
            yield embedded(self.pkg, self.part, ch.get(R + "id"), "")

    def kids(self, el, tag, depth=0):
        """The rows of a table, the cells of a row, those inside a content control too."""
        for ch in el:
            if ch.tag == tag:
                yield ch
            elif ch.tag in _WRAPS and depth < 10:
                for x in self.kids(ch, tag, depth + 1):
                    yield x

    def table(self, tbl, depth):
        """A table's rows, a line each: a cell that another covers is empty. One column is a frame round a text, not a
        table: its paragraphs."""
        rows, width = [], 0
        for tr in self.kids(tbl, W + "tr"):
            pr = tr.find(W + "trPr")
            if pr is not None and pr.find(W + "del") is not None:
                continue
            row = [""] * self.span(val(pr, "gridBefore"), 0)
            for tc in self.kids(tr, W + "tc"):
                own = tc.find(W + "tcPr")
                merged = own.find(W + "vMerge") if own is not None else None
                row.append(None if merged is not None and merged.get(W + "val") != "restart" else tc)
                row += [""] * (self.span(val(own, "gridSpan"), 1) - 1)
            rows.append(row)
            width = max(width, len(row))
        for row in rows:
            if width == 1:
                for tc in row:
                    for block in self.cell(tc, depth + 1):
                        yield block
                continue
            was, self.celled = self.celled, True
            cells = [dr.cell_line(self.cell(x, depth + 1)) for x in row]
            self.celled = was
            if any(x.strip() for x in cells):
                yield row_line(cells)

    def cell(self, tc, depth):
        """The blocks of a table's cell; none of one that another covers. No link's field goes on past it."""
        self.carried = []
        for block in self.blocks(tc, depth) if tc is not None and tc != "" else ():
            yield block
        self.carried = []

    def span(self, n, least):
        """How many columns a cell takes, held to WIDTH and to what one document's tables may hold."""
        n = max(least, min(dr._int(n, least), dr.WIDTH))
        self.clock.cells += n
        if n > 1 and self.clock.cells > dr.DOC_CELLS:
            self.clock.cut("merged cells past %d of the tables' cells read as one column" % dr.DOC_CELLS)
            return least
        return n

    # -- a paragraph
    def inline(self, el, after, depth):
        """A paragraph's text in order. What stands apart from its line - a text box, a chart - goes to `after`."""
        # `fields`: the open ones, each [its code, where its result begins, whether its code goes on, the paragraphs it has
        # passed, whether it has an end]; `coded`: how many are in their code; `linked`: where the last link was put;
        # `high`: whether the run is raised
        out, math, coded, linked, high = [], [False], [0], [-1], [False]
        fields, self.carried = [[code, 0, False, n + 1, True] for code, n in self.carried], []

        def add(t, link=False):
            if t and not coded[0]:                         # (a field's code may hold other fields' results)
                if math[0] and not t[:1].isspace() and t[:1] not in ".,;:!?)]":
                    out.append(" ")
                math[0] = False
                if link:
                    linked[0] = len(out)
                out.append(t)

        def linked_from(at, href):
            if href and linked[0] < at < len(out):         # (no link inside a link)
                out[at:] = [link("".join(out[at:]), href)]
                linked[0] = at

        def turn(ch, gone=False):
            """A field's begin, the end of its code, its end; `gone`: in deleted text."""
            kind = ch.get(W + "fldCharType")
            if kind == "begin":
                fields.append(["", len(out), True, 0, ch in self.ended])
                coded[0] += 1
                if not gone:
                    self.form(ch, fields, out)
            elif kind == "separate" and fields:
                coded[0] -= fields[-1][2]
                fields[-1][1:3] = [len(out), False]
            elif kind == "end" and fields:
                code, at, open_ = fields.pop()[:3]
                coded[0] -= open_
                linked_from(at, field_link(code))

        def walk(node, depth):
            if depth > dr.DEPTH:
                add(dr._esc("".join(x.text or "" for x in node.iter(W + "t"))))
                return
            for ch in node:
                t = ch.tag
                self.clock.tick()
                if t == W + "t":
                    add(dr.up(dr._esc(ch.text or "")) if high[0] else dr._esc(ch.text or ""))
                elif t in _GONE:
                    if t == W + "del" or t == W + "moveFrom":  # (a field's end may be all that was deleted)
                        for x in ch.iter(W + "fldChar"):
                            turn(x, True)
                elif t == W + "r":
                    pr = ch.find(W + "rPr")
                    if pr is not None and on(pr, "vanish"):
                        self.hidden += sum(len((x.text or "").split()) for x in ch.iter(W + "t"))
                        if ch.find(W + "fldChar") is None:
                            continue
                    was, high[0] = high[0], pr is not None and self.styles.raised(pr)
                    walk(ch, depth + 1)
                    high[0] = was
                elif t in (W + "tab", W + "ptab"):
                    add("\t")
                elif t in (W + "br", W + "cr"):
                    add("\n")
                elif t == W + "noBreakHyphen":
                    add(dr.up("\u2011") if high[0] else "\u2011")
                elif t == W + "sym":
                    sign = dr._esc(dr.symbol(ch.get(W + "font"), dr._int("0x" + (ch.get(W + "char") or "0"), 0, 16)))
                    add(dr.up(sign) if high[0] else sign)
                elif t in (W + "footnoteReference", W + "endnoteReference"):
                    add(self.note(t[len(W):-len("Reference")], ch.get(W + "id")))
                elif t in (dr.M_NS + "oMath", dr.M_NS + "oMathPara"):
                    maths = [ch] if t == dr.M_NS + "oMath" else ch.findall(dr.M_NS + "oMath")
                    said = [dr._code(x) for x in (dr.omml_text(m).strip() for m in maths) if x]
                    if said:
                        if out and not out[-1][-1:].isspace():
                            out.append(" ")
                        add(" ".join(said))
                        math[0] = True
                elif t == W + "fldChar":
                    turn(ch)
                elif t == W + "instrText":
                    if fields and len(fields[-1][0]) < dr.TAG_MAX:
                        fields[-1][0] += ch.text or ""
                elif t == W + "fldSimple":
                    at = len(out)
                    walk(ch, depth + 1)
                    linked_from(at, field_link(ch.get(W + "instr") or ""))
                elif t == W + "hyperlink":
                    at = len(out)
                    walk(ch, depth + 1)
                    _k, href, ext = self.pkg.rels(self.part).get(ch.get(R + "id"), ("", "", False))
                    place = ch.get(W + "anchor")
                    linked_from(at, href + ("#" + place if place and "#" not in href else "") if ext else "")
                elif t in (W + "drawing", W + "pict", W + "object"):
                    self.drawing(ch, add, after, depth + 1)
                elif t == MC + "AlternateContent":
                    if chosen(ch) is not None:
                        walk(chosen(ch), depth + 1)
                elif t == W + "ruby":
                    base, over = ch.find(W + "rubyBase"), ch.find(W + "rt")
                    walk(base if base is not None else (), depth + 1)
                    over = dr._one_line("".join(x.text or "" for x in over.iter(W + "t"))) if over is not None else ""
                    add("(%s)" % dr._esc(over) if over else "")
                else:
                    walk(ch, depth + 1)
        walk(el, depth)
        for code, at, open_, n, ended in reversed(fields):     # a link over several paragraphs: each has its words' address
            href = "" if open_ or not ended or n >= LINK_PARAGRAPHS else field_link(code)
            if href:
                linked_from(at, href)
                self.carried = [(code, n)]
        return "".join(out)

    @staticmethod
    def form(ch, fields, out):
        """A form's box, ticked or not, and what was chosen in its list: they stand in no text of the file."""
        box, choice = ch.find(W + "ffData/" + W + "checkBox"), ch.find(W + "ffData/" + W + "ddList")
        if box is not None:
            ticked = on(box, "checked")
            out.append("\u2612" if (on(box, "default") if ticked is None else ticked) else "\u2610")
        elif choice is not None:
            names = [x.get(W + "val") or "" for x in choice.findall(W + "listEntry")]
            n = dr._int(val(choice, "result") or val(choice, "default"))
            out.append(dr._esc(names[n]) if 0 <= n < len(names) else "")

    def drawing(self, el, add, after, depth):
        """A drawing's pictures where it stands; its text boxes, chart, diagram after the paragraph."""
        rels, ole = self.pkg.rels(self.part), el.find(OF + "OLEObject")

        def walk(node, alt, href, depth):
            """`alt`, `href`: what the elements round this one say of its picture. What a child says is for those after it."""
            for x in node:
                self.clock.tick()
                if x.tag == MC + "AlternateContent":
                    x = chosen(x)
                    if x is not None and depth < dr.DEPTH:
                        walk(x, alt, href, depth + 1)
                    continue
                if x.tag == W + "txbxContent":
                    was = self.numbers.story("box")
                    after.extend(self.blocks(x, depth + 1))
                    self.numbers.story(was)
                    self.carried = []
                    continue
                if x.tag == WP + "docPr" or x.tag.endswith("}cNvPr"):
                    alt, href = alt_of(x, alt), clicked(self.pkg, self.part, x) or href
                elif x.tag in (A + "blip", V + "imagedata"):
                    kind, name, ext = rels.get(x.get(R + "embed") or x.get(R + "id"), ("", "", True))
                    if name and not ext:
                        add(dr._link(dr._pic(alt, name), href), bool(href))
                else:
                    after.extend(drawn(self.pkg, self.part, x))
                if depth < dr.DEPTH:
                    own = x.tag.rpartition("}")[2] in ("pic", "wsp", "wgp", "grpSp", "graphicFrame", "shape", "group")
                    got = walk(x, alt_of(x, alt) if x.tag == V + "shape" else alt, href, depth + 1)
                    alt, href = (alt, href) if own else got
            return alt, href
        walk(el, "", "", depth)
        if ole is not None and not (ole.get("ProgID") or "").startswith("Equation"):
            add(" " + embedded(self.pkg, self.part, ole.get(R + "id"), ole.get("ProgID")))


# ---------------------------------------------------------------- PowerPoint

# the kinds of placeholders whose text looks as the master's body, or its title, says
_PLACE = {"obj": "body", "subTitle": "body", "ctrTitle": "title"}


class Deck(object):
    """A presentation: each slide its number and title as a heading, then its shapes in the file's order, then its notes."""

    def __init__(self, pkg):
        self.pkg, self.clock, self.comments, self.hidden = pkg, pkg.clock, 0, 0
        self.runs_link = False                             # whether the shape in hand has a link of its own words
        self.looks, self.unknown = {}, 0
        self.unread = 0

    def text(self):
        pkg, out, said = self.pkg, [], []
        root = pkg.xml(pkg.main)
        rels = pkg.rels(pkg.main)
        ids = [x.get(R + "id") for x in root.iter(P + "sldId")] if root is not None else []
        slides = [rels[i][1] if i in rels and not rels[i][2] else "" for i in ids]
        if not any(slides):
            slides = sorted((n for n in pkg.zf.names if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                            key=lambda n: dr._int(re.sub(r"\D", "", n)))     # (the list did not arrive)
        n = 0
        try:
            for n, part in enumerate(slides, 1):
                self.slide(n, part, out)
        except dr.Late:
            said.append("the time ran out in slide %d: the rest of it and what comes after are not read; --download has no "
                        "time limit" % n)
        if self.hidden:
            said.append("%d hidden shape(s) read with the others" % self.hidden)
        if self.unknown:
            said.append("%d automatic number(s) of a kind not read here left out" % self.unknown)
        if self.comments:
            said.append("%d reviewer comment(s) left out" % self.comments)
        if self.unread and self.unread == n:
            return "", dr._join("none of its slides could be read", *said)
        return "\n\n".join(x for x in out if x), dr._join(*said)

    def slide(self, n, part, out):
        """A slide's blocks, added to `out` one by one: what came before the time ran out stands."""
        root = self.pkg.xml(part) if part else None
        if root is None:
            self.unread += 1
            out += [dr.slide_heading(n, ""), dr.state_marker("slide", dr.UNREAD, "%d" % n)]
            return
        self.part, title = part, None
        tree = root.find(P + "cSld/" + P + "spTree")
        for sp in root.iter(P + "sp"):
            if self.holder(sp) in ("title", "ctrTitle"):
                got = " ".join(self.line(p, False) for p in sp.iter(A + "p"))
                if 0 < len(got.strip()) <= dr.TITLE_CHARS:
                    whole = " ".join(self.line(p) for p in sp.iter(A + "p"))
                    title = (sp, whole if whole != got else dr._link(got, self.link(next(sp.iter(P + "cNvPr"), None))))
                break                                      # (a whole paragraph as a title stands in its place)
        out.append(dr.slide_heading(n, title[1] if title else ""))
        if (root.get("show") or "") in ("0", "false"):
            out.append(dr.state_marker("slide", dr.UNSEEN, "%d" % n))
        if tree is not None:
            self.shapes(tree, title[0] if title else None, out, 0)
        for kind, target, ext in self.pkg.rels(part).values():
            if kind == "notesSlide" and not ext:
                notes = self.pkg.xml(target)
                self.part = target
                said = [self.line(p) for sp in (notes.iter(P + "sp") if notes is not None else ())
                        if self.holder(sp) == "body" for p in sp.iter(A + "p")]
                said = "\n".join(x for x in said if x.strip())
                if said:
                    out.append("notes: " + dr._lines(said))
            elif kind == "comments" and not ext:           # (a thread of the new kind too)
                box = self.pkg.xml(target)
                self.comments += sum(1 for x in box.iter() if x.tag.endswith("}cm")) if box is not None else 0

    @staticmethod
    def holder(sp):
        """The kind of placeholder a shape fills, "" for none."""
        ph = next(sp.iter(P + "ph"), None)
        return "" if ph is None else ph.get("type") or "obj"

    def link(self, el):
        return clicked(self.pkg, self.part, el)

    def line(self, p, links=True):
        """A paragraph's text."""
        out = []
        for k in p:
            self.clock.tick()
            if k.tag in (A + "r", A + "fld"):
                t = dr._esc("".join(x.text or "" for x in k.iter(A + "t"))).replace("\v", "\n")
                if raises(k):
                    t = dr.up(t)
                href = self.link(k.find(A + "rPr")) if links else ""
                self.runs_link = self.runs_link or bool(href)
                if href and out and out[-1][1] == href:
                    out[-1][0] += t                        # (one link, its words in several runs)
                else:
                    out.append([t, href])
            elif k.tag == A + "br":
                out.append(["\n", ""])
            elif k.tag != A + "pPr" and k.tag != A + "endParaRPr":
                out += [[dr._code(dr.omml_text(m).strip()), ""] for m in k.iter(dr.M_NS + "oMath")]
        return "".join(link(t, href) if href else t for t, href in out)

    def shapes(self, group, title, out, depth):
        """The blocks of a group's shapes."""
        for sh in group:
            self.clock.tick()
            about = next(sh.iter(P + "cNvPr"), None) if sh.tag != MC + "AlternateContent" else None
            if about is not None and about.get("hidden") in ("1", "true"):
                self.hidden += 1
            if sh.tag == P + "grpSp" and depth < dr.DEPTH:
                self.shapes(sh, title, out, depth + 1)
            elif sh.tag == MC + "AlternateContent" and depth < dr.DEPTH:
                if chosen(sh) is not None:
                    self.shapes(chosen(sh), title, out, depth + 1)
            elif sh.tag == P + "sp":
                body = sh.find(P + "txBody")
                if sh is title or body is None or self.holder(sh) == "sldNum":
                    continue                               # a number of its own line read as a figure of the slide
                out.extend(self.frame(sh, body))
            elif sh.tag == P + "pic":
                self.picture(sh, out)
            elif sh.tag == P + "graphicFrame":
                self.graphic(sh, out)

    def frame(self, sh, body):
        """A shape's paragraphs."""
        self.runs_link = False
        got = list(self.marked(body, self.look_of(sh)))
        href = self.link(next(sh.iter(P + "cNvPr"), None))
        first = next((i for i, x in enumerate(got) if x[1].strip()), None)
        if href and first is not None and not self.runs_link:
            got[first] = (got[first][0], link(got[first][1], href))   # (one address for all of the shape: at its first words)
        return self.listed(got)

    @staticmethod
    def listed(paragraphs):
        """The blocks of what marked() gave: those with a bullet or a number of theirs, side by side, are a list."""
        got, items = [], []
        for item, text in paragraphs:
            if item is None or not text.strip():
                if items and text.strip():
                    got.append(list_block(items))
                    items = []
                got.append(para(text))
            else:
                items.append(item + (text,))
        if items:
            got.append(list_block(items))
        return [x for x in got if x]

    def marked(self, body, looks):
        """((level, mark) or None, text) of each paragraph: "" for a bullet, else its number. The program counts a number
        by the paragraphs before it: one with no number, or of another kind, at its level or above starts the count anew."""
        counts = {}
        for p in body.iter(A + "p"):
            text, ppr = self.line(p), p.find(A + "pPr")
            lvl = min(max(dr._int(ppr.get("lvl") if ppr is not None else 0, 0), 0), 8)
            look = next((x for x in [self.bullet(ppr)] + [x.get(lvl) for x in looks] if x), "none")
            if look not in ("none", "bullet") and not text.strip():
                continue                                   # (an empty one has no number and takes none)
            for k in [k for k in counts if k > lvl]:
                del counts[k]
            if look in ("none", "bullet"):
                counts.pop(lvl, None)
                yield None if look == "none" else (lvl, ""), text
                continue
            kind, start = look
            n = counts[lvl][1] + 1 if lvl in counts and counts[lvl][0] == look else start
            counts[lvl] = (look, n)
            m = re.match(r"(arabic|alphaLc|alphaUc|romanLc|romanUc)(Period|ParenR|ParenBoth|Plain)$", kind)
            # (what PowerPoint has after "z" is not known: Word's "aa, bb" and "aa, ab" are both met)
            said = spelled(n, {"arabic": "decimal", "alphaLc": "lowerLetter", "alphaUc": "upperLetter", "romanLc": "lowerRoman",
                               "romanUc": "upperRoman"}[m.group(1)]) if m and (n <= 26 or kind[:5] != "alpha") else None
            if said is None:
                self.unknown += 1
                yield (lvl, ""), text
            else:
                yield (lvl, {"Period": "%s.", "ParenR": "%s)", "ParenBoth": "(%s)", "Plain": "%s"}[m.group(2)] % said), text

    @staticmethod
    def bullet(ppr):
        """What a paragraph's properties say of its bullet: "none", "bullet", (the numbers' kind, the first one); None where
        they say nothing."""
        for k in ppr if ppr is not None else ():
            if k.tag == A + "buNone":
                return "none"
            if k.tag == A + "buAutoNum":
                return k.get("type") or "arabicPeriod", dr._int(k.get("startAt"), 1)
            if k.tag in (A + "buChar", A + "buBlip"):
                return "bullet"
        return None

    def levels(self, el):
        """{level: bullet()} of a list of styles (a:lstStyle, p:bodyStyle)."""
        out = {}
        for n in range(9) if el is not None else ():
            look = self.bullet(el.find(A + "lvl%dpPr" % (n + 1)))
            if look:
                out[n] = look
        return out

    def look_of(self, sh):
        """The bullets a shape's paragraphs have by its own style, its place in the slide's layout, in the master."""
        out = [self.levels(sh.find(P + "txBody/" + A + "lstStyle"))]
        ph = next(sh.iter(P + "ph"), None)
        if ph is None:
            return out
        kind = _PLACE.get(ph.get("type") or "obj", ph.get("type"))
        layout = self.pkg.near(self.part, "slideLayout")
        by_idx, of_kind, _styles = self.look(layout)
        _by_idx, by_kind, styles = self.look(self.pkg.near(layout, "slideMaster") if layout else None)
        return out + [x for x in (by_idx.get(ph.get("idx")) if ph.get("idx") else of_kind.get(kind), by_kind.get(kind), styles.get(kind)) if x]

    def look(self, part):
        """A layout's or a master's bullets: {a placeholder's idx: levels}, {its kind: levels}, {kind: the text styles' levels}."""
        if part not in self.looks:
            root, by_idx, by_kind, styles = self.pkg.xml(part) if part else None, {}, {}, {}
            for sp in root.iter(P + "sp") if root is not None else ():
                ph = next(sp.iter(P + "ph"), None)
                if ph is not None:
                    own = self.levels(sp.find(P + "txBody/" + A + "lstStyle"))
                    by_idx.setdefault(ph.get("idx") or "0", own)
                    by_kind.setdefault(_PLACE.get(ph.get("type") or "obj", ph.get("type")), own)
            for kind, name in (("title", "titleStyle"), ("body", "bodyStyle")):
                styles[kind] = self.levels(root.find(P + "txStyles/" + P + name)) if root is not None else {}
            self.looks[part] = (by_idx, by_kind, styles)
        return self.looks[part]

    def picture(self, sh, out):
        about = next(sh.iter(P + "cNvPr"), None)
        blip = next(sh.iter(A + "blip"), None)
        _k, name, ext = self.pkg.rels(self.part).get(blip.get(R + "embed") if blip is not None else "", ("", "", True))
        if name and not ext:
            out.append(dr._link(dr._pic(alt_of(about) if about is not None else "", name), self.link(about)))

    def graphic(self, sh, out):
        table = next(sh.iter(A + "tbl"), None)
        if table is not None:
            trs, rows = table.findall(A + "tr"), []
            alone = max([len(tr.findall(A + "tc")) for tr in trs] or [0]) == 1
            try:
                for tr in trs:
                    cells = [[] if {tc.get("hMerge"), tc.get("vMerge")} & {"1", "true"} else self.marked(tc, ())
                             for tc in tr.findall(A + "tc")]
                    if alone:                              # a frame round a text keeps its lines
                        out.extend(x for c in cells for x in self.listed(c))
                        continue
                    cells = [dr.cell_line(cell_item(m, in_cell(t)) for m, t in c if t.strip()) for c in cells]
                    if any(cells):
                        rows.append(row_line(cells))
            finally:                                       # (the time may run out in it)
                if rows:
                    out.append("\n".join(rows))
            return
        for x in sh.iter():
            if x.tag == P + "oleObj":
                out.append(embedded(self.pkg, self.part, x.get(R + "id"), x.get("progId")))
            elif x.tag == P + "pic":
                self.picture(x, out)
            else:
                out.extend(drawn(self.pkg, self.part, x))


# ---------------------------------------------------------------- Excel

_LOCAL = {}                            # a tag's name -> without its prefix
_HEX = re.compile(r"_x([0-9A-Fa-f]{4})_")
_LINK_TAG = re.compile(rb"<(?:\w{1,32}:)?hyperlink\b[^<>]{0,%d}>" % dr.TAG_MAX)
_EMPTY_CELL = re.compile(rb'<c r="[A-Z]{1,3}[0-9]{1,7}"[^<>]{0,200}/>')
_EMPTY_ROW = re.compile(rb'<row r="[0-9]{1,7}"[^<>]{0,400}(?:/>|></row>)')
_ROWS_END = re.compile(rb"</(?:\w{1,32}:)?sheetData\s*>|<(?:\w{1,32}:)?sheetData\s*/>")
_FORMULA_LINK = re.compile(r'(?i)^\s*HYPERLINK\(\s*"([^"]+)"\s*[,)]')


def local(name):
    n = _LOCAL.get(name)
    if n is None:
        n = name.rpartition(":")[2]
        if len(_LOCAL) < 10000:
            _LOCAL[name] = n
    return n


def unhex(s):
    """Excel writes a character XML does not hold as _x000D_."""
    return _HEX.sub(lambda m: _signed(int(m.group(1), 16)), s) if "_x" in s else s


def _signed(n):
    return chr(n) if n in (9, 10, 13) or 32 <= n < 0xD800 or 0xDFFF < n < 0xFFFE else ""


def column_of(ref, known={}):                                   # noqa: B006  (a cache on purpose)
    """The column of a cell's address, 1 for A; 0 for none."""
    letters = ref.rstrip("0123456789")
    n = known.get(letters)
    if n is None:
        n = 0
        for ch in letters.replace("$", "").upper()[:4]:
            n = n * 26 + ord(ch) - 64 if "A" <= ch <= "Z" else 0
        if len(known) < 20000:
            known[letters] = n
    return n


def place_of(ref):
    """(row, column) of the first cell of "B7" or "B7:C9"; None for what is no address."""
    m = re.match(r"\$?([A-Za-z]{1,3})\$?(\d{1,7})", ref or "")
    return (int(m.group(2)), column_of(m.group(1))) if m else None


class Stream(object):
    """A part read by expat as it unpacks, never held whole: `start`, `end` and, while `keep` is on, its text in `buf`.
    `said`: what the note calls it."""

    def __init__(self, pkg, name, cap, said=""):
        self.pkg, self.name, self.cap, self.buf, self.rest, self.said = pkg, name, cap, [], b"", said or name
        p = self.p = expat.ParserCreate()
        p.buffer_text = True
        p.StartElementHandler, p.EndElementHandler = self.start, self.end
        p.StartDoctypeDeclHandler = self.doctype

    def doctype(self, *_a):
        raise dr._Stop()

    def keep(self):
        self.buf = []
        self.p.CharacterDataHandler = self.buf.append

    def kept(self):
        self.p.CharacterDataHandler = None
        return "".join(self.buf)

    def lighter(self, chunk):
        """A piece of the part without what need not be parsed (what is kept back for the next piece is in `rest`)."""
        return chunk

    def run(self):
        """Why it stopped before the part's end, "" when it did not. The clock's Late goes through."""
        got, why, any_data = 0, "", False
        pieces = self.pkg.zf.chunks(self.name, 1 << 18)
        try:
            for chunk in pieces:
                any_data = True
                got += len(chunk)
                if got > self.cap:
                    why = "it is over the size limit, %d MB" % (self.cap >> 20)
                    break
                self.p.Parse(self.lighter(chunk), False)
                if self.pkg.clock.late():
                    raise dr.Late()
            if any_data and not why:
                self.p.Parse(self.rest, self.pkg.zf.name(self.name) not in self.pkg.zf.bad)
        except dr._Stop:
            why = "it declares a DOCTYPE"
        except expat.ExpatError as e:
            why = "its XML breaks (%s): what comes after that point is missing" % str(e)[:60]
        finally:
            pieces.close()
        if why:
            self.pkg.why.append("%s: %s" % (self.said, why))
        return why or ("it does not unpack" if self.pkg.zf.name(self.name) in self.pkg.zf.bad else "")


class Strings(Stream):
    """A workbook's shared strings, each its runs joined; the reading aid over East Asian words (rPh) left out."""

    def __init__(self, pkg, name):
        Stream.__init__(self, pkg, name, SHARED_BYTES)
        self.out, self.one, self.aside, self.high = [], None, 0, False

    def start(self, tag, attrs):
        n = local(tag)
        if n == "t":
            if not self.aside and self.one is not None:
                self.keep()
        elif n == "si":
            self.one, self.high = [], False
        elif n == "r":
            self.high = False
        elif n == "vertAlign":
            self.high = attrs.get("val") == "superscript"
        elif n == "rPh":
            self.aside += 1

    def end(self, tag):
        n = local(tag)
        if n == "t":
            if not self.aside and self.one is not None:
                self.one.append(dr.up(self.kept()) if self.high else self.kept())
        elif n == "si":
            self.out.append(unhex("".join(self.one or ())))
            self.one = None
        elif n == "rPh":
            self.aside -= 1


class Rows(Stream):
    """One sheet's rows as lines, given to `line` as each row ends: its cells as the sheet shows them, joined by " | ", the
    empty ones at its end left out, a row with no text passed over. A cell past WIDTH columns joins the row's last."""

    def __init__(self, book, part, line, marks, links, said):
        Stream.__init__(self, book.pkg, part, SHEET_XML, said)
        self.book, self.line, self.marks, self.links = book, line, marks, links
        self.at, self.col, self.hidden, self.wide, self.unkept = 0, 0, False, 0, 0
        self.cells, self.attrs, self.value, self.inline, self.formula, self.aside = None, None, None, None, "", 0
        self.hid_columns, self.filled, self.whole, self.high = [], set(), False, False      # `whole`: its last row was read

    def lighter(self, chunk):
        """Without the empty cells and rows, at C's speed: a sheet of 31 000 cells had 85 MB of them, 45 s of parsing."""
        chunk = self.rest + chunk
        at = chunk.rfind(b"<row ", max(0, len(chunk) - 2 * dr.TAG_MAX))
        at = at if at > 0 else chunk.rfind(b"<", max(0, len(chunk) - dr.TAG_MAX))
        chunk, self.rest = (chunk[:at], chunk[at:]) if at > 0 else (chunk, b"")
        return chunk if b"<!" in chunk else _EMPTY_ROW.sub(b"", _EMPTY_CELL.sub(b"", chunk))

    def start(self, tag, attrs):
        n = local(tag)
        if n == "c":
            self.attrs, self.value, self.inline, self.formula = attrs, None, None, ""
        elif n == "v":
            self.keep()
        elif n == "f":
            self.formula = "="
            self.keep()
        elif n == "row":
            r = attrs.get("r", "")
            self.at = int(r) if r.isdigit() and len(r) < 8 else self.at + 1
            self.hidden = attrs.get("hidden") in ("1", "true")
            self.cells, self.col = {}, 0
        elif n == "is":
            self.inline, self.high = [], False
        elif n == "r":
            self.high = False
        elif n == "vertAlign":
            self.high = attrs.get("val") == "superscript"
        elif n == "t":
            if self.inline is not None and not self.aside:
                self.keep()
        elif n == "rPh":
            self.aside += 1
        elif n == "col" and attrs.get("hidden") in ("1", "true"):
            a = dr._int(attrs.get("min"), 0)
            dr.add_run(self.hid_columns, a, max(a, min(dr._int(attrs.get("max"), a), 16384)))

    def end(self, tag):
        n = local(tag)
        if n == "v":
            self.value = self.kept()
        elif n == "c":
            if self.cells is not None and self.attrs is not None:
                self.cell()
            self.attrs = None
        elif n == "f":
            self.formula = self.kept() or "="
        elif n == "row":
            if self.cells is not None:
                self.row()
            self.cells = None
        elif n == "sheetData":
            self.whole = True
        elif n == "t":
            if self.inline is not None and not self.aside:
                self.inline.append(dr.up(self.kept()) if self.high else self.kept())
        elif n == "rPh":
            self.aside -= 1

    def cell(self):
        """The open cell's text into the open row."""
        ref = self.attrs.get("r")
        self.col = col = (column_of(ref) if ref else 0) or self.col + 1
        kind, v = self.attrs.get("t", "n"), self.value
        if kind == "s":
            text = self.book.string(v)
        elif kind == "inlineStr" or self.inline is not None:
            text = unhex("".join(self.inline or ()))
        elif v is None:
            if self.formula and kind != "str":
                self.unkept += 1                       # a formula whose result the file does not hold
            text = ""
        elif kind == "n":
            text = self.book.number(v, self.attrs.get("s"))
        elif kind == "b":
            text = {"1": "TRUE", "0": "FALSE"}.get(v.strip(), v)
        else:                                          # "str", "e", "d": as they stand
            text = unhex(v)
        if text and not text.isprintable():
            lines = text.splitlines()
            text = text if lines == [text] else " ".join(x.strip() for x in lines if x.strip())
        if "|" in text:
            text = text.replace("|", "\\|")
        if text and self.links:
            href = self.links.get((self.at, col))
            if href:
                text = linked(text, href)
        if text and self.formula[:1] in "Hh \t" and self.formula != "=":
            m = _FORMULA_LINK.match(self.formula)
            if m:
                text = linked(text, m.group(1))
        if self.marks:
            mark = self.marks.pop((self.at, col), None)
            if mark:
                text = (text + " " + mark).strip()
        if text:
            self.cells[col] = text

    def row(self):
        clock = self.pkg.clock
        clock.tick()
        cells = self.cells
        if not cells:
            return
        last = max(cells)
        if last > dr.WIDTH:
            far = " ".join(cells.pop(c) for c in sorted(c for c in cells if c > dr.WIDTH))
            cells[dr.WIDTH] = (cells.get(dr.WIDTH, "") + " " + far).strip()
            last = dr.WIDTH
            self.wide += 1
        if self.hid_columns and len(self.filled) < dr.WIDTH:
            self.filled.update(cells)
        text = " | ".join([cells.get(c, "") for c in range(1, last + 1)])
        self.line(self.at, self.hidden, no_heading(text))


def linked(text, href):
    """A cell's text with the address it links to."""
    return text if says(text, href) else dr._link(re.sub(r"[\[\]]", r"\\\g<0>", text), href)


class Book(object):
    """A workbook: each sheet its name as a heading, then its rows as lines, then its cells' comments as notes. A sheet, rows
    and columns that its author hid are read, and said to be hidden."""

    def __init__(self, pkg, lost):
        self.pkg, self.lost = pkg, lost
        self.out, self.said, self.labels, self.chars, self.late = [], [], 0, 0, False
        self.strings, self.formats, self.late_days = [], [], False
        self.no_string, self.no_format = 0, 0          # cells whose string, whose format the file does not hold
        self.unread = 0                                # sheets of which nothing, or not all, was read

    def string(self, v):
        try:
            return self.strings[int(v)]
        except (TypeError, ValueError, IndexError):
            self.no_string += v is not None
            return ""

    def number(self, v, style):
        """A stored number as its cell's format shows it."""
        show = None
        if style and style.isdigit():
            if int(style) < len(self.formats):
                show = self.formats[int(style)]
            else:
                self.no_format += style != "0"
        if show is None and v.isdigit():
            return v
        try:
            x = float(v)
            return show(x) if show else unformatted(x)
        except (ValueError, OverflowError):
            return v

    def styles(self, part):
        root = self.pkg.xml(part) if part else None
        own, out = {}, []
        for el in root if root is not None else ():
            if el.tag.endswith("}numFmts"):
                for f in el:
                    own[dr._int(f.get("numFmtId"), -1)] = f.get("formatCode") or ""
        made = {}
        for el in root if root is not None else ():
            if el.tag.endswith("}cellXfs"):
                for x in el:
                    n = dr._int(x.get("numFmtId"), 0)
                    if n not in made:
                        made[n] = number_format(own.get(n) or BUILTIN.get(n), self.late_days)
                    out.append(made[n])
        self.formats = out

    def text(self):
        pkg = self.pkg
        root = pkg.xml(pkg.main)
        if root is None:
            return "", "the workbook's list of sheets could not be read"
        rels, sheets = pkg.rels(pkg.main), []
        for el in root.iter():
            n = el.tag.rpartition("}")[2]
            if n == "workbookPr":
                self.late_days = (el.get("date1904") or "").lower() in ("1", "true")
            elif n == "sheet":
                kind, part, _ext = rels.get(el.get(R + "id"), ("", "", False))
                if kind == "worksheet" or not kind:
                    sheets.append((el.get("name") or "", part, el.get("state") or "visible"))
        self.styles(pkg.near(pkg.main, "styles", "xl/styles.xml"))
        part = pkg.near(pkg.main, "sharedStrings", "xl/sharedStrings.xml")
        if part:
            strings = Strings(pkg, part)
            strings.run()
            self.strings = strings.out
        for sheet in self.in_order(sheets):
            if self.late:
                self.late.append(sheet[0])
            else:
                self.sheet(*sheet)
        if self.late and len(self.late) > 1:
            self.said.append("%d sheet(s) after it not read" % (len(self.late) - 1))
        for n, words in ((self.no_string, "%d cell(s) whose text the file does not hold, empty here"),
                         (self.no_format, "the format of %d number(s) is not in the file: they stand as stored, a date as a "
                                          "count of days")):
            if n:
                self.said.append(words % n)
        if self.unread and not self.chars and not self.labels:     # (its sheets' names alone are no text of it)
            return "", dr._join("none of its sheets could be read", *self.said)
        return "\n".join(x for x in self.out if x is not None), "; ".join(self.said)

    def in_order(self, sheets):
        """The sheets in the workbook's order. One the archive was cut in says after its last row which rows it lost,
        `[rows · lost in the cut · 54-78954 · Third]` (`54-?` with no extent), and one the cut took whole stands where it
        would, `[sheet · lost in the cut · Fourth]`: its name is in workbook.xml, which Excel writes at the top."""
        plan, rows = self.lost.get("sheets") or [], self.lost.get("cut_rows") or {}
        by_part, by_name, done = dict((x[1], x) for x in sheets if x[1]), dict((x[0], x) for x in sheets), set()

        def cut(sheet):
            done.add(sheet)
            yield sheet
            if rows and sheet[1] == (rows.get("part") or "").lstrip("/"):
                self.out.append(dr.lost_marker("rows", sheet[0], "%d-%s" % (rows["after"] + 1, rows["to"] or "?")))
        for entry in plan:
            part = (entry.get("part") or "").lstrip("/")
            sheet = by_part.get(part) or (by_name.get(entry["name"]) if entry["here"] else None)
            if sheet is not None and sheet not in done:
                for x in cut(sheet):
                    yield x
            elif part and not entry["here"]:
                self.out.append(dr.lost_marker("sheet", entry["name"]))
        for sheet in sheets:
            if sheet not in done:
                for x in cut(sheet):                   # a sheet the list does not name (it was lost, and made here)
                    yield x

    def sheet(self, name, part, state):
        out = self.out
        out.append("## " + (dr._one_line(name) or "Sheet"))
        unseen = state != "visible"
        if unseen:
            out.append(dr.state_marker("sheet", dr.UNSEEN, name))
        at_top, runs, run = len(out), [], [None]

        def line(row, hidden, text):
            if hidden and not unseen:
                if run[0] is None:
                    run[0] = [len(out), 0]
                    runs.append(run[0])
                    out.append(None)
                run[0][1] += 1
            else:
                run[0] = None
            self.chars += len(text) + 1
            if self.chars > TEXT_CHARS:
                raise dr._Full()
            out.append(text)
        rows, comments, why = None, [], ""
        if not self.pkg.zf.name(part):
            self.unread += 1
            out.append(dr.state_marker("sheet", dr.UNREAD, name))
            return
        try:
            out.extend(self.boxes(part))
            marks, comments = self.comments(part)
            rows = Rows(self, part, line, marks, self.links(part), "sheet " + dr._named([name]))
            why = rows.run()
        except dr.Late:
            self.late = [name]
            self.said.append("the time ran out in sheet %s at its row %d: what comes after it is not read; --download has "
                             "no time limit" % (dr._named([name]), rows.at if rows else 0))
        except dr._Full:
            self.late = [name]
            self.said.append("the text is cut at %d MB, in sheet %s at its row %d" % (
                TEXT_CHARS >> 20, dr._named([name]), rows.at))
        if rows is None:
            return
        if why and not rows.whole:
            self.unread += 1
        if why and not rows.whole and not self.lost:       # (a cut workbook's sheet says what the cut took)
            out.append(dr.state_marker("rows", dr.UNREAD, name, "%d-?" % (rows.at + (rows.cells is None))))
        for label, where, text in comments:
            place = "" if where not in rows.marks else "(%s%d) " % (dr.column_name(where[1]), where[0])
            out.append("[^%s]: %s%s" % (label, place, text))   # (a comment on an empty cell has no row to stand in)
        top = []
        if len(runs) > HIDDEN_RUNS:
            top.append(dr.state_marker("rows", dr.UNSEEN, name, "%d of the rows below" % sum(n for _i, n in runs)))
        else:
            for i, n in runs:
                out[i] = dr.state_marker("rows", dr.UNSEEN, name, "the next %d" % n if n > 1 else "the next one")
        if not unseen:
            cols = []
            for c in sorted(rows.filled):
                if any(a <= c <= b for a, b in rows.hid_columns):
                    dr.add_run(cols, c, c)
            if cols:
                top.append(dr.state_marker("columns", dr.UNSEEN, name, dr.ranges_said(cols, dr.column_name)))
        out[at_top:at_top] = top
        for n, words in ((rows.wide, "the cells past column %d of %%d row(s) joined to the row's last" % dr.WIDTH),
                         (rows.unkept, "%d formula cell(s) with no stored result, empty here")):
            if n:
                self.said.append("sheet %s: %s" % (dr._named([name]), words % n))

    def boxes(self, part):
        """The text of the shapes that lie on the sheet."""
        root = self.pkg.xml(self.pkg.near(part, "drawing")) if self.pkg.near(part, "drawing") else None
        for el in root.iter() if root is not None else ():
            if el.tag.endswith("}txBody"):
                text = "\n".join("".join(t.text or "" for t in p.iter(A + "t")) for p in el.iter(A + "p"))
                if text.strip():
                    self.chars += len(text)
                    yield "\n".join(no_heading(x) for x in dr._lines(text).replace("|", "\\|").split("\n"))

    def comments(self, part):
        """A sheet's comments: ({(row, column): "[^n]"}, [(n, (row, column), text)]). A thread of comments is a part of its
        own, and what the old part has in its place is a word on the program's version."""
        texts = {}
        for kind, tag in (("comments", "}comment"), ("threadedComment", "}threadedComment")):
            for k, t, ext in self.pkg.rels(part).values():
                root = self.pkg.xml(t) if k == kind and not ext else None
                new = {}
                for el in root.iter() if root is not None else ():
                    where = place_of(el.get("ref")) if el.tag.endswith(tag) else None
                    if where and len(texts) + len(new) < HANGS:
                        # (a thread's "text", a comment's runs without the reading aid over its words)
                        said = "".join(x.text or "" for x in el.iter() if x.tag.endswith(("}t", "}text")))
                        new.setdefault(where, []).append(dr._one_line(unhex(said)))
                texts.update(new)
        marks, out = {}, []
        for where in sorted(texts):
            said = " / ".join(x for x in texts[where] if x)
            if said:
                self.labels += 1
                marks[where] = "[^%d]" % self.labels
                out.append((self.labels, where, said))
        return marks, out

    def links(self, part):
        """{(row, column): address} of the cells that link out of the workbook. The list stands after the sheet's rows, so
        its XML is passed over once for it, when the sheet has a link at all."""
        rels = self.pkg.rels(part)
        if not any(k == "hyperlink" and ext for k, _t, ext in rels.values()):
            return {}
        tail, last, out = None, b"", {}
        pieces = self.pkg.zf.chunks(part)
        for chunk in pieces:
            if self.pkg.clock.late():
                raise dr.Late()
            if tail is None:
                last = last[-64:] + chunk
                m = _ROWS_END.search(last)
                if m:
                    tail = last[m.end():]
            else:
                tail += chunk
            if tail is not None and len(tail) > TAIL_BYTES:
                break
        pieces.close()
        for m in _LINK_TAG.finditer(tail or b""):
            attrs = dr._attrs(m.group(0).decode("utf-8", "replace"))
            where = place_of(attrs.get("ref"))
            rid = next((v for k, v in attrs.items() if k.endswith(":id")), "")
            _kind, href, ext = rels.get(rid, ("", "", False))
            if where and ext and href and len(out) < HANGS:
                out.setdefault(where, href + ("#" + attrs["location"] if attrs.get("location") else ""))
        return out
