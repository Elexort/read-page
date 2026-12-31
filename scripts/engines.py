"""The Python extractors, light to import: readpage uses them in-process, xchild.py in a process of
its own that the read can stop at its deadline. Nothing heavy is imported at the top:
html2text, readability and trafilatura load on their first call."""
import contextlib
import io
import os
import re
import unicodedata
import urllib.parse
from html import unescape as _unescape

import tabs                                                   # its one-pass scans of a page's tags (stdlib alone)

# READ_PAGE_SKIP=defuddle,readability,... turns engines off (tests, and a machine where one hangs)
SKIP = set(x.strip() for x in os.environ.get("READ_PAGE_SKIP", "").split(",") if x.strip())

# off: trafilatura's fast mode kept 16 % of a long Japanese novel, and the import is most of its process's time anyway
TRAFILATURA_FAST = False     # True: trafilatura's `fast` mode, which skips its own readability/justext fallback


_OPENERS = {}
_CLOSERS = {}


def drop_blocks(html, tags):
    """`html` without the <script>...</script> (and the like) blocks of `tags`, in one pass. The
    regex `<(script|style)[^>]*>.*?</\\1>` scanned to the end of the page for every block without
    its closing tag: 3.9 of the 4.4 s visible_text took on the 16 MB HTML spec. An unclosed block
    loses only its opening tag, as the regex left it."""
    key = tuple(tags)
    if key not in _OPENERS:
        _OPENERS[key] = re.compile(r"(?i)<(%s)\b" % "|".join(tags))
    out, pos, unclosed = [], 0, set()
    for m in _OPENERS[key].finditer(html):
        if m.start() < pos:
            continue
        tag = m.group(1).lower()
        end = None
        if tag not in unclosed:
            if tag not in _CLOSERS:
                _CLOSERS[tag] = re.compile(r"(?i)</%s\s*>" % tag)
            c = _CLOSERS[tag].search(html, m.end())
            if c:
                end = c.end()
            else:
                unclosed.add(tag)              # no closer later on: never look again
        if end is None:
            gt = html.find(">", m.end())
            end = gt + 1 if gt >= 0 else len(html)
        out.append(html[pos:m.start()])
        out.append(" ")
        pos = end
    out.append(html[pos:])
    return "".join(out)


def visible_text(html):
    """The readable text of a page, tags and scripts gone (used for the cover ratio)."""
    h = drop_blocks(html or "", ("script", "style", "noscript"))
    # `(?s)<!--.*?-->` looked to the end from every comment never closed, `<[^>]+>` from every `<` with no `>` after
    # it: one pass each
    h = tabs.tags_out(tabs.comments_out(h))
    h = re.sub(r"&nbsp;?", " ", h)
    return re.sub(r"\s+", " ", h).strip()


def visible_len(html):
    return len(visible_text(html))


_LI_HEAD = re.compile(r"(?i)<li")


def crude_text(html):
    """stdlib-only: block tags to newlines, everything else to spaces. Never fails."""
    import html as _html
    h = drop_blocks(html, ("script", "style", "noscript", "template", "svg"))
    h = tabs.comments_out(h)
    h = re.sub(r"(?i)<br\s*/?>", "\n", h)
    h = re.sub(r"(?i)</(p|div|li|tr|h[1-6]|section|article|blockquote|pre|table)>", "\n", h)
    h = tabs.tags_out(tabs.tags_out(h, "\n- ", _LI_HEAD, 0))      # `<li[^>]*>`, then `<[^>]+>`, each in one pass
    h = _html.unescape(h)
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in h.splitlines()]
    return "\n".join(ln for ln in lines if ln)


_BASE_TAG = re.compile(r"(?is)<base\b[^>]*>")
_HREF = re.compile(r"""(?is)\bhref\s*=\s*["']([^"']*)""")


def page_base(html, url):
    """What a browser resolves the page's relative addresses against: <base href>, else the URL."""
    m = _BASE_TAG.search(html or "")
    h = _HREF.search(m.group(0)) if m else None
    if h and _unescape(h.group(1)).strip():
        return urllib.parse.urljoin(url or "", _unescape(h.group(1)).strip())
    return url or ""


_HEAD_TAG = re.compile(r"(?i)<(/?)h([1-6])\b[^>]*>")
# the block elements html2text ends a heading's line at: inside an <h1>-<h6> they hold the heading's own words
_HEAD_BLOCK = re.compile(r"(?i)</?(?:div|p|section|header|footer|article|aside|nav|figure|figcaption|blockquote|ul|ol"
                         r"|li|dl|dt|dd|table|thead|tbody|tfoot|tr|td|th|br|hr)\b[^>]*>")


def headings_unwrapped(html):
    """The HTML with the block elements inside each <h1>-<h6> unwrapped, for html2text: it wrote `<h1><div>What's the
    best form of transport from Narita Airport to Shinjuku?</div></h1>` as a lone `#` and the question as a paragraph
    of its own (Wanderlog's question page) - and the same lone `#` for an empty heading (an icon, a
    logo, an anchor), so no lone `#` can be joined to the line after it: welt.de's paragraph became a heading so. A
    heading's tags are paired in one pass, each opening with the next closing of its level (one left open is passed
    over at the next opening), linear in the page."""
    if not html or "<h" not in html and "<H" not in html:
        return html
    out, pos, opened = [], 0, None
    for m in _HEAD_TAG.finditer(html):
        if not m.group(1):
            opened = (m.end(), m.group(2))
        elif opened is not None and m.group(2) == opened[1]:
            a, b = opened[0], m.start()
            inner = html[a:b]
            if _HEAD_BLOCK.search(inner):
                out.append(html[pos:a])
                out.append(_HEAD_BLOCK.sub(" ", inner).strip())     # "# Title", not "#  Title"
                pos = b
            opened = None
    if not out:
        return html
    out.append(html[pos:])
    return "".join(out)


_CHAR_REF = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")


def _ref_character(m):
    ch = _unescape(m.group(0))
    if len(ch) == 1 and ord(ch) > 127 and unicodedata.category(ch)[0] != "Z" and ch not in "\u200e\u200f":
        return ch
    return m.group(0)


def refs_as_characters(html):
    """The HTML with each character reference that stands for one character beyond ASCII written as that character
    - a letter, a quote, a dash, a soft hyphen -, for html2text: it takes a reference for a piece of text of its own,
    and inside emphasis it writes a space before the piece after the first, so `<b>Oyarz&uacute;n</b>` was
    `**Oyarz ún**`, `<b>don&rsquo;t</b>` `**don ’t**`, a word of numbered letters `**П ривет**`.
    A reference is what a page that writes the character itself gives. Left to html2text: the ASCII ones (`&lt;`,
    `&amp;`, `&quot;` are markup once written out, and `&#42;` it writes unescaped), a space of any kind (`&nbsp;`
    is the space every rule after it takes), the bidi marks html2text_md leaves out, a reference with no `;`."""
    return _CHAR_REF.sub(_ref_character, html) if html and "&" in html else html


# html2text's patterns for a mark that starts a line, which it escapes, with the white space before the mark kept to that
# line. Its own (`^(\s*)(-)`) look from the start of every empty line to the end of all of them: 160 KB of empty lines
# in a page of Git's book held a read for a minute. A line's start is a start for either, so what they find is the same.
_LINE_MARKS = {"RE_MD_DOT_MATCHER": re.compile(r"(?m)^([^\S\n]*\d+)(\.)(?=\s)"),
               "RE_MD_PLUS_MATCHER": re.compile(r"(?m)^([^\S\n]*)(\+)(?=\s)"),
               "RE_MD_DASH_MATCHER": re.compile(r"(?m)^([^\S\n]*)(-)(?=\s|-)")}


# not the Rust html-to-markdown in html2text's place: it drops some pictures and links on small pages
def html2text_md(text, base=""):
    """Markdown of a page or a fragment by html2text, as every reader here writes it (page.md, readability's text, a
    site API's post): nothing wrapped - a wrapped line could split a picture's link in two -, links whole against
    `base`, and the page's own characters. html2text's default (unicode_snob off) wrote what a page gives as an entity
    in ASCII: Emol's `anunci&oacute;` "anuncio", `&uuml;ber` "uber", `&mdash;` "--", `&copy;` "(C)", curly quotes
    straight - page.md lost the page's accents, and the block rule put each paragraph back, accentless, beside the
    extractor's. A `&nbsp;` stays the space html2text wrote, as every rule after takes it so (the block
    rule's words, the tables' rules, blockrule.pre_texts), a bidi mark (`&lrm;`, `&rlm;`) the nothing it wrote, and a
    character the page writes as it is, or by a number html2text's ASCII stood for nothing (`&#160;`), what it was.
    Raises where html2text is not installed."""
    import html2text
    for name, pattern in _LINE_MARKS.items():
        if hasattr(getattr(html2text, "config", None), name):
            setattr(html2text.config, name, pattern)

    class Html2Text(html2text.HTML2Text):
        def entityref(self, c):
            return "" if c in ("lrm", "rlm") else super().entityref(c)

        def charref(self, name):
            ch = super().charref(name)
            return "" if ch in ("‎", "‏") else ch

        def finish(self):
            # (html2text holds a &nbsp;'s place with a mark and writes the mark at its end: U+00A0 with unicode_snob)
            self.unicode_snob = False
            try:
                return super().finish()
            finally:
                self.unicode_snob = True
    h = Html2Text()
    h.body_width = 0
    h.unicode_snob = True
    h.baseurl = base or ""
    return h.handle(refs_as_characters(text))


def html2text_full(html, vis=None, base=""):
    """page.md: html2text when it works, crude_text when the page defeats it. Pictures stay in
    (page.md is the whole page, its pictures included), and nothing is wrapped: a
    wrapped line could split a picture's link in two. `vis` is the visible length, when known.
    `base` (page_base) makes every link a whole address, as in content.md: page.md's were
    relative, and an agent had to join them itself (gov.uk)."""
    out = ""
    if "html2text" in SKIP:
        return crude_text(html)
    try:
        out = html2text_md(headings_unwrapped(html), base)
        out = re.sub(r"\n{3,}", "\n\n", out)
    except Exception:                                         # noqa: BLE001
        out = ""
    vis = visible_len(html) if vis is None else vis
    if not out.strip() or (vis and len(out) < vis * 0.5):
        alt = crude_text(html)
        if len(alt) > len(out):
            return alt
    return out


def readability_text(html, url=""):
    """readability-lxml, when installed: light and better than a tag strip."""
    if "readability" in SKIP:
        return ""
    try:
        from readability import Document
        import html2text as _h2t                              # noqa: F401 - none: no text, so before readability's work
        with contextlib.redirect_stderr(io.StringIO()):
            # readability prints a traceback to stderr for an empty document; the caller only
            # wants "" in that case, and a traceback in the agent's log looks like a crash
            summary = Document(html).summary()
        # unwrapped, as html2text_full: the default 78 columns split a picture's alt and address
        # over lines, and the picture stayed a raw link with a broken address (Le Monde)
        return html2text_md(headings_unwrapped(summary), page_base(html, url)).strip()
    except Exception:                                         # noqa: BLE001
        return ""


# trafilatura weighs every <div> for its links, and takes one of under 100 characters with three children or more and a
# link among them for a menu: Baidu Baike writes each table cell as `<td><div><span>...</span><span><a>...</a></span>
# ...</div></td>`, and a cell whose words held a link came empty - the law's name in its `<th rowspan>`, the 募役法's
# content. A cell's own <div> of words with a link among them (no block inside it) is no menu: it
# goes to trafilatura unwrapped, its words the cell's. One with no link stays: unwrapped, ESPN's standings cell (a
# position, a flag, a driver's abbreviation in spans) lost all but the position. Not made a <p>, which trafilatura's
# rule for a cell keeps (its GH #788): Baidu's page then came with 5 000 fewer characters of prose, its body chosen
# elsewhere. The page is read in one pass (tabs.tag_scan): the pattern `<!--.*?-->|<(/?)(td|...)\b[^>]*>` looked to its
# end from every comment never closed - 16 000 held trafilatura's turn 4.7 s
_CELL_NAMES = re.compile(r"(?i)<(/?)(td|th|div|p|ul|ol|li|dl|table|tr|h[1-6]|pre|blockquote|section|article"
                         r"|header|footer|nav|aside|figure|form|fieldset|details|hr|main|address|a)\b")


def cell_divs_unwrapped(html):
    if not html or "<td" not in html.lower() and "<th" not in html.lower():
        return html
    # an element: [tag, open tag's start, a block inside, the parent's tag, open tag's end, a link inside]. Only the
    # innermost open div is marked, and a div that closes hands its link to the one around it: a page of end tags left
    # out (the HTML spec's thousands of <p> and <li>) took 0.4 s when every open element was marked at every tag
    stack, divs, swaps = [], [], []

    def pop():
        e = stack.pop()
        if e[0] == "div" and divs and divs[-1] is e:
            divs.pop()
            if e[5] and divs:
                divs[-1][5] = True
        return e

    for start, end, tag, closing in tabs.tag_scan(html, (), _CELL_NAMES, generic=False):
        if tag == "!":
            continue                                       # a comment
        if tag == "a":
            if divs and not closing:
                divs[-1][5] = True
            continue
        if not closing:
            if stack and stack[-1][0] == "p" or (tag in ("li", "td", "th", "tr") and stack and stack[-1][0] == tag):
                pop()                                      # a <p> or a list item, a cell left open: closed here
            if divs:
                divs[-1][2] = True                         # a block inside: a div that holds it stays
            if tag != "hr":
                stack.append([tag, start, False, stack[-1][0] if stack else "", end, False])
                if tag == "div":
                    divs.append(stack[-1])
            continue
        at = next((i for i in range(len(stack) - 1, max(-1, len(stack) - 65), -1) if stack[i][0] == tag), -1)
        if at < 0:
            continue                                       # a closing tag with nothing open to close
        while len(stack) > at + 1:
            pop()                                          # what was left open inside it
        s = pop()
        if tag == "div" and s[3] in ("td", "th") and not s[2] and s[5]:
            swaps.append((s[1], s[4], start, end))
    if not swaps:
        return html
    # the closing tag a space: two such divs of one cell are two runs of words, not one
    edits = sorted([(a, b, "") for a, b, _c, _d in swaps] + [(c, d, " ") for _a, _b, c, d in swaps])
    out, at = [], 0
    for a, b, new in edits:
        out += [html[at:a], new]
        at = b
    out.append(html[at:])
    return "".join(out)


def trafilatura_text(html, url, fast=None):
    if "trafilatura" in SKIP:
        return ""
    html = cell_divs_unwrapped(html)
    try:
        import trafilatura
        # include_images: a picture stands where the page has it
        kw = {"fast": True} if (TRAFILATURA_FAST if fast is None else fast) else {}
        try:
            return trafilatura.extract(html, output_format="markdown", include_links=False,
                                       include_tables=True, include_images=True, url=url, **kw) or ""
        except TypeError:                                     # an old trafilatura: no `fast`
            return trafilatura.extract(html, output_format="markdown", include_links=False,
                                       include_tables=True, include_images=True, url=url) or ""
    except Exception:                                         # noqa: BLE001
        return ""


RUN = {"readability": lambda html, url: readability_text(html, url),
       "trafilatura": lambda html, url: trafilatura_text(html, url),
       "html2text": lambda html, url: html2text_full(html, base=page_base(html, url)),
       "crude": lambda html, url: crude_text(html)}
