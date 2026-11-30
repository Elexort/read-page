"""The site's chrome at the start of a text: the blocks a page's HTML holds only in its menus, banners, site search,
dialogs or templates go, when they stand before the text's first block of the page's own.

    import sitechrome; text, info = sitechrome.lead(text, html, base)     # info: blocks, bytes, words taken out

An extractor keeps a `<template>`'s "{{ message }}" (trafilatura, GitHub's), and the block rule puts back a block of
page.md the text lacks, a site search's hint of thirty words among them (statistik.at), the Bank of Russia's search
box, a Wikipedia table of contents: such blocks stood first, before the page's own words (KNOWN-ISSUES 337).

The chrome is plain site chrome: a nav, an aside, a form, a search, banner or contentinfo region outside the page's
article or main; a header or footer that no article, aside, main, nav or section holds; a site's notice outside
them - a short notice about the visitor's browser in a banner's box that holds no page title, before the page's
first heading (KNOWN-ISSUES 423); a dialog or a template anywhere - unless it holds a third of the text (a form around the whole
page, a header around the article), or is a header or banner that holds the h1 (an article's header, its
standfirst in it) or a template the browser shows (a declarative shadow root). Nothing is the chrome for being
hidden: a collapsed section, an inactive tab, a select, an element with the `hidden` attribute are the page's (the
maintainer's principle, 2026-11-30).
A block is the chrome's when its words are there and not in the rest of the page: a page's title in its header and
in its h1 is the page's; a picture is the chrome's when the chrome alone shows it. Only the text's first blocks go, up
to the first that is not the chrome's (a tab's marker is the skill's own: it stops there), and never so much that
less is left than went. On 1 580 saved pages (a walls corpus of 1 345, the tabs corpus, the offline corpus, the bench)
86 texts lost 125 blocks this way, each a menu, a logo, a login link, a notice, a search hint or a table of contents
by hand; no page lost its first paragraph, and no status or fragment decision changed (the words taken out still
count for the fragment line: readpage adds them). 0.01 s a page, 0.25 s at most (a 1.8 MB page), the parse of the
HTML most of it. Standard library only.
"""
import re

import blockrule
import pictures
import tabs

MAINISH = ("article", "main")
SECTIONING = ("article", "aside", "main", "nav", "section")
OUT_ROLES = ("navigation", "complementary", "search", "banner", "contentinfo")
# A region's label makes no chrome: a region labelled Alert (NIH's "NIH Websites Are Changing" on PMC) took no measured
# page - the .gov banner before it stops the trim - and the label took a status page's incidents (Notifications, then
# Alerts) and a course's announcements and notice (the merge reviews of 0.5.3, M1 and M2). A bare live region (role
# alert or status) is none either: a weather page's warning is its own (the critical review).
# A site's notice about the visitor's browser, no part of any article: nature.com's "grade C" banner ("You are using a
# browser version with limited support for CSS"), GOG's "you're using an outdated browser" (STRESS-FINDINGS 31, 44;
# KNOWN-ISSUES 423). Its element is chrome by its words, and only before the page's first heading: a help article's
# step "update your browser" after its title is the article's (the critical review). It is a banner's box, never a
# paragraph of the page's flow: a news story's lede "Microsoft ends support for its outdated browser" went (the merge
# review of 0.5.3, M1) - a role, a class or id, or a close control says it is one (nature's `c-grade-c-banner`, GOG's
# `old-browser`) - and a box that holds the page's <title> is the page's own: a story's title and lede in a
# `hero-banner` went (the merge review 2, M2). A notice addresses the visitor: its sentence says "you", "your", "this
# browser" or bids them upgrade (_ADDRESS) - on 1 599 saved pages all 12 sentences of the kind do, PyPI's, GOG's, VK's,
# Microsoft Learn's -, while a story says "its browser": a hero under an SEO title, the site's name or one word went
# (the merge review 3, M2). A close control's label begins with its word: a link "... moves to close the book on its
# outdated browser" made a story's intro a banner
BROWSER_WORDS = 80             # a notice is a sentence or two; an article about browsers runs longer, or holds the h1
BANNER_ROLES = ("alert", "alertdialog", "status", "banner")
BANNER_MARK = re.compile(r"(?i)banner|notice|alert|warn|browser|outdated|upgrade|unsupported")
_CLOSE = re.compile(r"(?i)^\s*(?:close|dismiss)\b|^\s*[x×✕✖]\s*$")
_CLOSE_CLASS = re.compile(r"(?i)(?:^|[-_])(?:close|dismiss)(?:$|[-_])")
_ADDRESS = re.compile(
    r"(?i)\b(?:you|your|you're|you've|yours|yourself)\b|\bthis\s+(?:web\s+)?browser\b"
    r"|^\W*(?:please\s+)?(?:upgrade|update|switch|use|download|install|try)\b"
    r"|\b(?:ihr\w*|bitte)\b|(?-i:\bSie\b)|\b(?:vous|votre|vos|veuillez)\b|\b(?:tu|su|usted|actualice|actualiza)\b"
    r"|\b(?:вы|ваш\w*|вас|вам)\b|\b\w+(?:ите|йте)\b")
_SENTENCE_END = re.compile(r"[.!?。]")
BROWSER_NOTICE = re.compile(
    r"(?i)browser version with limited support|(?:outdated|out[- ]of[- ]date|unsupported|obsolete)\s+(?:web\s+)?browser"
    r"|browser\s+(?:version\s+)?(?:is\s+)?(?:outdated|out of date|too old|not (?:fully )?supported|no longer supported)"
    r"|(?:upgrade|update)\s+(?:to\s+)?(?:your|a newer|a modern|a more up[- ]to[- ]date)\s+(?:web\s+)?browser"
    r"|(?:more\s+)?up[- ]to[- ]date\s+browser|veraltete[nr]?\s+browser|browser\s+wird\s+nicht\s+(?:mehr\s+)?unterst"
    r"|navigateur\s+(?:obsol|n'est pas|non pris)|navegador\s+(?:desactualizado|obsoleto|no es compatible)"
    r"|устаревш\w*\s+браузер|браузер\s+устарел|обновите\s+(?:\w+\s+)?браузер")
_BROWSER_WORD = re.compile(r"(?i)browser|navigateur|navegador|браузер")


def _banner(src, el):
    """The element is a banner by its role, its class or id (BANNER_MARK), or a close control in it: a button or link
    whose label, title or words begin with close or dismiss, or are a lone x, or a class of its that is close or
    dismiss (`btn-close`)."""
    if el.get("role").lower() in BANNER_ROLES or BANNER_MARK.search(el.get("class") + " " + el.get("id")):
        return True
    for k in tabs._descendants(el):
        if k.tag in ("button", "a") or k.get("role").lower() == "button":
            said = (k.get("aria-label"), k.get("title"), tabs._text(src, k) if k.end is not None else "")
            if any(_CLOSE.search(s) for s in said) or any(_CLOSE_CLASS.search(c) for c in k.get("class").split()):
                return True
    return False


def _addressed(t):
    """A sentence of `t` that BROWSER_NOTICE matches addresses the visitor (_ADDRESS)."""
    for m in BROWSER_NOTICE.finditer(t):
        a = max((e.end() for e in _SENTENCE_END.finditer(t, 0, m.start())), default=0)
        e = _SENTENCE_END.search(t, m.end())
        if _ADDRESS.search(t[a:e.end() if e else len(t)].strip()):
            return True
    return False


_TITLE_PARTS = re.compile(r"\s+(?:[|·:~/–—]|-{1,2})\s+")


TITLE_SOURCE = 1000            # a <title> whose source runs longer is no headline to match (the merge review 3, M3)


def _title_part(src, tree):
    """The page's own title as a box may hold it, lowered: the <title>'s longest part - a site's name after " | " or
    " - " left out - when it has two words or more, else "". A <title> whose source runs over TITLE_SOURCE characters
    is none: one of 32 000 unclosed <template>s was read whole on every page."""
    el = next((el for el in tree.els if el.tag == "title" and el.end is not None), None)
    t = tabs._text(src, el) if el is not None and el.end - el.open_end <= TITLE_SOURCE else ""
    best = max(_TITLE_PARTS.split(t), key=len) if t else ""
    return best.lower() if len(best.split()) >= 2 else ""


def _browser_notice(src, el, titled_paths=(), first_heading=None, title=""):
    """The element is a short notice about the visitor's browser (BROWSER_NOTICE), its own text and nothing else, that
    addresses the visitor (_addressed) - not a heading or a paragraph, not inside an element that holds the page's h1 (a
    post about outdated browsers is the page's own), not holding the page's title (_title_part: a story's hero), a
    banner by its role, class or close control (_banner), and ended before the page's first heading: a page with no
    heading has none."""
    if el.end is None or el.end - el.start > 6000 or el.tag in ("html", "head", "body", "main", "article", "p") or (
            re.match(r"h[1-6]$", el.tag)) or first_heading is None or el.end > first_heading:
        return False
    p = el.parent
    while p is not None and p.tag not in ("html", "body", "#root"):
        if id(p) in titled_paths:
            return False
        p = p.parent
    if not _BROWSER_WORD.search(src[el.start:el.end]):
        return False
    t = tabs._text(src, el)
    if title and title in t.lower():
        return False
    return len(t.split()) <= BROWSER_WORDS and _addressed(t) and _banner(src, el)
WRAP = 0.3                     # a region holding this share of the text's runs is around it, not beside it
MAX_HTML = tabs.MAX_HTML       # as the extractors: above it nothing is parsed
# a region's text as a reader sees it, a template's included (tabs._text drops what a <template> holds): its tags go
# in one scan, tabs.strip_tags with <script> and <style> its raw elements
_IMG_SRC = re.compile(r"""(?is)<img\b[^>]*?\ssrc\s*=\s*["']([^"']+)""")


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

    titled_paths = set()                        # every element that holds an h1: a notice inside one is the page's
    for h in tree.els:
        if h.tag == "h1":
            p = h.parent
            while p is not None and id(p) not in titled_paths:
                titled_paths.add(id(p))
                p = p.parent
    first_heading = min((h.start for h in tree.els if re.match(r"h[1-6]$", h.tag)), default=None)
    title = _title_part(src, tree)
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
               or (not in_main and _browser_notice(src, el, titled_paths, first_heading, title) and not titled(el))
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
        for m in _IMG_SRC.finditer(src):
            url = pictures.resolve(tabs.unescape(m.group(1)), base)
            (self.chrome_pics if any(a <= m.start() < b for a, b in spans) else self.rest_pics).add(url)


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
