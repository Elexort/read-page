"""The extractor only suggests. A block of page.md that the text lacks goes back after
its kept neighbour when it is prose, code, a table or a captioned figure; menus, lists of links,
fragments and cookie banners stay out, and the answer says how much stayed out. A list of files in a
collapsed section (tabs.py names such a section's text) goes back whatever it looks like, and so do a price
card's short lines with a figure under a heading the text keeps empty, where two such headings or more are.

    import blockrule; text, info = blockrule.restore(content_md, page_md)

A block is a run of lines between blank lines; a fenced code block is one block, blank lines and
all. A block is in the text when at least half of its 5-word runs are: the two files come from
different converters, so their markup differs and raw substrings do not compare. Words are runs of
letters and digits; Chinese, Japanese and Korean count by character. A heading goes back with the
section it heads. On the 60 extracted pages of a measured corpus 23 change: 22 of the 59 ordinary
ones gain 95 KB in all (+2.1 %), and RFC 9110, where trafilatura kept 5.5 KB of a 470 KB page,
goes from 5.5 to 374 KB. At worst 0.3 s a page. Standard library only.
"""
import re
from html import unescape

import pictures

CJK = "぀-ヿ㐀-䶿一-鿿豈-﫿가-힯"
WORD = re.compile(r"[%s]|[^\W_%s]+" % (CJK, CJK))
LINK = re.compile(r"!?\[([^\]]*)\]\((?:[^()\\]|\\.|\([^)]*\))*\)")
IMAGE = re.compile(r"!\[[^\]]*\]\((?:[^()\\]|\\.|\([^)]*\))*\)")
ITEM = re.compile(r"\s*([*+-]|\d+[.)])\s")
# what is left of a link html2text broke across lines, and bare addresses: not words
URL_DEBRIS = re.compile(r"\]\([^)\s]*\)?|<?\b(?:https?|ftp)://[^\s>)\]]+>?")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")    # ---|--- under a header
HEADING = re.compile(r"#{1,6}\s+\S")
# a tab's or a section's marker (tabs.py) heads its panel as a heading does, and stands beside it
MARKER = re.compile(r"\\?\[(tab|section|select) · [^\n]*\]\s*$")
# a banner says one of these and is short; a long paragraph about privacy is prose
BOILER = re.compile(r"(?i)cookie|privacy|copyright|©|all rights reserved|subscribe|newsletter|"
                    r"sign(ed)? (in|up|out)|"
                    r"log ?in|terms of (use|service)|follow us|share this|advertis|"
                    r"куки|конфиденциальн|"
                    r"все права защищены|"
                    r"datenschutz|alle rechte vorbehalten|confidentialit|tous droits r|privacidad|derechos reservados|"
                    r"クッキー|個人情報|隐私|版权所有")
K = 5                  # words in a run
PROSE_WORDS = 25       # a paragraph shorter than this is a fragment
BOILER_WORDS = 80      # a banner is shorter than this
MENU_WORDS = 80        # ... and a menu of links that is a crumb (a forum's replies as one block of links run long)
BACK = ("prose", "code", "table", "figure")
MAX_PAGE = 4 * 1024 * 1024     # page.md bigger than this is left as it is: the work grows with it
CARDS_MIN = 2          # empty headings a page needs before their figures go back: a grid of cards, not one teaser


def words(s):
    """The words of a block: a link's text counts, its address and any loose address do not."""
    s = URL_DEBRIS.sub(" ", LINK.sub(r"\1", s or ""))
    return [w.lower() for w in WORD.findall(s)]


def runs(ws, k=K):
    """The k-word runs of a block; a block shorter than k is one run of all its words."""
    k = min(k, len(ws))
    return [" ".join(ws[i:i + k]) for i in range(len(ws) - k + 1)] if k else []


_FENCE_OPEN = re.compile(r"(`{3,}|~{3,})(.*)$")


def fence_after(s, fence):
    """The fence open after a line - "" none - by CommonMark's rule: `s` is the line stripped, `fence` the fence open
    before it. Three backticks or tildes or more open one (a backtick fence's info string holds no backtick: "```x```"
    is inline code); a line of the same character, at least as many and nothing else, closes it. A four-backtick block
    that shows a ``` fence (a docs page about Markdown) is one block, its ``` lines code."""
    if fence:
        closes = len(s) >= len(fence) and s.startswith(fence) and not s.strip(fence[0])
        return "" if closes else fence
    m = _FENCE_OPEN.match(s)
    if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
        return m.group(1)
    return ""


def spans(md):
    """(start, end) of every block in `md`: lines between blank lines, a fenced block whole."""
    out, start, end, fence, pos = [], None, None, "", 0
    for line in (md or "").split("\n"):
        s = line.strip()
        if s[:1] in ("`", "~"):
            fence = fence_after(s, fence)
        if s or fence:
            if start is None:
                start = pos
            end = pos + len(line)
        elif start is not None:
            out.append((start, end))
            start = None
        pos += len(line) + 1
    if start is not None:
        out.append((start, end))
    return out


def blocks(md):
    return [md[a:b] for a, b in spans(md)]


def fences_apart(md):
    """The text with a blank line after each closing fence that a line of text follows at once. trafilatura 2.2 -
    CI's extractor where no defuddle is installed - writes the next paragraph on the line after a closing fence: the
    code and that paragraph were then one block here (spans), so the code check took no such block.
    A fence opens and closes as spans() reads it (fence_after); nothing inside a code block changes."""
    if "```" not in (md or "") and "~~~" not in (md or ""):
        return md
    lines = md.split("\n")
    out, fence = [], ""
    for i, line in enumerate(lines):
        out.append(line)
        s = line.strip()
        if s[:1] in ("`", "~"):
            was, fence = fence, fence_after(s, fence)
            if was and not fence and i + 1 < len(lines) and lines[i + 1].strip():
                out.append("")
    return "\n".join(out)


def kind(b, ws=None):
    """prose, code, table, figure (they go back); heading (with its section); links, boiler,
    short, image (they stay out)."""
    ws = words(b) if ws is None else ws
    lines = [ln for ln in b.split("\n") if ln.strip()]
    s = b.lstrip()
    if s.startswith(("```", "~~~")):
        return "code"
    if len(lines) == 1 and HEADING.match(s):
        return "heading"
    if len(lines) == 1 and MARKER.match(s):
        return "marker"
    items = [ln for ln in lines if ITEM.match(ln)]
    # the words around the pictures decide: a picture's alt is not a link, and a link that only
    # wraps a picture (a thumbnail to its full size) is not navigation
    has_img = bool(IMAGE.search(b))
    bare = IMAGE.sub(" ", b) if has_img else b
    cw = words(bare) if has_img else ws
    vis = LINK.sub(r"\1", bare)
    linked = sum(len(m.group(1).strip()) for m in LINK.finditer(bare))
    dens = linked / max(1, len(vis.strip()))
    if (len(lines) >= 2 and len(ws) > 5 and len(items) < 0.6 * len(lines) and dens < 0.5
            and all(ln.startswith(("    ", "\t")) for ln in lines)):
        return "code"              # indented code; a nested menu is indented too, but is items or links
    if (sum(1 for ln in lines if ln.lstrip().startswith("|")) >= 2
            or (len(lines) >= 2 and any(TABLE_RULE.match(ln) for ln in lines[:3]))):
        return "links" if dens >= 0.5 else "table"     # a layout table of links is a menu
    # a menu first, pictures or not: GitHub's "Platform" entry has a picture and a few words, and
    # was a "captioned figure" before this came first
    if items and len(items) >= 0.6 * len(lines) and len(cw) / len(items) <= 7:
        return "links"
    if not has_img and len(lines) >= 4 and sorted(len(words(ln)) for ln in lines)[len(lines) // 2] <= 4:
        return "links"             # a menu without markup, as a browser's innerText gives it
    if dens >= 0.5:
        return "links"
    if has_img:
        return "figure" if len(cw) >= 3 else "image"
    if len(ws) >= PROSE_WORDS and dens < 0.3:
        return "boiler" if BOILER.search(b) and len(ws) < BOILER_WORDS else "prose"
    return "short"


def crumbs_outside(content, page):
    """True when every block of page.md the text lacks is a crumb - under PROSE_WORDS words, a banner, a heading, a
    marker or a picture: the page holds nothing more of the text's kind, however few its words beside its menus. The
    Bank of Russia's decision is 70 words, page.md's other 390 a search box, phone numbers, tabs and links.
    Measured on the 183 `ok` reads saved with `maybe a fragment`: it clears 27 that are not paywalled -
    Wikipedia's and Wiktionary's short entries, a GitHub issue, two of the bank's decisions -, each whole by hand, and
    none whose page holds more (a forum thread whose replies page.md has is one block of 1 076 words)."""
    if not (content or "").strip() or not (page or "").strip() or len(page) > MAX_PAGE:
        return False
    have = set(runs(words(content)))
    for b in blocks(page):
        ws = words(b)
        if len(ws) < PROSE_WORDS:
            continue
        rs = runs(ws)
        if sum(1 for r in rs if r in have) / len(rs) >= 0.5:
            continue                           # in the text
        k = kind(b, ws)
        if k == "links" and len(ws) < MENU_WORDS:
            continue                           # a menu: OPEC's "General Information, Award for Journalism ..." (26 words)
        if k not in ("boiler", "heading", "marker", "image"):
            return False
    return True


FENCE = re.compile(r"(```|~~~)")
_PRE_OPEN = re.compile(r"(?i)<pre\b[^>]*>")
_PRE_CLOSE = re.compile(r"(?i)</pre\s*>")
_BR = re.compile(r"(?i)<br\s*/?>")


def _untagged(h):
    """`h` with its comments and tags out, as `(?s)<!--.*?-->|<[^>]+>` took them, in one scan: the pattern's lazy group
    ran to the end for every `<!--` never closed (tabs.strip_tags does the same with its
    raw elements). A comment goes to the first `-->` after it; one never closed is a tag alone, to its first `>`, as
    the pattern had it. The `-->`s and the `>`s are listed once, and a pointer into each only moves on."""
    if "<" not in h:
        return h
    gts = [m.start() for m in re.finditer(">", h)]
    ends = [m.start() for m in re.finditer("-->", h)]
    gi = ei = pos = 0
    out = []
    for m in re.finditer("<", h):
        p = m.start()
        if p < pos:
            continue                                    # inside what was just taken out
        to = None
        if h.startswith("<!--", p):
            while ei < len(ends) and ends[ei] < p + 4:
                ei += 1
            to = ends[ei] + 3 if ei < len(ends) else None
        if to is None:
            while gi < len(gts) and gts[gi] <= p:
                gi += 1
            to = gts[gi] + 1 if gi < len(gts) and gts[gi] > p + 1 else None
        if to is None:
            continue
        out.append(h[pos:p])
        pos = to
    return "".join(out) + h[pos:]


def _pres(html):
    """Each <pre>'s inside: from its tag to the first </pre> after it, the next one looked for past that - the openings
    and the closings found in one pass each and paired. A pattern of the two looked for a </pre> to the page's end from
    every <pre> never closed: 2 000 such in 94 KB took 0.65 s, MAX_HTML's 3 MB minutes."""
    closes = [(m.start(), m.end()) for m in _PRE_CLOSE.finditer(html)]
    k, at = 0, 0
    for m in _PRE_OPEN.finditer(html):
        if m.start() < at:
            continue                        # inside the last one's block, as the pattern took it
        while k < len(closes) and closes[k][0] < m.end():
            k += 1
        if k == len(closes):
            return
        yield html[m.end():closes[k][0]]
        at = closes[k][1]


def pre_texts(html):
    """The page's <pre> blocks as a browser shows them: their lines, the tags inside out (a highlighter's spans), a <br> a
    line's end, the entities read, the blank lines around taken off."""
    out = []
    for inside in _pres(html or ""):
        t = unescape(_untagged(_BR.sub("\n", inside)))
        lines = [ln.rstrip() for ln in t.replace("\r\n", "\n").replace("\r", "\n").replace("\xa0", " ").split("\n")]
        said = [n for n, ln in enumerate(lines) if ln]
        if said:
            out.append(lines[said[0]:said[-1] + 1])      # (one taken off the front at a time: 100 s for 500 000 empty lines)
    return out


def _flat(lines):
    """A code block's lines with no whitespace of their own: what an extractor that flattens them still has."""
    return tuple(" ".join(ln.split()) for ln in lines if ln.strip())


def code_lines(content, html):
    """The text's code as the page's <pre> has it, where the page holds the block whole. trafilatura 2.0 - the newest a
    Python 3.9 installs - takes every code line's leading spaces away and folds the spaces inside it ("#   VendorName"
    came as "# VendorName"), trafilatura makes a <pre> with no <code> one line of prose (2.0 on any page, 2.2 on runoob's),
    and defuddle takes the first line's indent away (git's ASCII diagrams) and writes a tab as four spaces (Go, bash).
    A fenced block whose lines are a <pre>'s, whitespace aside, takes the <pre>'s lines; a paragraph
    whose words, in their order and with nothing else, are those of a <pre> of two lines or more becomes that <pre>,
    fenced. Two blocks of the page that differ in their whitespace alone (PEP 8's two ways to close a list) leave
    nothing to choose by: such a block stays as the extractor wrote it. Returns (text, blocks changed)."""
    if not (content or "").strip() or "<pre" not in (html or "").lower():
        return content, 0
    by_lines, by_text = {}, {}
    # the page's own HTML, never page.md's fences: html2text puts a <pre> inside a list more than 4 spaces in
    for p in pre_texts(html):
        f = _flat(p)
        if len(f) >= 2:
            by_lines.setdefault(f, set()).add(tuple(p))
            by_text.setdefault(" ".join(f), set()).add(tuple(p))
    if not by_lines:
        return content, 0
    out, pos, n = [], 0, 0
    for a, b in spans(content):
        block = content[a:b]
        lines = block.split("\n")
        new = None
        if FENCE.match(lines[0]) and len(lines) >= 3 and FENCE.match(lines[-1].strip()):
            # a fence at the line's start only: one inside a list item stands for the list's indent as well
            inner = lines[1:-1]
            ps = by_lines.get(_flat(inner)) or ()
            if len(ps) == 1 and tuple(ln.rstrip() for ln in inner) not in ps:
                new = "\n".join([lines[0]] + list(next(iter(ps))) + [lines[-1]])
        elif not all(ln.startswith(("    ", "\t")) for ln in lines if ln.strip()):
            # the whole block, word for word (a pre's first line may read as a heading: "# a comment"); an indented
            # code block, html2text's own form, is code already
            ps = by_text.get(" ".join(block.split())) or ()
            if len(ps) == 1:
                new = "\n".join(["```"] + list(next(iter(ps))) + ["```"])
        if new is not None:
            out += [content[pos:a], new]
            pos = b
            n += 1
    if not n:
        return content, 0
    out.append(content[pos:])
    return "".join(out), n


def _level(b):
    s = b.lstrip()
    return len(s) - len(s.lstrip("#"))


def empty_headings(content):
    """The words of each heading of the text that has nothing under it: the next block with words is a heading of its
    level or above, or there is none (a price card's `## Dirt` whose `1GB RAM` and `$3.99/Monthly` the extractor
    dropped). A picture between them does not count, a deeper heading does: it is the heading's own part."""
    bs = [(b, words(b)) for b in blocks(content)]
    bs = [(b, ws, kind(b, ws)) for b, ws in bs if ws]
    out = []
    for n, (b, ws, k) in enumerate(bs):
        if k == "heading":
            nxt = bs[n + 1] if n + 1 < len(bs) else None
            if nxt is None or (nxt[2] == "heading" and _level(nxt[0]) <= _level(b)):
                out.append(tuple(ws))
    return out


def restore(content, page, base="", out=(), keep=(), ends=False):
    """The text with the dropped blocks of page.md back in place, and the numbers for the manifest:
    {"restored": blocks put back, "restored_bytes": their size, "pictures": pictures put back,
    "outside": bytes still only in page.md}. A text that already holds every block comes back
    unchanged.

    Pictures follow their blocks: a picture block between shown blocks goes back
    where it stood, and a picture the extractor took out of a paragraph it kept goes back right
    after that paragraph. A picture next to a menu or a footer stays out with it. `base` resolves
    page.md's relative addresses, so the same picture is recognised in both files. `out` are texts
    that stay in page.md alone (a hidden tab panel too long for the text): a block of theirs is not
    put back. `keep` are texts that are the page's content whatever their blocks look like (a list of
    files in a collapsed section, tabs.py): a block of theirs the text lacks goes back, a list of links too.
    `ends`: the text ends the page's own part (a paywalled page), so nothing past its last block goes back."""
    info = {"restored": 0, "restored_bytes": 0, "pictures": 0, "outside": 0}
    if not (content or "").strip() or not (page or "").strip() or len(page) > MAX_PAGE:
        return content, info
    if "\n" in page.strip() and "\n\n" not in page.strip():
        return content, info               # the tag stripper's page.md (no html2text here): lines, no blocks to compare
    pb = blocks(page)
    pw = [words(b) for b in pb]
    cw = words(content)
    have = set(runs(cw))
    away = set()
    for t in out or ():
        away.update(runs(words(t)))
    short = set()
    for n in range(1, K):
        short.update(" ".join(cw[i:i + n]) for i in range(len(cw) - n + 1))
    kinds = [kind(b, ws) for b, ws in zip(pb, pw)]
    shown_pics = {pictures.resolve(src, base) for _a, _b, _alt, src in pictures.links(content)}
    pics = [[(alt, src, pictures.resolve(src, base)) for _a, _b, alt, src in pictures.links(b)] for b in pb]
    kept = []
    for i, ws in enumerate(pw):
        if kinds[i] == "image":                # a picture block is in the text when its pictures are
            kept.append(all(url in shown_pics for _alt, _src, url in pics[i]))
        elif not ws:
            kept.append(None)                  # a rule: nothing to compare
        elif len(ws) < K:
            kept.append(" ".join(ws) in short)
        else:
            rs = runs(ws)
            kept.append(sum(1 for r in rs if r in have) / len(rs) >= 0.5)

    def stays(i):
        rs = runs(pw[i]) if away else []
        return bool(rs) and sum(1 for r in rs if r in away) / len(rs) >= 0.5

    own = [" %s " % " ".join(words(t)) for t in keep or ()]

    def kept_back(i):
        # a block of a text that is the page's content however it looks: all its words, in their order, are there
        return bool(pw[i]) and any(" %s " % " ".join(pw[i]) in t for t in own)

    back, seen = [False] * len(pb), set()
    for i, k in enumerate(kinds):
        if kept[i] is False and (k in BACK or (own and k not in ("heading", "marker") and kept_back(i))):
            if stays(i):
                continue                       # a block of a text that stays in page.md
            key = " ".join(pw[i])
            if key not in seen:                # a paragraph the page repeats goes back once
                seen.add(key)
                back[i] = True
    # a price card's lines: a heading the text keeps with nothing under it takes back the short lines of its section in
    # page.md that hold a figure ("1GB RAM", "$3.99$1.59/Monthly", "AMD64") - on a page with two such headings or more,
    # a grid of cards; one alone was a teaser's or a widget's ("Chiedilo al Sole": "generate da 24Ore AI"). Each card
    # keeps its own copy of a line they share. On 1 611 saved pages: Shockbyte's plans, HashiCorp's downloads and a
    # W3C example form, nothing of a menu or a footer
    def figure(j):
        return kept[j] is False and kinds[j] == "short" and any(c.isdigit() for w in pw[j] for c in w)

    heads = empty_headings(content) if sum(1 for j in range(len(pb)) if figure(j)) >= CARDS_MIN else []
    if len(heads) >= CARDS_MIN:
        cards = []
        for i, k in enumerate(kinds):
            if k != "heading" or tuple(pw[i]) not in heads:
                continue
            heads.remove(tuple(pw[i]))
            j, figs = i + 1, []
            while j < len(pb) and kinds[j] != "heading":
                if figure(j) and not stays(j):
                    figs.append(j)
                j += 1
            if figs:
                cards.append(figs)
        if len(cards) >= CARDS_MIN:
            for figs in cards:
                for j in figs:
                    back[j] = True
    for i in range(len(pb)):                   # a marker goes with the text beside it, kept or put back
        if kept[i] is False and kinds[i] == "marker":
            own = i + 1
            while own < len(pb) and kept[own] is None:
                own += 1
            if own < len(pb) and kinds[own] != "marker" and stays(own):
                # the marker of a text that stays in page.md (a hidden panel too long for the text) stays with it:
                # the text's own marker says where it is, and this one came back beside a neighbour's text with
                # nothing under it
                continue
            near = []
            for step in (1, -1):
                j = i + step
                while 0 <= j < len(pb) and (kinds[j] == "marker" or kept[j] is None):
                    j += step
                if 0 <= j < len(pb):
                    near.append(j)
            back[i] = any(back[j] or (kept[j] and len(pw[j]) >= K) for j in near)
    for i in range(len(pb) - 1, -1, -1):       # backwards: an h2 above an h3 above a paragraph
        if kept[i] is False and kinds[i] == "heading":
            j = i + 1
            while j < len(pb) and (kept[j] is None or kinds[j] == "image"):
                j += 1
            back[i] = j < len(pb) and back[j]

    def shown(j):
        # a fragment of a few words counts as kept whenever its words occur anywhere in the text
        # ("Search"), so only a block of real length vouches for the picture next to it
        return j is not None and bool(back[j] or (kept[j] and len(pw[j]) >= K))

    def text_near(i, step):
        # the nearest block of text: pictures and rules in between are skipped, and so are
        # fragments - but not a menu, however short: that is where the shown text ends
        # (Wikipedia's logo sits between two menus and a "Search" link)
        j = i + step
        while 0 <= j < len(pb) and (kinds[j] == "image" or kept[j] is None
                                     or (len(pw[j]) < K and kinds[j] != "links")):
            j += step
        return j if 0 <= j < len(pb) else None

    placed = set(shown_pics)
    for i in range(len(pb)):
        if back[i]:
            placed.update(url for _alt, _src, url in pics[i])
    for i in range(len(pb)):                   # a picture block goes back with the text around it
        if kinds[i] == "image" and BOILER.search(" ".join(alt for alt, _s, _u in pics[i])):
            continue                           # "Follow us", "Share", "Subscribe": a banner's icon
        if kinds[i] == "image" and kept[i] is False and (shown(text_near(i, -1)) or shown(text_near(i, 1))):
            new = [url for _alt, _src, url in pics[i] if url not in placed]
            if new:
                back[i] = True
                placed.update(new)
    if ends:
        # a page that says it is paywalled: past the last block the text holds, page.md is the site's - the paywall's
        # prompt, other articles' teasers, the imprint - and none of it goes back; the open part's own standfirst,
        # captions and embeds before or inside the text do (91 paywalled pages)
        last = max([i for i, ws in enumerate(pw) if kept[i] and len(ws) >= K] or [len(pb)])
        for i in range(last + 1, len(pb)):
            back[i] = False
    adds = {}                                  # pictures taken out of a paragraph that stayed
    for i in range(len(pb)):
        if kept[i] and kinds[i] != "image":
            lost = [(alt, src, url) for alt, src, url in pics[i] if url not in placed]
            if lost:
                adds[i] = " ".join("![%s](%s)" % (alt, src) for alt, src, _url in lost)
                placed.update(url for _alt, _src, url in lost)
    info["outside"] = sum(len(pb[i].encode("utf-8")) for i in range(len(pb)) if kept[i] is False and not back[i])
    if not any(back) and not adds:
        return content, info

    # which kept block of page.md each block of the text came from: most shared runs, and of
    # equals the first one at or after the last match (repeated sentences stay in order). Whole
    # sentences may stand in several blocks, as in the notes under three tables of one article: one that
    # another block of the text holds with more, by the same runs, is not taken over (the third table's
    # notes took the first one's, and the second table came back under the third's caption). The next
    # best is then looked for further on, a block mostly shared; with none the text's says no place
    index = {}
    for i, ws in enumerate(pw):
        if kept[i] and kinds[i] != "image":
            for r in set(runs(ws)):
                index.setdefault(r, []).append(i)
    cspans = spans(content)
    last_of, held, taken, pic_in, last = {}, {}, {}, {}, 0
    said = []                                  # each block's words
    for c, (a, b) in enumerate(cspans):
        for _a, _b, _alt, src in pictures.links(content[a:b]):
            pic_in.setdefault(pictures.resolve(src, base), []).append(c)
        said.append(words(content[a:b]))
        rs, shared = set(runs(said[c])), {}
        for r in rs:
            hits = index.get(r)
            if hits and len(hits) <= 20:       # a phrase on every card says nothing about where
                for i in hits:
                    shared.setdefault(i, []).append(r)
        pick = None
        for n, i in enumerate(sorted(shared, key=lambda i: (-len(shared[i]), i < last, i))):
            mine = len(shared[i])
            if n and (i < last or 2 * mine < min(len(rs), len(pw[i]) - K + 1)):
                continue
            if mine >= held.get(i, 0) or 2 * sum(1 for r in shared[i] if r not in taken[i]) >= mine:
                pick = i
                break
            if not n and i == last:            # the block the last one came from may go on (two notes of one book)
                pick = i
        if pick is not None:
            last_of[pick] = c                  # the last block of the text that came from it
            held[pick] = max(held.get(pick, 0), len(shared[pick]))
            taken.setdefault(pick, set()).update(shared[pick])
            last = pick

    # a kept picture is an anchor too (a table between its picture and its caption went before both): one that stands
    # once in either file, and in the text between the blocks it stands between in page.md - a lead picture may be moved
    times = {}
    for ps in pics:
        for _alt, _src, url in ps:
            times[url] = times.get(url, 0) + 1
    shown_at, nxt = {}, len(cspans)
    for i in range(len(pb) - 1, -1, -1):
        if i in last_of:
            nxt = last_of[i]
        elif kept[i] and kinds[i] == "image":
            at = max([(pic_in[url][0], alt) for alt, _src, url in pics[i]
                      if times[url] == 1 and len(pic_in.get(url) or ()) == 1] or [(nxt, "")])
            c = at[0] + 1
            if c < nxt and c < len(cspans) and words(at[1]) == said[c] != []:
                at = (c, "")                   # its caption, which page.md has as its alt alone
            if at[0] < nxt:
                shown_at[i] = at[0]
    prv = -1
    for i in range(len(pb)):
        if i in last_of:
            prv = last_of[i]
        elif i in shown_at and shown_at[i] >= prv:
            prv = last_of[i] = shown_at[i]

    after, prev = {}, None
    for i in range(len(pb)):
        if kept[i] and i in last_of:
            prev = i
            if i in adds:
                after.setdefault(last_of[i], []).append(adds[i])
                info["pictures"] += adds[i].count("![")
        elif back[i]:
            after.setdefault(last_of[prev] if prev is not None else -1, []).append(pb[i])
            info["restored"] += 1
            info["restored_bytes"] += len(pb[i].encode("utf-8"))
            info["pictures"] += len(pics[i])
    out, pos = [], 0
    if -1 in after and cspans:
        a = cspans[0][0]
        out += [content[:a], "\n\n".join(after[-1]), "\n\n"]
        pos = a
    for c, (a, b) in enumerate(cspans):
        if c in after:
            out += [content[pos:b], "\n\n", "\n\n".join(after[c])]
            pos = b
    out.append(content[pos:])
    return "".join(out), info
