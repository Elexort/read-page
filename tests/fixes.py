"""Regression checks for the 0.4.0 fixes. Offline: local servers, no network, no browser.

    python -X utf8 tests/fixes.py

Each check names the problem it pins down.
"""
import contextlib
import gzip
import io
import importlib.util
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import http.server
for _name in ("READ_PAGE_DEBUG", "READ_PAGE_DEBUG_DIR"):    # the user's debug log switches stay out
    os.environ.pop(_name, None)
from harness import cache_in, mkdtemp, note_failure, page_folder  # noqa: E402 - no paid reader's key in this process; its folders are removed at its end

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPT = os.path.join(SKILL, "scripts", "readpage.py")
MCP = os.path.join(SKILL, "scripts", "mcp_server.py")

ok = failed = 0
ONLY = sys.argv[1] if len(sys.argv) > 1 else ""
READ_ENDS = 10          # reads in a row whose ends are checked


def check(name, good, detail=""):
    global ok, failed
    if ONLY and ONLY not in name:
        return
    if good:
        ok += 1
        print("OK   %-58s %s" % (name, detail))
    else:
        failed += 1
        note_failure()
        print("FAIL %-58s %s" % (name, detail))


def inproc(argv, patch=None, env=None):
    """Run readpage.main() in this process; returns (rc, manifest, module)."""
    spec = importlib.util.spec_from_file_location("rp_fix_%d" % time.time_ns(), SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    old_env = {}
    for k, v in (env or {}).items():
        old_env[k] = os.environ.get(k)
        os.environ[k] = v
    saved = {}
    for k, v in (patch or {}).items():
        saved[k] = getattr(mod, k)
        setattr(mod, k, v)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = mod.main(list(argv) + ["--json"])
    finally:
        for k, v in saved.items():
            setattr(mod, k, v)
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    try:
        return rc, json.loads(buf.getvalue()), mod
    except Exception:
        return rc, {}, mod


def run(argv, env=None):
    e = dict(os.environ, READ_PAGE_SKIP="browser")
    e.update(env or {})                    # READ_PAGE_SKIP may be the call's own ("browser,ocr")
    p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT] + argv + ["--json"],
                       capture_output=True, env=e, timeout=120)
    try:
        return json.loads(p.stdout.decode("utf-8", "replace")), p.returncode
    except Exception:
        return {}, p.returncode


class H(http.server.BaseHTTPRequestHandler):
    routes = {}
    log = []
    cookies = {}

    def log_message(self, *a):
        pass

    def do_GET(self):
        type(self).log.append(self.path)
        type(self).cookies[self.path] = self.headers.get("Cookie", "")
        r = type(self).routes.get(self.path.split("?")[0])
        if callable(r):
            return r(self)
        if r is None:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"missing")
            return
        code, headers, body = r
        self.send_response(code)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(routes):
    cls = type("H%d" % time.time_ns(), (H,), {"routes": routes, "log": [], "cookies": {}})
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), cls)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1], cls


def page(text, title="t", extra=""):
    return ("<html><head><meta charset='utf-8'><title>%s</title></head><body>%s%s</body></html>"
            % (title, text, extra)).encode("utf-8")


def para(n=200, word="text"):
    return "<p>" + " ".join([word] * n) + "</p>"


def io_bytes(data):
    import io as _io
    return _io.BytesIO(data)


# "Linear, not quadratic" is a ratio, never a number of seconds, as in tests/docreaders.py: a slow runner makes every time
# longer, not the ratio between two sizes on the same machine - 200 000 tags, comments and script escapes in "under
# 2 s" failed at 2.01 s on CI's macOS on Intel. Four times the size takes about four times as long when the work is
# linear, sixteen times when it is quadratic; over LINEAR_RATIO fails. Each size is timed three times, the best counts
# (a busy machine slows one run, not all). The smaller size is doubled until its time is LINEAR_LEAST at least - a
# shorter time is noise, and a quadratic piece of work with a small constant passed under a floor of time (one that
# looked for a byte to the text's end at every thousandth character: 0.002 s, then 0.025 s). The floor is 0.15 s: at
# 0.03 s the same stub written with str.find passed beside the parser's linear time, which hid it (ratios 5.3-7.5)
LINEAR_RATIO, LINEAR_LEAST = 8.0, 0.15


def linear_time(fn, make, small, factor=4, most=64, clock=time.perf_counter):
    """(whether fn(make(n)) takes linear time - n, doubled from `small` until it takes LINEAR_LEAST, up to `most` times
    `small`, and factor x n on this machine, the best of three each, their ratio within LINEAR_RATIO -,
    "n: seconds, factor x n: seconds (ratio)"). `clock`: the check of the check itself counts on a clock of its own."""
    def best(arg):
        out = []
        for _ in range(3):
            t0 = clock()
            fn(arg)
            out.append(clock() - t0)
        return min(out)
    n = small
    lo = best(make(n))
    while lo < LINEAR_LEAST and n < small * most:
        n *= 2
        lo = best(make(n))
    hi = best(make(n * factor))
    ratio = hi / max(lo, LINEAR_LEAST)
    return ratio <= LINEAR_RATIO, "%d: %.3f s, %d: %.3f s (ratio %.1f)" % (n, lo, n * factor, hi, ratio)


def tiny_png(color):
    """A valid 4x4 PNG in one colour (no external library needed)."""
    import struct
    import zlib
    raw = b"".join(b"\x00" + bytes(color) * 4 for _ in range(4))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", 4, 4, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(
        b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def main():
    global tmp
    tmp = mkdtemp(prefix="read-page-fixes-")
    os.environ["READ_PAGE_CACHE"] = os.path.join(tmp, "cache")
    os.environ["READ_PAGE_SKIP"] = "browser"

    # ------------------------------------------------ one folder per URL, flags in the manifest
    _, _, mod = inproc(["--caps"])
    check("cache: one folder per URL", mod.page_dir("https://x.test/a") == mod.page_dir("https://x.test/a"),
          mod.page_dir("https://x.test/a")[-16:])
    check("cache: mode differs by flag", mod.mode_key(True, False, False) != mod.mode_key(False, False, False), "")

    # ------------------------------------------------ a read writes and deletes only in its own folder of the cache
    srv, port, _ = serve({"/p": (200, {"Content-Type": "text/html"}, page("<h1>Dir</h1>" + para()))})
    user = os.path.join(tmp, "user")
    kept_files = ("content.md", "page.md", "manifest.json", "page-notes.txt", "raw.txt", "outline.tsv", "film.mkv.part",
                  "_doc.md", "cookies.txt", "img/family.jpg", "parts/chapter1.txt", "shots/01.png")
    for name in kept_files:
        os.makedirs(os.path.dirname(os.path.join(user, name)), exist_ok=True)
        with open(os.path.join(user, name), "w", encoding="utf-8") as fh:
            fh.write("the user's own " + name)

    def untouched():
        found = sorted(os.path.relpath(os.path.join(top, n), user).replace(os.sep, "/")
                       for top, _dirs, names in os.walk(user) for n in names)
        return found == sorted(kept_files) and all(
            open(os.path.join(user, n), encoding="utf-8").read() == "the user's own " + n for n in kept_files)
    doc = os.path.join(tmp, "doc.md")
    with open(doc, "w", encoding="utf-8") as fh:
        fh.write("# A file\n\n" + "Words of a file of this machine. " * 20)
    u_p = f"http://127.0.0.1:{port}/p"
    for what, argv in (("an address", [u_p, "--dir", user]), ("--refresh", [u_p, "--dir", user, "--refresh"]),
                       ("other flags", [u_p, "--alternate", "--dir=" + user]), ("a file of this machine", [doc, "--dir", user])):
        m1, rc = run(argv)
        said = " ".join(m1.get("ignored") or [])
        check("a read writes and deletes only in its own folder: --dir with %s" % what,
              rc == 0 and m1.get("status") == "ok" and untouched()
              and os.path.dirname(m1.get("dir") or "") == os.path.join(cache_in(os.path.join(tmp, "cache")), "pages"), str(m1.get("dir")))
        check("... and ignored: names the flag that is gone and where the files are (%s)" % what,
              said.startswith("--dir ") and "gone" in said and "files:" in said, said[-100:])
    m1, rc = run(["--dir", user, u_p])
    check("... a --dir before the address is not taken for it", m1.get("status") == "ok" and untouched(),
          "rc %s %s" % (rc, m1.get("url")))

    # ------------------------------------------------ an address and its own IRI are one page and one folder
    _, _, mod = inproc(["--caps"])
    same = (("https://ja.wikipedia.org/wiki/寛政の改革",
             "https://ja.wikipedia.org/wiki/%E5%AF%9B%E6%94%BF%E3%81%AE%E6%94%B9%E9%9D%A9"),
            ("https://x.test/%d0%9c", "https://x.test/%D0%9C"), ("https://x.test/q?s=a b", "https://x.test/q?s=a%20b"),
            ("https://почта.рф/a", "https://xn--80a1acny.xn--p1ai/a"))
    apart = (("https://x.test/a%2Fb", "https://x.test/a/b"), ("https://x.test/a%3Fb", "https://x.test/a?b"),
             ("https://x.test/q?s=a+b", "https://x.test/q?s=a%20b"), ("https://x.test/a%23b", "https://x.test/a#b"),
             ("https://x.test/a%252Fb", "https://x.test/a%2Fb"), ("https://x.test/q?a=1%262", "https://x.test/q?a=1&2"))
    bad = [a for a, b in same if mod.page_dir(a) != mod.page_dir(b)] + [a for a, b in apart if mod.page_dir(a) == mod.page_dir(b)]
    check("an address and its own IRI have one folder; what a server may tell apart has two", not bad, str(bad))
    srv_i, port_i, log_i = serve({"/wiki/%E5%AF%9B": (200, {"Content-Type": "text/html"}, page("<h1>Kansei</h1>" + para()))})
    base_i = f"http://127.0.0.1:{port_i}/wiki/"
    m1, _ = run([base_i + "%E5%AF%9B"])
    m2, _ = run([base_i + "寛"])
    check("a page read under one spelling a moment ago is a cache hit under the other",
          m1.get("cache") == "miss" and m2.get("cache") == "hit" and m1.get("dir") == m2.get("dir")
          and len(log_i.log) == 1, "%s, %d requests" % (m2.get("cache"), len(log_i.log)))
    check("... and url.requested is the address this call asked",
          [m["url"].get("requested") for m in (m1, m2)] == [base_i + "%E5%AF%9B", base_i + "寛"], str(m2.get("url"))[:90])

    # ------------------------------------------------ privacy: no flag lifts the rule
    blocked = page("<h1>Attention Required!</h1><p>Just a moment...</p>", "Cloudflare")
    srv2, port2, _ = serve({"/": (403, {"Content-Type": "text/html"}, blocked)})
    seen = []
    _, m, mod = inproc([f"http://127.0.0.1:{port2}/", "--allow-external"],
                       patch={"external_read": lambda url, c, refresh=False: (
                           seen.append(url), ("", "rec", None, ""))[1]})
    check("--allow-external does not send a private URL out",
          not seen and m.get("privacy", {}).get("mode") == "sensitive", "sent=%r" % seen)
    seen.clear()
    _, mf, _ = inproc([f"http://127.0.0.1:{port2}/", "--force-external"],
                      patch={"external_read": lambda url, c, refresh=False: (
                          seen.append(url), ("", "rec", None, ""))[1]})
    check("--force-external does not send an internal host either", not seen, "sent=%r" % seen)
    check("the refused flag is recorded",
          (mf.get("privacy") or {}).get("conflict") == ["force_external refused", "internal host"]
          and not (mf.get("privacy") or {}).get("override"),
          str((mf.get("privacy") or {}).get("conflict")))
    check("private refusal is explained", "internal host" in (m.get("privacy", {}).get("why") or ""),
          (m.get("privacy", {}).get("why") or "")[:60])
    check("advice does not repeat the refused flag", "rerun with --allow-external" not in (m.get("advice") or ""),
          (m.get("advice") or "")[:70])

    # ------------------------------------------------ host_is_private covers the browser's forms
    cases = {
        "http://[::1]:8080/": True, "http://[fd00::1]/": True, "http://[fe80::1]/": True,
        "http://[::ffff:127.0.0.1]/": True, "http://2130706433/": True, "http://0x7f000001/": True,
        "http://0177.0.0.1/": True, "http://100.64.0.1/": True, "http://localhost:1/": True,
        "http://localhost./": True, "http://metadata.google.internal/": True,
        "https://x.test/reset/abc123def456ghi789/session": False,      # a path is not a host
        "https://example.com/article": False, "https://example.com/a/b": False,
    }
    wrong = [u for u, want in cases.items() if bool(mod.host_is_private(u)) != want]
    check("host_is_private: 14 forms", not wrong, ", ".join(wrong[:3]))

    # ------------------------------------------------ a public page may not fetch a private image
    secret = b"\x89PNG\r\n\x1a\nPRIVATE"
    srv3, port3, _ = serve({"/secret.png": (200, {"Content-Type": "image/png"}, secret)})
    body = page("<h1>A</h1>" + para(), extra='<img src="http://127.0.0.1:%d/secret.png">' % port3)
    fake = {"engine": "fake", "status": 200, "ct": "text/html; charset=utf-8", "body": body,
            "final": "https://example.com/article", "error": "", "ms": 1}
    _, m, _ = inproc(["https://example.com/article"],
                     patch={"fetch_http": lambda url, download=False, workdir=None, validators=None: dict(fake)})
    d = m.get("dir") or ""
    imgs = os.listdir(os.path.join(d, "img")) if os.path.isdir(os.path.join(d, "img")) else []
    # the text still names it (a marker with the reason), no file is taken
    check("public page: private image is not fetched",
          not imgs and not any(e.get("file") for e in m.get("images") or [])
          and all("refused" in str(e.get("why")) for e in m.get("images") or []), str(imgs or m.get("images")))
    check("public page: the skip is reported",
          (m.get("signals") or {}).get("images_private_skipped") == 1,
          str((m.get("signals") or {}).get("images_private_skipped")))

    # ------------------------------------------------ a private page may use its own pictures
    local = page("<h1>A</h1>" + para(), extra='<img src="/secret.png">')
    srv4, port4, _ = serve({"/p": (200, {"Content-Type": "text/html"}, local),
                            "/secret.png": (200, {"Content-Type": "image/png"}, secret)})
    m, _ = run([f"http://127.0.0.1:{port4}/p"])
    check("private page: local pictures still work", bool(m.get("images")),
          str([e["file"] for e in (m.get("images") or [])]))

    # ------------------------------------------------ redirect into a private address is refused
    srv5, port5, _ = serve({"/r": lambda h: (h.send_response(302),
                                             h.send_header("Location", "http://10.0.0.1/secret"),
                                             h.end_headers())})
    _, _, mod = inproc(["--caps"])
    check("redirect: public -> private is refused",
          bool(mod.hop_refused("https://example.com/a", "http://10.0.0.1/secret")), "")
    check("redirect: private -> private stays allowed",
          not mod.hop_refused("http://127.0.0.1/a", "http://127.0.0.1:9/b"), "")
    check("redirect: public -> public is allowed",
          not mod.hop_refused("https://example.com/a", "https://example.com/b"), "")
    check("redirect: file:// is refused from any page, private ones too",
          bool(mod.hop_refused("http://127.0.0.1/a", "file:///etc/passwd"))
          and bool(mod.hop_refused("https://example.com/a", "ftp://example.com/x")), "")

    # ------------------------------------------------ statuses: four false ones are gone
    fixtures = {
        "short": page("<h1>Status</h1><p>All systems operational. Latency 42 ms.</p>"),
        "prose-not-found": page("<h1>Debugging HTTP</h1>" + para(60, "A 404 means the page was not found.")),
        "prose-denied": page("<h1>Error codes</h1>" + para(60, "A firewall may answer access denied.")),
        "newsletter": page("<h1>Newsletter</h1>" + para(90),
                           extra='<form><input type="password" name="p"><button>Subscribe</button></form>'),
        "challenge": page("<h1>Just a moment...</h1><p>Checking your browser.</p>", "Attention Required!"),
        "binary": bytes(range(256)) * 40,
    }
    srv6, port6, _ = serve({"/short": (200, {"Content-Type": "text/html"}, fixtures["short"]),
                            "/prose-not-found": (200, {"Content-Type": "text/html"}, fixtures["prose-not-found"]),
                            "/prose-denied": (200, {"Content-Type": "text/html"}, fixtures["prose-denied"]),
                            "/newsletter": (200, {"Content-Type": "text/html"}, fixtures["newsletter"]),
                            "/challenge": (200, {"Content-Type": "text/html"}, fixtures["challenge"]),
                            "/binary": (200, {"Content-Type": "application/octet-stream"}, fixtures["binary"]),
                            "/404": (404, {"Content-Type": "text/html"}, page("<h1>Not here</h1>"))})
    want = {"short": "ok", "prose-not-found": "ok", "prose-denied": "ok", "newsletter": "ok",
            "challenge": "blocked", "binary": "empty", "/404": "not_found"}
    for path, expected in want.items():
        m, _ = run([f"http://127.0.0.1:{port6}/{path.lstrip('/')}"])
        check("status: %s -> %s" % (path.lstrip("/"), expected), m.get("status") == expected,
              str(m.get("status")))
    m, _ = run([f"http://127.0.0.1:{port6}/binary"])
    check("binary body carries a signal", (m.get("signals") or {}).get("binary") is True, "")

    # ------------------------------------------------ an error page at *.png is not a file
    srv7, port7, _ = serve({"/x.png": (404, {"Content-Type": "text/plain"}, b"no such image")})
    m, _ = run([f"http://127.0.0.1:{port7}/x.png"])
    check("404 at *.png is not media_only", m.get("status") == "not_found", str(m.get("status")))

    # ------------------------------------------------ gzip is decoded on the plain-curl path
    gz = gzip.compress(page("<h1>Compressed</h1><p>MARKER-WORD " + " ".join(["w"] * 200) + "</p>"))
    srv8, port8, _ = serve({"/gz": (200, {"Content-Type": "text/html; charset=utf-8",
                                          "Content-Encoding": "gzip"}, gz)})
    m, _ = run([f"http://127.0.0.1:{port8}/gz"])
    text = open((m.get("files") or {}).get("content") or os.devnull, encoding="utf-8", errors="replace").read()
    check("gzip response is text, not mojibake", "MARKER-WORD" in text, text[:40].replace("\n", " "))

    # ------------------------------------------------ <base href> decides picture URLs
    asset = b"\x89PNG\r\n\x1a\nASSET"
    srv9, port9, _ = serve({
        "/p/page.html": (200, {"Content-Type": "text/html"},
                         page("<h1>Doc</h1>" + para(), extra='<img src="logo.png">').replace(
                             b"<head>", b'<head><base href="/assets/">')),
        "/assets/logo.png": (200, {"Content-Type": "image/png"}, asset),
    })
    m, _ = run([f"http://127.0.0.1:{port9}/p/page.html"])
    check("<base href> resolves the picture", bool(m.get("images")),
          str([e["url"] for e in (m.get("images") or [])]))

    # ------------------------------------------------ a picture that changed: the one an answer named stays
    srv10, port10, _ = serve({"/logo.png": (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\nAAAA"),
                              "/a": (200, {"Content-Type": "text/html"},
                                     page("<h1>A</h1>" + para(), extra='<img src="/logo.png">'))})
    run([f"http://127.0.0.1:{port10}/a"])
    srv10.RequestHandlerClass.routes["/logo.png"] = (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\nBBBB")
    m10, _ = run([f"http://127.0.0.1:{port10}/a", "--alternate"])           # other flags: read again in the same folder
    files = sorted(os.listdir(os.path.join(m10.get("dir") or tmp, "img")))
    check("a second read of a page does not overwrite a picture an answer named", len(files) == 2, str(files))

    # ------------------------------------------------ one folder per URL, pictures topped up
    _, _, mod = inproc(["--caps"])
    pict_page = page("<h1>Pics</h1>" + para(),
                     extra='<img src="/one.png"><img src="/one.png"><img src="/two.png">')
    srv15, port15, log15 = serve({"/pics": (200, {"Content-Type": "text/html"}, pict_page),
                                  "/one.png": (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\nONE" + b"1" * 40),
                                  "/two.png": (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\nTWO" + b"2" * 40)})
    u15 = f"http://127.0.0.1:{port15}/pics"
    m_deny, _ = run([u15, "--deny-images", "--refresh"])
    d_deny = m_deny.get("dir")
    pages_after_deny = sum(1 for x in log15.log if x.startswith("/pics"))
    m_allow, _ = run([u15])
    pages_after_allow = sum(1 for x in log15.log if x.startswith("/pics"))
    check("deny then allow: one folder", m_allow.get("dir") == d_deny, str(m_allow.get("dir")))
    check("deny then allow: pictures appear", bool(m_allow.get("images")),
          str([e["file"] for e in (m_allow.get("images") or [])]))
    check("deny then allow: the page is not fetched again",
          pages_after_allow == pages_after_deny, "%d -> %d" % (pages_after_deny, pages_after_allow))
    check("deny then allow: identical pictures are one file",
          len({e["file"] for e in (m_allow.get("images") or [])}) == len(m_allow.get("images") or []),
          str([e["file"] for e in (m_allow.get("images") or [])]))

    # a second identical run must not add -2 copies of the same picture
    before = sorted(os.listdir(os.path.join(d_deny, "img")))
    run([u15, "--refresh"], env={"READ_PAGE_CACHE": os.environ["READ_PAGE_CACHE"]})
    after = sorted(os.listdir(os.path.join(d_deny, "img")))
    check("re-run keeps the same picture names", before == after, "%s vs %s" % (before, after))

    # ------------------------------------------------ --download has no size cap and stays off-heap
    huge = b"\x89PNG\r\n\x1a\n" + b"\0" * (120 * 1024 * 1024)
    srv16, port16, _ = serve({"/huge.png": (200, {"Content-Type": "image/png"}, huge)})
    try:
        import psutil
    except ImportError:
        psutil = None      # pip install psutil for the memory part of this check
    env16 = dict(os.environ, READ_PAGE_CACHE=os.path.join(tmp, "dl"), READ_PAGE_SKIP="browser")
    of = tempfile.TemporaryFile()
    p16 = subprocess.Popen([sys.executable, "-X", "utf8", SCRIPT, f"http://127.0.0.1:{port16}/huge.png",
                            "--download", "--json"], stdout=of, stderr=subprocess.DEVNULL, env=env16)
    peak = 0
    proc = psutil.Process(p16.pid) if psutil else None
    while p16.poll() is None:
        if proc is not None:
            try:
                peak = max(peak, proc.memory_info().rss)
            except psutil.Error:
                proc = None
        time.sleep(0.01)
    of.seek(0)
    m16 = json.loads(of.read().decode("utf-8", "replace"))
    of.close()
    check("--download takes a file over the 100 MB limit", m16.get("status") == "media_only",
          str(m16.get("status")))
    check("--download does not hold the file in memory", peak < 200 * 1024 * 1024,
          "peak %.0f MB" % (peak / 1048576))
    saved = (m16.get("files") or {}).get("media")
    check("--download writes the whole file", bool(saved) and os.path.getsize(saved) == len(huge),
          "%s bytes" % (os.path.getsize(saved) if saved else 0))
    shutil.rmtree(os.path.join(tmp, "dl"), ignore_errors=True)

    # ------------------------------------------------ a body that arrived before a timeout is kept
    def stall_after(h):
        h.send_response(200)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.end_headers()
        h.wfile.write(page("<h1>Half</h1>" + para(300)).replace(b"</body>", b""))
        h.wfile.flush()
        time.sleep(6)

    srv19, port19, _ = serve({"/half": stall_after})
    _, m19, _ = inproc([f"http://127.0.0.1:{port19}/half"],
                       patch={"HTTP_LOW_SPEED": (1024, 2), "BROWSER_TRIES": 0})
    check("a partial body is kept, not thrown away",
          (m19.get("content") or {}).get("chars", 0) > 100 and (m19.get("signals") or {}).get("partial"),
          "%s %s chars" % ((m19.get("signals") or {}).get("partial"),
                           (m19.get("content") or {}).get("chars")))

    # ------------------------------------------------ a cookie set by one hop is sent to the next
    def start_handler(h):
        h.send_response(302)
        h.send_header("Location", "/final")
        h.send_header("Set-Cookie", "sid=abc123; Path=/")
        h.end_headers()

    def final_handler(h):
        if "sid=abc123" in (h.headers.get("Cookie") or ""):
            body = page("<h1>Session</h1>" + para())
            h.send_response(200)
            h.send_header("Content-Type", "text/html; charset=utf-8")
            h.send_header("Content-Length", str(len(body)))
            h.end_headers()
            h.wfile.write(body)
        else:
            h.send_response(403)
            h.send_header("Content-Length", "0")
            h.end_headers()

    srv18, port18, _ = serve({"/start": start_handler, "/final": final_handler})
    m18, _ = run([f"http://127.0.0.1:{port18}/start"])
    check("a cookie from a redirect is kept for the run", m18.get("status") == "ok",
          "%s %d chars" % (m18.get("status"), (m18.get("content") or {}).get("chars", 0)))

    # ------------------------------------------------ per-picture revalidation (no bulk re-download)
    st2 = {"page": 0, "img": 0, "img304": 0}
    pic_page = page("<h1>Pics</h1>" + para(), extra='<img src="/p1.png"><img src="/p2.png">')

    def p1(h):
        st2["img"] += 1
        if (h.headers.get("If-None-Match") or "") == '"i1"':
            st2["img304"] += 1
            h.send_response(304); h.send_header("ETag", '"i1"'); h.end_headers(); return
        b = b"\x89PNG\r\n\x1a\nP1" + b"1" * 40
        h.send_response(200); h.send_header("Content-Type", "image/png")
        h.send_header("ETag", '"i1"'); h.send_header("Content-Length", str(len(b)))
        h.end_headers(); h.wfile.write(b)

    def p2(h):
        st2["img"] += 1
        b = b"\x89PNG\r\n\x1a\nP2" + b"2" * 40
        h.send_response(200); h.send_header("Content-Type", "image/png")
        h.send_header("Content-Length", str(len(b)))
        h.end_headers(); h.wfile.write(b)

    def pg(h):
        st2["page"] += 1
        h.send_response(200); h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(pic_page)))
        h.end_headers(); h.wfile.write(pic_page)

    srv20, port20, _ = serve({"/pg": pg, "/p1.png": p1, "/p2.png": p2})
    u20 = f"http://127.0.0.1:{port20}/pg"
    m20a, _ = run([u20, "--refresh"])
    imgs_a = sum(1 for e in (m20a.get("images") or []) if e.get("etag"))
    m20b, _ = run([u20, "--refresh"])
    check("pictures keep their validators", imgs_a == 1, "%d of 1 with an ETag" % imgs_a)
    check("one unchanged picture is not downloaded again", st2["img304"] == 1,
          "img requests=%d 304=%d" % (st2["img"], st2["img304"]))
    check("the revalidated picture is still listed",
          len(m20b.get("images") or []) == 2 and any(e.get("revalidated") for e in m20b.get("images") or []),
          str([e.get("revalidated") for e in (m20b.get("images") or [])]))

    # ------------------------------------------------ --refresh prunes pictures the page no longer has
    def pgone(h):
        html2 = page("<h1>Pics</h1>" + para())
        h.send_response(200); h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(html2)))
        h.end_headers(); h.wfile.write(html2)

    gone_state = {"gone": False}
    def pg2(h):
        if gone_state["gone"]:
            return pgone(h)
        h.send_response(200); h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(pic_page)))
        h.end_headers(); h.wfile.write(pic_page)
    srv21, port21, _ = serve({"/pg": pg2, "/p1.png": p1, "/p2.png": p2})
    u21 = f"http://127.0.0.1:{port21}/pg"
    m21a, _ = run([u21, "--refresh"])
    gone_state["gone"] = True
    m21b, _ = run([u21, "--refresh"])
    d21 = m21b.get("dir") or ""
    left = sorted(os.listdir(os.path.join(d21, "img"))) if os.path.isdir(os.path.join(d21, "img")) else []
    check("--refresh removes pictures the page dropped", left == [], str(left))
    check("--refresh keeps the text", (m21b.get("content") or {}).get("chars", 0) > 100, "")

    # ------------------------------------------------ status_reason explains every status
    m22, _ = run([f"http://127.0.0.1:{port20}/pg"])
    check("status_reason is present", bool((m22.get("signals") or {}).get("status_reason")),
          str((m22.get("signals") or {}).get("status_reason"))[:60])

    # ------------------------------------------------ --refresh asks the server, not the disk
    etag_page = page("<h1>ETag</h1>" + para())
    state = {"hits": 0, "not_modified": 0}

    def etag_handler(h):
        state["hits"] += 1
        if (h.headers.get("If-None-Match") or "") == '"v1"':
            state["not_modified"] += 1
            h.send_response(304)
            h.send_header("ETag", '"v1"')
            h.end_headers()
            return
        h.send_response(200)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("ETag", '"v1"')
        h.send_header("Content-Length", str(len(etag_page)))
        h.end_headers()
        h.wfile.write(etag_page)

    srv17, port17, _ = serve({"/etag": etag_handler})
    u17 = f"http://127.0.0.1:{port17}/etag"
    m_first, _ = run([u17, "--refresh"])
    m_second, _ = run([u17, "--refresh"])
    check("--refresh stores the validator", bool((m_first.get("url") or {}).get("etag")), "")
    check("--refresh revalidates instead of re-downloading", m_second.get("cache") == "revalidated",
          str(m_second.get("cache")))
    check("--refresh did not lose the text", (m_second.get("content") or {}).get("chars", 0) > 100,
          str((m_second.get("content") or {}).get("chars")))
    check("the server answered 304 once", state["not_modified"] == 1, str(state))

    # ------------------------------------------------ a zip bomb is refused before reading
    import zipfile
    bomb = os.path.join(tmp, "bomb.docx")
    with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("word/document.xml", "<w:t>hello</w:t>")
        z.writestr("word/media/big.png", b"\x89PNG\r\n\x1a\n" + b"\0" * (120 * 1024 * 1024))
    _, _, mod = inproc(["--caps"])
    out = mod.zip_images(bomb, os.path.join(tmp, "bombout"))
    check("zip bomb: entry skipped by declared size", out == [], str(out))

    # ------------------------------------------------ size caps
    check("--download has no size cap", mod.download_limit(True) is None, "")
    check("without --download the cap is MAX_DOWNLOAD",
          mod.download_limit(False) == mod.MAX_DOWNLOAD, mod.human_bytes(mod.MAX_DOWNLOAD))
    small, tiny_path, tiny_size, _head = mod.spool_to_file([b"x" * 100], tmp)
    check("a small body stays in memory", small == b"x" * 100 and tiny_size == 100 and not tiny_path,
          "%d bytes" % tiny_size)
    _b, big_path, big_size, head = mod.spool_to_file([b"y" * 100], tmp, keep_in_mem=10)
    check("a big body is spooled to disk", bool(big_path) and os.path.isfile(big_path)
          and big_size == 100 and head == b"y" * 100, "%s" % (big_path and "path"))
    if big_path:
        os.unlink(big_path)

    srv12, port12, _ = serve({"/big": (200, {"Content-Type": "text/html"}, page("<h1>Big</h1>" + para(400)))})
    _, m, _ = inproc([f"http://127.0.0.1:{port12}/big"], patch={"MAX_PAGE_BYTES": 200})
    check("page over MAX_PAGE_BYTES is too_large", m.get("status") == "too_large", str(m.get("status")))
    check("the limit message is readable", "text parsing stops" in ((m.get("signals") or {}).get("limit") or ""),
          ((m.get("signals") or {}).get("limit") or "")[:60])

    # ------------------------------------------------ the deadline actually bounds a run
    def trickle(h):
        h.send_response(200)
        h.send_header("Content-Type", "text/html")
        h.end_headers()
        for _ in range(60):
            try:
                h.wfile.write(b" ")
                h.wfile.flush()
            except Exception:
                return
            time.sleep(0.5)
    srv13, port13, _ = serve({"/t": trickle})
    t0 = time.time()
    _, m, _ = inproc([f"http://127.0.0.1:{port13}/t"],
                     patch={"HTTP_STEP_SECONDS": 3, "BROWSER_TIMEOUT_MS": 1000, "BROWSER_TRIES": 1})
    took = time.time() - t0
    # there is no whole-run stopwatch: the HTTP step has its own bound
    check("per-attempt timeouts bound a slow page", took < 15,
          "%.1fs status=%s" % (took, m.get("status")))

    # ------------------------------------------------ http(s), or a file on this machine
    m, rc = run(["file:///C:/no/such/dir/win.ini"])
    check("a file:// address of no file is a wrong call: exit 2, no answer",
          rc == 2 and not m, "rc=%d" % rc)
    m, rc = run(["ftp://example.com/a.txt"])
    check("another scheme is a wrong call: exit 2", rc == 2 and not m, "rc=%d" % rc)

    # ------------------------------------------------ MCP: the engine's limits, not copies
    spec = importlib.util.spec_from_file_location("mcpfix", MCP)
    mcp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mcp)
    check("MCP and the CLI share one answer contract", not hasattr(mcp, "LIMIT")
          and os.path.samefile(mcp.answer.__file__, mod.answer.__file__), os.path.basename(mcp.answer.__file__))
    res = mcp.tool_read({"dir": tmp, "file": "nope.md"})
    check("MCP read refuses a folder this skill did not write", res.get("isError") is True,
          (res.get("content") or [{}])[0].get("text", "")[:60])
    d2 = m2.get("dir") or ""                          # a page's folder in the cache
    res = mcp.tool_read({"dir": d2, "file": "nope.md"})
    check("MCP read reports a missing file", res.get("isError") is True, "")
    open(os.path.join(d2, "raw.txt"), "w", encoding="utf-8").write("hello")
    with open(os.path.join(d2, "raw.html"), "w", encoding="utf-8") as fh:
        fh.write("<p>" + "x" * 500000 + "</p>")       # a raw file is not split into lines
    res = mcp.tool_read({"dir": d2, "file": "raw.html"})
    said = (res.get("content") or [{}])[0].get("text", "")
    check("MCP read: a 500 000-character line stays inside one answer",
          len(said.encode("utf-8")) <= mod.answer.BUDGET_BYTES and "longer than one answer" in said,
          "%d bytes" % len(said.encode("utf-8")))

    pict = page("<h1>Pic</h1>" + para(), extra='<img src="/one.png">')
    srv14, port14, _ = serve({"/p": (200, {"Content-Type": "text/html"}, pict),
                              "/one.png": (200, {"Content-Type": "image/png"}, b"\x89PNG\r\n\x1a\n" + b"\0" * 30)})
    res = mcp.tool_read_url({"url": f"http://127.0.0.1:{port14}/p", "deny_images": True})
    said = "".join(b.get("text", "") for b in res.get("content") or [] if b.get("type") == "text")
    folder = next((ln[len("files: "):ln.rindex(" (")] for ln in said.split("\n") if ln.startswith("files: ")), "")
    try:
        with open(os.path.join(folder, "manifest.json"), encoding="utf-8") as fh:
            sc = json.load(fh)          # the manifest is the folder's file: no structuredContent
    except (OSError, ValueError):
        sc = {}
    # the picture is named (a marker that says not downloaded), nothing is fetched or attached
    check("MCP deny_images=true works",
          not any(e.get("file") for e in sc.get("images") or []) and not any(
              b.get("type") == "image" for b in res.get("content") or [])
          and (sc.get("signals") or {}).get("images_denied") == 1 and "not downloaded" in said,
          str(len(sc.get("images") or [])))

    # unknown argument through the real protocol
    p = subprocess.run([sys.executable, "-X", "utf8", MCP], input=json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "read", "arguments": {"dir": d2, "bogus": 1}}}) + "\n",
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    out = json.loads(p.stdout.splitlines()[0])
    said = (((out.get("result") or {}).get("content") or [{}])[0].get("text") or "")
    check("MCP leaves an unknown argument out and names it; the call is answered",
          not (out.get("result") or {}).get("isError") and "ignored: bogus (no such parameter)" in said,
          said.split("\n")[0][:90])
    p = subprocess.run([sys.executable, "-X", "utf8", MCP], input=json.dumps(
        [{"jsonrpc": "2.0", "id": 1, "method": "ping"}]) + "\n", capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    out = json.loads(p.stdout.splitlines()[0])
    check("MCP answers a batch instead of dying", (out.get("error") or {}).get("code") == -32600, "")
    p = subprocess.run([sys.executable, "-X", "utf8", MCP], input=json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": "read", "arguments": {"dir": d2, "file": "raw.txt", "from": 99999}}}) + "\n",
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    out = json.loads(p.stdout.splitlines()[0])
    said = "".join(b.get("text", "") for b in (out.get("result") or {}).get("content") or [])
    check("MCP from past the end says so, no next", "past the end" in said and "── next:" not in said
          and "structuredContent" not in (out.get("result") or {}), said.split("\n")[-2][:80])

    # ------------------------------------------------ a wall is asked again, and says the same
    m1, _ = run([f"http://127.0.0.1:{port6}/challenge"])
    m2, _ = run([f"http://127.0.0.1:{port6}/challenge"])
    check("a wall is read again, not served from the cache, and keeps its advice",
          m2.get("cache") != "hit" and bool(m2.get("advice")) and m2.get("advice") == m1.get("advice"),
          "%s advice=%r" % (m2.get("cache"), (m2.get("advice") or "")[:30]))

    # ------------------------------------------------ cookies: store, domain, merge, images
    def _set_cookie(h, extra=""):
        body = page("<h1>Cookie</h1>" + para()).decode()
        h.send_response(200)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Set-Cookie", "sid=abc; Path=/" + extra)
        h.send_header("Content-Length", str(len(body.encode())))
        h.end_headers()
        h.wfile.write(body.encode())

    png = b"\x89PNG\r\n\x1a\nCOOKIE"
    srv12, port12, cls12 = serve({
        "/set": _set_cookie,
        "/who": (200, {"Content-Type": "text/html"}, page("<h1>Who</h1>" + para())),
        "/imgpage": (200, {"Content-Type": "text/html"},
                     page("<h1>Pics</h1>" + para(), extra='<img src="/i.png">')),
        "/i.png": (200, {"Content-Type": "image/png"}, png),
    })
    base12 = f"http://127.0.0.1:{port12}"
    run([base12 + "/set"])
    m_who, _ = run([base12 + "/who"])
    check("cookie: set by one run, sent by the next", "sid=abc" in cls12.cookies.get("/who", ""),
          cls12.cookies.get("/who", ""))
    check("cookie: the manifest reports the jar", bool((m_who.get("signals") or {}).get("cookies")),
          (m_who.get("signals") or {}).get("cookies"))
    run([base12 + "/imgpage"])
    check("cookie: a hotlink-protected picture gets the jar",
          "sid=abc" in cls12.cookies.get("/i.png", ""), cls12.cookies.get("/i.png", ""))
    m_clear, _ = run([base12 + "/who", "--clear-cookies", "--refresh"])
    check("--clear-cookies given is left out and named, and the site's cookies stay",
          "sid=abc" in cls12.cookies.get("/who", "") and m_clear.get("status") == "ok"
          and "--clear-cookies (gone" in str(m_clear.get("ignored")), "%s %s" % (cls12.cookies.get("/who", ""),
                                                                                  m_clear.get("ignored")))

    # a wall met with an earlier read's cookies is asked again without them, once
    srv13, port13, _ = serve({
        "/wall": (200, {"Content-Type": "text/html"},
                  page("<h1>Just a moment...</h1>Checking your browser.", "Attention Required")),
    })
    _, _, mod13 = inproc(["--caps"])
    u13 = f"http://127.0.0.1:{port13}/wall"
    mod13.save_cookies(u13, {"sid": {"v": "old", "d": "", "e": 0, "h": "127.0.0.1"}})
    m_wall, _ = run([u13, "--refresh"])
    jar13 = {k: e["v"] for k, e in mod13.load_cookies(u13).items()}
    check("a wall that stands without the old cookies too leaves them as they were, and no advice names them",
          m_wall.get("status") == "blocked" and jar13 == {"sid": "old"} and "cookie" not in (m_wall.get("advice") or "")
          and "http:without-old-cookies" in m_wall["chain"]["tried"],
          "%s jar %s %s" % (m_wall.get("status"), jar13, m_wall["chain"]["tried"]))

    asks13 = {}

    def _by_session(shut, sets=(), meanwhile=None):
        """A page shut to `sid=old` by `shut(h)`, open to anyone else."""
        def answer(h):
            sent = h.headers.get("Cookie", "")
            asks13.setdefault(h.path, []).append(sent)
            if "sid=old" in sent:
                return shut(h)
            if meanwhile:
                meanwhile(h)
            body = page("<h1>Open</h1>" + para())
            h.send_response(200)
            h.send_header("Content-Type", "text/html; charset=utf-8")
            for c in sets:
                h.send_header("Set-Cookie", c)
            h.send_header("Content-Length", str(len(body)))
            h.end_headers()
            h.wfile.write(body)
        return answer

    def _refuse(h, code=403, html="<h1>No</h1><p>No.</p>", extra=()):
        body = page(html, "No")
        h.send_response(code)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        for k, v in extra:
            h.send_header(k, v)
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)

    menu13 = "<nav>" + " ".join("<a href='/%d'>Section number %d</a>" % (i, i) for i in range(60)) + "</nav>"

    def _other_read(h):
        # another read of the site ends its own sign-in while this one is asking
        other = inproc(["--caps"])[2]
        other.save_cookies("http://127.0.0.1/", {"sid": {"v": "fresh", "d": "", "e": 0, "p": "/"}})

    srv13d, port13d, cls13d = serve({
        "/stale-403": _by_session(_refuse),
        "/stale-login": _by_session(lambda h: _refuse(h, 302, extra=[("Location", "/login")])),
        "/stale-form": _by_session(lambda h: _refuse(
            h, 200, menu13 + "<main><h1>Members</h1><p>Sign in to continue.</p><form><input type=password></form></main>")),
        "/stale-new": _by_session(lambda h: _refuse(h, extra=[("Set-Cookie", "wall=1; Path=/")]), ["sid=new; Path=/"]),
        "/stale-race": _by_session(_refuse, meanwhile=_other_read),
        "/login": lambda h: _refuse(h, 200, "<h1>Sign in</h1><form><input type=password></form>"),
        "/refuses-all": lambda h: (asks13.setdefault(h.path, []).append(h.headers.get("Cookie", "")), _refuse(h)),
        "/refuses-all-video": lambda h: _refuse(h, extra=[("Set-Cookie", "wall=1; Path=/")]),
        "/members": lambda h: (_refuse(h) if "sid=old" not in h.headers.get("Cookie", "") else
                               _refuse(h, 200, "<h1>Members</h1>" + para())),
        "/likes-it": (200, {"Content-Type": "text/html"}, page("<h1>Fine</h1>" + para())),
    })
    base13d = "http://127.0.0.1:%d" % port13d

    def with_old(path, keep=True, env=None):
        shutil.rmtree(mod13.host_dir(base13d), ignore_errors=True)
        if keep:
            other = inproc(["--caps"])[2]
            other.save_cookies(base13d, {"sid": {"v": "old", "d": "", "e": 0, "p": "/"},
                                         "deep": {"v": "1", "d": "", "e": 0, "p": "/deep/"}})
        asks13.pop(path, None)
        m, _ = run([base13d + path, "--refresh"], env)
        return m, asks13.get(path), {k: e["v"] for k, e in mod13._jar_read("127.0.0.1").items()}

    for path, how, left in (("/stale-403", "answers 403", {"deep": "1"}), ("/stale-login", "sends to its sign-in", {"deep": "1"}),
                            ("/stale-form", "answers a sign-in under a long menu", {"deep": "1"}),
                            ("/stale-new", "answers 403", {"deep": "1", "sid": "new"}),
                            ("/stale-race", "answers 403", {"deep": "1", "sid": "fresh"})):
        m_s, asks, jar = with_old(path)
        check("a page that %s to an old session and is open without it is read, asked twice, the old session gone%s" % (
              how, "" if len(left) == 1 else ", the new one kept" if "new" in left.values() else ", another read's kept"),
              m_s.get("status") == "ok" and asks == ["sid=old", ""] and jar == left,
              "%s asked %s jar %s" % (m_s.get("status"), asks, jar))
    m_s, asks, jar = with_old("/stale-403", env={"READ_PAGE_TEST_PUBLIC_HOST": "127.0.0.1"})
    check("... so through curl_cffi, which asks a public site", m_s.get("status") == "ok" and "" in asks
          and jar == {"deep": "1"}, "%s %s asked %s jar %s" % (m_s.get("status"), m_s["chain"]["tried"], asks, jar))
    m_s, asks, jar = with_old("/refuses-all", keep=False)
    plain13 = len(asks or [])
    m_s, asks, jar = with_old("/refuses-all")
    check("a wall costs one more request with old cookies, none without them, and the jar stays",
          "http:without-old-cookies" in m_s["chain"]["tried"] and "sid=old" in asks[0] and asks.count("") == plain13
          and jar == {"deep": "1", "sid": "old"}, "without: %d; with: %s; jar %s" % (plain13, asks, jar))
    m_s, asks, jar = with_old("/refuses-all", env={"READ_PAGE_TEST_PUBLIC_HOST": "127.0.0.1"})
    check("... one, whatever number of clients the first asked by (a public site is asked by several)",
          asks.count("sid=old") >= (2 if mod13.caps()["libs"].get("curl_cffi") else 1) and asks.count("") <= 1 + (
              "browser:" in " ".join(m_s["chain"]["tried"])), "%s %s" % (asks, m_s["chain"]["tried"]))
    # the page opens to the old session alone, and the browser meets a wall whatever it carries
    needs = "/members"

    def with_wall_in_browser(flags, video="", leaves=None):
        shutil.rmtree(mod13.host_dir(base13d), ignore_errors=True)
        mod = inproc(["--caps"])[2]
        mod.save_cookies(base13d, {"sid": {"v": "old", "d": "", "e": 0, "p": "/"}})
        mod._cookie_run_reset()

        def walled(url, c, shots=0, shot_dir="", wall=False, leave=0.0, own_name=False):
            mod.without_old_cookies("HTTP 403")
            return {"engine": "browser:test", "html": page("<h1>Access denied</h1>", "No").decode(), "status": 403, "final": url,
                    "base": url, "anew": True}, None
        mod.render = walled
        if leaves:
            mod.ANEW_LEAVES = leaves
        if video:
            mod.VIDEO_URL = re.compile(video)
            mod.video_text = lambda url, c, workdir: (time.sleep(1.5), ("Words of the talk. " * 50, "A talk", "en"))[1]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mod.main([base13d + (video or needs), "--json", "--refresh"] + flags)
        return json.loads(out.getvalue()), {k: e["v"] for k, e in mod13._jar_read("127.0.0.1").items()}

    for flags in (["--alternate"], ["--screenshots", "1"]):
        m_s, jar = with_wall_in_browser(flags)
        check("a session that opens the page over HTTP stays, whatever the browser met (%s)" % flags[0],
              m_s.get("status") == "ok" and jar == {"sid": "old"}, "%s %s jar %s" % (m_s.get("status"), m_s["chain"]["tried"], jar))
    m_s, jar = with_wall_in_browser([], video="/refuses-all-video")
    check("a video's text says nothing of the session its page was walled to: it stays, and the wall's cookie goes",
          m_s.get("status") == "ok" and jar == {"sid": "old"} and m_s["chain"]["tried"].count("http:without-old-cookies") == 1,
          "%s %s jar %s" % (m_s.get("status"), m_s["chain"]["tried"], jar))
    asks13.pop("/refuses-all", None)
    needs = "/refuses-all"
    m_s, jar = with_wall_in_browser([], leaves=100.0)
    check("an answer names an ask without old cookies by the means that made it: HTTP had no time left, the browser did",
          asks13.get("/refuses-all") == ["sid=old"] and "browser:without-old-cookies" in m_s["chain"]["tried"]
          and "http:without-old-cookies" not in m_s["chain"]["tried"],
          "%s %s" % (asks13.get("/refuses-all"), m_s["chain"]["tried"]))
    m_s, _, jar = with_old("/likes-it")
    check("a page that opens with the old cookies is asked once and keeps them",
          m_s.get("status") == "ok" and jar == {"deep": "1", "sid": "old"} and cls13d.log.count("/likes-it") == 1
          and "http:without-old-cookies" not in m_s["chain"]["tried"], "%s %s" % (m_s.get("status"), jar))
    srv13d.shutdown()

    # ... and a wall's own cookie is not an old session. A challenge sets one with its first
    # answer and the same read sends it back.
    # Not on the next read either: a read that ends at a wall does not keep the cookies it got there.
    def _wall_cookie(h):
        h.send_response(302)
        h.send_header("Set-Cookie", "dd=fresh; Path=/")
        h.send_header("Location", "/wall-b")
        h.send_header("Content-Length", "0")
        h.end_headers()

    srv13b, port13b, cls13b = serve({
        "/wall-a": _wall_cookie,
        "/wall-b": (200, {"Content-Type": "text/html"},
                    page("<h1>Just a moment...</h1>Checking your browser.", "Attention Required")),
    })
    u13b = f"http://127.0.0.1:{port13b}/wall-a"
    shutil.rmtree(mod13.host_dir(u13b), ignore_errors=True)
    m_w1, _ = run([u13b, "--refresh"])
    sent_b = cls13b.cookies.get("/wall-b", "")
    kept_b = sorted(mod13.load_cookies(u13b))
    m_w2, _ = run([u13b, "--refresh"])
    check("a wall's own cookie is not an old session: it is not asked again without it, now or on the next read",
          m_w1.get("status") == "blocked" and "dd=fresh" in sent_b and not kept_b
          and "http:without-old-cookies" not in m_w1["chain"]["tried"] + m_w2["chain"]["tried"],
          "%s sent %r kept %s; %r | %r" % (m_w1.get("status"), sent_b, kept_b, (m_w1.get("advice") or "")[-50:],
                                           (m_w2.get("advice") or "")[-50:]))
    mod13.save_cookies(u13b, {"sid": {"v": "old", "d": "", "e": 0, "h": "127.0.0.1"}})
    m_w3, _ = run([u13b, "--refresh"])
    check("... and the session that was there before the wall is kept",
          m_w3.get("status") == "blocked" and sorted(mod13.load_cookies(u13b)) == ["sid"],
          "%r jar %s" % ((m_w3.get("advice") or "")[-40:], sorted(mod13.load_cookies(u13b))))
    shutil.rmtree(mod13.host_dir(u13b), ignore_errors=True)

    # ... and kept as it was, not just by its name: a wall that re-sets the session's own cookie
    # (Cloudflare's __cf_bm comes with every answer) or expires it left the jar with the wall's
    # value or none (sid=good became sid=anon)
    def _wall_redirect(*cookies):
        def answer(h):
            h.send_response(302)
            for c in cookies:
                h.send_header("Set-Cookie", c)
            h.send_header("Location", "/wall-b")
            h.send_header("Content-Length", "0")
            h.end_headers()
        return answer

    srv13c, port13c, _ = serve({
        "/wall-reset": _wall_redirect("sid=anon; Path=/", "chl=1; Path=/"),
        "/wall-expire": _wall_redirect("sid=gone; Path=/; Max-Age=0"),
        "/wall-b": (200, {"Content-Type": "text/html"},
                    page("<h1>Just a moment...</h1>Checking your browser.", "Attention Required")),
    })
    for path, how in (("/wall-reset", "re-sets"), ("/wall-expire", "expires")):
        u13c = f"http://127.0.0.1:{port13c}{path}"
        shutil.rmtree(mod13.host_dir(u13c), ignore_errors=True)
        mod13.save_cookies(u13c, {"sid": {"v": "good", "d": "", "e": 0, "h": "127.0.0.1"},
                                  "pref": {"v": "1", "d": "", "e": 0, "h": "127.0.0.1"}})
        m_w4, _ = run([u13c, "--refresh"])
        jar13 = {k: e["v"] for k, e in mod13.load_cookies(u13c).items()}
        check("a wall that %s the session's own cookie leaves the session as it was, and keeps none of its own" % how,
              m_w4.get("status") == "blocked" and jar13 == {"sid": "good", "pref": "1"},
              "%s jar %s" % (m_w4.get("status"), jar13))
        shutil.rmtree(mod13.host_dir(u13c), ignore_errors=True)
    srv13c.shutdown()

    # the rules themselves: a Domain cookie goes to subdomains, a host cookie does not go up
    _, _, mod14 = inproc(["--caps"])
    check("cookie: Domain matches a subdomain", mod14._domain_ok("app.example.com", "example.com"), "")
    check("cookie: a subdomain cookie stays there",
          not mod14._domain_ok("example.com", "accounts.example.com"), "")
    check("cookie: example.com is not matched by example.com.evil.test",
          not mod14._domain_ok("example.com.evil.test", "example.com"), "")

    # two runs on one host must not overwrite each other's cookies
    u14 = "http://127.0.0.1:1/a"
    mod14.save_cookies(u14, {"a": {"v": "1", "d": "", "e": 0, "h": "127.0.0.1"}})
    mod14.save_cookies(u14, {"b": {"v": "2", "d": "", "e": 0, "h": "127.0.0.1"}})
    both = mod14.load_cookies(u14)
    check("cookie: a second save merges instead of replacing", {"a", "b"} <= set(both), sorted(both))

    # a jar stored by 0.4.1 (a flat name -> value map) is still readable
    js14 = os.path.join(mod14.host_dir(u14), "cookies.json")
    with open(js14, "w", encoding="utf-8") as fh:
        fh.write('{"sid": "legacy"}')
    old = mod14.load_cookies(u14)
    check("cookie: the 0.4.1 jar shape still loads", old.get("sid", {}).get("v") == "legacy", old.get("sid"))

    # an expired cookie is neither sent nor kept
    mod14.save_cookies(u14, {"gone": {"v": "x", "d": "", "e": int(time.time()) - 60, "h": "127.0.0.1"}})
    check("cookie: an expired cookie is dropped", "gone" not in mod14.load_cookies(u14), "")

    # ------------------------------------------------ meta refresh, Content-Disposition, cookie scope
    def _stub(h):
        body = page("<p>This page has moved</p>",
                    extra='<meta http-equiv="refresh" content="0; url=/real">').decode()
        h.send_response(200)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Content-Length", str(len(body.encode())))
        h.end_headers()
        h.wfile.write(body.encode())

    def _media(h):
        body = b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 400
        h.send_response(200)
        h.send_header("Content-Type", "audio/mpeg")
        h.send_header("Content-Disposition", 'attachment; filename="song-2026.mp3"')
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)

    def _path_cookie(h):
        body = page("<h1>C</h1>" + para()).decode()
        h.send_response(200)
        h.send_header("Content-Type", "text/html; charset=utf-8")
        h.send_header("Set-Cookie", "area=app; Path=/app")
        h.send_header("Set-Cookie", "sec=1; Path=/; Secure")
        h.send_header("Content-Length", str(len(body.encode())))
        h.end_headers()
        h.wfile.write(body.encode())

    def _hidden(wrap):
        # a stub whose only meta refresh a browser does not follow: in a comment, a <noscript> (scripts on), a
        # <template>, a script's string
        meta = '<meta http-equiv="refresh" content="0; url=/real">'
        return (200, {"Content-Type": "text/html; charset=utf-8"},
                ("<!doctype html><html><head><title>Notes</title>%s</head><body><p>A short note of this site's own."
                 "</p></body></html>" % (wrap % meta)).encode("utf-8"))

    srv16, port16, cls16 = serve({
        "/m": _stub,
        "/m-comment": _hidden("<!-- %s -->"),
        "/m-noscript": _hidden("<noscript>%s</noscript>"),
        "/m-template": _hidden("<template>%s</template>"),
        "/m-script": _hidden("<script>var later = '%s';</script>"),
        "/real": (200, {"Content-Type": "text/html"}, page("<h1>Real</h1>" + para())),
        "/file": _media,
        "/app/start": _path_cookie,
        "/other": (200, {"Content-Type": "text/html"}, page("<h1>O</h1>" + para())),
        "/app/deep": (200, {"Content-Type": "text/html"}, page("<h1>D</h1>" + para())),
    })
    b16 = f"http://127.0.0.1:{port16}"
    m_ref, _ = run([b16 + "/m", "--refresh"])
    check("meta refresh is followed", m_ref.get("status") == "ok"
          and (m_ref.get("signals") or {}).get("meta_refresh", "").endswith("/real"),
          "%s %s" % (m_ref.get("status"), (m_ref.get("signals") or {}).get("meta_refresh")))
    # ... and its hop is said: the url: line named no other address, though the text was the hop's
    said_ref = [x for x in mod14.answer.header(m_ref, "content.md", 1, 1) if x.startswith("url: ")]
    check("... and the url: line names the address the meta refresh sent the read to",
          (m_ref.get("url") or {}).get("final") == b16 + "/real" and said_ref == [
              "url: %s/real (redirected from /m)" % b16], "%s %s" % ((m_ref.get("url") or {}).get("final"), said_ref))
    # a meta refresh no browser follows is no redirect: the regex over the whole document found one in a comment or a
    # <noscript>, and the page read as another page, another site's too, under its own address
    for path, where in (("/m-comment", "an HTML comment"), ("/m-noscript", "a <noscript>"),
                        ("/m-template", "a <template>"), ("/m-script", "a script")):
        m_hid, _ = run([b16 + path, "--refresh"])
        check("a meta refresh inside %s is not followed: the page is read as itself" % where,
              (m_hid.get("url") or {}).get("final") == b16 + path
              and not (m_hid.get("signals") or {}).get("meta_refresh")
              and "/real" not in str((m_hid.get("chain") or {}).get("tried")),
              "%s %s %s" % ((m_hid.get("url") or {}).get("final"), (m_hid.get("signals") or {}).get("meta_refresh"),
                            (m_hid.get("chain") or {}).get("tried")))
    at = "http://h.test/dir/page"
    follows = (
        ('<meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ("<META HTTP-EQUIV=Refresh CONTENT='5;URL=/a'>", "http://h.test/a"),
        ('<meta content="0; url=\'/a\'" http-equiv="refresh">', "http://h.test/a"),
        ('<meta http-equiv="refresh" content="0;/a">', "http://h.test/a"),
        ('<meta http-equiv="refresh" content="3, b">', "http://h.test/dir/b"),
        ('<html><body><p>Moved.</p><meta http-equiv="refresh" content="0; url=/a"></body></html>', "http://h.test/a"),
        ('<base href="/x/"><meta http-equiv="refresh" content="0; url=a">', "http://h.test/x/a"),
        ('<meta http-equiv="refresh" content="url=/b"><meta http-equiv="refresh" content="0; url=/a">',
         "http://h.test/a"),
        ('<p title="<!-- not a comment">x</p><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<!--><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<!-- x --!><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<script>var s = "<!--"; var t = "-->";</script><meta http-equiv="refresh" content="0; url=/a">',
         "http://h.test/a"),
        ('<title>Moved</title><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<template><p>x</p></template><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<!---><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<!----><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<meta http-equiv="refresh" content="0; URL = \'/a\' ">', "http://h.test/a"),
        ('<meta http-equiv="refresh" content=" .5 ; url=/a">', "http://h.test/a"),
        ('<meta http-equiv="refresh" content="0; url=/a?b=1&amp;c=2">', "http://h.test/a?b=1&c=2"),
        ('<meta http-equiv="refresh" content="0; ub">', "http://h.test/dir/ub"),
        ('<meta http-equiv="&#114;efresh" content="0; url=/a">', "http://h.test/a"),
        ('<script></script ><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<script><!--</script><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        ('<style>a{}</STYLE><meta http-equiv="refresh" content="0; url=/a">', "http://h.test/a"),
        # the tokenizer lowercases ASCII alone: `<ſcript>` with a long s opens no script (re.I folded ſ to s and ı to
        # i)
        ("<script>var x = '<!-- <ſcript>'; </script><meta http-equiv=\"refresh\" content=\"0; url=/a\">",
         "http://h.test/a"))
    hidden = (
        '<!-- <meta http-equiv="refresh" content="0; url=/a"> -->',
        '<noscript><meta http-equiv="refresh" content="0; url=/a"></noscript>',
        '<template><div><meta http-equiv="refresh" content="0; url=/a"></div></template>',
        '<script>document.write(\'<meta http-equiv="refresh" content="0; url=/a">\');</script>',
        '<script><!-- <script> </script> <meta http-equiv="refresh" content="0; url=/a"> --></script>',
        '<title><meta http-equiv="refresh" content="0; url=/a"></title>',
        '<textarea><meta http-equiv="refresh" content="0; url=/a"></textarea>',
        '<style>/* <meta http-equiv="refresh" content="0; url=/a"> */</style>',
        '<p>a</ <meta http-equiv="refresh" content="0; url=/a">b</p>',
        '<![CDATA[ > <meta http-equiv="refresh" content="0; url=/a"> ]]>',
        '<select><meta http-equiv="refresh" content="0; url=/a"></select>',
        '<p data-x="<meta http-equiv=\'refresh\' content=\'0; url=/a\'>">x</p>',
        '<meta http-equiv="refresh" content="url=/a">',
        '<meta http-equiv=" refresh" content="0; url=/a">',
        '<plaintext><meta http-equiv="refresh" content="0; url=/a">',
        '<meta http-equiv="refresh" content="0; url=/a"',
        '<meta http-equiv="refresh" content="0">', '<meta http-equiv="refresh" content="x0; url=/a">',
        '<p title="x>"<meta http-equiv="refresh" content="0; url=/a">',
        '<template><template></template><meta http-equiv="refresh" content="0; url=/a"></template>',
        '<iframe><meta http-equiv="refresh" content="0; url=/a"></iframe>',
        '<xmp><meta http-equiv="refresh" content="0; url=/a"></xmp>',
        '<noembed><meta http-equiv="refresh" content="0; url=/a"></noembed>',
        '<?php <meta http-equiv="refresh" content="0; url=/a"> ?>',
        # ... and `</ſcript>`, `</scrıpt>`, `</tıtle>`, `</ſtyle>`, `</noſcript>` end nothing
        "<script>var x = '</ſcript><meta http-equiv=\"refresh\" content=\"0; url=/a\">';</script>",
        "<script>var x = '</scrıpt><meta http-equiv=\"refresh\" content=\"0; url=/a\">';</script>",
        '<title></tıtle><meta http-equiv="refresh" content="0; url=/a"></title>',
        '<style>/* </ſtyle><meta http-equiv="refresh" content="0; url=/a"> */</style>',
        '<noscript></noſcript><meta http-equiv="refresh" content="0; url=/a"></noscript>')
    wrong = [(h, mod14.meta_refresh_target(h, at)) for h, want in follows if mod14.meta_refresh_target(h, at) != want]
    wrong += [(h, mod14.meta_refresh_target(h, at)) for h in hidden if mod14.meta_refresh_target(h, at)]
    check("a meta refresh is the first one a browser's parser makes an element of, its content read as a browser "
          "reads it (%d followed, %d not)" % (len(follows), len(hidden)), not wrong, str(wrong)[:300])
    # a first form of the parser looked for `--!>` to the document's end at every comment: 400 000 comments took minutes
    lin_mr = [(label, linear_time(lambda h: mod14.meta_refresh_target(h, at),
                                  lambda n, many=many: '<meta http-equiv="x">' + many(n), n))
              for label, many, n in (("tags", lambda n: "<b class='x' title=\"a>b\">" * n, 12500),
                                     ("comments", lambda n: "<!-- -->" * n, 25000),
                                     ("script escapes", lambda n: "<script>" + "<!-- <script> </script> -->" * n
                                      + "</script>", 12500))]
    check("... looking is linear: tags, comments and a script's escapes, four times as many taking about four times as "
          "long (the ratio, not seconds)", all(ok for _, (ok, _) in lin_mr),
          "; ".join("%s %s" % (label, said) for label, (_, said) in lin_mr))

    # the ratio check itself: a quadratic part that is cheap per step beside a linear one passed at a floor of 0.03 s,
    # where the linear part hid it - the parser with a byte looked for to the end at every thousandth character by
    # str.find, 5.3-7.5 here. At 0.15 s it fails (8.7-10.2). The check's own case
    # counts on a clock of its own, the same on any machine: 1 us a character and 9.4e-12 s a character squared - 6.7 at
    # 0.03 s, 10.6 at 0.15 s; a slow runner reaches a floor at a smaller n, where a real stub's quadratic share is
    # smaller. It was timed by time.sleep, which is not the same on any machine: GitHub's macOS runners stretch a short
    # sleep by a tenth of a second (0.04 s took 0.15), the floor was reached at a quarter of the size, and the stub
    # passed for linear on all four macOS jobs (ratios 2.0-6.6; CI on dev 737844e)
    stub_clock = [0.0]

    def linear_and_square(s):
        stub_clock[0] += len(s) * 1e-6 + len(s) ** 2 * 9.4e-12
    ok_stub, said_stub = linear_time(linear_and_square, lambda n: "x" * n, 4000, clock=lambda: stub_clock[0])
    check("... and the ratio check fails a quadratic part cheap per step beside a linear one (LINEAR_LEAST %.2f s)"
          % LINEAR_LEAST, not ok_stub, said_stub)
    m_med, _ = run([b16 + "/file", "--refresh"])
    check("Content-Disposition names the file",
          (m_med.get("files") or {}).get("media", "").endswith("song-2026.mp3"),
          (m_med.get("files") or {}).get("media"))
    run([b16 + "/app/start", "--refresh"])
    run([b16 + "/other", "--refresh"])
    check("cookie: Path keeps a scoped cookie off another path",
          "area=" not in cls16.cookies.get("/other", ""), cls16.cookies.get("/other", ""))
    run([b16 + "/app/deep", "--refresh"])
    check("cookie: Path sends it inside the folder",
          "area=app" in cls16.cookies.get("/app/deep", ""), cls16.cookies.get("/app/deep", ""))
    check("cookie: Secure is not sent over http",
          "sec=" not in cls16.cookies.get("/app/deep", ""), cls16.cookies.get("/app/deep", ""))

    # ------------------------------------------------ a host's pictures are fetched once
    png2 = b"\x89PNG\r\n\x1a\nSHARED"
    srv17, port17, cls17 = serve({
        "/a": (200, {"Content-Type": "text/html"},
               page("<h1>A</h1>" + para(), extra='<img src="/shared.png">')),
        "/b": (200, {"Content-Type": "text/html"},
               page("<h1>B</h1>" + para(), extra='<img src="/shared.png">')),
        "/shared.png": (200, {"Content-Type": "image/png"}, png2),
    })
    b17 = f"http://127.0.0.1:{port17}"
    run([b17 + "/a", "--refresh"])
    first = sum(1 for x in cls17.log if x == "/shared.png")
    m17, _ = run([b17 + "/b", "--refresh"])
    second = sum(1 for x in cls17.log if x == "/shared.png")
    # no picture store; the other page's folder (its cache copy) is the source
    check("pictures: the same picture is fetched once per host", first == 1 and second == first,
          "%d -> %d requests" % (first, second))
    f17 = [e["file"] for e in (m17.get("images") or []) if e.get("file")]
    p17 = os.path.join(m17.get("dir") or "", f17[0].replace("/", os.sep)) if f17 else ""
    check("pictures: the second page still gets the file", bool(p17) and os.path.isfile(p17),
          str(f17))
    check("pictures: reuse is reported",
          (m17.get("signals") or {}).get("images_reused") == 1,
          (m17.get("signals") or {}).get("images_reused"))
    on_disk = open(p17, "rb").read() if p17 and os.path.isfile(p17) else b""
    check("pictures: the reused file is a real copy", on_disk == png2, "%d bytes" % len(on_disk))
    _, _, mod19 = inproc(["--caps"])
    a_dir = mod19.page_dir(b17 + "/a")
    try:
        a_man = json.load(open(os.path.join(a_dir, "manifest.json"), encoding="utf-8"))
        a_file = os.path.join(a_dir, [e["file"] for e in a_man.get("images") or [] if e.get("file")][0])
        linked = os.path.samefile(a_file, p17)
    except (OSError, ValueError, IndexError):
        a_file, linked = "", False
    check("pictures: one inode, not two copies", linked, a_file)

    # ------------------------------------------------ extraction: structure beats length
    _, _, mod18 = inproc(["--caps"])
    flat = "word " * 500                                   # 500 words, no structure
    shaped = "## Heading\n\n" + "word " * 400              # 400 words, 8 headings
    shaped += "\n".join("## H%d\n\n%s" % (i, "word " * 40) for i in range(7))
    check("extraction: headings beat raw length", mod18.text_score(shaped) > mod18.text_score(flat),
          "%d vs %d" % (mod18.text_score(shaped), mod18.text_score(flat)))
    check("extraction: a longer flat text still wins over a much shorter one",
          mod18.text_score("word " * 800) > mod18.text_score(shaped), "")
    check("extraction: score is words plus two per heading",
          mod18.text_score("## a\n\n## b\n\ntext") == len("## a ## b text".split()) + 4,
          mod18.text_score("## a\n\n## b\n\ntext"))

    # ------------------------------------------------ a docx keeps its picture order
    try:
        import docx
        doc = docx.Document()
        doc.add_paragraph("first")
        doc.add_picture(io_bytes(tiny_png((255, 0, 0))), width=docx.shared.Inches(0.2))
        doc.add_paragraph("second")
        doc.add_picture(io_bytes(tiny_png((0, 0, 255))), width=docx.shared.Inches(0.2))
        buf = io.BytesIO()
        doc.save(buf)
        srv19, port19, _ = serve({
            "/ordered.docx": (200, {"Content-Type":
                                    "application/vnd.openxmlformats-officedocument."
                                    "wordprocessingml.document"}, buf.getvalue()),
        })
        m19, _ = run([f"http://127.0.0.1:{port19}/ordered.docx", "--refresh"])
        names = [e["file"] for e in (m19.get("images") or [])]
        check("docx: two pictures are found", len(names) == 2, str(names))
        check("docx: order comes from document.xml",
              [e.get("order") for e in (m19.get("images") or [])] == [1, 2]
              and (m19.get("signals") or {}).get("images_ordered") is True,
              str([(e.get("order"), e["file"]) for e in (m19.get("images") or [])]))
    except ImportError:
        print("SKIP docx order (python-docx is not installed)")

    # document order, not zip order: the two are not the same in a real docx
    class _ZipShim:
        def __init__(self, files):
            self.files = files

        def read(self, name):
            return self.files[name].encode("utf-8")

        def open(self, name):              # zip_part() reads a part through open(), capped
            return io.BytesIO(self.read(name))

    shim = _ZipShim({
        "word/document.xml": '<w:body><a:blip r:embed="rId9"/><a:blip r:embed="rId2"/></w:body>',
        "word/_rels/document.xml.rels":
            '<Relationship Id="rId2" Target="media/second.png"/>'
            '<Relationship Id="rId9" Target="media/first.png"/>',
    })
    check("docx: order follows document.xml, not the archive",
          mod18.docx_image_order(shim) == ["word/media/first.png", "word/media/second.png"],
          mod18.docx_image_order(shim))

    # an EPUB names its pictures through the spine of the package document
    import zipfile
    epub_buf = io.BytesIO()
    with zipfile.ZipFile(epub_buf, "w") as z:
        z.writestr("mimetype", "application/epub+zip")
        z.writestr("META-INF/container.xml",
                   '<container><rootfiles><rootfile full-path="OEBPS/content.opf"/>'
                   '</rootfiles></container>')
        z.writestr("OEBPS/content.opf",
                   '<package><manifest>'
                   '<item id="c1" href="chap1.xhtml" media-type="application/xhtml+xml"/>'
                   '<item id="c2" href="chap2.xhtml" media-type="application/xhtml+xml"/>'
                   '<item id="i1" href="images/z.png" media-type="image/png"/>'
                   '<item id="i2" href="images/a.png" media-type="image/png"/>'
                   '</manifest><spine><itemref idref="c1"/><itemref idref="c2"/></spine>'
                   '</package>')
        z.writestr("OEBPS/chap1.xhtml", '<html><body><img src="images/z.png"/></body></html>')
        z.writestr("OEBPS/chap2.xhtml", '<html><body><img src="images/a.png"/></body></html>')
        z.writestr("OEBPS/images/a.png", tiny_png((0, 0, 255)))    # written first, read second
        z.writestr("OEBPS/images/z.png", tiny_png((255, 0, 0)))

    epub_dir = os.path.join(tmp, "epub-out")
    entries = mod18.zip_images(io.BytesIO(epub_buf.getvalue()), epub_dir)
    check("epub: the pictures land in the manifest", len(entries) == 2,
          str([e["file"] for e in entries]))
    check("epub: order follows the spine, not the archive",
          [e.get("file") for e in entries] == ["img/z.png", "img/a.png"],
          str([(e.get("order"), e["file"]) for e in entries]))

    # ------------------------------------------------ the picture order of a package: linear scans, on the clock
    # A few KB of archive made the scans take minutes (a tag that never closes, a list searched
    # for every picture, one chapter named by the spine again and again), past the read's deadline
    def epub_zip(container, opf, parts):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("mimetype", "application/epub+zip")
            zf.writestr("META-INF/container.xml", container)
            zf.writestr("OEBPS/content.opf", opf)
            for part, body in parts.items():
                zf.writestr("OEBPS/" + part, body)
        return zipfile.ZipFile(io.BytesIO(buf.getvalue()))

    def took(fn, *a):
        t0 = time.time()
        got = fn(*a)
        return got, time.time() - t0

    root_xml = '<container><rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>'
    one_chapter = ('<package><manifest><item id="c" href="c.xhtml"/></manifest>'
                   '<spine><itemref idref="c"/></spine></package>')
    got, secs = took(mod18.epub_image_order, epub_zip("<container><rootfiles>" + "<rootfile " * 18000, "<package/>", {}))
    check("a container of <rootfile tags that never close is read in linear time (18 000 of them)",
          got == [] and secs < 2.0, "%d names, %.2f s (14 s when quadratic)" % (len(got), secs))
    got, secs = took(mod18.epub_image_order, epub_zip(root_xml, "<package><manifest>" + "<item " * 40000, {}))
    check("an OPF of <item tags that never close is read in linear time (40 000 of them)",
          got == [] and secs < 2.0, "%d names, %.2f s" % (len(got), secs))
    got, secs = took(mod18.epub_image_order,
                     epub_zip(root_xml, one_chapter, {"c.xhtml": "<html><body>" + "<img " * 7000 + "</body></html>"}))
    check("a chapter of <img tags that never close is read in linear time (7 000 of them)",
          got == [] and secs < 2.0, "%d names, %.2f s" % (len(got), secs))
    many = "<html><body>" + "".join('<img src="images/i%d.png"/>' % i for i in range(30000)) + "</body></html>"
    got, secs = took(mod18.epub_image_order, epub_zip(root_xml, one_chapter, {"c.xhtml": many}))
    check("30 000 distinct pictures in one chapter are put in order in linear time, none lost",
          len(got) == 30000 and got[0] == "OEBPS/images/i0.png" and got[-1] == "OEBPS/images/i29999.png"
          and secs < 2.0, "%d names, %.2f s (6 s when quadratic)" % (len(got), secs))
    rep = ('<package><manifest><item id="c" href="c.xhtml"/></manifest><spine>' + '<itemref idref="c"/>' * 1500
           + '</spine></package>')
    five = "<html><body>" + "".join('<img src="images/i%d.png"/>' % i for i in range(500)) + "</body></html>"
    got, secs = took(mod18.epub_image_order, epub_zip(root_xml, rep, {"c.xhtml": five}))
    check("a chapter the spine names 1 500 times is scanned once",
          len(got) == 500 and secs < 2.0, "%d names, %.2f s (5 s when it is scanned each time)" % (len(got), secs))
    shim2 = _ZipShim({
        "word/document.xml": "<w:body>" + "".join('<a:blip r:embed="rId%d"/>' % i for i in range(30000)) + "</w:body>",
        "word/_rels/document.xml.rels": "".join('<Relationship Id="rId%d" Target="media/i%d.png"/>' % (i, i)
                                                for i in range(30000)),
    })
    got, secs = took(mod18.docx_image_order, shim2)
    check("30 000 distinct pictures of a docx are put in order in linear time, none lost",
          len(got) == 30000 and got[0] == "word/media/i0.png" and secs < 2.0, "%d names, %.2f s" % (len(got), secs))
    shim3 = _ZipShim({
        "word/document.xml": "<w:body>" + "<a:blip " * 7000 + "</w:body>",
        "word/_rels/document.xml.rels": "<Relationship " * 7000,
    })
    got, secs = took(mod18.docx_image_order, shim3)
    check("a docx whose tags never close is read in linear time", got == [] and secs < 2.0,
          "%d names, %.2f s" % (len(got), secs))
    ep = epub_zip(root_xml, one_chapter, {"c.xhtml": '<html><body><img src="images/a.png"/></body></html>'})
    def ordered_until(until):
        try:
            return mod18.epub_image_order(ep, until)
        except TypeError as e:                       # a function that takes no clock
            return "TypeError: %s" % e
    check("with time left the order is the book's; with none left there is no order, not a guess",
          ordered_until(time.time() + 60) == ["OEBPS/images/a.png"] and ordered_until(time.time() - 1) == [],
          "%s / %s" % (ordered_until(time.time() + 60), ordered_until(time.time() - 1)))
    asked = []
    real_order = mod18.epub_image_order
    mod18.epub_image_order = lambda zf, until=None: asked.append(until) or []
    try:
        mod18.zip_images(io.BytesIO(epub_buf.getvalue()), os.path.join(tmp, "epub-clock"))
    finally:
        mod18.epub_image_order = real_order
    check("the picture order is asked for on the read's clock (10 s at most)",
          len(asked) == 1 and isinstance(asked[0], float)
          and time.time() < asked[0] <= time.time() + mod18.PICTURE_ORDER_SECONDS + 0.5, str(asked))

    # ------------------------------------------------ every unpacked byte counts, a duplicate is not unpacked
    def package(parts, level=1):
        path_ = os.path.join(tmp, "l1-%d.epub" % time.time_ns())
        with zipfile.ZipFile(path_, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as zf:
            zf.writestr("mimetype", "application/epub+zip")
            for part, body in parts:
                zf.writestr(part, body)
        return path_

    def unpacked(path_, *a):
        """(entries, the pictures zip_images unpacked): the archive's open() is counted."""
        real = zipfile.ZipFile.open
        names = []

        def counting(self, name, *oa, **ok):
            names.append(getattr(name, "filename", name))
            return real(self, name, *oa, **ok)
        zipfile.ZipFile.open = counting
        try:
            got_ = mod18.zip_images(path_, os.path.join(tmp, "l1-out-%d" % time.time_ns()), *a)
        finally:
            zipfile.ZipFile.open = real
        return got_, [n for n in names if str(n).endswith(".png")]
    blob = tiny_png((9, 8, 7)) + b"\0" * (4 * 1024 * 1024)
    got, opened = unpacked(package([("OEBPS/images/c%d.png" % i, blob) for i in range(40)]))
    check("40 copies of one picture: one is unpacked, the other 39 are skipped by size and CRC",
          len(got) == 1 and len(opened) == 1, "%d kept, %d unpacked" % (len(got), len(opened)))

    def pixel(i):
        # a 1x1 picture by its header, 2 MB of its own bytes after it
        head = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (1).to_bytes(4, "big") * 2
        return head + b"\0" * (2 * 1024 * 1024) + bytes([i])
    got, opened = unpacked(package([("OEBPS/images/p%d.png" % i, pixel(i)) for i in range(8)]), 5 * 1024 * 1024)
    check("pictures that are not kept (a counter pixel) still count against the budget: 2 of 8 unpacked in 5 MB",
          got == [] and len(opened) == 2, "%d kept, %d unpacked" % (len(got), len(opened)))
    got, opened = unpacked(package([("OEBPS/images/a.png", tiny_png((1, 1, 1))),
                                    ("OEBPS/images/b.png", tiny_png((2, 2, 2))),
                                    ("OEBPS/images/c.png", tiny_png((1, 1, 1)))]))
    check("different pictures are all kept; a repeat is not", len(got) == 2 and len(opened) == 2,
          "%d kept, %d unpacked" % (len(got), len(opened)))

    # ------------------------------------------------ a picture the archive lacks costs the others nothing
    import types
    m4 = os.path.join(tmp, "m4")
    os.makedirs(os.path.join(m4, "img"), exist_ok=True)
    m4_entries = []
    for i, (nm, col) in enumerate((("one", (255, 0, 0)), ("two", (0, 255, 0))), 1):
        with open(os.path.join(m4, "img", "%s.png" % nm), "wb") as fh:
            fh.write(tiny_png(col))
        m4_entries.append({"file": "img/%s.png" % nm, "bytes": 60, "dims": "4x4", "alt": "", "_zip": "OEBPS/images/%s.png" % nm})
    m4_text = "![one](images/one.png)\n\nbody words.\n\n![two](images/two.png)\n\n![gone](images/gone.png)\n"
    m4_text, m4_entries = mod18.doc_pictures(m4_text, m4_entries, m4)
    m4_man = {"images": m4_entries}
    m4_text, _ = mod18.picture_phase(m4_text, m4_text, "", "http://127.0.0.1:9/book.epub", m4, m4_man,
                                     types.SimpleNamespace(download=False), False)
    got = m4_man["images"]
    check("the pictures with a file keep their entries, the missing one is listed after them",
          [(e["n"], bool(e.get("file"))) for e in got] == [(1, True), (2, True), (3, False)],
          str([(e["n"], e.get("file"), e.get("why")) for e in got]))
    check("every marker of the text is its own number, the missing one's too",
          sorted(re.findall(r"\[img #(\d+)", m4_text)) == ["1", "2", "3"] and "gone" in m4_text.split("#3")[1],
          m4_text.replace("\n", " ")[:200])
    mod18.prune_unreferenced(m4, {"images": got})
    check("--refresh's cleanup keeps the pictures the manifest lists",
          sorted(os.listdir(os.path.join(m4, "img"))) == ["01-one.png", "02-two.png"],
          str(os.listdir(os.path.join(m4, "img"))))

    # the cache step stopped at a list among a read's files - a scan's pages, the screenshots - with a TypeError, so
    # such a read was kept without its files
    _, _, modc = inproc(["--caps"])
    wdc = modc.page_dir("http://127.0.0.1:9/cache-lists")     # where cached() looks for this address
    os.makedirs(os.path.join(wdc, "shots"))
    for name_ in ("content.md", "page-01.png", os.path.join("shots", "01.png")):
        with open(os.path.join(wdc, name_), "wb") as fh_:
            fh_.write(b"x")
    modc.store_cache(wdc, {"status": "ok", "files": {
        "content": os.path.join(wdc, "content.md"), "pages": [os.path.join(wdc, "page-01.png")],
        "screenshots": [os.path.join(wdc, "shots", "01.png")]}}, "http://127.0.0.1:9/cache-lists")
    hitc = modc.cached("http://127.0.0.1:9/cache-lists", False)
    fc = (hitc[1].get("files") if hitc else None) or {}
    check("a read whose files hold lists (a scan's pages, screenshots) is kept in the cache with them (TypeError)",
          bool(fc.get("content")) and [os.path.basename(p) for p in fc.get("pages") or []] == ["page-01.png"]
          and [os.path.relpath(p, hitc[0]) for p in fc.get("screenshots") or []] == [os.path.join("shots", "01.png")]
          and all(os.path.isfile(p) for p in (fc.get("pages") or []) + (fc.get("screenshots") or [])), str(fc)[:200])
    # ... and the copy kept under a redirect's final address takes them there (it named each file by its name in the
    # folder alone)
    final = "http://127.0.0.1:9/cache-lists-final"
    modc.store_cache(wdc, {"status": "ok", "url": {"final": final}, "_text_url": final, "files": {
        "content": os.path.join(wdc, "content.md"), "pages": [os.path.join(wdc, "page-01.png")],
        "screenshots": [os.path.join(wdc, "shots", "01.png")]}}, "http://127.0.0.1:9/cache-lists")
    wdm = modc.page_dir(final)
    try:
        with open(os.path.join(wdm, "manifest.json"), encoding="utf-8") as fh_:
            fm = json.load(fh_).get("files") or {}
    except (OSError, ValueError) as e_:
        fm = {"error": repr(e_)}
    check("... and the copy under a redirect's final address holds them in its own folder, the screenshots in shots/",
          [os.path.relpath(p, wdm) for p in (fm.get("pages") or []) + (fm.get("screenshots") or [])]
          == ["page-01.png", os.path.join("shots", "01.png")]
          and all(os.path.isfile(p) for p in (fm.get("pages") or []) + (fm.get("screenshots") or [])), str(fm)[:200])

    # ------------------------------------------------ OCR of a scanned PDF
    try:
        from PIL import Image, ImageDraw, ImageFont
        font = None
        for cand in ("C:/Windows/Fonts/arialbd.ttf",
                     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
            try:
                font = ImageFont.truetype(cand, 64)
                break
            except OSError:
                continue
        img = Image.new("RGB", (1240, 800), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        if font is None:
            draw.text((60, 80), "SCANNED REPORT", fill=(0, 0, 0))
        else:
            draw.text((60, 80), "SCANNED REPORT", fill=(0, 0, 0), font=font)
            draw.text((60, 220), "Total 42 units", fill=(0, 0, 0), font=font)
        pdf = io.BytesIO()
        img.save(pdf, "PDF", resolution=150)
        srv20, port20, _ = serve({"/scan.pdf": (200, {"Content-Type": "application/pdf"},
                                                pdf.getvalue())})
        m20, _ = run([f"http://127.0.0.1:{port20}/scan.pdf", "--refresh"])
        cpath = os.path.join(m20.get("dir") or "", "content.md")
        txt20 = open(cpath, encoding="utf-8").read() if os.path.isfile(cpath) else ""
        # a --refresh (every read of a file on this machine is one) cleaned up the files the manifest does not name,
        # and it took a list among them for nothing: the pages it had just rendered went, with or without OCR
        pages20 = (m20.get("files") or {}).get("pages") or []
        check("a scan's rendered pages stay where files.pages names them (a --refresh deleted them)",
              bool(pages20) and all(os.path.isfile(p) for p in pages20), str(pages20)[:120])
        if "ocr:tesseract" in ((m20.get("chain") or {}).get("tried") or []):
            check("OCR: a scanned PDF becomes text", "SCANNED" in txt20.upper(),
                  txt20[:50].replace("\n", " "))
            check("OCR: the pages and languages are reported",
                  (m20.get("signals") or {}).get("ocr_pages") == 1
                  and bool((m20.get("signals") or {}).get("ocr_langs")),
                  str({k: v for k, v in (m20.get("signals") or {}).items()
                       if k.startswith("ocr")}))
            check("OCR: the text is not marked as a missing text layer",
                  "OCR" in json.dumps(m20.get("missing") or []), "")
            env20 = {"READ_PAGE_OCR_LANGS": "kat"}        # Georgian: none of the packs --setup fetches by itself
            m21, _ = run([f"http://127.0.0.1:{port20}/scan.pdf", "--refresh"], env=env20)
            check("OCR: a missing language pack is named, not silent",
                  (m21.get("signals") or {}).get("ocr_missing_langs") == ["kat"]
                  and "kat.traineddata" in json.dumps(m21.get("improve") or []),
                  str((m21.get("signals") or {}).get("ocr_missing_langs")))
        else:
            print("SKIP OCR checks (tesseract is not installed)")
            check("without tesseract the scan names the fix",
                  "ocr" in json.dumps(m20.get("improve") or []), json.dumps(m20.get("improve"))[:80])
        # a scan of more pages than a read recognizes: the markers named pages 1 to 3, and nothing said there were more
        many = io.BytesIO()
        img.save(many, "PDF", resolution=60, save_all=True, append_images=[img] * 4)
        srv20.RequestHandlerClass.routes["/five.pdf"] = (200, {"Content-Type": "application/pdf"}, many.getvalue())
        m5p, _ = run([f"http://127.0.0.1:{port20}/five.pdf", "--refresh"])
        note5 = str((m5p.get("signals") or {}).get("document_note") or "")
        check("a scan of five pages says how many it has and how many were read; one of a page says nothing",
              note5.startswith("a scan of 5 pages:") and "first 3" in note5
              and not (m20.get("signals") or {}).get("document_note"), note5)
        # a scan with a few words of its own (a scanner's stamp, a page number): --alternate took
        # pymupdf4llm's three words for the document and never looked for a text layer - `empty`,
        # no OCR, no rendered pages (w3.org's dummy.pdf, 2026-11-19)
        stamped = pdf.getvalue()
        try:
            import pymupdf
            d20 = pymupdf.open(stream=stamped, filetype="pdf")
            d20[0].insert_text((40, 30), "p. 1", fontsize=8)
            stamped = d20.tobytes()
            d20.close()
        except ImportError:
            pass
        srv20.RequestHandlerClass.routes["/stamped.pdf"] = (200, {"Content-Type": "application/pdf"}, stamped)
        got20 = []
        for extra in ([], ["--alternate"]):
            m, _ = run([f"http://127.0.0.1:{port20}/stamped.pdf", "--refresh"] + extra)
            got20.append((m.get("status"), (m.get("signals") or {}).get("scanned"),
                          (m.get("signals") or {}).get("ocr_pages")))
        check("--alternate: a scan is still a scan (the same status, its pages rendered or read)",
              got20[0] == got20[1] and got20[0][1] is True, "plain %s, --alternate %s" % tuple(got20))
        # a text PDF's scanned page was never read: OCR ran only when the whole document averaged under 20 characters a
        # page, so a report's scanned appendix stayed a picture under its running header
        try:
            import pymupdf
            scan_img = Image.new("L", (1275, 1650), 255)             # a Letter page at 150 dpi, as a scanner gives it
            for k, line in enumerate(("SCANNED APPENDIX", "Total 42 units", "Signed and dated", "The board approved",
                                      "the budget for 2027", "in its spring session")):
                if font is None:
                    ImageDraw.Draw(scan_img).text((90, 120 + 110 * k), line, fill=0)
                else:
                    ImageDraw.Draw(scan_img).text((90, 120 + 110 * k), line, fill=0, font=font)
            scan_png = io.BytesIO()
            scan_img.save(scan_png, "PNG")
            prose = ("The committee met in the spring and reviewed every budget line with the treasurer, who "
                     "answered each question in writing before the vote was taken. ") * 8

            def made_pdf(build):
                d = pymupdf.open()
                build(d)
                data = d.tobytes()
                d.close()
                return data

            def mixed_pages(d):
                for k in range(5):
                    pg = d.new_page(width=612, height=792)
                    if k == 3:                    # the scan, a running header stamped over it as a filing's is
                        pg.insert_image(pymupdf.Rect(0, 0, 612, 792), stream=scan_png.getvalue())
                    else:
                        pg.insert_textbox((72, 72, 540, 720), "TEXT-PAGE-%d %s" % (k + 1, prose), fontsize=10)
                    pg.insert_text((40, 30), "Annual report 2026 - page %d of 5" % (k + 1), fontsize=8)

            def design_pages(d):
                # a cover over a backdrop at 72 dpi (the World Health Statistics' chapter pages), then a page of text
                pg = d.new_page(width=612, height=792)
                back = io.BytesIO()
                Image.new("RGB", (612, 792), (30, 90, 160)).save(back, "PNG")
                pg.insert_image(pg.rect, stream=back.getvalue())
                pg.insert_text((72, 300), "Chapter 1  Health-related goals", fontsize=20)
                d.new_page().insert_textbox((72, 72, 540, 720), "COVER-TEXT " + prose, fontsize=10)

            def figure_pages(d):
                # a paper's page that is a figure in colour, a third of the page, under its caption
                pg = d.new_page(width=612, height=792)
                fig = io.BytesIO()
                Image.new("RGB", (900, 700), (240, 200, 40)).save(fig, "PNG")
                pg.insert_image(pymupdf.Rect(72, 72, 540, 436), stream=fig.getvalue())
                pg.insert_textbox((72, 460, 540, 520), "Figure 1: the model's growth over ten runs, each a line of "
                                  "its own; the dashed line is the mean.", fontsize=10)
                d.new_page().insert_textbox((72, 72, 540, 720), "FIGURE-TEXT " + prose, fontsize=10)

            def deck_pages(d):
                # a slide deck: 16:9 slides, each a full-bleed photo at 192 dpi and a title of real text over it, which
                # were called scans and OCRed
                photo = io.BytesIO()
                Image.new("RGB", (1920, 1080), (90, 140, 200)).save(photo, "PNG")
                for k in range(3):
                    pg = d.new_page(width=720, height=405)
                    pg.insert_image(pg.rect, stream=photo.getvalue())
                    pg.insert_text((60, 200), "Quarterly review %d: what we shipped" % (k + 1), fontsize=28,
                                   color=(1, 1, 1))

            srv20.RequestHandlerClass.routes["/mixed.pdf"] = (200, {"Content-Type": "application/pdf"},
                                                             made_pdf(mixed_pages))
            m378, _ = run([f"http://127.0.0.1:{port20}/mixed.pdf", "--refresh"])
            c378 = os.path.join(m378.get("dir") or "", "content.md")
            t378 = open(c378, encoding="utf-8").read() if os.path.isfile(c378) else ""
            sp378 = (m378.get("signals") or {}).get("scanned_pages")
            after = t378.split("[page · %s · 4]" % "recognized by OCR, may be misread", 1)
            ocr_here = "ocr:tesseract" in ((m20.get("chain") or {}).get("tried") or [])     # the scan above was read
            if ocr_here:
                check("a text PDF's scanned page is read by OCR where it stands, its marker saying so, and the "
                      "header names the OCR (it stayed a picture: OCR ran for a whole scan alone)",
                      len(after) == 2 and "SCANNED" in after[1].split("[page · 5]")[0].upper()
                      and sp378 == {"pages": "4", "recognized": "4"}
                      and (m378.get("content") or {}).get("converter") == "pymupdf + OCR"
                      and [os.path.basename(p) for p in (m378.get("files") or {}).get("pages") or []] == ["page-04.png"]
                      and all("TEXT-PAGE-%d" % k in t378 for k in (1, 2, 3, 5)),
                      "%s %s %s" % (sp378, (m378.get("content") or {}).get("converter"),
                                    t378[-300:].replace("\n", " ")))
            else:
                print("SKIP the OCR of a scanned page (tesseract is not installed)")
            m378n, _ = run([f"http://127.0.0.1:{port20}/mixed.pdf", "--refresh"],         # a cache of its own
                           env={"READ_PAGE_SKIP": "browser,ocr", "READ_PAGE_CACHE": os.path.join(tmp, "mixed-no")})
            c378n = os.path.join(m378n.get("dir") or "", "content.md")
            t378n = open(c378n, encoding="utf-8").read() if os.path.isfile(c378n) else ""
            check("... and with no OCR the page is named a scan not recognized - in its marker, the signals "
                  "and the advice -, not a silent gap", "[page · a scan, not recognized · 4]\n" in t378n
                  and (m378n.get("signals") or {}).get("scanned_pages") == {"pages": "4", "not_recognized": "4"}
                  and "scanned page 4 is not recognized" in (m378n.get("advice") or ""),
                  "%s | %s" % ((m378n.get("signals") or {}).get("scanned_pages"), m378n.get("advice")))
            for label, build in (("a design's cover over a backdrop at 72 dpi", design_pages),
                                 ("a paper's figure in colour, a third of its page, under its caption", figure_pages),
                                 ("a slide deck's slides, each a title over a full-bleed photo", deck_pages)):
                srv20.RequestHandlerClass.routes["/no-scan.pdf"] = (200, {"Content-Type": "application/pdf"},
                                                                   made_pdf(build))
                mn, _ = run([f"http://127.0.0.1:{port20}/no-scan.pdf", "--refresh"])
                check("%s is no scan" % label, mn.get("status") == "ok"
                      and not (mn.get("signals") or {}).get("scanned_pages")
                      and "ocr:tesseract" not in ((mn.get("chain") or {}).get("tried") or []),
                      str((mn.get("signals") or {}).get("scanned_pages")))
            check("a text PDF's good pages are no broken text layer",
                  not (m378.get("signals") or {}).get("broken_text"),
                  str((m378.get("signals") or {}).get("broken_text")))
            # a Japanese manual's page with English terms - kanji, hiragana, katakana and Latin, four scripts - was
            # called a broken text layer, "glyph numbers read as letters"
            ja = ("本書では、Windows 11 と macOS で Python の仮想環境を作成する手順を説明します。"
                  "まず、コマンドプロンプトを開き、pip install virtualenv を実行してください。"
                  "次に、プロジェクトのフォルダーで python -m venv .venv と入力します。")

            def japanese_pages(d):
                d.new_page().insert_textbox((50, 50, 550, 800), ja * 3, fontname="japan", fontsize=11)
                d.new_page().insert_textbox((72, 72, 540, 720), "GOOD-PAGE " + prose, fontsize=10)

            try:
                ja_pdf = made_pdf(japanese_pages)
            except Exception as e:                             # noqa: BLE001
                ja_pdf = None
                print("SKIP the Japanese page (this PyMuPDF has no Japanese font: %s)" % str(e)[:80])
            if ja_pdf:
                srv20.RequestHandlerClass.routes["/japanese.pdf"] = (200, {"Content-Type": "application/pdf"}, ja_pdf)
                mj, _ = run([f"http://127.0.0.1:{port20}/japanese.pdf", "--refresh"],
                            env={"READ_PAGE_SKIP": "browser,ocr"})
                cj = os.path.join(mj.get("dir") or "", "content.md")
                tj = open(cj, encoding="utf-8").read() if os.path.isfile(cj) else ""
                check("a Japanese page with English terms is its text, no broken text layer (kanji, kana and the "
                      "prolonged mark are one script)", mj.get("status") == "ok" and "仮想環境" in tj
                      and not (mj.get("signals") or {}).get("broken_text") and "[page · 1]\n" in tj,
                      "%s %s %s" % (mj.get("status"), (mj.get("signals") or {}).get("broken_text"), tj[:80]))
            # a text layer that is no text - a font with no map from its codes to Unicode - was read as `ok`: Russian in
            # a font that says WinAnsi ("Ïîñòàíîâëåíèå"), a Type 3 font's codes in the order of use (`!"#$%&'()`, a
            # court exhibit's), an embedded font's glyph numbers ("7KH\x03FRPPLWWHH")
            ru = ("Постановление правительства о порядке ведения реестра. Настоящее постановление вступает в силу "
                  "со дня его официального опубликования. ") * 3

            def cp1251_pages(d):
                d.new_page().insert_textbox((72, 72, 540, 720), ru.encode("cp1251").decode("cp1252"), fontname="helv",
                                            fontsize=11)
                d.new_page().insert_textbox((72, 72, 540, 720), "GOOD-PAGE " + prose, fontsize=10)

            def type3_pages(d):
                used = []
                for ch in prose:
                    if ch not in used:
                        used.append(ch)
                code = {ch: 33 + i for i, ch in enumerate(used)}
                pg = d.new_page()
                xf = d.get_new_xref()
                d.update_object(xf, "<</Type/Font/Subtype/Type3/FontBBox[0 0 600 700]/FontMatrix[0.001 0 0 0.001 0 0]"
                                    "/FirstChar 33/LastChar %d/Widths[%s]/Encoding<</Type/Encoding/Differences[33 %s]>>"
                                    "/Resources<<>>>>" % (32 + len(used), " ".join(["500"] * len(used)),
                                                          " ".join("/g%d" % (i + 1) for i in range(len(used)))))
                procs = []
                for i in range(len(used)):
                    x = d.get_new_xref()
                    d.update_object(x, "<<>>")
                    d.update_stream(x, ("500 0 0 0 450 600 d1 40 0 400 %d re f" % (100 + (i * 37) % 500)).encode())
                    procs.append("/g%d %d 0 R" % (i + 1, x))
                d.xref_set_key(xf, "CharProcs", "<<%s>>" % " ".join(procs))
                cont = d.get_new_xref()
                d.update_object(cont, "<<>>")
                d.update_stream(cont, ("BT /T3 9 Tf 40 760 Td 11 TL %s ET" % " ".join(
                    "(%s) '" % "".join("\\%03o" % code[ch] for ch in prose[k:k + 90])
                    for k in range(0, len(prose), 90))).encode("latin-1"))
                d.xref_set_key(pg.xref, "Contents", "%d 0 R" % cont)
                d.xref_set_key(pg.xref, "Resources", "<</Font<</T3 %d 0 R>>>>" % xf)
                d.new_page().insert_textbox((72, 72, 540, 720), "GOOD-PAGE " + prose, fontsize=10)

            for label, build, want in (("Russian in a font that says WinAnsi is read again as windows-1251, exactly",
                                        cp1251_pages, "repaired"),
                                       ("a Type 3 font's codes in the order of use are named, not read as text",
                                        type3_pages, "not_recognized")):
                srv20.RequestHandlerClass.routes["/broken.pdf"] = (200, {"Content-Type": "application/pdf"},
                                                                  made_pdf(build))
                mb, _ = run([f"http://127.0.0.1:{port20}/broken.pdf", "--refresh"],
                            env={"READ_PAGE_SKIP": "browser,ocr"})
                cb = os.path.join(mb.get("dir") or "", "content.md")
                tb = open(cb, encoding="utf-8").read() if os.path.isfile(cb) else ""
                bt = (mb.get("signals") or {}).get("broken_text") or {}
                marks = re.findall(r"(?m)^\[page · [^\]\n]*\]$", tb)
                check("%s - its marker, signals.broken_text and the advice say so (it was `ok`, the garble its "
                      "text)" % label, bt.get("pages") == "1" and bt.get(want) == "1" and (
                          "Постановление правительства" in tb and bt.get("codecs") == ["windows-1251"]
                          and marks[0] == "[page · its text layer read again as windows-1251 · 1]"
                          if want == "repaired" else
                          marks[0] == "[page · its text layer unreadable, not recognized · 1]"
                          and "page 1 with an unreadable text layer is not recognized" in (mb.get("advice") or ""))
                      and marks[1:] == ["[page · 2]"] and "GOOD-PAGE" in tb,
                      "%s %s | %s" % (bt, marks, mb.get("advice")))
            fonts = [f_ for f_ in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                                   "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf")
                     if os.path.isfile(f_)]
            if fonts and ocr_here:
                def glyph_numbers(d):
                    pg = d.new_page()
                    pg.insert_font(fontname="F0", fontfile=fonts[0])
                    pg.insert_textbox((72, 72, 540, 720), "GLYPHS " + prose, fontname="F0", fontsize=12)
                    for xref_ in [f_[0] for f_ in pg.get_fonts()]:
                        if d.xref_get_key(xref_, "ToUnicode")[0] != "null":
                            d.xref_set_key(xref_, "ToUnicode", "null")
                    d.new_page().insert_textbox((72, 72, 540, 720), "GOOD-PAGE " + prose, fontsize=10)
                srv20.RequestHandlerClass.routes["/glyphs.pdf"] = (200, {"Content-Type": "application/pdf"},
                                                                  made_pdf(glyph_numbers))
                mg, _ = run([f"http://127.0.0.1:{port20}/glyphs.pdf", "--refresh"])
                cg = os.path.join(mg.get("dir") or "", "content.md")
                tg = open(cg, encoding="utf-8").read() if os.path.isfile(cg) else ""
                bg = (mg.get("signals") or {}).get("broken_text") or {}
                check("an embedded font's glyph numbers read as text (no ToUnicode) are OCRed where the page "
                      "stands, its marker saying so", bg.get("recognized") == "1" and "committee" in tg.lower()
                      and "[page · its text layer unreadable; recognized by OCR, may be misread · 1]\n" in tg,
                      "%s %s" % (bg, tg[:200].replace("\n", " ")))
            else:
                print("SKIP the OCR of an embedded font's glyph numbers (no TrueType font or no tesseract here)")
        except ImportError:
            print("SKIP a text PDF's scanned page (PyMuPDF is not installed)")
    except ImportError:
        print("SKIP OCR checks (Pillow is not installed)")

    # ------------------------------------------------ video: timestamps survive
    _, _, mod22 = inproc(["--caps"])
    vtt = ("WEBVTT\nKind: captions\n\n"
           "00:00:01.000 --> 00:00:02.000\nhello there\n\n"
           "00:00:02.500 --> 00:00:04.000\nsecond cue\n\n"
           "00:00:40.000 --> 00:00:42.000\nmuch later\n\n"
           "00:01:05.000 --> 00:01:07.000\nan hour test\n")
    txt = mod22.vtt_to_text(vtt)
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    check("video: the transcript keeps timestamps", bool(lines) and lines[0].startswith("[0:0"),
          lines[0][:40] if lines else "")
    check("video: cues are grouped, not one line each", 1 < len(lines) <= 3,
          "blocks=%d" % len(lines))
    check("video: a later block gets its own stamp",
          any(ln.startswith("[0:40]") for ln in lines), str([ln[:8] for ln in lines]))
    check("video: over an hour is written h:mm:ss",
          "1:05" in mod22.vtt_to_text(
              "WEBVTT\n\n00:01:05.000 --> 00:01:07.000\nx\n"), "")

    # ------------------------------------------------ run_tool: an argument stays one argument
    seen = {}
    _, _, mod15 = inproc(["--caps"])

    def fake_run(cmd, timeout=120, **kw):
        seen["cmd"] = cmd
        return 0, b"out", b""

    mod15.run = fake_run
    mod15.run_tool(["C:\\tools\\defuddle", "parse", "a&b|c>d.html", "--markdown"])
    cmd = seen.get("cmd")
    check("run_tool passes argv, not a shell string", isinstance(cmd, list), type(cmd).__name__)
    check("run_tool keeps a metacharacter argument in one piece",
          isinstance(cmd, list) and "a&b|c>d.html" in cmd, cmd)

    # ------------------------------------------------ --screenshots is a mode, not a hint
    _, _, mod_shot = inproc(["--caps"])
    check("screenshots: the cache mode changes with the count",
          mod_shot.mode_key(False, False, False, 1) != mod_shot.mode_key(False, False, False, 0)
          and mod_shot.mode_key(False, False, False, 3) != mod_shot.mode_key(False, False, False, 1),
          "%s vs %s" % (mod_shot.mode_key(False, False, False, 1),
                         mod_shot.mode_key(False, False, False, 0)))

    srv_s, port_s, _ = serve({"/plain.html": (200, {"Content-Type": "text/html; charset=utf-8"},
        ("<html><body><h1>Plain</h1><p>" + "word " * 300 + "</p></body></html>").encode())})
    m_s, _ = run([f"http://127.0.0.1:{port_s}/plain.html", "--screenshots"])
    check("screenshots: without a browser nothing is invented",
          not (m_s.get("files") or {}).get("screenshots")
          and not (m_s.get("signals") or {}).get("screenshots"),
          str((m_s.get("signals") or {}).get("screenshots")))
    check("screenshots: the missing browser is named",
          "browser" in json.dumps(m_s.get("missing") or []), json.dumps(m_s.get("missing"))[:80])

    try:
        import pymupdf
        doc = pymupdf.open()
        pg = doc.new_page(width=595, height=842)
        for i in range(30):
            pg.insert_text((60, 60 + i * 24), "line %d of a scanned report" % i, fontsize=11)
        pdf_path = os.path.join(tmp, "tall.pdf")
        doc.save(pdf_path)
        doc.close()
        tiles, needed = mod_shot.pdf_shots(pdf_path, os.path.join(tmp, "pdf-shots"), 3)
        # N counts screens of 784 px; a 1568 px picture holds two (an A4 page: 1811 px, 3)
        check("screenshots: a PDF page is cut into 1280x1568 pictures, two screens each",
              len(tiles) == 2 and needed == 3 and [t.get("screens") for t in tiles] == [[1, 2], [3]]
              and all(t["width"] == 1280 and t["height"] <= 1568 for t in tiles),
              "%d pictures, needed %d, sizes %s" % (len(tiles), needed,
                                                    [(t["height"], t.get("screens")) for t in tiles]))
        check("screenshots: the last tile is shorter, not padded",
              tiles[0]["height"] == 1568 and tiles[-1]["height"] < 1568,
              str([t["height"] for t in tiles]))
    except ImportError:
        print("SKIP PDF screenshots (pymupdf is not installed)")

    # ------------------------------------------------ no URL: the setup report
    p23 = subprocess.run([sys.executable, "-X", "utf8", SCRIPT], capture_output=True, timeout=120)
    out23 = p23.stdout.decode("utf-8", "replace")
    check("no URL: the setup report replaces the error",
          p23.returncode == 0 and "setup report" in out23,
          out23.splitlines()[0][:60] if out23 else "")
    check("no URL: the report names --setup and installs nothing by itself",
          "readpage.py --setup" in out23 and any(x in out23 for x in (
              "report installs nothing", "their yes is all it needs", "report changes nothing")),      # the last: its sandbox alone is off
          " / ".join(out23.splitlines()[-5:])[:200])
    check("no URL: both keys are named, neither fetched",
          "FIRECRAWL_API_KEY" in out23 and "JINA_API_KEY" in out23, "")

    # ------------------------------------------------ when a rendered page is done
    _, _, mod23 = inproc(["--caps"])
    settle = mod23.settle

    def settles(polls, status=200, dcl=0.0):
        """The rule over polls of (t, chars, mount size, mount head, challenge, in flight): the
        first (t, reason) it lets go at, or (None, "")."""
        rule = settle.Settle(dcl, status)
        for t, chars, msize, mhead, chl, busy in polls:
            why = rule.see(t, chars, msize, mhead, chl, busy)
            if why:
                return t, why
        return None, ""

    def steps(until, every=0.1):
        return [round(i * every, 2) for i in range(1, int(until / every) + 1)]

    # text at 0.5 s, a burst of scripts until 1.4 s, then the data until 2.0 s (Steam, AliExpress)
    polls = [(t, 3000 if t < 2.0 else 5000, -1, "", False, 0.5 < t < 2.0) for t in steps(6)]
    t, why = settles(polls)
    check("settle: scripts in flight hold the page; done after the data, not before",
          why == "settled" and t >= 3.0, "%s at %s" % (why, t))
    # quiet at one poll is not quiet: requests come and go every 0.6 s while the text grows (rbc.ru)
    polls = [(t, 0 if t < 3.0 else 6000, -1, "", False, round(t * 10) % 6 != 0 and t < 3.5) for t in steps(8)]
    t, why = settles(polls, status=401)
    check("settle: an error status with requests still coming is waited for (rbc.ru: 401, text at 3 s)",
          why == "settled" and t > 4.0, "%s at %s" % (why, t))
    polls = [(t, 900, -1, "", False, False) for t in steps(4)]
    check("settle: unchanged text and a quiet network for 1 s is done", settles(polls) == (1.1, "settled"), str(settles(polls)))
    polls = [(t, 900, -1, "", False, True) for t in steps(6)]
    check("settle: requests that never end (analytics) let go after 2 s of unchanged text",
          settles(polls) == (2.1, "busy"), str(settles(polls)))
    # a weak laptop: Steam's scripts held the probe 3.7 s; that pause is work, not quiet
    polls = [(0.1, 4220, -1, "", False, True), (0.2, 4220, -1, "", False, True), (3.9, 4220, -1, "", False, False)] \
        + [(round(3.9 + i * 0.1, 2), 4220 if i < 5 else 5700, -1, "", False, False) for i in range(1, 40)]
    t, why = settles(polls)
    check("settle: a poll the page held back is not a quiet page (the text after it is waited for)",
          why == "settled" and t >= 5.4, "%s at %s" % (why, t))
    polls = [(t, 600, 0, "", False, False) for t in steps(6)]
    check("settle: an empty mount node is not done (a page still to be filled)", settles(polls) == (None, ""), "")
    polls = [(t, 600, 50, "Loading...", False, False) for t in steps(6)]
    check("settle: a Loading... placeholder is not done", settles(polls) == (None, ""), "")
    polls = [(t, 0, -1, "", False, False) for t in steps(6)]
    check("settle: an empty body with nothing coming is let go at 3 s", settles(polls) == (3.0, "empty"), "")
    polls = [(t, 0, 0, "", False, False) for t in steps(6)]
    check("settle: an empty body with an empty #app waits (a timer fills it)", settles(polls) == (None, ""), "")
    polls = [(t, 40, -1, "", False, False) for t in steps(6)]
    check("settle: a 403 page that does not change is let go after a second",
          settles(polls, status=403) == (1.1, "settled"), str(settles(polls, status=403)))
    polls = [(t, 0, -1, "", False, False) for t in steps(6)]
    check("settle: an empty 403 is let go 1.5 s after it is seen, not after 12 (g2, amazon)",
          settles(polls, status=403) == (1.6, "error-page"), str(settles(polls, status=403)))
    polls = [(t, 0, -1, "", True, False) for t in steps(6)]
    check("settle: a challenge still running is not an error page to let go of",
          settles(polls, status=403)[1] != "error-page", str(settles(polls, status=403)))

    # ------------------------------------------------ one session for every engine
    old_cache = os.environ.get("READ_PAGE_CACHE")
    os.environ["READ_PAGE_CACHE"] = os.path.join(tmp, "sess")
    try:
        u24 = "https://app.example.com/a"
        exp = int(time.time()) + 600
        mod23.save_cookies(u24, {"sid": {"v": "abc", "d": "example.com", "e": exp, "p": "/",
                                         "s": True, "h": "app.example.com"},
                                 "hostonly": {"v": "h", "d": "", "e": 0, "p": "/", "s": False,
                                              "h": "app.example.com"}}, set_from=u24)
        pwc = {c["name"]: c for c in mod23.pw_cookies(u24)}
        check("browser tier gets the jar: a Domain cookie goes in as domain",
              pwc.get("sid", {}).get("domain") == ".example.com", str(pwc.get("sid")))
        check("browser tier gets the jar: a host-only cookie goes in as url",
              pwc.get("hostonly", {}).get("url", "").startswith("https://app.example.com/"),
              str(pwc.get("hostonly")))
        check("browser tier gets the jar: Secure survives the trip",
              pwc.get("sid", {}).get("secure") is True, "")

        class FakeCtx:
            def cookies(self):
                return [{"name": "js_session", "value": "x1", "domain": "app.example.com",
                         "path": "/", "expires": int(time.time()) + 300, "secure": False},
                        {"name": "gone", "value": "y", "domain": ".example.com", "path": "/",
                         "expires": int(time.time()) - 300, "secure": False},
                        # a session cookie a script set: Playwright gives it `expires: -1`, which read as
                        # "already expired", so a step a browser passes with one never reached the HTTP tier
                        {"name": "step_session", "value": "z", "domain": "app.example.com", "path": "/",
                         "expires": -1, "secure": False}]

        n24 = mod23.save_browser_cookies(FakeCtx(), u24)
        got24 = mod23.cookies_for_url(u24)
        check("browser tier: what JS set is stored for the next run",
              n24 >= 1 and (got24.get("js_session") or {}).get("v") == "x1", str(sorted(got24)))
        check("browser tier: an expired cookie is not stored", "gone" not in got24,
              str(sorted(got24)))
        check("browser tier: a session cookie a script set (expires -1) is stored, as the HTTP tier's is",
              (got24.get("step_session") or {}).get("v") == "z" and got24["step_session"].get("e") == 0,
              str(got24.get("step_session")))

        seen24 = {}
        real_run24 = mod23.run

        def fake_run24(cmd, timeout=120, **kw):
            seen24["cmd"] = cmd
            return 1, b"", b""

        caps24 = mod23.caps()
        caps24["cli"]["yt-dlp"] = "yt-dlp"     # the runner's machine may not have it installed
        mod23.run = fake_run24
        try:
            mod23.video_text("https://app.example.com/v", caps24, mkdtemp(prefix="rp-vid-"))
        finally:
            mod23.run = real_run24
        cmd24 = seen24.get("cmd") or []
        check("video: yt-dlp is handed the session cookie file",
              "--cookies" in cmd24, " ".join(cmd24[:5]))
    finally:
        if old_cache is None:
            os.environ.pop("READ_PAGE_CACHE", None)
        else:
            os.environ["READ_PAGE_CACHE"] = old_cache

    # ------------------------------------------------ --screenshots that takes no picture says why
    # screens.capture returned [] when a step of the page failed - the answer had no screenshots and no word of it
    # (CI's browser job once printed "screens None" with nothing to go on). A fake browser breaks one step at a time.
    _, _, mods = inproc(["--caps"])

    class ShotPage:
        """A page as screens.capture drives it: it answers the scripts, and `breaks` names the step that raises."""
        def __init__(self, breaks="", at=0, height=2000):
            self.breaks, self.at, self.height, self.shots = breaks, at, height, 0

        def hit(self, step):
            if self.breaks == step:
                raise RuntimeError("Page.%s: Target page, context or browser has been closed\nCall log: ..." % step)

        def add_style_tag(self, content=""):
            self.hit("add_style_tag")

        def wait_for_timeout(self, ms):
            pass

        def evaluate(self, js, arg=None):
            sc = mods.screens
            if js == sc.SCROLLER_JS:
                self.hit("evaluate")
                return ["", self.height]
            if js == sc.STATE_JS:
                return [0, 1000.0, "loaded"]
            if js == sc.SCROLL_JS:
                return arg[1]
            if js == "() => innerHeight":
                return 784
            return 0

        def screenshot(self, type="png", quality=None):
            self.shots += 1
            if self.breaks == "screenshot" and self.shots > self.at:
                raise RuntimeError("Page.screenshot: Timeout 30000ms exceeded.\nCall log: ...")
            return b"\x89PNG fake screen %d" % self.shots

    def shots_of(page, **kw):
        """screens.capture on the fake page: (entries, needed, taken, why) - why None where the old code gave no fourth."""
        wd = mkdtemp(prefix="shots-", dir=tmp)
        try:
            got = mods.screens.capture(page, wd, kw.pop("want", 2), **kw)
        except Exception as e:                                     # noqa: BLE001
            return [], 0, 0, "raised %s" % e
        return got if len(got) > 3 else got + (None,)

    old_skip = os.environ.get("READ_PAGE_SKIP")
    os.environ["READ_PAGE_SKIP"] = "glue"                          # one screen a picture: no Pillow needed
    try:
        e0, n0, t0, why0 = shots_of(ShotPage())
        check("--screenshots: a page that takes its screens says nothing is wrong",
              (len(e0), n0, t0, why0) == (2, 3, 2, ""), str((len(e0), n0, t0, why0)))
        e1, _n1, t1, why1 = shots_of(ShotPage("add_style_tag"))
        check("--screenshots: a page that refuses the setup gives no picture, and says which step and what it said",
              not e1 and t1 == 0 and isinstance(why1, str) and "adding the style" in why1
              and "RuntimeError" in why1 and "has been closed" in why1 and "Call log" not in why1, repr(why1))
        e2, _n2, t2, why2 = shots_of(ShotPage("screenshot"))
        check("--screenshots: a first screen that cannot be captured gives no picture, and says so",
              not e2 and t2 == 0 and isinstance(why2, str) and "screen 1" in why2 and "capturing" in why2
              and "Timeout 30000ms" in why2, repr(why2))
        e3, n3, t3, why3 = shots_of(ShotPage("screenshot", at=1))
        check("--screenshots: a later screen that fails keeps the first one, and says where it stopped",
              len(e3) == 1 and t3 == 1 and n3 == 3 and isinstance(why3, str) and "screen 2" in why3, repr((len(e3), why3)))
        e4, _n4, t4, why4 = shots_of(ShotPage(), seconds_left=lambda: 0.0)
        check("--screenshots: the read's deadline that ends the loop is no failure",
              len(e4) == 1 and t4 == 1 and why4 == "", repr((len(e4), why4)))

        # the answer carries it: the signal in the manifest, the row in the header, the budget's word
        wd5 = mkdtemp(prefix="shots-", dir=tmp)

        def applied(entries, needed, why):
            """A manifest after apply_shots, and its answer's header (the old apply_shots took no reason)."""
            man = {"files": {}, "signals": {}, "status": "ok"}
            try:
                mods.apply_shots(man, wd5, entries, needed, why)
            except TypeError as e:
                man["signals"]["apply_shots"] = str(e)
            return man, "\n".join(mods.answer.header(man, "content.md", 1, 10))

        got5 = mods.capture_shots(ShotPage("screenshot"), wd5, 2)
        why5 = got5[2] if len(got5) > 2 else None
        man5, head5 = applied(got5[0], got5[1], why5)
        check("--screenshots: apply_shots puts the reason into signals.screenshots_failed",
              isinstance(why5, str) and man5["signals"].get("screenshots_failed") == why5 and "screenshots" not in man5,
              str(man5["signals"]))
        check("--screenshots: the answer's header says no screenshot was taken, and why",
              isinstance(why5, str) and "screenshots: none taken - %s" % why5 in head5, head5.replace("\n", " | ")[:300])
        row5 = [r for r in mods.budget.steps() if r["step"] == "screens"][-1:]
        check("--screenshots: the budget records the failed capture as a failure, not as ok or a deadline",
              bool(row5) and row5[0]["end"] == "fail" and "capturing" in row5[0].get("note", ""), str(row5))
        man6, head6 = applied([{"file": "shots/01.png", "width": 1280, "height": 784, "bytes": 10, "format": "png",
                                "screens": [1]}], 3, "screen 2, capturing: RuntimeError: boom")
        check("--screenshots: a page that stopped after some screens says so beside them",
              man6["signals"].get("screens_needed") == 3 and "screenshots: stopped early - screen 2" in head6,
              head6.replace("\n", " | ")[:300])
        man8, head8 = applied([{"file": "shots/01.png", "width": 1280, "height": 1568, "bytes": 10, "format": "png",
                                "screens": [1, 2]}], 9, "")
        man8["dir"] = wd5
        head8 = "\n".join(mods.answer.header(man8, "content.md", 1, 10))
        check("--screenshots: the files row says how many of the page's screens the pictures hold",
              "shots/ 1 - 2 of the page's 9 screens" in head8, head8.replace("\n", " | ")[:300])
        man7, head7 = applied([], 0, "")
        check("--screenshots: nothing asked, nothing failed, no signal and no row",
              "screenshots_failed" not in man7["signals"] and "screenshots:" not in head7, head7.replace("\n", " | ")[:200])
    finally:
        if old_skip is None:
            os.environ.pop("READ_PAGE_SKIP", None)
        else:
            os.environ["READ_PAGE_SKIP"] = old_skip

    # ------------------------------------------------ a read's defuddle worker has ended when the read has
    # A read starts a defuddle worker (ddworker.py) unless the address names a PDF, a document or a video, and kills it
    # at its end. close() killed it and returned: the thread that reads the worker's answers stayed blocked on the
    # pipe, and woke - as the killed process's end closed it - into the interpreter's finalization. On Windows that
    # was an access violation after the whole answer (Python 3.13.2, a local text file's read with the cache kept and
    # no debug log: 18 or 19 in 20 on one CPU). The worker is a Python child here (ddworker.JS patched): no node needed.
    wdir = mkdtemp(prefix="worker-", dir=tmp)
    fake = os.path.join(wdir, "fake_worker.py")
    with open(fake, "w", encoding="utf-8") as f:
        f.write("import sys, time\nsys.stdout.write('{\"ready\": true}\\n')\nsys.stdout.flush()\ntime.sleep(60)\n")
    dd, js = mods.ddworker, mods.ddworker.JS
    dd.JS = fake
    try:
        w = dd.Worker(sys.executable, "unused")
        ready = w.ready.wait(20)
        w.close()
        reading = [t for t in threading.enumerate() if getattr(t, "_target", None) == w._read]
        check("worker: close() returns once its process has ended and no thread reads its pipe",
              ready and w.p.poll() is not None and not reading,
              "ready %s, the process %s, %d thread(s) still reading" % (
                  ready, "ended" if w.p.poll() is not None else "running", len(reading)))
    finally:
        dd.JS = js
    # Whole reads, where a worker starts: whether a thread left in the pipe crashes the exit is the interpreter's (a
    # freed thread state read again: 3.13.2 crashed, 3.13.18 never did), so they run on this suite's own Python, the
    # skill's environment skipped
    cli = mods.which("defuddle")
    if cli and mods.ddworker.locate(cli, mods.which("node"))[0]:
        src = os.path.join(wdir, "lines.txt")
        with open(src, "w", encoding="utf-8", newline="\n") as f:
            f.write("".join("line %03d: %s\n" % (i, "A local text file, read to its end. " * 3) for i in range(1, 301)))
        codes = [run([src], env={"READ_PAGE_SKIP": "browser,env",             # each a first read: a cache of its own
                                 "READ_PAGE_CACHE": os.path.join(wdir, "read-%d" % i)})[1] for i in range(READ_ENDS)]
        bad = ["%#x" % (c & 0xFFFFFFFF) for c in codes if c]
        check("worker: %d reads of a local text file in a row all exit 0" % READ_ENDS, not bad,
              ("exit codes: %s" % ", ".join(bad) if bad else "") + " (Python %d.%d.%d)" % sys.version_info[:3])
    else:
        print("SKIP reads in a row that start a defuddle worker (no defuddle with node found)")

    # ------------------------------------------------ no thread of a read's helper process outlives its end
    # The same hazard as the worker's end above, a thread still in a pipe. The defuddle worker's close() closed its
    # stdin first, and a thread still writing a page into a full pipe - a worker that does not read, busy with an
    # earlier page - holds that stdin: close() waited behind it
    # for as long as node did not read, past the read's deadline. A layout model process's close() and kill() waited
    # for the process, not for the thread that reads its answers, which could still be in the pipe at the exit.
    dd.JS = fake                                   # a worker that never reads its stdin
    try:
        w = dd.Worker(sys.executable, "unused")
        w.ready.wait(20)
        w.submit("x" * (8 << 20))                  # 8 MB: its writer blocks on the full pipe
        time.sleep(0.5)
        closed = threading.Event()
        threading.Thread(target=lambda: (w.close(), closed.set()), daemon=True).start()
        back = closed.wait(10)
        if not back:
            w.p.kill()                             # the close() that waits behind the writer: let it go
            closed.wait(10)
        stuck = [t for t in [w.reader] + w.writers if t.is_alive()]
        check("worker: close() does not wait behind a writer blocked on a full pipe",
              back and w.p.poll() is not None and not stuck,
              "close() %s, %d thread(s) still in its pipes" % ("returned" if back else "still waiting after 10 s",
                                                               len(stuck)))
    finally:
        dd.JS = js
    # a model process that holds its answers' pipe open a while after it ends (a child of its own has it), as a
    # process whose last answers are still on their way does: the thread that reads them is in the pipe then
    fake_t = os.path.join(wdir, "fake_tables.py")
    with open(fake_t, "w", encoding="utf-8") as f:
        f.write("import subprocess, sys\n"
                "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(0.6)'], stdin=subprocess.DEVNULL,\n"
                "                 stdout=sys.stdout, stderr=subprocess.DEVNULL)\n"
                "sys.stdout.write('{\"hello\": 1}\\n')\nsys.stdout.flush()\nsys.stdin.read()\n")
    tc = mods.tables_command
    mods.tables_command = lambda threads=0: [sys.executable, "-B", fake_t]
    try:
        for how in ("close", "kill"):
            tw = mods.TablesWorker()
            said, end = {}, time.time() + 20       # its first line: its own child holds the pipe now
            while not said and time.time() < end:
                try:
                    a = tw.q.get(timeout=max(0.1, end - time.time()))
                except mods.queue.Empty:
                    break
                said = a if a.get("_w") is tw else {}      # (the queue is the read's: an earlier one's end too)
            getattr(tw, how)()
            pumping = [t for t in threading.enumerate() if getattr(t, "_target", None) == tw._pump]
            check("tables: %s() returns once the thread reading the process's answers has read their end" % how,
                  said.get("hello") == 1 and tw.p.poll() is not None and not pumping,
                  "said %s, the process %s, %d thread(s) still reading" % (
                      said.get("hello"), "ended" if tw.p.poll() is not None else "running", len(pumping)))
    finally:
        mods.tables_command = tc

    # ------------------------------------------------ the debug log's run line asks no WMI
    # With READ_PAGE_DEBUG or READ_PAGE_DEBUG_DIR set, every read's run line named the machine through platform: on
    # Windows under Python 3.12 and newer four WMI queries (about 47 ms here) and a COM thread that stays to the exit.
    # In a process of its own, as a read is: platform's module caches its answers.
    probe = os.path.join(wdir, "environment.py")
    with open(probe, "w", encoding="utf-8") as f:
        f.write("import json, sys\nsys.path.insert(0, sys.argv[1])\ncalls = []\ntry:\n    import _wmi\n"
                "except ImportError:\n    _wmi = None\nelse:\n    real = _wmi.exec_query\n"
                "    _wmi.exec_query = lambda q: (calls.append(q), real(q))[1]\n"
                "import debuglog\nimport platform\ne = debuglog.environment()\nn = len(calls)\n"
                "print(json.dumps({'queries': n, 'os': e['os'], 'machine': e['machine'], "
                "'platform': platform.platform(), 'pmachine': platform.machine()}))\n")
    p = subprocess.run([sys.executable, "-B", "-X", "utf8", probe, os.path.join(SKILL, "scripts")],
                       capture_output=True, timeout=60)
    try:
        env_got = json.loads(p.stdout.decode("utf-8", "replace"))
    except ValueError:
        env_got = {"error": p.stderr.decode("utf-8", "replace")[-200:]}
    # its name of the system is platform's (on a Python before 3.12 platform calls Windows 11 "10": the build decides)
    same_os = (env_got.get("os") == env_got.get("platform") if os.name != "nt" or sys.version_info >= (3, 12)
               else "%d.%d.%d" % sys.getwindowsversion()[:3] in (env_got.get("os") or ""))
    check("debug log: the run line's machine is named with no WMI query, as platform names it",
          env_got.get("queries") == 0 and same_os and env_got.get("machine") == env_got.get("pmachine"), str(env_got))

    # ------------------------------------------------ a local text file starts no defuddle worker
    # A read started the worker - a node process - as it began, unless its address named a PDF, a document or a
    # video: a local .txt, .md, .csv or .json too, which is read as text and never extracted. A local HTML page keeps
    # it, and a text file that turns out to need it starts it when it does.
    starts = {}
    had = "defuddle" in mods.SKIP
    mods.SKIP.add("defuddle")                      # no node at all: the start is what is counted
    try:
        words = "Words of a local file on this machine, read as they stand in it. " * 6
        for ext, body in ((".txt", words + "\n"), (".md", "# Notes\n\n%s\n" % words),
                          (".csv", "name,note\n" + "".join("row %d,%s\n" % (k, words[:60]) for k in range(8))),
                          (".json", json.dumps({"note": words}) + "\n"),
                          (".html", "<html><body><article><h1>Page</h1><p>%s</p></article></body></html>" % words)):
            src = os.path.join(wdir, "local%s" % ext)
            with open(src, "w", encoding="utf-8", newline="\n") as f:
                f.write(body)
            calls = []
            rc8, man8, _ = inproc([src], patch={"defuddle_worker": lambda wait=True, c=calls: c.append(wait)})
            starts[ext] = (rc8, man8.get("status"), calls.count(False))
    finally:
        if not had:
            mods.SKIP.discard("defuddle")
    check("local files: a .txt, .md, .csv or .json starts no defuddle worker, an .html still does",
          all(v[0] == 0 for v in starts.values()) and starts[".html"][2] == 1
          and not any(starts[e][2] for e in (".txt", ".md", ".csv", ".json")),
          "; ".join("%s rc %s %s, %d start(s)" % (e, v[0], v[1], v[2]) for e, v in starts.items()))

    # ------------------------------------------------ nothing of the read starts after its end
    # A host that is down starts the readers and the archive at once. Once a reader had rescued the text the read
    # never waited for the archive: it ran on after main() returned, and when its lookup came back it fetched the
    # snapshot and extracted it - starting a new defuddle worker after main()'s finally had closed the read's.
    # The archive's lookup is held HELD s here; the reader is a stub, no network.
    held = 4.0
    routes9 = {"/down": (503, {"Content-Type": "text/html"}, b"<html><body>Service Unavailable</body></html>")}
    srv9, port9, _ = serve(routes9)
    base9 = "http://127.0.0.1:%d" % port9

    def cdx9(h):
        time.sleep(held)
        data = ("20200101000000 %s/down\n" % base9).encode()
        h.send_response(200)
        h.send_header("Content-Type", "text/plain")
        h.send_header("Content-Length", str(len(data)))
        h.end_headers()
        h.wfile.write(data)
    routes9["/cdx/search/cdx"] = cdx9
    routes9["/web/20200101000000id_/%s/down" % base9] = (200, {"Content-Type": "text/html; charset=utf-8"},
                                                          page(para(300, "archived"), "The archived copy"))
    spec9 = importlib.util.spec_from_file_location("rp_fix_409_%d" % time.time_ns(), SCRIPT)
    rp9 = importlib.util.module_from_spec(spec9)
    spec9.loader.exec_module(rp9)
    rp9.WAYBACK_URL = base9
    rp9.READER_CALLS["jina"] = lambda url, key, seconds, refresh, got: (
        time.sleep(0.3), ("# Rescued\n\n" + "A rescued paragraph of the page, words enough for a text. " * 60, 200, ""))[1]
    rp9.READER_CALLS["defuddle.md"] = lambda *a: ("", 0, "no text")
    before9 = set(threading.enumerate())
    old_pub = os.environ.get("READ_PAGE_TEST_PUBLIC_HOST")
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = "127.0.0.1"         # the host is public for the read: its tiers run
    had_browser = "browser" in rp9.SKIP
    rp9.SKIP.add("browser")                        # no browser: the read ends as soon as the reader has rescued it
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc9 = rp9.main([base9 + "/down", "--allow-external", "--refresh", "--json"])
    finally:
        if not had_browser:
            rp9.SKIP.discard("browser")
        if old_pub is None:
            os.environ.pop("READ_PAGE_TEST_PUBLIC_HOST", None)
        else:
            os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = old_pub
    tiers9 = [t for t in set(threading.enumerate()) - before9
              if getattr(getattr(t, "_target", None), "__qualname__", "") == "Background._run"]
    for t in tiers9:
        t.join(held + 15)
    started9 = rp9._DD.get("spawn") is not None or rp9._DD.get("worker") is not None
    check("down host: the archive the read did not wait for starts no defuddle worker after it, and stops",
          rc9 == 0 and bool(tiers9) and not started9 and not any(t.is_alive() for t in tiers9),
          "rc %s, %d tier(s) left at the end, a worker started after it: %s" % (rc9, len(tiers9), started9))
    rp9.defuddle_close()                           # whatever was started after the end goes now
    srv9.shutdown()
    # ... and every public service the read asked is in chain.tried. SKILL.md sends an agent there
    # for who got the address, and it named the reader whose text the read weighed and nobody else: a reader
    # asked before it (no text, a wall, a timeout) had the address too, and so had the archive a down host starts
    # beside the readers, which the read never waits for once a reader has the text. Both are stubs here; the
    # archive's lookup is held, so it is still asking as the read ends.
    asked10 = []
    routes10 = {"/down": (503, {"Content-Type": "text/html"}, b"<html><body>Service Unavailable</body></html>")}
    srv10, port10, _ = serve(routes10)
    base10 = "http://127.0.0.1:%d" % port10

    def cdx10(h):
        asked10.append("archive")
        time.sleep(2.0)
        h.send_response(200)
        h.send_header("Content-Type", "text/plain")
        h.send_header("Content-Length", "0")
        h.end_headers()
    routes10["/cdx/search/cdx"] = cdx10
    spec10 = importlib.util.spec_from_file_location("rp_fix_448_%d" % time.time_ns(), SCRIPT)
    rp10 = importlib.util.module_from_spec(spec10)
    spec10.loader.exec_module(rp10)
    rp10.WAYBACK_URL = base10
    rp10.READER_CALLS["jina"] = lambda *a: (asked10.append("jina"), ("", 0, "returned too little"))[1]
    rp10.READER_CALLS["defuddle.md"] = lambda *a: (asked10.append("defuddle.md"), (
        "# Rescued\n\n" + "A rescued paragraph of the page, words enough for a text. " * 60, 200, ""))[1]
    before10 = set(threading.enumerate())
    old_pub = os.environ.get("READ_PAGE_TEST_PUBLIC_HOST")
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = "127.0.0.1"         # the host is public for the read: its tiers run
    had_browser = "browser" in rp10.SKIP
    rp10.SKIP.add("browser")
    out10 = io.StringIO()
    try:
        with contextlib.redirect_stdout(out10):
            rc10 = rp10.main([base10 + "/down", "--allow-external", "--refresh", "--json"])
    finally:
        if not had_browser:
            rp10.SKIP.discard("browser")
        if old_pub is None:
            os.environ.pop("READ_PAGE_TEST_PUBLIC_HOST", None)
        else:
            os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = old_pub
    late10 = getattr(rp10, "asking", lambda name: None)("reader:jina")      # the read has ended, its manifest written
    for t in [t for t in set(threading.enumerate()) - before10
              if getattr(getattr(t, "_target", None), "__qualname__", "") == "Background._run"]:
        t.join(20)
    try:
        tried10 = (json.loads(out10.getvalue()).get("chain") or {}).get("tried") or []
    except ValueError:
        tried10 = []
    try:
        folder10 = page_folder(os.environ["READ_PAGE_CACHE"], base10 + "/down")
        with open(os.path.join(folder10, "manifest.json"), encoding="utf-8") as fh10:
            disk10 = (json.load(fh10).get("chain") or {}).get("tried") or []
    except (OSError, ValueError):
        disk10 = []
    served10 = [t for t in tried10 if t.startswith(("reader:", "archive:"))]
    check("a reader asked before the one whose text the read used is in chain.tried, `reader:NAME:failed`, each "
          "service one entry in the order asked",
          rc10 == 0 and asked10.count("jina") == 1
          and served10 == ["reader:jina:failed", "reader:defuddle.md", "archive:wayback:unused"],
          "rc %s, asked %s, tried %s" % (rc10, asked10, tried10))
    check("... and the archive a down host started, which the read did not wait for (`archive:wayback:unused`), "
          "in the folder's manifest.json as in the answer's", "archive" in asked10 and "archive:wayback:unused" in tried10
          and [t for t in disk10 if t.startswith(("reader:", "archive:"))]
          == [t for t in tried10 if t.startswith(("reader:", "archive:"))], "asked %s, tried %s, on disk %s" % (
              asked10, tried10, disk10))
    check("... each service once, and nobody is asked once the manifest is written: a tier still running stops",
          sum(1 for t in tried10 if t.startswith("reader:defuddle.md")) == 1
          and sum(1 for t in tried10 if t.startswith("archive:")) == 1 and late10 is False,
          "tried %s, an ask after the end: %r" % (tried10, late10))
    # the forms, one a service: readers that all failed stood joined in one entry (`reader:jina/defuddle.md`), a
    # failed one beside a winner was "unused" and came after it, a site API's failure is `api:x:failed` - three ways
    # to say "asked, gave nothing". `:failed` is that; `:unused` an answer the read did not weigh
    forms10 = []
    if hasattr(rp10, "answered"):
        for gave, wrote in (((False, False), ["reader:jina/defuddle.md"]), ((False, True), ["reader:defuddle.md"]),
                            ((False, True), []), ((None, None), [])):
            rp10.read_begins()
            for name, g in zip(("reader:jina", "reader:defuddle.md"), gave):
                rp10.asking(name)
                if g is not None:
                    rp10.answered(name, g)
            man = {"chain": {"tried": ["http:urllib"] + wrote + ["blocks:+1"]}}
            rp10.asked_into(man)
            rp10.asked_into(man)                   # at store_cache and at finish: the second changes nothing
            forms10.append(man["chain"]["tried"])
    check("... readers that all failed are `reader:A:failed`, `reader:B:failed` where the joined entry stood; a "
          "failed one stands before the one that gave the text; a tier the read did not weigh is `:failed` or "
          "`:unused` at the end, one still asking `:unused`; written twice, the same",
          forms10 == [["http:urllib", "reader:jina:failed", "reader:defuddle.md:failed", "blocks:+1"],
                      ["http:urllib", "reader:jina:failed", "reader:defuddle.md", "blocks:+1"],
                      ["http:urllib", "blocks:+1", "reader:jina:failed", "reader:defuddle.md:unused"],
                      ["http:urllib", "blocks:+1", "reader:jina:unused", "reader:defuddle.md:unused"]], str(forms10))
    rp10.defuddle_close()
    srv10.shutdown()
    # ... and no worker starts in the gap between a tier's look at the read's end and its spawn: a tier that passed
    # read_over() just before the read ended, and set the spawn after defuddle_close() had looked at it, started a
    # worker nobody closed (a gap a few bytecodes wide). The read's end runs here inside
    # that gap every time; the worker is a stand-in that says whether it was closed
    specd = importlib.util.spec_from_file_location("rp_fix_409d_%d" % time.time_ns(), SCRIPT)
    rpd = importlib.util.module_from_spec(specd)
    specd.loader.exec_module(rpd)
    made_d, ender_d = [], []

    class StandInWorker:
        def __init__(self, node, dist, popen_kw, on_start=None):
            self.p, self.closed = object(), False
            made_d.append(self)

        def close(self):
            self.closed = True
    rpd.ddworker = types.SimpleNamespace(locate=lambda dist, node: ("dist", "node"), Worker=StandInWorker)
    rpd.SKIP.discard("defuddle")
    over_d = rpd.read_over

    def racing_d():
        on = over_d()                              # the read is on: the tier goes on to its spawn ...
        t = threading.Thread(target=lambda: (rpd._OVER.set(), rpd.defuddle_close()), daemon=True)
        t.start()                                  # ... and the read ends in between, as main()'s finally ends it
        t.join(1.0)
        ender_d.append(t)
        return on
    rpd.read_over = racing_d
    rpd._OVER.clear()
    try:
        rpd.defuddle_worker(wait=True)
    finally:
        rpd.read_over = over_d
    for t in ender_d:
        t.join(35)
    check("defuddle: a tier that looks at the read's end just before it ends, and spawns after defuddle_close() looked, "
          "leaves no worker open",
          len(made_d) <= 1 and all(w.closed for w in made_d) and rpd._DD["worker"] is None and rpd._DD["spawn"] is None
          and not any(t.is_alive() for t in ender_d),
          "%d worker(s) made, closed: %s; left: %s" % (len(made_d), [w.closed for w in made_d], rpd._DD))
    rpd.defuddle_close()

    # Worker.close()'s stdin.close() had no bound: a writer blocked on a full pipe holds the stdin, and when the pipe
    # outlives the process the kill reached - a launcher between the read and node, a shim the kill ends alone - it
    # never let go. The launcher here leaves a child that holds both pipes and reads nothing.
    launcher = os.path.join(wdir, "launcher.py")
    with open(launcher, "w", encoding="utf-8") as f:
        f.write("import json, subprocess, sys, time\n"
                "g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'], stdin=sys.stdin, "
                "stdout=sys.stdout, stderr=subprocess.DEVNULL)\n"
                "open(sys.argv[1], 'w').write(str(g.pid))\n"
                "sys.stdout.write(json.dumps({'ready': True}) + '\\n')\nsys.stdout.flush()\ntime.sleep(60)\n")
    pidfile = os.path.join(wdir, "launcher-child.pid")
    dd.JS = launcher
    try:
        w = dd.Worker(sys.executable, pidfile)
        w.ready.wait(20)
        w.submit("x" * (8 << 20))                  # its writer blocks: nobody reads the stdin
        time.sleep(0.5)
        closed, t0 = threading.Event(), time.time()
        threading.Thread(target=lambda: (w.close(), closed.set()), daemon=True).start()
        back = closed.wait(12)
        took = time.time() - t0
    finally:
        dd.JS = js
        try:
            with open(pidfile, encoding="utf-8") as f:
                kid = int(f.read().strip() or 0)
        except (OSError, ValueError):
            kid = 0
        if kid:
            try:
                os.kill(kid, 9)                        # the launcher's child: the pipes close, the threads end
            except OSError:
                pass
    closed.wait(10)
    check("worker: close() returns within its bounds when the pipe outlives the process it killed",
          back and took < 10, "close() %s after %.1f s" % ("returned" if back else "still waiting", took))

    # ------------------------------------------------ an old curl_cffi's streamed request holds no read
    # curl_cffi's stream request before 0.15 hands the transfer to its session's pool, then adds a callback to it; when
    # the transfer had ended by then, the callback ran at once in the read's thread and waited there for what that
    # thread sets afterwards - for good (1 in 45 runs of tests/sources.py under CI's Python 3.9,
    # whose newest curl_cffi is 0.13). Here every transfer ends inside the pool's submit(): the race, every time.
    gate11 = getattr(mods, "older_than", None)
    floor11 = getattr(mods, "CFFI_STREAMS_FROM", (0, 15))
    check("curl_cffi: 0.12, 0.13 and 0.14 are older than the first whose stream request has no race, 0.15 and "
          "an unknown one are not", gate11 is not None and floor11 == (0, 15)
          and [gate11(v, floor11) for v in ("0.12.0", "0.13.0", "0.14.0", "0.15.0", "0.17.0", "")]
          == [True, True, True, False, False, False], str(floor11))
    # ... the version it reads is the metadata's beside the package `import curl_cffi` loads - a .dist-info's name, an
    # .egg-info's (a setup.py install), the Version in the PKG-INFO of one whose name has none (`pip install -e`) -, the
    # lower of two (a stale one an interrupted upgrade left; a folder lists them in its file system's order, NTFS
    # sorted and ext4 by its hash), whatever the order; and a curl_cffi whose version none of that tells is passed over
    # too, saying so (an .egg-info gave "" and was used, the first name listed decided)
    dv11, gate_of11 = getattr(mods, "dist_version", None), getattr(mods, "cffi_gate", None)
    two11 = {"curl_cffi-0.13.0.dist-info": None, "curl_cffi-0.15.1.dist-info": None}
    cases11 = [("an .egg-info, 0.13.0", {"curl_cffi-0.13.0-py3.9.egg-info": None}, False, "0.13.0"),
               ("a source tree's .egg-info, 0.14.2 in its PKG-INFO", {"curl_cffi.egg-info": "0.14.2"}, False, "0.14.2"),
               ("0.13.0 and 0.15.1, listed in order", two11, False, "0.13.0"),
               ("0.13.0 and 0.15.1, listed the other way", two11, True, "0.13.0"),
               ("no metadata", {}, False, ""),
               ("0.17.0", {"curl_cffi-0.17.0.dist-info": None}, False, "0.17.0")]
    dists11 = {}
    for label11, metas11, rev11, _want in cases11:
        base11 = mkdtemp(prefix="rp-distv-")
        os.makedirs(os.path.join(base11, "curl_cffi"))
        with open(os.path.join(base11, "curl_cffi", "__init__.py"), "w", encoding="utf-8") as fh:
            fh.write('__version__ = "0.13.0"\n')
        for meta11, inside11 in metas11.items():
            os.makedirs(os.path.join(base11, meta11))
            if inside11:
                with open(os.path.join(base11, meta11, "PKG-INFO"), "w", encoding="utf-8") as fh:
                    fh.write("Metadata-Version: 2.1\nName: curl_cffi\nVersion: %s\n" % inside11)
        listdir11 = os.listdir
        if rev11:
            os.listdir = lambda p=".": sorted(listdir11(p), reverse=True)
        sys.path.insert(0, base11)
        saved11 = sys.modules.pop("curl_cffi", None)
        importlib.invalidate_caches()
        try:
            dists11[label11] = (dv11("curl_cffi") if dv11 else None, gate_of11() if gate_of11 else None)
        finally:
            os.listdir = listdir11
            sys.path.remove(base11)
            sys.modules.pop("curl_cffi", None)
            if saved11 is not None:
                sys.modules["curl_cffi"] = saved11
            importlib.invalidate_caches()
            shutil.rmtree(base11, ignore_errors=True)
    check("curl_cffi: its version is the metadata's beside it - an .egg-info's too, the lower of two whatever the order "
          "they are listed in - and one whose version nothing tells is passed over, saying so",
          all(dists11[k][0] == want and dists11[k][1] is not None and dists11[k][1][0] is (want == "0.17.0")
              for k, _m, _r, want in cases11) and "unknown" in str(dists11["no metadata"][1]),
          "; ".join("%s: %r" % (k, dists11.get(k)) for k, _m, _r, _w in cases11))
    # a page that refused the HTTP step, read without the passed-over curl_cffi: the answer's two gap lines name it,
    # with --setup, ahead of a paid reader; with no curl_cffi passed over the paid reader stays
    c11 = json.loads(json.dumps(mods.caps()))
    c11["libs"]["curl_cffi"], c11["passed"] = False, {"curl_cffi": "0.13.0"}
    c11["keys"] = {k: False for k in c11.get("keys") or {}}
    _m11, im11 = mods.gaps(c11, {"blocked": True})
    c11b = dict(c11, passed={})
    c11b["libs"] = dict(c11["libs"], curl_cffi=True)
    _m11b, im11b = mods.gaps(c11b, {"blocked": True})
    first11 = sorted(im11, key=lambda i: not i.get("recommended"))[:1]
    check("curl_cffi passed over and a page refused the HTTP step: improve names it first, with --setup's fix",
              bool(first11) and first11[0]["what"] == "http-client"
          and "0.13.0 passed over" in first11[0].get("gain", "") and "blocked-pages" in [i["what"] for i in im11]
          and [i["what"] for i in im11b][:1] == ["blocked-pages"],
          "%s | without: %s" % ([i["what"] for i in im11], [i["what"] for i in im11b]))
    try:
        import concurrent.futures
        import curl_cffi.requests.session as cffi_session
    except ImportError:
        cffi_session = None
    if cffi_session is None:
        print("SKIP %-58s %s" % ("curl_cffi: a read's HTTP step under the race", "no curl_cffi"))
    else:
        body11 = page(para(400), "At once")
        srv11, port11, _ = serve({"/at-once": (200, {"Content-Type": "text/html; charset=utf-8"}, body11)})

        class AtOnce:
            def __init__(self, *a, **k):
                pass

            def submit(self, fn, *a, **k):
                f = concurrent.futures.Future()
                f.set_running_or_notify_cancel()
                try:
                    f.set_result(fn(*a, **k))
                except BaseException as e:
                    f.set_exception(e)
                return f

            def shutdown(self, *a, **k):
                pass
        ver11 = mods.dist_version("curl_cffi") if hasattr(mods, "dist_version") else ""
        old11 = bool(gate11 and gate11(ver11, floor11))
        # the race can be only where the session has a pool; from 0.17.1 on the read's own thread drives the transfer
        old_tpe, old_caps = getattr(cffi_session, "ThreadPoolExecutor", None), mods._CAPS_RUN.get("c")
        old_pub = os.environ.get("READ_PAGE_TEST_PUBLIC_HOST")
        os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = "127.0.0.1"       # a public host: the curl_cffi step is taken
        got11 = {}
        try:
            caps11 = mods._CAPS_RUN["c"] = mods.caps(fresh=True)
            if old_tpe is not None:
                cffi_session.ThreadPoolExecutor = AtOnce

            def get11():
                got11.update(mods._fetch_once("http://127.0.0.1:%d/at-once" % port11, workdir=tmp))
            t11 = threading.Thread(target=get11, daemon=True)
            t11.start()
            t11.join(30)
        finally:
            if old_tpe is not None:
                cffi_session.ThreadPoolExecutor = old_tpe
            mods._CAPS_RUN["c"] = old_caps
            if old_pub is None:
                os.environ.pop("READ_PAGE_TEST_PUBLIC_HOST", None)
            else:
                os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = old_pub
            srv11.shutdown()
        body = got11.get("body") or b""
        if not body and got11.get("path"):
            with open(got11["path"], "rb") as f:
                body = f.read()
        engine11 = got11.get("engine") or ""
        check("curl_cffi %s: a read's HTTP step comes back with the page%s - %s" % (
                  ver11 or "?", " when every transfer ends before its callback is added" if old_tpe is not None else
                  ", its session with no pool to race in", "curl_cffi passed over" if old11 else "curl_cffi's own"),
              not t11.is_alive() and body == body11
              and engine11 == ("http:curl" if old11 else "http:curl_cffi"),
              "%s, %s, %d of %d bytes" % ("came back" if not t11.is_alive() else "still waiting after 30 s",
                                          engine11 or "no engine", len(body), len(body11)))
        row11 = next((r for r in mods.setup_rows(caps11) if r[0] == "curl_cffi"), None)
        check("curl_cffi %s: --caps and --setup's report say %s" % (
                  ver11 or "?", "it is passed over and why" if old11 else "it is used"),
              row11 is not None and (row11[1] is False and "passed over" in row11[3] and "0.15" in row11[3]
                                     if old11 else row11[1] is True and "passed over" not in row11[3]),
              str(row11 and row11[3])[:100])

    # ------------------------------------------------ a test hook's value fails no read
    # READ_PAGE_TEST_STACKS_AFTER is main()'s first line; faulthandler raised OverflowError for a time it cannot hold
    # (inf, 1e10; 4 294 968 s or more on Windows), and every read ended as an internal error that blamed the page.
    import faulthandler
    raised410 = []
    old410 = os.environ.get("READ_PAGE_TEST_STACKS_AFTER")
    try:
        for v in ("inf", "1e10", "4294968", "nan", "-1", "soon"):
            os.environ["READ_PAGE_TEST_STACKS_AFTER"] = v
            try:
                mods.stacks_later()
            except Exception as e:                     # noqa: BLE001
                raised410.append("%s: %s" % (v, type(e).__name__))
            finally:
                faulthandler.cancel_dump_traceback_later()
    finally:
        if old410 is None:
            os.environ.pop("READ_PAGE_TEST_STACKS_AFTER", None)
        else:
            os.environ["READ_PAGE_TEST_STACKS_AFTER"] = old410
    check("READ_PAGE_TEST_STACKS_AFTER: a time faulthandler cannot hold (inf, 1e10, 49.7 days) fails no read",
          not raised410, ", ".join(raised410) or "none raised")

    shutil.rmtree(tmp, ignore_errors=True)
    print("\n%d ok, %d failed" % (ok, failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
