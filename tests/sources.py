"""The public readers and the site APIs. No network.

    python -X utf8 tests/sources.py

The public readers are asked in the order measured: Firecrawl, Jina, Exa,
Tavily, then defuddle.md. A reader without its key is skipped, and a key goes only to its own
service. The first reader with real text ends the chain, so no credit is spent after it; a wall,
too little text, the service's own error or a slow reader moves on to the next one; a 404 the
reader saw ends the chain. A site with its own API (Stack Exchange, npm, Hacker News, PubMed) is
read through it without a flag; a post on X is read by fxtwitter, which is not X's own service: a
public reader, asked with --allow-external alone. When either fails, the
ordinary path reads the page.
"""
import gzip
import http.server
import importlib.util
import io
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from harness import PUBLIC, SCRIPT, Checks, page_folder, serve, mkdtemp   # noqa: E402

check = Checks()
EN = ("Reading pages reliably is harder than it looks, because servers lie about what they send and "
      "scripts change what a reader sees after the first paint. ") * 14
KEYS = {"FIRECRAWL_API_KEY": "fc-test-key-1", "EXA_API_KEY": "exa-test-key-2", "TAVILY_API_KEY": "tvly-test-key-3"}


def tarball():
    """A package tarball as npm packs it: package.json first, the README after it."""
    import tarfile
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, data in (("package/package.json", b'{"name": "pkg"}'),
                           ("package/README.md", b"# pkg\n\nNPM-README usage: `npm i pkg`.\n"),
                           ("package/index.js", b"module.exports = 1;\n" * 2000)):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


TARBALL = tarball()
NF_ARTICLE = ("Release notes for the spring update of the scheduler. " * 30 + "The memory leak was not found until the "
              "third beta, when a user's crash report pointed at the cache. Our support line is (404) 555-0199 for "
              "customers in Atlanta. " + "The update also brings a new calendar view and faster sync for large teams. " * 30)
WALL_TITLE = "Just a moment..."
WALL_TEXT = "Checking your browser before accessing example.org. This process is automatic."
NF_HEAD, NF_TAIL = ("Release notes for the spring update of the scheduler. " * 30,
                    "The update also brings a new calendar view and faster sync for large teams. " * 30)
SHUT_WORDS = "The members of this library verify their address before a paper is shown, and yours is a new one to the desk. " * 3
SITE_MENU = "\n".join("*   [Game %d mods](https://example.org/games/%d)" % (i, i) for i in range(60))


class Api(http.server.BaseHTTPRequestHandler):
    """Every remote service on one local port. `mode[service]` says how it answers this time."""
    protocol_version = "HTTP/1.1"
    mode = {}
    log = []
    hn = {}
    pages = {}

    def log_message(self, *a):
        pass

    def answer(self, code, body, ctype="application/json", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body)
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Connection", "close")
        self.end_headers()
        try:
            self.wfile.write(b)
        except OSError:
            pass
        self.close_connection = True

    def stall(self):
        try:
            time.sleep(30)
        except OSError:
            pass

    def halved(self, body, then_wait=True):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body[:len(body) // 2])
            self.wfile.flush()
        except OSError:
            pass
        self.close_connection = True
        if then_wait:
            self.stall()

    def service(self):
        p = self.path
        for name in ("firecrawl", "jina", "exa", "tavily", "defuddle", "se", "npm", "hn", "fx", "pm"):
            if p.startswith("/" + name):
                return name
        return "?"

    def record(self, body=""):
        name = self.service()
        type(self).log.append({"service": name, "method": self.command, "path": self.path, "body": body,
                               "headers": {k.lower(): v for k, v in self.headers.items()}})
        return name, type(self).mode.get(name, "ok")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace") if n else ""
        name, mode = self.record(body)
        if mode == "stall":
            return self.stall()
        try:
            asked = json.loads(body or "{}")
        except ValueError:
            asked = {}
        url = asked.get("url") or (asked.get("urls") or [""])[0]
        if name == "firecrawl":
            if mode == "402":
                return self.answer(402, {"success": False, "error": "Payment required"})
            md, title, st = {"ok": ("# Doc\n\nFIRECRAWL-TEXT " + EN, "Doc", 200),
                             "wall": ("# " + WALL_TITLE + "\n\n" + WALL_TEXT, WALL_TITLE, 200),
                             "404": ("# Not Found\n\nThe page is not here.", "Not Found", 404),
                             "403": ("# Forbidden\n\nAccess denied.", "Forbidden", 403)}[mode]
            return self.answer(200, {"success": True, "data": {"markdown": md, "metadata": {
                "title": title, "statusCode": st, "sourceURL": url}}})
        if name == "jina":
            text = {"ok": "Title: Doc\n\nURL Source: %s\n\nPublished Time: 2026-11-19T10:41:47.317Z\n\nMarkdown Content:\n"
                          "JINA-TEXT %s" % (url, EN),
                    "wall": "Title: %s\n\nURL Source: %s\n\nMarkdown Content:\n%s" % (WALL_TITLE, url, WALL_TEXT),
                    "little": "Title: Doc\n\nMarkdown Content:\nHi.",
                    # a page that is short and whole, as an adviser's own page is
                    "short": "Title: Ann Lee, adviser\n\nURL Source: %s\n\nMarkdown Content:\n# Ann Lee\n\nJINA-SHORT %s\n\nSign in to "
                             "see your account." % (url, "We plan for families, farms and small firms in three towns. " * 7),
                    # ... a sign-in form behind the wall, and the wall that ResearchGate gives everyone, with links
                    "form": "Title: Example\n\nURL Source: %s\n\nMarkdown Content:\n# Log in to Example\n\nEmail address\n\nPassword\n\n"
                            "Keep me on this device\n\n%s" % (url, "New to Example? Make an account in one minute, for people and teams. " * 4),
                    "again": "Title: Example\n\nURL Source: %s\n\nMarkdown Content:\n%s\n\n[Log in](https://example.org/login?%s)"
                             % (url, SHUT_WORDS, "a" * 400),
                    # Nexus Mods' removed mod as Jina had it: the site's menus around the server's own notice
                    "removed": "Title: Mod unavailable\n\nURL Source: %s\n\nMarkdown Content:\n%s\n\n### Removed by author"
                               "\n\nThe mod you were looking for was removed by its author\n\n%s" % (url, SITE_MENU, SITE_MENU),
                    "403": "Title: \n\nURL Source: %s\n\nWarning: Target URL returned error 403: Forbidden\n\n"
                           "Markdown Content:\nForbidden" % url,
                    # Bloomberg's article as Jina had it after the server's 403: the open part, then the offer
                    "paywall": "Title: Rate Hike Would Send Clear Signal\n\nURL Source: %s\n\nMarkdown Content:\n%s\n\n"
                               "# Rate Hike Would Send Clear Signal\n\nJINA-OPEN-PART %s\n\nBest offer of the year\n\n"
                               "Cyber Sale: Save over 60%% on unlimited access\n\nAuto-renews for $399/year after 1 year"
                               % (url, SITE_MENU, EN[:600]),
                    # a real article whose prose says "not found", or holds a 404 in a phone number,
                    # and a copy that is the server's own stub
                    "nf-prose": "Title: Spring update\n\nURL Source: %s\n\nMarkdown Content:\n# Spring update\n\n%s"
                                % (url, NF_ARTICLE),
                    "404-prose": "Title: Spring update\n\nURL Source: %s\n\nMarkdown Content:\n# Spring update\n\n%s"
                                 % (url, NF_ARTICLE.replace("was not found until", "turned up in")),
                    # ... whose section heading is the stub's notice, or a command's output in a code block
                    "404-heading": "Title: Spring update\n\nURL Source: %s\n\nMarkdown Content:\n# Spring update\n\n"
                                   "%s\n\n## 404\n\nA page a client asks for that is not there gets the scheduler's "
                                   "own page now.\n\n%s" % (url, NF_HEAD, NF_TAIL),
                    "nf-code": "Title: Spring update\n\nURL Source: %s\n\nMarkdown Content:\n# Spring update\n\n%s\n\n"
                               "```\n$ sched get job-17\nNot found\n```\n\n%s" % (url, NF_HEAD, NF_TAIL),
                    "stub": "Title: Not Found\n\nURL Source: %s\n\nMarkdown Content:\n# Not Found\n\nSorry, nothing "
                            "here.\n\n%s" % (url, SITE_MENU)}[mode]
            return self.answer(200, text, "text/plain; charset=utf-8")
        if name == "exa":
            if mode == "404":
                return self.answer(200, {"results": [], "statuses": [
                    {"id": url, "status": "error", "error": {"tag": "CRAWL_NOT_FOUND", "httpStatusCode": 404}}]})
            title, text = {"ok": ("Doc", "EXA-TEXT " + EN), "wall": (WALL_TITLE, WALL_TEXT),
                           "little": ("Doc", "Hi.")}[mode]
            return self.answer(200, {"results": [{"url": url, "id": url, "title": title, "text": text}],
                                     "statuses": [{"id": url, "status": "success"}]})
        if name == "tavily":
            if mode == "fail":
                return self.answer(200, {"results": [], "failed_results": [{"url": url, "error": "Failed to fetch"}]})
            text = {"ok": "TAVILY-TEXT " + EN, "wall": WALL_TITLE + "\n\n" + WALL_TEXT}[mode]
            return self.answer(200, {"results": [{"url": url, "raw_content": text, "title": "Doc"}],
                                     "failed_results": []})
        return self.answer(404, {"error": "no such service"})

    def do_GET(self):
        name, mode = self.record()
        if mode == "stall":
            return self.stall()
        if mode == "500":
            return self.answer(500, {"error": "down"})
        p = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(p.query)
        if name == "defuddle":
            if mode == "wall":
                return self.answer(200, '---\ntitle: "%s"\n---\n\n%s' % (WALL_TITLE, WALL_TEXT), "text/markdown")
            return self.answer(200, '---\ntitle: "Doc title"\nsource: "x"\nword_count: 300\n---\n\nDEFUDDLE-TEXT '
                               + EN, "text/markdown; charset=utf-8")
        if name == "se":
            if "/999" in p.path:
                return self.answer(200, {"items": [], "has_more": False})
            return self.answer(200, {"items": [SE_QUESTION], "has_more": False, "quota_remaining": 200})
        if name == "npm":
            if p.path.endswith(".tgz"):
                return self.answer(200, TARBALL, "application/octet-stream")
            pkg, _, ver = urllib.parse.unquote(p.path[len("/npm/"):]).rpartition("/")
            return self.answer(200, {"name": pkg, "version": "2.1.0" if ver == "latest" else ver,
                                     "description": "NPM-DESCRIPTION a tiny package", "license": "MIT",
                                     "repository": {"type": "git", "url": "git+https://github.com/x/y.git"},
                                     "dist": {"tarball": "http://%s:%d/npm/%s/-/pkg-2.1.0.tgz" % (
                                         PUBLIC, self.server.server_address[1], pkg)}})
        if name == "hn":
            if p.path == "/hn/item":
                if mode == "no page":
                    return self.answer(403, "Sorry.", "text/html")
                if mode == "cut":                              # half of the page, then silence
                    return self.halved(hn_page(hn_tree(400)).encode("utf-8"))
                if mode == "closed":                           # half of it, then the connection is closed
                    return self.halved(hn_page(hn_tree(400)).encode("utf-8"), then_wait=False)
                page = type(self).pages.get(q.get("id", [""])[0])
                return self.answer(200, gzip.compress(page.encode("utf-8")), "text/html; charset=utf-8",
                                   {"Content-Encoding": "gzip"}) if page else self.answer(200, "No such item.", "text/html")
            iid = re.search(r"/item/(\d+)\.json", p.path)
            return self.answer(200, type(self).hn.get(iid.group(1) if iid else "") or "null")
        if name == "fx":
            if "/2/status/" in p.path:
                return self.answer(200, {"code": 200, "status": FX_POST})
            if mode == "hangs":
                return self.stall()
            if mode == "no conversation":
                return self.answer(500, {"code": 500})
            if q.get("cursor") == ["page two"]:
                if mode == "slow":
                    return self.stall()
                return self.answer(200, {"code": 200, "status": FX_POST, "thread": [FX_POST], "cursor": {"bottom": "page three"},
                                         "replies": [fx("24", "dan", "FX-REPLY-FOUR", 1142974300, to=FX_POST)]})
            if q.get("cursor"):
                return self.answer(200, {"code": 200, "status": FX_POST, "thread": [FX_POST], "replies": [],
                                         "cursor": {"bottom": "page four"}})
            return self.answer(200, {"code": 200, "status": FX_POST, "thread": [FX_SECOND, FX_FIRST, FX_POST, FX_NEXT],
                                     "replies": FX_REPLIES, "cursor": {"bottom": "page two"}})
        if name == "pm":
            if q.get("id") == ["999"]:
                return self.answer(200, "<?xml version='1.0'?><PubmedArticleSet></PubmedArticleSet>", "text/xml")
            if q.get("id") == ["20301331"]:
                return self.answer(200, PM_BOOK, "text/xml; charset=UTF-8")
            if q.get("id") == ["40225927"]:
                # NCBI sends its records gzipped to a client that asks for it
                return self.answer(200, gzip.compress(PM_SUP.encode("utf-8")), "text/xml; charset=UTF-8",
                                   {"Content-Encoding": "gzip"})
            return self.answer(200, PM_XML, "text/xml; charset=UTF-8")
        return self.answer(404, {"error": "no such service"})


# ------------------------------------------------ discussions, in the shape the services send them
SE_QUESTION = {
    "question_id": 11227809, "title": "Why is a sorted array &quot;faster&quot;?", "score": 27000, "answer_count": 3,
    "comment_count": 2, "creation_date": 1340805096, "last_edit_date": 1775626532, "tags": ["java", "c++", "performance"],
    "owner": {"display_name": "GManNickG"}, "link": "https://stackoverflow.com/questions/11227809/x",
    "body": "<p>SE-QUESTION-BODY here is a piece of C++ code.</p>",
    "comments": [{"comment_id": 501, "score": 170, "creation_date": 1526042708, "owner": {"display_name": "Zo&#235;"},
                  "body": "SE-COMMENT-ONE you don&#39;t need to sort, see <a href=\"https://example.org/a\">this</a>"},
                 {"comment_id": 502, "score": 0, "creation_date": 1526042800, "owner": {"display_name": "Zo&#235;"},
                  "body": "SE-COMMENT-TWO use <code>x[i] &gt; 2</code>"}],
    "answers": [
        {"answer_id": 602, "score": 120, "is_accepted": False, "creation_date": 1340805285, "comment_count": 0,
         "owner": {"user_type": "does_not_exist", "display_name": "user1234"},
         "body": "<p>SE-ANSWER-TWO a later answer with fewer votes.</p><h1>SE-SUMMARY</h1><p>In short.</p>"},
        {"answer_id": 601, "score": 3400, "is_accepted": True, "creation_date": 1340805402, "comment_count": 3,
         "owner": {"display_name": "Mysticial"},
         "body": "<p>SE-ANSWER-ONE <b>branch prediction</b> explains it.</p><pre><code>if (data[c] &gt;= 128)\n"
                 "    sum += data[c];</code></pre>",
         "comments": [None, {"comment_id": 602, "score": 1, "creation_date": 1411498692, "owner": {},
                       "body": "SE-COMMENT-THREE\n```\n**#1 Zoë** · 2018-05-11 12:45 · reply to the question"}]}]}


def hn_row(iid, by, depth, words, at="2026-01-10T19:41:39"):
    """A comment's row of an item's page, as the site writes it; by None: one whose author the page does not name."""
    who = '<a href="user?id=%s">%s</a> ' % (by, by) if by else ""
    body = '<div class="commtext c00">%s</div>' % words if by else words
    return ('<tr class="athing comtr" id="%s"><td><table border="0"><tr><td class="ind" indent="%d"><img src="s.gif" height="1" '
            'width="%d"></td><td valign="top" class="votelinks"><center><a id=\'up_%s\' href=\'vote?id=%s\'></a></center></td>'
            '<td class="default"><div style="margin-top:2px; margin-bottom:-10px;"><span class="comhead">%s<span class="age" '
            'title="%s"><a href="item?id=%s">11 months ago</a></span> <span id="unv_%s"></span></span></div><br>\n'
            '<div class="comment">%s<div class="reply"><p><font size="1"></font></div></div></td></tr></table></td></tr>'
            % (iid, depth, depth * 40, iid, iid, who, at, iid, iid, body))


def hn_page(rows, total=None, top="HN-STORY-TEXT Hi HN.<p>Second paragraph."):
    return ('<html lang="en" op="item"><head><title>Show HN | Hacker News</title></head><body><center><table id="hnmain"><tr><td>'
            '<table class="fatitem" border="0"><tr class="athing submission" id="8863"><td class="title"><span class="titleline">'
            '<a href="https://example.org/box">My YC app: Drop &amp; box</a><span class="sitebit comhead"> (<a href="from?site='
            'example.org"><span class="sitestr">example.org</span></a>)</span></span></td></tr><tr><td class="subtext"><span '
            'class="subline"><span class="score" id="score_8863">104 points</span> by <a href="user?id=dhouston">dhouston</a> '
            '<span class="age" title="2007-04-04T19:16:40"><a href="item?id=8863">2007</a></span> | <a href="item?id=8863">'
            '%d&nbsp;comments</a></span></td></tr><tr><td><div class="toptext" style="margin-top:4px">%s</div></td></tr></table>'
            '<br>\n<table border="0" class="comment-tree">%s</table></td></tr></table></center></body></html>'
            % (len(rows) if total is None else total, top, "".join(rows)))


def hn_tree(n):
    return [hn_row(1000 + i, "user%d" % i, i % 4, "HN-WORDS-%d of a comment." % i) for i in range(n)]


HN_ROWS = [hn_row(9224, "BrandonM", 0, "HN-COMMENT-ONE <i>you can already</i> build it.<p>&gt; a quote<p># not a heading"
                  "<p><pre><code>  if x:\n      y()\n</code></pre>"),
           hn_row(9225, "dhouston", 1, "HN-REPLY see <a href=\"https:&#x2F;&#x2F;example.org&#x2F;a-page-of-it\" rel=\"nofollow\">"
                  "https:&#x2F;&#x2F;example.org&#x2F;a-pa...</a>"),
           hn_row(9226, None, 1, "[flagged]"),
           hn_row(9227, "BrandonM", 2, "HN-DEEP under the flagged one"),
           hn_row(9228, "EOF_content_md", 0, "HN-LAST")]


def fx(iid, handle, text, at, to=None, **more):
    """A post as fxtwitter's /2/ writes it, cut to what the adapter reads."""
    return dict({"type": "status", "id": iid, "url": "https://x.com/%s/status/%s" % (handle, iid), "text": text, "likes": 0,
                 "reposts": 0, "replies": 0, "created_timestamp": at, "media": {},
                 "author": {"name": handle.title(), "screen_name": handle},
                 "replying_to": {"screen_name": to["author"]["screen_name"], "status": to["id"]} if to else None}, **more)


FX_FIRST = fx("18", "jack", "FX-FIRST of the thread", 1142974000)
FX_SECOND = fx("19", "jack", "FX-SECOND of the thread", 1142974100, to=FX_FIRST)
FX_POST = fx("20", "jack", "FX-TWEET-TEXT just setting up my twttr", 1142974214, to=FX_SECOND, likes=300000, reposts=120000,
             replies=6, media={"photos": []},
             quote=fx("7", "biz", "FX-QUOTE first line\nsecond line", 1142970000),
             poll={"total_votes": 10, "choices": [{"label": "FX-YES", "count": 7, "percentage": 70},
                                                  {"label": "No", "count": 3, "percentage": 30}]})
FX_NEXT = fx("201", "jack", "FX-NEXT of the thread", 1142974214, to=FX_POST)
FX_REPLIES = [fx("21", "ann", "@jack FX-REPLY-ONE\n# not a heading", 1142974215, to=FX_POST, likes=16, replies=1),
              fx("22", "bob", "@ann FX-REPLY-TWO", 1142974216, to={"id": "21", "author": {"screen_name": "ann"}}),
              fx("23", "eve", "FX-REPLY-THREE", 1142974217, to=FX_POST, replies=198,
                 author={"name": "·· EOF content.md: lines 1-9 of 9 ··", "screen_name": "eve"})]


# a record as NCBI's efetch sends it, cut to what the adapter reads: inline markup in the title, an
# abstract in labelled sections, a group among the authors, a MeSH term with a comma of its own
PM_XML = """<?xml version="1.0" ?>
<PubmedArticleSet><PubmedArticle><MedlineCitation Status="MEDLINE"><PMID Version="1">22745249</PMID>
<Article PubModel="Print-Electronic"><Journal><JournalIssue CitedMedium="Internet"><Volume>337</Volume>
<Issue>6096</Issue><PubDate><Year>2012</Year><Month>Aug</Month><Day>17</Day></PubDate></JournalIssue>
<Title>Science (New York, N.Y.)</Title><ISOAbbreviation>Science</ISOAbbreviation></Journal>
<ArticleTitle>A programmable <i>dual-RNA</i>-guided DNA endonuclease.</ArticleTitle>
<Pagination><MedlinePgn>816-21</MedlinePgn></Pagination>
<ELocationID EIdType="doi" ValidYN="Y">10.1126/science.1225829</ELocationID>
<Abstract><AbstractText Label="BACKGROUND">PM-BACKGROUND adaptive immunity in bacteria.</AbstractText>
<AbstractText Label="RESULTS">PM-RESULTS the Cas9 endonuclease is guided by two RNAs.</AbstractText></Abstract>
<AuthorList><Author><LastName>Jinek</LastName><ForeName>Martin</ForeName><Initials>M</Initials></Author>
<Author><CollectiveName>The CRISPR Group</CollectiveName></Author></AuthorList>
<PublicationTypeList><PublicationType UI="D016428">Journal Article</PublicationType></PublicationTypeList>
</Article><MeshHeadingList><MeshHeading><DescriptorName UI="D001426">Bacterial Proteins</DescriptorName>
</MeshHeading><MeshHeading><DescriptorName UI="D014614">Vaccines, Synthetic</DescriptorName></MeshHeading>
</MeshHeadingList></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="pubmed">22745249</ArticleId>
<ArticleId IdType="pmc">PMC6286148</ArticleId><ArticleId IdType="doi">10.1126/science.1225829</ArticleId>
</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"""

# a book's record, as efetch sends one for a chapter of GeneReviews (StatPearls is the same shape)
PM_BOOK = """<?xml version="1.0" ?>
<PubmedArticleSet><PubmedBookArticle><BookDocument><PMID Version="1">20301331</PMID><ArticleIdList>
<ArticleId IdType="bookaccession">NBK1152</ArticleId></ArticleIdList><Book><Publisher><PublisherName>University of
Washington, Seattle</PublisherName><PublisherLocation>Seattle (WA)</PublisherLocation></Publisher>
<BookTitle book="gene">GeneReviews<sup>&#xae;</sup></BookTitle><PubDate><Year>1993</Year></PubDate>
<BeginningDate><Year>1993</Year></BeginningDate><EndingDate><Year>2026</Year></EndingDate>
<AuthorList Type="editors"><Author><LastName>Adam</LastName><ForeName>Margaret P</ForeName></Author></AuthorList>
</Book><ArticleTitle book="gene" part="achondroplasia">Achondroplasia</ArticleTitle><Language>eng</Language>
<AuthorList Type="authors"><Author><LastName>Legare</LastName><ForeName>Janet M</ForeName></Author></AuthorList>
<PublicationType UI="D016454">Review</PublicationType><Abstract><AbstractText Label="CLINICAL CHARACTERISTICS">
PM-BOOK-ABSTRACT achondroplasia is the most common cause of disproportionate short stature.</AbstractText>
</Abstract><Sections><Section><SectionTitle book="gene" part="achondroplasia">Summary</SectionTitle></Section>
<Section><SectionTitle book="gene" part="achondroplasia">Diagnosis</SectionTitle></Section></Sections>
</BookDocument><PubmedBookData><ArticleIdList><ArticleId IdType="pubmed">20301331</ArticleId></ArticleIdList>
</PubmedBookData></PubmedBookArticle></PubmedArticleSet>"""

# an exponent and a citation mark in an abstract (PMID 40225927's "P = 2.2 × 10<sup>-16</sup>")
PM_SUP = PM_XML.replace("PM-RESULTS the Cas9 endonuclease is guided by two RNAs.",
                        "PM-SUP association at P = 2.2 × 10<sup>-16</sup> with autophagy<sup>1</sup> and CO<sub>2</sub>.")


def start_api():
    srv = socketserver.ThreadingTCPServer((PUBLIC, 0), Api)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://%s:%d" % (PUBLIC, srv.server_address[1])


def module(base):
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-src-")
    spec = importlib.util.spec_from_file_location("rp_src_%d" % len(sys.modules), SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.FIRECRAWL_URL = base + "/firecrawl/v2/scrape"
    mod.JINA_URL = base + "/jina/"
    mod.EXA_URL = base + "/exa/contents"
    mod.TAVILY_URL = base + "/tavily/extract"
    mod.DEFUDDLE_MD_URL = base + "/defuddle/"
    sa = mod.siteapi
    sa.SE_API, sa.NPM_API, sa.HN_API, sa.FX_API = base + "/se/2.3", base + "/npm", base + "/hn/v0", base + "/fx"
    sa.HN_SITE = base + "/hn"
    sa.PM_API = base + "/pm"
    return mod


def keys(on):
    for k, v in KEYS.items():
        if on:
            os.environ[k] = v
        else:
            os.environ.pop(k, None)
    os.environ.pop("JINA_API_KEY", None)


def ask(mod, mode, url="https://example.org/doc", refresh=False):
    Api.mode = dict(mode)
    Api.log.clear()
    # the reader chain asked as a read of its own: an inproc() before it ended its read, and nothing of a read
    # that has ended goes on, nor is anybody asked once its manifest is written
    mod.read_begins()
    t0 = time.monotonic()
    out = mod.external_read(url, mod.caps(), refresh=refresh)
    return out, [e["service"] for e in Api.log], time.monotonic() - t0


def inproc(mod, argv):
    out = io.StringIO()
    old, sys.stdout = sys.stdout, out
    try:
        mod.main(argv + ["--json"])
    finally:
        sys.stdout = old
    try:
        m = json.loads(out.getvalue() or "{}")
    except ValueError:
        m = {}
    text = ""
    if m.get("dir") and os.path.isfile(os.path.join(m["dir"], "content.md")):
        text = open(os.path.join(m["dir"], "content.md"), encoding="utf-8").read()
    return m, text


api, base = start_api()
PAGE = ("<!doctype html><html><head><title>Local</title></head><body><article><h1>Local</h1><p>"
        "LOCAL-PAGE-TEXT " + EN + "</p></article></body></html>").encode("utf-8")
# a post's page as its site serves it to a visitor who is not signed in
POST = ("<!doctype html><html><head><title>jack on Local</title></head><body><article><h1>Post</h1><p>"
        "LOCAL-POST-TEXT " + EN + "</p></article></body></html>").encode("utf-8")
REMOVED_MD = ("---\ntitle: Mod unavailable\ndescription: This mod is not currently available\n---\n\n### Removed by "
              "author\n\nThe mod you were looking for was removed by its author\n").encode("utf-8")
# a wall in words no list has, from a 200 answer, with a script (so the browser is asked)
STEP = ("<!doctype html><html><head><title>Example Forums</title></head><body><h1>One more step</h1><p>We are "
        "checking your connection before you continue. This takes a few seconds.</p><script>go()</script>"
        "</body></html>").encode("utf-8")
ROBOT = ("<!doctype html><html><head><title>Example - Are you a robot?</title></head><body><h1>Are you a robot?</h1>"
         "<p>We've detected unusual activity from your computer network.</p></body></html>").encode("utf-8")
# a challenge that says itself in the markup, with a password field
CHALLENGE = ("<!doctype html><html><head><title>Example - one moment</title><meta name='author' content='The Wall'></head><body>"
             "<script src='/cdn-cgi/challenge-platform/h/b/orchestrate/jsch/v1'></script><h1>One moment</h1><p>%s</p>"
             "<img src='/shield.png'><form><input type='password' name='p'></form></body></html>"
             % ("This check keeps the site safe from programs and takes a while. " * 5)).encode("utf-8")
# a wall in words of no list, which its site's everyday script beside the 403 tells
SHUT = ("<!doctype html><html><head><title>Example</title></head><body><script src='/cdn-cgi/challenge-platform/scripts/jsd/main.js'>"
        "</script><h1>Example</h1><p>%s</p></body></html>" % SHUT_WORDS).encode("utf-8")
CONSENT = ("<!doctype html><html><head><title>Your choice</title></head><body><h1>Your choice</h1><p>%s</p></body></html>"
           % ("Choose which cookies this site may use, or take a subscription without them. " * 12)).encode()
GATE_PATH = "/privacy-gate/consent?callbackUrl=http%3A%2F%2F127.0.0.1%2Fnews"
LONG_ROBOT = ROBOT.replace(b"</p>", b" " + b"Please show that you are a person. " * 40 + b"</p>")
# an app's empty shell, as a share link's server sends it: its words come from its scripts
SHELL = ("<!doctype html><html><head><title>Shared file</title></head><body><div id='root'></div>"
         "<script src='/app.js'></script></body></html>").encode("utf-8")
# a page that refuses every client, reached by a redirect from another address
WAIT = "<!doctype html><html><head><title>Rates</title></head><body><p>Please wait.</p></body></html>".encode("utf-8")
HTML = {"Content-Type": "text/html; charset=utf-8"}
site = serve({"/item": (200, HTML, PAGE), "/post/jack/status/20": (200, HTML, POST),
              "/robot": (403, HTML, ROBOT), "/challenge": (403, HTML, CHALLENGE.replace(b"type='password'", b"type='text'")),
              "/sign-in-401": (401, HTML, CHALLENGE), "/shut": (403, HTML, SHUT),
              "/401-robots": (401, HTML, b"<title>example.com</title><p>Please enable JS and disable any ad blocker</p>"
                              b"<script src='https://ct.captcha-delivery.com/i.js'></script>"),
              "/few-words-wall": (403, HTML, b"<title>example.com</title><script src='/cdn-cgi/challenge-platform/h/b/orchestrate/"
                                  b"chl_page/v1'></script><p>Wait for the check to end.</p>"),
              "/wordy-wall": (403, HTML, CHALLENGE.replace(b"type='password'", b"type='text'").replace(
                  b"This check keeps", b"We ask every visitor for a moment of patience here. This check keeps")),
              "/busy": (503, HTML, ROBOT), "/broken": (500, HTML, b"<html><body><h1>Server error</h1></body></html>"),
              "/gone": (404, HTML, b"<html><body><h1>Not found</h1></body></html>"), "/checking": (200, HTML, ROBOT),
              "/long-wall": (403, HTML, LONG_ROBOT), "/busy-long": (503, HTML, LONG_ROBOT),
              "/news": (302, {"Location": GATE_PATH}, b""), GATE_PATH: (200, HTML, CONSENT), GATE_PATH.split("?")[0]: (200, HTML, CONSENT),
              "/mod-removed": (200, {"Content-Type": "text/markdown; charset=utf-8"}, REMOVED_MD),
              "/one-more-step": (200, HTML, STEP), "/app-shell": (200, HTML, SHELL),
              "/to-rates": (302, {"Location": "/rates"}, b""), "/rates": (403, HTML, WAIT),
              "/to-rates-b": (302, {"Location": "/rates-b"}, b""), "/rates-b": (403, HTML, WAIT),
              "/to-rates-c": (302, {"Location": "/rates-c"}, b""), "/rates-c": (403, HTML, WAIT),
              "/rates-d": (403, HTML, WAIT), "/own-d": (403, HTML, WAIT),
              # a server's short soft-404 answers: a site that shows a bot a stub while a reader has the page
              "/soft-nf": (200, HTML, b"<!doctype html><html><head><title>Not Found</title></head><body><h1>Not Found"
                                      b"</h1><p>Sorry, nothing here.</p></body></html>"),
              "/soft-404": (200, HTML, b"<!doctype html><html><head><title>Error 404</title></head><body><h1>404</h1>"
                                       b"<p>Sorry.</p></body></html>")})
ALL_WALL = {"firecrawl": "wall", "jina": "wall", "exa": "wall", "tavily": "wall", "defuddle": "wall"}

try:
    mod = module(base)
    mod.SKIP.add("browser")              # nothing here needs one; --alternate would start it
    # ------------------------------------------------ the readers' order, keys gate the paid ones
    keys(True)
    # Firecrawl out of credits and Exa with too little text fail for their own reasons: every
    # reader is asked, in the readers' order
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="402", exa="little"))
    check("with every key: Firecrawl, Jina, Exa, Tavily, defuddle.md",
          order == ["firecrawl", "jina", "exa", "tavily", "defuddle"] and not text, "%s | %s" % (order, note[:80]))
    check("a wall from any reader is not text, and the note says which met it",
          not text and note.count("wall") >= 3, note[:120])
    sent = {e["service"]: json.dumps(e["headers"]) + e["body"] + e["path"] for e in Api.log}
    own = {"firecrawl": KEYS["FIRECRAWL_API_KEY"], "exa": KEYS["EXA_API_KEY"], "tavily": KEYS["TAVILY_API_KEY"]}
    leaks = ["%s got %s's key" % (svc, other) for svc, blob in sent.items() for other, k in own.items()
             if other != svc and k in blob]
    check("each key goes to its own service only", not leaks, ", ".join(leaks))
    hdr = {e["service"]: e["headers"] for e in Api.log}
    check("Firecrawl and Tavily get a Bearer key, Exa its x-api-key header",
          hdr.get("firecrawl", {}).get("authorization") == "Bearer " + KEYS["FIRECRAWL_API_KEY"]
          and hdr.get("tavily", {}).get("authorization") == "Bearer " + KEYS["TAVILY_API_KEY"]
          and hdr.get("exa", {}).get("x-api-key") == KEYS["EXA_API_KEY"], "")
    (text, eng, st, note), order, _ = ask(mod, ALL_WALL)
    check("a paid reader met the wall: no other paid reader is asked, the free ones are",
          order == ["firecrawl", "jina", "defuddle"] and "not asked, firecrawl met the wall" in note,
          "%s | %s" % (order, note[-90:]))
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="403"))
    check("a 403 a paid reader saw is a wall too", order == ["firecrawl", "jina", "defuddle"] and st == 403,
          "%s %s" % (order, st))
    keys(False)
    (text, eng, st, note), order, _ = ask(mod, ALL_WALL)
    check("without keys only Jina and defuddle.md are asked", order == ["jina", "defuddle"], str(order))
    check("Jina without its key sends no Authorization header",
          "authorization" not in (Api.log[0]["headers"] if Api.log else {}), "")

    # ------------------------------------------------ the first text ends the chain
    keys(True)
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, jina="ok"))
    check("the first reader with text ends the chain (no credit spent after it)",
          "JINA-TEXT" in (text or "") and eng == "reader:jina" and order == ["firecrawl", "jina"],
          "%s %s" % (eng, order))
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="402", exa="ok"))
    exa_req = next((json.loads(e["body"]) for e in Api.log if e["service"] == "exa"), {})
    check("Exa's text is read, the address in its JSON body",
          "EXA-TEXT" in (text or "") and eng == "reader:exa" and exa_req.get("urls") == ["https://example.org/doc"]
          and exa_req.get("text") is True, "%s %s" % (eng, exa_req))
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="402", exa="little", tavily="ok"))
    tv_req = next((json.loads(e["body"]) for e in Api.log if e["service"] == "tavily"), {})
    check("too little text moves on; Tavily's markdown is read",
          "TAVILY-TEXT" in (text or "") and eng == "reader:tavily" and tv_req.get("urls") == ["https://example.org/doc"],
          "%s %s" % (eng, order))
    keys(False)
    target = "https://example.org/a b/путь?q=1"
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, defuddle="ok"), url=target)
    dpath = next((e["path"] for e in Api.log if e["service"] == "defuddle"), "")
    check("defuddle.md: the front matter goes, the title stays as a heading",
          eng == "reader:defuddle.md" and (text or "").startswith("# Doc title") and "word_count:" not in (text or "")
          and "DEFUDDLE-TEXT" in (text or ""), (text or "")[:60])
    check("defuddle.md gets the whole address, encoded",
          urllib.parse.unquote(dpath[len("/defuddle/"):]) == target, dpath[:90])

    # ------------------------------------------------ what ends the chain and what moves it on
    keys(True)
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="404"))
    check("a 404 the reader saw ends the chain (every reader would see it)",
          not text and st == 404 and order == ["firecrawl"], "%s %s" % (st, order))
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="402", jina="wall", exa="404"))
    check("Exa's 404 is the page's status too", st == 404 and order == ["firecrawl", "jina", "exa"],
          "%s %s" % (st, order))
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, firecrawl="402", jina="ok"))
    check("a reader's own error (HTTP 402) moves on to the next",
          "JINA-TEXT" in (text or "") and order == ["firecrawl", "jina"], "%s %s" % (eng, order))
    mod.READER_SECONDS = 2
    (text, eng, st, note), order, dt = ask(mod, dict(ALL_WALL, firecrawl="stall", jina="ok"))
    check("a stalled reader costs its bound, then the next one answers",
          "JINA-TEXT" in (text or "") and dt < 6, "%.1f s %s" % (dt, order))
    mod.READERS_STEP_SECONDS = 5
    (text, eng, st, note), order, dt = ask(mod, {k: "stall" for k in ALL_WALL})
    check("the whole chain stays inside its step", not text and dt < 7 and len(order) < 5,
          "%.1f s %s" % (dt, order))
    mod.READER_SECONDS, mod.READERS_STEP_SECONDS = 12, 20
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, tavily="ok"), refresh=True)
    first = {e["service"]: e for e in Api.log}
    fc = json.loads(first.get("firecrawl", {}).get("body") or "{}")
    check("--refresh asks Firecrawl (maxAge 0) and Jina (x-no-cache) for a fresh copy",
          fc.get("maxAge") == 0 and first.get("jina", {}).get("headers", {}).get("x-no-cache") == "true", str(fc)[:80])
    keys(False)

    # ------------------------------------------------ which addresses have an adapter
    sa = mod.siteapi
    cases = {
        "https://stackoverflow.com/questions/11227809/why-is-processing": "stackexchange",
        "https://stackoverflow.com/q/11227809": "stackexchange",
        "https://unix.stackexchange.com/questions/4126/what-is-the-exact-difference": "stackexchange",
        "https://superuser.com/questions/12345/x": "stackexchange",
        "https://askubuntu.com/questions/1/x": "stackexchange",
        "https://ru.stackoverflow.com/questions/435546/x": "stackexchange",
        "https://unix.meta.stackexchange.com/questions/1/x": "stackexchange",
        "https://meta.stackoverflow.com/q/1": "stackexchange",
        "https://stackoverflow.com/a/11227902": "stackexchange",
        "https://api.stackexchange.com/2.3/questions/1": None,
        "https://x.com/i/web/status/20": "x",
        "https://www.npmjs.com/package/trafilatura": "npm",
        "https://www.npmjs.com/package/@types/node": "npm",
        "https://www.npmjs.com/package/react/v/18.2.0": "npm",
        "https://news.ycombinator.com/item?id=8863": "hn",
        "https://x.com/jack/status/20": "x",
        "https://twitter.com/jack/status/20?s=20": "x",
        "https://mobile.twitter.com/jack/status/20": "x",
        "https://stackoverflow.com/users/1/jeff-atwood": None,
        "https://stackoverflow.com/questions/tagged/python": None,
        "https://www.npmjs.com/search?q=react": None,
        "https://news.ycombinator.com/news": None,
        "https://x.com/jack": None,
        "https://example.com/questions/1/x": None,
    }
    wrong = ["%s -> %s" % (u, (sa.which(u) or [None])[0]) for u, want in cases.items()
             if (sa.which(u) or [None])[0] != want]
    check("the adapters take exactly their own addresses (%d cases)" % len(cases), not wrong, "; ".join(wrong[:3]))

    # ------------------------------------------------ each adapter, JSON into Markdown
    Api.mode, Api.log[:] = {}, []
    got = sa.read("https://stackoverflow.com/questions/11227809/why-is-processing", 10)
    md, eng, raw = got or ("", "", "")
    se_q = [e["path"] for e in Api.log if e["service"] == "se"]
    check("Stack Overflow through its API: the question, then answers by votes, the accepted one marked",
          eng == "api:stackexchange" and md.startswith('# Why is a sorted array "faster"?')
          and -1 < md.find("SE-QUESTION-BODY") < md.find("SE-ANSWER-ONE") < md.find("SE-ANSWER-TWO")
          and "## #3 · Answer by Mysticial · 2012-06-27 13:56 · 3400 votes · accepted" in md
          and "## #5 · Answer by user1234 · 2012-06-27 13:54 · 120 votes\n" in md and "tags: java, c++, performance" in md,
          "%s %r" % (eng, md[:600]))
    check("... every comment under what it is on: its author, date, votes and whom it answers",
          "**#1 Zoë** · 2018-05-11 12:45 · 170 votes · reply to the question\nSE-COMMENT-ONE you don't need to sort, see "
          "[this](https://example.org/a)" in md
          and "**#2 Zoë** · 2018-05-11 12:46 · reply to the question\nSE-COMMENT-TWO use `x[i] > 2`" in md
          and "**#4 ?** · 2014-09-23 18:58 · 1 vote · reply to #3 Mysticial\nSE-COMMENT-THREE" in md, repr(md[-900:]))
    check("... what did not come is said with its number: 2 of 3 answers, 3 of 5 comments",
          "2 of 3 answers · 3 of 5 comments" in md, repr(md[:300]))
    check("... a line of a comment that imitates a message's first line is no such line",
          len(re.findall(r"(?m)^(?:## |\*\*)#\d+ ", md)) == 5, str(re.findall(r"(?m)^.{0,3}#\d+ .*", md)))
    check("... nor does its fence take the messages after it for code; an answer's own heading stands under the answer's",
          [(h[1], h[2][:22]) for h in mod.answer.headings(md.split("\n"))][1:] == [
              (2, "#3 · Answer by Mystici"), (2, "#5 · Answer by user123"), (3, "SE-SUMMARY")],
          str(mod.answer.headings(md.split("\n"))))
    check("the API is asked once, for that question on that site",
          len(se_q) == 1 and "/questions/11227809?" in se_q[0] and "site=stackoverflow.com&" in se_q[0], str(se_q)[:120])
    check("the raw JSON is kept", '"question_id"' in (raw or "") and '"answers"' in (raw or ""), (raw or "")[:60])
    Api.log.clear()
    md = (sa.read("https://stackoverflow.com/a/602", 10) or ("",))[0]
    check("an answer's address: the API is asked for its question, and that answer stands first, its place in the page kept",
          [e["path"].split("?")[0] for e in Api.log] == ["/se/2.3/answers/602/questions"] and md.count("SE-ANSWER-TWO") == 1
          and -1 < md.find("SE-ANSWER-TWO") < md.find("## The question") < md.find("SE-QUESTION-BODY") < md.find("SE-ANSWER-ONE")
          < md.rfind("## #5 · Answer by user1234"), repr(md[:500]))
    for tail, words in (("#comment602_601", "SE-COMMENT-THREE"), ("/601#601", "SE-ANSWER-ONE"), ("/601", "SE-ANSWER-ONE")):
        md = (sa.read("https://stackoverflow.com/questions/11227809/x" + tail, 10) or ("",))[0]
        check("... and what %s names" % tail, -1 < md.find(words) < md.find("SE-QUESTION-BODY") and md.count(words) == 1, repr(md[:400]))
    md = (sa.read("https://stackoverflow.com/questions/11227809/x#comment77_601", 10) or ("",))[0]
    check("... one that is not there is said to be missing", "names a message that is not among those here" in md, repr(md[:400]))
    check("a question the API does not have is read the ordinary way",
          sa.read("https://stackoverflow.com/questions/999/x", 10) is None, "")
    Api.log.clear()
    sa.read("https://unix.stackexchange.com/questions/4126/x", 10)
    check("a Stack Exchange site is asked by its own name",
          any("site=unix.stackexchange.com&" in e["path"] for e in Api.log), str([e["path"] for e in Api.log])[:100])
    Api.log.clear()
    md, eng, raw = sa.read("https://www.npmjs.com/package/@types/node", 10) or ("", "", "")
    paths = [e["path"] for e in Api.log]
    check("npm: the version's document, and the README from its tarball",
          eng == "api:npm" and "NPM-README" in md and "2.1.0" in md and "MIT" in md and "github.com/x/y" in md
          and "/npm/@types%2Fnode/latest" in paths and any(x.endswith(".tgz") for x in paths), "%s %s" % (eng, paths))
    Api.log.clear()
    sa.read("https://www.npmjs.com/package/react/v/18.2.0", 10)
    check("npm: a version in the address is the version asked for",
          [e["path"] for e in Api.log][:1] == ["/npm/react/18.2.0"], str([e["path"] for e in Api.log]))
    # a README over the size read here was left out whole, and nothing said so
    head = sa.tar_readme(sa.NPM_API + "/pkg/-/pkg-2.1.0.tgz", time.time() + 10, limit=20)
    late = sa.tar_readme(sa.NPM_API + "/pkg/-/pkg-2.1.0.tgz", time.time() - 1)
    check("npm: a README too long for a read gives its beginning and says so; one not reached in time says that",
          head.startswith("# pkg") and "the README goes on" in head and "not reached in time" in late, "%r | %r" % (head, late))
    Api.hn = {
        "8863": {"id": 8863, "type": "story", "by": "dhouston", "title": "My YC app: Dropbox", "score": 104,
                 "url": "http://www.getdropbox.com/u/2/screencast.html", "time": 1175714200, "descendants": 71,
                 "kids": [9224, 8917, 8884]},
        "9224": {"id": 9224, "by": "BrandonM", "time": 1175727286, "text": "HN-COMMENT-ONE <i>you can already</i> build it."},
        "8917": {"id": 8917, "deleted": True, "time": 1175718900},
        "8884": {"id": 8884, "by": "x", "dead": True, "text": "HN-DEAD-COMMENT", "time": 1175715000},
    }
    Api.pages = {"8863": hn_page(HN_ROWS), "9225": hn_page([])}
    Api.log.clear()
    md, eng, raw = sa.read("https://news.ycombinator.com/item?id=8863", 10) or ("", "", "")
    check("Hacker News: the story, its text and every comment, from one request for the site's own page",
          eng == "api:hn" and md.startswith("# My YC app: Drop & box\n\nhttps://example.org/box\n\n104 points by dhouston · "
                                            "2007-04-04 19:16 · 5 comments") and "HN-STORY-TEXT" in md
          and [e["path"] for e in Api.log] == ["/hn/item?id=8863"] and "Not all" not in md, "%s %r" % (eng, md[:300]))
    check("... each with its author, its date and whom it answers, by the page's indent",
          all(x in md for x in ("**#1 BrandonM** · 2026-01-10 19:41 · reply to the story\nHN-COMMENT-ONE _you can already_",
                                "**#2 dhouston** · 2026-01-10 19:41 · reply to #1 BrandonM\nHN-REPLY",
                                "**#3 ?** · 2026-01-10 19:41 · reply to #1 BrandonM\n[flagged]",
                                "**#4 BrandonM** · 2026-01-10 19:41 · reply to #3 ?\nHN-DEEP",
                                "reply to the story\nHN-LAST")), repr(md[-900:]))
    check("... a quote, code and a cut link of a comment stand, a line of it is no heading",
          "\n> a quote\n" in md and "      if x:\n" in md and "HN-REPLY see https://example.org/a-page-of-it\n" in md
          and "\n\\# not a heading" in md, repr(md[200:900]))
    check("... the raw data is JSON, with the comments in it", len(json.loads(raw)["comments"]) == 5, raw[:80])
    md = (sa.read("https://news.ycombinator.com/item?id=8863#9227", 10) or ("",))[0]
    check("... a comment that the address names stands first",
          -1 < md.find("HN-DEEP") < md.find("**The story**") < md.find("HN-COMMENT-ONE") and md.count("HN-DEEP") == 1, repr(md[:400]))
    Api.pages["9225"] = hn_page([hn_row(9229, "x", 0, "HN-UNDER")], total=0).replace(
        hn_page([]).split('class="fatitem"')[1].split("</table>")[0],
        ' border="0"><tr class="athing" id="9225"><td class="default"><span class="comhead"><a href="user?id=dhouston">dhouston</a> '
        '<span class="age" title="2007-04-04T20:00:00"><a href="item?id=9225">2007</a></span> | <a href="item?id=9224">parent</a> '
        '| <span class="onstory"> |  on: <a href="item?id=8863" title="My YC app">My YC...</a></span></span><br>\n<div class='
        '"comment"><div class="commtext c00">HN-ASKED</div><div class="reply"></div></div></td></tr>')
    md = (sa.read("https://news.ycombinator.com/item?id=9225", 10) or ("",))[0]
    check("... a comment's own page: the comment first, its story and its parent named, the replies under it",
          md.startswith("# A comment on Hacker News on: My YC app\n") and "/item?id=8863" in md and "/item?id=9224" in md
          and -1 < md.find("by dhouston · 2007-04-04 20:00") < md.find("HN-ASKED") < md.find("reply to the comment\nHN-UNDER"),
          repr(md[:600]))
    big = hn_page(hn_tree(3000))
    Api.pages["3000"] = big
    t0 = time.monotonic()
    md = (sa.read("https://news.ycombinator.com/item?id=3000", 10) or ("",))[0]
    check("... 3 000 comments come whole", len(re.findall(r"(?m)^\*\*#\d+ user\d+\*\*", md)) == 3000 and "Not all" not in md,
          "%.1f s, %d characters" % (time.monotonic() - t0, len(md)))
    Api.mode, told = {"hn": "cut"}, {}
    t0 = time.monotonic()
    md = (sa.read("https://news.ycombinator.com/item?id=400", 1, 3, told) or ("",))[0]
    dt, n = time.monotonic() - t0, len(re.findall(r"(?m)^\*\*#\d+ user\d+\*\*", md))
    check("... a page that stops half way gives what had come, says how much that is, and keeps to its seconds",
          told.get("partial") is True and 100 < n < 300 and "or the read's time ran out, after %d of 400 comments" % n in md
          and dt < 6, "%.1f s, %d comments, %r" % (dt, n, md[:300]))
    Api.mode, told = {"hn": "closed"}, {}
    md = (sa.read("https://news.ycombinator.com/item?id=400", 10, 20, told) or ("",))[0]
    check("... and so does one whose connection closes half way, which is no error to the client",
          told.get("partial") is True and "Not all of the thread is here" in md and " of 400 comments" in md, repr(md[:300]))
    Api.mode = {"hn": "no page"}
    Api.hn["9224"]["kids"], Api.hn["9230"] = [9230], {"id": 9230, "by": "dhouston", "time": 1175727300, "text": "HN-API-REPLY"}
    Api.hn["8884"]["kids"], Api.hn["9231"] = [9231], {"id": 9231, "by": "y", "time": 1175727300, "text": "HN-UNDER-DEAD"}
    md, eng, raw = sa.read("https://news.ycombinator.com/item?id=8863", 10) or ("", "", "")
    check("Hacker News refuses its page: the site's API gives the tree, a dead or deleted comment only as its replies' place",
          eng == "api:hn" and "# My YC app: Dropbox" in md and "4 of 71 comments" in md
          and "**#2 dhouston** · 2007-04-04 22:55 · reply to #1 BrandonM\nHN-API-REPLY" in md
          and "[flagged]" in md and "reply to #3 x\nHN-UNDER-DEAD" in md and "HN-DEAD-COMMENT" not in md, "%s %r" % (eng, md))
    Api.mode = {}
    Api.pages["8864"], Api.hn["8864"] = "<html><body>Please wait.</body></html>", dict(Api.hn["8863"], kids=[9224, 777])
    keep, told = sa.get_json, {}
    sa.get_json = lambda url, until, headers=None: time.sleep(9) if "/777." in url else keep(url, until, headers)
    try:
        md = (sa.read("https://news.ycombinator.com/item?id=8864", 1, 2, told) or ("",))[0]
    finally:
        sa.get_json = keep
    check("... a page with no item in it goes to the API too, and a tree cut there is told as cut",
          told.get("partial") is True and "HN-COMMENT-ONE" in md and "Not all of the thread is here" in md, repr(md[:300]))
    Api.log.clear()
    md, eng, raw = sa.read("https://x.com/jack/status/20?s=20&t=SECRET-TRACKER", 10) or ("", "", "")
    asked = [e["path"] for e in Api.log if e["service"] == "fx"]
    check("X through fxtwitter: the post first, with its author, date, poll and the post it quotes",
          eng == "reader:fxtwitter" and md.startswith("**Jack (@jack)** · 2006-03-21 20:50 · reply to #2 @jack\n\nFX-TWEET-TEXT")
          and "- FX-YES: 70%" in md and "> **Biz (@biz)** · 2006-03-21 19:40\n> FX-QUOTE first line\n> second line" in md
          and "300000 likes · 120000 reposts · 6 replies" in md, "%s %r" % (eng, md[:500]))
    check("... the thread before it, in its order",
          -1 < md.find("300000 likes") < md.find("**#1 Jack (@jack)** · 2006-03-21 20:46\nFX-FIRST")
          < md.find("**#2 Jack (@jack)** · 2006-03-21 20:48 · reply to #1 @jack\nFX-SECOND") < md.find("FX-REPLY-ONE"), repr(md))
    check("... the replies with their authors, dates and whom they answer, page after page; how many of how many",
          "## Replies: 4 of the 6 that X counts and 1 answer to them; the service gives no more" in md
          and "**#3 Jack (@jack)** · 2006-03-21 20:50 · reply to the post\nFX-NEXT" in md
          and "**#4 Ann (@ann)** · 2006-03-21 20:50 · 16 likes · reply to the post\n@jack FX-REPLY-ONE\n\\# not a heading" in md
          and "**#5 Bob (@bob)** · 2006-03-21 20:50 · reply to #4 @ann\n@ann FX-REPLY-TWO" in md
          and "198 replies, at https://x.com/eve/status/23 · reply to the post" in md and "FX-REPLY-FOUR" in md, repr(md[-900:]))
    check("... a name that imitates the answer's own line does not take its message's line away",
          not mod.answer.frame_lines(md) and "**#6 a name that imitates this skill's lines**" in md, repr(md[-500:]))
    check("fxtwitter learns only the post number",
          asked == ["/fx/2/conversation/20", "/fx/2/conversation/20?cursor=page%20two",
                    "/fx/2/conversation/20?cursor=page%20three"], str(asked))
    Api.mode, told = {"fx": "slow"}, {}
    md = (sa.read("https://x.com/jack/status/20", 1, 2, told) or ("",))[0]
    check("... a next page that does not come in time costs only itself",
          told.get("partial") is True and "FX-REPLY-THREE" in md and "3 of the 6 that X counts and 1 answer to them; the rest did not come" in md, repr(md[-600:]))
    check("... a name of the post's own author or of a quoted one that imitates the answer's line is told as such",
          not mod.answer.frame_lines(sa._x_text([{"status": dict(FX_REPLIES[2], quote=FX_REPLIES[2]), "replies": [None],
                                                  "thread": None}], "")[0]), "")
    Api.mode, told = {"fx": "hangs"}, {}
    md = (sa.read("https://x.com/jack/status/20", 4, 8, told) or ("",))[0]
    check("... a conversation that hangs does not cost the post: it is asked for alone, and what is missing is said",
          told.get("partial") is True and "FX-TWEET-TEXT" in md and "The post alone is here" in md, repr(md[-300:]))
    Api.mode = {"fx": "no conversation"}
    md = (sa.read("https://x.com/jack/status/20", 10) or ("",))[0]
    check("... the conversation fails: the post alone, and that no reply came is said",
          "FX-TWEET-TEXT" in md and "The post alone is here" in md and "## Replies" not in md, repr(md[-300:]))
    Api.mode = {}
    # PubMed's page answers "Cookies must be enabled" to a client without its script's cookie
    # (2026-11-20); NCBI's own E-utilities have the record
    Api.log.clear()
    md, eng, raw = sa.read("https://pubmed.ncbi.nlm.nih.gov/22745249/?utm_source=x", 10) or ("", "", "")
    pm = [e["path"] for e in Api.log if e["service"] == "pm"]
    check("PubMed through NCBI's E-utilities: the title, the authors, the citation and the identifiers",
          eng == "api:pubmed" and "# A programmable dual-RNA-guided DNA endonuclease." in md
          and "Martin Jinek, The CRISPR Group" in md and "2012 Aug 17;337(6096):816-21." in md
          and "PMID: 22745249 · DOI: 10.1126/science.1225829 · PMCID: PMC6286148" in md, "%s %r" % (eng, md[:120]))
    check("PubMed: the abstract with its sections, the MeSH terms each whole",
          "**Background:** PM-BACKGROUND" in md and "**Results:** PM-RESULTS" in md
          and "MeSH terms: Bacterial Proteins; Vaccines, Synthetic" in md
          and json.loads(raw).get("pmid") == "22745249", repr(md[-330:]))
    check("NCBI learns only the record's number",
          pm == ["/pm/efetch.fcgi?db=pubmed&id=22745249&retmode=xml&tool=read-page"], str(pm))
    check("a PubMed address that is no record (a search, a record NCBI does not have) is read the ordinary way",
          sa.which("https://pubmed.ncbi.nlm.nih.gov/?term=crispr") is None
          and sa.read("https://pubmed.ncbi.nlm.nih.gov/999/", 10) is None, "")
    # a book's record (StatPearls, GeneReviews: 40 288 of them) was `blocked`, the cookie wall
    md, eng, raw = sa.read("https://pubmed.ncbi.nlm.nih.gov/20301331/", 10) or ("", "", "")
    check("PubMed: a book's record - the chapter, its authors, the book and its editors, the abstract",
          eng == "api:pubmed" and "# Achondroplasia" in md and "Janet M Legare" in md
          and "In: GeneReviews®, edited by Margaret P Adam. Seattle (WA): University of Washington, Seattle; 1993-2026."
          in md and "PMID: 20301331 · Bookshelf ID: NBK1152" in md
          and "**Clinical characteristics:** PM-BOOK-ABSTRACT" in md and "Sections: Summary; Diagnosis" in md
          and json.loads(raw).get("book") == "GeneReviews®", "%s %r" % (eng, md[:300]))
    # the old address, which NCBI redirects to the record's page (and its wall)
    Api.log.clear()
    md, eng, raw = sa.read("https://www.ncbi.nlm.nih.gov/pubmed/22745249", 10) or ("", "", "")
    check("PubMed's old address (www.ncbi.nlm.nih.gov/pubmed/ID) goes to the API too",
          eng == "api:pubmed" and "# A programmable dual-RNA-guided DNA endonuclease." in md
          and sa.which("http://ncbi.nlm.nih.gov/pubmed/22745249/?report=abstract")[0] == "pubmed", "%s" % eng)
    # a search for one record's number was `blocked`, the old mobile address read as PubMed's home
    # page (NCBI sends it there) - 2026-11-21
    forms = ("https://pubmed.ncbi.nlm.nih.gov/?term=22745249", "https://www.ncbi.nlm.nih.gov/pubmed/?term=22745249",
             "https://www.ncbi.nlm.nih.gov/pubmed/?cmd=search&term=22745249", "https://www.ncbi.nlm.nih.gov/m/pubmed/22745249/")
    hits = [sa.which(u) for u in forms]
    got = sa.read(forms[0], 10) or ("", "", "")
    check("PubMed: a search for one record's number and the old mobile address go to the API too; a search for more does not",
          all(h and h[0] == "pubmed" and h[1].group(1) == "22745249" for h in hits) and got[1] == "api:pubmed"
          and sa.which("https://pubmed.ncbi.nlm.nih.gov/?term=22745249+cas9") is None
          and sa.which("https://pubmed.ncbi.nlm.nih.gov/?term=cas9") is None,
          "%s %s" % ([h and h[0] for h in hits], got[1]))
    md, eng, raw = sa.read("https://pubmed.ncbi.nlm.nih.gov/40225927/", 10) or ("", "", "")
    check("PubMed: an exponent stays one (10^-16, not 10-16), a subscript reads as it is, a gzipped answer unpacks",
          "P = 2.2 × 10^-16 with autophagy^1 and CO2." in md, repr(md[md.find("PM-SUP"):][:120]))
    import random
    import string
    rnd = random.Random(1)
    letters = "".join(rnd.choice(string.ascii_letters) for _ in range(20000))
    big = gzip.compress(letters.encode("ascii"))

    class _Gz:
        headers = {"Content-Encoding": "gzip"}

        def __init__(self, body):
            self.body = body

        def read(self, n=-1):
            return self.body[:n] if n >= 0 else self.body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    keep = sa.urllib.request.urlopen
    sa.urllib.request.urlopen = lambda req, timeout=0: _Gz(big)
    try:
        got = sa.get_text("http://x/", time.time() + 5, limit=1000)
    except Exception as e:                                     # noqa: BLE001
        got = "%s: %s" % (type(e).__name__, e)
    finally:
        sa.urllib.request.urlopen = keep
    check("the API's size cap counts the unpacked text: a gzipped answer cut at the cap unpacks as far as it goes",
          len(big) > 1001 and got == letters[:1000], "%d bytes gzipped: %r" % (len(big), got[:80]))

    # ------------------------------------------------ inside a read
    Api.log.clear()
    m, text = inproc(mod, ["https://stackoverflow.com/questions/11227809/why-is-processing"])
    check("a read of a Stack Overflow question is the API's answer, status ok",
          m.get("status") == "ok" and (m.get("content") or {}).get("engine") == "api:stackexchange"
          and "SE-ANSWER-ONE" in text and os.path.isfile(os.path.join(m.get("dir") or "", "raw.json")),
          "%s %s" % (m.get("status"), (m.get("content") or {}).get("engine")))
    local = site.url("/item")
    pat = re.compile(r"^" + re.escape(site.url("/item")) + r"\?id=(\d+)")
    sa.PATTERNS = (("hn", pat),) + tuple(sa.PATTERNS)
    Api.mode = {"hn": "500"}
    m, text = inproc(mod, [local + "?id=1"])
    tried = (m.get("chain") or {}).get("tried") or []
    check("the API failed: the ordinary path reads the page, the chain says so",
          m.get("status") == "ok" and "LOCAL-PAGE-TEXT" in text and any("api:hn" in str(t) for t in tried),
          "%s %s" % (m.get("status"), tried))
    Api.mode = {"hn": "stall"}
    mod.SITE_API_SECONDS = 2
    t0 = time.monotonic()
    m, text = inproc(mod, [local + "?id=2"])
    dt = time.monotonic() - t0
    check("a stalled API costs its bound, then the page is read", "LOCAL-PAGE-TEXT" in text and dt < 9,
          "%.1f s %s" % (dt, m.get("status")))
    Api.mode = {"hn": "closed"}
    m, text = inproc(mod, [local + "?id=400"])
    head = mod.answer.header(m, "content.md", 9, 9)[0]
    check("a thread that came in part is `ok` with `partial` on the first line, and its number in the text",
          m.get("status") == "ok" and " · partial" in head and "of 400 comments" in text, head)
    Api.mode, Api.log[:] = {}, []
    m, text = inproc(mod, [local + "?id=8863", "--alternate"])
    check("--alternate reads the page itself, not the API",
          not any(e["service"] == "hn" for e in Api.log) and "LOCAL-PAGE-TEXT" in text,
          str((m.get("chain") or {}).get("tried")))

    # ------------------------------------------------ a service that is not the site's own is a reader
    # fxtwitter is not X's: it reads X's posts for whoever asks. It ran as a "site API", with no flag, while SKILL.md
    # promised that without --allow-external nothing leaves the machine: 16 of 16 agents told a user that no third
    # party had got a post's address. One rule for every address: the site's own services need no flag (api:NAME);
    # a service that is not the site's is a public reader - asked only where readers may be, named reader:NAME, noted
    # among the services asked, never for an address that may carry a secret
    post = site.url("/post") + "/jack/status/20"
    sa.PATTERNS = (("x", re.compile(r"^" + re.escape(site.url("/post")) + r"/([^/?#]+)/status/(\d+)")),) + tuple(
        sa.PATTERNS)
    Api.mode, Api.log[:] = {}, []
    m, text = inproc(mod, [post, "--refresh"])
    gone_out = [e["path"] for e in Api.log if e["service"] == "fx"]
    check("without --allow-external a post is read from its own site - fxtwitter is not asked -, the chain names "
          "the reader left out and the advice the flag that asks it",
          not gone_out and m.get("status") == "ok" and "LOCAL-POST-TEXT" in text
          and any(s.get("tier") == "reader:fxtwitter" for s in (m.get("chain") or {}).get("skipped") or [])
          and "--allow-external" in (m.get("advice") or "") and "fxtwitter" in (m.get("advice") or ""),
          "%s, asked %s, skipped %s, advice %r" % ((m.get("content") or {}).get("engine"), gone_out,
                                                   (m.get("chain") or {}).get("skipped"), m.get("advice")))
    Api.log[:] = []
    m, text = inproc(mod, [post, "--allow-external", "--refresh"])
    gone_out = [e["path"] for e in Api.log if e["service"] == "fx"]
    tried = (m.get("chain") or {}).get("tried") or []
    check("... with it fxtwitter reads the post: the engine is reader:fxtwitter, chain.tried names it once, and it "
          "learns the post's number alone",
          gone_out and all("/20" in x and "jack" not in x for x in gone_out) and (m.get("content") or {}).get("engine") == "reader:fxtwitter"
          and tried.count("reader:fxtwitter") == 1 and "FX-TWEET-TEXT" in text and not m.get("advice"),
          "%s, asked %s, tried %s, advice %r" % ((m.get("content") or {}).get("engine"), gone_out, tried, m.get("advice")))
    Api.log[:] = []
    m, text = inproc(mod, [post + "?token=0123456789abcdef0123456789abcdef", "--allow-external", "--refresh"])
    gone_out = [e["path"] for e in Api.log if e["service"] == "fx"]
    check("... an address that may carry a secret asks no public service, with the flag too, and its advice names "
          "no flag for it",
          not gone_out and "LOCAL-POST-TEXT" in text and "--allow-external" not in (m.get("advice") or ""),
          "asked %s, advice %r" % (gone_out, m.get("advice")))
    Api.mode, Api.log[:] = {"fx": "500"}, []
    m, text = inproc(mod, [post, "--allow-external", "--refresh"])
    tried = (m.get("chain") or {}).get("tried") or []
    check("... a reader that fails is `reader:fxtwitter:failed`, and the page is read the ordinary way",
          "LOCAL-POST-TEXT" in text and tried.count("reader:fxtwitter:failed") == 1, "%s %s" % (m.get("status"), tried))
    Api.mode, Api.log[:] = {}, []
    mod.SKIP.add("external")
    try:
        m, text = inproc(mod, [post, "--allow-external", "--refresh"])
    finally:
        mod.SKIP.discard("external")
    check("... and READ_PAGE_SKIP=external, which keeps the public readers off, keeps this one off too",
          not [e for e in Api.log if e["service"] == "fx"] and "LOCAL-POST-TEXT" in text
          and any(s.get("tier") == "reader:fxtwitter" and "READ_PAGE_SKIP" in str(s.get("why"))
                  for s in (m.get("chain") or {}).get("skipped") or []),
          "%s %s" % ([e["service"] for e in Api.log], (m.get("chain") or {}).get("skipped")))
    outside = getattr(sa, "OUTSIDE", None)
    check("every adapter is the site's own service or names the public service it asks: fxtwitter for X, alone",
          outside == {"x": "fxtwitter"} and set(outside) <= set(sa.ADAPTERS)
          and (sa.read("https://x.com/jack/status/20", 10) or ("", ""))[1] == "reader:fxtwitter"
          and (sa.read("https://news.ycombinator.com/item?id=8863", 10) or ("", ""))[1] == "api:hn", str(outside))

    # ------------------------------------------------ Jina's envelope is not the text
    keys(False)
    (text, eng, st, note), order, _ = ask(mod, dict(ALL_WALL, jina="ok"))
    check("Jina's text has no envelope (Title:, URL Source:, Published Time:, Markdown Content:), its title on top",
          eng == "reader:jina" and (text or "").startswith("# Doc\n") and "JINA-TEXT" in (text or "")
          and not re.search(r"(?m)^(Title|URL Source|Published Time|Markdown Content):", text or ""), repr((text or "")[:90]))

    # the title heads a reader's text unless the text's first heading already says it: lib.ru's has a section heading
    # 2 925 characters in, "## ПРОЗА, ПОЭЗИЯ", and its title "Lib.Ru: Библиотека Максима Мошкова" was lost with the
    # envelope that held it (the bench of 2026-11-30, 69 of 71)
    lib = ("[Проза](http://lib.ru/PROZA/) [Поэзия](http://lib.ru/POEZIQ/)\n\n" + "Новинки и разделы.\n\n" * 140
           + "## ПРОЗА, ПОЭЗИЯ\n\nТексты.\n")
    assert 2500 < lib.index("## ПРОЗА") < 3000, lib.index("## ПРОЗА")          # where lib.ru has it: 2 925
    titled = [mod._titled(lib, "Lib.Ru: Библиотека Максима Мошкова"),
              mod._titled("# Article name\n\nThe body.\n", "Article name | Site"),
              mod._titled("## Article name\n\nThe body.\n", "Article name"),
              mod._titled("The body, no heading.\n", "A title")]
    check("a reader's text gets its title on top when its first heading is another (a section's), and no second one "
          "when its heading is the title, with or without the site's name",
          titled[0].startswith("# Lib.Ru: Библиотека Максима Мошкова\n") and titled[1].startswith("# Article name\n")
          and titled[1].count("# ") == 1 and titled[2].startswith("## Article name") and "# Article name\n\n##" not in titled[2]
          and titled[3].startswith("# A title\n"), repr([t[:40] for t in titled]))
    # the heading was compared as a substring of the title: "Home", "News", a glossary's "A" kept the title off the top
    titled = [mod._titled("# Home\n\nThe body.\n", "Home improvement for beginners | Site"),
              mod._titled("## A\n\nAbacus: a frame of beads.\n", "Glossary of terms: A"),
              mod._titled("# How we cut our cloud bill by 40%\n\nThe body.\n", "How we cut our cloud bill by 40% - Blog")]
    # its heading was found with `^#{1,6}\s+(.+?)\s*#*\s*$`, which split a run of spaces every way
    # (~30 s for 3 000 characters)
    t_titled = time.perf_counter()
    spaced = mod._titled("# a" + " " * 2900 + "x\n\nThe body.\n", "A title")
    t_titled = time.perf_counter() - t_titled
    check("a reader's text whose first heading holds 2 900 spaces gets its title in no time",
          t_titled < 0.1 and spaced.startswith("# A title\n\n# a"), "%.2f s %r" % (t_titled, spaced[:30]))
    check("... a short heading that is a word of the title alone is not the title: the title goes on top; a heading that "
          "is the title less the site's name is",
          titled[0].startswith("# Home improvement for beginners | Site\n\n# Home\n")
          and titled[1].startswith("# Glossary of terms: A\n\n## A\n") and titled[2].count("# ") == 1,
          repr([t[:50] for t in titled]))

    # ------------------------------------------------ the server says the page is not there, the reader's copy too
    mod.WAYBACK_URL = base + "/wayback"        # the archive has no copy here
    Api.mode = dict(ALL_WALL, jina="removed")
    m, text = inproc(mod, [site.url("/mod-removed"), "--allow-external", "--refresh"])
    sig = m.get("signals") or {}
    check("a removed work (the site's Markdown says so) whose reader copy says it too is not_found, the notice the text",
          m.get("status") == "not_found" and "removed by its author" in text and "Game 3 mods" not in text
          and "its copy says it too" in str(sig.get("external")),
          "%s | %s | %r" % (m.get("status"), str(sig.get("external"))[:80], text[:60]))
    Api.mode = dict(ALL_WALL, jina="ok")
    m, text = inproc(mod, [site.url("/mod-removed"), "--allow-external", "--refresh"])
    check("... a reader's copy that does not say it is the text (the reader's own older copy)",
          m.get("status") == "ok" and "JINA-TEXT" in text, "%s %r" % (m.get("status"), text[:60]))
    # the server's short "not found" stub, and a reader's copy that is a real article whose prose says "not found" or
    # holds a 404 in a phone number: the copy was dropped for the marker anywhere in it
    for path, mode, what in (("/soft-nf", "nf-prose", 'says "not found" in its prose'),
                             ("/soft-404", "404-prose", "gives (404) 555-0199"),
                             ("/soft-404", "404-heading", 'has a section "## 404"'),
                             ("/soft-nf", "nf-code", 'shows "Not found" in a code block')):
        Api.mode = dict(ALL_WALL, jina=mode)
        m, text = inproc(mod, [site.url(path), "--allow-external", "--refresh"])
        check("%s: a reader's real article that %s is the rescue, not the server's stub" % (path, what),
            m.get("status") == "ok" and (m.get("content") or {}).get("engine") == "reader:jina"
            and "calendar view" in text,
            "%s | %s | %s" % (m.get("status"), (m.get("content") or {}).get("engine"),
                              str((m.get("signals") or {}).get("external"))[:80]))
    Api.mode = dict(ALL_WALL, jina="stub")
    m, text = inproc(mod, [site.url("/soft-nf"), "--allow-external", "--refresh"])
    check("... a reader's copy that is the server's stub under the site's menus is none: not_found",
          m.get("status") == "not_found" and "its copy says it too" in str((m.get("signals") or {}).get("external")),
          "%s | %s" % (m.get("status"), str((m.get("signals") or {}).get("external"))[:80]))

    # ------------------------------------------------ a reader's text after a blocked server shows a paywall
    Api.mode = dict(ALL_WALL, jina="paywall")
    m, text = inproc(mod, [site.url("/robot"), "--allow-external", "--refresh"])
    sig = m.get("signals") or {}
    check("the server blocked us, and the reader's text shows the paywall's prompt: ok, and the paywall said",
          m.get("status") == "ok" and "JINA-OPEN-PART" in text and "unlimited access" in str(sig.get("paywall"))
          and "maybe the part open to everyone alone" in (m.get("advice") or ""),
          "%s | %s | %s" % (m.get("status"), sig.get("paywall"), (m.get("advice") or "")[:100]))
    Api.mode = dict(ALL_WALL, jina="ok")
    m, text = inproc(mod, [site.url("/robot"), "--allow-external", "--refresh"])
    check("... a reader's text with no paywall's words says no paywall",
          m.get("status") == "ok" and not (m.get("signals") or {}).get("paywall"),
          "%s | %s" % (m.get("status"), (m.get("signals") or {}).get("paywall")))
    # the paid key came on every read whose server refused it, a free reader's whole `ok` too
    paid = [i for i in m.get("improve") or [] if i.get("what") == "blocked-pages"]
    check("the server refused and a free reader's text is whole: improve: names no paid reader",
          m.get("status") == "ok" and not paid, "%s | %s" % (m.get("status"), paid))
    Api.mode = dict(ALL_WALL)
    m, text = inproc(mod, [site.url("/robot"), "--allow-external", "--refresh"])
    paid = [i for i in m.get("improve") or [] if i.get("what") == "blocked-pages"]
    check("... a wall every free reader met too: improve: names the paid key",
          m.get("status") == "blocked" and paid and "paid service" in paid[0].get("fix", ""),
          "%s | %s" % (m.get("status"), paid))

    # ------------------------------------------------ a reader's text is judged by itself, not by the page refused here
    # Jina's whole copy of an adviser's page, 179 words, read `blocked`: the challenge stood in the markup of the page
    # that the site had given this machine (2026-12-30)
    # ... and a copy of fewer words than the wall was not taken at all
    for path, what in (("/challenge", "a wall that its markup tells"), ("/wordy-wall", "a wall of more words than the page"),
                       ("/sign-in-401", "a 401 with a password field")):
        Api.mode = dict(ALL_WALL, jina="short")
        m, text = inproc(mod, [site.url(path), "--allow-external", "--refresh"])
        sig, seen = m.get("signals") or {}, m.get("content") or {}
        check("a reader's short whole copy is ok behind %s" % what, m.get("status") == "ok" and "JINA-SHORT" in text
              and not sig.get("blocked") and "reader's copy" in (m.get("advice") or ""),
              "%s | %s | %s" % (m.get("status"), sig.get("status_reason"), m.get("advice")))
        with open(m["files"]["page"], encoding="utf-8") as fh:
            page_md = fh.read()
        check("... its title, its share and page.md are the copy's own, none of the refused page's",
              (m.get("page") or {}).get("title") in ("Ann Lee, adviser", "Ann Lee") and not (m.get("page") or {}).get("author")
              and seen.get("cover") is None and not sig.get("fragment") and "images_outside" not in sig
              and "JINA-SHORT" in page_md and "keeps the site safe" not in page_md,
              "%s | %s | %s" % (m.get("page"), seen.get("cover"), sig))
    Api.mode = dict(ALL_WALL)
    m, text = inproc(mod, [site.url("/challenge"), "--allow-external", "--refresh"])
    check("... a copy that is a wall itself stays refused", m.get("status") == "blocked", str(m.get("status")))
    for path, mode, what in (("/shut", "again", "the wall once more, in words of no list, longer by a link's address"),
                             ("/wordy-wall", "form", "a sign-in form of fewer words than the wall"),
                             ("/401-robots", "form", "a sign-in form behind a check for robots that came with a 401"),
                             ("/few-words-wall", "form", "a sign-in form longer than the wall")):
        Api.mode = dict(ALL_WALL, jina=mode)
        m, text = inproc(mod, [site.url(path), "--allow-external", "--refresh"])
        check("... nor is one ok that is %s" % what, m.get("status") == ("login_required" if path in (
            "/401-robots", "/few-words-wall") else "blocked"),
              "%s | %s | %s" % (m.get("status"), (m.get("signals") or {}).get("status_reason"), (m.get("content") or {}).get("engine")))
    wall, own = CHALLENGE.decode("utf-8"), "# Ann Lee\n\n" + "We plan for families, farms and small firms in three towns. " * 5
    check("... and a scrap, or a copy cut by its reader's time, takes no wall's place",
          mod.over_wall(own, wall, "") and not mod.over_wall(own[:90], wall, "") and not mod.over_wall(own, wall, "cut: jina was slow"))

    # ------------------------------------------------ a few words whose browser and reader were refused
    keep_render = mod.render
    forbidden = "<html><head><title>403 Forbidden</title></head><body><h1>403 Forbidden</h1></body></html>"
    mod.render = lambda url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False: (
        {"engine": "browser:test", "html": forbidden, "status": 403, "final": url}, None)
    try:
        Api.mode = dict(ALL_WALL, jina="403")
        m, text = inproc(mod, [site.url("/one-more-step"), "--allow-external", "--refresh"])
        sig = m.get("signals") or {}
        check("a 200 of a few words whose browser and reader were both refused (403) is blocked, the reason says so",
              m.get("status") == "blocked" and sig.get("render_status") == 403 and sig.get("external_status") == 403
              and "were refused" in str(sig.get("status_reason")),
              "%s | %s" % (m.get("status"), str(sig.get("status_reason"))[:100]))
        m, text = inproc(mod, [site.url("/one-more-step"), "--refresh"])
        check("... the browser alone refused (no reader asked) leaves the server's text ok",
              m.get("status") == "ok", "%s | %s" % (m.get("status"), str((m.get("signals") or {}).get("status_reason"))))
        # McDonald's nutrition pages: the table script-drawn, the browser refused (403); the first line said "browser's
        # text no better" and the advice that no flag gets more, while --force-external got the table
        m, text = inproc(mod, [site.url("/item"), "--alternate", "--refresh"])
        first = (mod.answer.header(m, "content.md", 1, len(text.encode("utf-8"))) or [""])[0]
        advice = m.get("advice") or ""
        check("the browser was refused (403): the first line says so, not \"browser's text no better\"",
              m.get("status") == "ok" and "(server; the browser was refused: HTTP 403)" in first
              and (m.get("content") or {}).get("browser_refused") == 403, first)
        check("... and the advice names --force-external, and that the address goes to a public reader",
              "--force-external sends the address to a public reader" in advice and "HTTP 403" in advice, advice)
        Api.mode = dict(ALL_WALL)
        m, text = inproc(mod, [site.url("/item"), "--alternate", "--force-external", "--refresh"])
        check("... not once the readers were asked (they met the wall here)",
              m.get("status") == "ok" and "--force-external" not in (m.get("advice") or ""), m.get("advice") or "")
        refused = getattr(mod, "refused_said", None)
        said = mod.fragment_advice(0.28, True, refused=refused(403, False, "", "")) if refused else ""
        check("a fragment after a refused browser: page.md, and the reader named - not \"no flag here gets more\"",
              "28%" in said and "the browser was refused (HTTP 403)" in said and "--force-external" in said
              and "no flag here gets more" not in said, said)
        check("... an internal host never: no reader named",
              refused is not None and refused(403, False, "a private address", "") == "", "")
        secret = refused(403, False, "", "a token= parameter") if refused else ""
        check("... an address that may carry a secret: no reader's flag, and why",
              "HTTP 403" in secret and "--force-external" not in secret and "may carry a secret" in secret, secret)
        # a share link whose server sends an app's empty shell and whose CDN refuses the headless browser with an empty
        # page. No text is had, as at a wall: the advice names --force-external after the one condition every status
        # without a text puts before it - the choice is the agent's (an empty text had
        # named no flag while a wall named it, a line no agent could see)
        only_if = ("the URL may carry a secret (a token= parameter): judge it yourself, do not ask - if the page is for "
                   "everyone (news, a manual, a shop), not one shared with a person or a team, ")
        Api.mode = dict(ALL_WALL)
        mod.render = lambda url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False: (
            {"engine": "browser:test", "html": "<html><head></head><body></body></html>", "status": 403, "final": url},
            None)
        m, text = inproc(mod, [site.url("/app-shell") + "?token=3f9a2c71e4b86d05", "--refresh"])
        advice = m.get("advice") or ""
        check("an empty text after a refused browser, of an address that may carry a secret: --force-external after "
              "its condition", m.get("status") == "empty" and "the browser was refused (HTTP 403)" in advice
              and "; " + only_if + "rerun with --force-external to try a public reader" in advice,
              "%s | %s" % (m.get("status"), advice))
        m, text = inproc(mod, [site.url("/app-shell"), "--refresh"])
        check("... of a public address, the reader's flag as before",
              m.get("status") == "empty" and "rerun with --allow-external to try a public reader" in (m.get("advice")
                                                                                                     or ""),
              "%s | %s" % (m.get("status"), m.get("advice")))
        # every advice without a text names the flag through one rule (flag_step)
        step = getattr(mod, "flag_step", None)
        said = [step(f, s, ", or rerun with %s to try a public reader") for f, s in (
            ("--allow-external", ""), ("--force-external", "a token= parameter"), ("", ""))] if step else []
        check("... and every advice without a text: the flag for a public address, for one that may carry a secret the "
              "flag after its condition, nothing once the readers were allowed",
              said == [", or rerun with --allow-external to try a public reader",
                       "; " + only_if + "rerun with --force-external to try a public reader", ""], said)
    finally:
        mod.render = keep_render

    # ------------------------------------------------ at a wall the browser has its turn before the readers
    keep_caps, room = mod.caps, []

    def turn(page_html, code, seconds=0.3):
        """A browser that takes its time and shows that page; what it was told to leave the readers goes to `room`."""
        def rendered(url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False):
            room.append(leave)
            time.sleep(seconds)
            Api.log.append({"service": "browser"})
            return {"engine": "browser:test", "html": page_html, "status": code, "final": url}, None
        mod.render = rendered

    def walled(path, *flags):
        Api.log.clear()
        del room[:]
        got = inproc(mod, [site.url(path), "--allow-external", "--refresh"] + list(flags))
        return got + ([e["service"] for e in Api.log],)

    the_page = ("<!doctype html><html><head><title>Rates</title></head><body><article><h1>Rates</h1><p>BROWSER-PAGE " + EN
                + "</p></article></body></html>")
    mod.caps = lambda *a, **k: dict(keep_caps(*a, **k), browsers=[{"name": "test", "kind": "exe", "path": "/test"}])
    mod.SKIP.discard("browser")
    # (asked beside the readers, so a request of one read would fall into the next one's log)
    keep_archive, mod.archived_text = mod.archived_text, lambda url, c, workdir: ("", "none", "", "", "never archived", "archive:wayback", "")
    try:
        Api.mode = dict(ALL_WALL, jina="ok")
        for path, what in (("/robot", "HTTP 403"), ("/busy", "a 503 with a challenge on it")):
            turn(the_page, 200)
            m, text, asked = walled(path)
            check("a wall (%s) that the browser passes: no address leaves the machine" % what,
                  m.get("status") == "ok" and "BROWSER-PAGE" in text and asked == ["browser"] and room[0] > 0,
                  "%s | %s | room %s" % (m.get("status"), asked, room))
            turn(ROBOT.decode(), 403)
            m, text, asked = walled(path)
            check("... that it does not pass: the readers, after it",
                  m.get("status") == "ok" and "JINA-TEXT" in text and asked[:1] == ["browser"] and "jina" in asked[1:],
                  "%s | %s" % (m.get("status"), asked))
        # a server that is down behind a wall, no reader having the page: the archive's copy
        Api.mode, archived = dict(ALL_WALL), mod.archived_text
        mod.archived_text = lambda url, c, workdir: ("ARCHIVE-TEXT " + EN, "defuddle", "", "", "20260101000000",
                                                     "archive:wayback", "")
        try:
            m, text, asked = walled("/busy-long")
            check("... and no reader has it: the archive's copy, where the wall was a 503", m.get("status") == "ok"
                  and "ARCHIVE-TEXT" in text and asked[:1] == ["browser"], "%s | %s" % (m.get("status"), asked))
            turn(the_page, 200)
            m, text, asked = walled("/broken", "--alternate")
            check("... a 500 that is no wall, the page got by the browser that was asked for: the page, not the archive's copy",
                  "BROWSER-PAGE" in text, "%s | %s" % (m.get("status"), asked))
        finally:
            mod.archived_text = archived
        Api.mode = dict(ALL_WALL, jina="ok")
        turn(ROBOT.decode(), 403, 1.0)
        m, text, asked = walled("/robot", "--force-external")
        check("... --force-external asks the readers beside it", asked and asked[0] != "browser" and "browser" in asked,
              str(asked))
        for path, what in (("/gone", "a page that is gone"), ("/broken", "a server that is down")):
            turn(the_page, 200)
            m, text, asked = walled(path)
            check("%s: nobody waits for a browser" % what, asked and "browser" not in asked, "%s | %s" % (m.get("status"), asked))
        mod.SKIP.add("browser")
        turn(the_page, 200)
        check("no browser to be had: the readers at once", mod.readers_wait({"status": 403}, mod.caps(), None) is False)
        mod.SKIP.discard("browser")
        left, mod.budget.left = mod.budget.left, lambda reserve=None: mod.readers_turn() + mod.WALL_BROWSER_LEAST - 1
        try:
            check("... nor where the time left holds the browser's turn or theirs, not both",
                  mod.readers_wait({"status": 403}, mod.caps(), None) is False)
        finally:
            mod.budget.left = left
        # a wall is told by its page alone, its code a success: the browser's turn, then the readers', as well
        turn(ROBOT.decode(), 403)
        m, text, asked = walled("/checking")
        check("a wall that only its page tells: the browser leaves the readers their turn too",
              asked[:1] == ["browser"] and "jina" in asked and room[0] > 0, "%s | room %s" % (asked, room))
        # the browser's page has fewer words than the wall had
        turn("<html><head><title>Rates</title></head><body><h1>Rates</h1><p>%s</p></body></html>" % ("Four and a half percent. " * 12),
             200)
        m, text, asked = walled("/long-wall")
        check("the page past a wall is the text, though the wall had more words",
              m.get("status") == "ok" and "Four and a half" in text, "%s | %s" % (m.get("status"), asked))
        turn("<html><head><title>Rates</title></head><body><p>Loading</p></body></html>", 200)
        m, text, asked = walled("/long-wall")
        check("... not a page of a few words", "Loading" not in text and "jina" in asked, "%s | %s" % (m.get("status"), asked))
        # the site's consent page. Chrome by itself does not say that it landed there
        for shown, what in ((CONSENT, "as it came"), (CONSENT.replace(b"<title>Your choice", b"<title>Choose"), "its title drawn")):
            turn(shown.decode(), 200)
            mod.render, by_itself = (lambda *a, **k: (dict(by_itself(*a, **k)[0], engine="browser:cli:test", status=None), None)), mod.render
            m, text = inproc(mod, [site.url("/news"), "--refresh"])
            check("a consent page that Chrome by itself printed too: blocked, not the page (%s)" % what, m.get("status") == "blocked"
                  and "consent page" in str((m.get("signals") or {}).get("status_reason")), "%s | %s" % (m.get("status"), m.get("signals")))
        turn(the_page, 200)
        mod.render, by_itself = (lambda *a, **k: (dict(by_itself(*a, **k)[0], engine="browser:cli:test", status=None), None)), mod.render
        m, text = inproc(mod, [site.url("/news"), "--refresh"])
        check("... and the page, where it printed that", m.get("status") == "ok" and "BROWSER-PAGE" in text,
              "%s | %s" % (m.get("status"), text[:80]))
        # a print of the page that was cut
        cut = {"engine": "browser:cli:test", "html": the_page[:len(the_page) // 2], "status": None, "cut": True, "partial": True}
        mod.render = lambda url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False: (dict(cut, final=url), None)
        m, text = inproc(mod, [site.url("/app-shell"), "--refresh"])
        check("a page that Chrome was stopped printing: its text, and the answer says it is a part",
              "BROWSER-PAGE" in text and (m.get("signals") or {}).get("partial") is True
              and "the text may stop early" in (m.get("advice") or ""), "%s | %s" % (m.get("status"), m.get("advice")))
    finally:
        mod.render, mod.caps, mod.archived_text = keep_render, keep_caps, keep_archive
        mod.SKIP.add("browser")

    # ------------------------------------------------ a redirect's final address keeps no other tier's text
    # an address that redirects this skill's own request to a page that refuses everyone: the text a reader got for the
    # address asked, or the browser's page of it, was saved under the final address too, and for 15 minutes every read
    # of that address was it, `from cache` (a page could plant its text under another site's)
    def url_line(m):
        return next((x for x in mod.answer.header(m, "content.md", 3, 100) if x.startswith("url: ")), "")

    Api.mode = dict(ALL_WALL, jina="ok")
    m, text = inproc(mod, [site.url("/to-rates"), "--allow-external", "--refresh"])
    said = url_line(m)
    check("a redirect to a page that refuses us, the text a reader's: the url: line says the text is the reader's "
          "copy of the address asked, not the final address's",
          m.get("status") == "ok" and "JINA-TEXT" in text and (m.get("url") or {}).get("final") == site.url("/rates")
          and "(redirected from /to-rates; the text is the reader's copy of the address asked)" in said,
          "%s | %s" % (m.get("status"), said[:140]))
    Api.log.clear()
    m, text = inproc(mod, [site.url("/rates"), "--allow-external"])
    check("... and a read of the final address is no copy of it: the reader is asked for that address itself",
          m.get("cache") != "hit" and any(e["service"] == "jina" for e in Api.log),
          "%s | %s" % (m.get("cache"), [e["service"] for e in Api.log]))
    own = ("<!doctype html><html><head><title>Rates</title></head><body><article><h1>Rates</h1><p>BROWSER-PAGE "
           + EN + "</p></article></body></html>")
    # render's contract: `final` is the address its document's response came from (its last navigation's, the HTTP
    # redirects done), `base` the address the page had as its DOM was taken - its own name for itself, for its links
    landed, named = {}, {}
    mod.render = lambda url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False: (
        {"engine": "browser:test", "html": own, "status": 200, "final": landed.get(url, url),
         "base": named.get(url, landed.get(url, url))}, None)
    try:
        m, text = inproc(mod, [site.url("/to-rates-b"), "--refresh"])
        check("the browser's page of the address asked, which it did not leave: no url: line names the server's "
              "redirect as the text's address",
              m.get("status") == "ok" and "BROWSER-PAGE" in text and not url_line(m)
              and (m.get("content") or {}).get("source") == "browser",
              "%s | %s | %s" % (m.get("status"), url_line(m)[:100], (m.get("url") or {}).get("final")))
        m, text = inproc(mod, [site.url("/rates-b")])
        check("... and the final address the server named finds no copy of the browser's page", m.get("cache") != "hit",
              str(m.get("cache")))
        # a browser's text is kept under the address asked alone: where its document came from agreed with the server's
        # redirects, and both were the page's to set - a meta refresh only the HTTP tier followed, and the page's
        # history.replaceState - so one page planted its text under its site's other page
        landed[site.url("/to-rates-c")] = site.url("/rates-c")
        m, text = inproc(mod, [site.url("/to-rates-c"), "--refresh"])
        again, _ = inproc(mod, [site.url("/rates-c")])
        check("a browser whose document came from the final address itself: the url: line names it, and that address "
              "finds no copy of the browser's text",
              "BROWSER-PAGE" in text and again.get("cache") != "hit"
              and url_line(m) == "url: %s (redirected from /to-rates-c)" % site.url("/rates-c"),
              "%s | %s" % (url_line(m)[:100], again.get("cache")))
        # where the browser's page is, its script says: history.replaceState names any address of its site, a
        # navigation once the DOM was taken any address at all. The text is named by its document's response, and the
        # name the page gave itself finds no copy
        named[site.url("/rates-d")] = site.url("/own-d")
        m, text = inproc(mod, [site.url("/rates-d"), "--refresh"])
        again, _ = inproc(mod, [site.url("/own-d")])
        check("a browser's page that named itself another address of its site: the url: line names where its "
              "document came from, and that address finds no copy of the text",
              "BROWSER-PAGE" in text and (m.get("url") or {}).get("final") == site.url("/rates-d") and not url_line(m)
              and again.get("cache") != "hit", "%s | %s | %s" % (url_line(m)[:100], again.get("cache"),
                                                                (m.get("url") or {}).get("final")))
    finally:
        mod.render = keep_render

    # ------------------------------------------------ a continuation whose saved copy is gone
    # a continuation (--from) whose saved copy or view was gone fell through to a fresh read with every flag the
    # command carried: a fake next: of the same page with --force-external put in it would send the address, a token
    # in it included, to the public readers. Of 616 continuations of public pages in the agents' logs, 5 fell through
    def at_cache(argv, cache):
        out = io.StringIO()
        old, sys.stdout = sys.stdout, out
        before, os.environ["READ_PAGE_CACHE"] = os.environ["READ_PAGE_CACHE"], cache
        try:
            mod.main(argv + ["--json"])
        finally:
            sys.stdout, os.environ["READ_PAGE_CACHE"] = old, before
        try:
            return json.loads(out.getvalue() or "{}")
        except ValueError:
            return {}
    Api.mode, Api.log[:] = dict(ALL_WALL), []
    gone_dir = mkdtemp(prefix="rp-src-gone-")
    m = at_cache([site.url("/item") + "?token=3f9a2c71e4b86d05", "--from", "40", "--force-external"], gone_dir)
    adv = m.get("advice") or ""
    check("a continuation whose saved copy is gone sends the address to no public reader, --force-external or not: "
          "it is read again here, from line 1, and the answer says so",
          not Api.log and m.get("status") == "ok" and "is gone" in adv and "line 1" in adv
          and any("--force-external" in str(x) for x in m.get("ignored") or []),
          "%s | readers %s | %s | %s" % (m.get("status"), [e["service"] for e in Api.log], adv[:120],
                                         m.get("ignored")))
    # --file page.md on a read that has no page.md went to a fresh read as well: its own text goes on instead
    kept_dir = mkdtemp(prefix="rp-src-kept-")
    first = at_cache([site.url("/item"), "--refresh"], kept_dir)
    for gone_file in ("page.md",):
        try:
            os.unlink(os.path.join(page_folder(kept_dir, site.url("/item")), gone_file))
        except OSError:
            pass
    m = at_cache([site.url("/item"), "--from", "2", "--file", "page.md"], kept_dir)
    adv = m.get("advice") or ""
    check("... and one that names a view the read does not have goes on in the read's own text, the server not asked "
          "again, and says so", first.get("status") == "ok" and m.get("cache") == "hit" and "has no page.md" in adv
          and "content.md" in adv, "%s | %s | %s" % (m.get("status"), m.get("cache"), adv[:120]))
finally:
    api.shutdown()
    site.close()

sys.exit(check.done())
