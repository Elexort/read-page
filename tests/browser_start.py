"""How the browser is started, with no browser: an imitated Playwright and an imitated Chrome. No network.

    python -X utf8 tests/browser_start.py

The page's processes run in Chromium's sandbox, which Playwright leaves out unless it is told; a machine that refuses
the sandbox (root, a container) is still read, and a page is never opened a second time without it. Then what a Chrome
that runs by itself (--dump-dom) printed: kept however it ended. And the name each goes by. tests/browser_live.py has
the same with real browsers.
"""
import contextlib
import importlib.util
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import SKILL, Checks, mkdtemp                                      # noqa: E402

os.environ["READ_PAGE_CACHE"] = os.path.join(mkdtemp(prefix="browser-start-"), "cache")
os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = "127.0.0.1"
spec = importlib.util.spec_from_file_location("rp_start", os.path.join(SKILL, "scripts", "readpage.py"))
rp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rp)
check = Checks()

HEAD = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/153.0.8010.12 Safari/537.36"
USUAL = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36"
PAGE = "<!doctype html><html><head><title>P</title></head><body><p>%s</p></body></html>" % ("Words of it. " * 40)


class Fake:
    """A Playwright whose launch, new page, empty page and address each do what the case says."""

    def __init__(self, launches=(), pages=(), empties=(), goto=None):
        self.launches, self.pages, self.empties, self.goto = list(launches), list(pages), list(empties), goto
        self.asked, self.opened, self.contexts, self.sent = [], [], [], []

    def module(self):
        fake = self

        class Page:
            url = "about:blank"

            def on(self, *a):
                pass
            route = unroute = on

            def goto(self, url, **k):
                if url.startswith("https://own-name.invalid"):
                    e = fake.empties.pop(0) if fake.empties else None
                    if e:
                        raise e
                    return
                fake.opened.append((url, fake.asked[-1]))
                raise fake.goto or RuntimeError("the case ends here")

            def evaluate(self, *a):
                return {"uaFullVersion": "153.0.8010.12", "platformVersion": "19.0.0",
                        "brands": [{"brand": "HeadlessChrome", "version": "153"}, {"brand": "Chromium", "version": "153"}],
                        "fullVersionList": [{"brand": "HeadlessChrome", "version": "153.0.8010.12"},
                                            {"brand": "Chromium", "version": "153.0.8010.12"}]}

        class Session:
            def send(self, method, params=None):
                fake.sent.append((method, params))
                return {"userAgent": HEAD}

        class Context:
            pages = []

            def new_page(self):
                e = fake.pages.pop(0) if fake.pages else None
                if e:
                    raise e
                return Page()

            def new_cdp_session(self, page):
                return Session()

            def cookies(self):
                return []

            def __getattr__(self, name):
                return lambda *a, **k: None

        class Browser:
            def new_context(self, **k):
                fake.contexts.append(k)
                return Context()

            def new_browser_cdp_session(self):
                return Session()

            def close(self):
                pass

        class Type:
            def launch(self, **k):
                fake.asked.append(k.get("chromium_sandbox"))
                e = fake.launches.pop(0) if fake.launches else None
                if e:
                    raise e
                return Browser()

        @contextlib.contextmanager
        def sync_playwright():
            yield types.SimpleNamespace(chromium=Type(), webkit=Type())
        m = types.ModuleType("playwright.sync_api")
        m.sync_playwright = sync_playwright
        return m


CAPS = {"libs": {"playwright": True}, "cli": {}, "browsers": [
    {"name": "one", "kind": "exe", "path": "/opt/one/chrome"}, {"name": "two", "kind": "exe", "path": "/opt/two/chrome"}]}
no_sandbox_here = rp.no_sandbox_here


def start(fake, root=False):
    """One render() with that Playwright: (what it returned, what it said)."""
    saved = {k: sys.modules.get(k) for k in ("playwright", "playwright.sync_api")}
    sys.modules["playwright"] = types.ModuleType("playwright")
    sys.modules["playwright.sync_api"] = fake.module()
    rp.no_sandbox_here = lambda: root
    rp.read_begins()
    try:
        return rp.render("http://127.0.0.1:9/page", CAPS)
    finally:
        rp.browsers_close()
        rp.no_sandbox_here = no_sandbox_here
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


REFUSALS = {
    "root": "Chromium sandboxing failed!",
    "a container with no user namespaces": "FATAL:zygote_host_impl_linux.cc: No usable sandbox! If you are running",
    "no new privileges": "Zygote process exited prematurely",
    "a cause it does not say": "BrowserType.launch: Target page, context or browser has been closed",
}
f = Fake()
start(f)
check("the browser is started with its sandbox", f.asked == [True] and len(f.opened) == 1, "%s" % f.asked)
for what, words in REFUSALS.items():
    f = Fake(launches=[RuntimeError(words)])
    start(f)
    check("refused at the start (%s): once more without it, the same browser" % what,
          f.asked == [True, False] and len(f.opened) == 1, "%s" % f.asked)
f = Fake(launches=[RuntimeError(REFUSALS["a cause it does not say"])] * 2)
start(f)
check("... it does not start without it either: the sandbox was not the cause, and the next browser goes in its own",
      f.asked == [True, False, True] and [x[1] for x in f.opened] == [True], "%s" % f.asked)
f = Fake()
start(f, root=True)
check("as root on Linux it goes without at once", f.asked == [False], "%s" % f.asked)
for words in ("error while loading shared libraries: libnss3.so", "Executable doesn't exist at /opt/one/chrome",
              "spawn /opt/one/chrome EACCES", "spawn UNKNOWN", "Timeout 20000ms exceeded."):
    f = Fake(launches=[RuntimeError(words)])
    start(f)
    check("a start that failed for another cause is not tried again without it (%s)" % words[:32],
          f.asked == [True, True], "%s" % f.asked)
for where, words in (("pages", "Connection closed while reading from the driver"), ("empties", "Page.goto: Page crashed")):
    f = Fake(**{where: [RuntimeError(words)]})
    start(f)
    check("the page's process does not live in the sandbox, before any address: once more without it (%s)" % where,
          f.asked == [True, False] and [x[1] for x in f.opened] == [False], "%s %s" % (f.asked, f.opened))
f = Fake(empties=[RuntimeError("Page.goto: Timeout 3000ms exceeded.")])
start(f)
check("... an empty page that is only slow: the read goes on in the sandbox", f.asked == [True] and len(f.opened) == 1,
      "%s %s" % (f.asked, f.opened))
for words in ("Page.goto: Page crashed", "Connection closed while reading from the driver", "No usable sandbox!"):
    f = Fake(goto=RuntimeError(words))
    r, err = start(f)
    check("a page that ends its process is not opened again without it (%s)" % words[:24],
          f.asked == [True] and len(f.opened) == 1 and r is None, "%s %s %s" % (f.asked, f.opened, err))

# ---------------------------------------------------------------- its name
f = Fake()
start(f)
given = dict(f.sent).get("Emulation.setUserAgentOverride") or {}
meta = given.get("userAgentMetadata") or {}
check("the browser gets its usual name with its own hints, but for the headless brand",
      given.get("userAgent") == USUAL and "Headless" not in str(given) and "user_agent" not in f.contexts[0]
      and meta.get("brands") == [{"brand": "Chromium", "version": "153"}] and meta.get("platformVersion") == "19.0.0"
      and meta.get("fullVersion") == "153.0.8010.12", str(given)[:200])
check("a name that is no headless Chrome's stays", rp.usual_name("Mozilla/5.0 Version/18.4 Safari/605.1.15")
      == "Mozilla/5.0 Version/18.4 Safari/605.1.15")

# ---------------------------------------------------------------- Chrome by itself
folder = mkdtemp(prefix="browser-start-cli-")
exe = os.path.join(folder, "chrome.exe" if os.name == "nt" else "chrome")
open(exe, "wb").close()
run_tool = rp.run_tool


def print_dom(outcomes, root=False):
    """render() by --dump-dom, each start of it ending as `outcomes` say: (what it returned, the command lines)."""
    calls, outcomes = [], list(outcomes)

    def tool(cmd, timeout=None, **k):
        calls.append(cmd)
        return outcomes.pop(0) if outcomes else (1, b"", b"")
    rp.run_tool, rp.no_sandbox_here = tool, lambda: root
    rp.read_begins()
    try:
        return rp.render("http://127.0.0.1:9/page", {"libs": {}, "cli": {}, "browsers": [
            {"name": "chrome", "kind": "exe", "path": exe}]})[0], calls
    finally:
        rp.run_tool, rp.no_sandbox_here = run_tool, no_sandbox_here


r, calls = print_dom([(0, PAGE.encode(), b"")])
check("Chrome by itself: its page, sandboxed, with its own name and hints", r and not r["cut"]
      and "--no-sandbox" not in calls[0] and not any("--user-agent" in x for x in calls[0]), str(calls)[:200])
r, calls = print_dom([(-1, PAGE.encode() + b"\n", b"")])
check("a Chrome that printed the page whole and did not exit in time: the page", r and r["html"].startswith("<!doctype")
      and not r["cut"] and not r["partial"] and len(calls) == 1, str(r)[:120])
r, calls = print_dom([(-1, PAGE.encode()[:300], b"")])
check("... one that was stopped while it printed: what came, told as a part", r and r["cut"] and r["partial"], str(r)[:120])
r, calls = print_dom([(-1, b"", b"")])
check("... one that printed nothing: no page", r is None and len(calls) == 1, "%s %d" % (r, len(calls)))
r, calls = print_dom([(1, b"", b"No usable sandbox!"), (1, b"", b"No usable sandbox!"), (0, PAGE.encode(), b"")])
check("it ended with nothing printed, on an empty page too: once more without its sandbox",
      r and [("--no-sandbox" in x, x[-1]) for x in calls]
      == [(False, "http://127.0.0.1:9/page"), (False, "about:blank"), (True, "http://127.0.0.1:9/page")], str(calls)[:200])
r, calls = print_dom([(1, b"", b"No usable sandbox!"), (0, b"<html></html>", b"")])
check("... an empty page prints: the page ended it, whatever it says, and is not opened again", r is None and len(calls) == 2
      and not any("--no-sandbox" in x for x in calls), str(len(calls)))
r, calls = print_dom([(1, b"", b"No usable sandbox!"), (-1, b"", b"")])
check("... an empty page is only slow: that is no refusal", r is None and len(calls) == 2
      and not any("--no-sandbox" in x for x in calls), str(len(calls)))
profiles = [[x for x in c if x.startswith("--user-data-dir=")] for c in calls]
check("... and it is asked in a profile that the page has not used", profiles[0] != profiles[1], str(profiles))
r, calls = print_dom([(0, PAGE.encode(), b"")], root=True)
check("... as root on Linux without it at once", ["--no-sandbox" in x for x in calls] == [True])

sys.exit(check.done())
