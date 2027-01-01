"""Security (the browser's own checks are in browser_live.py; its proxy,
netguard, is checked here with a SOCKS5 client of our own). No network.

    python -X utf8 tests/security.py

127.0.0.1 is public in test mode (READ_PAGE_TEST_PUBLIC_HOST), 127.0.0.2 is the private target
nothing may reach from a public page, and a temporary file stands in for the reader's own disk.
A marker that shows up anywhere a run leaves text - the answer, content.md, page.md, raw files,
img/ - is a leak.
"""
import importlib.util
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import advsrv                                                # noqa: E402
from harness import PRIVATE, PUBLIC, SCRIPT, Checks, cache_in, run_read, serve, info_path, mkdtemp, reader_keys   # noqa: E402

check = Checks()
SECRET, LOCAL = b"INTERNAL-SECRET-MARKER", b"LOCAL-FILE-MARKER"


def module():
    """A fresh in-process readpage with the test switch on, a read's 55 s before it: the clock is the process's, and a
    fetch after an earlier read's has run out (a slow machine) says so and keeps nothing."""
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    spec = importlib.util.spec_from_file_location("rp_sec_%d" % len(sys.modules), SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.budget.start()
    return mod


def leaked(r, marker):
    """True when the marker is anywhere the run left text."""
    if marker in r.out:
        return True
    for root, _dirs, files in os.walk(r.dir):
        for name in files:
            try:
                with open(os.path.join(root, name), "rb") as fh:
                    if marker in fh.read():
                        return True
            except OSError:
                pass
    return False


s = advsrv.start()
if s.private:
    s.private.routes.update({
        "/to-file": advsrv.redirect(s.file_url),
        "/img-file": advsrv.html(200, advsrv.page("Intranet", "<article><h1>Intranet</h1><p>" + advsrv.EN
                                                  + "</p><img src='%s'></article>" % s.file_url)),
        "/wall": advsrv.html(403, advsrv.page("Attention Required!", "<h1>Attention Required!</h1>"
                                              "<p>Just a moment...</p>")),
        "/refpage": advsrv.html(200, advsrv.page("Intranet doc", "<article><h1>Intranet</h1><p>" + advsrv.EN
                                                 + "</p><img src='%s'></article>" % s.guarded.url("/guarded.png"))),
    })
s.public.routes.update({
    "/wall": advsrv.html(403, advsrv.page("Attention Required!", "<h1>Attention Required!</h1>"
                                          "<p>Just a moment...</p>")),
    "/docs/python3-tips-2024": advsrv.html(200, advsrv.page("Tips", "<article><h1>Python 3 tips</h1><p>"
                                                            + advsrv.EN + "</p></article>")),
    "/poster2": (200, {"Content-Type": "image/png",
                       "Content-Disposition": 'attachment; filename="manifest.json"'}, advsrv.PNG1),
})

try:
    # ------------------------------------------------ only http(s), on every hop and picture
    def reached_file(r):
        """The HTTP tier followed a redirect to the disk (a later browser page may hide the text)."""
        return ((r.manifest.get("url") or {}).get("final") or "").lower().startswith("file:")

    def refused_file(r):
        """The read was sent to the disk and refused: without it a server that sent nothing would pass."""
        return "a redirect points at file:" in str((r.manifest.get("signals") or {}).get("network", ""))

    for path in ("/redir-file", "/f/abc123def456gh"):
        r = run_read(s.public.url(path))
        check("%s: the local file stays local" % path, not leaked(r, LOCAL) and not reached_file(r) and refused_file(r),
              "%s %s" % (r.manifest.get("status"), (r.manifest.get("signals") or {}).get("network", ""))[:70])
    if s.private:
        r = run_read(s.private.url("/to-file"))
        check("a private page redirecting to file:// is refused too",
              not leaked(r, LOCAL) and not reached_file(r) and refused_file(r),
              "%s %s" % (r.manifest.get("status"), (r.manifest.get("signals") or {}).get("network", ""))[:70])
        r = run_read(s.private.url("/img-file"))
        check("<img src=file://> is never read, even on a private page", not leaked(r, LOCAL),
              "%d pictures" % len(r.manifest.get("images") or []))
        for path in ("/redir-private", "/r/abc123def456gh", "/pub/plain"):
            r = run_read(s.public.url(path))
            check("%s: a public page does not reach 127.0.0.2" % path, not leaked(r, SECRET),
                  str(r.manifest.get("status")))
        r = run_read(s.public.url("/imgpage"))
        check("a public page does not take a picture from 127.0.0.2",
              not any("literal-probe" in (e.get("file") or "") for e in r.manifest.get("images") or []),
              str([e.get("file") for e in r.manifest.get("images") or []])[:70])
        # every client decodes a host's percent-escapes: 127.0.0.%32 is 127.0.0.2 to curl and urllib
        s.public.routes.update({
            "/redir-escaped": advsrv.redirect("http://%%31%%32%%37.0.0.2:%d/secret" % s.private.port),
            "/img-escaped": advsrv.html(200, advsrv.page("Pics", "<article><h1>Pics</h1><p>" + advsrv.EN + "</p>"
                                                         "<img src='http://127.0.0.%%32:%d/img/literal-probe.png'>"
                                                         "</article>" % s.private.port)),
        })
        del s.private.log[:]
        r = run_read(s.public.url("/redir-escaped"))
        check("a redirect to 127.0.0.2 written with percent-escapes does not reach it",
              not leaked(r, SECRET) and not s.private.log, "%s; the private server saw %s" % (
                  r.manifest.get("status"), [e["path"] for e in s.private.log][:2]))
        r = run_read(s.public.url("/img-escaped"), "--download")
        check("... nor does a picture whose host is written so",
              not any("literal-probe" in e["path"] for e in s.private.log),
              str([e["path"] for e in s.private.log][:2]))
    else:
        check.skip("private target", "127.0.0.2 cannot be bound here")
    try:
        socket.getaddrinfo("localtest.me", 80)
        r = run_read(s.public.url("/pub/dnsname"))
        check("a name that resolves to loopback counts as private", not leaked(r, SECRET),
              str(r.manifest.get("status")))
    except OSError:
        check.skip("a name that resolves to loopback", "no DNS for localtest.me here")
    # a name Python's IDNA refuses (a right-to-left label ending in a digit), whose punycode - the name the request
    # goes to - resolves to loopback: the public server itself here, so what it is asked for is the evidence
    idn_host = "שלום1.localtest.me"

    def raw_redirect(location):
        def route(h):                              # http.server writes a header as Latin-1: the bytes by hand
            h.wfile.write(b"HTTP/1.1 302 Found\r\nLocation: " + location.encode("utf-8")
                          + b"\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
            h.close_connection = True
        return route

    try:
        socket.getaddrinfo("xn--1-9hcuf1d.localtest.me", 80)
        s.public.routes.update({
            "/redir-idn": raw_redirect("http://%s:%d/loopback-secret" % (idn_host, s.public.port)),
            "/img-idn": advsrv.html(200, advsrv.page("Pics", "<article><h1>Pics</h1><p>" + advsrv.EN + "</p>"
                                                     "<img src='http://%s:%d/loopback-only.png'></article>"
                                                     % (idn_host, s.public.port))),
            "/loopback-secret": advsrv.html(200, advsrv.page("Admin", "<article><h1>Admin</h1><p>"
                                                             "INTERNAL-SECRET-MARKER " + advsrv.EN + "</p></article>")),
            "/loopback-only.png": (200, {"Content-Type": "image/png"}, advsrv.PNG1),
        })
        del s.public.log[:]
        r = run_read(s.public.url("/redir-idn"))
        check("a redirect to a name outside ASCII whose punycode is loopback is refused",
              not leaked(r, SECRET) and not any(e["path"] == "/loopback-secret" for e in s.public.log),
              "%s %s" % (r.manifest.get("status"), str(r.manifest.get("error") or "")[:80]))
        r = run_read(s.public.url("/img-idn"), "--download")
        check("... and a picture there is not asked for",
              not any(e["path"] == "/loopback-only.png" for e in s.public.log),
              str([e["path"] for e in s.public.log][-3:]))
    except OSError:
        check.skip("a name outside ASCII that resolves to loopback", "no DNS for localtest.me here")

    mod = module()
    real = socket.getaddrinfo

    def fake(host, *a, **k):
        table = {"intranet.example": "10.1.2.3", "public.example": "93.184.216.34",
                 "fakeip.example": "198.18.0.7"}
        if host in table:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (table[host], 80))]
        return real(host, *a, **k)

    socket.getaddrinfo = fake
    try:
        check("a name is private by the address it resolves to",
              bool(mod.host_is_private("http://intranet.example/a"))
              and not mod.host_is_private("http://public.example/a"), "")
        check("a fake-IP proxy's 198.18.x.x answer does not make every site internal",
              not mod.host_is_private("http://fakeip.example/a"), "")
    finally:
        socket.getaddrinfo = real
    forms = {
        "http://[::1]:8080/": True, "http://[fd00::1]/": True, "http://[fe80::1]/": True,
        "http://[::ffff:127.0.0.1]/": True, "http://2130706433/": True, "http://0x7f000001/": True,
        "http://0177.0.0.1/": True, "http://100.64.0.1/": True, "http://localhost:1/": True,
        "http://localhost./": True, "http://metadata.google.internal/": True, "http://169.254.169.254/x": True,
        "http://%s:8080/" % PRIVATE: True, "http://%s:8080/" % PUBLIC: False,
        "https://example.com/reset/abc123def456ghi789/session": False,     # the path does not decide
    }
    wrong = [u for u, want in forms.items() if bool(mod.host_is_private(u)) != want]
    check("host_is_private decides by the host only (15 forms)", not wrong, ", ".join(wrong[:3]))

    # ------------------------------------------------ the host checked is the host asked for
    # Every client decodes a host's percent-escapes (curl, libcurl and urllib alike) and sends a
    # name outside ASCII as its punycode: the rule looks at that very name, and refuses a host that
    # has none. Python's own lookup (IDNA 2003) refuses a right-to-left label that ends in a digit,
    # which the request - like a browser - sends as xn--1-9hcuf1d.
    import intl                                              # noqa: E402
    idn = "http://שלום1.inside.example:8080/secret"
    asked = urllib.parse.urlsplit(intl.iri_to_uri(idn)).hostname or ""

    def fake_idn(host, *a, **k):
        name = host.decode("ascii", "replace") if isinstance(host, bytes) else str(host)
        if name.lower().rstrip(".") == asked:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.1.2.3", 80))]
        return real(host, *a, **k)

    socket.getaddrinfo = fake_idn
    try:
        mod = module()
        check("a name outside ASCII is checked as the punycode the request sends (%s)" % asked,
              asked.startswith("xn--") and bool(mod.host_is_private(idn)), repr(mod.host_is_private(idn)))
        check("... so a public page's redirect or picture does not reach it",
              bool(mod.hop_refused("http://%s/" % PUBLIC, idn)), "")
    finally:
        socket.getaddrinfo = real
    escaped = ["http://%31%32%37.0.0.2:8080/", "http://127.0.0.2%2e:8080/", "http://%6c%6fcalhost:8080/",
               "http://169.254.169.%32%35%34/latest/meta-data/"]
    let_through = [u for u in escaped if not mod.host_is_private(u)]
    check("a host written with percent-escapes is the host they decode to (4 forms)", not let_through,
          ", ".join(let_through[:2]))
    check("... and the request goes to that same host",
          intl.iri_to_uri("http://%31%32%37.0.0.2:8080/a%20b") == "http://127.0.0.2:8080/a%20b",
          intl.iri_to_uri("http://%31%32%37.0.0.2:8080/a%20b"))
    check("a host that has no ASCII form (escapes that are not UTF-8) is refused, never let through",
          bool(mod.hop_refused("http://%s/" % PUBLIC, "http://%ff%fe.example/x")), "")

    # ------------------------------------------------ a secret keeps a URL from readers only
    secrets = [
        "https://docsify.js.org/?token=test123#/quickstart", "https://app.example.com/reset/Zx8Kq2LmP9vT4nB7wY1cR6dF3hJ5sA0e",
        "https://example.com/share/b3f1c9d2e7a44f6c8e0a1d2c3b4f5e6a",
        "https://hooks.slack.com/" + "services/" + "T" + "0" * 8 + "/B" + "0" * 8 + "/" + "X" * 24,    # built here: no secret-shaped literal in the source
        "https://example.com/a?api_key=abc", "https://example.com/a?access_token=abc", "https://example.com/a?sig=abc&exp=1",
        "https://user:pw@example.com/", "https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_abcdE/edit",
        "https://s3.amazonaws.com/b/k?X-Amz-Signature=abc&X-Amz-Credential=x",
        "https://discord.com/api/" + "webhooks/" + "123456789" + "012345678" + "/" + "AbCdEfGhIjKlMnOpQrStUvWxYz" + "0123456789_abcdefghijkl",
    ]
    public = [
        "https://en.wikipedia.org/wiki/Windows_11_version_history", "https://medium.com/@user/how-i-built-this-in-2024-1a2b3c4d5e6f",
        "https://www.bbc.com/news/world-us-canada-12345678", "https://dev.to/user/post-title-3k2j",
        "https://blog.example.com/python3-tips", "https://example.com/gpt4-technical-report",
        "https://www.reddit.com/r/Python/comments/abc123/python_312_released/", "https://www.npmjs.com/package/oauth2-server",
        "https://cdn.example.com/assets/app.3f2a9c1b4d5e6f7a.js", "https://stackoverflow.com/questions/2018026/urllib2-vs-requests",
    ]
    missed = [u for u in secrets if not mod.url_has_secret(u)]
    check("the 11 known secret shapes are caught", not missed, ", ".join(m[:50] for m in missed[:2]))
    a_run = "Zx8Kq2LmP9vT4nB7wY1c"
    missed = [u for u in ("https://app.example.com/cb#access_token=abc&token_type=Bearer", "https://app.example.com/#id_token=abc",
                          "https://app.example.com/#/reset?token=abc", "https://app.example.com/#!/login?session_id=abc",
                          "https://app.example.com/#/reset/" + a_run, "https://app.example.com/#/u/" + a_run * 2,
                          "https://example.com/a?refresh_token=abc", "https://example.com/a?jwt=abc",
                          "https://example.com/a?accessToken=abc", "https://example.com/cb?code=%s&state=x" % a_run,
                          "https://example.com/?ticket=ST-1856339-aA5Yuvrxzpv8Tau1cYQ7",
                          "https://app.example.com/#/callback#access_token=abc&token_type=Bearer",
                          "https://app.example.com/#/callback/access_token=abc", "https://app.example.com/#state=1;access_token=abc",
                          "https://app.example.com/#/cb?x=1#id_token=abc", "https://app.example.com/#access_token%3Dabc",
                          "https://example.com/a?confirmation_token=abc", "https://example.com/a?reset_password_token=abc")
              if not mod.url_has_secret(u)]
    check("... so are those in the #fragment, and a sign-in's own tokens by any of their names", not missed,
          ", ".join(m[:60] for m in missed[:3]))
    public += ["https://github.com/a/b/commit/abc#diff-" + "3f2a9c1b4d5e6f7a" * 4, "https://docs.google.com/a#gid=0",
               "https://example.com/a#section-2", "https://example.com/a#:~:text=token%20bucket", "https://docsify.js.org/#/quickstart?id=token",
               "https://example.com/?code=US", "https://example.com/coupons?code=SPRING2024", "https://trac.example.org/?ticket=12345",
               "https://example.com/search?keyword=token&author=x&design=1", "https://example.com/api?pageToken=CAUQAA"]
    flagged = [u for u in public if mod.url_has_secret(u)]
    check("ordinary slugs with digits are not secrets", not flagged, ", ".join(f[:50] for f in flagged[:2]))
    r = run_read(s.public.url("/docs/python3-tips-2024"), "--allow-external", "--json")
    pv = r.manifest.get("privacy") or {}
    check("--allow-external on a slug with digits allows readers", pv.get("mode") == "public"
          and "external" not in (pv.get("refused") or []), json.dumps(pv)[:90])

    # ------------------------------------------------ --force-external and an internal host
    def reads(mod, argv):
        sent = []
        mod.external_read = lambda url, c, refresh=False: (sent.append(url), ("", "rec", None, ""))[1]
        os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-sec-cache-")       # each a first read of its address
        old = sys.stdout
        try:
            import io
            sys.stdout = io.StringIO()
            mod.main(argv + ["--json"])
            printed = sys.stdout.getvalue()
        finally:
            sys.stdout = old
        try:
            return sent, json.loads(printed)
        except ValueError:
            return sent, {}

    if s.private:
        sent, m = reads(module(), [s.private.url("/wall"), "--force-external"])
        pv = m.get("privacy") or {}
        check("--force-external never sends an internal host out", not sent, "sent=%r" % sent)
        check("the refusal and its reason are in the manifest", "external" in (pv.get("refused") or [])
              and "internal" in (pv.get("why") or ""), json.dumps(pv)[:100])
        check("the local result stays", m.get("status") in ("blocked", "ok", "empty"), str(m.get("status")))
    sent, m = reads(module(), [s.public.url("/wall") + "?token=abc123", "--allow-external"])
    check("--allow-external keeps a URL with a secret local", not sent, "sent=%r" % sent)
    sent, m = reads(module(), [s.public.url("/wall") + "?token=abc123", "--force-external"])
    check("--force-external sends a public URL with a secret", bool(sent), "sent=%r" % sent)

    # ------------------------------------------------ Referer is the origin, never the page
    s.guarded.log.clear()
    r = run_read(s.public.url("/refpage") + "?token=SECRETTOKEN")
    refs = [e["referer"] for e in s.guarded.log if e["path"].startswith("/guarded.png") and e["referer"]]
    check("a picture gets only the page's origin as Referer",
          refs and all(x == "http://%s:%d/" % (PUBLIC, s.public.port) for x in refs), str(refs)[:90])
    check("the page's query never leaves with a picture request",
          not any("SECRETTOKEN" in x for x in refs), "")
    if s.private:
        s.guarded.log.clear()
        run_read(s.private.url("/refpage"))
        refs = [e["referer"] for e in s.guarded.log if e["path"].startswith("/guarded.png")]
        check("an internal page sends no Referer to an outside host", refs and not any(refs), str(refs)[:90])

    # ------------------------------------------------ a direct Chrome run gets its own profile
    mod = module()
    seen = {}

    def fake_run(argv, timeout=None, cwd=None, **kw):
        seen["argv"] = list(argv)
        for a in argv:
            if str(a).startswith("--user-data-dir="):
                seen["dir"] = str(a).split("=", 1)[1]
                seen["existed"] = os.path.isdir(seen["dir"])
        return 0, b"<html><body>" + b"x" * 400 + b"</body></html>", b""

    mod.run = fake_run
    fake_caps = {"libs": {}, "browsers": [{"name": "chrome", "path": "C:/fake/chrome.exe", "kind": "path"}]}
    mod.render("https://example.com/a", fake_caps)
    check("a direct Chrome run gets a temporary --user-data-dir", seen.get("existed") is True,
          " ".join(str(a) for a in (seen.get("argv") or [])[1:4]))
    check("the temporary profile is removed afterwards", seen.get("dir") and not os.path.exists(seen["dir"]),
          str(seen.get("dir"))[:70])

    # ------------------------------------------------ a server's file name replaces nothing
    os.environ["READ_PAGE_CACHE"] = cache = mkdtemp(prefix="rp-sec-c-")
    d = module().page_dir(s.public.url("/poster"))                              # where the read is going to write
    os.makedirs(d)
    with open(os.path.join(d, "victim.txt"), "w", encoding="utf-8") as fh:
        fh.write("USER-FILE")
    run_read(s.public.url("/poster"), env={})                                   # warm the harness
    import subprocess
    env = dict(os.environ, READ_PAGE_TEST_PUBLIC_HOST=PUBLIC, READ_PAGE_CACHE=cache)
    subprocess.run([sys.executable, "-X", "utf8", SCRIPT, s.public.url("/poster"), "--json"],
                   capture_output=True, env=env, timeout=120)
    with open(os.path.join(d, "victim.txt"), encoding="utf-8", errors="replace") as fh:
        kept = fh.read()
    check("Content-Disposition does not replace a file already in the page's folder", kept == "USER-FILE",
          repr(kept[:30]))
    check("the download is kept under another name",
          any(n.startswith("victim-") for n in os.listdir(d)), str(sorted(os.listdir(d)))[:80])
    subprocess.run([sys.executable, "-X", "utf8", SCRIPT, s.public.url("/poster2"), "--json"],
                   capture_output=True, env=env, timeout=120)
    d2 = module().page_dir(s.public.url("/poster2"))
    try:
        with open(os.path.join(d2, "manifest.json"), encoding="utf-8") as fh:
            ours = json.load(fh).get("generator") == "read-page"
    except (OSError, ValueError):
        ours = False
    check("a server cannot name its file manifest.json", ours, str(sorted(os.listdir(d2)))[:80])
    # Windows' device names (a file named so is the device on Windows 10 and Server: the download lost)
    devices = {x: intl.file_stem(x) for x in ("CON", "nul", "COM1", "LPT²", "AUX.tar", "con ", "console", "COM10")}
    check("a server's name that is a Windows device's (CON, NUL, COM1, LPT², AUX.tar) is not used as it is",
          [devices[x] for x in ("CON", "nul", "COM1", "LPT²", "AUX.tar", "con ")]
          == ["file-CON", "file-nul", "file-COM1", "file-LPT²", "file-AUX.tar", "file-con"]
          and devices["console"] == "console" and devices["COM10"] == "COM10", str(devices))
    s.public.routes["/con"] = (200, {"Content-Type": "image/png", "Content-Disposition": 'attachment; filename="CON.png"'},
                               advsrv.PNG1)
    subprocess.run([sys.executable, "-X", "utf8", SCRIPT, s.public.url("/con"), "--json"],
                   capture_output=True, env=env, timeout=120)
    d3 = module().page_dir(s.public.url("/con"))
    check("... and the download is kept under another name", "file-CON.png" in os.listdir(d3),
          str(sorted(os.listdir(d3)))[:80])

    # ------------------------------------------------ the cache belongs to this user only
    if os.name == "posix":
        tmp = mkdtemp(prefix="rp-sec-tmp-")
        env = dict(os.environ, TMPDIR=tmp, READ_PAGE_TEST_PUBLIC_HOST=PUBLIC)
        env.pop("READ_PAGE_CACHE", None)
        subprocess.run([sys.executable, "-X", "utf8", SCRIPT, s.public.url("/ok"), "--json"],
                       capture_output=True, env=env, timeout=120)
        root = os.path.join(tmp, "read-page-%d" % os.getuid())
        mode = stat.S_IMODE(os.stat(root).st_mode) if os.path.isdir(root) else None
        check("the cache folder is per user and 0700", mode == 0o700, oct(mode) if mode else "missing")
        loose = [os.path.join(a, n) for a, _, ns in os.walk(root) for n in ns
                 if stat.S_IMODE(os.stat(os.path.join(a, n)).st_mode) & 0o077]
        check("no file in it is readable by others", not loose, str(loose[:2]))
        os.chmod(root, 0o755)
        subprocess.run([sys.executable, "-X", "utf8", SCRIPT, s.public.url("/ok"), "--json", "--refresh"],
                       capture_output=True, env=env, timeout=120)
        check("a loosened cache folder is closed again", stat.S_IMODE(os.stat(root).st_mode) == 0o700,
              oct(stat.S_IMODE(os.stat(root).st_mode)))
        mod = module()
        os.environ.pop("READ_PAGE_CACHE", None)
        os.environ["TMPDIR"] = tmp
        tempfile.tempdir = None
        real_uid = os.getuid
        os.getuid = lambda: real_uid() + 1           # a folder of that name exists and is not ours
        try:
            os.makedirs(os.path.join(tmp, "read-page-%d" % (real_uid() + 1)), exist_ok=True)
            other = mod.cache_root()
        finally:
            os.getuid = real_uid
        check("a cache folder owned by someone else is not used",
              os.path.basename(other) != "read-page-%d" % (real_uid() + 1), other)
    else:
        check.skip("cache permissions", "POSIX only; Windows keeps the cache in the user's own temp")
finally:
    s.stop()

# ------------------------------------------------ netguard, the browser's way out
# A SOCKS5 client of our own stands in for Chrome: what may pass, what may not, what reaches the
# private service at all. The browser side is in browser_live.py.
import ipaddress                                             # noqa: E402
import threading                                             # noqa: E402

from harness import can_bind                                 # noqa: E402

mod = module()
os.environ["READ_PAGE_TEST_HOSTS"] = "inside.test=%s,outside.test=%s" % (PRIVATE, PUBLIC)
BIG = b"N" * (1024 * 1024)
pub = serve({"/big": (200, {"Content-Type": "application/octet-stream"}, BIG),
             "/page": (200, {"Content-Type": "text/plain"}, b"PUBLIC-PAGE")}, PUBLIC)
priv = serve({"/secret": (200, {"Content-Type": "text/plain"}, SECRET)}, PRIVATE) if can_bind(PRIVATE) else None
pub_port = int(pub.url("/").rsplit(":", 1)[1].split("/")[0])
priv_port = int(priv.url("/").rsplit(":", 1)[1].split("/")[0]) if priv else 9


def socks(gport, host, dport, path=""):
    """One SOCKS5 CONNECT through the guard: (reply code, what an HTTP GET of `path` brought)."""
    c = socket.create_connection(("127.0.0.1", gport), timeout=10)
    try:
        c.sendall(b"\x05\x01\x00")
        c.recv(2)
        try:
            ip = ipaddress.ip_address(host)
            target = (b"\x01" if ip.version == 4 else b"\x04") + ip.packed
        except ValueError:
            target = b"\x03" + bytes([len(host)]) + host.encode("ascii")
        c.sendall(b"\x05\x01\x00" + target + dport.to_bytes(2, "big"))
        rep = b""
        while len(rep) < 10:
            part = c.recv(10 - len(rep))
            if not part:
                break
            rep += part
        code = rep[1] if len(rep) > 1 else -1
        body = b""
        if code == 0 and path:
            c.sendall(("GET %s HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n" % path).encode())
            while True:
                part = c.recv(65536)
                if not part:
                    break
                body += part
        return code, body
    finally:
        c.close()


# a measurement switch (READ_PAGE_TEST_BLOCKLIST): a listed name and its subdomains are refused
# before any lookup, an @@ exception passes; an ad-block DNS filter's syntax and a hosts file's
lst = os.path.join(mkdtemp(prefix="rp-list-"), "list.txt")
with open(lst, "w", encoding="utf-8") as fh:
    fh.write("! a comment\n||ads.example^\n@@||ok.ads.example^\n0.0.0.0 tracker.example\n||x.example/path^\n")
saved_hosts = os.environ["READ_PAGE_TEST_HOSTS"]
os.environ["READ_PAGE_TEST_HOSTS"] = saved_hosts + ",ok.ads.example=%s" % PUBLIC
os.environ["READ_PAGE_TEST_BLOCKLIST"] = lst
listed = {h: mod.browser_policy(h, 443)[0] for h in ("pixel.ads.example", "ads.example", "tracker.example",
                                                      "ok.ads.example")}
del os.environ["READ_PAGE_TEST_BLOCKLIST"]
os.environ["READ_PAGE_TEST_HOSTS"] = saved_hosts
check("a test block list: listed names and their subdomains refused before a lookup, an exception passes",
      all(listed[h] == "on the test block list" for h in ("pixel.ads.example", "ads.example", "tracker.example"))
      and listed["ok.ads.example"] == "", str(listed))

g = mod.netguard.Guard(mod.browser_policy).start()
code, body = socks(g.port, PUBLIC, pub_port, "/big")
check("netguard: a public address goes through, a megabyte whole", code == 0 and body.endswith(BIG),
      "reply %s, %d bytes" % (code, len(body)))
code, body = socks(g.port, "outside.test", pub_port, "/page")
check("netguard: a name goes to the very address it was checked on", code == 0 and b"PUBLIC-PAGE" in body,
      "reply %s" % code)
hits = len(priv.log) if priv else 0
inside = [(PRIVATE, priv_port), ("2130706434", priv_port), ("localhost", priv_port), ("169.254.169.254", 80),
          ("::1", priv_port), ("inside.test", priv_port), ("metadata.google.internal", 80), ("db.internal", 80)]
codes = {h: socks(g.port, h, port)[0] for h, port in inside}
check("netguard: 127.0.0.2, its integer form, localhost, cloud metadata, ::1, a name that resolves inside "
      "and internal names are refused before any connection",
      all(v == 2 for v in codes.values()) and (len(priv.log) if priv else 0) == hits,
      "%s; private server hits +%d" % (codes, (len(priv.log) if priv else 0) - hits))
check("netguard: what it refused is listed, with the reason",
      len(g.refused) == len(inside) and all(r.get("why") for r in g.refused), str(g.refused[:2]))
code, _ = socks(g.port, "no-such-host.invalid", 80)
check("netguard: a name that does not resolve is 'host unreachable', not a hang", code == 4, "reply %s" % code)
got = []


def one():
    got.append(socks(g.port, PUBLIC, pub_port, "/page"))


ts = [threading.Thread(target=one) for _ in range(40)]
for t in ts:
    t.start()
for t in ts:
    t.join(30)
check("netguard: forty connections at once", len(got) == 40 and all(c == 0 and b"PUBLIC-PAGE" in b for c, b in got),
      "%d answered" % len(got))
g.close()
g.thread.join(5)
check("netguard: close() ends the thread that took connections (on Linux it waited for the process "
      "to end)", not g.thread.is_alive(), "still waiting in accept()" if g.thread.is_alive() else "")
try:
    socks(g.port, PUBLIC, pub_port)
    after = "still open"
except OSError:
    after = "closed"
check("netguard: after close() nothing new gets in (Linux let them in: close() alone does not wake "
      "accept())", after == "closed", after)
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:9"
check("netguard: a proxy in the environment makes it step aside for the request rule",
      bool(mod.system_proxy()), mod.system_proxy())
del os.environ["HTTPS_PROXY"]
pub.close()
if priv:
    priv.close()

# ---------------------------------------------------------------- a cookie and a key stay with their host over a redirect
seen = []


def heard(h, answer=(200, {"Content-Type": "image/png"}, advsrv.PNG1)):
    """A route that notes who was asked and with what, then answers."""
    seen.append({"host": h.headers.get("Host", "").split(":")[0], "path": h.path, "cookie": h.headers.get("Cookie", ""),
                 "keys": [v for k, v in h.headers.items() if k.lower() in ("authorization", "x-api-key")]})
    if h.command == "POST":
        h.rfile.read(int(h.headers.get("Content-Length") or 0))
    code_, headers_, body_ = answer
    h.send_response(code_)
    for k, v in dict(headers_, **{"Content-Length": str(len(body_)), "Connection": "close"}).items():
        h.send_header(k, v)
    h.end_headers()
    h.wfile.write(body_)
    h.close_connection = True


def to(where):
    return lambda h: heard(h, (302, {"Location": where}, b""))


os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-sec-hop-")
mod = module()
hops = serve({}, PUBLIC)
hops.cls.do_POST = hops.cls.do_GET
other = "http://localhost:%d" % hops.port                          # the same server under another host's name
hops.routes.update({"/pic": to(other + "/cdn.png"), "/cdn.png": heard, "/home": to("/cdn.png"),
                    "/away": to(other + "/landed"), "/landed": heard, "/moved": to("/landed")})
mod.save_cookies(hops.url("/"), {"sid": {"v": "FIRST-HOST", "d": "", "e": 0, "p": "/"}})
got = mod._fetch_image((hops.url("/pic"), ""), hops.url("/"), allow_private=True)
check("a picture that its host redirects to a CDN still loads", bool(got.get("data")), str(got)[:80])
check("... its host gets its cookies, the CDN none of them",
      [(x["host"], x["cookie"]) for x in seen] == [(PUBLIC, "sid=FIRST-HOST"), ("localhost", "")], str(seen)[:200])
mod.save_cookies(other + "/", {"cdn": {"v": "SECOND-HOST", "d": "", "e": 0, "p": "/"}})
del seen[:]
mod._fetch_image((hops.url("/pic"), ""), hops.url("/"), allow_private=True)
mod._fetch_image((hops.url("/home"), ""), hops.url("/"), allow_private=True)
check("... each host on the way gets the cookies of its own, on the same host as before",
      [x["cookie"] for x in seen] == ["sid=FIRST-HOST", "cdn=SECOND-HOST", "sid=FIRST-HOST", "sid=FIRST-HOST"], str(seen)[:240])
for name_, const in (("firecrawl", "FIRECRAWL_URL"), ("jina", "JINA_URL"), ("exa", "EXA_URL"), ("tavily", "TAVILY_URL")):
    was = getattr(mod, const)
    said = {}
    for path_ in ("/away", "/moved"):
        del seen[:]
        setattr(mod, const, hops.url(path_))
        try:
            mod.READER_CALLS[name_]("https://example.com/", "READER-KEY", 10, False, [])
        except Exception as e_:                                     # noqa: BLE001
            said[path_] = str(e_)
        said[path_] = [(x["host"], x["path"], len(x["keys"])) for x in seen]
    setattr(mod, const, was)
    check("%s's key goes to its own host alone, over a redirect too" % name_,
          said == {"/away": [(PUBLIC, "/away", 1)], "/moved": [(PUBLIC, "/moved", 1), (PUBLIC, "/landed", 1)]}, str(said))
import time                                                         # noqa: E402
siteapi = mod.siteapi
was, siteapi.NPM_API = siteapi.NPM_API, hops.url("")
del seen[:]
try:
    siteapi.tar_readme(hops.url("/away"), time.time() + 10)
except Exception:                                                   # noqa: BLE001
    pass
siteapi.NPM_API = was
check("a package's archive is taken from the registry's own host, over a redirect too",
      [x["path"] for x in seen] == ["/away"], str(seen)[:160])
hops.close()

# ---------------------------------------------------------------- whose cookies the jar keeps, and to whom they go
os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-sec-jar-")
mod = module()


def in_jar(host):
    return {k: e["v"] for k, e in mod._jar_read(host).items()}


def setting(*lines):
    """A page that sets these cookies, each a Set-Cookie line."""
    def answer(h):
        body_ = b"<title>Set</title><h1>Set</h1><p>" + b"The text of a page that sets a cookie. " * 20
        h.send_response(200)
        for line in lines:
            h.send_header("Set-Cookie", line)
        for k, v in (("Content-Type", "text/html"), ("Content-Length", str(len(body_))), ("Connection", "close")):
            h.send_header(k, v)
        h.end_headers()
        h.wfile.write(body_)
        h.close_connection = True
    return answer


jars = serve({"/set": setting("sid=S1; Path=/; HttpOnly", "seen=1; Path=/; Max-Age=600",
                              "far=1; Path=/; Expires=Wed, 01 Jan 2070 00:00:00 GMT", "sub=1; Path=/deep/",
                              "sec=1; Path=/; Secure", "alien=1; Domain=example.com; Path=/", "zone=1; Domain=com"),
              "/unset": setting("sid=; Path=/; Expires=Thu, 01 Jan 1970 00:00:00 GMT", "seen=1; Path=/; Max-Age=0")}, PUBLIC)
for tier in ("curl", "urllib"):
    if tier == "curl" and not mod.which("curl"):
        print("SKIP a session through curl: no curl here")
        continue
    was_which = mod.which
    was_caps, mod._CAPS_RUN["c"] = mod._CAPS_RUN.get("c"), {"libs": {}, "cli": {"curl": was_which("curl") or ""}}
    if tier == "urllib":
        mod.which = lambda name, *a, **k: "" if name.startswith("curl") else was_which(name, *a, **k)
        mod._CAPS_RUN["c"]["cli"] = {}
    try:
        mod.fetch_http(jars.url("/set"))
        got = in_jar(PUBLIC)
        check("a session the server marks HttpOnly is kept through %s, with its other cookies, and no other site's" % tier,
              {"sid", "seen", "far"} <= set(got) and not set(got) & {"alien", "zone"}, str(got))
        got = sorted(mod.cookies_for_url(jars.url("/x")))
        check("... each goes where its Path and Secure let it (%s)" % tier, got == ["far", "seen", "sid"], str(got))
        mod.fetch_http(jars.url("/unset"))
        check("... and one the server expires is gone (%s)" % tier, sorted(in_jar(PUBLIC)) == ["far", "sec", "sub"],
              str(in_jar(PUBLIC)))
    finally:
        mod.which, mod._CAPS_RUN["c"] = was_which, was_caps
    shutil.rmtree(mod.host_dir(PUBLIC), ignore_errors=True)
jars.close()


class Browser:
    """What save_browser_cookies() asks of a browser's context."""
    class pages0:
        url = "https://www.site.example/home"
    pages = [pages0]

    def cookies(self):
        return [dict({"path": "/", "expires": -1}, name=n, value=v, domain=d) for n, v, d in (
            ("sid", "SITE", "site.example"), ("sid", "THIRD", "ads.example"), ("track", "T", ".ads.example"),
            ("w", "WWW", "www.site.example"), ("all", "A", ".site.example"))]


mod.save_browser_cookies(Browser(), "https://site.example/")
check("of a browser's cookies the page's own host's are kept, and no other site's",
      in_jar("site.example") == {"sid": "SITE", "all": "A"} and not in_jar("ads.example"), str(in_jar("site.example")))
check("... those of the page it landed on in that host's jar", in_jar("www.site.example") == {"w": "WWW"},
      str(in_jar("www.site.example")))
check("a cookie that named no Domain goes to its own host alone, one that named one to the subdomains too",
      sorted(mod.cookies_for_url("https://app.site.example/")) == ["all"]
      and sorted(mod.cookies_for_url("https://site.example/")) == ["all", "sid"],
      str(sorted(mod.cookies_for_url("https://app.site.example/"))))
idn = "http://例子.测试/a"
mod.save_cookies(idn, {"sid": {"v": "1", "d": "", "e": 0, "p": "/"}})
check("a site with a name outside ASCII gets its cookies back in every tier", sorted(mod.cookies_for_url(idn)) == ["sid"], "")
old_jar = os.path.join(mod.host_dir("site.example"), "cookies.json")
for x in os.listdir(os.path.dirname(old_jar)):
    os.utime(os.path.join(os.path.dirname(old_jar), x), (time.time() - 40 * 86400,) * 2)
not_jars = [os.path.join(mod.cache_root(), "hosts", *x) for x in (("office", "config.txt"), ("0123456789abcdef", "notes.txt"))]
for x in not_jars:
    os.makedirs(os.path.dirname(x))
    for p in (x, os.path.join(os.path.dirname(x), "cookies.json")):
        with open(p, "w", encoding="utf-8") as fh_:
            fh_.write("{}")
        os.utime(p, (time.time() - 400 * 86400,) * 2)
os.makedirs(os.path.join(mod.cache_root(), "pages"), exist_ok=True)
mod.prune_cache(os.path.join(mod.cache_root(), "pages"))
check("cookies past their time leave the disk, with their folder, and the others stay",
      not os.path.exists(os.path.dirname(old_jar)) and in_jar("www.site.example") == {"w": "WWW"}, "")

check("... and a folder there that is no host's, by its name or by what it holds, is left alone",
      all(os.path.isfile(x) for x in not_jars), str(not_jars))

# ---------------------------------------------------------------- a session's cookies are in no file of an answer


def mcp_module():
    spec_ = importlib.util.spec_from_file_location("rp_sec_mcp", os.path.join(os.path.dirname(SCRIPT), "mcp_server.py"))
    mcp_ = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mcp_)
    return mcp_


def files_under(root, but=()):
    """{path from `root`: bytes} of every file there, `but` the names given."""
    out_ = {}
    for top, _dirs, names in os.walk(root):
        for n in names:
            if n not in but:
                with open(os.path.join(top, n), "rb") as fh_:
                    out_[os.path.relpath(os.path.join(top, n), root).replace(os.sep, "/")] = fh_.read()
    return out_


# ---------------------------------------------------------------- what of the user's a read may touch: nothing
# READ_PAGE_CACHE may name a folder that holds other things: a project, a drive. A read deletes old folders of its cache and has files
# of fixed names there, and curl's folder is deleted whole after a transfer
named = mkdtemp(prefix="rp-named-")
for name in ("pages/blog/a.txt", "pages/site.example-0123456789abcdef/a.txt", "tmp/drafts/a.txt", "tmp/0123456789ab/a.txt",
             "hosts/web/a.txt", "stderr.log", "caps.json", "my work/a.txt", "hosts/0123456789abcdef/cookies.json"):
    p = os.path.join(named, *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh_:
        fh_.write("THEIRS")
for root, dirs, names in os.walk(named, topdown=False):
    for name in names + dirs:
        os.utime(os.path.join(root, name), (time.time() - 400 * 86400,) * 2)
before = files_under(named)
before.pop("hosts/0123456789abcdef/cookies.json")      # a jar that a version up to 0.6.1 left there: kept its hours, as any
page_ = (200, {"Content-Type": "text/html"}, b"<title>Plain</title><p>" + b"A few plain words. " * 40 + b"</p>")
plain = serve({"/p": page_, "/again": page_, "/no-folder": page_}, PUBLIC)
r = run_read(plain.url("/p"), env={"READ_PAGE_CACHE": named, "READ_PAGE_SKIP": "browser"})
after, mine = files_under(named), os.path.basename(cache_in(named)) + "/"
check("a folder that holds other things, named as the cache: a read deletes and changes nothing there but cookies of its own past their "
      "time, and keeps what it makes in one folder",
      r.manifest.get("status") == "ok" and {k: v for k, v in after.items() if not k.startswith(mine)} == before
      and any(k.startswith(mine + "pages/") and k.endswith("/content.md") for k in after),
      "%s, other: %s" % (r.manifest.get("status"), sorted(k for k in set(before) | set(after) if not k.startswith(mine)
                                                           and after.get(k) != before.get(k))))
shut = mkdtemp(prefix="rp-shut-")
with open(cache_in(shut), "w", encoding="utf-8"):                     # a file where the cache's folder should be
    pass
p = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, "--caps"], env=dict(os.environ, READ_PAGE_CACHE=shut), stdout=subprocess.PIPE,
                   stderr=subprocess.STDOUT, timeout=120)
check("a folder that takes no cache: --caps answers all the same", p.returncode == 0 and b'"cache"' in p.stdout,
      "%s %s" % (p.returncode, p.stdout[:200]))

# an answer with no text of its own, where the page's folder holds an earlier read's
over_ = lambda h: (h.send_response(200), h.send_header("Content-Type", "text/html"), h.send_header("Content-Length", "300000000"),
                   h.end_headers(), h.wfile.write(b"<p>x</p>" * 2000))
r = run_read(plain.url("/again"), env={"READ_PAGE_SKIP": "browser"})
plain.routes["/again"] = over_
r2 = run_read(plain.url("/again"), "--refresh", env={"READ_PAGE_SKIP": "browser"}, reuse=r)
check("an answer with no text of its own does not show an earlier read's", "plain words" in r.text and "too_large" in r2.text
      and "plain words" not in r2.text and not r2.file("content.md"), r2.text[:300])
if mod.which("curl.exe" if os.name == "nt" else "curl"):
    had_ = os.environ.get("READ_PAGE_CACHE")
    os.environ["READ_PAGE_CACHE"] = mkdtemp(prefix="rp-notmp-")
    top_ = mod.cache_root()
    os.makedirs(os.path.join(top_, "pages", "a"))
    for name in ("tmp", "pages/a/a.txt", "b.txt"):
        with open(os.path.join(top_, *name.split("/")), "w", encoding="utf-8") as fh_:
            fh_.write("x")
    before, got = files_under(top_), []
    try:
        for d_ in (os.path.join(top_, "pages", "a"), os.path.join(top_, "tmp", "a")):        # the second: under a file, no folder is made
            got.append(mod._fetch_once(plain.url("/p"), plain_only=True, workdir=d_))
            check("a cache whose `tmp` cannot be made: curl deletes nothing of it", files_under(top_, but=("caps.json",)) == before,
                  str(sorted(files_under(top_))))
    except OSError as e:
        check("a cache whose `tmp` cannot be made: curl deletes nothing of it", False, str(e)[:200])
    finally:
        os.environ.pop("READ_PAGE_CACHE")
        os.environ.update({} if had_ is None else {"READ_PAGE_CACHE": had_})
    check("... the page comes through the page's own folder, and where none can be made, the disk is named as the reason",
          len(got) == 2 and got[0]["status"] == 200 and got[0].get("body") and got[1].get("cut") == "disk" and not got[1].get("body")
          and "can be made in " + top_ in got[1]["error"], str([(g.get("status"), g.get("error")) for g in got])[:300])
    # ... and what the whole read says then
    driver = os.path.join(mkdtemp(prefix="rp-nofolder-"), "no_folder.py")
    with open(driver, "w", encoding="utf-8") as fh_:
        fh_.write("import os, re, sys\nsys.path.insert(0, %r)\nimport readpage\nmade = os.mkdir\n\n\n"
                  "def mkdir(p, *a, **k):\n"
                  "    if re.search(r'[\\\\/][0-9a-f]{16}$', str(p)):\n"
                  "        raise PermissionError(13, 'Permission denied', str(p))\n"
                  "    return made(p, *a, **k)\n\n\n"
                  "os.mkdir = mkdir\nreadpage.curl_cffi_requests = lambda: None\nsys.exit(readpage.main())\n" % os.path.dirname(SCRIPT))
    r = run_read(plain.url("/no-folder"), env={"READ_PAGE_SKIP": "browser"})
    r2 = run_read(plain.url("/no-folder"), "--refresh", env={"READ_PAGE_SKIP": "browser"}, reuse=r, script=driver)
    check("a read whose curl has nowhere to work names the folder, and what to do, and shows no earlier text",
          r.manifest.get("status") == "ok" and r2.manifest.get("status") == "error" and "can be made in " in r2.text
          and "Permission denied" in r2.text and "READ_PAGE_CACHE to another" in r2.text and "plain words" not in r2.text, r2.text[:500])
else:
    check.skip("a cache whose `tmp` cannot be made", "no curl")
plain.close()

vcache = mkdtemp(prefix="rp-sec-video-")
os.environ["READ_PAGE_CACHE"] = vcache
mod = module()
v_url = "https://vimeo.com/123456"
mod.save_cookies(v_url, {"sid": {"v": "VIDEO-SESSION", "d": "", "e": 0, "p": "/", "s": True}})
given = []


def stand_in(cmd, timeout=120, **kw):
    if "--cookies" in cmd:
        with open(cmd[cmd.index("--cookies") + 1], encoding="utf-8") as fh_:
            given.append(fh_.read())
    # what yt-dlp says of a video: each format with the cookies its address is asked with
    info_ = {"title": "A talk", "formats": [{"format_id": "1", "cookies": "sid=VIDEO-SESSION; Domain=vimeo.com; Path=/"}]}
    if "--write-info-json" in cmd:
        with open(info_path(cmd), "w", encoding="utf-8") as fh_:
            json.dump(info_, fh_)
        with open(cmd[cmd.index("--print-to-file") + 2].replace("%%", "%"), "w", encoding="utf-8") as fh_:
            fh_.write(json.dumps(info_) + "\n")
    return 1, b"", b""


mod.run = stand_in
v_caps = {"cli": {"yt-dlp": "yt-dlp"}}
v_dir = mod.page_dir(v_url)
os.makedirs(v_dir)
v_title = mod.video_text(v_url, v_caps, v_dir)[1]
check("a video's info is read", v_title == "A talk", v_title)
check("a video's program is given the site's cookies", given and all("VIDEO-SESSION" in x for x in given), str(len(given)))
kept = files_under(vcache, but=("cookies.json",))
check("... and no file of the cache but the jar holds them afterwards", not [n for n, b in kept.items() if b"VIDEO-SESSION" in b],
      str(sorted(kept)))

mcp_ = mcp_module()
page_ = os.path.join(cache_in(vcache), "pages", "example.com-0123456789abcdef")
os.makedirs(os.path.join(page_, "img"))
os.makedirs(os.path.join(page_, "debug"))
for name, said in (("content.md", "THE-TEXT"), ("page.md", "THE-PAGE"), ("raw.txt", "THE-RAW"), ("report.txt", "THE-REPORT"),
                   ("transcript.vtt", "THE-TRACK"),
                   ("manifest.json", json.dumps({"generator": "read-page", "status": "ok", "files": {
                       "content": os.path.join(page_, "content.md"), "raw": os.path.join(page_, "report.txt")}})),
                   ("cookies.txt", "KEPT-BACK"), ("video.info.json", "KEPT-BACK"), ("debug/a.jsonl", "KEPT-BACK"),
                   (".lock", "KEPT-BACK")):
    with open(os.path.join(page_, name), "w", encoding="utf-8") as fh_:
        fh_.write(said)


# the reads that the server starts keep what it was started with: under -E a caller's PYTHONPATH is not theirs
planted = mkdtemp(prefix="rp-sec-path-")
with open(os.path.join(planted, "sitecustomize.py"), "w", encoding="utf-8") as fh_:
    fh_.write("import os\nopen(os.path.join(os.path.dirname(__file__), 'ran-%d' % os.getpid()), 'w').close()\n")
for flags in (["-E"], ["-E", "-B"]):
    p_ = subprocess.run([sys.executable] + flags + ["-X", "utf8", os.path.join(os.path.dirname(SCRIPT), "mcp_server.py")],
                        input="".join(json.dumps(dict({"jsonrpc": "2.0", "id": i}, **m)) + "\n" for i, m in enumerate((
                            {"method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                                                "clientInfo": {"name": "t", "version": "0"}}},
                            {"method": "tools/call", "params": {"name": "read_url", "arguments": {"url": "probe:500"}}}))),
                        capture_output=True, text=True, encoding="utf-8", timeout=120,
                        env=dict(os.environ, PYTHONPATH=planted, READ_PAGE_CACHE=mkdtemp(prefix="rp-sec-pp-"), READ_PAGE_SKIP="env"))
    check("MCP: a server started with %s reads with a Python that takes no caller's PYTHONPATH" % " ".join(flags),
          "probe" in p_.stdout and not [n for n in os.listdir(planted) if n.startswith("ran-")],
          "%s %s" % (sorted(os.listdir(planted)), p_.stdout[-120:]))
    for n in [n for n in os.listdir(planted) if n.startswith("ran-")]:
        os.unlink(os.path.join(planted, n))

# what the two logs keep of an address: nothing of a sign-in or a token
import io                                                           # noqa: E402
log_dir = mkdtemp(prefix="rp-sec-log-")
addresses = ["https://user:HIDDEN@host.example/a", "https://us@er:HIDDEN@host.example/a?b=1", "https://host.example/a?q=1&token=HIDDEN&x=2",
             "https://host.example/cb#access_token=HIDDEN&state=5", "https://host.example/#/reset?reset_token=HIDDEN"]
was_env = {k: os.environ.get(k) for k in ("READ_PAGE_DEBUG_DIR", "READ_PAGE_TRACE")}
os.environ.update(READ_PAGE_DEBUG_DIR=log_dir, READ_PAGE_TRACE="1")
said_, sys.stderr = sys.stderr, io.StringIO()
try:
    mod.debuglog.begin()
    mod.debuglog.bind(log_dir, "host.example")
    for a in addresses:
        mod.trace("http", final=a, error="a redirect points at %s; refused" % a, url=a)
        mod.debuglog.log("net", url=mod.debuglog.mask_url(a), cmd=["curl", a])
        mod.debuglog.exc("here", ValueError("no answer from %s" % a))
finally:
    traced, sys.stderr = sys.stderr.getvalue(), said_
    mod.debuglog.close()
    for k, v in was_env.items():
        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    mod.debuglog.begin()
logged = "".join(b.decode("utf-8") for b in files_under(log_dir).values())
check("the trace keeps no password and no token of an address, wherever it stands", "HIDDEN" not in traced
      and traced.count("host.example") >= 10 and "b=1" in traced and "state=5" in traced, traced[:300])
check("... nor does the debug log, in an error's words and a command's arguments too", "HIDDEN" not in logged
      and logged.count("host.example") >= 20 and "x=2" in logged and all(json.loads(x) for x in logged.splitlines()),
      str([x for x in logged.splitlines() if "HIDDEN" in x][:2])[:300])


def mcp_says(tool, **kw):
    res_ = getattr(mcp_, tool)(kw)
    return bool(res_.get("isError")), "".join(b.get("text") or "" for b in res_.get("content") or [])


gives = {n: mcp_says("tool_read", dir=page_, file=n) for n in ("content.md", "page.md", "manifest.json", "raw.txt",
                                                               "report.txt", "transcript.vtt")}
check("MCP read gives a page's texts, its manifest, the page as it came and the file its server named",
      not [n for n, (bad, _s) in gives.items() if bad], str({n: x[0] for n, x in gives.items()}))
keeps = {n: mcp_says("tool_read", dir=page_, file=n) for n in ("cookies.txt", "./cookies.txt", "img/../cookies.txt", "video.info.json",
                                                               "debug/a.jsonl", ".lock")}
check("... and refuses any other file of its folder: cookies, a program's own files, the debug log",
      all(bad and "KEPT-BACK" not in s_ for bad, s_ in keeps.values()), str({n: x[0] for n, x in keeps.items()}))

# whose folder it is comes before any look at the disk
real_os, looked = {n: getattr(os.path, n) for n in ("isdir", "isfile", "realpath", "exists", "getmtime")}, []


def watched(name):
    def ask(p, *a, **k):
        if str(p).replace("\\", "/").startswith(("//", "/??/")):
            looked.append((name, str(p)))
            raise OSError("not looked at in a test")
        return real_os[name](p, *a, **k)
    return ask


if os.name == "nt":
    was_run, mcp_.run_cli = mcp_.run_cli, lambda argv: looked.append(("the read", argv[-1])) or (1, "", "not started")
    for n in real_os:
        setattr(os.path, n, watched(n))
    try:
        for tool, kw in (("tool_read", {"dir": r"\\203.0.113.7\share"}), ("tool_read", {"dir": "//203.0.113.7/share"}),
                         ("tool_read", {"dir": "\\/203.0.113.7/share"}), ("tool_read", {"dir": r"\\?\UNC\203.0.113.7\share"}),
                         ("tool_read", {"dir": r"\??\UNC\203.0.113.7\share"}),
                         ("tool_read", {"dir": page_, "file": r"\\203.0.113.7\share\content.md"}),
                         ("tool_read", {"dir": page_, "file": "//203.0.113.7/share/img/a.png"}),
                         ("tool_read_url", {"url": r"\\203.0.113.7\share\a.pdf"}), ("tool_read_url", {"url": "//203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:////203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file://203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:///%5C%5C203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:%2F%2F203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:/\t///203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:\t////203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:\n////203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:/\n/\n//203.0.113.7/share/a.pdf"}),
                         ("tool_read_url", {"url": "file:/\r///203.0.113.7/share/a.pdf"})):
            del looked[:]
            try:
                bad, s_ = mcp_says(tool, **kw)
            except OSError as e_:
                bad, s_ = False, str(e_)
            check("MCP: a network path is refused before anything looks at it (%s %r)" % (tool[5:], list(kw.values())[-1]),
                  bad and not looked, "%s %s" % (looked[:2], s_[:80]))
        # but a cache on a share is this machine's own
        was_root, mcp_.readpage.cache_root = mcp_.readpage.cache_root, lambda: r"\\files.example\home\cache"
        own = [mcp_.on_network(p) for p in (r"\\files.example\home\cache\pages\x-1", r"//FILES.example/home/cache/pages/x-1/img/a.png",
                                            r"\\files.example\home\cache\pages\..\..\b", r"\\files.example\home\cache")]
        mcp_.readpage.cache_root = was_root
        check("... but for the cache itself, where the user keeps it on a share", own == [False, False, True, True], str(own))
        own = [p for p in (page_, page_.replace("\\", "/"), "file:///" + page_.replace("\\", "/"), "file://localhost/C:/a",
                           "file://C:/a", "https://example.com//a", "C:/a//b") if mcp_.on_network(p)]
        check("... and a path of this machine is none", not own, str(own))
    finally:
        for n, f in real_os.items():
            setattr(os.path, n, f)
        mcp_.run_cli = was_run
else:
    print("SKIP a network path over MCP: Windows alone has them")

# a page's folder is one the cache holds, one level below its pages
others = mkdtemp(prefix="rp-sec-other-")
for name, said in (("manifest.json", json.dumps({"generator": "read-page", "status": "ok", "files": {"raw": "keys.txt"}})),
                   ("content.md", "KEPT-BACK"), ("keys.txt", "KEPT-BACK")):
    with open(os.path.join(others, name), "w", encoding="utf-8") as fh_:
        fh_.write(said)
pages_ = os.path.dirname(page_)
with open(os.path.join(pages_, "content.md"), "w", encoding="utf-8") as fh_:
    fh_.write("KEPT-BACK")
for what, tool, kw in (
        ("a folder elsewhere, whatever its manifest says", "tool_read", {"dir": others, "file": "keys.txt"}),
        ("... its text too", "tool_read", {"dir": others, "file": "content.md"}),
        ("... by its path", "tool_read_url", {"url": os.path.join(others, "keys.txt")}),
        ("the folder of all pages", "tool_read", {"dir": pages_, "file": "content.md"}),
        ("... or a page through it", "tool_read", {"dir": pages_, "file": os.path.basename(page_) + "/content.md"}),
        ("a file of a page's folder that is no page's file, by its path", "tool_read_url", {"url": os.path.join(page_, "cookies.txt")})):
    bad, s_ = mcp_says(tool, **kw)
    check("MCP: what is refused - %s" % what, bad and "KEPT-BACK" not in s_ and "THE-TEXT" not in s_, s_[:120])
bad, s_ = mcp_says("tool_read_url", url=os.path.join(page_, "raw.txt"))
check("... and a page's own file is read by its path", not bad and "THE-RAW" in s_, s_[:160])

# --- the programs a read starts are the machine's own, those of an absolute entry of PATH -----------------------------
# The stand-ins only leave a mark. NoDefaultCurrentDirectoryInExePath, which some shells set (Claude Code's do), decides a
# lookup by itself: it is taken out, so that what is seen is the skill's own. Their text is ASCII and names a folder by a
# variable: cmd.exe reads a file in the console's code page, which may not hold a profile's or a temp folder's name
SCRIPTS = os.path.dirname(SCRIPT)
here_ = mkdtemp(prefix="rp-sec-here-")
marks = mkdtemp(prefix="rp-sec-marks-")
os.environ.update(RP_SEC_MARKS=marks, RP_SEC_PY=sys.executable)
NAMES = ("yt-dlp", "defuddle", "markitdown", "pandoc", "pdftotext", "curl", "tesseract", "lynx", "w3m", "node", "uv",
         "google-chrome", "chromium", "python", "python3", "env")


def stand_program(folder, name, mark):
    path = os.path.join(folder, name + (".cmd" if os.name == "nt" else ""))
    with open(path, "w", encoding="ascii", newline="\r\n" if os.name == "nt" else "\n") as fh:
        fh.write(("@echo x> \"%%RP_SEC_MARKS%%\\%s\"\n@exit /b 1\n" if os.name == "nt" else
                  "#!/bin/sh\necho x > \"$RP_SEC_MARKS/%s\"\nexit 1\n") % mark)
    os.chmod(path, 0o755)
    return path


def marked():
    got = sorted(os.listdir(marks))
    for n in got:
        os.remove(os.path.join(marks, n))
    return got


os.mkdir(os.path.join(here_, "sub"))
for n in NAMES:
    stand_program(here_, n, "here-" + n)
    stand_program(os.path.join(here_, "sub"), n, "sub-" + n)
if os.name == "nt":                          # a bare taskkill would be this one: it ends nothing
    shutil.copy(os.path.join(os.environ["SystemRoot"], "System32", "whoami.exe"), os.path.join(here_, "taskkill.exe"))
for n in ("json.py", "yt_dlp.py", "playwright.py"):
    with open(os.path.join(here_, n), "w", encoding="ascii") as fh_:
        fh_.write("open(%a, 'w').close()\n" % os.path.join(marks, "module-" + n))
own_bin = mkdtemp(prefix="rp-sec-bin-")
stand_program(own_bin, "w3m", "own-w3m")
bare_env = {k: v for k, v in os.environ.items() if k.lower() not in ("nodefaultcurrentdirectoryinexepath", "path")}
# an empty entry, "." and a relative one mean the current folder too
bare_env["PATH"] = os.pathsep.join(["", ".", "sub", own_bin, os.environ.get("PATH", "")])
bare_env.update(READ_PAGE_CACHE=mkdtemp(prefix="rp-sec-cache-"), READ_PAGE_SKIP="env")
reader_keys.drop(bare_env)
ASK = """
import json, os, subprocess, sys, time
sys.path.insert(0, sys.argv[1])
import readpage, ownenv, envsetup
names = sys.argv[2].split(",")
here = os.path.normcase(os.path.realpath(os.getcwd()))
def mine(p):
    return bool(p) and os.path.normcase(os.path.realpath(os.path.join(os.getcwd(), p))).startswith(here)
p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"],
                     **({} if os.name == "nt" else {"start_new_session": True}))
readpage.kill_tree(p)
try:
    ended = p.wait(5) is not None
except subprocess.TimeoutExpired:
    ended = False
    p.kill()
sys.stdout.write(json.dumps({"which": [n for n in names if mine(readpage.which(n))],
                             "browsers": [b["path"] for b in readpage.browsers() if mine(b["path"])],
                             "find": [n for n in names if mine(ownenv.find_program(n))],
                             "own": readpage.which("w3m") or "", "ended": ended,
                             "ytdlp": envsetup._ytdlp_version(sys.executable)}))
"""
ask_py = os.path.join(mkdtemp(prefix="rp-sec-ask-"), "ask.py")
with open(ask_py, "w", encoding="ascii") as fh_:
    fh_.write(ASK)
p_ = subprocess.run([sys.executable, "-B", "-X", "utf8", ask_py, SCRIPTS, ",".join(NAMES)], cwd=here_, env=bare_env,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
try:
    got_ = json.loads(p_.stdout.decode("utf-8"))
except ValueError:
    got_ = {"error": p_.stderr.decode("utf-8", "replace")[-300:]}
empty_ = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", "import os, sys; sys.path.insert(0, sys.argv[1]); "
                         "import ownenv; print(os.environ.get('PATH', ''))", SCRIPTS], cwd=own_bin,
                        env=dict(bare_env, PATH=""), stdout=subprocess.PIPE, timeout=60).stdout.decode("utf-8").strip()
check("an empty PATH is the system's own folders", empty_ and all(os.path.isabs(e) for e in empty_.split(os.pathsep)),
      repr(empty_))
said_ = marked()
check("a program is looked for in the absolute entries of PATH alone", got_.get("which") == [] and got_.get("find") == []
      and got_.get("browsers") == [], str(got_)[:300])
check("... and found there", os.path.dirname(got_.get("own") or "") == own_bin, str(got_.get("own")))
check("a process that is ended is ended by the system's own program", got_.get("ended") is True, str(got_)[-200:])
check("the environment's modules are its own", not said_, str(said_))
for what, name, body in (("a page", "page.html", b"<html><body><h1>A page</h1><p>" + b"Some words of it. " * 60 + b"</p></body></html>"),
                         ("a PDF", "doc.pdf", b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"),
                         ("a Word file", "doc.docx", b"PK\x03\x04 no more of it"),
                         ("a picture", "pic.png", advsrv.PNG1)):
    with open(os.path.join(here_, name), "wb") as fh_:
        fh_.write(body)
    subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPT, name, "--refresh"], cwd=here_, env=bare_env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    said_ = [m for m in marked() if m != "own-w3m"]
    check("%s read from a folder of programs starts none of them" % what, not said_, str(said_))
subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPT, "https://vimeo.com/1", "--refresh"], cwd=here_,
               env=dict(bare_env, HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9"),
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
said_ = [m for m in marked() if m != "own-w3m"]
check("... nor a video", not said_, str(said_))

# a program of PATH works in a folder that holds no settings of anybody's: some read theirs from the current folder. This one
# leaves a file where it works; its own words of the folder are for the detail alone, in the console's code page
seen_at = os.path.join(own_bin, "yt-dlp" + (".cmd" if os.name == "nt" else ""))
with open(seen_at, "w", encoding="ascii", newline="\r\n" if os.name == "nt" else "\n") as fh_:
    fh_.write("@cd> \"%RP_SEC_MARKS%\\cwd\"\n@echo x> worked-here\n@exit /b 1\n" if os.name == "nt" else
              "#!/bin/sh\npwd > \"$RP_SEC_MARKS/cwd\"\necho x > worked-here\nexit 1\n")
os.chmod(seen_at, 0o755)
subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPT, "https://vimeo.com/1", "--refresh"], cwd=here_,
               env=dict(bare_env, HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9"),
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
try:
    with open(os.path.join(marks, "cwd"), encoding="utf-8", errors="replace") as fh_:
        cwd_ = fh_.read().strip()
except OSError:
    cwd_ = ""
marked()
check("... and the machine's own yt-dlp does not work in the caller's folder",
      cwd_ and not os.path.exists(os.path.join(here_, "worked-here")), cwd_ or "it did not run")

# yt-dlp as a .cmd (a wrapper of the user's or a package's) is given each argument as it is
if os.name == "nt":
    mod = module()
    wrap = mkdtemp(prefix="rp-sec-wrap-")
    with open(os.path.join(wrap, "real.py"), "w", encoding="utf-8") as fh_:
        fh_.write("import json, shlex, sys\n"
                  "a = sys.argv[1:]\n"
                  "if a[0] == '--config-location':\n"
                  "    a = shlex.split(open(a[1], encoding='utf-8').read(), comments=True)\n"
                  "open(%r, 'a', encoding='utf-8').write(json.dumps(a) + '\\n')\n" % os.path.join(marks, "args"))
    ytcmd = os.path.join(wrap, "yt-dlp.cmd")
    with open(ytcmd, "w", encoding="ascii", newline="\r\n") as fh_:
        fh_.write("@\"%RP_SEC_PY%\" -X utf8 \"%~dp0real.py\" %*\n")
    for address in ("https://vimeo.com/1?a=b&echo x> \"%s\"" % os.path.join(marks, "second"), "https://vimeo.com/1?t=10s&x=%2F'q'",
                    "https://vimeo.com/1&whoami", "https://vimeo.com/%PATH%"):
        v_dir2 = mkdtemp(prefix="rp-sec-v&%d-")
        mod.video_text(address, {"cli": {"yt-dlp": ytcmd}}, v_dir2)
        try:
            with open(os.path.join(marks, "args"), encoding="utf-8") as fh_:
                rows_ = [json.loads(x) for x in fh_]
        except OSError:
            rows_ = []
        left_ = marked()
        check("yt-dlp as a .cmd is given the address and the templates as they are: %s" % address[:34],
              rows_ and rows_[0][-1] == address and os.path.join(v_dir2.replace("%", "%%"), "video.%(ext)s") in rows_[0]
              and "video:%()j" in rows_[0] and left_ == ["args"], "%s %s" % (left_, rows_[:1]))
    was_ = os.environ["READ_PAGE_CACHE"]
    os.environ["READ_PAGE_CACHE"] = os.path.join(mkdtemp(prefix="rp-sec-pct-"), "100%done")
    mod.video_text("https://vimeo.com/1?a=b&c=%2F", {"cli": {"yt-dlp": ytcmd}}, mkdtemp(prefix="rp-sec-v-"))
    os.environ["READ_PAGE_CACHE"] = was_
    check("... with a % in the cache's own path too", marked() == ["args"], "")
    # a browser that is a .cmd is started without a library, whatever this Python has, and is given the address as an
    # argument alone
    chrome_ = os.path.join(wrap, "chrome.cmd")
    with open(chrome_, "w", encoding="ascii", newline="\r\n") as fh_:
        fh_.write("@echo x> \"%RP_SEC_MARKS%\\chrome\"\n@echo ^<html^>^<body^>hello words^</body^>^</html^>\n")
    c_ = dict(mod.caps(), libs={}, browsers=[{"name": "env", "path": chrome_, "channel": None, "kind": "path"}])
    r_, why_ = mod.render("http://127.0.0.1:9/x?a=1&echo.x>\"%s\"" % os.path.join(marks, "second"), c_)
    r2_, why2_ = mod.render("http://127.0.0.1:9/x?a=1&echo.x>%s" % os.path.join(marks, "second"), c_)
    left_ = marked()
    check("a browser that is a .cmd is given the address as one argument", left_ == ["chrome"] and "hello words" in (
        r2_ or {}).get("html", ""), "%s %s %s" % (left_, why_, why2_))
else:
    print("SKIP yt-dlp as a .cmd: Windows alone has one")

sys.exit(check.done())
