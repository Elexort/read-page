"""A site's own data for the pages where the ordinary path fails.

    import siteapi; got = siteapi.read(url, seconds=10)   # (markdown, engine, raw_json) or None

Only where the general path fails in measurements: Stack Exchange and npm answer a reader with a
wall, an extractor takes Hacker News' comments for page furniture, X is a JavaScript shell, PubMed answers a
client that did not run its script with a cookie wall. A discussion (Stack Exchange, Hacker News, X) comes with every
message the service gives, in the one form of threads.py; what did not come is said in the text with its number. PyPI, GitHub, arXiv and Wikipedia read
fine the ordinary way. The APIs belong to the sites themselves (NCBI's E-utilities for PubMed):
no key, no flag, engine `api:NAME`. One service is not its site's own - fxtwitter, which reads X's
posts for whoever asks: OUTSIDE names it, its engine is `reader:fxtwitter`, and the read asks it only
where a public reader may be asked; it learns the number of a public post. Any
failure returns None and the ordinary path reads the page. JSON and XML become Markdown here.
Standard library only.
"""
import gzip
import html
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

import debuglog
import threads

UA = "read-page/0.5 (agent skill)"
PATTERNS = (
    # the network's sites, their metas, Stack Overflow's in other languages; a question's address or an answer's
    ("stackexchange", re.compile(r"^https?://(?:www\.)?((?:[\w-]+\.){1,2}stackexchange\.com|"
                                 r"(?:(?:ru|es|pt|ja)\.)?(?:meta\.)?stackoverflow\.com|stackapps\.com|(?:meta\.)?(?:superuser\.com|"
                                 r"serverfault\.com|askubuntu\.com|mathoverflow\.net))/(questions|q|a)/(\d+)\b", re.I)),
    ("npm", re.compile(r"^https?://(?:www\.)?npmjs\.com/package/((?:@[^/?#]+/)?[^/?#]+)(?:/v/([^/?#]+))?", re.I)),
    ("hn", re.compile(r"^https?://news\.ycombinator\.com/item\?(?:[^#]*&)?id=(\d+)", re.I)),
    ("x", re.compile(r"^https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/(i/web|[^/?#]+)/status(?:es)?/(\d+)", re.I)),
    # the record's page, its old address that NCBI redirects to it (still in many references), the
    # old mobile one (NCBI sends it to PubMed's home page) and a search for one record's number -
    # those three were `blocked` or the home page (2026-11-21)
    ("pubmed", re.compile(r"^https?://(?:(?:www\.)?pubmed\.ncbi\.nlm\.nih\.gov|(?:www\.)?ncbi\.nlm\.nih\.gov/(?:m/)?pubmed)"
                          r"/(\d+)/?(?:[?#].*)?$", re.I)),
    ("pubmed", re.compile(r"^https?://(?:(?:www\.)?pubmed\.ncbi\.nlm\.nih\.gov|(?:www\.)?ncbi\.nlm\.nih\.gov/(?:m/)?pubmed)"
                          r"/?\?(?:[^#]*&)?term=(\d+)(?:&[^#]*)?(?:#.*)?$", re.I)),
)
SE_API = "https://api.stackexchange.com/2.3"
NPM_API = "https://registry.npmjs.org"
# made once by the API's /filters/create, permanent: a question with its body, its answers and every comment, in one request
SE_FILTER = "!.JVKLOvYtON4yuITFA4P6jj1e9231"
HN_SITE = "https://news.ycombinator.com"
HN_API = "https://hacker-news.firebaseio.com/v0"
FX_API = "https://api.fxtwitter.com"
PM_API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
# The adapters whose service is not the site's own, and the service's name: a public reader of one site. Every
# other adapter asks the site's own API. One rule for all of them, whatever the site: the address goes to nobody
# but the site unless public readers may be asked
OUTSIDE = {"x": "fxtwitter"}
HN_BYTES = 64 * 1024 * 1024           # the largest thread, 9 400 comments, is 14 MB (2026-12-29)
HN_WORKERS = 16
PM_AUTHORS = 40


def which(url):
    """The adapter for this address, or None."""
    for name, rx in PATTERNS:
        m = rx.search(url or "")
        if m:
            return name, m
    return None


def engine_of(name):
    """An adapter's engine: `api:NAME` for a site's own API, `reader:SERVICE` for a public service that is not the
    site's (OUTSIDE)."""
    return "reader:" + OUTSIDE[name] if name in OUTSIDE else "api:" + name


class Deadline(float):
    """When an adapter has to be done: a moment (time.time()). A long thread comes in parts: once its first part is
    here, begun() moves the end to `last`, and `so_far` makes the answer of what had come by then. `cut` is the
    adapter's word that a part of the thread was asked for and did not come, `whole` that all of it is here, though its
    text is still being made."""

    def __new__(cls, first, last):
        d = float.__new__(cls, first)
        d.end, d.last, d.so_far, d.cut, d.whole = first, max(first, last), None, False, False
        return d

    def begun(self, so_far):
        self.so_far, self.end = so_far, self.last


def read(url, seconds=10, longest=0, told=None):
    """(markdown, engine, raw_json) from the site's API, or None when there is no adapter for the
    address or it failed in `seconds` - then the ordinary path reads the page. A thread that has begun to come by then
    has `longest` seconds in all; what had come is the answer, and `told["partial"]` says that a part did not come. The caller
    decides whether an adapter of OUTSIDE may be asked at all."""
    hit = which(url)
    if not hit:
        return None
    name, m = hit
    box, start = {}, time.time()
    deadline = Deadline(start + seconds, start + longest)

    def run():
        try:
            box["v"] = ADAPTERS[name](m, deadline)
        except Exception as e:                                 # noqa: BLE001
            debuglog.exc("site API: " + name, e)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    while t.is_alive() and time.time() < deadline.end:         # the end may move while this waits
        t.join(max(0.01, deadline.end - time.time()))
    got = box.get("v")
    if not got and deadline.so_far:
        try:
            got = deadline.so_far()
        except Exception as e:                                 # noqa: BLE001
            debuglog.exc("site API: %s, in part" % name, e)
        deadline.cut = deadline.cut or not deadline.whole
    if got and deadline.cut and told is not None:
        told["partial"] = True
    if not got or not (got[0] or "").strip():
        return None
    return got[0], engine_of(name), got[1]


class OwnHost(urllib.request.HTTPRedirectHandler):
    """A service that is asked with a key, or that alone may answer, redirects within its own host or not at all:
    urllib copies every header to wherever a redirect points, `Authorization` and `x-api-key` too, https or not."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        a, b = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        upgraded = (a.scheme, b.scheme) == ("http", "https")
        if a.hostname != b.hostname or not (upgraded or (a.scheme, a.port) == (b.scheme, b.port)):
            raise urllib.error.HTTPError(newurl, code, "a redirect off the service's own host is refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def get_json(url, deadline, headers=None):
    left = max(1.0, deadline - time.time())
    req = urllib.request.Request(url, headers=dict({"User-Agent": UA, "Accept": "application/json",
                                                    "Accept-Encoding": "gzip"}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=left) as r:
        body = r.read()
        if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
            body = gzip.decompress(body)
    return json.loads(body.decode("utf-8", "replace")), body.decode("utf-8", "replace")


def md(fragment):
    """An HTML fragment (a post, a comment) as Markdown: html2text when installed, as page.md's (engines.html2text_md:
    the post's own letters, an `&oacute;` no "o"), else a strip."""
    try:
        from engines import html2text_md
        return html2text_md(fragment or "").strip("\n").rstrip()   # the first line may be code, with its indent
    except Exception:                                          # noqa: BLE001
        t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</pre>", "\n", (fragment or "").replace("<p>", "\n\n"))
        # a link keeps its address: Hacker News writes a long one cut, "https://example.org/a-pag..."
        t = re.sub(r"""(?i)<a\s[^<>]{0,300}?href="([^"<>]*)"[^<>]*>([^<]*)</a>""",
                   lambda a: a.group(2) if a.group(1) == a.group(2) else "[%s](%s)" % (a.group(2), a.group(1)), t)
        t = re.sub(r"(?i)<li[^>]*>", "- ", t)
        t = re.sub(r"<[^>]+>", "", t)
        return html.unescape(re.sub(r"\n{3,}", "\n\n", t)).strip()


def day(ts):
    try:
        return time.strftime("%Y-%m-%d", time.gmtime(int(ts)))
    except (TypeError, ValueError):
        return ""


def _address_names(s):
    """The id of the message that an address points at within its page: `#46569791` (Hacker News, an answer),
    `#comment87601479_11227809` (a "c" before it: Stack Exchange numbers comments apart), `/questions/Q/title/A`; ""
    for none."""
    m = re.search(r"#(c?)(?:omment)?(\d+)(?:_\d+)?$", s) or re.search(r"(?i)^[^?#]*/questions/\d+/[^/?#]+/()(\d+)/?(?:[?#]|$)", s)
    return m.group(1) + m.group(2) if m else ""


def _thread_top(top, asked, rest):
    """The lines before a thread's own post when the address names a message in it: that message, whole; `rest` is the
    line over what follows it."""
    if top:
        return ["The address names one message of this page: it stands first, the page from its start after it.", "",
                top, "", rest, ""]
    return ["The address names a message that is not among those here.", ""] if asked else []


def stackexchange(m, deadline):
    """A question with every answer and comment, in one request. Votes stand at a comment only where it has some, as on
    the page; the answers stand by votes."""
    host, kind, qid = m.group(1).lower(), m.group(2).lower(), m.group(3)
    path = "answers/%s/questions" % qid if kind == "a" else "questions/%s" % qid
    d, raw = get_json("%s/%s?site=%s&filter=%s" % (SE_API, path, host, SE_FILTER), deadline)
    items = d.get("items") or []
    if not items:
        return None
    it = items[0]
    asked = _address_names(m.string) or (qid if kind == "a" else "")

    def by(x):
        return html.unescape((x.get("owner") or {}).get("display_name") or "?")

    def votes(x):
        return "%s vote%s" % (x.get("score") or 0, "" if x.get("score") == 1 else "s")

    def comments(post, to):
        return [threads.message("c%s" % c.get("comment_id"), by(c), threads.when(c.get("creation_date")), md(c.get("body")),
                                to=to, marks=[votes(c) if c.get("score") else ""]) for c in post.get("comments") or [] if c]

    def edited(x):
        return "edited " + day(x["last_edit_date"]) if x.get("last_edit_date") else ""

    under = comments(it, None)
    answers = sorted((x for x in it.get("answers") or [] if x), key=lambda x: -(x.get("score") or 0))
    messages = list(under)
    for ans in answers:
        aid = str(ans.get("answer_id"))
        messages.append(threads.message(aid, by(ans), threads.when(ans.get("creation_date")), md(ans.get("body")),
                                        marks=[votes(ans), "accepted" if ans.get("is_accepted") else "", edited(ans)],
                                        title="Answer by"))
        messages += comments(ans, aid)
    asked = asked if asked != str(it.get("question_id")) else ""
    top, thread = threads.write(messages, "the question", asked)
    said = sum(int(x.get("comment_count") or 0) for x in [it] + answers)
    out = ["# " + html.unescape(it.get("title") or ""), "",
           " · ".join(x for x in (
               votes(it), threads.count(len(answers), int(it.get("answer_count") or 0), "answer", "answers"),
               threads.count(len(messages) - len(answers), said, "comment", "comments"),
               "asked %s by %s" % (threads.when(it.get("creation_date")), threads.name(by(it))), edited(it),
               "closed: %s" % html.unescape(it["closed_reason"]) if it.get("closed_reason") else "",
               "tags: " + ", ".join(it.get("tags") or []), "times are UTC") if x), ""]
    out += _thread_top(top, asked, "## The question") + [threads.own(md(it.get("body"))), "", "\n\n".join(thread), ""]
    out.append("Source: %s" % (it.get("link") or ""))
    return "\n".join(out), raw


def npm(m, deadline):
    """The version's own document (2-4 KB) and the README from its tarball, which is what
    npmjs.com shows. The whole registry document is 7-15 MB for react or typescript and has no
    README at all for them."""
    name = urllib.parse.unquote(m.group(1))
    tag = urllib.parse.unquote(m.group(2) or "latest")
    d, raw = get_json("%s/%s/%s" % (NPM_API, urllib.parse.quote(name, safe="@"), urllib.parse.quote(tag)), deadline)
    if not d.get("name"):
        return None
    repo = d.get("repository") or {}
    repo = repo.get("url") if isinstance(repo, dict) else repo
    lic = d.get("license")
    lic = lic.get("type") if isinstance(lic, dict) else lic
    facts = [x for x in ("version %s" % d.get("version") if d.get("version") else "",
                         "license %s" % lic if lic else "", d.get("homepage") or "",
                         re.sub(r"^git\+|\.git$", "", str(repo or ""))) if x]
    readme = d.get("readme") or ""
    if not readme.strip() and (d.get("dist") or {}).get("tarball"):
        readme = tar_readme(d["dist"]["tarball"], deadline)
    out = ["# " + d["name"], "", d.get("description") or "", "", " · ".join(facts), "", readme]
    return "\n".join(out).strip(), raw


README = re.compile(r"^[^/]+/readme(\.(md|markdown|txt|rst))?$", re.I)


def tar_readme(url, deadline, limit=1024 * 1024):
    """README of a package tarball, read as a stream that stops at it: a few KB of a 4 MB
    typescript tarball. Only from the registry's own host."""
    if urllib.parse.urlparse(url).hostname != urllib.parse.urlparse(NPM_API).hostname:
        return ""
    import tarfile
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.build_opener(OwnHost).open(req, timeout=max(1.0, deadline - time.time())) as r:
        with tarfile.open(fileobj=r, mode="r|gz") as tf:
            for member in tf:
                if time.time() > deadline:
                    return "(the README was not reached in time: the package's archive is long)"
                if member.isfile() and README.match(member.name):
                    text = tf.extractfile(member).read(limit).decode("utf-8", "replace")
                    return text if member.size <= limit else "%s\n\n(the README goes on: this is the first %d KB of its %d KB)" % (
                        text.rstrip(), limit // 1024, member.size // 1024)
    return ""


def hn(m, deadline):
    """An item of Hacker News with its whole tree, from the site's own page: one request, the page's order, the depth in
    `indent`. The site's API is asked where the page is refused: it takes a request for every comment."""
    try:
        return _hn_page(m.group(1), _address_names(m.string), deadline)
    except Exception as e:                                     # noqa: BLE001
        debuglog.exc("site API: hn, the page", e)
        if deadline.so_far and deadline.so_far():
            return None                                        # it broke off: read() answers with what had come
    return _hn_items(m.group(1), _address_names(m.string), deadline)


def _hn_page(iid, asked, deadline):
    parts = []

    def so_far():
        story, comments = _hn_parse(b"".join(parts).decode("utf-8", "replace"), iid)
        return _hn_text(story, comments, asked, cut=not deadline.whole) if comments else None

    req = urllib.request.Request("%s/item?id=%s" % (HN_SITE, iid),
                                 headers={"User-Agent": UA, "Accept": "text/html", "Accept-Encoding": "gzip"})
    with urllib.request.build_opener(OwnHost).open(req, timeout=max(1.0, deadline - time.time())) as r:
        packed = (r.headers.get("Content-Encoding") or "").lower() == "gzip"
        unpack = zlib.decompressobj(16 + zlib.MAX_WBITS) if packed else None
        size = 0
        while size < HN_BYTES:
            got = r.read1(65536)
            if not got:
                break
            got = unpack.decompress(got, HN_BYTES) if unpack else got
            size += len(got)
            parts.append(got)
            deadline.begun(so_far)
            if time.time() > deadline.last:
                return None                                    # read() has answered with so_far()
    if b"</html>" not in b"".join(parts[-8:])[-200:]:
        raise ValueError("the page broke off")                 # a closed connection is no error to read1()
    story, comments = _hn_parse(b"".join(parts).decode("utf-8", "replace"), iid)
    if not story or story["total"] and not comments:
        raise ValueError("no item in the page")
    deadline.whole = True
    return _hn_text(story, comments, asked)


def _between(s, a, b, start=0):
    """What stands between `a` and the next `b`; "" where either is not there."""
    i = s.find(a, start)
    j = s.find(b, i + len(a)) if i >= 0 else -1
    return s[i + len(a):j] if j >= 0 else ""


def _found(rx, s):
    m = re.search(rx, s)
    return html.unescape(m.group(1)) if m else ""


def _hn_words(row):
    """A comment's own HTML: from its block's opening tag to the reply link's block."""
    i = row.find('<div class="comment')
    return _between(row, ">", '<div class="reply">', i) if i >= 0 else ""


def _hn_parse(page, iid):
    """(the item, its comments) from the item's page, or (None, []). A page that was cut ends before a row's end: that
    row is left out."""
    rows = page.split('<tr class="athing comtr')
    head = rows[0][rows[0].find('class="fatitem"'):]
    if 'class="fatitem"' not in head:
        return None, []
    by, at = r'<a href="user\?id=([^"]+)"', r'class="age" title="([^"]+)"'
    link = _between(head, '<span class="titleline">', "</a>")
    story = {"id": iid, "title": html.unescape(re.sub(r"<[^>]*>", "", link)), "url": _found(r'<a href="(https?://[^"]+)"', link),
             "score": _found(r'id="score_%s">(\d+)' % iid, head), "by": _found(by, head), "at": _found(at, head),
             "total": int(_found(r">(\d+)(?:&nbsp;|\s)comments?<", head) or 0),
             "text": _between(head, '<div class="toptext"', "</div>").partition(">")[2] or _hn_words(head),
             "on": _found(r'on: <a href="item\?id=(\d+)"', head), "on_title": _found(r'on: <a href="[^"]*" title="([^"]*)"', head),
             "to": _found(r'<a href="item\?id=(\d+)">parent<', head), "options": []}
    for opt in head.split('<td class="comment">')[1:]:         # a poll's
        story["options"].append([_between(opt, "<font", "</font>").partition(">")[2], _found(r'class="score"[^>]*>(\d+)', opt)])
    comments, above = [], []
    for row in rows[1:]:
        if '<div class="reply">' not in row:
            break
        line = row[:row.find('<div class="comment')]
        depth = int(_found(r'indent="(\d+)"', line) or 0)
        del above[depth:]
        c = {"id": _found(r'id="(\d+)"', line), "by": _found(by, line), "at": _found(at, line), "text": _hn_words(row),
             "to": above[-1] if above else None}
        above += [c["id"]] * (depth + 1 - len(above))
        comments.append(c)
    return story, comments


def _hn_text(story, comments, asked, cut=False):
    """An item's Markdown and its raw JSON, from the page's parts or from the API's."""
    def words(fragment):
        # a link whose words are its address, whole or cut by the site ("https://example.org/a-pag..."): the address alone
        return threads.plain(re.sub(r"\[(https?://[^\[\]\s]+?)(?:\.\.\.)?\]\((https?://[^()\s]+)\)", lambda a: (
            a.group(2) if a.group(2).startswith(a.group(1)) else a.group(0)), md(fragment)))

    at = story["at"][:16].replace("T", " ")
    here = threads.count(len(comments), story["total"], "comment", "comments")
    if story["title"]:
        out = ["# " + story["title"], ""] + ([story["url"], ""] if story["url"] else [])
        lead = ["%s point%s by %s" % (story["score"], "" if story["score"] == "1" else "s", threads.name(story["by"]))
                if story["score"] else "by " + threads.name(story["by"]) if story["by"] else ""]
    else:
        out = ["# A comment on Hacker News" + (" on: " + story["on_title"] if story["on_title"] else ""), ""]
        out += ["%s: %s/item?id=%s" % (k, HN_SITE, v) for k, v in (("The story", story["on"]), ("Replies to", story["to"])) if v]
        out, lead = out + [""], ["by " + threads.name(story["by"])]
    out += [" · ".join(x for x in lead + [at, here, "times are UTC"] if x), ""]
    if cut:
        out += ["Not all of the thread is here: it stopped coming, or the read's time ran out, after %s." % here, ""]
    messages = [threads.message(c["id"], c["by"], c["at"][:16].replace("T", " "), words(c["text"]), to=c["to"])
                for c in comments]
    root = "the story" if story["title"] else "the comment"
    asked = asked if asked != story["id"] else ""
    top, thread = threads.write(messages, root, asked)
    body = threads.own(words(story["text"])) if story["text"] else ""
    out += _thread_top(top, asked, "**%s**" % root.capitalize()) + ([body, ""] if body else [])
    out += ["- %s: %s points" % (words(o), n or 0) for o, n in story["options"]] + [""]
    if messages:
        # no heading: with fewer than two an answer's outline names where each piece of a long thread starts
        out += ["**Comments**", "", "\n\n".join(thread)]
    raw = json.dumps({"item": story, "comments": comments}, ensure_ascii=False)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out[:-1])) + "\n" + out[-1], raw


def _hn_items(iid, asked, deadline):
    """The item and its tree from the site's API, a request each, the levels one after another while the time lasts."""
    item, _raw = get_json("%s/item/%s.json" % (HN_API, iid), deadline)
    if not item:
        return None
    got, busy, lock = {}, [0], threading.Lock()
    queue = list(item.get("parts") or []) + list(item.get("kids") or [])     # a poll's options, the comments

    def at(x):
        return threads.when(x.get("time"))

    def made(cut):
        with lock:
            have = dict(got)
        comments = []

        def add(kids, to):
            stack = [(k, to) for k in reversed(kids)]          # a thread may be deeper than Python's own stack
            while stack:
                k, over = stack.pop()
                c = have.get(k)
                gone = not c or c.get("deleted") or c.get("dead")
                if gone and not any(have.get(x) for x in (c or {}).get("kids") or []):
                    continue
                comments.append({"id": str(k), "by": c.get("by") or "", "at": at(c), "to": over,
                                 "text": "[deleted]" if c.get("deleted") else "[flagged]" if c.get("dead") else c.get("text")})
                stack += [(x, str(k)) for x in reversed(c.get("kids") or [])]
        add(item.get("kids") or [], None)
        story = {"id": iid, "title": html.unescape(item.get("title") or ""), "url": item.get("url") or "",
                 "score": str(item.get("score") or ""), "by": item.get("by") or "", "at": at(item),
                 "total": int(item.get("descendants") or 0), "text": item.get("text") or "", "on": "", "on_title": "",
                 "to": str(item.get("parent") or ""),
                 "options": [[have[k].get("text"), have[k].get("score")] for k in item.get("parts") or [] if (have.get(k) or {}).get("text")]}
        return _hn_text(story, comments, asked, cut)

    def work():
        while time.time() < deadline.last:
            with lock:
                k = queue.pop(0) if queue else None
                if k is None and not busy[0]:
                    return
                busy[0] += k is not None
            if k is None:
                time.sleep(0.02)                               # another's answer may bring more
                continue
            try:
                c = get_json("%s/item/%s.json" % (HN_API, k), deadline.last)[0] or {}
            except Exception as e:                             # noqa: BLE001
                debuglog.exc("site API: hn, a comment", e)
                c = None
            with lock:
                got[k] = c
                queue.extend((c or {}).get("kids") or [])
                busy[0] -= 1

    deadline.begun(lambda: made(deadline.cut or not deadline.whole))
    workers = [threading.Thread(target=work, daemon=True) for _ in range(HN_WORKERS)]
    for t in workers:
        t.start()
    for t in workers:
        t.join(max(0.1, deadline.last - time.time()))
    if time.time() >= deadline.last:
        return None
    deadline.cut, deadline.whole = None in got.values(), True
    return made(deadline.cut)


X_CUT = "the rest did not come: the service failed, or the read's time ran out"


def _x_name(tw):
    au = tw.get("author") or {}
    return "%s (@%s)" % (au.get("name") or "?", au.get("screen_name") or "?")


def _x_words(tw):
    """A post's own words and what hangs on it: pictures, videos, a poll, the post it quotes."""
    out = [threads.plain(tw.get("text") or "")]
    media = tw.get("media") or {}
    for p in media.get("photos") or []:
        if p.get("url"):
            alt = re.sub(r"[\[\]\s]+", " ", p.get("altText") or "").strip()
            out.append("![%s](%s)" % (alt or "photo", p["url"]))
    for v in media.get("videos") or []:
        if v.get("url"):
            out.append("[%s%s](%s)" % (v.get("type") or "video", ", %d s" % v["duration"] if v.get("duration") else "", v["url"]))
    poll = tw.get("poll") or {}
    if poll.get("choices"):
        out.append("\n".join(["Poll, %s votes:" % poll.get("total_votes", "?")] + [
            "- %s: %s%%" % (threads.name(c.get("label")), c.get("percentage", "?")) for c in poll["choices"]]))
    quote = tw.get("quote") or {}
    if quote.get("type") == "tombstone":
        out.append("> (a quoted post that is not available: %s)" % (quote.get("reason") or "no reason given"))
    elif quote.get("text") or quote.get("media"):
        said = "**%s** · %s\n%s" % (threads.name(_x_name(quote)), threads.when(quote.get("created_timestamp")),
                                   _x_words(dict(quote, quote=None)))
        out.append("\n".join(("> " + x).rstrip() for x in said.split("\n")))
    return "\n\n".join(x for x in out if x.strip())


def x_post(m, deadline):
    """A post on X, the thread it stands in and the replies to it, page after page while the time lasts. Only the post's
    number leaves: not the account in the address, not its query."""
    iid = m.group(2)
    pages = []

    def ask(until, cursor=""):
        return get_json("%s/2/conversation/%s%s" % (FX_API, iid, "?cursor=" + urllib.parse.quote(cursor, safe="")
                                                    if cursor else ""), until)[0]

    try:
        d = ask(deadline - 0.3 * (deadline - time.time()))     # the rest is for the post alone, a quicker request
        if not (d.get("status") or {}).get("id"):
            raise ValueError("no post in the answer")
    except Exception as e:                                     # noqa: BLE001
        debuglog.exc("site API: x, the conversation", e)
        if time.time() >= deadline:
            return None
        d = {"status": get_json("%s/2/status/%s" % (FX_API, iid), deadline)[0].get("status"), "alone": True}
        deadline.cut = True
    tw = d.get("status") or {}
    if tw.get("type") == "tombstone" or not tw.get("text") and not tw.get("media"):
        return None
    pages.append(d)
    deadline.begun(lambda: _x_text(pages, X_CUT))
    if d.get("alone"):
        return _x_text(pages, X_CUT)
    seen = {x["id"] for x in _x_replies(pages)}
    while ((d.get("cursor") or {}).get("bottom") and _x_direct(pages) < int(tw.get("replies") or 0)
           and not deadline.cut):
        try:
            d = ask(deadline.last, d["cursor"]["bottom"])
        except Exception as e:                                 # noqa: BLE001
            debuglog.exc("site API: x, more replies", e)
            deadline.cut = True
            return _x_text(pages, X_CUT)
        deadline.cut = time.time() >= deadline.last
        new = {x.get("id") for x in d.get("replies") or [] if x} - seen
        if not new:
            break
        seen |= new
        pages.append(d)
    why = X_CUT if deadline.cut else "the service gives no more"
    deadline.whole = not deadline.cut
    deadline.begun(lambda: _x_text(pages, why))
    return _x_text(pages, why)


def _x_replies(pages):
    """The replies of every page, each once; before them the author's own posts that go on from this one, which the
    service has in `thread`, a tweet's number growing with time."""
    out, iid = {}, int(pages[0]["status"]["id"])
    later = [x for x in pages[0].get("thread") or [] if x and int(x.get("id") or 0) > iid]
    for d in [{"replies": later}] + list(pages):
        for x in d.get("replies") or []:
            if x and x.get("id") and x.get("type") != "tombstone":
                out.setdefault(x["id"], x)
    return list(out.values())


def _x_direct(pages):
    """How many of the replies answer the post itself: the site's own count is of these."""
    iid = pages[0]["status"]["id"]
    return sum((x.get("replying_to") or {}).get("status") == iid for x in _x_replies(pages))


def _x_text(pages, why):
    tw = pages[0]["status"]
    iid = tw["id"]
    replies = _x_replies(pages)
    before = sorted((x for x in pages[0].get("thread") or [] if x and x.get("id") and int(x["id"]) < int(iid)), key=lambda x: int(x["id"]))
    known = {x["id"] for x in before + replies}
    answered = {(x.get("replying_to") or {}).get("status") for x in replies}

    def to(x):
        r = x.get("replying_to") or {}
        return (None if r.get("status") == iid else r["status"] if r.get("status") in known
                else "@" + r["screen_name"] if r.get("screen_name") else "")

    def message(x, reply):
        n, likes = int(x.get("replies") or 0), int(x.get("likes") or 0)
        more = "" if not n or x["id"] in answered or not reply else "%s, at %s" % (threads.count(n, 0, "reply", "replies"), x.get("url"))
        return threads.message(x["id"], _x_name(x), threads.when(x.get("created_timestamp")),
                               _x_words(x) if x.get("type") != "tombstone" else "(%s)" % (x.get("message") or "not available"),
                               to=to(x), marks=["%d like%s" % (likes, "" if likes == 1 else "s") if likes else "", more],
                               short="@" + ((x.get("author") or {}).get("screen_name") or "?"))

    _top, thread = threads.write([message(x, False) for x in before] + [message(x, True) for x in replies], "the post")
    over = [i for i, x in enumerate(before, 1) if x["id"] == (tw.get("replying_to") or {}).get("status")]
    r = "#%d @%s" % (over[0], tw["replying_to"].get("screen_name")) if over else to(tw)
    head = threads.message(iid, _x_name(tw), threads.when(tw.get("created_timestamp")), "")
    out = [threads.line(head, to=r or ""), "", threads.own(_x_words(tw)), "",
           "%s likes · %s reposts · %s replies · times are UTC" % tuple(int(tw.get(k) or 0) for k in ("likes", "reposts", "replies")), ""]
    direct, total = _x_direct(pages), int(tw.get("replies") or 0)
    if before:
        out += ["## The thread before this post: %s" % threads.count(len(before), 0, "post", "posts"), "",
                "\n\n".join(thread[:len(before)]), ""]
    if pages[0].get("alone"):
        out += ["The post alone is here: the thread around it and the replies did not come from the service.", ""]
    elif replies or total:
        under = threads.count(len(replies) - direct, 0, "answer", "answers")
        out += ["## Replies: %d%s%s" % (direct, "" if direct >= total else " of the %d that X counts" % total,
                                        " and %s to them" % under if len(replies) > direct else "")
                + ("" if direct >= total else "; " + why), "",
                "\n\n".join(thread[len(before):])]
    raw = dict(pages[0], replies=replies)
    return "\n".join(out).strip(), json.dumps(raw, ensure_ascii=False)


def get_text(url, deadline, accept="*/*", limit=4 * 1024 * 1024):
    """The answer as text, `limit` bytes at most - of the text itself, also when it came gzipped
    (a capped stream unpacks as far as it goes; a small one cannot unpack past the cap)."""
    left = max(1.0, deadline - time.time())
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=left) as r:
        body = r.read(limit + 1)
        if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
            body = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(body, limit + 1)
    return body[:limit].decode("utf-8", "replace")


def _flat(el):
    parts = [el.text or ""]
    for ch in el:
        inner = _flat(ch)
        tag = ch.tag.lower() if isinstance(ch.tag, str) else ""
        # an exponent keeps its mark (10^-16, not 10-16); a superscript sign does not (GeneReviews®)
        parts.append("^" + inner.strip() if tag == "sup" and any(c.isalnum() for c in inner) else inner)
        parts.append(ch.tail or "")
    return "".join(parts)


def _xt(el):
    """An XML element's text with its inline markup's (<i>, <sub>, <sup>) text, spaces folded."""
    return re.sub(r"\s+", " ", _flat(el)).strip() if el is not None else ""


def _names(el):
    out = []
    for au in el.findall("Author") if el is not None else []:
        name = _xt(au.find("CollectiveName")) or " ".join(
            x for x in (_xt(au.find("ForeName")) or _xt(au.find("Initials")), _xt(au.find("LastName"))) if x)
        if name:
            out.append(name)
    return out


def _date(pd):
    if pd is None:
        return ""
    return (" ".join(x for x in (_xt(pd.find("Year")), _xt(pd.find("Month")), _xt(pd.find("Day"))) if x)
            or _xt(pd.find("MedlineDate")))


def _abstract(el):
    return [(lb, tx) for lb, tx in (((t.get("Label") or "").strip(), _xt(t))
                                    for t in (el.findall("Abstract/AbstractText") if el is not None else [])) if tx]


def _abstract_md(abstract):
    if not abstract:
        return ["The record has no abstract.", ""]
    out = ["## Abstract", ""]
    for label, text in abstract:
        out += [("**%s:** " % label.capitalize() if label else "") + text, ""]
    return out


def pubmed(m, deadline):
    """A PubMed record from NCBI's own E-utilities. The page answers a client that did not run
    its script with "Cookies must be enabled" (HTTP 203, 2026-11-20) and a headless browser with
    403; the record has what the page shows: the citation, the authors, the abstract with its
    section labels, the identifiers, the MeSH terms and keywords. A book's record (a chapter of
    StatPearls or GeneReviews: 40 288 of them, 2026-11-20) comes from the same call. Only the
    record's number leaves."""
    import xml.etree.ElementTree as ET
    pmid = m.group(1)
    raw = get_text("%s/efetch.fcgi?db=pubmed&id=%s&retmode=xml&tool=read-page" % (PM_API, pmid), deadline,
                   "application/xml")
    root = ET.fromstring(raw.encode("utf-8"))
    art = root.find(".//PubmedArticle")
    if art is None:
        book = root.find(".//PubmedBookArticle")
        return pubmed_book(pmid, book) if book is not None else None
    a = art.find("MedlineCitation/Article")
    title = _xt(a.find("ArticleTitle")) if a is not None else ""
    if not title:
        return None                        # no record: the ordinary path answers
    authors = _names(a.find("AuthorList"))
    journal = _xt(a.find("Journal/Title")) or _xt(a.find("Journal/ISOAbbreviation"))
    date = _date(a.find("Journal/JournalIssue/PubDate"))
    vol, issue = _xt(a.find("Journal/JournalIssue/Volume")), _xt(a.find("Journal/JournalIssue/Issue"))
    pages = _xt(a.find("Pagination/MedlinePgn"))
    ids = {i.get("IdType"): _xt(i) for i in art.findall("PubmedData/ArticleIdList/ArticleId")}
    doi = ids.get("doi") or next((_xt(e) for e in a.findall("ELocationID") if e.get("EIdType") == "doi"), "")
    abstract = _abstract(a)
    types = [x for x in (_xt(t) for t in a.findall("PublicationTypeList/PublicationType")) if x]
    mesh = [x for x in (_xt(h.find("DescriptorName"))
                        for h in art.findall("MedlineCitation/MeshHeadingList/MeshHeading")) if x]
    keywords = [x for x in (_xt(k) for k in art.findall("MedlineCitation/KeywordList/Keyword")) if x]
    cite = "%s. %s%s%s%s" % (journal, date, ";" + vol if vol else "", "(%s)" % issue if issue else "",
                             ":" + pages if pages else "")
    out = ["# " + title, ""]
    if authors:
        out += [", ".join(authors[:PM_AUTHORS])
                + (" and %d more" % (len(authors) - PM_AUTHORS) if len(authors) > PM_AUTHORS else ""), ""]
    out += [cite.strip(" .;") + ".", "",
            " · ".join(x for x in ("PMID: " + pmid, "DOI: " + doi if doi else "",
                                   "PMCID: " + ids["pmc"] if ids.get("pmc") else "") if x), ""]
    out += _abstract_md(abstract)
    for name, items in (("Publication types", types), ("MeSH terms", mesh), ("Keywords", keywords)):
        if items:
            out += ["%s: %s" % (name, "; ".join(items)), ""]      # a term may have a comma of its own
    if ids.get("pmc"):
        out += ["Free full text: https://pmc.ncbi.nlm.nih.gov/articles/%s/" % ids["pmc"], ""]
    out.append("Source: https://pubmed.ncbi.nlm.nih.gov/%s/ (the record, from NCBI's E-utilities)" % pmid)
    record = {"pmid": pmid, "title": title, "authors": authors, "journal": journal, "date": date, "volume": vol,
              "issue": issue, "pages": pages, "ids": ids, "abstract": [{"label": lb, "text": tx} for lb, tx in abstract],
              "publication_types": types, "mesh": mesh, "keywords": keywords}
    return "\n".join(out), json.dumps(record, ensure_ascii=False)


def pubmed_book(pmid, art):
    """A book's record (PubmedBookArticle): a chapter's title, its authors, the book, its
    editors and publisher, the abstract by section, the chapter's sections, the identifiers."""
    d = art.find("BookDocument")
    if d is None:
        return None
    book = d.find("Book")
    book_title = _xt(book.find("BookTitle")) if book is not None else ""
    title = _xt(d.find("ArticleTitle")) or book_title
    if not title:
        return None
    lists = d.findall("AuthorList")
    authors = _names(next((x for x in lists if (x.get("Type") or "authors") == "authors"), None))
    editors = _names(next((x for x in (book.findall("AuthorList") if book is not None else [])
                           if (x.get("Type") or "") == "editors"), None))
    date = _date(book.find("PubDate")) if book is not None else ""
    end = _xt(book.find("EndingDate/Year")) if book is not None else ""
    if end and date and not date.startswith(end):
        date = "%s-%s" % (date.split()[0], end)
    publisher = ": ".join(x for x in (_xt(book.find("Publisher/PublisherLocation")) if book is not None else "",
                                      _xt(book.find("Publisher/PublisherName")) if book is not None else "") if x)
    ids = {i.get("IdType"): _xt(i) for i in d.findall("ArticleIdList/ArticleId")}
    ids.update({i.get("IdType"): _xt(i) for i in art.findall("PubmedBookData/ArticleIdList/ArticleId")})
    abstract = _abstract(d)
    types = [x for x in (_xt(t) for t in d.findall("PublicationType")) if x]
    sections = [x for x in (_xt(s.find("SectionTitle")) for s in d.findall("Sections/Section")) if x]
    out = ["# " + title, ""]
    if authors:
        out += [", ".join(authors[:PM_AUTHORS])
                + (" and %d more" % (len(authors) - PM_AUTHORS) if len(authors) > PM_AUTHORS else ""), ""]
    where = "In: %s" % (book_title or "a book")
    if editors:
        where += ", edited by " + ", ".join(editors[:10]) + (" and %d more" % (len(editors) - 10)
                                                              if len(editors) > 10 else "")
    out += [(where + ". " + "; ".join(x for x in (publisher, date) if x)).strip(" .;") + ".", "",
            " · ".join(x for x in ("PMID: " + pmid, "Bookshelf ID: " + ids["bookaccession"]
                                   if ids.get("bookaccession") else "") if x), ""]
    out += _abstract_md(abstract)
    for name, items in (("Sections", sections), ("Publication types", types)):
        if items:
            out += ["%s: %s" % (name, "; ".join(items)), ""]
    if ids.get("bookaccession"):
        out += ["Full text (NCBI Bookshelf): https://www.ncbi.nlm.nih.gov/books/%s/" % ids["bookaccession"], ""]
    out.append("Source: https://pubmed.ncbi.nlm.nih.gov/%s/ (the record, from NCBI's E-utilities)" % pmid)
    record = {"pmid": pmid, "title": title, "authors": authors, "book": book_title, "editors": editors,
              "publisher": publisher, "date": date, "ids": ids,
              "abstract": [{"label": lb, "text": tx} for lb, tx in abstract], "sections": sections,
              "publication_types": types}
    return "\n".join(out), json.dumps(record, ensure_ascii=False)


ADAPTERS = {"stackexchange": stackexchange, "npm": npm, "hn": hn, "x": x_post, "pubmed": pubmed}
