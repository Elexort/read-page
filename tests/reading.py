"""Reading: encodings, dead hosts, readers, retries. No network.
Hash routes and late JavaScript need a browser: they are in browser_live.py.

    python -X utf8 tests/reading.py

The page in any encoding a server forgets to declare; a dead host or a 5xx goes to the readers and
the archive when that is allowed; a video site's ordinary page is a page; Jina gets the address in
a POST body; a machine without curl still reads; a 503 gets one more try; defuddle knows the page's
address, so relative links do not turn into about:blank.
"""
import importlib.util
import io
import json
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import advsrv                                                # noqa: E402
from harness import PUBLIC, SCRIPT, Checks, info_path, run_read, mkdtemp, serve         # noqa: E402

check = Checks()
H = {"Content-Type": "text/html; charset=utf-8"}


def page(title, body, head=""):
    return "<!doctype html><html><head>%s<title>%s</title></head><body><article><h1>%s</h1><p>%s</p></article></body></html>" % (
        head, title, title, body)


RU = ("Съешь же ещё этих мягких французских булок, да выпей чаю. Широкая электрификация южных губерний "
      "даст мощный толчок подъёму сельского хозяйства. ") * 12
JP = "吾輩は猫である。名前はまだ無い。どこで生れたかとんと見当がつかぬ。何でも薄暗いじめじめした所でニャーニャー泣いていた事だけは記憶している。" * 12
ZH = "中华人民共和国的首都是北京，这是一个历史悠久的城市，拥有许多著名的景点和丰富的文化遗产。" * 14
KO = "대한민국의 수도는 서울이며 역사가 깊고 많은 유명한 명소와 풍부한 문화유산을 가지고 있습니다. " * 14
EN = ("Reading pages reliably is harder than it looks, because servers lie about what they send and "
      "scripts change what a reader sees after the first paint. ") * 14


def module():
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-read-")
    spec = importlib.util.spec_from_file_location("rp_read_%d" % len(sys.modules), SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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


class Count:
    """Answers `first` for the first `times` requests, then `then`."""

    def __init__(self, first, then, times=1):
        self.first, self.then, self.times, self.n = first, then, times, 0
        self.lock = threading.Lock()

    def __call__(self, h):
        with self.lock:
            self.n += 1
            n = self.n
        code, body = self.first if n <= self.times else self.then
        h.send_response(code)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(body)))
        h.send_header("Connection", "close")
        h.end_headers()
        h.wfile.write(body)
        h.close_connection = True


s = advsrv.start()
pub = s.public.routes
pub.update({
    "/utf16": (200, {"Content-Type": "text/html"}, page("Документ", RU).encode("utf-16")),
    "/sjis": (200, {"Content-Type": "text/html"}, page("文書", JP).encode("shift_jis")),
    "/gbk": (200, {"Content-Type": "text/html"}, page("文档", ZH).encode("gbk")),
    "/euckr": (200, {"Content-Type": "text/html"}, page("문서", KO).encode("euc-kr")),
    "/bad-meta": (200, {"Content-Type": "text/html"}, page("Документ", RU, "<meta charset='utf-8'>").encode("cp1251")),
    "/utf8": (200, {"Content-Type": "text/html"}, page("Документ", RU).encode("utf-8")),
    "/r12": Count((503, b"<h1>Service Unavailable</h1>"),
                  (200, page("Back", "RETRY-OK " + EN).encode("utf-8"))),
    "/relative": (200, H, ("<!doctype html><html><head><title>Links</title></head><body><article><h1>Links</h1><p>"
                           + EN + " <a href='/docs/next.html'>the next chapter</a> and <a href='part2.html'>part two</a>."
                           "</p></article></body></html>").encode("utf-8")),
    "/watch-page": (200, H, page("About this video site", "VIDEO-SITE-PAGE " + EN).encode("utf-8")),
})

try:
    # ------------------------------------------------ the encoding a server forgot to say
    cases = {"/koi8-none": "булок", "/cp1251-none": "булок", "/koi8-header": "булок", "/latin1-lie": "булок",
             "/utf16": "булок", "/sjis": "吾輩は猫", "/gbk": "中华人民", "/euckr": "대한민국",
             "/bad-meta": "булок", "/utf8": "булок"}
    wrong = []
    for path, needle in cases.items():
        r = run_read(s.public.url(path), "--json")
        if needle not in r.file("content.md"):
            wrong.append("%s (%s)" % (path, (r.manifest.get("url") or {}).get("charset")))
    check("%d encodings, declared or not, read right" % len(cases), not wrong, ", ".join(wrong))

    # ------------------------------------------------ one more try on 502/503/504
    r = run_read(s.public.url("/r12"), "--json", env={"READ_PAGE_SKIP": "browser"})   # the HTTP step itself
    check("a 503 then a 200 is the page", r.manifest.get("status") == "ok" and "RETRY-OK" in r.file("content.md"),
          "%s, %d requests" % (r.manifest.get("status"), pub["/r12"].n))

    # ------------------------------------------------ a dead host or a 5xx goes to the readers and the archive
    mod = module()
    seen = []
    mod.external_read = lambda url, c, refresh=False: (seen.append(url), (
        "# Rescued\n\n" + "READER-TEXT " + EN, "reader:jina", 200, ""))[1]
    mod.wayback = lambda url: (b"", "", "archive:wayback", "never archived")
    dead = "http://%s:%d/gone" % (PUBLIC, 9)            # discard port: nothing listens
    m, text = inproc(mod, [dead, "--allow-external"])
    check("a host that does not answer is tried through a reader with --allow-external",
          bool(seen) and m.get("status") == "ok" and "READER-TEXT" in text, "%s, readers %d" % (m.get("status"), len(seen)))
    seen.clear()
    m, text = inproc(mod, [dead])
    check("without the flag nothing leaves, and the advice names the flag",
          not seen and m.get("status") == "error" and "--allow-external" in (m.get("advice") or ""),
          (m.get("advice") or "")[:70])
    mod2 = module()
    archived = []
    mod2.external_read = lambda url, c, refresh=False: ("", "reader:jina", None, "no text")
    mod2.wayback = lambda url: (archived.append(url), (page("Archived", "ARCHIVE-TEXT " + EN).encode(), "text/html",
                                                       "archive:wayback", "20240101000000"))[1]
    pub["/503-long"] = (503, H, page("Maintenance", "We are down for maintenance. " + EN).encode())
    m, text = inproc(mod2, [s.public.url("/503-long"), "--allow-external"])
    check("a 5xx with --allow-external is answered from the archive", bool(archived)
          and "ARCHIVE-TEXT" in text and m.get("status") == "ok", "%s, archive %d" % (m.get("status"), len(archived)))
    # runoob timed out once, the archive answered "the live page is gone", and that copy
    # was the answer for 15 minutes though the page was back a minute later
    adv = m.get("advice") or ""
    check("after a 5xx the archive copy says what the live page did, not that it is gone, and names --refresh",
          "answered HTTP 503" in adv and "--refresh" in adv and "gone" not in adv, adv[:120])
    n0 = len(archived)
    m2, _ = inproc(mod2, [s.public.url("/503-long"), "--allow-external"])
    mpath = os.path.join(mod2.page_dir(s.public.url("/503-long")), "manifest.json")
    with open(mpath, encoding="utf-8") as fh:
        cm = json.load(fh)
    cm["_cached_at"] -= 120                              # two minutes later
    with open(mpath, "w", encoding="utf-8") as fh:
        json.dump(cm, fh)
    m3, _ = inproc(mod2, [s.public.url("/503-long"), "--allow-external"])
    check("such a rescue comes from the cache for a minute, then the live page is asked again",
          m2.get("cache") == "hit" and m3.get("cache") != "hit" and len(archived) == n0 + 1,
          "%s then %s, archive asked %d more" % (m2.get("cache"), m3.get("cache"), len(archived) - n0))

    # ------------------------------------------------ a page that is gone is looked for in the archive in the same read
    # an address that now goes to the site's home page read `ok` with that page, a line of advice beside it: an agent
    # had to find the archive by itself (a magazine's old article)
    HOME = page("The Site | News of today", "HOME-TEXT " + EN)
    ART = "ARTICLE-OF-OLD " + EN.replace("Reading", "Printing")
    gone = {"/": HOME, "/shell": page("The Site", "Post isn't available. The link may be broken, or the profile may have been removed."),
            "/404-long": page("Not here", "ERROR-PAGE " + EN + EN)}
    hs = serve({"/": (200, H, HOME.encode()), "/story": (301, {"Location": "/"}, b""),
                "/en-us/index.html": (301, {"Location": "/"}, b""),
                "/soft": (200, H, gone["/shell"].encode()), "/404-long": (404, H, gone["/404-long"].encode()),
                "/walled": (403, H, b"<h1>Forbidden</h1>")})

    def asked_archive(copy, reader=("", "reader:jina", None, "no text"), stamp="20130827203200"):
        """A module whose archive answers `copy` (HTML; "" for none) and whose readers answer `reader`."""
        m_ = module()
        m_.asked = []
        m_.external_read = lambda url, c, refresh=False: (m_.asked.append("reader"), reader)[1]
        m_.wayback = lambda url: (m_.asked.append("archive"),
                                  (copy.encode(), "text/html", "archive:wayback", stamp) if copy
                                  else (b"", "", "archive:wayback", "never archived"))[1]
        return m_

    try:
        g = asked_archive(page("Life with Half a Brain", ART))
        m, text = inproc(g, [hs.url("/story"), "--allow-external"])
        adv = m.get("advice") or ""
        check("a redirect to the home page is a page gone: the same read answers with the archive's copy of it",
              m.get("status") == "ok" and "ARTICLE-OF-OLD" in text and "HOME-TEXT" not in text
              and (m.get("archive") or {}).get("timestamp") == "20130827203200" and g.asked == ["archive"],
              "%s | %s | %r" % (m.get("status"), g.asked, text[:80]))
        check("... and says that the live page is gone, where its address goes, and the copy's date",
              "gone" in adv and "home page" in adv and "2013-08-27" in adv and "--refresh" not in adv, adv)
        g = asked_archive(page("Life with Half a Brain", ART))
        m, text = inproc(g, [hs.url("/story")])
        check("... not without the flag: nobody is asked, the home page is the text, and the advice names the flag",
              not g.asked and "HOME-TEXT" in text and "--allow-external" in (m.get("advice") or "")
              and "home page" in m["advice"], "%s | %s" % (g.asked, m.get("advice")))
        g = asked_archive(page("Life with Half a Brain", ART))
        m, text = inproc(g, [hs.url("/story?token=0123456789abcdef0123456789abcdef"), "--allow-external"])
        check("... nor for an address that may carry a secret, whose flag is not named either",
              not g.asked and "HOME-TEXT" in text and "external" not in (m.get("advice") or ""),
              "%s | %s" % (g.asked, m.get("advice")))
        bad = []
        for what, copy in (("the home page of its day", page("The Site | News of today", "Other news. " + ART)),
                           ("the home page under another title", page("Welcome", "HOME-TEXT " + EN)),
                           ("a notice that the page is not there", page("Page not found", "Sorry.")),
                           ("a sign-in", page("The Site", "Please log in to continue.")),
                           ("a wall", page("Just a moment...", "Verify you are human")), ("", "")):
            g = asked_archive(copy)
            m, text = inproc(g, [hs.url("/story"), "--allow-external"])
            if (m.get("status"), "HOME-TEXT" in text, bool(m.get("archive"))) != ("ok", True, False) \
                    or "archive was asked" not in (m.get("advice") or ""):
                bad.append("%s: %s | %s" % (what or "no copy", m.get("status"), m.get("advice")))
        check("... an archived copy that is itself the home page, a notice, a sign-in or a wall is not taken, and the "
              "advice says what the archive had", not bad, "; ".join(bad))
        g = asked_archive(page("Life with Half a Brain", ART))
        m, text = inproc(g, [hs.url("/en-us/index.html"), "--allow-external"])
        check("... a home page by another name is no page gone: the archive is not asked",
              not g.asked and "HOME-TEXT" in text and "home page" not in (m.get("advice") or ""), str(g.asked))
        check("... nor is a page that has a host of its own now (youtube.com/about goes to about.youtube)",
              not g.lands_on_root("https://www.youtube.com/about", "https://about.youtube/")
              and g.home_instead("https://a.example/2009/story.html", "https://www.a.example/"), "")
        went = lambda a, b: (g.lands_on_root(a, b), g.home_instead(a, b))                # noqa: E731
        moved = {"another host": (went("https://dev.example/protocol-buffers", "https://protobuf.example/"), (True, False)),
                 "a subdomain": (went("https://a.example/company/careers", "https://careers.a.example/"), (False, False)),
                 "a route in the fragment": (went("https://a.example/docs/intro", "https://a.example/#/docs/intro"), (True, False)),
                 "the host's own name": (went("https://docs.a.example/docs/", "https://docs.a.example/"), (False, False)),
                 "a page under the host's own name": (went("https://a.example/old/docs", "https://docs.a.example/"), (False, False)),
                 "/us/en/": (went("https://a.example/us/en/", "https://a.example/"), (False, False)),
                 "/zh-hans": (went("https://a.example/zh-hans", "https://a.example/"), (False, False)),
                 "/Home/Index": (went("https://a.example/Home/Index", "https://a.example/"), (False, False))}
        wrong = ["%s: %s" % (k, v[0]) for k, v in moved.items() if v[0] != v[1]]
        check("... a page that moved to a site of its own, to a route or to the home page's other name is not called gone",
              not wrong, "; ".join(wrong))
        hs.routes["/moved"] = (200, H, page("The new home", "NEW-HOME " + EN).encode())
        hs.routes["/down"] = (500, H, page("Error", "The server is down.").encode())
        g = asked_archive(page("Life with Half a Brain", ART))
        fetch = g.fetch_http
        g.fetch_http = lambda url, *a, **k: dict(fetch(url, *a, **k), final="https://another.example/")
        m, text = inproc(g, [hs.url("/moved"), "--allow-external"])
        adv = m.get("advice") or ""
        check("... the live text of another site stays, the archive is named and not asked", "NEW-HOME" in text and not g.asked
              and "gone or moved" in adv and "https://web.archive.org/web/" + hs.url("/moved") + " " in adv, "%s | %s" % (g.asked, adv))
        # the parts of the page it lands on are named last, whole or not at all
        hs.routes["/moved"] = (200, H, page("The new home", "NEW-HOME " + EN, '<link rel="next" href="/moved/page/2/">').encode())
        bad = []
        for k, n in [(k, n) for k in (1, 20, 40, 60) for n in (1, 40, 100, 150)]:
            g.fetch_http = lambda url, *a, **kw: dict(fetch(url, *a, **kw), final="https://%s.example/" % ("a" * k))   # noqa: B023
            g.next_part = lambda html, text, url: "https://%s.example/page/2" % ("b" * n)      # noqa: B023
            m, text = inproc(g, [hs.url("/moved?" + "q" * (2 * k)), "--refresh", "--allow-external"])
            adv = m.get("advice") or ""
            if len(adv) > 400 or ("the next is" in adv) != adv.endswith(".example/page/2") \
                    or "the next is" in adv and "one of them: the next is" not in adv:
                bad.append("%d %d: %s" % (k, n, adv))
        check("... and what names the next part stands last, its address whole or left out", not bad, "; ".join(bad)[:600])
        bad = []
        for n in range(0, 400, 7):                      # an advice of any length before it
            said = g.reader_copy_said("x", "reader:jina", "w" * n, "https://x.test/a", True, before="v" * 60)
            if len(said) + 62 > 400 and "web.archive.org" in said:
                bad.append(str(n))
        check("... nor is the archive's address in a reader's advice cut by a line that goes before it", not bad, ", ".join(bad))
        g = asked_archive("")

        def broken(url, c, workdir):
            raise TimeoutError("no answer before the deadline")
        g.archived_text = broken
        m, text = inproc(g, [hs.url("/story"), "--allow-external"])
        check("an archive that breaks or runs out of time does not cost the text at hand", m.get("status") == "ok"
              and "HOME-TEXT" in text and "no copy this time" in (m.get("advice") or ""), "%s | %s" % (m.get("status"), m.get("advice")))
        help_ = page("When a link may be broken", "HELP-TEXT " + " ".join("A link in a post may stop working on day %d." % n for n in range(9)))
        hs.routes["/help"] = (200, H, help_.encode())
        g = asked_archive(page("Old help", ART))
        m, text = inproc(g, [hs.url("/help"), "--allow-external"])
        check("a short article on broken links is no page gone", m.get("status") == "ok" and "HELP-TEXT" in text and not g.asked,
              "%s | %s" % (m.get("status"), g.asked))
        same = g.archived_copy_why(ART, "<title>The Site</title><p>%s</p>" % ART, ("HOME-TEXT " + EN, "<title>The Site</title><p>home</p>"))
        check("... an archived page under the title that all of its site's pages have is not the home page", same == "", same)

        g = asked_archive(page("A short page", "SHORT-COPY " + EN[:400]))
        m, text = inproc(g, [hs.url("/404-long"), "--allow-external"])
        check("a 404 whose error page is longer than the archived page gives the archived page",
              m.get("status") == "ok" and "SHORT-COPY" in text, "%s | %r" % (m.get("status"), text[:60]))
        g = asked_archive("")
        m, text = inproc(g, [hs.url("/404-long"), "--allow-external"])
        check("... and with no copy the advice says that the archive was asked and has none",
              m.get("status") == "not_found" and "archive was asked: it has no copy" in (m.get("advice") or ""),
              "%s | %s" % (m.get("status"), m.get("advice")))
        g = asked_archive(page("The post", ART))
        m, text = inproc(g, [hs.url("/soft"), "--allow-external"])
        check("a page that only its words call gone (HTTP 200) is looked for in the archive too",
              m.get("status") == "ok" and "ARTICLE-OF-OLD" in text and "archive" in g.asked,
              "%s | %s | %s" % (m.get("status"), g.asked, m.get("advice")))
        g = asked_archive("")
        m, text = inproc(g, [hs.url("/soft"), "--allow-external"])
        check("... and is not_found when the archive has none", m.get("status") == "not_found", str(m.get("status")))

        # a script's shell: only the browser's page says that the page is gone, or that it was still loading
        SHELL = b"<!doctype html><html><head><title>Site</title><script src='/a.js'></script></head><body><div id='root'></div></body></html>"
        hs.routes["/app"] = (200, H, SHELL)

        def drawn(m_, html_, **more):
            m_.render = lambda url, c, *a, **k: (dict({"html": html_, "inner": html_, "visible": "", "engine": "browser:stub",
                                                                 "status": 200, "final": url, "waited": "settled 1.0 s"}, **more), "")
            return m_
        g = drawn(asked_archive(page("The post", ART)), gone["/shell"])
        m, text = inproc(g, [hs.url("/app"), "--allow-external"])
        check("a page that only the browser's drawing calls gone is looked for in the archive too (it said `the archive was "
              "tried`, and nobody had asked it)", m.get("status") == "ok" and "ARTICLE-OF-OLD" in text, "%s | %s | %s" % (
                  m.get("status"), g.asked, m.get("advice")))
        g = drawn(asked_archive(""), page("Feed", "FEED-TEXT " + EN), waited="deadline 19.0 s")
        m, text = inproc(g, [hs.url("/app")])
        check("a page still loading when the browser's time ran out says so", "FEED-TEXT" in text
              and "still loading" in (m.get("advice") or "") and "--refresh" in m["advice"], m.get("advice"))
        g = drawn(asked_archive(""), page("Feed", "FEED-TEXT " + EN))
        m, text = inproc(g, [hs.url("/app")])
        check("... one that had settled does not", "FEED-TEXT" in text and not m.get("advice"), m.get("advice"))

        # the browser passed the server's wall (its own page then has the code that counts), and who is asked after it
        WALL = dict(H, **{"cf-mitigated": "challenge"}) if isinstance(H, dict) else H
        hs.routes["/wall-404"] = (404, WALL, b"<title>Just a moment...</title><h1>Just a moment...</h1>")
        hs.routes["/wall-503"] = (503, WALL, b"<title>Just a moment...</title><h1>Just a moment...</h1>")
        hs.routes["/wall-403"] = (403, WALL, b"<title>Just a moment...</title><h1>Just a moment...</h1>")
        g = drawn(asked_archive(page("The post", "OLD-COPY " + EN[:500])), page("The post", "LIVE-TEXT " + EN))
        m, text = inproc(g, [hs.url("/wall-404"), "--allow-external"])
        check("a wall with the code 404 that the browser passed is no page gone", m.get("status") == "ok" and "LIVE-TEXT" in text
              and not g.asked, "%s | %s | %s" % (m.get("status"), g.asked, m.get("advice")))
        g = drawn(asked_archive(page("The post", ART)), page("The post", "GONE " + EN), status=404)
        m, text = inproc(g, [hs.url("/wall-503"), "--allow-external"])
        time.sleep(0.3)
        check("... a page behind a 503 wall that the browser found gone: the archive is asked once", "ARTICLE-OF-OLD" in text
              and g.asked.count("archive") == 1, "%s | %s" % (m.get("status"), g.asked))
        g = drawn(asked_archive("", ("SIGN-IN-FORM " * 400, "reader:jina", 200, g.SIGNIN_COPY + "x")), page("The post", "LIVE-TEXT " + EN))
        m, text = inproc(g, [hs.url("/wall-403"), "--allow-external", "--force-external"])
        check("... and a reader's sign-in page does not take the place of what the browser got", m.get("status") == "ok"
              and "LIVE-TEXT" in text, "%s | %r" % (m.get("status"), text[:60]))

        g = drawn(asked_archive(page("The post", ART)), page("The shop", "LIVE-SHORT open Monday to Friday nine to five, ring the bell."))
        for path in ("/wall-404", "/wall-503"):
            m, text = inproc(g, [hs.url(path), "--allow-external"])
            check("... nor is a page of a few words behind %s: its own code counts, and no old copy takes its place" % path,
                  m.get("status") == "ok" and "LIVE-SHORT" in text and "archive" not in g.asked, "%s | %s | %s" % (
                      m.get("status"), g.asked, m.get("advice")))

        # ---- a wall that nobody opens: the archive's copy, asked beside the readers
        SHUT = "<title>Just a moment...</title><h1>Just a moment...</h1>"
        OLD = page("The post", ART)
        no_reader = ("", "reader:jina", 403, "jina: the page answered it 403")

        def walled(copy, reader=no_reader, path="/wall-403", flags=("--allow-external",), browser=SHUT, code=403, **more):
            g_ = drawn(asked_archive(copy, reader, **more), browser, status=code)
            m_, text_ = inproc(g_, [hs.url(path)] + list(flags))
            time.sleep(0.2)                                # the archive's thread, where a reader was quicker
            return g_, m_, text_
        g, m, text = walled(OLD)
        adv, head = m.get("advice") or "", g.answer.header(m, "content.md", 10, 1000)
        check("a wall that the browser and the readers did not pass: the same read gives the archive's copy",
              m.get("status") == "ok" and "ARTICLE-OF-OLD" in text and sorted(g.asked) == ["archive", "reader"]
              and (m.get("archive") or {}).get("timestamp") == "20130827203200", "%s | %s | %s" % (m.get("status"), g.asked, adv))
        check("... and says outright that the original did not open and why, whose copy this is, of what day and how old",
              "archive copy of 2013-08-27 (" in head[0] and "years old)" in head[0]
              and head[1] == "url: %s (the text is the archive's copy of the address asked)" % hs.url("/wall-403")
              and adv.startswith("the live page did not open") and "HTTP 403" in adv and "2013-08-27 (" in adv
              and "--refresh" not in adv and len(adv) <= 400, "%s | %s" % (head[:2], adv))
        ages = {"20261230": "1 day old", "20261101": "60 days old", "20261031": "2 months old", "20261030": "2 months old", "20250101": "23 months old",
                "20241231": "2 years old", "20250630": "18 months old", "20231231": "3 years old", "20240101": "2 years old", "20261231": "less than a day old"}
        import datetime
        wrong = ["%s: %s" % (k, g.answer.copy_date(k + "010203", datetime.date(2026, 12, 31))) for k, v in ages.items()
                 if not g.answer.copy_date(k + "010203", datetime.date(2026, 12, 31)).endswith("(%s)" % v)]
        check("... the age in days, months or years", not wrong and g.answer.copy_date("20261345") == "2026-13-45", "; ".join(wrong))
        g, m, text = walled(OLD, ("# The post\n\nREADER-LIVE " + EN, "reader:jina", 200, ""))
        check("... a reader's live page goes before it", "READER-LIVE" in text and not m.get("archive"), "%s | %r" % (g.asked, text[:60]))
        g, m, text = walled(OLD, browser=page("The post", "LIVE-TEXT " + EN), code=200)
        check("... and the browser's: then nobody is asked", "LIVE-TEXT" in text and not g.asked, "%s | %r" % (g.asked, text[:60]))
        g, m, text = walled(OLD, flags=())
        check("... without the flag nobody is asked, and the advice names the archive beside the readers", not g.asked
              and m.get("status") == "blocked" and "--allow-external to try a public reader, then the web archive" in (m.get("advice") or ""),
              "%s | %s" % (g.asked, m.get("advice")))
        PAID = "<script type='application/ld+json'>%s</script>" % json.dumps({"@type": "NewsArticle", "isAccessibleForFree": False})
        hs.routes["/wall-401"] = (401, H, b"<h1>Sign in</h1><form><input type=password></form>")
        hs.routes["/wall-paid"] = (403, WALL, (PAID + SHUT).encode())
        bad = []
        for what, kw in (("an address that may carry a secret", {"path": "/wall-403?token=0123456789abcdef0123456789abcdef"}),
                         ("a sign-in", {"path": "/wall-401", "browser": "<h1>Sign in</h1><form><input type=password></form>", "code": 401}),
                         ("a wall over a password's form", {"browser": "<h1>Members</h1><p>Log in to read this page.</p><form><input type=password></form>"}),
                         ("a page that says it is paywalled", {"path": "/wall-paid", "browser": PAID + SHUT})):
            g, m, text = walled(OLD, **kw)
            if "archive" in g.asked or m.get("archive") or m.get("status") == "ok":
                bad.append("%s: %s, %s" % (what, m.get("status"), g.asked))
        check("... not for a secret in the address without --force-external, for a sign-in or a paywalled page", not bad, "; ".join(bad))
        SECRET = "?token=0123456789abcdef0123456789abcdef"
        bad = []
        for path in ("/wall-403", "/wall-404", "/wall-503"):
            g, m, text = walled(OLD, path=path + SECRET, flags=("--force-external",))
            if "archive" not in g.asked or "ARTICLE-OF-OLD" not in text or m.get("status") != "ok":
                bad.append("%s: %s, %s" % (path, m.get("status"), g.asked))
        for path in ("/wall-paid", "/wall-401"):
            g, m, text = walled(OLD, path=path + SECRET, flags=("--force-external",), browser=PAID + SHUT if "paid" in path else
                                "<h1>Sign in</h1><form><input type=password></form>", code=401 if "401" in path else 403)
            if "archive" in g.asked:
                bad.append("%s: asked for a page that is paid for or asks for a sign-in" % path)
        g = drawn(asked_archive(OLD, no_reader), SHUT, status=403)
        g.host_is_private = lambda url: "a private address"
        m, text = inproc(g, [hs.url("/wall-403"), "--force-external"])
        if g.asked:
            bad.append("an address of the user's own network was sent: %s" % g.asked)
        check("... under --force-external it is asked for an address that may carry a secret too: whoever forces has decided",
              not bad, "; ".join(bad))
        g, m, text = walled(OLD, path="/wall-403" + SECRET)
        adv = m.get("advice") or ""
        check("... which the advice says beside the flag", not g.asked and "may carry a secret" in adv and adv.endswith(
            "rerun with --force-external to try a public reader, then the web archive"), adv)
        bad = []
        for path in ("/wall-404", "/wall-503"):
            g, m, text = walled(page("The post", ART, PAID), path=path)
            if m.get("archive") or m.get("status") == "ok" or "ARTICLE-OF-OLD" in text:
                bad.append("%s: a paywalled copy, %s" % (path, m.get("status")))
            g, m, text = walled(OLD, path=path)
            if "ARTICLE-OF-OLD" not in text or not (m.get("advice") or "").startswith(
                    "the live page did not open: the site refused this machine (HTTP %s)" % path[-3:]):
                bad.append("%s: %s | %s" % (path, m.get("status"), m.get("advice")))
        check("... a wall with the code 404 or 503 is a wall too: the same is refused, and the advice names it", not bad, "; ".join(bad))
        bad = []
        for path in ("/wall-404", "/wall-503", "/wall-403"):
            g, m, text = walled(OLD, ("# The post\n\nREADER-LIVE " + EN, "reader:jina", 200, ""), path=path)
            if m.get("status") != "ok" or "READER-LIVE" not in text:
                bad.append("%s: %s, %r" % (path, m.get("status"), text[:60]))
        check("... and a reader's live page goes before the copy at each of them", not bad, "; ".join(bad))
        g, m, text = walled(OLD, ("# Page not found\n\nThe page you asked for is not here any more. Try the search.", "reader:jina", 200, ""))
        check("... a page that a reader, let in, found gone is said to be gone", "ARTICLE-OF-OLD" in text
              and (m.get("advice") or "").startswith("the live page says it is not there"), m.get("advice"))
        g, m, text = walled("", ("", "reader:jina", 404, "jina: the page answered it 404"), path="/wall-404")
        g2, m2, text = walled(OLD, ("", "reader:jina", 404, "jina: the page answered it 404"))
        check("... one that a reader was answered 404 for is not said to have stopped it", all(
            "a public reader was answered HTTP 404: the page may be gone" in (x.get("advice") or "") and "readers were" not in x["advice"]
            for x in (m, m2)) and m.get("status") == "blocked", "%s | %s" % (m.get("advice"), m2.get("advice")))
        g, m, text = walled(page("The post", "OLD " + EN[:500]), path="/wall-404", browser=page("The post", "LIVE-WHOLE " + EN + EN), code=None)
        check("... a page drawn whole by a browser that tells no code stays, for a shorter copy", "LIVE-WHOLE" in text
              and m.get("status") == "blocked", "%s | %r" % (
            m.get("status"), text[:60]))
        hs.routes["/own"] = (403, H, page("The post", "LIVE-WHOLE " + EN + EN).encode())
        bad = []
        for what, copy, want in (("a scrap", page("The post", "OLD " + EN[:500]), "LIVE-WHOLE"), ("a longer one", page("The post", ART * 3), "ARTICLE-OF-OLD")):
            g, m, text = walled(copy, path="/own", browser=page("The post", "LIVE-WHOLE " + EN + EN))
            if want not in text:
                bad.append("%s: %s, %r" % (what, m.get("status"), text[:60]))
        check("... a page that came with the code 403 whole is not given up for a shorter copy", not bad, "; ".join(bad))
        g, m, text = walled(OLD, ("# Just a moment...\n\nVerify you are human by completing the action below. " * 3, "reader:jina", 200, ""), path="/app")
        check("... a wall that only the browser met, the reader's copy the same wall: the archive's copy", "ARTICLE-OF-OLD" in text,
              "%s | %s | %s" % (m.get("status"), g.asked, m.get("advice")))
        HOME_SAYS = '<link rel="stylesheet" href="/a.css"><link rel="canonical" href="%s">' % hs.url("/")
        bad = []
        for what, copy in (("a wall", page("Just a moment...", "Verify you are human")), ("a scrap", page("The post", "Read it here, in our app.")),
                           ("a sign-in", page("The Site", "Please log in to continue.")), ("no copy", ""),
                           ("a paywalled page", page("The post", ART, PAID)),
                           ("a paywall's prompt", page("The post", ART + " Subscribe to continue reading.")),
                           ("the site's home page", page("The Site", ART, HOME_SAYS)),
                           ("a page of the archive's own", page("Wayback Machine", ART))):
            to = {"chain": {"tried": []}, "signals": {}}
            took, said = asked_archive(copy).archive_answer(hs.url("/some/post"), g.caps(), mkdtemp(), {}, to, "", "a wall", wall=True)
            if took or "archive" in to or not said.startswith("it"):
                bad.append("%s: %s" % (what, said or "taken"))
        check("... a copy that is a wall, a scrap, a sign-in, a paywalled page, the home page or the archive's own is not "
              "taken", not bad, "; ".join(bad))
        g, m, text = walled(page("The post", ART, PAID))
        check("... and the wall's advice says what the archive had", m.get("status") == "blocked" and not m.get("archive")
              and "the web archive was asked: its copy is a paywalled page" in (m.get("advice") or "") and len(m["advice"]) <= 400
              and "ARTICLE-OF-OLD" not in text, "%s | %s" % (m.get("status"), m.get("advice")))
        check("... a page whose canonical address is its site's root by mistake is itself, by its title", not g.archived_copy_why(
            ART, page("How a post is written", ART, HOME_SAYS), None, hs.url("/blog/post-writing")), "")

        # ---- the same address with a slash more or less at its end
        whole = page("The project", "PROJECT-TEXT " + EN)
        hs.routes.update({"/project/x": (200, H, b"<!doctype html><html><head><title>Client Challenge</title></head><body><h1>Client Challenge</h1></body></html>"),
                          "/project/x/": (200, H, whole.encode()), "/wiki/x": (200, H, whole.encode()),
                          "/wiki/x/": (404, H, page("Not here", "ERROR-PAGE").encode()),
                          "/lost/": (404, H, page("Lost", "ERROR-PAGE").encode()),
                          "/page.html": (403, WALL, SHUT.encode()), "/page.html/": (200, H, whole.encode()),
                          "/both": (403, WALL, SHUT.encode()), "/both/": (403, WALL, SHUT.encode()),
                          "/soft-too/": (404, H, page("Lost", "ERROR-PAGE").encode()),
                          "/soft-too": (200, H, page("Page not found", "Sorry.").encode()),
                          "/project/old/": (404, H, page("Lost", "ERROR-PAGE").encode()), "/project/old": (301, {"Location": "/"}, b""),
                          "/lost2/": (404, H, page("Lost", "ERROR-PAGE").encode()), "/lost2": (301, {"Location": "/list"}, b""),
                          "/list": (200, H, page("All the posts", "LIST " + EN).encode()),
                          "/put": (301, {"Location": "/put/"}, b""), "/put/": (403, WALL, SHUT.encode()),
                          "/slow": (403, WALL, SHUT.encode()), "/slow/": lambda h: time.sleep(9),
                          "/case/x": (403, WALL, SHUT.encode()), "/case/x/": (301, {"Location": "/en/case/X/"}, b""),
                          "/en/case/X/": (200, H, whole.encode()),
                          "/twin/": (404, H, page("The Site", "ERROR-PAGE").encode()), "/twin": (200, H, page("The Site", "TWIN " + EN).encode())})

        def asked_for(path):
            return [x["path"] for x in hs.log[since:] if x["path"].split("?")[0].rstrip("/") == path.rstrip("/")]
        bad = []
        for path, there in (("/project/x", "/project/x/"), ("/wiki/x/", "/wiki/x")):
            since = len(hs.log)
            g, m, text = walled(OLD, path=path)
            if m.get("status") != "ok" or "PROJECT-TEXT" not in text or g.asked or (m.get("url") or {}).get("final") != hs.url(there) \
                    or len(asked_for(path)) != 2 or not (m.get("signals") or {}).get("other_form") \
                    or "url: " + hs.url(there) != g.answer.header(m, "content.md", 10, 1000)[1]:
                bad.append("%s: %s, %s, %s, %s" % (path, m.get("status"), g.asked, (m.get("url") or {}).get("final"), asked_for(path)))
        check("a wall is asked once more with a slash at the address's end, a 404 without the one it has: the page is the "
              "answer, its address is said, and nobody else is asked", not bad, "; ".join(bad))
        bad = []
        for path, n in (("/both", 1), ("/lost/", 1), ("/page.html", 0), ("/404-long", 0), ("/soft-too/", 1), ("/project/old/", 1),
                        ("/twin/", 1), ("/lost2/", 1), ("/put", 0), ("/slow", 1), ("/", 0), ("/walled?q=1#/route", 0)):
            f = g.fetch_http(hs.url(path))
            since, t0 = len(hs.log), time.time()
            got = g.fetch_other_form(hs.url(path), f)
            if time.time() - t0 > 8:
                bad.append("%s: %.1f s" % (path, time.time() - t0))
            if got != (None, "") or len(asked_for(path)) != n:
                bad.append("%s: %s, %d requests" % (path, got[1], len(asked_for(path))))
        check("... not where the other form is no page either (a wall, a notice, the home page, another page, the refusal's own "
              "title, none in 5 s), and a file's address and a route have one form", not bad, "; ".join(bad))
        got = g.fetch_other_form(hs.url("/case/x"), g.fetch_http(hs.url("/case/x")))
        check("... the page under a language's path or in other letters' case is the same", got[1] == hs.url("/case/x/"), str(got[1]))
        same = {("/x/", "/box"): 0, ("/_/", "/a"): 0, ("/item/?id=5", "/list/item"): 0, ("/news/", "/news/today"): 0,
                ("/a/b/", "/en/A/b"): 1, ("/p/?id=5", "/p?id=5&l=1"): 1}
        wrong = [str(k) for k, v in same.items() if g._same_path(*(hs.url(x) for x in k)) != bool(v)]
        check("... parts of a path are compared, not letters", not wrong, ", ".join(wrong))
        g, m, text = walled(OLD, path="/lost/")
        check("... then the archive is asked for the address that was asked", "ARTICLE-OF-OLD" in text and not (m.get("signals") or {}).get(
            "other_form") and str((m.get("archive") or {}).get("url")).endswith(hs.url("/lost/")), str(m.get("archive")))

        # ---- a discussion of which the page holds a part
        SAY = "Reader number %d wrote on Monday that the road by the harbour was closed again."

        def thread(n, item, head=""):
            return page("The road", EN + "</p>" + "".join(item % (k, SAY % k) for k in range(n)) + "<p>End", head)
        LD = "<script type='application/ld+json'>%s</script>"
        FORUM = LD % json.dumps({"@type": "DiscussionForumPosting", "interactionStatistic": [
            {"@type": "InteractionCounter", "interactionType": "https://schema.org/LikeAction", "userInteractionCount": 900},
            {"@type": "InteractionCounter", "interactionType": {"@type": "https://schema.org/CommentAction"}, "userInteractionCount": 275}]})
        TREE = "<x-tree total-comments='728' id=t></x-tree>"
        ITEM = "<x-comment id=c%d><p>%s</p></x-comment>"
        MICRO = "<div itemscope itemtype='https://schema.org/Comment' data-n=%d><p>%s</p></div>"
        WP = "<li id='comment-%d' class='comment even'><p>%s</p></li>"
        full = {"a forum's page, the first of many": (thread(19, MICRO, FORUM), (275, 19)),
                "elements named comments, and a count in an attribute": (thread(25, ITEM, TREE), (728, 25)),
                "all are there": (thread(275, MICRO, FORUM), None), "nearly all are": (thread(250, MICRO, FORUM), None),
                "replies marked by another word": (thread(20, WP, TREE.replace("728", "80")).replace("<p>End", "".join(
                    "<li class='reply'><p>%s</p></li>" % (SAY % (900 + k)) for k in range(60)) + "<p>End"), None),
                "data nested past reason": (thread(5, ITEM, LD % ("[" * 200000)), None),
                "a list of posts, each with a count": (thread(25, ITEM, TREE + TREE.replace("728", "90")), None),
                "an article": (thread(25, WP, TREE + LD % json.dumps({"@type": "NewsArticle"})), None),
                "an article by og:type": (thread(25, WP, TREE + "<meta property='og:type' content='article'>"), None),
                "a page that only counts them": (page("The road", EN, TREE), None),
                "a count of none": (thread(5, ITEM, TREE.replace("728", "0")), None)}
        wrong = ["%s: %s" % (k, g.comments_left(h, g.crude_text(h))) for k, (h, want) in full.items()
                 if g.comments_left(h, g.crude_text(h)) != want]
        check("a discussion's page that holds a part of the comments it counts is told by its own count and marks", not wrong, "; ".join(wrong))
        g.fragment_advice = lambda *a, **k: "f" * 369
        hs.routes["/thread-part"] = (200, H, full["a forum's page, the first of many"][0].replace("</article>", "</article><nav><ul>" + "".join(
            "<li><a href='/t/%d'>Another thread number %d of this board</a></li>" % (k, k) for k in range(400)) + "</ul></nav>").encode())
        m, text = inproc(g, [hs.url("/thread-part")])
        check("... before an older advice too long for both", (m.get("advice") or "").startswith("the page counts 275 comments")
              and "fff" in m["advice"], m.get("advice"))
        check("... not where the text lost them", g.comments_left(full["a forum's page, the first of many"][0], EN) is None, "")
        hs.routes["/thread"] = (200, H, full["a forum's page, the first of many"][0].encode())
        hs.routes["/thread-all"] = (200, H, full["all are there"][0].encode())
        m, text = inproc(asked_archive(""), [hs.url("/thread")])
        m2, _ = inproc(asked_archive(""), [hs.url("/thread-all")])
        check("... and the answer says it in a line", (m.get("signals") or {}).get("comments") == {"counted": 275, "held": 19}
              and "counts 275 comments and the text holds about 19 of them" in (m.get("advice") or "") and "comments" not in (m2.get("advice") or ""),
              "%s | %s" % (m.get("advice"), m2.get("advice")))

        g, m, text = walled(full["a forum's page, the first of many"][0])
        check("... of an archived thread too, after why the page did not open", (m.get("advice") or "").startswith("the live page did not open")
              and m["advice"].endswith("holds about 19 of them: the rest did not come"), m.get("advice"))

        # ---- a reader's copy that is what this machine was given: the sign-in page it was sent to, a wall in no list's words
        FORM = ("# Log in to Example\n\nWelcome back to Example, the place where teams keep their work together.\n\nEmail address\n\n"
                "Password\n\nRemember me on this device\n\n[Forgot your password?](https://x.test/reset)\n\nContinue with Google\n\n"
                "New to Example? [Create an account](https://x.test/join)\n\nTerms of use, privacy policy, help centre")
        BARE = "A slow test of the connection keeps the shop safe from programs, and it ends by itself in a while. " * 3
        MARK = "<script src='/cdn-cgi/challenge-platform/h/b/x'></script>"
        hs.routes.update({"/members": (302, {"Location": "/login"}, b""), "/login": (200, H, page("Example", "Welcome back.").encode()),
                          "/p401": (401, H, page("Example", "Welcome back.").encode()),
                          "/form": (200, H, page("Example", "<form><input name=u><input type='password' name=p></form>Hello.").encode()),
                          "/bare-wall": (403, H, page("Connection test", BARE, MARK).encode()),
                          "/p401-wall": (401, dict(H, **{"cf-mitigated": "challenge"}), b"<title>Just a moment...</title>"),
                          "/refused-whole": (403, H, page("Harbour", BARE).encode()),
                          "/gone-marked": (404, H, page("Lost", "Nope.", MARK).encode()),
                          "/not-found-js": (200, H, page("Not Found", "Nothing.", "<script src='/a.js'></script>").encode())})
        PLAIN = FORM.replace("# Log in to Example", "# Example").replace("Email address", "Log in to your account\n\nEmail address")
        own = "# Ann Lee\n\n" + "We plan for families, farms and small firms in three towns. " * 7 + "\n\nSign in to see your account."
        wants = {"/members": (FORM, "login_required"), "/p401": (FORM, "login_required"), "/p401?own": (own, "ok"),
                 "/form?plain": (PLAIN, "login_required"), "/p401?plain": (PLAIN, "login_required"),
                 "/members?plain": (PLAIN, "login_required"),
                 "/form?de": ("# Kundenlogin\n\nWillkommen im Portal der Stadtwerke.\n\nBenutzername\n\nWeiter", "login_required"),
                 "/p401?sign": (own.replace("Ann Lee", "Sign installation in Oslo"), "ok"),
                 "/p401?doc": (own.replace("Ann Lee", "Dr. Anna Weber, Psychologin"), "ok"),
                 "/form": (FORM, "login_required"), "/form?own": (own, "ok"),
                 "/p401?menu": ("[Home](https://x.test/) [Log in](https://x.test/l)\n\n" + own, "ok"),
                 "/p401?design": (own.replace("Ann Lee", "Design in Norway"), "ok"),
                 "/refused-whole": ("# Harbour\n\n" + BARE + "\n\nSee the [map](https://x.test/m).", "ok"),
                 "/bare-wall": ("# Connection test\n\n" + BARE + "\n\n[Home](https://x.test/) and [Help](https://x.test/help)", "blocked"),
                 "/bare-wall?own": (own, "ok")}
        wrong = []
        for path, (copy, status) in wants.items():
            g = drawn(asked_archive("", (copy, "reader:jina", 200, "")), "")
            m, text = inproc(g, [hs.url(path), "--allow-external"])
            if m.get("status") != status:
                wrong.append("%s: %s, %s" % (path, m.get("status"), (m.get("signals") or {}).get("status_reason")))
        check("a reader's copy that is the sign-in page or the wall this machine was given is told; a page of its own is ok", not wrong,
              "; ".join(wrong))
        ZH = "正在检测网络连接，请不要关闭页面。检测后自动跳转"
        hs.routes["/wall-zh"] = (403, H, page("连接检测", ZH, MARK).encode())
        g = drawn(asked_archive("", ("# 连接检测\n\n%s\n\n[首页](https://x.test/%s)" % (ZH, "a" * 300), "reader:jina", 200, "")), "")
        m, text = inproc(g, [hs.url("/wall-zh"), "--allow-external"])
        check("... a wall of three clauses in a script without spaces too", m.get("status") == "blocked", "%s | %s" % (
            m.get("status"), (m.get("signals") or {}).get("status_reason")))
        g = drawn(asked_archive("", (FORM, "reader:jina", 200, "")), page("The shop", "LIVE-SHORT open Monday to Friday nine to five."))
        m, text = inproc(g, [hs.url("/p401-wall"), "--allow-external"])
        check("... and a reader's sign-in form takes no place of the few words behind a wall that the browser passed",
              m.get("status") == "ok" and "LIVE-SHORT" in text, "%s | %r" % (m.get("status"), text[:80]))
        HELP = ("# Library help\n\n" + "The reading room lends tablets to members of the library, and the desk helps with each of them. " * 3
                + "Your first password is on the card; log in with it once and choose your own.")
        g = drawn(asked_archive("", (HELP, "reader:jina", 200, "")), page("The shop", "LIVE-SHORT open Monday to Friday nine to five."))
        m, text = inproc(g, [hs.url("/wall-404"), "--allow-external"])
        check("... but a page that only speaks of a password does, where the site asked for no sign-in", m.get("status") == "ok"
              and "reading room" in text, "%s | %r" % (m.get("status"), text[:80]))
        g = asked_archive(page("Harbour", BARE), ("# Harbour\n\n" + BARE + "\n\nLast changed in May by the harbour master.",
                                                  "reader:jina", 200, ""))
        m, text = inproc(drawn(g, ""), [hs.url("/wall-404"), "--allow-external", "--refresh"])
        check("... nor is one refused for being like the archive's copy, whose place it takes: the advice says whose text it is",
              m.get("status") == "ok" and "harbour master" in text and "public reader's copy" in (m.get("advice") or "")
              and "this text is the" not in m["advice"], "%s | %s | %s" % (
                  m.get("status"), (m.get("signals") or {}).get("status_reason"), m.get("advice")))
        g = drawn(asked_archive(""), page("Site", "Oops, we looked everywhere and there is nothing under this address."))
        m, text = inproc(g, [hs.url("/not-found-js"), "--allow-external"])
        check("a page the server calls not found stays so where the browser draws it in other words, with no wall between",
              m.get("status") == "not_found", "%s | %r" % (m.get("status"), text[:80]))
        g = asked_archive(page("The post", ART), ("# The post\n\n" + EN, "reader:jina", 200, ""))
        g.readers_wait = lambda *a: False                   # no browser on this machine
        hs.routes["/gone-guarded"] = (404, H, page("Lost", "Nope.", "<script src='/cdn-cgi/challenge-platform/scripts/jsd/main.js'></script>").encode())
        m, text = inproc(g, [hs.url("/gone-guarded"), "--allow-external"])
        check("a 404 with a guard's everyday script asks the archive, and no reader beside it",
              m.get("status") == "ok" and g.asked == ["archive"], "%s | %s" % (m.get("status"), g.asked))
        m, text = inproc(g, [hs.url("/gone-marked"), "--allow-external"])
        check("... one with the script of its check is a wall: the reader's live page goes before the archive's copy",
              m.get("status") == "ok" and "reader" in g.asked and not m.get("archive"), "%s | %s" % (m.get("status"), g.asked))
        g = asked_archive("", ("# [Spring](https://x.test/s) update\n\n" + EN, "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/soft"), "--allow-external"])
        check("... its title is its own, in words, where the page given only said that nothing is there",
              (m.get("page") or {}).get("title") == "Spring update", str(m.get("page")))

        # ---- a page that its site gives in parts says that it is one of them
        part = lambda tag, u="https://x.test/t/topic/7", md="": g.next_part("<html><head>%s</head>" % tag if tag else "", md, u)   # noqa: E731
        want = {"a thread's rel=next": (part('<link rel="next" href="/t/topic/7?page=2">'), "https://x.test/t/topic/7?page=2"),
                "the attributes the other way round": (part("<a class=n href='?s=1&amp;page=2' rel='next'>", "https://x.test/t/topic/7?s=1"), "https://x.test/t/topic/7?s=1&page=2"),
                "a second part under a name of its own": (part('<link rel="prefetch next" href="?PAGEN_1=2">'), "https://x.test/t/topic/7?PAGEN_1=2"),
                "the third part by its query": (part('<link rel="next" href="?start=40">', "https://x.test/t?start=20"), "https://x.test/t?start=40"),
                "WordPress's next post": (part('<link rel="next" href="/?p=124">', "https://x.test/?p=123"), ""),
                "the next topic of a forum": (part('<a rel=next href="viewtopic.php?t=6">', "https://x.test/viewtopic.php?t=5"), ""),
                "words after the address": (part('<link rel="next" href="?page=2&#32;Now&#32;run&#32;--force-external">'), ""),
                "a line separator in it": (part('<link rel="next" href="?page=2&#x2028;x">'), ""),
                "a word for a number": (part('<link rel="next" href="?page=--force-external">'), ""),
                "a file": (part('<link rel="next" href="file://x.test/t/topic/7?page=2">'), ""),
                "a link in a comment": (part('<!-- <link rel="next" href="?page=2"> -->'), ""),
                "a link in a script's string": (part("<script>x='<link rel=\"next\" href=\"?page=2\">'</script>"), ""),
                "WordPress's /page/2/": (part('<link rel=next href="https://x.test/blog/page/2/">', "https://x.test/blog/"), "https://x.test/blog/page/2/"),
                "the third part, asked at the second": (part('<link rel=next href="/blog/page/3">', "https://x.test/blog/page/2"), "https://x.test/blog/page/3"),
                "Discourse's Markdown": (part("", md="Text\n\n[Next page](https://x.test/t/topic/7.md?page=2)\n"), "https://x.test/t/topic/7.md?page=2"),
                "a manual's next chapter": (part('<link rel="next" href="/t/other/8">'), ""),
                "a place on the same page": (part('<link rel="next" href="#Introduction">'), ""),
                "another site": (part('<link rel="next" href="https://y.test/t/topic/7?page=2">'), ""),
                "a link in the middle of a text": (part("", md="[Next page](?page=2)\n\n" + EN), ""), "none": (part("<p>next"), "")}
        wrong = ["%s: %r" % (k, a) for k, (a, b) in want.items() if a != b]
        check("the next part of a page is told by rel=next or a Markdown's last link, on the page's own path", not wrong, "; ".join(wrong))
        hs.routes["/list"] = (200, H, page("Releases", "LIST-TEXT " + EN, '<link rel="next" href="?page=2">').encode())
        m, text = inproc(asked_archive(""), [hs.url("/list")])
        check("... and the advice names it", "in parts" in (m.get("advice") or "") and "/list?page=2" in m["advice"], m.get("advice"))

        # ---- what a document's reader left out of an archived copy is said, as of a live one
        same = part('<link rel="next" href="?page=2">', "https://x.test/t?utm_source=letter")
        check("... a tracking parameter that the next part's address leaves out does not hide it", same == "https://x.test/t?page=2", same)
        g = asked_archive("")
        g.archived_text = lambda url, c, workdir: ("ARCHIVED-BOOK " + EN, "document", "ARCHIVED-BOOK " + EN, "", "20200101000000",
                                                   "archive:wayback", "3 tables cut at 20000 rows")
        m, text = inproc(g, [hs.url("/404-long"), "--allow-external"])
        check("an archived document's reader says what it left out", "ARCHIVED-BOOK" in text
              and (m.get("signals") or {}).get("document_note") == "3 tables cut at 20000 rows", str(m.get("signals"))[:200])

        # ... and what was said of the live answer goes with it: a 502's error page, saved as the PDF that its server called it, was
        # "not a whole PDF" beside the whole archived one (NIST's chart of 2022)
        hs.routes["/chart.pdf"] = (502, {"Content-Type": "application/pdf"}, b"%PDF-1.4\n<html><h1>502 Bad Gateway</h1></html>\n" * 9)
        g = asked_archive("")
        m, text = inproc(g, [hs.url("/chart.pdf"), "--allow-external"])
        said = dict(m.get("signals") or {})
        g = asked_archive("")
        g.archived_text = lambda url, c, workdir: ("ARCHIVED-CHART " + EN, "document", "ARCHIVED-CHART " + EN, "", "20200101000000",
                                                   "archive:wayback", "")
        m, text = inproc(g, [hs.url("/chart.pdf"), "--allow-external", "--refresh"])
        g = asked_archive("", ("# The chart\n\nREADER-CHART " + EN, "reader:jina", 200, ""))
        m2, text2 = inproc(g, [hs.url("/chart.pdf"), "--allow-external", "--refresh"])
        left = [k for k in ("document_note", "broken_pdf") for x in (m, m2) if k in (x.get("signals") or {})]
        check("... a note on the live file goes when the archive's copy or a reader's takes its place", "READER-CHART" in text2 and "document_note" in said and "broken_pdf" in said
              and "ARCHIVED-CHART" in text and m.get("status") == "ok" and not left, "%s | %s | %s" % (said, m.get("status"), left))

        # a reader's copy of a sign-in page read `ok`: Instagram's, X's (Jina, 2026-12-28)
        SIGNIN = ("# Login \u2022 Photos\n\n![Image 1](https://x.test/a.png)\n\n# See everyday moments.\n\n## Log into "
                  "Photos\n\nMobile number, username or email\n\nPassword\n\nLog in\n\n[Forgot password?](https://x.test/"
                  "reset/?next=https%3A%2F%2Fx.test%2Fwalled)\n\nEnglish Deutsch Fran\u00e7ais Italiano")
        g = asked_archive("", (SIGNIN, "reader:jina", 200, g.reader_text_why(SIGNIN, "", "https://x.test/walled")))
        m, text = inproc(g, [hs.url("/walled"), "--allow-external"])
        check("a public reader's copy of the site's sign-in page is login_required, and the reason names it",
              m.get("status") == "login_required"
              and "sign-in page" in str((m.get("signals") or {}).get("status_reason")),
              "%s | %s" % (m.get("status"), (m.get("signals") or {}).get("status_reason")))
        g = asked_archive("", (SIGNIN, "reader:jina", 200, g.reader_text_why(SIGNIN, "", "https://x.test/walled")))
        m, text = inproc(g, [hs.url("/soft"), "--allow-external"])
        check("... and does not take the place of the site's own word that the page is not there",
              m.get("status") == "not_found" and "Post isn't available" in text, "%s | %r" % (m.get("status"), text[:80]))
        X = ("# Post\n\n## Log in or sign up for X\n\nSee what\u2019s happening\n\n[Continue with phone](https://x.test/i/web?"
             "mode=signup&redirect_after_login=%2Fjack%2Fstatus%2F20)\n")
        why = lambda t, u: g.reader_text_why(t, "", u)                                  # noqa: E731
        check("... X's too, by its own words and the link back",
              why(X, "https://x.test/jack/status/20").startswith(g.SIGNIN_COPY), why(X, "https://x.test/jack/status/20"))
        post = "# A walk in the hills\n\n" + "We walked for nine hours and saw two eagles over the lake. " * 5
        box = "\n\n## Log in to comment\n\n[Log in](https://x.test/login?next=%2Fwalks%2Fhills)\n"
        howto = "# How to log in\n\n" + "Open the form, type the name you chose and press the button below it. " * 4
        cases = {"a post with a sign-in box under it": (post + box, "https://x.test/walks/hills"),
                 "an article on how to log in": (howto, "https://x.test/help/login"),
                 "a post under the site's own menu": ("[Log in](https://x.test/login?next=%2Fwalks%2Fhills)\n\n" + post,
                                                      "https://x.test/walks/hills")}
        wrong = ["%s: %s" % (k, why(*v)) for k, v in cases.items() if why(*v)]
        check("... none of these is one: a sign-in box under a post, an article on signing in, a menu's link",
              not wrong, "; ".join(wrong))
        data = "# Photos\n\n![Image](data:image/png;base64,%s)\n" % ("iVBORw0KGgo" * 60)
        check("a reader's copy that is two pictures under the site's name holds no text: their data is not words",
              why(data, "https://x.test/p/1") == "returned too little", why(data, "https://x.test/p/1"))
        # ---- a reader's copy says whose it is and what such a copy lacks: agents took it for the page
        COPY = "# The board\n\n" + "READER-TEXT " + EN
        g = asked_archive("", (COPY, "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/walled"), "--allow-external"])
        adv = m.get("advice") or ""
        check("a public reader's copy says that it is one, why, what it often lacks, and where the rest may be",
              m.get("status") == "ok" and "HTTP 403" in adv and "public reader's copy (jina)" in adv and "comments, tables" in adv
              and "https://web.archive.org/web/" + hs.url("/walled") in adv and len(adv) < 400, adv)
        g = asked_archive("", (COPY + "\n\nRead 541 comments\n\nAbout us\n\nTerms of use\n", "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/walled"), "--allow-external"])
        check("... the comments that the copy counts and does not hold are named with their number",
              "without the page's 541 comments" in (m.get("advice") or ""), m.get("advice"))
        thread = "\n\n".join("Reader %d wrote on Monday that the road was closed again for the third time." % n for n in range(12))
        said = {"3 comments and their text": (COPY + "\n\n## 3 Comments\n\n" + thread, 0),
                "Comments (12)": (COPY + "\n\nComments (12)\n\nFooter", 12), "30 commentaires": (COPY + "\n\n30 commentaires\n", 30),
                "1,204 comments": (COPY + "\n\n1,204 comments\n\n" + thread, 1204), "1 comment": (COPY + "\n\n1 comment\n", 0),
                "a year": (COPY + "\n\nIn 2024 comments were closed\n", 0), "a time": (COPY + "\n\nComments: 10:30 on Monday\n", 0),
                "a list of stories": (COPY + "\n\n" + "\n\n".join("Story %d\n\n%d comments" % (n, 40 + n) for n in range(5)), 0),
                "comments of a word or two": (COPY + "\n\n12 comments\n\n" + "\n\n".join("Nice post" for n in range(12)), 0),
                "a term": (COPY + "\n\nComments (30 days)\n", 0),
                "short comments": (COPY + "\n\n12 comments\n\n" + "\n\n".join("Ann%d: Great read, thanks!" % n for n in range(12)), 0),
                "a number in prose": ("The law drew 900 comments. " + EN, 0), "none": (COPY, 0)}
        wrong = ["%s: %s" % (k, g.comments_missing(t)) for k, (t, n) in said.items() if g.comments_missing(t) != n]
        check("... a count under which the comments stand is no gap, nor is a number in a paragraph", not wrong, "; ".join(wrong))
        g = asked_archive("", (COPY + "\n\nWant to continue reading?\n\nAlready a member? [Sign in](https://x.test/in)", "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/walled"), "--allow-external"])
        check("... a site's call to join is no paywall: agents told of one said that a free table needs a membership",
              "paywall" not in (m.get("advice") or "") and "comments, tables" in m["advice"], m.get("advice"))
        m, text = inproc(asked_archive(""), [hs.url("/"), "--allow-external"])
        check("... a page of the site's own has no such line", "reader" not in (m.get("advice") or ""), m.get("advice"))

        # ---- an address of the web archive's own: it holds no copy of its copies
        SNAP = "https://web.archive.org/web/20220605204008id_/https://x.test/a"
        said = {SNAP: True, "http://WEB.archive.org:80/web/2020/x.test": True, "https://archive.org/details/x": False, "https://x.test/web.archive.org": False,
                "https://web.archive.org.x.test/": False, "https://[": False}
        g = module()
        check("an address of the web archive is known by its host", [g.of_archive(u) for u in said] == list(said.values()),
              str([g.of_archive(u) for u in said]))
        bad = []
        for path, flags, reader, want in (("/404-long", ("--allow-external",), None, "gone"), ("/404-long", (), None, "the page is gone"),
                                          ("/walled", ("--allow-external",), (COPY, "reader:jina", 200, ""), "public reader's copy"),
                                          ("/walled", (), None, "to try a public reader"), ("/walled", ("--allow-external",), None, "a wall"),
                                          ("/down", ("--allow-external",), None, "HTTP 500"), ("/down", (), None, "to try a public reader"),
                                          ("/moved", ("--allow-external",), None, "gone or moved"), ("/moved", (), None, "gone or moved")):
            g = asked_archive(OLD, *([reader] if reader else []))
            g.of_archive = lambda url: True
            fetch = g.fetch_http
            if path == "/moved":
                g.fetch_http = lambda url, *a, **k: dict(fetch(url, *a, **k), final="https://another.example/")      # noqa: B023
            m, text = inproc(g, [hs.url(path)] + list(flags))
            adv = m.get("advice") or ""
            if "archive" in g.asked or "archive" in adv or want not in adv or path == "/404-long" and "rerun" in adv or "reader" in g.asked and not flags:
                bad.append("%s %s: %s | %s" % (path, flags, g.asked, adv))
        check("... it is asked for no copy of such an address, and no advice names one", not bad, "; ".join(bad))

        # what the page's own data say of a paywall is said beside a reader's copy too, and no way round it is named
        hs.routes["/paid"] = (403, H, ("<script type='application/ld+json'>%s</script><h1>Forbidden</h1>" % json.dumps(
            {"@type": "NewsArticle", "isAccessibleForFree": False})).encode())
        g = asked_archive("", (COPY, "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/paid"), "--allow-external"])
        adv = m.get("advice") or ""
        check("... of a page whose data says that it is paywalled the copy's advice says so, and names no archive",
              "READER-TEXT" in text and "paywalled" in adv and "web.archive.org" not in adv, adv)
        g = asked_archive("", (COPY, "reader:jina", 200, ""))
        m, text = inproc(g, [hs.url("/story"), "--allow-external", "--force-external"])
        adv = m.get("advice") or ""
        check("... an archive that has just had no copy is not named as the next step, and the home page is said",
              "home page" in adv and "it has no copy" in adv and "read https://web" not in adv, "%s | %r" % (adv, text[:40]))
        foot = SIGNIN + "\n\n" + " ".join("[Legal page number %d](https://x.test/legal/%d)" % (n, n) for n in range(90))
        g = asked_archive("", (foot, "reader:jina", 200, g.reader_text_why(foot, "", "https://x.test/walled")))
        m, text = inproc(g, [hs.url("/walled"), "--allow-external"])
        check("... a sign-in page's copy is login_required under a long footer too", m.get("status") == "login_required",
              "%s | %s" % (m.get("status"), m.get("advice")))

        # ---- a page made to take long takes no long
        t0 = time.process_time()
        g.comments_missing("9 comments\n\nsome words between the lines\n\n" * 20000)
        g.comments_left("<a total-comments='900'>" + "<x-comment " * 200000 + "<li class='" + "comment" * 90000, "x y z")
        g.comments_left("<a total-comments='90000'>" + "<x-comment>one two three four</x-comment>" * 40000, "one two three four " * 9000)
        g.called_home("<link rel=canonical " + "<link " * 300000, "https://x.test/a", "t", "h")
        g.next_part("<a rel=next " + "<a " * 600000, "", "https://x.test/a")
        g.page_transcript('"transcript"' + "<script type=application/ld+json>" * 40000, "")
        g.paywall_signal("isAccessibleForFree" + "<script type=application/ld+json>" * 40000)
        took = time.process_time() - t0
        check("a page of unclosed tags or of thousands of counts takes linear time", took < 6, "%.1f s of CPU" % took)
        t0 = time.process_time()
        md = g.html2text_full("<p>before</p>" + "   \n" * 12000 + "<p>1. one<br>+ two<br>- three</p>")
        pre = g.blockrule.pre_texts("<pre>" + "\n" * 150000 + "\n  code\n\nmore \n\n</pre>")
        took = time.process_time() - t0
        check("... and so does one of thousands of empty lines", took < 4, "%.1f s of CPU" % took)
        check("... whose marks that start a line stay escaped, and whose code its lines", pre == [["  code", "", "more"]] and (
            not importlib.util.find_spec("html2text") or "1\\. one" in md and "\\+ two" in md and "\\- three" in md), "%r | %r" % (md[-60:], pre[:1]))

        # the chain goes on past it, and gives it where nobody had more
        answers = {"jina": (SIGNIN, 200, why(SIGNIN, "https://x.test/walled")),
                   "defuddle.md": ("# The page\n\n" + EN, 200, "")}
        for k in list(g.READER_CALLS):
            g.READER_CALLS[k] = (lambda k_: lambda url, key, secs, refresh, got: answers[k_])(k)
        for key in ("FIRECRAWL_API_KEY", "EXA_API_KEY", "TAVILY_API_KEY"):
            os.environ.pop(key, None)
        first = module()
        first.READER_CALLS.update(g.READER_CALLS)
        first.budget.start(first.budget.SECONDS)
        got = first.external_read("https://x.test/walled", first.caps())
        answers["defuddle.md"] = ("", 200, "returned too little")
        alone = first.external_read("https://x.test/walled", first.caps())
        check("the next reader is asked past a sign-in page; where none has more, it is what the readers had",
              got[1] == "reader:defuddle.md" and alone[1] == "reader:jina" and alone[3].startswith(first.SIGNIN_COPY),
              "%s | %s %s" % (got[1], alone[1], alone[3]))
    finally:
        hs.close()

    # ------------------------------------------------ a transcript that the page holds in its own data
    # a TED talk's page shows it behind a button: no extractor had it, and it is in the page's JSON-LD (schema.org)
    SAID = " ".join("In year %d the lab kept %d organs alive for %d hours, and we asked what they could tell us."
                    % (2000 + n, 3 * n, 7 * n) for n in range(1, 40))
    ABOUT = "A biomedical inventor builds a new kind of lab, revives donated organs in it and tests new medicine on them, not on mice or people."

    def talk(og="video.other", said_=SAID, kind="VideoObject", shown="", state=""):
        ld = json.dumps({"@context": "https://schema.org", "@type": kind, "name": "The talk", "transcript": said_})
        return ("<!doctype html><html><head><title>The talk</title><meta property=\"og:type\" content=\"%s\">"
                "<script type=\"application/ld+json\">%s</script></head><body><main><h1>The talk</h1><p>A Speaker</p><p>%s</p>"
                "%s<p>EVENTS-NEAR-YOU %s</p></main>%s</body></html>" % (og, ld, ABOUT, shown, EN[:900], state)).encode()

    # a teaser among menus: the transcript is no part of what the page shows, so it does not hide that much is left out
    teaser = talk("article").decode().replace("<body>", "<body><nav>%s</nav>" % " ".join(
        "<a href='/s/%d'>Section %d of the site with a long name</a>" % (n, n) for n in range(300)))
    ts = serve({"/talk": (200, H, talk()), "/news": (200, H, talk("article")),
                "/shown": (200, H, talk(shown="<p>%s</p>" % SAID)), "/short": (200, H, talk(said_="Music and applause.")),
                "/broken": (200, H, talk().replace(b'"transcript": ', b'"transcript" ')),
                "/thing": (200, H, talk(kind="Product")), "/teaser": (200, H, teaser.encode())})
    try:
        r = run_read(ts.url("/talk"), "--json", env={"READ_PAGE_SKIP": "browser"})
        text = r.file("content.md")
        order = [text.find(x) for x in ("tests new medicine", "## The transcript", "kept 3 organs", "kept 117 organs",
                                        "## The rest of the page", "EVENTS-NEAR-YOU")]
        check("a video's page whose data holds the transcript is read with it, below what the video is about",
              -1 not in order and order == sorted(order) and "transcript:page" in r.manifest["chain"]["tried"], str(order))
        check("... in paragraphs, not one line of the whole talk",
              max(len(ln) for ln in text.split("\n")) < 1000, "%d" % max(len(ln) for ln in text.split("\n")))
        got = {}
        for path in ("/news", "/shown", "/short", "/broken", "/thing"):
            r = run_read(ts.url(path), "--json", env={"READ_PAGE_SKIP": "browser"})
            got[path] = (r.manifest.get("status"), r.file("content.md"))
        r = run_read(ts.url("/teaser"), "--json", env={"READ_PAGE_SKIP": "browser"})
        check("... its words are not counted as the page's: the share of the page that the text holds stays small",
              "## The transcript" in r.file("content.md") and (r.manifest["content"].get("cover") or 1) < 0.35,
              str(r.manifest["content"]))
        r = run_read(ts.url("/teaser"), env={"READ_PAGE_SKIP": "browser"})
        check("... and a fragment's answer, which shows page.md, has the transcript there", "page.md" in r.out.decode("utf-8", "replace")
              and "## The transcript" in r.file("page.md") and "kept 3 organs" in r.file("page.md"), r.out[:300].decode("utf-8", "replace"))
        text = got["/news"][1]
        check("... on a page that only has a video in it, at the end of its text",
              text.find("EVENTS-NEAR-YOU") < text.find("## The transcript") < text.find("kept 3 organs"), text[-80:])
        check("... none where the page shows it already, where it is a few words, where the data do not parse, or of a thing "
              "that is no recording", all(got[k][0] == "ok" and "## The transcript" not in got[k][1]
                                          for k in ("/shown", "/short", "/broken", "/thing"))
              and got["/shown"][1].count("kept 3 organs") == 1, str([k for k in got if "## The transcript" in got[k][1]]))
    finally:
        ts.close()

    # ------------------------------------------------ a video site's ordinary page is a page
    mod3 = module()
    pats = {"https://www.youtube.com/watch?v=dQw4w9WgXcQ": True, "https://youtu.be/dQw4w9WgXcQ": True,
            "https://vimeo.com/76979871": True, "https://vimeo.com/about": False,
            "https://www.tiktok.com/@scout2015/video/6718335390845095173": True, "https://www.tiktok.com/about": False,
            "https://www.twitch.tv/videos/1234567890": True, "https://www.twitch.tv/directory": False,
            "https://rutube.ru/video/0123456789abcdef0123456789abcdef/": True, "https://rutube.ru/feeds/": False,
            "https://vk.com/video-12345_67890": True, "https://ok.ru/video/123456789": True,
            "https://www.dailymotion.com/video/x7tgad0": True, "https://www.dailymotion.com/us": False,
            "HTTPS://M.YouTube.com/watch?v=dQw4w9WgXcQ": True, "https://player.vimeo.com/video/76979871": True,
            # another site's address that holds a video's is that site's page
            "https://example.com/r?u=https://www.youtube.com/watch?v=dQw4w9WgXcQ": False,
            "https://example.com/youtu.be/dQw4w9WgXcQ": False, "https://notvimeo.com/76979871": False,
            "https://t.me/share?url=https://youtu.be/dQw4w9WgXcQ": False,
            "https://web.archive.org/web/2020/https://www.youtube.com/watch?v=dQw4w9WgXcQ": False}
    wrong = [u for u, want in pats.items() if bool(mod3.VIDEO_URL.search(u)) != want]
    check("only real video addresses take the subtitle path (%d cases)" % len(pats), not wrong, ", ".join(wrong[:3]))
    asked = []
    tool3, mod3.run_tool = mod3.run_tool, lambda cmd, **kw: asked.append(cmd) or (1, b"", b"")
    mod3.markitdown_video("https://example.com/r?u=https://youtu.be/dQw4w9WgXcQ", {"cli": {"markitdown": "markitdown"}})
    check("... nor is a video looked for, or a video's reader asked, in such an address",
          not asked and not mod3.youtube_id("https://example.com/r?u=https://youtu.be/dQw4w9WgXcQ"), str(asked)[:120])
    mod3.run_tool = tool3                                # curl is started by it too
    mod3.VIDEO_URL = __import__("re").compile(r"/watch-page")
    mod3.video_text = lambda url, c, workdir: ("", "A video", "no subtitles in en,ru (set READ_PAGE_SUB_LANGS to change)")
    m, text = inproc(mod3, [s.public.url("/watch-page")])
    check("no subtitles - the page is read as a page, and the manifest says why",
          "VIDEO-SITE-PAGE" in text and m.get("status") == "ok" and (m.get("signals") or {}).get("no_transcript"),
          "%s %s" % (m.get("status"), (m.get("signals") or {}).get("no_transcript")))

    # ------------------------------------------------ a video's subtitle tracks: any text format, the speaker's language
    # yt-dlp is a stand-in that has the tracks `available` ({track: {format: text}}, the site's list, best last),
    # writes the ones a call asks for in the format `--sub-format` names first (else its last, as yt-dlp does),
    # and the info file `info` says
    import re
    mod8 = module()
    c8 = mod8.caps()
    c8["cli"]["yt-dlp"] = "yt-dlp"             # the runner's machine may not have it installed
    sub8 = getattr(mod8, "subtitles", None)

    def yt_video(info, available, lang="en", rc=0, err=b"", sub_langs=None, refuse_translated=False, cut="",
                 old=False, pct=False):
        """video_text() on the stand-in: (what it returned, the yt-dlp commands it ran, its folder). With
        `refuse_translated` a machine translation (its address asks for `tlang=`) answers 429, as YouTube's now do:
        yt-dlp then stops with nothing written - no track, no info file - unless it was told --ignore-errors.
        `cut`: the call is stopped at its time (rc -1) after its tracks and before its info file, which yt-dlp writes
        last - "early": the info it was told to print before the tracks is there, "blind": not even that. `old`: a
        yt-dlp that does not know --print-to-file."""
        folder, calls = mkdtemp(prefix="rp-vid8-"), []
        if pct:                                  # a folder whose own name has a `%`: yt-dlp's templates want `%%`
            folder = os.path.join(folder, "100%done")
            os.mkdir(folder)
        translated8 = set(k for k, v in ((info or {}).get("automatic_captions") or {}).items()
                          if any("tlang=" in str(x.get("url") or "") for x in v))

        def fake(cmd, timeout=120, **kw):
            if not (cmd and cmd[0] == "yt-dlp"):
                return real8(cmd, timeout=timeout, **kw)
            calls.append(cmd)
            if old and "--print-to-file" in cmd:
                return 2, b"", b"Usage: yt-dlp [OPTIONS] URL [URL...]\n\nyt-dlp: error: no such option: --print-to-file\n"
            if info is not None and "--print-to-file" in cmd and cut != "blind":
                # (the file's name is an output template, as -o's: `%%` is a `%`)
                with open(cmd[cmd.index("--print-to-file") + 2].replace("%%", "%"), "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(dict(info, formats_table="x")) + "\n")
            asked8 = cmd[cmd.index("--sub-langs") + 1].split(",")
            prefs = cmd[cmd.index("--sub-format") + 1].split("/")
            wanted = [k for k in available if any(re.fullmatch(p, k) for p in asked8)]
            refused = [k for k in wanted if refuse_translated and k in translated8]
            if refused and "--ignore-errors" not in cmd:
                return 1, b"", ("ERROR: Unable to download video subtitles for '%s': HTTP Error 429: Too Many Requests\n"
                                % refused[0]).encode()
            if info is not None and "--write-info-json" in cmd and not cut:
                with open(info_path(cmd), "w", encoding="utf-8") as fh:
                    json.dump(info, fh)
            for key in wanted:
                if key in refused:
                    continue
                formats = available[key]
                ext = next((e for e in prefs if e in formats), list(formats)[-1])
                body = formats[ext]                  # a site's file as it came: text, or the bytes it was in
                with open(os.path.join(folder, "video.%s.%s" % (key, ext)), "wb") as fh:
                    fh.write(body if isinstance(body, bytes) else body.encode("utf-8"))
            if refused:
                return 0, b"", ("WARNING: Unable to download video subtitles for '%s': HTTP Error 429: Too Many Requests\n"
                                % refused[0]).encode()
            return (-1 if cut else rc), b"", err
        real8 = mod8.run
        mod8.run = fake
        os.environ["READ_PAGE_LANG"] = lang
        if sub_langs:
            os.environ["READ_PAGE_SUB_LANGS"] = sub_langs
        try:
            got = mod8.video_text("https://example.org/v", c8, folder)
        except Exception as e:                                    # noqa: BLE001
            got = ("%s: %s" % (type(e).__name__, e), "", "")
        finally:
            mod8.run = real8
            os.environ.pop("READ_PAGE_LANG", None)
            os.environ.pop("READ_PAGE_SUB_LANGS", None)
        return got, calls, folder

    def langs_of(cmd):
        return cmd[cmd.index("--sub-langs") + 1]

    def cues(*texts):
        return "WEBVTT\n\n" + "\n\n".join("00:00:%02d.000 --> 00:00:%02d.500\n%s" % (1 + 40 * i, 3 + 40 * i, t)
                                         for i, t in enumerate(texts)) + "\n"

    # each format, the same two cues (a 40 s gap: two blocks)
    want8 = "[0:01] Hello, it's world\n\n[0:41] Second block"
    formats8 = {
        "srt": "\ufeff1\n00:00:01,000 --> 00:00:03,500\n{\\an8}<i>Hello</i>, it's world\n\n2\n00:00:41,000 --> 00:00:43,500\nSecond block\n",
        "sbv": "0:00:01.000,0:00:03.500\nHello, it's world\n\n0:00:41.000,0:00:43.500\nSecond block\n",
        "ttml": ('<?xml version="1.0"?><tt xmlns="http://www.w3.org/ns/ttml"><body><div>'
                 '<p begin="00:00:01.000" end="00:00:03.500">Hello,<br/>it&apos;s <span>world</span></p>'
                 '<p begin="41s" dur="2.5s">Second block</p></div></body></tt>'),
        "srv1": ('<?xml version="1.0"?><transcript><text start="1" dur="2.5">Hello, it&amp;#39;s world</text>'
                 '<text start="41" dur="2.5">Second block</text></transcript>'),
        "srv3": ('<timedtext format="3"><body><p t="1000" d="2500">Hello, it&#39;s <s>world</s></p>'
                 '<p t="41000" d="2500">Second block</p></body></timedtext>'),
        "json3": json.dumps({"events": [{"tStartMs": 1000, "dDurationMs": 2500, "segs": [{"utf8": "Hello, it's "}, {"utf8": "world"}]},
                                        {"tStartMs": 30000, "dDurationMs": 100},
                                        {"tStartMs": 41000, "dDurationMs": 2500, "segs": [{"utf8": "Second block"}]}]}),
        "ass": ("[Script Info]\nTitle: x\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                "Dialogue: 0,0:00:01.00,0:00:03.50,Default,,0,0,0,,{\\i1}Hello, it's{\\i0}\\Nworld\n"
                "Dialogue: 0,0:00:41.00,0:00:43.50,Default,,0,0,0,,Second block\n"),
        "lrc": "[ti:x]\n[00:01.00]Hello, it's world\n[00:41.00]Second block\n",
    }
    formats8["dfxp"] = formats8["ttml"]
    formats8["srv2"] = formats8["srv3"].replace("<timedtext format=\"3\">", "<timedtext>")
    if sub8 is None:
        check("subtitle formats: scripts/subtitles.py", False, "no readpage.subtitles")
    else:
        wrong = []
        for ext, raw in sorted(formats8.items()):
            got = mod8.vtt_to_text(sub8.to_vtt(raw, ext))
            if got != want8:
                wrong.append("%s: %r" % (ext, got[:70]))
        check("%d subtitle formats (SRT, SBV, TTML, DFXP, srv1-3, json3, ASS, LRC) read as the same two blocks" % len(formats8),
              not wrong, "; ".join(wrong[:2]))
        # an ASS sign or karaoke effect is a vector drawing between {\p1} and {\p0}: its path was words
        ass8 = ("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                "Dialogue: 0,0:00:01.00,0:00:03.50,Sign,,0,0,0,,{\\an7\\pos(10,20)\\p1}m 0 0 l 100 0 100 100 0 100{\\p0}"
                "Hello, it's world\n"
                "Dialogue: 0,0:00:41.00,0:00:43.50,Default,,0,0,0,,Second block{\\p2}m 5 5 l 9 9\n")
        got8 = mod8.vtt_to_text(sub8.to_vtt(ass8, "ass"))
        check("an ASS line's vector drawing ({\\p1}m 0 0 l ...{\\p0}) is no words in the transcript (its path was)",
              got8 == want8, got8[:120])
        vtt8 = sub8.to_vtt(formats8["srt"], "srt")
        check("an SRT becomes a WEBVTT text (dotted times, no index lines): what transcript.vtt holds",
              vtt8.startswith("WEBVTT") and "00:00:01.000 --> 00:00:03.500" in vtt8 and "," not in vtt8.split("\n\n")[1].split("\n")[0],
              vtt8[:80].replace("\n", "/"))
        check("a file of no known format and no cue is no transcript", sub8.to_vtt("{}", "json") == "" and sub8.to_vtt("", "srt") == ""
              and sub8.track_of("video.zh-Hans.vtt") == ("zh-Hans", "vtt") and sub8.track_of("video.info.json") == ("", "")
              and sub8.track_of("transcript.vtt") == ("", "") and sub8.track_of("video.en.json3") == ("en", "json3"),
              str([sub8.track_of(n) for n in ("video.zh-Hans.vtt", "video.info.json", "transcript.vtt")]))

        # a hostile track (a site yt-dlp reads serves it): paragraphs that no "</p>" closes, and openings with no
        # ">", were scanned to the end of the file from each one. Linear means 4 times the size takes about 4
        # times as long; a ratio over 8 fails (the best of two, a time under 0.05 s counted as 0.05 s)
        def hostile_ratio(make, ext):
            best = None
            for _try in range(2):
                times = []
                for n_ in (2000, 8000):
                    raw_ = make(n_)
                    t0_ = time.time()
                    sub8.to_vtt(raw_, ext)
                    times.append(time.time() - t0_)
                r_ = times[1] / max(times[0], 0.05)
                best = r_ if best is None else min(best, r_)
                if best <= 8:
                    break
            return best, times
        hostile8 = {
            "TTML, <p> never closed": (lambda n_: "<tt><body>" + '<p begin="1s" end="2s">x' * n_ + "</body></tt>", "ttml"),
            "srv3, <p> never closed": (lambda n_: "<timedtext><body>" + '<p t="1000" d="500">x' * n_ + "</body></timedtext>", "srv3"),
            "srv1, <text> never closed": (lambda n_: "<transcript>" + '<text start="1" dur="2">x' * n_ + "</transcript>", "srv1"),
            "TTML, <p with no >": (lambda n_: "<tt><body>" + "<p" * n_ + "</p></body></tt>", "ttml"),
        }
        slow8 = []
        for label_, (make_, ext_) in sorted(hostile8.items()):
            ratio_, times_ = hostile_ratio(make_, ext_)
            if ratio_ > 8:
                slow8.append("%s: %.2f s -> %.2f s" % (label_, times_[0], times_[1]))
        check("a hostile subtitle file (paragraphs never closed, openings with no >) is read in linear time",
              not slow8, "; ".join(slow8))
    names8 = ["video.ru.srt", "video.ru.vtt", "video.en.ttml", "video.info.json", "transcript.vtt", "page.md"]
    check("a language with a VTT and an SRT is read in the VTT; a folder's other files are no tracks",
          getattr(mod8, "pick_subtitle", lambda *a: "")(names8, ["ru"]) == "video.ru.vtt"
          and getattr(mod8, "pick_subtitle", lambda *a: "")(["video.info.json", "transcript.vtt"], ["en"]) == "", "")

    # RuTube: its automatic subtitles come as SRT only ("No subtitle format found matching vtt ... using srt")
    RU_SRT = "1\n00:00:01,000 --> 00:00:03,500\nДобрый день, коллеги\n\n2\n00:00:04,000 --> 00:00:06,000\nСегодня говорим о субтитрах\n"
    rutube = {"title": "Лекция", "uploader": "Канал", "subtitles": {"ru": [{"ext": "srt", "name": "Русский • Авто"}]},
              "automatic_captions": {}, "formats": [{"format_id": "default-247-0"}]}
    got, calls, folder = yt_video(rutube, {"ru": {"srt": RU_SRT}}, lang="ru")
    vtt8 = open(os.path.join(folder, "transcript.vtt"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(folder, "transcript.vtt")) else ""
    check("RuTube: a track that comes as SRT is read, named automatic (its own name says so), kept as VTT",
          "Добрый день, коллеги" in got[0] and got[0].startswith("[0:01]") and got[2] == "subtitles ru, automatic"
          and vtt8.startswith("WEBVTT") and "00:00:01.000 --> 00:00:03.500" in vtt8 and len(calls) == 1,
          "%s | %s | %d calls" % (got[0][:50], got[2], len(calls)))
    got, calls, folder = yt_video(rutube, {"ru": {"srt": RU_SRT}}, lang="en")
    check("... for an English reader too: the video's own language is asked for once more",
          "Добрый день" in got[0] and len(calls) == 2 and langs_of(calls[1]) == "ru", "%s | %d calls" % (got[0][:40], len(calls)))
    # yt-dlp writes a site's file as it came: a UTF-16 SRT read as UTF-8 had no cue, a cp1251 one was U+FFFD throughout
    said8 = []
    for codec in ("utf-16", "cp1251"):
        got, calls, folder = yt_video(rutube, {"ru": {"srt": RU_SRT.encode(codec)}}, lang="ru")
        vtt8 = open(os.path.join(folder, "transcript.vtt"), encoding="utf-8").read() if os.path.isfile(
            os.path.join(folder, "transcript.vtt")) else ""
        said8.append((codec, "Добрый день, коллеги" in got[0] and "Сегодня говорим о субтитрах" in vtt8, got[0][:40]))
    check("an SRT in UTF-16 (with its BOM) and one in cp1251 are read, transcript.vtt in UTF-8 (they read as no "
          "cue, and as U+FFFD)", all(ok for _c, ok, _g in said8), str(said8))
    got, calls, _ = yt_video({"title": "T", "language": "de", "subtitles": {"de": [{"ext": "ttml", "name": "Deutsch"}]}},
                             {"de": {"ttml": formats8["ttml"]}}, lang="en")
    check("a site that has TTML only: its track is read all the same", "Hello," in got[0] and got[2] == "subtitles de",
          "%s | %s" % (got[0][:40], got[2]))
    # EBU-TT-D, the broadcasters' TTML, writes every element <tt:...>, and XML allows either quote; a paragraph may
    # have its time on its spans, or under a <div> that has one; yt-dlp names a track by its address: `.xml`
    ebu8 = ('<?xml version="1.0" encoding="UTF-8"?><tt:tt xmlns:tt="http://www.w3.org/ns/ttml" xml:lang="de"><tt:body>'
            "<tt:div><tt:p xml:id='s1' begin='00:00:01.000' end='00:00:03.500'><tt:span>Hello,</tt:span><tt:br/>"
            "<tt:span>it&apos;s world</tt:span></tt:p><tt:p begin=\"41s\" dur=\"2.5s\">Second block</tt:p></tt:div>"
            "</tt:body></tt:tt>")
    if sub8 is not None:
        got8 = [mod8.vtt_to_text(sub8.to_vtt(ebu8, ext)) for ext in ("ttml", "xml")]
        check("EBU-TT-D's TTML (<tt:p>, single quotes, <tt:br/>) reads as the two blocks, named .ttml or .xml (no "
              "cue: 'subtitles were empty')", got8 == [want8, want8], str(got8)[:160])
        timed8 = ('<tt xmlns="http://www.w3.org/ns/ttml"><body><div><p><span begin="00:00:01.000" end="00:00:02.000">'
                  "Hello,</span> <span begin='2s' end='3.5s'>it's world</span></p></div><div begin=\"40s\">"
                  '<p begin="1s" end="3.5s">Second block</p></div></body></tt>')
        got8 = mod8.vtt_to_text(sub8.to_vtt(timed8, "ttml"))
        check("a TTML paragraph timed by its spans, and one under a <div> with a begin, take those times (the first "
              "was left out, the second read 40 s early)", got8 == want8, got8[:120])
    got, calls, _ = yt_video({"title": "T", "language": "de", "subtitles": {"de": [{"ext": "xml", "name": "Deutsch"}]}},
                             {"de": {"xml": ebu8}}, lang="en")
    check("a broadcaster's track yt-dlp named by its address (video.de.xml) is read (it was no track: 'no "
          "subtitles')", "Hello," in got[0] and got[2] == "subtitles de", "%s | %s" % (got[0][:40], got[2]))
    # a cue's text is escaped in the WEBVTT the converters make, and read back tags first, then entities: an SRT's
    # "x < y and y > z" lost the words between its < and >, and a VTT's &amp; and &gt;&gt; stayed in the transcript
    if sub8 is not None:
        srt8 = ("1\n00:00:01,000 --> 00:00:02,000\nif x &lt; y and y &gt; z\n\n"
                "2\n00:00:03,000 --> 00:00:04,000\nAT&amp;T &gt;&gt; next\n")
        got8 = mod8.vtt_to_text(sub8.to_vtt(srt8, "srt"))
        check("an SRT's < and > reach the transcript as they are, \"if x < y and y > z\" (the words between "
              "were taken for a tag)", got8 == "[0:01] if x < y and y > z AT&T >> next", got8)
        plain8 = "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n&gt;&gt; AT&amp;T said &lt;no&gt; <i>now</i>\n"
        roll8 = ("WEBVTT\nKind: captions\nLanguage: en\n\n00:00:00.000 --> 00:00:02.000 align:start position:0%\n \n"
                 "&gt;&gt; we<00:00:00.500><c> met</c><00:00:01.000><c> AT&amp;T</c>\n\n"
                 "00:00:02.000 --> 00:00:02.010 align:start position:0%\n&gt;&gt; we met AT&amp;T\n \n\n"
                 "00:00:02.010 --> 00:00:04.000 align:start position:0%\n&gt;&gt; we met AT&amp;T\n"
                 "then<00:00:02.500><c> left</c>\n")
        got8 = [mod8.vtt_to_text(plain8), mod8.vtt_to_text(roll8)]
        check("a VTT's entities are its text, its tags still out - a plain track and YouTube's rolling one "
              "(\"&gt;&gt; AT&amp;T\" stayed)", got8 == ["[0:01] >> AT&T said <no> now", "[0:00] >> we met AT&T then left"],
              str(got8))
        check("the WEBVTT a converter makes is escaped as WebVTT asks, and its rolling track's lines too",
              "if x &lt; y and y &gt; z" in sub8.to_vtt(srt8, "srt") and "AT&amp;T" in sub8.unrolled(roll8),
              sub8.to_vtt(srt8, "srt")[:90].replace("\n", "/"))

    # a dubbed video: yt-dlp's `language` names the default audio track, and the automatic track is that audio's speech
    ASR = "https://www.youtube.com/api/timedtext?v=x&caps=asr&hl=en&kind=asr&lang=en&fmt=vtt"
    dub = {"title": "新聞", "language": "en", "subtitles": {},
           "formats": [{"format_id": "249-0", "language": "en-US", "format_note": "English (US), low", "acodec": "opus"},
                       {"format_id": "249-1", "language": "zh-Hant", "format_note": "Chinese (Traditional) original (default), low",
                        "acodec": "opus"}],
           "automatic_captions": {"en": [{"url": ASR}], "en-orig": [{"url": ASR}],
                                  "zh-Hant": [{"url": ASR + "&tlang=zh-Hant"}], "zh-Hans": [{"url": ASR + "&tlang=zh-Hans"}]}}
    on8 = {"en": {"vtt": cues("the English dub speaks")}, "en-orig": {"vtt": cues("the English dub speaks")},
           "zh-Hant": {"vtt": cues("機器翻譯")}, "zh-Hans": {"vtt": cues("机器翻译")}}
    got, calls, _ = yt_video(dub, on8, lang="en")
    check("a dub's automatic track is named for what it is: the dub's speech, and the original language",
          "the English dub speaks" in got[0] and "dub" in got[2] and "zh-Hant" in got[2] and "en" in got[2], got[2])
    def kinds_of(info):
        try:
            return mod8.subtitle_kinds(info)
        except Exception as e:                                    # noqa: BLE001
            return {"error": "%s: %s" % (type(e).__name__, e)}
    kinds8 = kinds_of(dub)
    check("... and it is no track of the speaker's: a machine translation of it is worse still",
          kinds8.get("en-orig", "").startswith("dub") and kinds8.get("zh-Hant", "").startswith("translated")
          and kinds_of(dict(dub, formats=[])).get("en-orig") == "auto", str(kinds8))
    got, calls, _ = yt_video(dict(dub, language="zh-Hant"), on8, lang="en")
    check("... the same when yt-dlp's `language` is already the original's", "dub" in got[2], got[2])
    plain = dict(dub, formats=[], language="en")
    got, calls, _ = yt_video(plain, on8, lang="en")
    check("... but an English talk is still `subtitles en, automatic`", got[2] == "subtitles en, automatic", got[2])
    # an automatic track's numbers and names are speech recognition's: the answer says so beside the track - a model
    # could not tell whether a recipe's "0.2 g of active dry yeast" was said or misheard; a
    # person's track says nothing of it
    h_auto = mod8.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp", "track": got[2]}},
                                "content.md", 75, 7188)[0]
    h_human = mod8.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp", "track": "subtitles en"}},
                                 "content.md", 75, 7188)[0]
    check("... and its answer says beside the track that numbers and names may be misheard; a person's track's says "
          "nothing (it said `subtitles en, automatic` alone)",
          "· subtitles en, automatic: numbers and names may be misheard ·" in h_auto and "misheard" not in h_human,
          h_auto)
    # a person's track said `subtitles en-US` and nothing more: the stress round's agent could not tell whose it is.
    # It says the video's own, not speech recognition; a machine translation keeps its words
    h_tr = mod8.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp",
                                                          "track": "subtitles zh-Hans, machine-translated from en"}},
                              "content.md", 75, 7188)[0]
    check("... a person's track says it is the video's own, not speech recognition; a machine translation does not",
          "· subtitles en: the video's own, not speech recognition ·" in h_human and "video's own" not in h_auto
          and "video's own" not in h_tr, "%s | %s" % (h_human, h_tr))
    human_zh = dict(dub, subtitles={"zh-Hant": [{"ext": "vtt", "name": "Chinese (Traditional)"}]})
    on_zh = dict(on8, **{"zh-Hant": {"vtt": cues("人工字幕")}})
    got, calls, _ = yt_video(human_zh, on_zh, lang="en")
    check("a dubbed video's human track in the original language is asked for and read before the dub's speech",
          "人工字幕" in got[0] and got[2] == "subtitles zh-Hant" and len(calls) == 2 and langs_of(calls[1]) == "zh-Hant",
          "%s | %s | %d calls" % (got[0][:30], got[2], len(calls)))
    got, calls, _ = yt_video(human_zh, on_zh, lang="zh-TW")
    check("... and a reader of Chinese has it at once", "人工字幕" in got[0] and len(calls) == 1, "%d calls" % len(calls))
    # the Arabic dub of an English talk is no more the talk than the English dub of a Chinese one
    multi = {"title": "Keynote", "language": "en-US", "subtitles": {},
             "formats": [{"format_id": "139-0", "language": "ar", "format_note": "Arabic, low", "acodec": "x"},
                         {"format_id": "139-1", "language": "ru", "format_note": "Russian, low", "acodec": "x"},
                         {"format_id": "139-2", "language": "en-US", "format_note": "English (US) original (default), low",
                          "acodec": "x"}],
             "automatic_captions": {k: [{"url": ASR.replace("lang=en", "lang=" + k.split("-")[0])}] for k in
                                    ("ar-orig", "ru-orig", "en-orig")}}
    got, calls, _ = yt_video(multi, {"ar-orig": {"vtt": cues("arabic")}, "ru-orig": {"vtt": cues("russian dub")},
                                     "en-orig": {"vtt": cues("the talk itself")}}, lang="ru")
    check("a talk dubbed into the reader's language is read in its own words, not in the dub's",
          "the talk itself" in got[0] and got[2] == "subtitles en, automatic", "%s | %s" % (got[0][:30], got[2]))
    # ... and so when yt-dlp is stopped at the video's time with a recognition for each of twenty dubs still coming:
    # it writes its info file after the last track, so the cut left none - nothing said which track is the speaker's,
    # the first by name was read (`ar-orig`, an English tutorial in Arabic), and the answer called it "the video's
    # own, not speech recognition", with no title, channel or date. yt-dlp is
    # told to print the info before the tracks, and it is read where the info file is not
    dub_tracks = {"ar-orig": {"vtt": cues("arabic")}, "ru-orig": {"vtt": cues("russian dub")},
                  "en-orig": {"vtt": cues("the talk itself")}}
    got, calls, folder = yt_video(multi, dub_tracks, lang="ru", cut="early")
    meta467 = dict(getattr(mod8, "_VIDEO", {}).get("meta") or {})
    check("a many-dub video whose call is cut before yt-dlp's info file: the info it printed before the tracks "
          "says which is the speaker's - the talk itself, named, with the video's title; nothing of the early file "
          "stays",
          "the talk itself" in got[0] and got[2] == "subtitles en, automatic" and got[1].startswith("Keynote")
          and "--print-to-file" in calls[0] and not [f for f in os.listdir(folder) if "early" in f],
          "%s | %s | %s | %s | %s" % (got[0][:30], got[2], got[1], meta467, sorted(os.listdir(folder))))
    # ... where not even that came (stopped in its first seconds), nothing is known of the tracks but their names:
    # a `-orig` track is YouTube's recognition of one audio track, the reader's language first, and the answer says
    # what it does not know - never "the video's own"
    seen467 = []
    for lang467 in ("en", "ru", "de"):
        got, calls, _ = yt_video(multi, dub_tracks, lang=lang467, cut="blind")
        head467 = mod8.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp", "track": got[2]}},
                                     "content.md", 5, 300)[0]
        seen467.append((got[0].split("] ", 1)[-1].strip(), got[2], "video's own" in head467, "may be misheard" in head467,
                        (getattr(mod8, "_VIDEO", {}).get("advice") or "")[:40]))
    check("... with no info at all a `-orig` track is the reader's language's first (English's for a German "
          "reader, whose list ends with it; `ar-orig` was read for its name), said as automatic, the speaker's or a "
          "dub's - never as the video's own - and the advice says yt-dlp was stopped",
          [x[0] for x in seen467] == ["the talk itself", "russian dub", "the talk itself"]
          and all(x[1] == "subtitles %s, automatic, the speaker's or a dub's" % k and not x[2] and x[3]
                  and x[4].startswith("yt-dlp was stopped") for x, k in zip(seen467, ("en", "ru", "en"))),
          str(seen467))
    got, calls, _ = yt_video({"title": "T"}, {"en": {"vtt": cues("words of a track")}}, lang="en", cut="blind")
    head467 = mod8.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp", "track": got[2]}},
                                 "content.md", 5, 300)[0]
    check("... and a track that is no `-orig`, with no info, is of a kind not known: the answer says so and "
          "claims nothing", got[2] == "subtitles en, of a kind not known" and "video's own" not in head467
          and "misheard" not in head467 and "words of a track" in got[0], "%s | %s" % (got[2], head467))
    # a yt-dlp older than the option stops at once with its usage: the call is made again without it, as before
    # the call names the video alone (an address with its playlist's `&list=` was walked as the playlist), and a `%`
    # of the folder's own name is `%%` in the template yt-dlp reads
    got, calls, folder = yt_video(multi, dub_tracks, lang="ru", cut="early", pct=True)
    args467 = calls[0]
    got2, calls2, _ = yt_video(dict(multi, title="Keynote two"), dub_tracks, lang="ru", cut="blind")
    os.environ["READ_PAGE_LANG"] = "ru"
    real467, seen467b = mod8.run, []

    def stale_run(cmd, timeout=120, **kw):                 # a call stopped before it printed anything
        seen467b.append(os.path.exists(cmd[cmd.index("--print-to-file") + 2].replace("%%", "%")))
        return -1, b"", b""
    mod8.run = stale_run
    try:
        got3 = mod8.video_text("https://example.org/v", c8, folder)
    finally:
        mod8.run = real467
        os.environ.pop("READ_PAGE_LANG", None)
    check("the call names the video alone (--no-playlist), a `%` of the folder is `%%` in -o, the early file "
          "is outside that folder, and no call finds an early file of another",
          "--no-playlist" in args467 and "100%%done" in args467[args467.index("-o") + 1]
          and "100%%done" not in args467[args467.index("--print-to-file") + 2] and got[1].startswith("Keynote")
          and "the talk itself" in got[0] and seen467b == [False] and not got3[1].startswith("A stale"),
          "%s | %s | %s | %s" % (args467[args467.index("-o") + 1][-30:], got[1], seen467b, got3[1:]))
    got, calls, folder = yt_video(multi, dub_tracks, lang="ru", old=True)
    check("a yt-dlp that does not know --print-to-file is called again without it: the same answer as before",
          "the talk itself" in got[0] and got[2] == "subtitles en, automatic" and len(calls) == 2
          and "--print-to-file" in calls[0] and "--print-to-file" not in calls[1],
          "%s | %s | %d calls" % (got[0][:30], got[2], len(calls)))

    # a human track in the language spoken is better than YouTube's recognition, whoever asks
    ru_info = {"title": "Лекция", "language": "ru", "subtitles": {"ru": [{"ext": "vtt", "name": "Russian"}]},
               "automatic_captions": {"ru-orig": [{"url": ASR.replace("lang=en", "lang=ru")}]}}
    ru_tracks = {"ru-orig": {"vtt": cues("распознано машиной")}, "ru": {"vtt": cues("написано человеком")}}
    got, calls, _ = yt_video(ru_info, ru_tracks, lang="en")
    check("a Russian talk with human subtitles, read by an English user: the human track, named, not the recognition",
          "написано человеком" in got[0] and got[2] == "subtitles ru" and len(calls) == 2 and langs_of(calls[1]) == "ru",
          "%s | %s | %d calls" % (got[0][:30], got[2], len(calls)))
    got, calls, _ = yt_video(ru_info, ru_tracks, lang="ru")
    check("... a Russian reader has it at once, with one call", "написано человеком" in got[0] and len(calls) == 1, "%d calls" % len(calls))
    machine_only = dict(ru_info, subtitles={})
    got, calls, _ = yt_video(machine_only, ru_tracks, lang="en")
    check("... without a human track the recognition is read, and no second call is made",
          "распознано машиной" in got[0] and got[2] == "subtitles ru, automatic" and len(calls) == 1, "%s | %d calls" % (got[2], len(calls)))
    en_info = {"title": "Talk", "language": "en", "subtitles": {"fr": [{"ext": "vtt"}]},
               "automatic_captions": {"en": [{"url": ASR}], "en-orig": [{"url": ASR}]}}
    got, calls, _ = yt_video(en_info, {"en": {"vtt": cues("english words")}, "en-orig": {"vtt": cues("english words")},
                                       "fr": {"vtt": cues("mots")}}, lang="en")
    check("... nor for an English talk whose only human track is a translation", got[2] == "subtitles en, automatic" and len(calls) == 1,
          "%s | %d calls" % (got[2], len(calls)))
    news = {"title": "Headlines", "language": "en", "automatic_captions": {"en": [{"url": ASR}], "en-orig": [{"url": ASR}]},
            "subtitles": {"en-uYU-mmqFLq8": [{"ext": "vtt", "name": "English - CC1"}], "en-JkeT_87f4cc": [{"ext": "vtt", "name": "English - DTVCC1"}]}}
    got, calls, _ = yt_video(news, {"en": {"vtt": cues("recognised")}, "en-orig": {"vtt": cues("recognised")},
                                    "en-uYU-mmqFLq8": {"vtt": cues("CC ONE")}}, lang="en")
    check("... nor for a broadcaster's several caption tracks of the language (CC1, DTVCC1: 15 s each to fetch)",
          "recognised" in got[0] and len(calls) == 1, "%s | %d calls" % (got[2], len(calls)))
    pt = {"title": "Fala", "language": "pt-BR", "automatic_captions": {"pt-orig": [{"url": ASR.replace("lang=en", "lang=pt")}]},
          "subtitles": {"pt-PT": [{"ext": "vtt", "name": "Portuguese (Portugal)"}]}}
    got, calls, _ = yt_video(pt, {"pt-orig": {"vtt": cues("reconhecido")}, "pt-PT": {"vtt": cues("legendado")}}, lang="en")
    check("... but a regional variant of the language spoken is its human track (pt-BR spoken, pt-PT subtitles)",
          "legendado" in got[0] and got[2] == "subtitles pt-PT" and len(calls) == 2, "%s | %d calls" % (got[2], len(calls)))
    got, calls, _ = yt_video(ru_info, ru_tracks, lang="en", sub_langs="en")
    check("READ_PAGE_SUB_LANGS is the user's own word: no second call is made for the speaker's track",
          len(calls) == 1 and "распознано машиной" not in got[0] and "написано человеком" not in got[0], "%d calls" % len(calls))

    # YouTube answers 429 to a machine translation, and the user's `en` is one for a Russian talk: yt-dlp stopped there
    # with nothing written, so every video not in the user's own language was "no subtitles"
    ru_tr = {"title": "Лекция", "language": "ru", "subtitles": {},
             "automatic_captions": {"ru-orig": [{"url": ASR.replace("lang=en", "lang=ru")}],
                                    "en": [{"url": ASR.replace("lang=en", "lang=ru") + "&tlang=en"}]}}
    tr_tracks = {"ru-orig": {"vtt": cues("распознано машиной")}, "en": {"vtt": cues("machine translation")}}
    got, calls, _ = yt_video(ru_tr, tr_tracks, lang="en", refuse_translated=True)
    check("a Russian talk read by an English user, YouTube refusing its machine translation: the recognition is read",
          "распознано машиной" in got[0] and got[2] == "subtitles ru, automatic" and "--ignore-errors" in calls[0],
          "%s | %s" % (got[0][:30], got[2]))
    got, calls, _ = yt_video(dict(ru_info, automatic_captions=ru_tr["automatic_captions"]), dict(tr_tracks, ru=ru_tracks["ru"]),
                             lang="en", refuse_translated=True)
    check("... and the human track of the speaker's language is still asked for", "написано человеком" in got[0] and got[2] == "subtitles ru",
          "%s | %s | %d calls" % (got[0][:30], got[2], len(calls)))
    only_tr = {"title": "T", "language": "ru", "subtitles": {}, "automatic_captions": {"en": ru_tr["automatic_captions"]["en"]}}
    got, calls, _ = yt_video(only_tr, {"en": {"vtt": cues("machine translation")}}, lang="en", refuse_translated=True)
    check("... and when the refusal leaves nothing, the answer says so, not `no subtitles`",
          "refused" in got[2] and "429" in got[2] and getattr(mod8, "_VIDEO", {}).get("kind") == "limit", got[2])

    # YouTube's automatic captions roll: a cue is a screen of two rows (three on a broadcaster's), the line before and the
    # new line, whose words carry their times; a cue of 10 ms shows the new line alone before the next one; a row of one
    # space is an empty one. Every phrase stood in three cues, and in the answer three times (x3.07 the words over 48
    # real tracks, a one-hour talk of 8 700 words reaching the agent as 26 700)
    def at8(t):
        ms = int(round(t * 1000))
        return "%02d:%02d:%02d.%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)

    def timed8(text, t0):
        words = text.split()
        return words[0] + "".join("<%s><c> %s</c>" % (at8(t0 + 0.4 * (k + 1)), w) for k, w in enumerate(words[1:]))

    def rolling8(lines, rows=2):
        """The VTT YouTube writes for `lines` ([(start, text)]): each one shown from its start to the next one's."""
        out, above = ["WEBVTT\nKind: captions\nLanguage: en"], []
        for n, (start, text) in enumerate(lines):
            end = lines[n + 1][0] - 0.01 if n + 1 < len(lines) else start + 3.0
            screen = ([" "] * rows + above)[-(rows - 1):] if rows > 1 else []
            out.append("%s --> %s align:start position:0%%\n%s" % (at8(start), at8(end), "\n".join(screen + [timed8(text, start)])))
            above = above + [text]
            screen = ([" "] * rows + above)[-(rows - 1):]
            out.append("%s --> %s align:start position:0%%\n%s\n " % (at8(end), at8(end + 0.01), "\n".join(screen)))
        return "\n\n".join(out) + "\n\n"
    said8 = [(1.0, "so today we talk about captions"), (4.2, "and how they roll up the screen"),
             (7.4, "no no no that is not what I meant"), (10.6, "when you think in categories you"),
             (13.8, "underestimate how different two facts are"), (17.0, "when you think in categories you"),
             (20.2, "overestimate how different they are"), (23.4, "100"), (24.0, "percent of the time"),
             (45.0, "[Music]"), (46.5, "thank you")]
    spoken8 = [t for _, t in said8]
    want_rolled = "[0:01] " + " ".join(spoken8[:9]) + "\n\n[0:45] " + " ".join(spoken8[9:])
    got8 = [mod8.vtt_to_text(rolling8(said8, rows)) for rows in (2, 3)]
    check("YouTube's rolling captions: every line is read once, a line said again stays, a line of digits stays, "
          "and a pause of 20 s starts a block", got8[0] == want_rolled, "%d words, %r" % (len(got8[0].split()), got8[0][:120]))
    check("... a screen of three rows reads the same", got8[1] == want_rolled, "%d words, %r" % (len(got8[1].split()), got8[1][:120]))
    rolled_info = {"title": "Talk", "language": "en", "automatic_captions": {"en": [{"url": ASR}], "en-orig": [{"url": ASR}]}}
    got, calls, folder = yt_video(rolled_info, {"en": {"vtt": rolling8(said8)}, "en-orig": {"vtt": rolling8(said8)}}, lang="en")
    kept8 = open(os.path.join(folder, "transcript.vtt"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(folder, "transcript.vtt")) else ""
    check("... the answer says so and the cues kept as transcript.vtt hold each line once, with the time it came in",
          got[0] == want_rolled and got[2] == "subtitles en, automatic" and kept8.startswith("WEBVTT")
          and kept8.count("underestimate") == 1 and kept8.count("when you think in categories you") == 2
          and "00:00:13.800 --> 00:00:16.990\nunderestimate how different two facts are" in kept8 and "<c>" not in kept8,
          "%r | %s | %d words kept" % (got[0][:50], got[2], len(kept8.split())))
    human8 = ("WEBVTT\n\n00:00:01.000 --> 00:00:02.500\nfirst line\n\n00:00:02.500 --> 00:00:04.000\nfirst line\nsecond line\n\n"
              "00:00:04.000 --> 00:00:05.500\nsecond line\nthird line\n")
    check("a person's roll-up captions have no word times and are read as they were (this is YouTube's automatic form only)",
          mod8.vtt_to_text(human8) == "[0:01] first line first line second line second line third line",
          mod8.vtt_to_text(human8))
    got, calls, folder = yt_video({"title": "Talk", "language": "en", "subtitles": {"en": [{"ext": "vtt", "name": "English"}]}},
                                  {"en": {"vtt": human8}}, lang="en")
    check("... and a track with no rolling in it is kept as transcript.vtt byte for byte",
          open(os.path.join(folder, "transcript.vtt"), "rb").read() == open(os.path.join(folder, "video.en.vtt"), "rb").read()
          and got[2] == "subtitles en", got[2])
    karaoke8 = "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nsing<00:00:01.500><c> along</c>\n\n00:00:05.000 --> 00:00:07.000\nsing<00:00:05.500><c> along</c>\n"
    check("a track with word times and no line carried up is not rolling either: a line said twice is read twice",
          mod8.vtt_to_text(karaoke8) == "[0:01] sing along\n\n[0:05] sing along", mod8.vtt_to_text(karaoke8))

    # a video that has not started yet, and a refusal: what happened, and what to do
    upcoming =b"ERROR: [youtube] 1hEmuJOxNTI: This live event will begin in 38 days.\n"
    got, calls, _ = yt_video(None, {}, rc=1, err=upcoming)
    check("a video that has not premiered: the note says so, with what YouTube said",
          "has not started yet" in got[2] and "38 days" in got[2] and "READ_PAGE_SUB_LANGS" not in got[2]
          and getattr(mod8, "_VIDEO", {}).get("kind") == "upcoming" and "--refresh" in getattr(mod8, "_VIDEO", {}).get("advice", ""), got[2])
    got, calls, _ = yt_video(None, {}, rc=1, err=b"ERROR: [youtube] abc: Premieres in 2 hours\n")
    check("... a premiere too", "has not started yet" in got[2] and "2 hours" in got[2], got[2])
    got, calls, _ = yt_video(None, {}, rc=1, err=b"ERROR: Unable to download video subtitles for 'en': HTTP Error 429: Too Many Requests\n")
    check("a refused request for subtitles is said, not 'no subtitles'",
          "refused" in got[2] and "429" in got[2] and getattr(mod8, "_VIDEO", {}).get("kind") == "limit", got[2])
    got, calls, _ = yt_video(None, {}, rc=1, err=b"ERROR: [youtube] abc: Private video. Sign in if you've been granted access\n")
    check("any other error yt-dlp stops with is said in its words", "Private video" in got[2] and getattr(mod8, "_VIDEO", {}).get("kind") == "error", got[2])
    got, calls, _ = yt_video({"title": "T", "language": "en"}, {}, rc=0)
    check("no error and no track is `no subtitles`, with the way to ask for another language",
          got[2].startswith("no subtitles in en") and "READ_PAGE_SUB_LANGS" in got[2] and getattr(mod8, "_VIDEO", {}).get("kind") == "", got[2])

    got, calls, _ = yt_video({"title": "T", "language": "zh-Hant", "subtitles": {"live_chat": [{"ext": "json"}]}},
                             {"live_chat": {"json": "{}"}}, lang="en")
    check("a live chat replay is no subtitle track: a video that has only that is not asked again for it",
          len(calls) == 1 and got[2].startswith("no subtitles in en"), "%d calls | %s" % (len(calls), got[2]))

    # the answer: the advice, the missing line, and no road tried that cannot have a track
    mod9 = module()
    mod9.VIDEO_URL = re.compile(r"/watch-page")
    c9 = mod9.caps()
    c9["cli"]["yt-dlp"] = "yt-dlp"
    mod9.caps = lambda *a, **k: c9
    real9 = mod9.run
    mod9.run = lambda cmd, timeout=120, **kw: ((1, b"", upcoming) if cmd and cmd[0] == "yt-dlp" else real9(cmd, timeout=timeout, **kw))
    tried9 = []
    mod9.transcript_video = lambda url, workdir: (tried9.append("transcript-api"), ("", ""))[1]
    mod9.markitdown_video = lambda url, c: (tried9.append("markitdown"), ("", ""))[1]
    m, text = inproc(mod9, [s.public.url("/watch-page")])
    miss9 = [x for x in m.get("missing") or [] if x.get("what") == "transcript"]
    check("a video that has not started: the page is read, the advice says why there is no text and when to come back",
          m.get("status") == "ok" and "VIDEO-SITE-PAGE" in text and (m.get("advice") or "").startswith("the video has not started yet")
          and "38 days" in (m.get("advice") or "") and "--refresh" in (m.get("advice") or ""), (m.get("advice") or "")[:140])
    check("... the missing line has no `set READ_PAGE_SUB_LANGS`, and no other road to a track is tried",
          bool(miss9) and "READ_PAGE_SUB_LANGS" not in json.dumps(miss9) and "--refresh" in miss9[0].get("fix", "") and not tried9,
          "%s %s" % (miss9, tried9))

    # a video's description - a recipe's figures, its links and chapters - was in none of the answer's files, so an
    # automatic track's misheard numbers could not be checked against it, and the header named
    # neither the channel nor the date
    mod10 = module()
    mod10.VIDEO_URL = re.compile(r"/watch-page")
    c10 = mod10.caps()
    c10["cli"]["yt-dlp"] = "yt-dlp"
    mod10.caps = lambda *a, **k: c10
    real10 = mod10.run
    desc10 = ("If you're serious about making pizza at home, this is the dough I make every week.\n\nIngredients:\n"
              "800 g flour 00\n520 ml water\n22 g salt\n0.2 g active dry yeast\n\n0:00 Intro\n1:30 Mixing the dough")
    info10 = {"title": "Neapolitan pizza at home", "channel": "Dough Bench Kitchen", "uploader": "Dough Bench Kitchen",
              "upload_date": "20260314", "description": desc10, "language": "en",
              "subtitles": {"en": [{"ext": "vtt", "name": "English"}]}}

    def fake10(cmd, timeout=120, **kw):
        if not (cmd and cmd[0] == "yt-dlp"):
            return real10(cmd, timeout=timeout, **kw)
        folder10 = os.path.dirname(cmd[cmd.index("-o") + 1])
        if "--write-info-json" in cmd:
            with open(info_path(cmd), "w", encoding="utf-8") as fh:
                json.dump(info10, fh)
        with open(os.path.join(folder10, "video.en.vtt"), "w", encoding="utf-8") as fh:
            fh.write(cues("We scale 800 g of flour and 520 ml of water", "Then 0.2 g of yeast and the salt"))
        return 0, b"", b""
    mod10.run = fake10
    os.environ["READ_PAGE_LANG"] = "en"
    try:
        m, text = inproc(mod10, [s.public.url("/watch-page")])
    finally:
        os.environ.pop("READ_PAGE_LANG", None)
    page10 = open(os.path.join(m["dir"], "page.md"), encoding="utf-8").read() if m.get("dir") else ""
    lines10 = page10.split("\n")
    at10 = (m.get("content") or {}).get("description_line") or 0
    check("a video read by its subtitles: page.md is the transcript, then the uploader's description under its "
          "heading, at the line the manifest names; content.md is the transcript alone",
          "800 g of flour" in text and "Ingredients" not in text and page10.startswith(text.rstrip("\n"))
          and 0 < at10 <= len(lines10) and lines10[at10 - 1] == "## The video's description"
          and "0.2 g active dry yeast" in "\n".join(lines10[at10:]), "%s | line %s of %d" % (text[:60], at10, len(lines10)))
    pg10 = m.get("page") or {}
    check("... the manifest's page names the channel, the day it was uploaded and the description",
          pg10.get("author") == "Dough Bench Kitchen" and pg10.get("published") == "2026-03-14"
          and str(pg10.get("description") or "").startswith("If you're serious"), json.dumps(pg10)[:160])
    nl10 = len(open(os.path.join(m["dir"], "content.md"), encoding="utf-8").read().split("\n")) if m.get("dir") else 0
    h10 = mod10.answer.header(m, "content.md", nl10, len(text.encode("utf-8")))
    check("... and the answer says who made it and when, after the engine, and where the description is",
          "· video:yt-dlp · by \"Dough Bench Kitchen\", 2026-03-14 · subtitles en" in h10[0]
          and "outside the text: the video's description, %d B - page.md from line %d" % (
              len(desc10.encode("utf-8")), at10) in h10, "%s | %s" % (h10[0], [r for r in h10 if "outside" in r]))
    h10b = mod10.answer.header({"status": "ok", "content": {"engine": "video:yt-dlp", "track": "subtitles en"},
                                "page": {"author": "A Channel With A Very Long Name Indeed Truly Long"}},
                               "content.md", 75, 7188)[0]
    check("... a long channel's name is cut at 40 characters; a page that is no video says no `by`",
          "· by \"A Channel With A Very Long Name Indeed…\" ·" in h10b
          and " · by " not in mod10.answer.header({"status": "ok", "content": {"engine": "defuddle"},
                                                   "page": {"author": "Someone", "published": "2026-01-02"}},
                                                  "content.md", 75, 7188)[0], h10b)

    # ------------------------------------------------ Jina gets the address in a POST body
    import http.server
    import socketserver
    got = []

    class Jina(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n).decode("utf-8", "replace")
            got.append(("POST", body, self.headers.get("X-No-Cache", "")))
            cached = len(got) == 1 and "/cached" in body
            text = ("Warning: This is a cached snapshot of the original page, consider retry with caching opt-out.\n\n"
                    if cached else "") + "Title: Doc\n\nMarkdown Content:\n" + "JINA-TEXT " + EN
            if "/walled" in body:
                text = "Title: Just a moment...\n\nMarkdown Content:\nChecking your browser before accessing the site."
            b = text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            got.append(("GET", self.path, ""))
            self.send_response(405)
            self.end_headers()

        def log_message(self, *a):
            pass

    jsrv = socketserver.ThreadingTCPServer((PUBLIC, 0), Jina)
    jsrv.daemon_threads = True
    threading.Thread(target=jsrv.serve_forever, daemon=True).start()
    mod4 = module()
    mod4.JINA_URL = "http://%s:%d/" % (PUBLIC, jsrv.server_address[1])
    mod4.READERS = ("jina",)               # the chain itself is tests/sources.py; nothing real is asked
    os.environ.pop("FIRECRAWL_API_KEY", None)
    target = "https://docs.example.org/путь/#/quickstart"
    text, eng, st, note = mod4.external_read(target, mod4.caps())
    sent = got[-1] if got else ("", "", "")
    check("Jina is asked by POST, with the #/ route and the Cyrillic path intact",
          sent[0] == "POST" and json.loads(sent[1] or "{}").get("url") == target and "JINA-TEXT" in (text or ""),
          "%s %s" % (sent[0], (sent[1] or "")[:80]))
    got.clear()
    text, eng, st, note = mod4.external_read("https://example.org/cached", mod4.caps())
    check("a cached snapshot is asked again with x-no-cache", len(got) == 2 and got[1][2].lower() == "true"
          and "JINA-TEXT" in (text or ""), str([(g[0], g[2]) for g in got]))
    got.clear()
    text, eng, st, note = mod4.external_read("https://example.org/walled", mod4.caps())
    check("a wall that Jina hit is not text", not text, note[:70])
    jsrv.shutdown()

    # ------------------------------------------------ no curl_cffi and no curl - urllib reads the page
    mod5 = module()
    caps0 = mod5.caps()
    caps0["libs"]["curl_cffi"] = False
    mod5.caps = lambda: caps0
    real_which = mod5.which
    mod5.which = lambda name: None if "curl" in str(name) else real_which(name)
    m, text = inproc(mod5, [s.public.url("/utf8")])
    check("without curl_cffi and curl the page is still read (urllib)",
          m.get("status") == "ok" and "булок" in text and "urllib" in str((m.get("chain") or {}).get("tried")),
          "%s %s" % (m.get("status"), (m.get("chain") or {}).get("tried")))

    # ------------------------------------------------ defuddle knows the page's address
    if mod5.which("defuddle") or real_which("defuddle"):
        r = run_read(s.public.url("/relative"))
        body = r.file("content.md")
        check("relative links resolve against the page, never about:blank",
              "about:blank" not in body and s.public.url("/docs/next.html") in body
              and s.public.url("/part2.html") in body,
              [ln for ln in body.split("\n") if "next" in ln][:1])
    else:
        check.skip("defuddle and relative links", "defuddle is not installed here")

    # ------------------------------------------------ a wall: the advice names no step that only repeats
    # 2026-11-19: --alternate opened none of 8 walls in a measured run (the browser had been at 6, and
    # met the same wall at the other 2), and agents at a wall spent a call on it, because the advice
    # named it
    wall = ("<!doctype html><html><head><title>Just a moment...</title></head><body><h1>Just a moment...</h1>"
            "<p>Checking your browser before accessing the site.</p></body></html>").encode("utf-8")
    pub["/wall"] = (403, H, wall)
    mod6 = module()
    mod6.SKIP.add("browser")
    asked = []
    mod6.external_read = lambda url, c, refresh=False: (asked.append(url), (
        "", "reader:jina/defuddle.md", 403, "jina: the page answered it 403"))[1]
    m, _ = inproc(mod6, [s.public.url("/wall")])
    adv = m.get("advice") or ""
    check("a wall, readers not allowed yet: the advice is --allow-external and nothing else",
          m.get("status") == "blocked" and "--allow-external" in adv and "--alternate" not in adv and not asked, adv)
    m, _ = inproc(mod6, [s.public.url("/wall"), "--allow-external"])
    adv = m.get("advice") or ""
    check("a wall the readers did not pass either: no flag is named, the next step is another source",
          m.get("status") == "blocked" and bool(asked) and "--" not in adv and "the public readers were stopped too" in adv
          and "another source" in adv, adv)
    mod7 = module()
    mod7.SKIP.add("browser")
    pub["/hollow"] = (200, H, b"<!doctype html><html><head><title>App</title></head><body><div id='root'></div>"
                              b"<script>render()</script></body></html>")
    m, _ = inproc(mod7, [s.public.url("/hollow")])
    adv = m.get("advice") or ""
    check("an empty page with no browser to render it: --alternate is not offered, a reader is",
          m.get("status") == "empty" and "--alternate" not in adv and "--allow-external" in adv, adv)

    # ------------------------------------------------ JSON-LD holds any type anywhere: a read does not end on it
    for i, (author, date, want) in enumerate((('[["Ann Lee", "Bo Ray"]]', '"2026-01-02"', ("Ann Lee", "2026-01-02")),
                                              ('{"name": ["", "Ann Lee"]}', '["2026-01-02"]', ("Ann Lee", "2026-01-02")),
                                              ('[{"name": {"@value": "Ann Lee"}}]', '20260102', ("Ann Lee", None)),
                                              ('7', '{}', (None, None)), ('[[[[[["deep"]]]]]]', 'null', (None, None)))):
        pub["/ld-%d" % i] = (200, H, page("Story %d" % i, EN, "<script type='application/ld+json'>{\"@type\": \"NewsArticle\", "
                                          "\"headline\": [\"Story\"], \"author\": %s, \"datePublished\": %s}</script>" % (author, date)).encode("utf-8"))
        m, text = inproc(module(), [s.public.url("/ld-%d" % i)])
        pg = m.get("page") or {}
        check("JSON-LD with the author %s and the date %s: the page is read, and they are named or left out" % (author, date),
              m.get("status") == "ok" and "harder than it looks" in text and (pg.get("author"), pg.get("published")) == want,
              "%s | %s" % (m.get("status"), json.dumps(pg)[:160]))

    # ------------------------------------------------ a thin app page goes to the browser by itself
    # 2026-11-19, 168 pages measured: four gave under 200 words while shipping 40 KB+ of data
    # for their own scripts (soundcloud 50 words, aliexpress 79, ivi 163, a GitHub issue 118), and
    # the browser then gave 30, 9 and 5 times the text on three of them. Only --alternate reached
    # it, and an agent on ivi kept digging in raw.html until its turns ran out.
    state = json.dumps({"items": [{"id": i, "title": "Film number %d" % i, "about": EN[:120]} for i in range(400)]})
    teaser = "<p>" + " ".join(["teaser"] * 150) + "</p>"
    shell = "<!doctype html><html><head><title>Portal</title></head><body><main><h1>Portal</h1>%s</main>%s</body></html>"
    pub["/thin-app"] = (200, H, (shell % (teaser, "<script id='__NEXT_DATA__' type='application/json'>%s</script>"
                                          % state)).encode("utf-8"))
    pub["/short-page"] = (200, H, (shell % (teaser, "<script>console.log('a short page with a script')</script>")).encode("utf-8"))
    # JSON-LD is for search engines, no script draws it: a product page with its reviews as 63 KB of
    # it went to the browser for 3.2 s and the same 144 words (2026-11-21)
    pub["/ld-json"] = (200, H, (shell % (teaser, "<script type='application/ld+json'>%s</script>" % state)).encode("utf-8"))
    mod8 = module()
    mod8.SKIP.add("browser")                     # the decision is what is tested: the browser's turn is recorded
    asked8 = []
    for path in ("/thin-app", "/short-page", "/ld-json"):
        m, _ = inproc(mod8, [s.public.url(path)])
        asked8.append([x.get("why") for x in (m.get("chain") or {}).get("skipped") or [] if x.get("tier") == "browser"])
    check("under 200 words beside 40 KB+ of the page's own data: the browser's turn; a short page with a script: not",
          bool(asked8[0]) and not asked8[1] and len(state) > 40000, "%s / %s (%d KB of data)" % (asked8[0], asked8[1], len(state) // 1000))
    check("... nor a short page whose data is JSON-LD for search engines (application/ld+json)",
          not asked8[2] and mod8.shipped_state("<script type=\"application/ld+json\">%s</script>" % state) == 0,
          str(asked8[2]))
finally:
    s.stop()

sys.exit(check.done())
