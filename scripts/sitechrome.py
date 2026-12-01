"""The site's chrome at the start of a text: the blocks a page's HTML holds only in its menus, banners, site search,
dialogs or templates go, when they stand before the text's first block of the page's own.

    import sitechrome; text, info = sitechrome.lead(text, html, base)     # info: blocks, bytes, words taken out

An extractor keeps a `<template>`'s "{{ message }}" (trafilatura, GitHub's), and the block rule puts back a block of
page.md the text lacks, a site search's hint of thirty words among them (statistik.at), the Bank of Russia's search
box, a Wikipedia table of contents: such blocks stood first, before the page's own words (KNOWN-ISSUES 337).

The chrome is plain site chrome: a nav, an aside, a form, a search, banner or contentinfo region outside the page's
article or main; a header or footer that no article, aside, main, nav or section holds; a dialog or a template
anywhere - unless it holds a third of the text (a form around the whole page, a header around the article), or is a
header or banner that holds the h1 (an article's header, its standfirst in it) or a template the browser shows (a
declarative shadow root). Nothing is the chrome for being hidden: a collapsed section, an inactive tab, a select, an
element with the `hidden` attribute are the page's (the maintainer's principle, 2026-11-30). A site's notice is none
either: a region labelled Alert, a notice about the visitor's browser stay (KNOWN-ISSUES 423, by design).
A block is the chrome's when its words are there and not in the rest of the page: a page's title in its header and
in its h1 is the page's; a picture is the chrome's when the chrome alone shows it. Only the text's first blocks go, up
to the first that is not the chrome's (a tab's marker is the skill's own: it stops there), and never so much that
less is left than went. On 1 580 saved pages (a walls corpus of 1 345, the tabs corpus, the offline corpus, the bench)
86 texts lost 125 blocks this way, each a menu, a logo, a login link, a notice, a search hint or a table of contents
by hand; no page lost its first paragraph, and no status or fragment decision changed (the words taken out still
count for the fragment line: readpage adds them). 0.01 s a page, 0.25 s at most (a 1.8 MB page), the parse of the
HTML most of it. Standard library only.
"""
import bisect
import re

import blockrule
import pictures
import tabs

MAINISH = ("article", "main")
SECTIONING = ("article", "aside", "main", "nav", "section")
OUT_ROLES = ("navigation", "complementary", "search", "banner", "contentinfo")
# A site's notice is no kind of chrome (KNOWN-ISSUES 423, by design). A region's label took no measured page - PMC's
# region labelled Alert stands after the .gov banner, which stops the trim - and took a status page's incidents and
# a course's notice; a notice about the visitor's browser took GOG's banner alone on 1 599 saved texts, while three
# rounds of review found it taking a story's own lede (a lede about "its outdated browser", a hero under an SEO
# title, a Spanish "su navegador"). The maintainer's call (2026-11-30): one or two sites' chrome is not trimmed -
# showing it beats losing the page's own words. A bare live region (role alert or status) is the page's too.
WRAP = 0.3                     # a region holding this share of the text's runs is around it, not beside it
MAX_HTML = tabs.MAX_HTML       # as the extractors: above it nothing is parsed
# a region's text as a reader sees it, a template's included (tabs._text drops what a <template> holds): its tags go
# in one scan, tabs.strip_tags with <script> and <style> its raw elements
_IMG_HEAD = re.compile(r"(?i)<img\b")
_SRC_AT = re.compile(r"(?is)\ssrc\s*=\s*[\"']")
_QUOTE = re.compile(r"[\"']")


def img_srcs(src):
    """(start, address) of each picture's src, as `<img\\b[^>]*?\\ssrc\\s*=\\s*["']([^"']+)` found them - in one pass:
    its lazy group looked to the page's end from every `<img` with no `>` after it (KNOWN-ISSUES 450). A tag's first
    ` src=` before its `>` whose value is not empty is the one, the address to the next quote of either kind."""
    attrs = [m.span() for m in _SRC_AT.finditer(src)]
    if not attrs:
        return
    starts, good = [a for a, _b in attrs], [len(attrs)] * (len(attrs) + 1)
    for k in range(len(attrs) - 1, -1, -1):                    # the next src with a value, from each
        b = attrs[k][1]
        good[k] = k if b < len(src) and src[b] not in "\"'" else good[k + 1]
    gts, pos = tabs.NextAt(src, ">"), 0
    for m in _IMG_HEAD.finditer(src):
        if m.start() < pos:
            continue                                          # inside the last address
        gt = gts(m.end())
        k = good[bisect.bisect_left(starts, m.end())]
        if k < len(attrs) and attrs[k][0] < (gt[0] if gt else len(src)):
            q = _QUOTE.search(src, attrs[k][1])
            pos = q.start() if q else len(src)
            yield m.start(), src[attrs[k][1]:pos]


def _regions(tree, src, text_runs):
    """The outermost elements that are the site's chrome, in the page's order."""
    out = []

    def around(el):
        if not text_runs or el.end - el.start < WRAP * len(text_runs):
            return False                        # fewer characters than the runs it would need (a character a word, CJK's)
        rs = set(blockrule.runs(blockrule.words(tabs._text(src, el))))
        return len(rs & text_runs) >= WRAP * len(text_runs)

    def titled(el):
        # a header holding the h1 is the article's or the page's, standfirst and all, wherever it stands
        return any(k.tag == "h1" for k in tabs._descendants(el))

    todo = [(k, False, False) for k in reversed(tree.root.kids)]
    while todo:
        el, in_main, in_section = todo.pop()
        tag, role = el.tag, el.get("role").lower()
        # nothing is the chrome for being hidden - a collapsed section, an inactive tab, a select are the page's (the
        # maintainer's principle, 2026-11-30): the `hidden` attribute took GitHub's session notice and a gov site's
        # banner, and would take a hidden FAQ answer that stood first (the review of 0.5.3's wave B, M5)
        hit = ((tag == "template" and not el.get("shadowrootmode") and "shadowroot" not in el.attrs)  # a shadow root is shown
               or tag == "dialog" or role in ("dialog", "alertdialog") or el.get("aria-modal").lower() == "true"
               or (not in_main and (tag in ("nav", "aside", "form") or role in OUT_ROLES)
                   and not (role == "banner" and titled(el)))
               or (not in_main and not in_section and tag in ("header", "footer") and not titled(el)))
        if hit and el.end is not None and not around(el):
            out.append(el)
            continue
        inner_main = in_main or tag in MAINISH or role in ("main", "article")
        inner_section = in_section or tag in SECTIONING
        todo.extend((k, inner_main, inner_section) for k in reversed(el.kids))
    return out


def _fold(s):
    return re.sub(r"\s+", " ", tabs.unescape(s)).strip()


class _Page(object):
    """The words of the chrome and of the rest of the page, as words, 5-word runs and plain text; their pictures."""

    def __init__(self, src, regions, base):
        spans = []
        for el in regions:
            if spans and el.start < spans[-1][1]:
                spans[-1] = (spans[-1][0], max(el.end, spans[-1][1]))
            else:
                spans.append((el.start, el.end))
        rest, pos = [], 0
        for a, b in spans:
            rest.append(src[pos:a])
            pos = b
        rest.append(src[pos:])
        self.chrome = " ".join(_fold(tabs.strip_tags(src[a:b], ("script", "style"))) for a, b in spans)
        self.rest = _fold(tabs.strip_tags(" ".join(rest)))
        # a short block's literal is compared without its spaces: a tag stands for a space here, and a heading with a
        # link inside read "bedecktere ( Deutsch )" in the page and "bedecktere (Deutsch)" in its table of contents
        self.chrome_dense, self.rest_dense = re.sub(r"\s+", "", self.chrome), re.sub(r"\s+", "", self.rest)
        cw, rw = blockrule.words(self.chrome), blockrule.words(self.rest)
        self.chrome_runs, self.rest_runs = set(blockrule.runs(cw)), set(blockrule.runs(rw))
        self.chrome_words, self.rest_words = " %s " % " ".join(cw), " %s " % " ".join(rw)
        self.chrome_pics, self.rest_pics = set(), set()
        for at, address in img_srcs(src):
            url = pictures.resolve(tabs.unescape(address), base)
            (self.chrome_pics if any(a <= at < b for a, b in spans) else self.rest_pics).add(url)


def _literal(b):
    """A short block as it reads: a link's text, no pictures, no emphasis, whitespace folded."""
    s = blockrule.LINK.sub(r"\1", blockrule.IMAGE.sub(" ", b))
    s = re.sub(r"^\s*#{1,6}\s+", "", s)
    return re.sub(r"\s+", " ", re.sub(r"\*\*|__|`", "", s)).strip()


def _is_chrome(b, page, base):
    ws = blockrule.words(b)
    if not ws:
        # a picture alone, or a rule: the chrome's when only the chrome shows its pictures
        urls = [pictures.resolve(s, base) for _a, _b, _alt, s in pictures.links(b)]
        return bool(urls) and all(u in page.chrome_pics and u not in page.rest_pics for u in urls)
    if len(ws) < blockrule.K:
        lit = re.sub(r"\s+", "", _literal(b))
        if lit and (lit in page.chrome_dense or lit in page.rest_dense):
            # the words as they stand: "{{ message }}" is a template's, though "message" is a word of the page
            return lit in page.chrome_dense and lit not in page.rest_dense
        j = " %s " % " ".join(ws)
        return j in page.chrome_words and j not in page.rest_words
    rs = blockrule.runs(ws)
    mine = sum(1 for r in rs if r in page.chrome_runs)
    theirs = sum(1 for r in rs if r in page.rest_runs)
    return mine >= 0.5 * len(rs) and theirs < 0.5 * len(rs)


def lead(text, html, base=""):
    """The text without the chrome's blocks before its first block of the page's own: (text, info), info with the
    blocks, bytes and words taken out (none: the text as it came)."""
    info = {"blocks": 0, "bytes": 0, "words": 0}
    if not (text or "").strip() or not (html or "").strip() or len(html) > MAX_HTML:
        return text, info
    tree = tabs._tree(html)
    if tree is None:
        return text, info
    regions = _regions(tree, html, set(blockrule.runs(blockrule.words(text))))
    if not regions:
        return text, info
    page = _Page(html, regions, base)
    spans = blockrule.spans(text)
    n = 0
    while n < len(spans) and _is_chrome(text[spans[n][0]:spans[n][1]], page, base):
        n += 1
    if not n or n == len(spans):
        return text, info                       # nothing first, or nothing but the chrome: the text as it is
    gone, left = text[:spans[n][0]], text[spans[n][0]:]
    gone_words, left_words = len(blockrule.words(gone)), len(blockrule.words(left))
    if left_words < max(blockrule.K, gone_words):
        return text, info                       # more would go than stays: no rule of this kind is that sure
    info.update(blocks=n, bytes=len(gone.encode("utf-8")), words=len(gone.split()))
    return left, info
