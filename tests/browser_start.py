"""How the browser is started, with no browser: an imitated Playwright and an imitated Chrome. No network.

    python -X utf8 tests/browser_start.py

The page's processes run in Chromium's sandbox, which Playwright leaves out unless it is told; a machine that refuses
the sandbox (root, a container) is still read, and a page is never opened a second time without it. Where a Linux keeps it
from our browser alone, an installed browser's helper gives it: machines made of what their kernel says and of the
helper's owner and mode. Then what a Chrome
that runs by itself (--dump-dom) printed: kept however it ended. And the name each goes by. tests/browser_live.py has
the same with real browsers.
"""
import contextlib
import importlib.util
import os
import posixpath
import re
import shlex
import stat
import sys
import tempfile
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
own = rp.ownenv
ASKED = own.userns_refused, own.sandbox_helper
own.userns_refused, own.sandbox_helper = (lambda: ""), (lambda exe: "")      # not what this machine says: see machine()

HEAD = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/153.0.8010.12 Safari/537.36"
USUAL = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36"
PAGE = "<!doctype html><html><head><title>P</title></head><body><p>%s</p></body></html>" % ("Words of it. " * 40)


class Fake:
    """A Playwright whose launch, new page, empty page and address each do what the case says."""

    def __init__(self, launches=(), pages=(), empties=(), goto=None):
        self.launches, self.pages, self.empties, self.goto = list(launches), list(pages), list(empties), goto
        self.asked, self.opened, self.contexts, self.sent, self.starts = [], [], [], [], []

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
                fake.starts.append((k.get("executable_path") or k.get("channel"), k.get("chromium_sandbox"),
                                    (k.get("env") or {}).get("CHROME_DEVEL_SANDBOX"), k.get("timeout")))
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


def start(fake, root=False, caps=CAPS):
    """One render() with that Playwright: (what it returned, what it said)."""
    saved = {k: sys.modules.get(k) for k in ("playwright", "playwright.sync_api")}
    sys.modules["playwright"] = types.ModuleType("playwright")
    sys.modules["playwright.sync_api"] = fake.module()
    rp.no_sandbox_here = lambda: root
    rp.read_begins()
    try:
        return rp.render("http://127.0.0.1:9/page", caps)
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
helpers = []


def print_dom(outcomes, root=False, name="chrome", browsers=None):
    """render() by --dump-dom, each start of it ending as `outcomes` say: (what it returned, the command lines, each with
    the helper it was given)."""
    calls, outcomes = [], list(outcomes)

    def tool(cmd, timeout=None, env=None, **k):
        calls.append(cmd)
        helpers.append((env or {}).get("CHROME_DEVEL_SANDBOX"))
        return outcomes.pop(0) if outcomes else (1, b"", b"")
    del helpers[:]
    rp.run_tool, rp.no_sandbox_here = tool, lambda: root
    rp.read_begins()
    try:
        return rp.render("http://127.0.0.1:9/page", {"libs": {}, "cli": {}, "browsers": browsers or [
            {"name": name, "kind": "exe", "path": exe}]})[0], calls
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

# ---------------------------------------------------------------- a Linux that keeps the sandbox from our browser
SHELL = "/home/ann/pw/chromium_headless_shell-1260/chrome-headless-shell-linux64/chrome-headless-shell"
HELPER, CHROME = "/opt/google/chrome/chrome-sandbox", "/opt/google/chrome/google-chrome"
OURS = {"name": "playwright-shell", "kind": "path", "path": SHELL}
THEIRS = {"name": "chrome", "kind": "channel", "channel": "chrome", "path": "/usr/bin/google-chrome"}
SUID = stat.S_IFREG | 0o4755


@contextlib.contextmanager
def machine(apparmor="1", label="unconfined", namespaces="60000", clone=None, nnp="0", caps="000001ffffffffff", owner=1000,
            helper=(0, SUID), folder=(0, 0o755), exe=SHELL, helpers=None, links=None, nosuid=False, env=None):
    """A Linux as ownenv sees it: what /proc says, who owns our browser, and the files, {path: (owner, mode)}."""
    told = {"/proc/sys/user/max_user_namespaces": namespaces, "/proc/sys/kernel/unprivileged_userns_clone": clone,
            "/proc/sys/kernel/apparmor_restrict_unprivileged_userns": apparmor, "/proc/self/attr/current": label,
            "/proc/self/status": "Name:\tpython\nCapBnd:\t%s\nNoNewPrivs:\t%s\nSeccomp:\t0" % (caps, nnp)}
    files = {exe: (owner, 0o100755), **({HELPER: helper} if helper else {}), **(helpers or {})}
    links = dict({"/usr/bin/google-chrome": CHROME}, **links or {})

    def look(path, **k):
        if path not in files and not any(f.startswith(path.rstrip("/") + "/") for f in files):
            raise FileNotFoundError(path)
        uid, mode = files.get(path) or (folder if path == "/opt/google" else (0, 0o755))
        return types.SimpleNamespace(st_uid=uid, st_mode=mode if stat.S_IFMT(mode) else stat.S_IFDIR | mode)

    class Os:
        environ = env or {}
        path = types.SimpleNamespace(realpath=lambda p: links.get(p, p), dirname=posixpath.dirname)
        stat = lstat = staticmethod(look)
        ST_NOSUID = 2
        geteuid = getuid = staticmethod(lambda: 1000)
        statvfs = staticmethod(lambda p: types.SimpleNamespace(f_flag=2 if nosuid else 0))

    saved = own.os, own.sys, own._told, rp.os.path.realpath
    quiet = own.userns_refused, own.sandbox_helper
    own.userns_refused, own.sandbox_helper = ASKED
    environ = dict(os.environ)
    own.os, own.sys, own._told = Os, types.SimpleNamespace(platform="linux"), lambda p: told.get(p) or ""
    rp.os.path.realpath = lambda p, **k: links.get(p) or saved[3](p, **k)
    os.environ.pop("CHROME_DEVEL_SANDBOX", None)
    os.environ.update(env or {})
    try:
        yield
    finally:
        own.os, own.sys, own._told, rp.os.path.realpath = saved
        own.userns_refused, own.sandbox_helper = quiet
        os.environ.clear()
        os.environ.update(environ)


def begun(fake, *browsers, root=False, **made):
    """The starts of one read on such a machine: [(browser, sandboxed, the helper it was given)], our browser as "ours"."""
    with machine(**made):
        start(fake, root, {"libs": {"playwright": True}, "cli": {}, "browsers": list(browsers or (THEIRS, OURS))})
    return [("ours" if x[0] == SHELL else x[0], x[1], x[2]) for x in fake.starts]


NO = RuntimeError("Chromium sandboxing failed!")
WITH, OWN, BARE = ("ours", True, HELPER), ("ours", True, None), ("ours", False, None)
for what, made in (("AppArmor keeps it from programs with no profile", {}),
                   ("no program gets user namespaces", {"apparmor": None, "namespaces": "0"}),
                   ("... nor by Debian's switch", {"apparmor": None, "clone": "0"})):
    f = Fake()
    got = begun(f, **made)
    check("%s: our browser with an installed one's helper, by one start" % what, got == [WITH] and len(f.opened) == 1, str(got))
f = Fake()
got = begun(f, apparmor="0")
check("a system that refuses nothing: one start as ever, with no helper", got == [OWN] and len(f.opened) == 1, str(got))
got = begun(Fake(), label="vscode (unconfined)")
check("... nor does AppArmor refuse what a program with a profile of its own starts", got == [OWN], str(got))
got = begun(Fake(launches=[NO]), apparmor="0")
check("refused without a word before: then with the helper, before it goes without a sandbox", got == [OWN, WITH], str(got))
got = begun(Fake(launches=[NO] * 2), apparmor="0")
check("... and without it where that fails too", got == [OWN, WITH, BARE], str(got))
for words in (str(NO), "error while loading shared libraries: libgcc_s.so.1", "Timeout 8000ms exceeded."):
    f = Fake(launches=[RuntimeError(words), NO])
    got = begun(f)
    check("a helper that fails leaves the read as it was without one (%s)" % words[:24],
          got == [WITH, OWN, BARE] and len(f.opened) == 1, str(got))
check("... one that hangs has a third of the browser's time at most", f.starts[0][3] == 8000 and f.starts[1][3] > 15000,
      str([x[3] for x in f.starts]))
f = Fake(empties=[RuntimeError("Page.goto: Page crashed")])
got = begun(f)
check("... the page's process dies under it before any address: the next way", got == [WITH, OWN]
      and [x[1] for x in f.opened] == [True], str(got))
for words in ("Page.goto: Page crashed", "Connection closed while reading from the driver", "Chromium sandboxing failed!"):
    f = Fake(goto=RuntimeError(words))
    got = begun(f)
    check("a page that ends its process under the helper is not opened again (%s)" % words[:24],
          got == [WITH] and len(f.opened) == 1, str(got))
got = begun(Fake(launches=[NO]), OURS, helper=None)
check("no installed browser: its own start is tried, for the user may have given it a profile", got == [OWN, BARE], str(got))
got = begun(Fake(), OURS, helper=None, namespaces="0")
check("... where no profile could help it goes without at once", got == [BARE], str(got))
got = begun(Fake(), dict(OURS, name="env"), helper=None, namespaces="0")
check("... but not a browser that is not ours, which may have a helper beside it", got == [OWN], str(got))
for mine in ("/usr/local/sbin/my-sandbox", ""):
    got = begun(Fake(), env={"CHROME_DEVEL_SANDBOX": mine})
    check("the user's own CHROME_DEVEL_SANDBOX stands (%r)" % mine, got == [OWN], str(got))
got = begun(Fake(), OURS, helper=None, namespaces="0", env={"CHROME_DEVEL_SANDBOX": "/usr/local/sbin/my-sandbox"})
check("... and is tried where nothing else would do", got == [OWN], str(got))
for what, made in (("no new privileges", {"nnp": "1"}), ("our browser is another account's", {"owner": 1001}),
                   ("the same, where no program gets user namespaces", {"owner": 1001, "apparmor": None, "namespaces": "0"})):
    got = begun(Fake(), **made)
    check("no helper can serve ours (%s): the installed browser goes first" % what, got == [("chrome", True, None)], str(got))
got = begun(Fake(), helper=(0, stat.S_IFREG | 0o777), folder=(0, 0o777))
check("... the helper is there and not fit, as on GitHub's Ubuntu: the same", got == [("chrome", True, None)], str(got))
got = begun(Fake(), {"name": "env", "kind": "path", "path": "/home/ann/my/chrome"},
            dict(OURS, name="playwright-bundled"), THEIRS, nnp="1")
check("... nor before a browser that the user named", [x[0] for x in got] == ["/home/ann/my/chrome"], str(got))
got = begun(Fake(), nnp="1", apparmor=None, namespaces="0")
check("... not where its own helper could not work either", got == [BARE], str(got))
got = begun(Fake(), root=True, owner=1001)
check("as root on Linux: our browser as ever, without at once", got == [BARE], str(got))
got = begun(Fake(launches=[NO]), caps="00000000a80425fb")
check("a container: as ever, whatever its host's AppArmor and the browsers in it", got == [OWN, BARE], str(got))

for what, made in (("not setuid", {"helper": (0, stat.S_IFREG | 0o755)}), ("the user's file", {"helper": (1000, SUID)}),
                   ("its group may write to it", {"helper": (0, SUID | 0o020)}), ("anyone may", {"helper": (0, SUID | 0o002)}),
                   ("not for others to run", {"helper": (0, stat.S_IFREG | 0o4750)}), ("a folder", {"helper": (0, stat.S_IFDIR | 0o4755)}),
                   ("its folder is the user's", {"folder": (1000, 0o755)}), ("anyone may write to its folder", {"folder": (0, 0o1777)}),
                   ("a link to a file of the user's", {"links": {HELPER: "/home/ann/x"}, "helpers": {"/home/ann/x": (1000, SUID)}}),
                   ("a disk that honours no setuid", {"nosuid": True})):
    with machine(**made):
        got = own.sandbox_helper(SHELL)
    check("no helper: %s" % what, got == "", got)
snap = "/snap/chromium/3622/usr/lib/chromium-browser/chrome-sandbox"
with machine(helper=None, helpers={snap: (0, stat.S_IFREG | 0o4555)}, links={own.SANDBOX_HELPERS[1]: snap}):
    got = own.sandbox_helper(SHELL)
check("the helper of Ubuntu's Chromium, by the file that its link leads to", got == snap, got)
if sys.platform.startswith("linux") and os.stat("/").st_uid == 0:         # not in a namespace that does not know root
    copy = os.path.join(folder, "su")
    open(copy, "wb").close()
    os.chmod(copy, 0o4755)
    check("this system's own files: root's setuid program is one, a user's is none",
          [own._root_alone(p) for p in ("/usr/bin/su", copy, "/usr/bin/env", "/nowhere")] == [os.path.realpath("/usr/bin/su"), "", "", ""])

SHOWN, NOTHING = (0, PAGE.encode(), b""), (1, b"", b"")
site, blank = "http://127.0.0.1:9/page", "about:blank"
for what, outcomes, want in (
        ("an empty page first, for a helper that hangs would look like a slow page", [SHOWN, SHOWN], [(blank, HELPER, 0), (site, HELPER, 0)]),
        ("... one that hangs: as it was without", [(-1, b"", b""), NOTHING, NOTHING, SHOWN],
         [(blank, HELPER, 0), (site, None, 0), (blank, None, 0), (site, None, 1)]),
        ("... a page that ends its browser under it is not opened again", [SHOWN, NOTHING, SHOWN],
         [(blank, HELPER, 0), (site, HELPER, 0), (blank, HELPER, 0)])):
    with machine(exe=exe):
        r, calls = print_dom(outcomes, name="playwright-shell")
    got = [(x[-1], h, int("--no-sandbox" in x)) for x, h in zip(calls, helpers)]
    check("Chrome by itself with a helper: %s" % what, got == want and bool(r) == (want[-1][0] == site), str(got))

TWO = [{"name": "chrome", "kind": "exe", "path": exe}, {"name": "playwright-shell", "kind": "exe", "path": exe + "-ours"}]
r, calls = print_dom([NOTHING, SHOWN, SHOWN], browsers=TWO)
check("... a page that ends its browser is not opened in the next one either", r is None
      and [(x[0], x[-1]) for x in calls] == [(exe, site), (exe, blank)], str([(x[0][-12:], x[-1]) for x in calls]))
r, calls = print_dom([NOTHING] * 3 + [SHOWN], browsers=TWO)
check("... where the browser itself does not start, the next one has its turn", r is not None
      and [x[0] for x in calls] == [exe] * 3 + [exe + "-ours"], str([(x[0][-12:], x[-1]) for x in calls]))
for what, start_it in (("run_tool()", rp.run_tool), ("run()", rp.run)):
    _rc, so, _se = start_it([sys.executable, "-c", "import os; print(os.environ.get('RP_SAID'), 'PATH' in os.environ)"],
                            env={"RP_SAID": "helper"})
    check("... a variable given to %s reaches the program, beside ours" % what, so.split() == [b"helper", b"True"], str(so))

# the profile that the user is told of, by its text: tools of the system read it (tried by hand: docs/setup.md)
for name, shell, said in (("a b", "a b", "a b"), ("a'b", "a'\"'\"'b", "a'b"), ('a"b', 'a\\"b', 'a\\"b'),
                          ("[c]{d}*?^@", "\\[c\\]\\{d\\}\\*\\?\\^\\@", "\\[c\\]\\{d\\}\\*\\?\\^\\@")):
    saved = own.os
    own.os = types.SimpleNamespace(path=types.SimpleNamespace(realpath=lambda p: p, dirname=posixpath.dirname))
    try:
        where, give, take = own.sandbox_profile("/h/%s/chromium_headless_shell-9/chrome-linux/headless_shell" % name)
    finally:
        own.os = saved
    line = shlex.split(give[0].split(" | ")[0])[4]
    check("the profile of a folder with an odd name (%s): one word for the shell, plain text for AppArmor" % name,
          where == "/h/" + name and "/h/%s/chromium*/*/{" % shell in give[0]
          and line.startswith('profile read-page-browser "/h/%s/chromium*/*/{' % said), line)
names = re.search(r"/chromium\*/\*/\{([^}]*)\}", give[0]).group(1).split(",")
with tempfile.TemporaryDirectory() as top:
    made = [os.path.join(top, *x) for x in (
        ("chromium-9", "chrome-linux64", "chrome"), ("chromium-8", "chrome-linux", "chrome"),
        ("chromium_headless_shell-9", "chrome-headless-shell-linux64", "chrome-headless-shell"),
        ("chromium_headless_shell-8", "chrome-linux", "headless_shell"))]
    for p in made:
        os.makedirs(os.path.dirname(p))
        open(p, "wb").close()
    before = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = top
    try:
        got = [b["path"] for b in rp.browsers() if rp.is_ours(b) and b["path"].startswith(top)]
    finally:
        os.environ.pop("PLAYWRIGHT_BROWSERS_PATH")
        if before is not None:
            os.environ["PLAYWRIGHT_BROWSERS_PATH"] = before
    check("... it names each program of Playwright's on Linux that a read may start", len(got) == len(made)
          and all(os.path.basename(p) in names for p in got), "%s %s" % (names, [p[len(top):] for p in got]))

sys.exit(check.done())
