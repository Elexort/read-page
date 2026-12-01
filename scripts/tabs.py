"""Tabs, collapsed sections and selects, shown honestly: a marker where the page has each one, with its state.

    import tabs; html, info = tabs.mark(html)            # before the extractors; page=True for page.md

A page shows one tab of a set and folds its other panels or sections away; the extractors read the HTML,
so a hidden panel came into the text with no word of it, or not at all, and the labels went with the
buttons and lists they stand in (defuddle drops every button, label and select, and whatever is marked
hidden). On 34 public pages with tabs, accordions or <details> in their main content (2026-11-26), the
hidden panels the HTML holds were 79-99 % in content.md already on most of them - unlabelled - and some
not at all (Go's examples, Node's history tables); four people's biographies on the ARIA example came with
no name above any; and Groq's rate limits showed the default tab's table under the site's own note that
the limits below are the Developer plan's, with no word of which tab it was.

Every marker has one grammar - its type, its state, what more there is to say, its name last (a picture's
too, pictures.marker: `[img #3 · not downloaded: 404 · alt] https://...`):

    [tab · shown · Free Plan Limits]
    [tab · hidden, but extracted · Developer Plan Limits]       its text follows
    [tab · loads on click, not extracted · Batch Limits]        not in the page
    [tab · hidden, but extracted · 14 KB, too long for here: page.md from line 410 · Go]
    [section · hidden, but extracted · Specifications]          a closed <details>, a collapsed accordion
    [select · chosen: EU · also US, APAC · Region]

The words of the states live here alone (STATE), so they change in one edit. Only the main content is
marked: nothing inside a nav, header, footer, aside, form, dialog or template, or the like by its role. A
tab set is role=tablist with its role=tab and their panels (aria-controls, aria-labelledby, or the
tabpanels in order); a set of links is navigation and stays as it is. A section is a closed <details>, or
a button with aria-expanded and aria-controls whose region the HTML holds as text, not as a list of links
(a responsive menu) - unless the button is a heading's, an accordion's: a list of files there is the page's, and
its text goes to the block rule (`links`). A table whose header cell holds two buttons or more and nothing else has tabs of its
own (Groq's plans). A hidden panel longer than PANEL_LIMIT stays in page.md: the text's marker says where.
Standard library only; a page over MAX_HTML is left as it is.
"""
import bisect
import hashlib
import re
from html import unescape
from html.parser import HTMLParser

STATE = {"shown": "shown", "hidden": "hidden, but extracted", "missing": "loads on click, not extracted",
         "cut": "lost in the cut"}         # the last: a cut workbook's rows and sheets (readpage._xlsx_cut, docreaders)
TOO_LONG = "%s, too long for here: page.md from line %s"
PANEL_LIMIT = 4096          # bytes of a hidden panel's text; the largest of the 34 pages measured was 3.4 KB
MAX_HTML = 3 * 1024 * 1024  # as readpage.HUGE_HTML: above it no extractor runs
NAME_CHARS = 200           # a tab's label, a summary that is a whole sentence
SELECT_ALSO = 5             # a select's other options named, then how many more

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
# an open element of these ends where the next one of its kind starts (an <li> before an <li>)
SELF_ENDING = {"li": {"li"}, "option": {"option", "optgroup"}, "dt": {"dt", "dd"}, "dd": {"dt", "dd"},
               "tr": {"tr"}, "td": {"td", "th", "tr"}, "th": {"td", "th", "tr"}, "p": {"p", "div", "ul", "ol", "table",
                                                                                         "section", "h1", "h2", "h3",
                                                                                         "h4", "h5", "h6", "pre",
                                                                                         "blockquote", "details"}}
OUT_TAGS = {"nav", "header", "footer", "aside", "form", "dialog", "template", "noscript", "select", "button", "svg"}
OUT_ROLES = {"navigation", "banner", "contentinfo", "complementary", "dialog", "alertdialog", "menu", "menubar",
             "search", "toolbar", "listbox", "tree"}
MEDIA = {"img", "picture", "video", "audio", "iframe", "table", "pre", "svg", "canvas"}
ACTIVE = re.compile(r"(?i)^(active|is-active|selected|is-selected|current|checked|on)$")
MARKER = re.compile(r"\\?\[(tab|section|select) · ((?:[^\]\n\\]|\\.)*?)\\?\]")
LINE_TOKEN = re.compile(r"RPTABLINE([0-9a-f]{10})")


class _El(object):
    __slots__ = ("tag", "attrs", "start", "open_end", "end", "parent", "kids")

    def __init__(self, tag, attrs, start, open_end, parent):
        self.tag, self.attrs, self.start, self.open_end, self.end = tag, attrs, start, open_end, None
        self.parent, self.kids = parent, []

    def get(self, name, default=""):
        v = self.attrs.get(name)
        return default if v is None else v


class _Tree(HTMLParser):
    """Every element of the page with its place in the source: start, end of its start tag, end."""

    def __init__(self, html):
        HTMLParser.__init__(self, convert_charrefs=False)
        self.src = html
        self.lines = [0] + [m.end() for m in re.finditer("\n", html)]
        self.els, self.stack, self.ids = [], [], {}
        self.root = _El("#root", {}, 0, 0, None)

    def _at(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def _close(self, el, at):
        el.end = at

    def handle_starttag(self, tag, attrs):
        at = self._at()
        raw = self.get_starttag_text() or ""
        while self.stack and tag in SELF_ENDING.get(self.stack[-1].tag, ()):
            self._close(self.stack.pop(), at)
        parent = self.stack[-1] if self.stack else self.root
        el = _El(tag, dict((k.lower(), v if v is not None else "") for k, v in attrs), at, at + len(raw), parent)
        parent.kids.append(el)
        self.els.append(el)
        if el.attrs.get("id"):
            self.ids.setdefault(el.attrs["id"], el)
        if tag in VOID or raw.endswith("/>"):
            el.end = el.open_end
        else:
            self.stack.append(el)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1].tag == tag and self.stack[-1].end is None and tag not in VOID:
            el = self.stack.pop()
            el.end = el.open_end

    def handle_endtag(self, tag):
        at = self._at()
        gt = self.src.find(">", at)
        end = gt + 1 if gt >= 0 else len(self.src)
        if not any(e.tag == tag for e in self.stack):
            return                                  # a stray end tag
        while self.stack:
            el = self.stack.pop()
            self._close(el, at if el.tag != tag else end)
            if el.tag == tag:
                break

    def finish(self):
        self.close()
        for el in self.stack:
            el.end = len(self.src)
        self.stack = []


def _tree(html):
    t = _Tree(html)
    try:
        t.feed(html)
        t.finish()
    except Exception:                                  # noqa: BLE001 - a page the parser cannot take is left as it is
        return None
    return t


_RAW_OPEN = re.compile(r"<(script|style|template)\b")
_RAW_CLOSE = re.compile(r"</(script|style|template)\s*>")


def strip_tags(h, raw=("script", "style", "template")):
    """`h` with each comment, each `raw` element (a <script>, <style> or <template> with what it holds) and each other
    tag a space - what `(?s)<!--.*?-->|<(script|style|template)\\b.*?</\\1\\s*>|<[^>]+>` left, in one scan: its lazy
    groups went to the end for every comment or raw element never closed, and a <title> of 32 000 unclosed <template>s
    took 56 s twice a page (the merge review 3 of 0.5.3, M3). An opening goes to the first closing of its name after it,
    a comment to the first `-->`; one never closed is a tag alone, to its first `>`, as the pattern had it. The closings,
    the `-->`s and the `>`s are listed once, and a pointer into each only moves on."""
    if "<" not in h:
        return h
    gts = [m.start() for m in re.finditer(">", h)]
    ends = [m.start() for m in re.finditer("-->", h)]
    closes = {name: [] for name in raw}
    for m in _RAW_CLOSE.finditer(h):
        if m.group(1) in closes:
            closes[m.group(1)].append((m.start(), m.end()))
    at = {"gt": 0, "end": 0}
    at.update((name, 0) for name in raw)

    def first(key, lst, least, start=lambda x: x):
        i = at[key]
        while i < len(lst) and start(lst[i]) < least:
            i += 1
        at[key] = i
        return lst[i] if i < len(lst) else None

    out, pos = [], 0
    for m in re.finditer("<", h):
        p = m.start()
        if p < pos:
            continue                                    # inside what was just taken out
        to = None
        if h.startswith("<!--", p):
            e = first("end", ends, p + 4)
            to = e + 3 if e is not None else None
        if to is None:
            r = _RAW_OPEN.match(h, p)
            if r and r.group(1) in closes:
                c = first(r.group(1), closes[r.group(1)], r.end(), lambda x: x[0])
                to = c[1] if c is not None else None
        if to is None:
            g = first("gt", gts, p + 1)
            to = g + 1 if g is not None and g > p + 1 else None
        if to is None:
            continue
        out += [h[pos:p], " "]
        pos = to
    return "".join(out) + h[pos:]


class NextAt(object):
    """Where `what` (a string or a pattern) first stands at or after a point, for points that only grow: a look starts
    where the last one stopped, so each place of a page is looked at once in all. The lazy groups of the patterns this
    stands in for looked to the page's end from every opening never closed - 16 000 unclosed `<noscript>` held a read
    8 s before defuddle (KNOWN-ISSUES 450, the fourth time after merge 1's M4, merge 3's M3 and row 356).
    Returns (start, end), or None when there is none."""

    def __init__(self, h, what):
        self.h, self.what, self.at, self.got = h, what, None, None

    def __call__(self, start):
        if self.at is not None and start >= self.at and (self.got is None or self.got[0] >= start):
            return self.got
        if isinstance(self.what, str):
            i = self.h.find(self.what, start)
            got = (i, i + len(self.what)) if i >= 0 else None
        else:
            m = self.what.search(self.h, start)
            got = m.span() if m else None
        self.at, self.got = start, got
        return got


_RAW_HEADS, _RAW_CLOSINGS = {}, {}


def tag_scan(h, raw=(), names=None, generic=True):
    """Each comment, raw element and tag of `h`, in order, as (start, end, name, closing): what the pattern
    `<!--.*?-->|<(RAW)\\b[^>]*>.*?</\\1\\s*>|<(/?)(NAMES)\\b[^>]*>|<[^>]*>` finds, in one pass (NextAt). `name` is "!" for
    a comment, the element's name for a raw one taken whole, a tag's for one `names` (a pattern of `<(/?)(...)\\b`)
    knows, "" for any other; `closing` says it is a `</`. A comment goes to the first `-->` after it, a raw element to
    the first closing of its name; one never closed is a tag alone, to its first `>`, as the pattern had it. With
    `generic` False another tag is no match: the scan goes on inside it, as `<!--.*?-->|<(/?)(NAMES)\\b[^>]*>` did."""
    key = tuple(raw)
    if raw and key not in _RAW_HEADS:
        _RAW_HEADS[key] = re.compile(r"(?i)<(%s)\b" % "|".join(raw))
    raw_head = _RAW_HEADS.get(key) if raw else None
    ends, gts, closings = NextAt(h, "-->"), NextAt(h, ">"), {}
    p = h.find("<")
    while p >= 0:
        got = None
        if h.startswith("<!--", p):
            e = ends(p + 4)
            if e:
                got = (p, e[1], "!", False)
        if got is None and raw_head is not None:
            r = raw_head.match(h, p)
            g = gts(p + 1) if r else None
            if g:
                name = r.group(1).lower()
                if name not in _RAW_CLOSINGS:
                    _RAW_CLOSINGS[name] = re.compile(r"(?i)</%s\s*>" % re.escape(name))
                if name not in closings:
                    closings[name] = NextAt(h, _RAW_CLOSINGS[name])
                c = closings[name](g[1])
                if c:
                    got = (p, c[1], name, False)
        if got is None and names is not None:
            n = names.match(h, p)
            g = gts(p + 1) if n else None
            if g:
                got = (p, g[1], n.group(2).lower(), bool(n.group(1)))
        if got is None and generic:
            g = gts(p + 1)
            if g:
                got = (p, g[1], "", h.startswith("</", p))
        if got is None:
            p = h.find("<", p + 1)
            continue
        yield got
        p = h.find("<", got[1])


_LT = re.compile("<")
_FIRSTS = {}


def first_element(h, name):
    """(start, inner start, inner end) of the first `<name[^>]*>(.*?)</name>` of `h`, as re.search found it, or None -
    in one look. The search tried every `<name` to the page's end when no closing followed: a page of 16 000 unclosed
    <h1> or <title> cost every wall check its square (KNOWN-ISSUES 450). The first opening decides: one with no `>`
    after it, or no closing after that, leaves none to a later one."""
    if name not in _FIRSTS:
        _FIRSTS[name] = (re.compile(r"(?i)<" + re.escape(name)), re.compile(r"(?i)</%s>" % re.escape(name)))
    head, end = _FIRSTS[name]
    m = head.search(h or "")
    g = h.find(">", m.end()) if m else -1
    e = end.search(h, g + 1) if g >= 0 else None
    return (m.start(), g + 1, e.start()) if e else None


def tags_out(h, by=" ", head=_LT, least=1):
    """`h` with each tag `by`, as `re.sub(head + "[^>]{least,}>", by, h)` did (`<[^>]+>` by default) - in one pass:
    from every `<` with no `>` after it the pattern's engine went to the end of the page and back, the square of such
    openings (KNOWN-ISSUES 450). A tag runs from its head to the first `>` after it; after a head with no `>` after it
    no other has one."""
    if not h or ">" not in h:
        return h
    out, pos = [], 0
    for m in head.finditer(h):
        if m.start() < pos:
            continue                                    # inside the tag just taken out
        g = h.find(">", m.end())
        if g < 0:
            break
        if g - m.end() < least:
            continue                                    # `<>`: no tag, the scan goes on
        out += [h[pos:m.start()], by]
        pos = g + 1
    out.append(h[pos:])
    return "".join(out)


def comments_out(h, by=" "):
    """`h` with each comment `by`, as `re.sub(r"(?s)<!--.*?-->", by, h)` - in one pass: the pattern looked to the end
    for every `<!--` never closed (the visible text's and the crude text's, KNOWN-ISSUES 450). After one never closed
    no other is: none has a `-->` after it."""
    if "<!--" not in h:
        return h
    out, pos = [], 0
    while True:
        p = h.find("<!--", pos)
        e = h.find("-->", p + 4) if p >= 0 else -1
        if e < 0:
            break
        out += [h[pos:p], by]
        pos = e + 3
    out.append(h[pos:])
    return "".join(out)


def _text(src, el, outer=False):
    """The element's text, tags gone, whitespace folded: what a reader sees in it."""
    if el.end is None:
        return ""
    h = src[el.start:el.end] if outer else src[el.open_end:el.end]
    return re.sub(r"\s+", " ", unescape(strip_tags(h))).strip()


def _inner(src, el):
    """The source between the start tag and the end tag."""
    if el.end is None or el.end <= el.open_end:
        return ""
    inner = src[el.open_end:el.end]
    m = re.search(r"(?is)</%s\s*>\s*$" % re.escape(el.tag), inner)
    return inner[:m.start()] if m else inner


def _name(s):
    s = re.sub(r"\s+", " ", (s or "").replace("[", "(").replace("]", ")").replace("·", "-")).strip()
    return s if len(s) <= NAME_CHARS else s[:NAME_CHARS - 1].rstrip() + "…"


def marker(kind, state, name, *props):
    """`[tab · shown · Free Plan Limits]`: the type, the state, what more there is to say, the name last."""
    parts = [kind, STATE.get(state, state)] + [p for p in props if p] + ([_name(name)] if name else [])
    return "[%s]" % " · ".join(parts)


def _escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _human(n):
    return "%d B" % n if n < 1024 else "%.1f KB" % (n / 1024.0) if n < 1024 * 1024 else "%.1f MB" % (n / 1048576.0)


def _out_of_main(el, stop=None):
    """Inside a menu, a header or footer, a form, a dialog: not the main content."""
    p = el.parent
    while p is not None and p is not stop and p.tag != "#root":
        if p.tag in OUT_TAGS or p.get("role").lower() in OUT_ROLES or p.get("aria-modal").lower() == "true":
            return True
        p = p.parent
    return False


def _inside(el, anc):
    p = el.parent
    while p is not None:
        if p is anc:
            return True
        p = p.parent
    return False


def _descendants(el):
    """Every element under el, in the page's order. A stack: taken from a list's head, a section of 80 000 items
    took 11.5 s on a fast machine."""
    out, todo = [], el.kids[::-1]
    while todo:
        k = todo.pop()
        out.append(k)
        todo.extend(k.kids[::-1])
    return out


def _is_link(el):
    p = el
    while p is not None and p.tag != "#root":
        if p.tag == "a" and p.get("href") and not p.get("href").startswith("#") \
                and not p.get("href").lower().startswith("javascript:"):
            return True
        p = p.parent
    return False


def _has_content(src, el):
    if el is None or el.end is None:
        return False
    if _text(src, el):
        return True
    return any(k.tag in MEDIA for k in _descendants(el))


def _link_share(src, el):
    """How much of an element's text is the text of links: a list of links is a menu."""
    words = len(_text(src, el).split())
    if not words:
        return 0.0
    linked = sum(len(_text(src, a).split()) for a in _descendants(el) if a.tag == "a" and a.get("href"))
    return linked / float(words)


def _token(text):
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:10]


class _Edits(object):
    """The page's edits: (start, end, what stands there instead). `taken` says whether a stretch meets one already,
    and looks at the edits near it alone - each is kept by the 4 KB stretches it touches. It looked at every edit:
    a page of 3 200 tab lists asked 30 million times, 5 s of a read (the review of 0.5.4's tenth part)."""
    STRETCH = 4096

    def __init__(self):
        self.rows = []
        self.near = {}

    def add(self, start, end, new):
        self.rows.append((start, end, new))
        for k in range(start // self.STRETCH, end // self.STRETCH + 1):
            self.near.setdefault(k, []).append((start, end))

    def taken(self, start, end):
        for k in range(start // self.STRETCH, end // self.STRETCH + 1):
            for a, b in self.near.get(k, ()):
                if not (end <= a or start >= b):
                    return True
        return False

    def apply(self, src):
        out, pos = [], 0
        for a, b, new in sorted(self.rows, key=lambda r: (r[0], r[1])):
            if a < pos:
                continue                                 # overlaps an edit before it: left out
            out += [src[pos:a], new]
            pos = b
        out.append(src[pos:])
        return "".join(out)


def _p(text):
    return "<p>%s</p>" % _escape(text)


def _tab_sets(tree, src, page, edits, info):
    ids = tree.ids
    named = None                                         # id -> the tabs that name it, gathered once when asked
    for tl in [e for e in tree.els if e.get("role").lower() == "tablist"]:
        if tl.end is None or _out_of_main(tl) or edits.taken(tl.start, tl.end):
            continue
        tabs = [d for d in _descendants(tl) if d.get("role").lower() == "tab"]
        if len(tabs) < 2 or any(_is_link(t) for t in tabs):
            continue                                     # a set of links is navigation: each tab is a page
        labels = [_text(src, t, outer=True) for t in tabs]
        if not all(labels):
            continue
        # the panels: aria-controls, else aria-labelledby, else the tabpanels near the list in order
        pool, box = [], tl.parent
        for _k in range(4):
            if box is None or box.tag == "#root":
                break
            pool = [d for d in _descendants(box) if d.get("role").lower() == "tabpanel"]
            if pool:
                break
            box = box.parent
        panels, used = [], set()
        for i, t in enumerate(tabs):
            p = None
            for ref in t.get("aria-controls").split():
                p = ids.get(ref)
                if p is not None:
                    break
            if p is None and t.get("id"):
                p = next((d for d in pool if t.get("id") in d.get("aria-labelledby").split()), None)
            if p is None and not any(x.get("aria-controls") for x in tabs) and len(pool) == len(tabs):
                p = pool[i]
            if p is not None and (p.end is None or id(p) in used or _inside(tl, p) or _inside(t, p) or _inside(p, t)):
                p = None                                 # one panel for every tab: the first tab's alone
            if p is not None:
                used.add(id(p))
            panels.append(p)
        present = [p for p in panels if p is not None]
        held = [d for d in pool if d.end is not None and _inside(d, tl) and id(d) not in used
                and not any(_inside(d, t) or _inside(t, d) for t in tabs)]
        lone = not present and len(pool) == 1 and bool(held)
        if lone:
            # (a panel some tab elsewhere names is another widget's that stands inside this list: kept as every
            # held panel is, and no tab's of this list - it was marked twice, the other list's and this one's.
            # The page's tabs are walked once, when the first such list asks: for every list, the walk was the
            # lists times the page's elements - the review of 0.5.4's tenth part)
            if named is None:
                named = {}
                for e in tree.els:
                    if e.get("role").lower() == "tab":
                        for ref in e.get("aria-controls").split():
                            named.setdefault(ref, []).append(e)
            mine = set(id(t) for t in tabs)
            lone = not any(id(e) not in mine for e in named.get(held[0].get("id"), ()))
        if lone:
            # one panel for every tab, named by none, inside the list itself: a script fills it for the tab that is
            # selected, so what it holds is that tab's - the first's where none says. ESPN's standings: four tabs and
            # the panel with both tables in one `role="tablist"` element; the list went whole for its markers, and
            # the tables with it, from content.md and page.md alike (KNOWN-ISSUES 466)
            sel = ([i for i, t in enumerate(tabs) if t.get("aria-selected").lower() == "true"]
                   or [i for i, t in enumerate(tabs) if t.get("data-state").lower() in ("active", "on", "selected")]
                   or [0])
            panels[sel[0]] = held[0]
            used.add(id(held[0]))
            present, held = [held[0]], []
        if any(edits.taken(p.start, p.end) for p in present):
            continue
        shown = [i for i, t in enumerate(tabs) if t.get("aria-selected").lower() == "true"]
        if not shown:
            shown = [i for i, t in enumerate(tabs) if t.get("data-state").lower() in ("active", "on", "selected")]
        told = False                                     # every section's heading says whether it is open
        if not shown:
            # an accordion's sections, several open at once: the list says so (aria-multiselectable), or each open
            # panel does (Bootstrap's `collapse in`, `collapse show`). EUR-Lex's law stood in the third of three open
            # sections, counted hidden and over 4 KB: its 57 000 words went to page.md, 552 stayed (KNOWN-ISSUES 461).
            # A heading that says whether its section is open - aria-expanded on it or on its toggle - is believed first:
            # a script and a stylesheet fold a panel that carries no class to say so, and such an accordion read every
            # section open, a multiselectable one, or its first alone (KNOWN-ISSUES 452); where it says nothing, the
            # classes do
            # - but a panel's own collapse class is what a stylesheet shows, and it decides where there is one: toggles
            # that kept a template's aria-expanded="false" over panels the server opened (`collapse in`) hid every
            # section (the review of 0.5.4's third part, m3)
            multi = tl.get("aria-multiselectable").lower() == "true"
            exp = [_expanded(t) for t in tabs]
            told = any(exp) and all(exp[i] for i, p in enumerate(panels) if p is not None)
            shown = [i for i, p in enumerate(panels) if p is not None and not _hidden(p)
                     and (_opened(p) if _folds(p) else exp[i] == "true" if exp[i] else multi)]
        if not shown and not told:
            shown = [i for i, p in enumerate(panels) if p is not None and not _hidden(p)]
            shown = shown if len(shown) == 1 else []
        shown = set(shown or ([] if told else [0]))
        rows = []                                        # (marker, the panel it heads or None)
        for i, (t, p) in enumerate(zip(tabs, panels)):
            name = labels[i]
            if i in shown:
                rows.append((_p(marker("tab", "shown", name)), p))
                continue
            if p is None or not _has_content(src, p):
                rows.append((_p(marker("tab", "missing", name)), None))
                info["counts"]["not_extracted"] += 1
                continue
            text = _text(src, p)
            size = len(text.encode("utf-8"))
            m = marker("tab", "hidden", name)
            nth = info["seen"][m] = info["seen"].get(m, 0) + 1
            if size > PANEL_LIMIT and not page:
                tok = _token(text)
                info["long"].append({"token": tok, "text": text})
                rows.append((_p(marker("tab", "hidden", name, TOO_LONG % (_human(size), "RPTABLINE" + tok))), None))
                info["counts"]["long"] += 1
                continue
            if size > PANEL_LIMIT:
                info["page_long"][_token(text)] = [m, nth]
            rows.append((_p(m), p))
            info["counts"]["extracted"] += 1
            if _dropped(p):
                info["extra"] += len(text)               # what the extractors had not seen: readpage weighs them without it
        info["counts"]["tabs"] += 1
        kept = set(id(p) for _m, p in rows if p is not None)
        # a panel keeps its place and its own attributes but those that hide it, its marker first inside it: the
        # page's structure is the extractors' as before (a panel they took before they take now, with a name)
        if any(_inside(p, tl) for p in present) or held:
            # the panels stand inside the list, each after its tab (arXiv's labs): a tab with a panel goes, its
            # marker heads the panel; a tab with none is its marker, where it stood. So where the list holds
            # panels no tab claims (two for three tabs): nothing says whose they are, and they stay as they stand
            # - the list is never replaced whole over a panel inside it (KNOWN-ISSUES 466)
            for t, (m, p) in zip(tabs, rows):
                edits.add(t.start, t.end, "" if p is not None else m)
                if p is not None:
                    edits.add(p.start, p.open_end, _unhidden(p) + m)
        else:
            # a marker with no panel stands after the panel before it, or where the list was
            first = next((k for k, (_m, p) in enumerate(rows) if p is not None), len(rows))
            edits.add(tl.start, tl.end, "".join(m for m, _p2 in rows[:first]))
            for k in range(first, len(rows)):
                m, p = rows[k]
                if p is None:
                    continue
                nxt = next((j for j in range(k + 1, len(rows)) if rows[j][1] is not None), len(rows))
                after = "".join(m2 for m2, _p2 in rows[k + 1:nxt])
                edits.add(p.start, p.open_end, _unhidden(p) + m)
                if after:
                    edits.add(p.end, p.end, after)
        for p in panels:
            if p is not None and id(p) not in kept:
                edits.add(p.start, p.end, "")           # an empty panel, or one too long for the text


HIDING = {"hidden", "invisible", "d-none", "is-hidden", "hide", "collapse", "collapsed", "is-collapsed"}

# A class that hides an element under a condition alone - a width (Tailwind's `md:hidden`, `max-lg:hidden`), print,
# a colour scheme, a hover, a sibling's state: `<variant>:hidden`, `<variant>:invisible`. defuddle drops every one, as
# if it were `hidden`; such an element is shown at another width or in another state, and is the page's.
# formula1.com's results name each driver `<span class="max-lg:hidden">Kimi</span> <span class="max-md:hidden">
# Antonelli</span><span class="md:hidden">ANT</span>`: the table came without a name in it (KNOWN-ISSUES 462).
# An arbitrary variant (`[&_.x]:hidden`, `group-[.open]:hidden`) defuddle already keeps
# A pseudo-element's variant (`md:before:hidden`, `after:hidden`) hides the ::before or ::after alone, and the element
# is shown at every width; yet the elements defuddle has always dropped so are left as they are: on NZZ's article, 14
# such borders and a header bar given back took defuddle's text from 1 553 words to 231 (another container won)
_VARIANT_HIDE = re.compile(r"(?i)^[^\s\[\]]+:(?:hidden|invisible)$")
_PSEUDO = {"before", "after", "placeholder", "file", "marker", "selection", "first-line", "first-letter", "backdrop"}
# a tag's class attribute, as `(<[a-z][^\s/>]*\s(?:[^>]*?\s)?class\s*=\s*)("[^"]*"|'[^']*')` found it - in one pass:
# the tag's head, where its name stops, the first ` class=` before the tag's `>`, the quote that closes its value
_TAG_HEAD = re.compile(r"(?is)<[a-z]")
_NAME_STOP = re.compile(r"[\s/>]")
_CLASS_AT = re.compile(r"(?is)\sclass\s*=\s*[\"']")


def variant_hidden(token):
    """A class token that hides an element under a condition alone (`md:hidden`, `print:hidden`,
    `group-hover:invisible`) - not a pseudo-element's (`md:before:hidden`)."""
    return bool(_VARIANT_HIDE.match(token)) and not any(v.lower() in _PSEUDO for v in token.split(":")[:-1])


# The width a page is shown at: the browser tier's window. A page that writes a block twice for two widths - X's top bar
# for a phone (`sm:hidden`) and for a desktop, Cumhuriyet's subtitle `lg:hidden` beside `hidden lg:block` - gave both to
# defuddle when every conditional class went, and the text held them twice; on two Spiegel articles the words shown so
# tipped the pick from trafilatura to defuddle (the review of 0.5.4's first part, M3; KNOWN-ISSUES 451)
DESKTOP_WIDTH = 1280
_SCREENS = {"sm": 640, "md": 768, "lg": 1024, "xl": 1280, "2xl": 1536}       # Tailwind's, each a least width


def hidden_on_desktop(token):
    """A conditional hiding class whose every condition holds at DESKTOP_WIDTH: a least width up to it (`md:hidden`,
    `lg:hidden`), a most width past it (`max-2xl:hidden`). A desktop's browser hides the element, so defuddle may. Any
    other condition - a width the desktop is not (`max-lg:hidden`, `2xl:hidden`), a state (`hover`, `group-*`,
    `peer-*`, `aria-*`), a colour scheme, print, a container's width - is taken not to hold: the element is shown. A site
    that names its own screens (Spiegel's `sm` is a phone's) loses nothing to it: such a block is defuddle's as before."""
    if not variant_hidden(token):
        return False
    for v in token.lower().split(":")[:-1]:
        if v in _SCREENS:
            if _SCREENS[v] > DESKTOP_WIDTH:
                return False
        elif v.startswith("max-") and v[4:] in _SCREENS:
            if _SCREENS[v[4:]] <= DESKTOP_WIDTH:
                return False
        else:
            return False
    return True


def variants_shown(html):
    """The page with every conditional hiding class (variant_hidden) that a desktop shows taken out of its class
    attributes - for defuddle, which would drop the element. One that hides it on a desktop (hidden_on_desktop) stays,
    and so does an element hidden for good (`hidden`, a style, the attribute)."""
    if not html or (":hidden" not in html and ":invisible" not in html):
        return html
    out, pos = [], 0
    gts, lts, leaves = NextAt(html, ">"), NextAt(html, "<"), {}
    for a, b in class_values(html):
        toks = html[a + 1:b - 1].split()
        leaf, kept = None, []
        for t in toks:
            if variant_hidden(t) and hidden_on_desktop(t):
                if leaf is None:
                    leaf = _short_leaf(html, b, gts, lts, leaves)
                if leaf:
                    continue                 # a name's short form: shown, as page.md has it
            elif variant_hidden(t):
                continue
            kept.append(t)
        if len(kept) != len(toks):
            out += [html[pos:a + 1], " ".join(kept)]
            pos = b - 1
    if not out:
        return html
    out.append(html[pos:])
    return "".join(out)


def _short_leaf(html, at, gts, lts, leaves):
    """Whether the element whose class value ends at `at` holds two words at most and no tag before its closing one: a
    name's short form beside its long ones (formula1.com's "ANT" for Kimi Antonelli, `md:hidden`). A desktop hides it,
    but page.md holds it, and a table without it read as another table to the block rule, which put page.md's copy
    beside it; a block the page writes twice (a top bar, a subtitle) is no leaf (KNOWN-ISSUES 451). Decided once for
    each `>` (`leaves`): the class values of tags with no `>` of their own reach the same one, and its text was read
    again for each - the square of them (the review of 0.5.4's third part, m1)."""
    g = gts(at)
    if not g:
        return False
    if g[0] not in leaves:
        n = lts(g[1])
        leaves[g[0]] = bool(n) and html.startswith("</", n[0]) and 0 < len(
            re.findall(r"\w+", unescape(html[g[1]:n[0]]))) <= 2
    return leaves[g[0]]


def _closed(html, attrs, closes, j):
    """Whether the j-th ` class=`'s value closes, its closing quote looked for once (`closes`)."""
    if j not in closes:
        closes[j] = html.find(html[attrs[j][1] - 1], attrs[j][1])
    return closes[j] >= 0


def class_values(html):
    """(start, end) of each tag's class value, its quotes included, in order: what
    `(<[a-z][^\\s/>]*\\s(?:[^>]*?\\s)?class\\s*=\\s*)("[^"]*"|'[^']*')` matched, in one pass (NextAt). Its lazy group
    looked to the page's end from every tag with no `>` after it: 16 000 `<a ` held variants_shown 4.5 s (KNOWN-ISSUES
    450). A tag's name runs to a space, a `/` or a `>`; its first ` class=` before its `>` whose quote closes is the one
    taken, the value to that quote (a `>` inside it allowed, as the pattern had it); the next tag is looked for past it.
    The ` class=`s are listed once and looked up by bisection (a `<` inside a tag asks again behind the last look), and
    each one's closing quote is looked for once: two values of one quote never overlap, and a value never closed is
    the last of its quote's, so a tag tries three at most."""
    stops, gts = NextAt(html, _NAME_STOP), NextAt(html, ">")
    attrs = [m.span() for m in _CLASS_AT.finditer(html)]
    starts, closes = [a for a, _b in attrs], {}
    p = html.find("<") if attrs else -1
    while p >= 0:
        nxt = p + 1
        if _TAG_HEAD.match(html, p):
            stop = stops(p + 2)
            if stop and html[stop[0]].isspace():
                gt = gts(stop[0])
                limit = gt[0] if gt else len(html)
                # the pattern's optional group comes first: a ` class=` after another space of the tag, in order,
                # and the one right after the name's own space last
                k = bisect.bisect_left(starts, stop[0])
                at_name = k if k < len(attrs) and attrs[k][0] == stop[0] else None
                j, found = k + (at_name is not None), None
                while j < len(attrs) and attrs[j][0] < limit:
                    if _closed(html, attrs, closes, j):
                        found = j
                        break
                    j += 1
                if found is None and at_name is not None and _closed(html, attrs, closes, at_name):
                    found = at_name
                if found is not None:
                    yield attrs[found][1] - 1, closes[found] + 1
                    nxt = closes[found] + 1
        p = html.find("<", nxt)


def _dropped(el):
    """Hidden the way defuddle drops an element (the hidden attribute, aria-hidden, a display:none, the class
    `hidden`): its text was in no extractor's text before, so the engines are weighed without it. A conditional class
    is when it stays in what defuddle is given - one that hides the element on a desktop (hidden_on_desktop), a
    pseudo-element's (`md:before:hidden`) -; the others variants_shown takes out."""
    style = el.get("style").replace(" ", "").lower()
    cls = [c.lower() for c in el.get("class").split()]
    return ("hidden" in el.attrs or el.get("aria-hidden").lower() == "true" or "display:none" in style
            or "visibility:hidden" in style or any(c in ("hidden", "invisible") or bool(_VARIANT_HIDE.match(c)) and (
                hidden_on_desktop(c) or not variant_hidden(c)) for c in cls))


def _unhidden(el):
    """The element's start tag without what hides it: the hidden attribute, aria-hidden, a display:none, a class
    that hides (defuddle drops all of them, and so did the page)."""
    parts = [el.tag]
    for k, v in el.attrs.items():
        if k in ("hidden", "aria-hidden", "inert"):
            continue
        if k == "style":
            v = re.sub(r"(?i)(display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0)\s*(!important)?\s*;?", "", v)
            if not v.strip():
                continue
        if k == "class":
            v = " ".join(c for c in v.split() if c.lower() not in HIDING and not c.lower().endswith((":hidden", ":invisible")))
            if not v:
                continue
        parts.append('%s="%s"' % (k, v.replace("&", "&amp;").replace('"', "&quot;")) if v != "" else k)
    return "<%s>" % " ".join(parts)


def _hidden(el):
    style = el.get("style").replace(" ", "").lower()
    cls = set(el.get("class").split())
    return ("hidden" in el.attrs or el.get("aria-hidden").lower() == "true" or "display:none" in style
            or "visibility:hidden" in style or bool(cls & {"hidden", "d-none", "is-hidden", "hide", "invisible"})
            or ("collapse" in cls and not cls & {"show", "in"}))


def _opened(el):
    """A collapsible section the page itself marks open: Bootstrap's `collapse in` (3) or `collapse show` (4, 5)."""
    cls = set(el.get("class").lower().split())
    return "collapse" in cls and bool(cls & {"show", "in"})


def _folds(el):
    """A section whose own class says whether it is open: Bootstrap's `collapse`, open with `in` or `show`."""
    return "collapse" in el.get("class").lower().split()


def _expanded(tab):
    """"true" or "false" when a section's heading, or the toggle in it, says whether the section is open
    (aria-expanded: ARIA's accordion puts it on the heading's button, Bootstrap 3 on its link), else ""."""
    for el in [tab] + list(_descendants(tab)):
        v = el.get("aria-expanded").lower()
        if v in ("true", "false"):
            return v
    return ""


def _a_form(el):
    return any(d.tag in ("form", "input", "textarea", "select", "fieldset") for d in _descendants(el))


def _a_widget(src, el):
    """A popover or a form folded into a section (a menu of links, a feedback form): no content of the page."""
    return _link_share(src, el) >= 0.5 or _a_form(el)


def _details(tree, src, page, edits, info):
    for d in [e for e in tree.els if e.tag == "details"]:
        if d.end is None or "open" in d.attrs or _out_of_main(d) or edits.taken(d.start, d.end):
            continue
        summary = next((k for k in d.kids if k.tag == "summary"), None)
        name = _text(src, summary, outer=True) if summary is not None else ""
        if not name or _a_widget(src, d):
            continue                                     # an icon's popover, a menu, a feedback form
        inner = src[d.open_end:summary.start] + src[summary.end:d.end] if summary.end is not None else ""
        inner = re.sub(r"(?is)</details\s*>\s*$", "", inner)
        body = re.sub(r"\s+", " ", unescape(strip_tags(inner))).strip()
        if not body:
            continue
        # the summary is the marker; the <details> stays as it was, so an extractor takes what it took before. A
        # summary that holds a heading keeps its level: the marker is the heading, and the outline lists it
        h = next((k for k in _descendants(summary) if re.match(r"h[1-6]$", k.tag)), None)
        m = marker("section", "hidden", name)
        edits.add(summary.start, summary.end, "<%s>%s</%s>" % (h.tag, _escape(m), h.tag) if h is not None else _p(m))
        info["counts"]["sections"] += 1


def _sections(tree, src, page, edits, info):
    """Accordions: a button with aria-expanded whose region (aria-controls) the HTML holds as text."""
    for b in tree.els:
        exp = b.get("aria-expanded").lower()
        if exp not in ("true", "false") or not b.get("aria-controls"):
            continue
        role = b.get("role").lower()
        if not (b.tag == "button" or role == "button") or role in ("tab", "combobox", "menuitem", "treeitem"):
            continue
        if b.get("aria-haspopup").lower() not in ("", "false") or _is_link(b) or b.end is None:
            continue
        if _out_of_main(b) or edits.taken(b.start, b.end):
            continue
        region = None
        for ref in b.get("aria-controls").split():
            region = tree.ids.get(ref)
            if region is not None:
                break
        if region is None or region.end is None or _inside(b, region) or _inside(region, b):
            continue
        # a button that is a heading's is an accordion's (ARIA's pattern), whatever its region holds: a list of files
        # in one is the page's content (statistik.at's "Historische Daten", two .ods files), where a toggle that heads
        # no heading folding away a list of links is a menu - on 1 602 pages of the bench and the corpora, the 8 such
        # regions in a heading were all content, the 49 others menus (KNOWN-ISSUES 339)
        heading = b.parent if b.parent is not None and re.match(r"h[1-6]$", b.parent.tag) else None
        links = heading is not None and _link_share(src, region) >= 0.5
        if (_out_of_main(region) or region.tag in OUT_TAGS or region.get("role").lower() in OUT_ROLES
                or not _text(src, region) or (_a_form(region) if links else _a_widget(src, region))):
            continue                                     # nothing in the page, a menu folded away, a form
        if edits.taken(region.start, region.end):
            continue
        name = _text(src, b, outer=True)
        if not name:
            continue
        m = marker("section", "shown" if exp == "true" else "hidden", name)
        edits.add(b.start, b.end, _escape(m) if heading is not None else _p(m))
        edits.add(region.start, region.open_end, _unhidden(region))
        info["counts"]["sections"] += 1
        if links:
            info["links"].append(_text(src, region))      # an extractor drops such a list: the block rule puts it back
        if _dropped(region):
            info["extra"] += len(_text(src, region))


def _table_tabs(tree, src, page, edits, info):
    """A table whose header cell holds buttons and nothing else: the table's own tabs (Groq's plans)."""
    for th in [e for e in tree.els if e.tag in ("th", "caption")]:
        if th.end is None:
            continue
        buttons = [d for d in _descendants(th) if d.tag == "button"]
        if not 2 <= len(buttons) <= 8 or any(_inside(x, y) for x in buttons for y in buttons if x is not y):
            continue
        labels = [_text(src, x, outer=True) for x in buttons]
        if not all(labels) or any(len(x) > 40 for x in labels):
            continue
        if _text(src, th) != " ".join(labels) and len(_text(src, th)) > len(" ".join(labels)) + 2:
            continue                                     # the cell says more than its buttons: not a tab bar
        table = th.parent
        while table is not None and table.tag != "table":
            table = table.parent
        if table is None or table.end is None or _out_of_main(table) or edits.taken(table.start, table.end):
            continue
        row = th.parent if th.tag == "th" else th
        while row is not None and row.tag not in ("tr", "caption"):
            row = row.parent
        if row is None:
            continue
        if row.tag == "tr" and _text(src, row, outer=True) != _text(src, th, outer=True):
            continue                                     # the row has headers of its own beside the buttons
        shown = [i for i, x in enumerate(buttons) if x.get("aria-pressed").lower() == "true"
                 or x.get("aria-selected").lower() == "true" or x.get("aria-current").lower() not in ("", "false")
                 or x.get("data-state").lower() in ("active", "on", "checked", "selected")
                 or any(ACTIVE.match(c) for c in x.get("class").split())]
        i_shown = shown[0] if len(shown) == 1 else 0
        before = "".join(_p(marker("tab", "missing", n)) for n in labels[:i_shown])
        after = "".join(_p(marker("tab", "missing", n)) for n in labels[i_shown + 1:])
        body = src[table.open_end:row.start] + src[row.end:table.end]
        # the rows may stand in a table of their own beside the header's (Groq's sticky header): the other tabs'
        # markers go after the box that holds the tables and nothing else
        top, up = table, table.parent
        while up is not None and up.tag not in ("#root", "html", "body", "main", "article") and _only_tables(src, up):
            top, up = up, up.parent
        if edits.taken(top.end, top.end) and top is not table:
            top = table
        edits.add(table.start, table.end, "%s%s%s%s%s" % (before, _p(marker("tab", "shown", labels[i_shown])),
                                                          src[table.start:table.open_end], body,
                                                          after if top is table else ""))
        if top is not table:
            edits.add(top.end, top.end, after)
        info["counts"]["tabs"] += 1
        info["counts"]["not_extracted"] += len(labels) - 1


def _only_tables(src, el):
    """A box whose text is all in its tables (wrappers of a header table and of its rows' table)."""
    every = [d for d in _descendants(el) if d.tag == "table"]
    tables = [d for d in every if not any(_inside(d, o) for o in every if o is not d)]
    if not tables:
        return False
    return len(_text(src, el).split()) - sum(len(_text(src, t, outer=True).split()) for t in tables) <= 2


def _selects(tree, src, page, edits, info):
    for s in [e for e in tree.els if e.tag == "select"]:
        if s.end is None or _out_of_main(s) or edits.taken(s.start, s.end):
            continue
        opts = [d for d in _descendants(s) if d.tag == "option"]
        texts = [_text(src, o) for o in opts]
        if len([t for t in texts if t]) < 2:
            continue
        real = [o for o, t in zip(opts, texts) if t and o.get("value") != "" and "disabled" not in o.attrs]
        if real and all(o.get("lang") or o.get("hreflang") for o in real):
            # a site's language switcher, every option a language by its own lang: the site's, not the page's, and
            # out of both files - the WHO's "- Select language -" stood over a report's page (STRESS-FINDINGS 35);
            # of the 22 selects marked on 95 saved pages with one, it alone is such
            edits.add(s.start, s.end, "")
            continue
        chosen = next((i for i, o in enumerate(opts) if "selected" in o.attrs), 0)
        others = [t for i, t in enumerate(texts) if t and i != chosen]
        also = ", ".join(_name(t) for t in others[:SELECT_ALSO]) + (
            " and %d more" % (len(others) - SELECT_ALSO) if len(others) > SELECT_ALSO else "")
        name = ""
        if s.get("id"):
            lab = next((e for e in tree.els if e.tag == "label" and e.get("for") == s.get("id")), None)
            name = _text(src, lab) if lab is not None else ""
        name = name or s.get("aria-label") or s.get("title")
        m = marker("select", "chosen: %s" % _name(texts[chosen] or "-"), name, "also " + also if also else "")
        edits.add(s.start, s.end, "<span>%s</span>" % _escape(m))
        info["counts"]["selects"] += 1


def mark(html, page=False):
    """The page with a marker at every tab, collapsed section and select of its main content, and what was
    done: {"counts": {...}, "long": [{"token", "text"}], "page_long": {token: marker}}. page=True is
    page.md's copy: every hidden panel stays whole there."""
    info = {"counts": {"tabs": 0, "extracted": 0, "not_extracted": 0, "long": 0, "sections": 0, "selects": 0},
            "long": [], "page_long": {}, "seen": {}, "extra": 0, "links": []}
    if not html or len(html) > MAX_HTML or not re.search(
            r"(?i)role\s*=\s*[\"']?tablist|<details\b|aria-expanded|<select\b|<th\b[^>]*>(?:(?!</th>).){0,600}<button",
            html):
        return html, info
    for _pass in range(2):                               # a section inside a panel is the second pass's
        tree = _tree(html)
        if tree is None:
            return html, info
        edits = _Edits()
        for step in (_tab_sets, _table_tabs, _details, _sections, _selects):
            step(tree, tree.src, page, edits, info)
        if not edits.rows:
            break
        html = edits.apply(html)
    return html, info


def unmarked(md):
    """The text without its markers: what the engines are weighed on, so a marker chooses no engine."""
    return MARKER.sub("", md) if md and "· " in md else (md or "")


def unescape_markers(md):
    """A converter escapes the brackets of a marker (`\\[tab · shown · X\\]`): they are the marker's own."""
    if not md or "· " not in md:
        return md
    return MARKER.sub(lambda m: "[%s · %s]" % (m.group(1), re.sub(r"\\(.)", r"\1", m.group(2))), md)


def place_lines(text, page_md, page_long):
    """A too long panel's marker in the text names its line in page.md: the line of its marker there."""
    if not text or "RPTABLINE" not in text:
        return text
    lines = (page_md or "").split("\n")

    def one(m):
        want, nth = (page_long.get(m.group(1)) or ["", 0])[:2]
        if want:
            for n, line in enumerate(lines, 1):
                if want in line:
                    nth -= 1
                    if nth <= 0:
                        return str(n)
        return "?"
    out = LINE_TOKEN.sub(one, text)
    return out.replace("page.md from line ?", "page.md")
