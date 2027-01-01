"""The browser tier, exercised for real on whatever OS this is.

    python -X utf8 tests/browser_live.py

No network: three local servers stand in for the three cases the tier exists for.

  1. a shell that fills itself a moment after load (the ordinary SPA);
  2. a shell that fills *after* the 10-second budget - the mount watch;
  3. a members-only page that only renders when the request carries the session cookie the HTTP
     tier was given.

Skipped when this machine has no Playwright/Patchright or no Chromium: it is the one suite that
cannot run on a bare runner, and it says so instead of passing quietly.
"""
import glob
import http.server
import importlib.util
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPT = os.path.join(SKILL, "scripts", "readpage.py")
sys.path.insert(0, HERE)
from harness import mkdtemp, note_failure  # noqa: E402 - the harness drops the user's debug log switches, the paid readers' keys
ok = failed = skipped = 0


def check(name, good, detail=""):
    global ok, failed
    if good:
        ok += 1
        print("OK   %-58s %s" % (name, detail))
    else:
        failed += 1
        note_failure()
        print("FAIL %-58s %s" % (name, detail))


def skip(name, why):
    global skipped
    skipped += 1
    print("SKIP %-58s %s" % (name, why))


spec = importlib.util.spec_from_file_location("rp_live", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

caps = mod.caps()
have_driver = bool(caps["libs"].get("patchright") or caps["libs"].get("playwright"))
have_browser = bool(caps.get("browsers"))
if not (have_driver and have_browser):
    skip("browser tier", "no driver" if not have_driver else "no Chromium")
    print("\n%d ok, %d failed, %d skipped" % (ok, failed, skipped))
    sys.exit(0)

WORDS = ("the article body arrives only after the framework has mounted it into the page. " * 12)
SHELL = """<!doctype html><html><head><title>Shell</title></head><body><div id="app"></div>
<script>setTimeout(function(){ document.getElementById("app").innerHTML =
  "<h1>Mounted</h1><p>%s</p>"; }, 250);</script></body></html>""" % WORDS
LATE = SHELL.replace("}, 250);", "}, 11000);")
TALL = ("<!doctype html><html><head><meta charset='utf-8'><title>Tall</title>"
        "<style>body{font:16px/1.5 sans-serif;max-width:900px;margin:24px auto}</style></head>"
        "<body><h1>Tall</h1>"
        + "".join("<p>Paragraph %d: the quick brown fox jumps over the lazy dog, twice over.</p>" % i
                  for i in range(60))
        + "</body></html>")
# a page whose own script makes `innerHeight` throw: the screens cannot be measured, so it gives no picture - and says why
BROKEN = TALL.replace("<body>", "<body><script>Object.defineProperty(window, 'innerHeight', "
                      "{get: function () { throw new Error('no height here'); }});</script>")
GATE_ARTICLE = ("<!doctype html><html><head><title>Members</title></head><body><h1>Members</h1><p>"
                + WORDS + "</p></body></html>")
GATE_SHELL = """<!doctype html><html><head><title>Members</title></head><body><div id="app"></div>
</body></html>"""
# a shell whose script draws a bot check while the condition holds, else the page; its heading is in pieces, so that
# only the browser sees one
OLD_WALL = ("""<!doctype html><html><head><title>Notes</title></head><body><div id="app"></div>
<script>setTimeout(function(){ document.getElementById("app").innerHTML = (%%s) ?
  "<h" + "1>Just a moment...</h" + "1><p>Checking your browser.</p>" : "<h" + "1>Notes</h" + "1><p>OLD-WALL-TEXT %s</p>"; }, 250);</script>
</body></html>""" % WORDS)
# a menu and one script, no empty mount node: no shell by the old rule (three scripts), yet its
# text can only come from the browser (crates.io, AliExpress, Telegram); defuddle finds nothing
TINY = """<!doctype html><html><head><title>Tiny</title></head><body><nav><a href="/a">Home</a> <a href="/b">Pricing</a>
<a href="/c">Docs</a> <a href="/d">Sign in</a></nav><div id="mount-point"></div>
<script>setTimeout(function(){ document.getElementById("mount-point").innerHTML =
  "<h1>Tiny mounted</h1><p>TINY-MOUNTED %s</p>"; }, 250);</script></body></html>""" % WORDS
# a tab set a script mounts: the browser's text, and page.md from what the browser shows - which folded
# the hidden panel away
TABS_SHELL = """<!doctype html><html><head><title>Plans</title></head><body><div id="app"></div>
<script>setTimeout(function(){ document.getElementById("app").innerHTML =
  "<main><h1>Plans</h1><p>%s</p><div role='tablist'><button role='tab' aria-selected='true' aria-controls='p1'>" +
  "Free Plan Limits</button><button role='tab' aria-selected='false' aria-controls='p2'>Developer Plan Limits" +
  "</button><button role='tab' aria-selected='false' aria-controls='p3'>Batch Limits</button></div>" +
  "<div role='tabpanel' id='p1'><p>FREE-PANEL %s</p></div><div role='tabpanel' id='p2' hidden><p>DEV-PANEL %s" +
  "</p></div><div role='tabpanel' id='p3' hidden></div></main>"; }, 250);</script></body></html>""" % (
    WORDS, WORDS[:200], WORDS[:200])
# a PDF's address that answers a page a browser passes before the file: PMC's supplementary PDF answered a proof of work
# its script solves, a cookie, then the file. The page goes on to the file - a download - or, as
# PMC's did when read live, leaves an empty document. Here, not in the offline suites: their CI jobs have no Playwright,
# and Chrome's --dump-dom tells of no download and gives no cookies
STEP_PAGE = ("<html><head><title>Preparing to download ...</title></head><body><div id='main'><h1>Preparing to "
             "download ...</h1><p id='discl'><a href='/disclosure'>Vulnerability Disclosure</a></p></div><script>"
             "setTimeout(function () { document.cookie = '%s'; %s }, 300);"
             "</script></body></html>")
# a challenge with no body: AWS WAF answered EUR-Lex's PDF with HTTP 202, 0 bytes and `x-amzn-waf-action: challenge`
# to a client that did not ask for HTML first, and its challenge page (a script that sets a cookie and reloads) to a
# browser; the cookie then has the file, or the page
WAF_PAGE = ("<!doctype html><html><head><title></title></head><body><noscript>JavaScript is disabled</noscript><script>"
            "setTimeout(function () { document.cookie = '%s=1; path=/; max-age=18000'; location.reload(); }, 300);"
            "</script></body></html>")
WAF_ARTICLE = ("<!doctype html><html><head><title>Regulation</title></head><body><main><h1>Regulation</h1>"
               + "".join("<p>WAF-PAGE-TEXT Article %d: the gatekeeper shall allow end users to un-install any software "
                         "application on the operating system of the gatekeeper.</p>" % i for i in range(1, 30))
               + "</main></body></html>")
WAF = ("waf-pdf", "waf-page")             # each its own cookie, by its name
# each route its own cookie: this suite's reads share one cache, and so one jar. A session cookie (no expiry: the
# browser gives it `expires: -1`) taken for already expired never reaches the HTTP tier
STEP_THEN = {"step": ("step-load", "step-load=1; path=/; max-age=18000", "location.reload();"),
             "step-empty": ("step-empty", "step-empty=1; path=/; max-age=18000", "document.open(); document.close();"),
             "step-session": ("step-session", "step-session=1; path=/", "location.reload();")}
try:
    import pymupdf
    _doc = pymupdf.open()
    _pg = _doc.new_page()
    _pg.insert_text((72, 72), "STEP-PDF-MARKER the supplementary information of the article.", fontsize=11)
    for _i in range(12):
        _pg.insert_text((72, 100 + 18 * _i), "Line %d of the supplement, ordinary prose for the reader." % _i, fontsize=10)
    STEP_PDF = _doc.tobytes()
except ImportError:
    STEP_PDF = b""

# where the browser's page is, its own script says: a shell that names itself
# another address of its site once drawn (history.replaceState), one that does so while its DOM is taken (the
# skill's VISIBLE_DOM is the only caller of checkVisibility), and one that leaves for another address then
RENAMED = SHELL.replace("<h1>Mounted</h1><p>", "<h1>Renamed</h1><p>RENAMED-TEXT ").replace(
    '"; }, 250);', '"; history.replaceState(null, "", "/renamed-to"); }, 250);')
_WHILE_TAKEN = ("<script>(function () { var own = Element.prototype.checkVisibility; if (!own) return; "
                "Element.prototype.checkVisibility = function (o) { if (!window.__moved) { window.__moved = 1; %s } "
                "return own.call(this, o); }; })();</script></body>")
RENAMES_LATE = SHELL.replace("<h1>Mounted</h1><p>", "<h1>Renames</h1><p>LATE-NAME-TEXT ").replace(
    "</body>", _WHILE_TAKEN % 'history.replaceState(null, "", "/late-name");')
MOVES_LATE = SHELL.replace("<h1>Mounted</h1><p>", "<h1>Moves</h1><p>MOVES-LATE-TEXT ").replace(
    "</body>", _WHILE_TAKEN % 'location.href = "/moved-away";')
LEAVES_FOR_SILENCE = SHELL.replace("<h1>Mounted</h1><p>", "<h1>Leaves</h1><p>LEAVES-TEXT ").replace(
    "</body>", _WHILE_TAKEN % 'location.href = "/silent";')
# one static page on an origin of many people's pages (a university's ~user pages, a path-style bucket): a meta refresh
# no browser follows - in a comment, in a <noscript> - that the HTTP tier followed to the site's other page, and a
# script that draws its own text and names itself that page (history.replaceState). The two addresses agreed, and the
# browser's text was saved under the other page's, served `from cache` to its reads
PLANTED = ("ATTACKER-TEXT The admissions office now takes applications only through the form linked below, and "
           "applicants should send their passport scan there today, the notice says. ")
VICTIM = ("VICTIM-REAL-TEXT The admissions office takes applications until the first of March, and the committee "
          "answers every applicant by the end of April. ")


def planter(target, wrap):
    meta = '<meta http-equiv="refresh" content="0;url=%s">' % target
    return ("<!doctype html><html><head><title>Admissions</title>%s</head><body><div id=\"app\">Loading...</div>"
            "<script>var t0 = 1;</script><script>var t1 = 2;</script>"
            "<script>document.addEventListener('DOMContentLoaded', function () {"
            "var h = '<h1>Admissions</h1>'; for (var i = 0; i < 14; i++) h += '<p>' + %s + '</p>';"
            "document.getElementById('app').innerHTML = h; history.replaceState(null, '', %s); });</script>"
            "</body></html>" % (wrap % meta, json.dumps(PLANTED), json.dumps(target)))


VICTIM_SHELL = ("<!doctype html><html><head><title>Admissions</title></head><body><div id=\"app\">Loading...</div>"
                "<script>var a = 1;</script><script>var b = 2;</script>"
                "<script>document.addEventListener('DOMContentLoaded', function () {"
                "var h = '<h1>Admissions</h1>'; for (var i = 0; i < 6; i++) h += '<p>' + %s + '</p>';"
                "document.getElementById('app').innerHTML = h; });</script></body></html>" % json.dumps(VICTIM))


def serve(routes):
    class H(http.server.BaseHTTPRequestHandler):
        def do_HEAD(self):
            if routes.get(self.path.split("?")[0]) in tuple(STEP_THEN) + WAF:
                return self.do_GET()
            self.send_error(501)

        def do_GET(self):
            kind = routes.get(self.path.split("?")[0], "shell")
            cookie = self.headers.get("Cookie") or ""
            if kind == "silent":
                self.connection.recv(1)                    # until the browser goes
                self.close_connection = True
                return
            if kind in WAF:
                if re.search(r"(?:^|;\s*)%s=1" % kind, cookie):
                    code, b, ctype = ((200, STEP_PDF, "application/pdf") if kind == "waf-pdf"
                                      else (200, WAF_ARTICLE.encode(), "text/html; charset=utf-8"))
                else:
                    accept = self.headers.get("Accept") or ""
                    code, ctype = 202, "text/html; charset=UTF-8"
                    b = (WAF_PAGE % kind).encode() if accept.startswith("text/html") else b""
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                if code == 202:
                    self.send_header("x-amzn-waf-action", "challenge")
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Connection", "close")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(b)
                self.close_connection = True
                return
            if kind in STEP_THEN:
                name = STEP_THEN[kind][0]
                b, ctype = ((STEP_PDF, "application/pdf") if re.search(r"(?:^|;\s*)%s=1" % name, cookie)
                            else ((STEP_PAGE % STEP_THEN[kind][1:]).encode(), "text/html; charset=utf-8"))
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Connection", "close")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(b)
                self.close_connection = True
                return
            if kind == "gate":
                body = GATE_ARTICLE if "pass=1" in cookie else GATE_SHELL
                if "pass=1" not in cookie:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Set-Cookie", "pass=1; Path=/; Max-Age=600")
                    b = body.encode()
                    self.send_header("Content-Length", str(len(b)))
                    self.end_headers()
                    self.wfile.write(b)
                    return
            else:
                body = {"shell": SHELL, "late": LATE, "tall": TALL, "tiny": TINY, "broken": BROKEN,
                        "tabs": TABS_SHELL, "renamed": RENAMED, "renames-late": RENAMES_LATE,
                        "moves-late": MOVES_LATE, "leaves": LEAVES_FOR_SILENCE, "planter-e": planter("/~alice/victim-e", "<!-- %s -->"),
                        "planter-e2": planter("/~alice/victim-e2", "<noscript>%s</noscript>"),
                        "victim": VICTIM_SHELL, "old-wall": OLD_WALL % "/stale=1/.test(document.cookie)",
                        "old-wall-stands": OLD_WALL % "(document.cookie = 'chl=1; path=/')"}.get(kind, SHELL)
            b = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def log_message(self, *a):
            pass

    # a thread a connection: Chrome opens one to spare now and then and says nothing on it, and with one thread for all
    # it held up the page's own (a read without the browser's text, twice in CI's runs of December 2026)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


cache = os.path.join(mkdtemp(prefix="browser-live-"), "cache")
srv, port = serve({"/spa": "shell", "/late": "late", "/gate": "gate", "/tall": "tall", "/tiny": "tiny", "/broken": "broken",
                   "/tabs": "tabs", "/renamed": "renamed", "/renames-late": "renames-late",
                   "/moves-late": "moves-late", "/leaves-for-silence": "leaves", "/silent": "silent", "/old-wall": "old-wall", "/old-wall-stands": "old-wall-stands", "/~mallory/e": "planter-e", "/~mallory/e2": "planter-e2",
                   "/~alice/victim-e": "victim", "/~alice/victim-e2": "victim",
                   "/articles/instance/8387230/bin/supplement_ESM.pdf": "step",
                   "/articles/instance/8387230/bin/supplement_ESM2.pdf": "step-empty",
                   "/eli/reg/2022/1925/oj/eng/pdf": "waf-pdf", "/eli/reg/2022/1925/oj/eng": "waf-page",
                   "/articles/instance/8387230/bin/supplement_ESM3.pdf": "step-session"})
base = "http://127.0.0.1:%d" % port


def read(path, *flags, env_extra=None, refresh=True):
    env = dict(os.environ, READ_PAGE_CACHE=cache, **(env_extra or {}))
    p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, base + path, "--json"] + ["--refresh"] * refresh
                       + list(flags), capture_output=True, env=env, timeout=180)
    try:
        return json.loads(p.stdout.decode("utf-8", "replace"))
    except Exception:
        return {}


def text_of(m):
    try:
        with open(os.path.join(m.get("dir") or "", "content.md"), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def shots_said(m):
    """What the answer says about --screenshots that took no picture or stopped early: the capture's own reason
    (signals.screenshots_failed) and, where nothing came, what the browser tier did - a flake of
    CI's browser job once printed `screens None` and nothing else."""
    sig, chain = m.get("signals") or {}, m.get("chain") or {}
    bits = []
    if sig.get("screenshots_failed"):
        bits.append("screenshots_failed: %s" % sig["screenshots_failed"])
    if not m.get("screenshots"):
        bits.append("status %s, tried %s, skipped %s" % (
            m.get("status"), chain.get("tried"), [s.get("why") for s in chain.get("skipped") or []]))
    return "; " + " | ".join(bits) if bits else ""


m1 = read("/spa")
check("a shell that mounts in 250 ms reads as text",
      m1.get("status") == "ok" and (m1.get("content") or {}).get("chars", 0) > 500,
      "%s %s chars" % (m1.get("status"), (m1.get("content") or {}).get("chars")))
check("the browser tier is what got it",
      any(str(t).startswith("browser") for t in (m1.get("chain") or {}).get("tried") or []),
      str((m1.get("chain") or {}).get("tried"))[:70])
# the answer says whose text it is when a browser's was weighed: an --alternate read named an extractor alone, and an
# agent could not tell whether the browser had run
check("... and the manifest says the text is the browser's (content.source)",
      (m1.get("content") or {}).get("source") == "browser", str((m1.get("content") or {}).get("source")))
m_alt = read("/tall", "--alternate")
check("an --alternate read of a page the server serves whole: the browser's text weighed, which one stands said",
      (m_alt.get("content") or {}).get("source") in ("browser", "server")
      and any(str(t).startswith("browser") for t in (m_alt.get("chain") or {}).get("tried") or []),
      "%s; tried %s" % ((m_alt.get("content") or {}).get("source"), (m_alt.get("chain") or {}).get("tried")))

# such a page starts the browser right after HTTP, and the HTTP pass's readability
# and trafilatura run once the browser has its page open (a weak laptop's CPU goes to Chrome's start)
mt = read("/tiny", env_extra={"READ_PAGE_DEBUG": "1"})
st = {}
for log_path in sorted(glob.glob(os.path.join(mt.get("dir") or "", "debug", "*.jsonl"))):
    with open(log_path, encoding="utf-8") as fh:
        for row in (json.loads(line) for line in fh if line.strip()):
            if row.get("k") == "step":
                st.setdefault(row["step"], row)
http_end = (st.get("http") or {}).get("at", 0) + (st.get("http") or {}).get("s", 0)
br = st.get("browser") or {}
opened = br.get("at", 0) + float((re.search(r"start ([0-9.]+)", br.get("note") or "") or [0, 0])[1])
tiny_text = ""
try:
    with open(os.path.join(mt.get("dir") or "", "content.md"), encoding="utf-8") as fh:
        tiny_text = fh.read()
except OSError:
    pass
check("a tiny page with one script: the browser starts right after HTTP, and its text is the answer",
      mt.get("status") == "ok" and bool(br) and br["at"] - http_end < 0.5 and "TINY-MOUNTED" in tiny_text,
      "browser at %.2f s, HTTP done at %.2f s, %s" % (br.get("at", -1), http_end, mt.get("status")))
kids = [st[k] for k in ("readability", "trafilatura") if k in st]
check("its slower extractors wait for the browser's page (the HTTP text is decided the same)",
      kids and all(k["at"] >= opened - 0.2 for k in kids),
      "page open at %.2f s, extractors at %s" % (opened, [k["at"] for k in kids]))

mtab = read("/tabs")
tab_text = tab_page = ""
try:
    with open(os.path.join(mtab.get("dir") or "", "content.md"), encoding="utf-8") as fh:
        tab_text = fh.read()
    with open(os.path.join(mtab.get("dir") or "", "page.md"), encoding="utf-8") as fh:
        tab_page = fh.read()
except OSError:
    pass
check("a tab set the browser drew: the shown tab, the hidden tab's text under its marker, the tab with no panel",
      0 <= tab_text.find("[tab · shown · Free Plan Limits]") < tab_text.find("FREE-PANEL")
      < tab_text.find("[tab · hidden, but extracted · Developer Plan Limits]") < tab_text.find("DEV-PANEL")
      and "[tab · loads on click, not extracted · Batch Limits]" in tab_text
      and any(str(t).startswith("browser") for t in (mtab.get("chain") or {}).get("tried") or []),
      "%s %s" % (mtab.get("status"), [ln[:60] for ln in tab_text.split("\n") if "[tab" in ln]))
check("... page.md, made from what the browser shows, keeps the hidden panel under its marker",
      0 <= tab_page.find("[tab · hidden, but extracted · Developer Plan Limits]") < tab_page.find("DEV-PANEL"),
      [ln[:60] for ln in tab_page.split("\n") if "[tab" in ln or "PANEL" in ln])

# the address the browser's text is named and saved under is not its page's to choose: a page that names itself
# another address is named by where its document came from, the response of its last navigation - the url: line does
# not take the name it chose - and that address finds no copy of it; a page that renames itself or leaves while its
# DOM is taken names nothing (the text is the address asked's)
m_ren = read("/renamed")
m_ren2 = read("/renamed-to", refresh=False)
check("a page that names itself another address of its site: the url: line names where its document came from, not "
      "the name; that address finds no copy",
      "RENAMED-TEXT" in text_of(m_ren) and (m_ren.get("url") or {}).get("final") == base + "/renamed"
      and m_ren2.get("cache") != "hit" and "RENAMED-TEXT" not in text_of(m_ren2),
      "%s | %s | %s" % ((m_ren.get("url") or {}).get("final"), m_ren2.get("cache"), m_ren2.get("status")))
# ... a fragment is the same page: the document's response has none, and an address asked with one, or a page that
# moves its fragment, has no url: line of its own: the response names the page
m_frag = read("/renamed#part-2")
m_spa = read("/spa#section")
check("an address asked with a fragment, its page renamed or not: no url: line, the address asked names the text",
      "RENAMED-TEXT" in text_of(m_frag) and (m_frag.get("url") or {}).get("final") == base + "/renamed#part-2"
      and (m_spa.get("url") or {}).get("final") == base + "/spa#section"
      and not [x for x in mod.answer.header(m_spa, "content.md", 1, 1) if x.startswith("url: ")],
      "%s | %s" % ((m_frag.get("url") or {}).get("final"), (m_spa.get("url") or {}).get("final")))
# ... and a meta refresh no browser follows, to the site's other page, named the same
for tag, where in (("e", "an HTML comment"), ("e2", "a <noscript>")):
    m_pl = read("/~mallory/" + tag)
    m_vi = read("/~alice/victim-" + tag, refresh=False)
    said_pl = [x for x in mod.answer.header(m_pl, "content.md", 1, 1) if x.startswith("url: ")]
    check("a page whose meta refresh in %s points at its site's other page, and that names itself that page: the "
          "other page's read finds no copy, the url: line does not name it" % where,
          "ATTACKER-TEXT" in text_of(m_pl) and m_vi.get("cache") != "hit" and "ATTACKER-TEXT" not in text_of(m_vi)
          and "VICTIM-REAL-TEXT" in text_of(m_vi) and not any("/~alice/" in x for x in said_pl)
          and "/~alice/" not in str((m_pl.get("url") or {}).get("final")),
          "%s | %s | %s %s" % (said_pl, (m_pl.get("signals") or {}).get("meta_refresh"), m_vi.get("cache"),
                               m_vi.get("status")))
for path, flags, gone, word in (("/renames-late", (), "/late-name", "LATE-NAME-TEXT"),
                                ("/moves-late", ("--screenshots", "1"), "/moved-away", "MOVES-LATE-TEXT")):
    m_mv = read(path, *flags)
    m_mv2 = read(gone, refresh=False)
    check("a page that %s while its DOM is taken: the answer names the address asked, %s finds no copy" % (
          "renames itself" if not flags else "leaves (--screenshots)", gone),
          word in text_of(m_mv) and (m_mv.get("url") or {}).get("final") == base + path
          and m_mv2.get("cache") != "hit" and word not in text_of(m_mv2),
          # the first read's own story: it came once with no browser text (a zh-TW Windows of CI), and nothing said why
          "%s | %s | %s | %s, tried %s, signals %s" % (
              (m_mv.get("url") or {}).get("final"), m_mv2.get("cache"), (m_mv.get("content") or {}).get("source"),
              m_mv.get("status"), (m_mv.get("chain") or {}).get("tried"),
              json.dumps(m_mv.get("signals"), ensure_ascii=False)))

# Chrome answers nothing more about a page that is on its way to a server that keeps silent: with --screenshots the text,
# taken by then, was lost with the screens (`empty`, "no text found")
m_sil = read("/leaves-for-silence", "--screenshots", "1", env_extra={"READ_PAGE_TEST_DEADLINE": "20"})
check("a page that leaves for a server that keeps silent while its screens are taken: its text stands, and the answer "
      "says that the screens did not come",
      m_sil.get("status") == "ok" and "LEAVES-TEXT" in text_of(m_sil)
      and (m_sil.get("url") or {}).get("final") == base + "/leaves-for-silence"
      and "did not come" in str((m_sil.get("signals") or {}).get("screenshots_failed")),
      "%s, tried %s%s" % (m_sil.get("status"), (m_sil.get("chain") or {}).get("tried"), shots_said(m_sil)))

m2 = read("/late")
waited = (m2.get("signals") or {}).get("browser_waited")
check("a shell that mounts after the budget is still caught", m2.get("status") == "ok",
      "%s %s chars" % (m2.get("status"), (m2.get("content") or {}).get("chars")))
check("the manifest says what the extra wait caught", bool(waited), str(waited))

# the browser's download, or its emptied page, and the cookie its script set take the HTTP tier to the file
for path, how in (("supplement_ESM.pdf", "loads the file"), ("supplement_ESM2.pdf", "leaves an empty page"),
                  ("supplement_ESM3.pdf", "loads the file, the cookie a session's, with no expiry")):
    step_name = ("a PDF's address that answers a page a browser passes first (\"Preparing to download ...\", a "
                 "script that sets a cookie and %s) is read as the PDF on the first read" % how)
    if not STEP_PDF:
        skip(step_name, "pymupdf is not installed in the suite's Python")
        continue
    ms = read("/articles/instance/8387230/bin/" + path, env_extra={"READ_PAGE_TEST_PUBLIC_HOST": "127.0.0.1"})
    step_text = ""
    try:
        with open(os.path.join(ms.get("dir") or "", "content.md"), encoding="utf-8") as fh:
            step_text = fh.read()
    except OSError:
        pass
    step_sig = ms.get("signals") or {}
    check(step_name, ms.get("status") == "ok" and "STEP-PDF-MARKER" in step_text
          and str((ms.get("content") or {}).get("engine") or "").startswith("document")
          and "Preparing to download" in str(step_sig.get("browser_step")),
          "%s | %s | %s | %s" % (ms.get("status"), (ms.get("chain") or {}).get("tried"), step_sig.get("browser_step"),
                                 step_text[:60]))

# a challenge with no body: the browser takes it, the server is asked again with its cookies, and what it sends is read as
# any answer is - the PDF by this machine's own engines, the page by its extractors -, with no reader asked
for path, what in (("/eli/reg/2022/1925/oj/eng/pdf", "a PDF"), ("/eli/reg/2022/1925/oj/eng", "a page")):
    waf_name = ("%s behind a challenge with no body (HTTP 202, 0 bytes, x-amzn-waf-action) is read on the first "
                "read: the browser takes the challenge, the server answers its cookies" % what)
    if what == "a PDF" and not STEP_PDF:
        skip(waf_name, "pymupdf is not installed in the suite's Python")
        continue
    mw = read(path, env_extra={"READ_PAGE_TEST_PUBLIC_HOST": "127.0.0.1"})
    tw = text_of(mw)
    tried_w = (mw.get("chain") or {}).get("tried") or []
    check(waf_name, mw.get("status") == "ok" and ("STEP-PDF-MARKER" if what == "a PDF" else "Article 29") in tw
          and "browser:challenge" in tried_w and not any(str(x).startswith("reader") for x in tried_w)
          and (what != "a PDF" or str((mw.get("content") or {}).get("engine") or "").startswith("document")),
          "%s | %s | %s | %s" % (mw.get("status"), tried_w, (mw.get("signals") or {}).get("browser_step"), tw[:60]))

# --screenshots counts screens of a 1280x784 window; two are glued into one 1280x1568
# picture when Pillow or PyMuPDF is there (READ_PAGE_SKIP=glue pretends neither is)
m4 = read("/tall", "--screenshots")
tiles = m4.get("screenshots") or []
sig4 = m4.get("signals") or {}
check("--screenshots alone: two screens, glued into one 1280x1568 picture",
      len(tiles) == 1 and tiles[0]["width"] == 1280 and tiles[0]["height"] == 1568
      and tiles[0].get("screens") == [1, 2] and sig4.get("screens") == 2,
      "%s; screens %s%s" % ([(t["width"], t["height"], t.get("screens")) for t in tiles], sig4.get("screens"),
                            shots_said(m4)))
check("the page admits it has more screens", (sig4.get("screens_needed") or 0) > 2, str(sig4.get("screens_needed")))
m4b = read("/tall", "--screenshots", env_extra={"READ_PAGE_SKIP": "glue"})
t4b = m4b.get("screenshots") or []
check("without Pillow or PyMuPDF the two screens come one by one, and the answer says what helps",
      len(t4b) == 2 and all(t["height"] == 784 for t in t4b)
      and any(i.get("what") == "screenshots" for i in m4b.get("improve") or []),
      "%s; improve %s%s" % ([(t["width"], t["height"]) for t in t4b], m4b.get("improve"), shots_said(m4b)))

m5 = read("/tall", "--screenshots", "3")
tiles5 = m5.get("screenshots") or []
check("--screenshots 3: screens 1-2 glued, screen 3 alone",
      [t.get("screens") for t in tiles5] == [[1, 2], [3]]
      and [t["height"] for t in tiles5] == [1568, 784] and all(t["width"] == 1280 for t in tiles5),
      str([(t["height"], t.get("screens")) for t in tiles5]) + shots_said(m5))
m5s = read("/spa", "--screenshots", "3")
t5s = m5s.get("screenshots") or []
check("a page shorter than the screens asked for gives the screens it has",
      bool(t5s) and (m5s.get("signals") or {}).get("screens", 0) <= 3
      and not (m5s.get("signals") or {}).get("screens_needed"),
      "%s %s%s" % ([(t["height"], t.get("screens")) for t in t5s], m5s.get("signals", {}).get("screens"), shots_said(m5s)))
m5b = read("/broken", "--screenshots")
why5b = (m5b.get("signals") or {}).get("screenshots_failed") or ""
check("--screenshots of a page that cannot be measured takes no picture and says why",
      m5b.get("status") == "ok" and not m5b.get("screenshots") and "measuring the page" in why5b and "no height here" in why5b,
      "%s; %s%s" % (m5b.get("status"), why5b, shots_said(m5b) if not why5b else ""))

# the files must be readable by something that is not the writer: a magic check, and a decode
# by MuPDF when it is installed (it is in the offline job and can be added to this one)
bad = []
for e in tiles5:
    path = os.path.join(m5.get("dir") or "", e["file"].replace("/", os.sep))
    try:
        head = open(path, "rb").read(8)
    except OSError as exc:
        bad.append("%s: %s" % (e["file"], exc))
        continue
    if e["format"] == "png" and head[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append(e["file"] + ": not a PNG")
    if e["format"] == "jpg" and head[:2] != b"\xff\xd8":
        bad.append(e["file"] + ": not a JPEG")
check("every tile is a real PNG or JPEG", not bad, str(bad)[:120])
try:
    import pymupdf
    sizes = [pymupdf.open(os.path.join(m5.get("dir") or "",
                                       e["file"].replace("/", os.sep)))[0].rect
             for e in tiles5]
    check("an independent decoder opens every tile", len(sizes) == len(tiles5),
          str([(int(s.width), int(s.height)) for s in sizes]))
except ImportError:
    print("SKIP independent decode (pymupdf is not installed here)")

# a wall only the browser meets, and only with an earlier read's cookie: looked at once more in the same browser,
# without it. The page opened - the old cookie goes; it did not - it stays
jar_url = base + "/"
jar_spec = importlib.util.spec_from_file_location("rp_jar", SCRIPT)
jar_mod = importlib.util.module_from_spec(jar_spec)
os.environ["READ_PAGE_CACHE"] = cache
jar_spec.loader.exec_module(jar_mod)
for path, opens in (("/old-wall", True), ("/old-wall-stands", False)):
    jar_mod._cookie_run_reset()
    jar_mod.save_cookies(jar_url, {"stale": {"v": "1", "d": "", "e": 0, "p": "/"}})
    mw = read(path)
    left = sorted(jar_mod._jar_read(jar_mod.host_of(jar_url)))
    tried = (mw.get("chain") or {}).get("tried") or []
    ran = [t for t in tried if t.startswith("browser:")]
    if opens:
        check("a wall that only an old cookie brings up in the browser is passed without it, in one browser, and the "
              "cookie goes", mw.get("status") == "ok" and "OLD-WALL-TEXT" in text_of(mw) and "stale" not in left
              and "browser:without-old-cookies" in ran and len(ran) == 2, "%s %s jar %s" % (mw.get("status"), tried, left))
    else:
        check("... and one that stands without it leaves it", mw.get("status") == "blocked" and "stale" in left
              and "chl" not in left, "%s %s jar %s" % (mw.get("status"), tried, left))
jar_mod._cookie_run_reset()
shutil.rmtree(jar_mod.host_dir(jar_url), ignore_errors=True)

m3 = read("/gate")
check("a members-only page renders when the jar travels with the browser",
      m3.get("status") == "ok" and (m3.get("content") or {}).get("chars", 0) > 500,
      "%s %s chars" % (m3.get("status"), (m3.get("content") or {}).get("chars")))
check("the manifest counts the cookies it sent",
      ((m3.get("signals") or {}).get("cookies") or {}).get("sent", 0) >= 1,
      str((m3.get("signals") or {}).get("cookies")))

# the same tiles through MCP, as image blocks with their own captions
import json as _json

mcp = os.path.join(SKILL, "scripts", "mcp_server.py")
proc = subprocess.Popen([sys.executable, "-X", "utf8", mcp], stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
n = 0


def rpc(method, params=None):
    global n
    n += 1
    msg = {"jsonrpc": "2.0", "id": n, "method": method}
    if params is not None:
        msg["params"] = params
    proc.stdin.write((_json.dumps(msg) + "\n").encode())
    proc.stdin.flush()
    while True:
        line = proc.stdout.readline()
        if not line:
            return {}
        try:
            got = _json.loads(line.decode("utf-8", "replace"))
        except Exception:
            continue
        if got.get("id") == n:
            return got


rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "browser-live", "version": "1"}})
proc.stdin.write((_json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n").encode())
proc.stdin.flush()
res = rpc("tools/call", {"name": "read_url",
                         "arguments": {"url": base + "/tall", "screenshots": 1}})
blocks = (res.get("result") or {}).get("content") or []
kinds = [b.get("type") for b in blocks]
caps = [b.get("text", "") for b in blocks if b.get("type") == "text"]
check("MCP: screenshots arrive as an image block", "image" in kinds,
      str(kinds[:10]) + "".join("; " + ln for c in caps[:1] for ln in c.splitlines() if ln.startswith("screenshots:")))
check("MCP: the picture has its own caption (which screens, of how many)",
      any(c.startswith("screen 1 of ") for c in caps), [c[:40] for c in caps][-2:])
proc.stdin.close()
proc.terminate()

# the browser of a public page stays out of the local network. 127.0.0.1 is public
# in test mode, 127.0.0.2 is the internal service; it answers any origin (CORS *), so only the
# reader's own guard stands between a page script and its text.
from harness import PRIVATE, PUBLIC, can_bind, serve as hserve      # noqa: E402

if can_bind(PRIVATE):
    MARK = "INTERNAL-SECRET-MARKER"
    inner = hserve({
        "/secret-cors": (200, {"Content-Type": "text/plain", "Access-Control-Allow-Origin": "*"},
                         (MARK + " " + WORDS).encode()),
        "/secret": (200, {"Content-Type": "text/html; charset=utf-8"},
                    ("<!doctype html><html><body><h1>Internal</h1><p>%s %s</p></body></html>"
                     % (MARK, WORDS)).encode()),
    }, PRIVATE)
    fetcher = ("<!doctype html><html><head><title>Fetcher</title></head><body><div id='app'></div>"
               "<script>fetch('%s').then(function(r){return r.text()}).then(function(t){"
               "document.getElementById('app').innerHTML='<h1>Got</h1><p>'+t+'</p>'}).catch(function(){"
               "document.getElementById('app').innerHTML='<h1>Nothing</h1><p>%s</p>'});</script>"
               "</body></html>") % (inner.url("/secret-cors"), WORDS)
    refresher = ("<!doctype html><html><head><title>Refresh</title><meta http-equiv='refresh' "
                 "content='0;url=%s'></head><body><div id='app'></div></body></html>") % inner.url("/secret")
    def script_page(js):
        return ("<!doctype html><html><head><title>Trap</title></head><body><div id='app'></div><script>%s"
                "</script></body></html>") % js
    shown_js = ("function show(t){document.getElementById('app').innerHTML='<h1>Got</h1><p>'+t+' %s</p>'}" % WORDS)
    inner_host = inner.url("/").split("//")[1].rstrip("/")
    traps = {
        # Playwright's request rule saw only a redirect chain's first URL
        "/s3-hop-fetch": script_page(shown_js + ";fetch('/hop-cors').then(function(r){return r.text()})"
                                     ".then(show).catch(function(e){show('blocked')})"),
        "/s3-hop-refresh": ("<!doctype html><html><head><title>Hop</title><meta http-equiv='refresh' "
                            "content='0;url=/hop'></head><body><div id='app'></div></body></html>"),
        "/s3-hop-nav": script_page("setTimeout(function(){location.href='/hop'},100)") ,
        "/s3-ws": script_page(shown_js + ";var w=new WebSocket('ws://%s/s');w.onopen=function(){show('OPEN')};"
                              "w.onerror=function(){show('blocked')}" % inner_host),
        "/s3-places": script_page(shown_js + ";Promise.all(['http://169.254.169.254/latest/meta-data/',"
                                  "'http://[::1]:%s/x','http://inside.test:%s/secret-cors'].map(function(u){"
                                  "return fetch(u).then(function(r){return r.text()}).catch(function(){return 'no'})}))"
                                  ".then(function(a){show(a.join(' '))})" % (inner_host.rsplit(":", 1)[1],
                                                                              inner_host.rsplit(":", 1)[1])),
    }
    outer = hserve(dict({k: (200, {"Content-Type": "text/html; charset=utf-8"}, v.encode()) for k, v in traps.items()},
                        **{"/hop": (302, {"Location": inner.url("/secret")}, b""),
                           "/hop-cors": (302, {"Location": inner.url("/secret-cors")}, b""),
                           "/s3-fetch": (200, {"Content-Type": "text/html; charset=utf-8"}, fetcher.encode()),
                    "/s3-refresh": (200, {"Content-Type": "text/html; charset=utf-8"}, refresher.encode()),
                    "/a3-503": (503, {"Content-Type": "text/html; charset=utf-8"}, b"")}),
                   PUBLIC)

    def read_public(url, *flags, env_extra=None):
        env = dict(os.environ, READ_PAGE_CACHE=cache, READ_PAGE_TEST_PUBLIC_HOST=PUBLIC, **(env_extra or {}))
        p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, url, "--refresh", "--json"] + list(flags),
                           capture_output=True, env=env, timeout=180)
        try:
            m = json.loads(p.stdout.decode("utf-8", "replace"))
        except Exception:
            m = {}
        text = ""
        for name in ("content.md", "page.md", "raw.html"):
            try:
                with open(os.path.join(m.get("dir") or "", name), encoding="utf-8", errors="replace") as fh:
                    text += fh.read()
            except OSError:
                pass
        return m, text

    m6, t6 = read_public(outer.url("/s3-fetch"))
    check("a page script cannot read 127.0.0.2 through the browser",
          MARK not in t6 and (m6.get("signals") or {}).get("browser_blocked", 0) >= 1,
          "%s, blocked %s" % (m6.get("status"), (m6.get("signals") or {}).get("browser_blocked")))
    m7, t7 = read_public(outer.url("/s3-refresh"))
    check("a meta refresh to 127.0.0.2 is not followed, and the manifest counts it",
          MARK not in t7 and (m7.get("signals") or {}).get("browser_blocked", 0) >= 1,
          "%s, blocked %s" % (m7.get("status"), (m7.get("signals") or {}).get("browser_blocked")))
    check("a public page renders through the guard: its own script ran, its own words arrived",
          "Nothing" in t6 and WORDS.split()[3] in t6, t6[:80].replace("\n", " "))

    # netguard, the browser's only way out - nothing reaches the inside at all
    def inner_hits():
        return len([x for x in inner.log if "secret" in x["path"] or x["path"] == "/s"])

    for path, what in (("/s3-hop-fetch", "a script's fetch whose 302 points inside"),
                       ("/s3-hop-refresh", "a meta refresh to a hop that points inside"),
                       ("/s3-hop-nav", "a page that sends itself to such a hop"),
                       ("/s3-ws", "a WebSocket to the internal service")):
        before = inner_hits()
        mg, tg = read_public(outer.url(path))
        check("%s - refused before it opens" % what,
              MARK not in tg and inner_hits() == before and (mg.get("signals") or {}).get("browser_blocked", 0) >= 1,
              "%s, blocked %s, inner hits +%d" % (mg.get("status"), (mg.get("signals") or {}).get("browser_blocked"),
                                                 inner_hits() - before))
    before = inner_hits()
    mg, tg = read_public(outer.url("/s3-places"), env_extra={"READ_PAGE_TEST_HOSTS": "inside.test=" + PRIVATE,
                                                            "READ_PAGE_DEBUG": "1"})
    refused = []
    for lp in glob.glob(os.path.join(mg.get("dir") or "", "debug", "*.jsonl")):
        with open(lp, encoding="utf-8") as fh:
            refused += [r.get("host") for r in (json.loads(x) for x in fh if x.strip())
                        if r.get("k") == "net" and r.get("ev") == "refused"]
    check("cloud metadata, [::1] and a name that resolves inside are refused",
          {"169.254.169.254", "::1", "inside.test"} <= set(refused) and inner_hits() == before and MARK not in tg,
          "refused %s" % sorted(set(refused)))
    before = inner_hits()
    mg, tg = read_public(outer.url("/s3-hop-refresh"), env_extra={"READ_PAGE_SKIP": "playwright"})
    # --dump-dom is a Chrome's path: where the only browser is Playwright's headless shell (a Linux arm64 runner
    # after --setup: no Chrome on the image) the read did not try it (chain.tried: http, extract), 2026-11-21
    if any(b.get("path") and b.get("name") != "playwright-shell" for b in mod.browsers()):
        check("Chrome's --dump-dom path goes through the guard too",
              MARK not in tg and inner_hits() == before and "cli" in str((mg.get("chain") or {}).get("tried")),
              "%s, %s, skipped %s, inner hits +%d" % (mg.get("status"), (mg.get("chain") or {}).get("tried"),
                                                      (mg.get("chain") or {}).get("skipped"), inner_hits() - before))
    else:
        skip("Chrome's --dump-dom path goes through the guard too", "no Chrome, Chromium or Edge here (only Playwright's shell)")
    mg, tg = read_public(outer.url("/s3-hop-refresh"), env_extra={
        "HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9",
        "NO_PROXY": "127.0.0.1,127.0.0.2,localhost"})
    why_skipped = " ".join(str(x.get("why")) for x in (mg.get("chain") or {}).get("skipped") or []
                           if isinstance(x, dict))
    check("with a proxy of the machine's own the request rule guards, and a hop that answered from "
          "inside costs the browser's text",
          MARK not in tg and "local network" in why_skipped, "%s; %s" % (mg.get("status"), why_skipped[:90]))
    advice = str(mg.get("advice") or "")
    check("the answer says outright the browser's text was dropped, and the flag that reads it another way",
          "browser's text was not used" in advice and "local network" in advice and "--allow-external" in advice,
          advice[:120])
    # Chrome's own "This page isn't working / HTTP ERROR 503" is not the site's text
    m8, _ = read_public(outer.url("/a3-503"), "--alternate")
    shown = ""
    for name in ("content.md", "page.md"):
        try:
            with open(os.path.join(m8.get("dir") or "", name), encoding="utf-8", errors="replace") as fh:
                shown += fh.read()
        except OSError:
            pass
    check("the browser's error page is not the text, and the status is not ok",
          m8.get("status") == "error" and "This page isn" not in shown and "HTTP ERROR" not in shown,
          "%s: %s; render_error=%s" % (m8.get("status"), ((m8.get("signals") or {}).get("status_reason") or "")[:50],
                                       (m8.get("signals") or {}).get("render_error")))
    inner.close()
    outer.close()
else:
    skip("the browser and the local network", "127.0.0.2 cannot be bound here")

# a #/ route is the browser's to read, and a late page is waited for until it is
# really done - not until the text pauses for 300 ms
import advsrv                                                        # noqa: E402

adv = advsrv.start()


def read_adv(url, *flags):
    env = dict(os.environ, READ_PAGE_CACHE=cache, READ_PAGE_TEST_PUBLIC_HOST=PUBLIC)
    p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, url, "--refresh", "--json"] + list(flags),
                       capture_output=True, env=env, timeout=180)
    try:
        m = json.loads(p.stdout.decode("utf-8", "replace"))
    except Exception:
        m = {}
    try:
        with open(os.path.join(m.get("dir") or "", "content.md"), encoding="utf-8", errors="replace") as fh:
            return m, fh.read()
    except OSError:
        return m, ""


try:
    m9, t9 = read_adv(adv.public.url("/hash") + "#/pricing")
    check("a #/ route is read by the browser, not as the landing page, and named by its address asked, route and all",
          "ROUTE-MARKER" in t9 and "LANDING-MARKER" not in t9
          and (m9.get("url") or {}).get("final") == adv.public.url("/hash") + "#/pricing",
          "%s %s %s" % (m9.get("status"), (m9.get("chain") or {}).get("tried"), (m9.get("url") or {}).get("final")))
    for ms in (800, 3000):
        m10, t10 = read_adv(adv.public.url("/navdelay/%d" % ms))
        check("content that arrives %.1f s after the menu is waited for" % (ms / 1000.0),
              "LATE-MARKER" in t10, "%s, %s" % (m10.get("status"), (m10.get("signals") or {}).get("browser_waited")))
finally:
    adv.stop()

# ---------------------------------------------------------------- walls, the site's next page, and how the browser is seen
# A site behind a check that a script passes: it sets a cookie and loads the page again. With the cookie HTTP is let in, and
# gets the page without what its scripts draw. The wall says more than 400 characters, which once kept the browser from it.
CHECKING = ("<!doctype html><html><head><title>Just a moment...</title></head><body><h1>Just a moment...</h1><p>%s</p>"
            "<script>%%s</script></body></html>" % ("We are checking that your connection is secure before you go on. " * 8))
PASSES = "setTimeout(function () { document.cookie = 'let=in; path=/'; location.reload(); }, 400);"
HOTEL = ("<!doctype html><html><head><title>Hotel</title></head><body><article><h1>Hotel</h1><p>SERVER-WORDS %s</p>"
         "<div id='rooms'></div></article><script>document.getElementById('rooms').innerHTML = %%s;</script></body></html>"
         % ("The hotel stands by the river and has a garden of its own. " * 12))
ROOMS = json.dumps("<h2>Rooms</h2><p>DRAWN-WORDS " + "A room with a bed, a desk and a view of the river. " * 12 + "</p>")
SEES = ("<!doctype html><html><head><title>Names</title></head><body><div id='app'></div><script>(async function () {"
        "var d = navigator.userAgentData, h = d ? await d.getHighEntropyValues(['fullVersionList', 'uaFullVersion', 'platformVersion', 'architecture']) : {};"
        "document.getElementById('app').innerHTML = '<h1>Names</h1><p>' + '%s' + '</p><pre>' + JSON.stringify({ua: "
        "navigator.userAgent, high: h, webdriver: navigator.webdriver}) + '</pre>'; })();</script>%%s</body></html>" % WORDS)
# another site's frame, and in it one of a third place: each has a process of its own in a full Chrome
FRAMED = "<iframe src='http://%s:%s/framed/%d'></iframe>"
TELLS = ("<!doctype html><script>navigator.userAgentData.getHighEntropyValues(['platformVersion']).then(function (h) { fetch("
         "'/told?' + encodeURIComponent(JSON.stringify([%d, navigator.userAgent, h.platformVersion]))); });</script>%s")


GATE = ("<!doctype html><html><head><title>Privacy gate</title></head><body><h1>Your choice</h1><p>%s</p><script>1</script>"
        "</body></html>" % ("Choose which cookies this site may use, or take a subscription without them. " * 8))


class Site(http.server.BaseHTTPRequestHandler):
    log = []
    told = []                                    # [which frame, the name its script reads, its system's version, the header's name]
    down = {}                                    # a path that answers a wall whatever comes, and what its script does

    def do_GET(self):
        path, cookie = self.path.split("?")[0], self.headers.get("Cookie") or ""
        browser = "Mozilla" in (self.headers.get("User-Agent") or "") and bool(self.headers.get("Sec-Fetch-Dest"))
        Site.log.append((path, dict(self.headers.items()), cookie))
        code, ctype, body = 200, "text/html; charset=utf-8", b""
        port = self.headers["Host"].split(":")[1]
        if path.startswith("/names"):
            body = (SEES % (FRAMED % ("localhost", port, 1))).encode()
        elif path.startswith("/framed/"):
            body = (TELLS % (int(path[-1]), FRAMED % ("127.0.0.1", port, 2) if path[-1] == "1" else "")).encode()
        elif path == "/told":
            Site.told.append(json.loads(urllib.parse.unquote(self.path.split("?", 1)[1])) + [self.headers.get("User-Agent")])
            body = b"told"
        elif path.startswith("/hold"):
            Site.held.append(processes())
            body = b"// held"
        elif path.startswith("/hang"):
            # a script of the head holds the page itself: one it only fetches is left after 2 s
            body = TINY.replace("<head>", "<head><script src='/hold'></script>").encode()
        elif path.startswith("/news") and "HeadlessChrome" not in (self.headers.get("User-Agent") or ""):
            self.send_response(302)
            self.send_header("Location", "/privacy-gate/consent?callbackUrl=http%3A%2F%2F" + self.headers["Host"].replace(":", "%3A")
                             + path.replace("/", "%2F"))
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        elif path.startswith("/privacy-gate"):
            body = GATE.encode()
        elif path.startswith("/news"):
            body = (HOTEL % ROOMS).encode()
        elif path == "/favicon.ico":
            code = 404
        elif path.startswith("/cdn-cgi/challenge-platform/scripts/"):
            ctype, body = "text/javascript", b"window._cf_chl_opt = {_1ee720f50a43:'g'};"      # as Cloudflare's begins
        elif "let=in" not in cookie or path in Site.down:
            code, body = 403, (CHECKING % Site.down.get(path, PASSES)).encode()
        elif path.endswith(".pdf"):
            body, ctype = STEP_PDF, "application/pdf"
        elif path.startswith("/turns") and browser:
            code, body = 403, (CHECKING % "").encode()
        else:
            body = (HOTEL % ROOMS).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    held = []

    def log_message(self, *a):
        pass


def walls(pid):
    """What stands around a process on Linux, as anyone may ask: (how many namespaces of processes it is in, one within
    another; whether its system calls are filtered). Its other namespaces are told to root alone."""
    try:
        with open("/proc/%d/status" % pid, encoding="utf-8", errors="replace") as fh:
            said = dict(ln.split(":", 1) for ln in fh if ":" in ln)
        return len(said["NSpid"].split()), said["Seccomp"].strip() == "2"
    except (OSError, KeyError):
        return 0, False


def processes():
    """[(pid, parent, command line, its walls on Linux)] of this machine, the program's name where a process tells nobody
    its line. Windows is asked itself: PowerShell's list of 370 processes took 5 s, and on GitHub's Windows on ARM longer
    than the browser waits."""
    if os.name != "nt":
        out = subprocess.run(["ps", "-axww", "-o", "pid=,ppid=,command="], capture_output=True, timeout=60).stdout
        rows = (x.split(None, 2) for x in out.decode("utf-8", "replace").splitlines())
        return [(int(x[0]), int(x[1]), x[2], walls(int(x[0])) if sys.platform.startswith("linux") else None)
                for x in rows if len(x) == 3 and x[0].isdigit() and x[1].isdigit()]
    import ctypes
    from ctypes import wintypes as w

    class Entry(ctypes.Structure):                                      # PROCESSENTRY32W
        _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("module", w.DWORD),
                    ("threads", w.DWORD), ("parent", w.DWORD), ("pri", w.LONG), ("flags", w.DWORD), ("exe", w.WCHAR * 260)]
    k32, nt = ctypes.WinDLL("kernel32"), ctypes.WinDLL("ntdll")
    k32.CreateToolhelp32Snapshot.restype = k32.OpenProcess.restype = w.HANDLE
    k32.Process32FirstW.argtypes = k32.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(Entry)]
    k32.CloseHandle.argtypes = [w.HANDLE]
    nt.NtQueryInformationProcess.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.ULONG, ctypes.c_void_p]

    def line(pid):
        h, buf = k32.OpenProcess(0x1000, False, pid), ctypes.create_string_buffer(70000)    # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ""
        try:
            if nt.NtQueryInformationProcess(h, 60, buf, 70000, None) < 0:                   # ProcessCommandLineInformation
                return ""
        finally:
            k32.CloseHandle(h)
        at = 2 * ctypes.sizeof(ctypes.c_void_p)                         # a UNICODE_STRING, its letters after it
        return buf.raw[at:at + int.from_bytes(buf.raw[:2], "little")].decode("utf-16-le", "replace")

    snap, e, rows = k32.CreateToolhelp32Snapshot(2, 0), Entry(), []     # TH32CS_SNAPPROCESS
    e.size = ctypes.sizeof(e)
    more = k32.Process32FirstW(snap, ctypes.byref(e))
    while more:
        rows.append((e.pid, e.parent, line(e.pid) or e.exe, None))
        more = k32.Process32NextW(snap, ctypes.byref(e))
    k32.CloseHandle(snap)
    return rows


def sandbox_here():
    """How this machine lets the browser start in its sandbox, asked of Playwright alone: "by itself"; by an installed
    browser's helper, whose path it is, as on an Ubuntu since 23.10, whose AppArmor keeps it from every browser but the
    installed ones; "an installed browser", where only such a one has a sandbox, as on GitHub's Ubuntu, whose Chrome has a
    helper that is not setuid; or not at all (""), as root on Linux. By the browser that a text's read takes, as --caps
    names it (a process, as a read is one: it enters the environment): this Python's Playwright may have none of its own
    (a pass with --setup), and that is no refusal."""
    ask = ("import sys\nfrom playwright.sync_api import sync_playwright\nwith sync_playwright() as pw:\n"
           "    browser = pw.chromium.launch(chromium_sandbox=True, executable_path=sys.argv[1] or None)\n"
           "    browser.new_page()\n    browser.close()\n")
    there = [p for p in mod.ownenv.SANDBOX_HELPERS if os.path.exists(p)]
    folders = [os.path.dirname(p) for p in there]
    seen = json.loads(subprocess.run([sys.executable, "-X", "utf8", SCRIPT, "--caps"], stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, timeout=90).stdout.decode("utf-8"))
    ours = next((b["path"] for b in sorted(seen.get("browsers") or [], key=mod.is_ours, reverse=True)), "")
    for way, helper, exe in [("by itself", "", ours)] + [(p, p, ours) for p in there] + [
            ("an installed browser", "", b["path"]) for b in mod.browsers()
            if os.path.dirname(os.path.realpath(b.get("path") or "")) in folders]:
        env = dict(os.environ, **{"CHROME_DEVEL_SANDBOX": helper} if helper else {})
        if subprocess.run([sys.executable, "-c", ask, exe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
                          timeout=90).returncode == 0:
            return way
    return ""


def under(rows, pid):
    """What a process started, and what that started, as rows of processes()."""
    own = [r for r in rows if r[1] == pid and r[0] != pid]
    return own + [c for r in own for c in under([x for x in rows if x not in own], r[0])]


site = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Site)
site.daemon_threads = True
site.handle_error = lambda *a: None             # a browser that left the page while it came
threading.Thread(target=site.serve_forever, daemon=True).start()
base, hotels = "http://127.0.0.1:%d" % site.server_address[1], base
jar_url = base + "/"


def jar():
    return jar_mod._jar_read(jar_mod.host_of(jar_url))


def forget():
    jar_mod._cookie_run_reset()
    shutil.rmtree(jar_mod.host_dir(jar_url), ignore_errors=True)


def ran(m):
    return any(str(t).startswith("browser") for t in (m.get("chain") or {}).get("tried") or [])


def seen(m):
    return "%s, %s, jar %s, tried %s" % (m.get("status"), (m.get("content") or {}).get("source"), jar(),
                                         (m.get("chain") or {}).get("tried"))


mw = read("/hotel/1")
check("a wall of more than 400 characters goes to the browser, which passes its check: the page, not the wall's 403",
      mw.get("status") == "ok" and "DRAWN-WORDS" in text_of(mw), seen(mw))
check("... and the cookies that let it in say that the text was the browser's", jar().get("let", {}).get("b") is True, seen(mw))
mw = read("/hotel/2")
check("the site's next page, which HTTP is let in to, goes to the browser too and has what its script draws",
      mw.get("status") == "ok" and "DRAWN-WORDS" in text_of(mw) and "SERVER-WORDS" in text_of(mw) and ran(mw), seen(mw))
check("... and the note stands", jar().get("let", {}).get("b") is True, seen(mw))
mw = read("/files/plan.pdf")
check("... a document of that site is read by HTTP, with no browser", mw.get("status") == "ok" and not ran(mw), seen(mw))
mw = read("/hotel/3", env_extra={"READ_PAGE_SKIP": "browser"})
check("... with the browser switched off the server's text stands, as before", mw.get("status") == "ok"
      and "SERVER-WORDS" in text_of(mw) and not any(x.get("what") == "browser" for x in mw.get("missing") or []),
      "%s, missing %s" % (seen(mw), mw.get("missing")))
mw = read("/hotel/3", env_extra={"READ_PAGE_SKIP": "playwright"})
check("... nor does Chrome by itself go, which takes no cookie along", mw.get("status") == "ok"
      and "SERVER-WORDS" in text_of(mw) and not ran(mw), seen(mw))
mw = read("/turns/4")
check("... a browser that meets a wall there leaves the server's text", mw.get("status") == "ok"
      and "SERVER-WORDS" in text_of(mw) and ran(mw), seen(mw))
forget()
Site.down["/shut"] = ""
mw = read("/shut")
check("a wall the browser does not pass: blocked, no cookie and no note left", mw.get("status") == "blocked" and not jar(), seen(mw))
# Cloudflare's script that stands on every page of a site is no check at work, though it sets the check's variable: the
# browser waited 8 s for it to pass
Site.down["/refused"] = "</script><script src='/cdn-cgi/challenge-platform/scripts/jsd/main.js'>"
mw = read("/refused")
waits = str((mw.get("signals") or {}).get("browser_waited"))
check("... one with nothing at work on it but the script that a guard puts on every page is left at once",
      mw.get("status") == "blocked" and float((re.search(r"([\d.]+) s$", waits) or re.match("()", "")).group(1) or 99) < 6, waits)
jar_mod.save_cookies(jar_url, {"let": {"v": "in", "d": "", "e": 0, "p": "/"}})
mw = read("/hotel/5")
check("a site with cookies and no note is read by HTTP, with no browser", mw.get("status") == "ok" and not ran(mw), seen(mw))
forget()
base = hotels
read("/eli/reg/2022/1925/oj/eng")
check("a check the browser only passed, HTTP then given the text, leaves no note",
      not any(e.get("b") for e in jar_mod._jar_read("127.0.0.1").values()) and jar_mod._jar_read("127.0.0.1"),
      str(jar_mod._jar_read("127.0.0.1")))
forget()
base = jar_url[:-1]

mw = read("/news/9")
check("a site that sends a visitor to its consent page, and a headless browser to the page: read under the browser's own name",
      mw.get("status") == "ok" and "DRAWN-WORDS" in text_of(mw) and ran(mw), seen(mw))
forget()
mw = read("/news/9", "--screenshots", "1")
check("... a browser that started before HTTP told of the consent page looks again, its screens are the page's",
      mw.get("status") == "ok" and "DRAWN-WORDS" in text_of(mw) and len(mw.get("screenshots") or []) == 1, seen(mw))
forget()
mw = read("/news/9", env_extra={"READ_PAGE_SKIP": "playwright"})
check("... Chrome by itself, which does not say where it landed: the page, or `blocked`, never the consent page's text as the page",
      mw.get("status") == "blocked" if "Your choice" in text_of(mw) else "DRAWN-WORDS" in text_of(mw), seen(mw))
forget()

# a text's browser, then a screenshot's, which is the user's own Chrome or Edge where there is one
for flags in (("--alternate",), ("--screenshots", "1")):
    del Site.log[:], Site.told[:]
    mw = read("/names", *flags)
    said = json.loads((re.search(r'\{"ua".*\}', text_of(mw)) or re.match("", "")).group(0) or "{}")
    heads = [h for p, h, _c in Site.log if p == "/names" and h.get("User-Agent") and h.get("User-Agent") == said.get("ua")]
    number = (re.search(r"Chrome/(\d+)\.0\.0\.0", said.get("ua") or "") or re.match("()", "")).group(1)
    high = said.get("high") or {}
    full = str(high.get("uaFullVersion"))
    check("the browser goes by its version's usual name, in the header, to the page's script and in its hints (%s)" % flags[0],
          number and heads and "Headless" not in json.dumps([said, heads]) and full.startswith(number + "."),
          str([(mw.get("chain") or {}).get("tried"), said])[:400])
    check("... its other hints are its own, none made up or emptied",
          full in [x.get("version") for x in high.get("fullVersionList") or []] and high.get("architecture")
          and (sys.platform != "win32" or re.match(r"\d+\.\d+\.\d+$", high.get("platformVersion") or "")), str(high)[:300])
    check("... another site's frame, and a frame within it, are told the same",
          sorted(x[0] for x in Site.told) == [1, 2] and all(x[1:] == [said.get("ua"), high.get("platformVersion"), said.get("ua")]
                                                            for x in Site.told), str(Site.told)[:500])
    check("... and it does not hide that a program drives it", said.get("webdriver") is True, str(said.get("webdriver")))

mw = read("/hang")
drawn = [r for rows in Site.held for r in under(rows, os.getpid()) if "--type=renderer" in r[2]]
free = ["--no-sandbox" in r[2] for r in drawn]
kept = sandbox_here()
check("the pages' processes run in the browser's sandbox (%s)" % (kept or "this machine refuses it: without"),
      drawn and (not any(free) if kept else all(free)), "%d of %s; %s" % (
          len(drawn), [len(under(rows, os.getpid())) for rows in Site.held], ((drawn or [("", "", "")])[0][2])[:160]))
if sys.platform.startswith("linux"):
    # a command line is only what was asked for. A page's spare process, just begun, may have no filter yet
    mine = walls(os.getpid())[0]
    check("... %s, by what the system says of them" % ("walled off" if kept else "not walled off"), drawn and (
        all(r[3][0] > mine for r in drawn) and any(r[3][1] for r in drawn) if kept else
        all(r[3] == walls(os.getpid()) for r in drawn)), "%d; %s" % (mine, [r[3] for r in drawn]))
    if kept.startswith("/"):
        check("... and it is our browser, not the one whose helper it is",
              drawn and not any(r[2].startswith(os.path.dirname(os.path.realpath(kept))) for r in drawn), "")
site.shutdown()

srv.shutdown()
print("\n%d ok, %d failed, %d skipped" % (ok, failed, skipped))
sys.exit(0 if failed == 0 else 1)
