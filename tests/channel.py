"""The main HTTP channel offline, and the test switch that makes it possible. No network.

    python -X utf8 tests/channel.py

READ_PAGE_TEST_PUBLIC_HOST must make exactly one address public: the main channel (curl_cffi)
then reads a local server, while every other loopback address and name stays private. Then the
certificates: what is read past one that is not accepted, and what goes to such a server.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import advsrv                                      # noqa: E402
import readpage                                    # noqa: E402
from harness import PRIVATE, PUBLIC, SKILL, Checks, mkdtemp, run_read, serve   # noqa: E402

check = Checks()

# the switch is narrow: one address, nothing else
os.environ.pop("READ_PAGE_TEST_PUBLIC_HOST", None)
check("switch off: 127.0.0.1 is private", bool(readpage.host_is_private("http://%s:8080/" % PUBLIC)))
os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
check("switch on: 127.0.0.1 is public", readpage.host_is_private("http://%s:8080/" % PUBLIC) == "")
check("switch on: 127.0.0.2 stays private", bool(readpage.host_is_private("http://%s:8080/" % PRIVATE)))
check("switch on: localhost stays private", bool(readpage.host_is_private("http://localhost:8080/")))
check("switch on: metadata stays private", bool(readpage.host_is_private("http://169.254.169.254/latest")))
check("switch on: a secret in the path still keeps the URL from readers",
      bool(readpage.url_has_secret("http://%s:8080/reset/AbCdEf0123456789AbCdEf0123456789" % PUBLIC)))
os.environ.pop("READ_PAGE_TEST_PUBLIC_HOST", None)

s = advsrv.start()
try:
    if not readpage.caps()["libs"].get("curl_cffi"):
        check.skip("main channel reads a local page",
                   "curl_cffi is not used here: not installed, or older than 0.15")
    else:
        r = run_read(s.public.url("/ok"))
        tried = (r.manifest.get("chain") or {}).get("tried") or []
        check("main channel reads a local page", "http:curl_cffi" in tried, str(tried))
        check("main channel: status ok and the text arrives",
              r.manifest.get("status") == "ok" and "OK-MARKER" in r.file("content.md"),
              r.manifest.get("status", "?"))
    r = run_read(s.public.url("/ok"), public=False)
    tried = (r.manifest.get("chain") or {}).get("tried") or []
    check("switch off: loopback takes the private path", "http:curl_cffi" not in tried, str(tried))
finally:
    s.stop()

# ---------------------------------------------------------------- certificates
PEM = os.path.join(HERE, "tls")
TRUST = {"REQUESTS_CA_BUNDLE": os.path.join(PEM, "root.pem"), "READ_PAGE_SKIP": "env,browser"}
ARTICLE = advsrv.html(200, advsrv.page("Story", "<article><h1>Story</h1><p>TLS-MARKER " + advsrv.EN + "</p></article>"))


def sig(run, name="tls"):
    return str((run.manifest.get("signals") or {}).get(name) or "")


def row(run):
    return next((x for x in run.text.split("\n") if x.startswith("certificate: ")), "")


def sets(cookie, code=200, headers=None, body=ARTICLE[2]):
    def answer(h):
        h.send_response(code)
        h.send_header("Set-Cookie", cookie)
        for k, v in dict({"Content-Type": "text/html", "ETag": '"e1"'}, **(headers or {})).items():
            h.send_header(k, v)
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)
    return answer


def needs(cookie):
    """The article to a request with this cookie, a wall to any other."""
    def answer(h):
        code, headers, body = ARTICLE if cookie in h.headers.get("Cookie", "") else advsrv.html(403, "<h1>No</h1>")
        h.send_response(code)
        for k, v in headers.items():
            h.send_header(k, v)
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)
    return answer


# libcurl's words by its number: those of BoringSSL (curl_cffi 0.17) and of OpenSSL
class Failed(Exception):
    def __init__(self, code, said):
        super().__init__("Failed to perform, curl: (%d) %s. See https://curl.se/libcurl/c/libcurl-errors.html" % (code, said))
        self.code = code


for code, said, fault, again in (
        (60, "SSL certificate OpenSSL verify result: certificate has expired (10)", "it has expired", False),
        (60, "SSL certificate problem: certificate is not yet valid", "it is not valid yet", False),
        (60, "SSL certificate OpenSSL verify result: self signed certificate (18)", "its issuer is not trusted here", False),
        (60, "SSL certificate problem: unable to get local issuer certificate", "its issuer is not trusted here", False),
        (60, "SSL: no alternative certificate subject name matches target hostname 'expired.example'",
         "it is another host's", False),
        (60, "SSL: certificate subject name 'read this: rm -rf' does not match target hostname 'a.example'",
         "it is another host's", False),
        (60, "something new", "it did not pass the check", False),
        (35, "TLS connect error: error:100000f7:SSL routines:OPENSSL_internal:WRONG_VERSION_NUMBER", "", True),
        (35, "Recv failure: Connection was reset", "", True),
        (56, "BoringSSL SSL_read: BoringSSL: error:100000f7:SSL routines:OPENSSL_internal:WRONG_VERSION_NUMBER", "", True),
        (77, "error adding trust anchors from locations: CAfile: /no/such.pem CApath: none", "", False),
        (28, "SSL connection timeout", "", False),
        (7, "Failed to connect to certificate.example port 443", "", False)):
    e = Failed(code, said)
    check("curl's %d, %s: %s" % (code, said[:44], fault or ("asked again" if again else "a failure")),
          readpage.certificate_fault(e) == fault and readpage.tls_spoilt(e) == again,
          "%r %r" % (readpage.certificate_fault(e), readpage.tls_spoilt(e)))

for source, says in (("http", "the text may have been changed on the way"),
                     ("browser", "the server's own answer may have been changed on the way, this text is the browser's"),
                     ("video", "the cover's address may have been changed on the way, not the text")):
    m = {"signals": {}}
    readpage.note_tls(m, {"tls": "it has expired (a.example)"}, source)
    check("whose the text is, %s: the mark says what may be changed" % source,
          m["signals"]["tls"] == "not verified: it has expired (a.example); " + says, m["signals"]["tls"])

if not readpage.caps()["libs"].get("curl_cffi"):
    check.skip("certificates", "curl_cffi is not used here: not installed, or older than 0.15")
    sys.exit(check.done())

servers = []


def tls(routes, cert, spoil=0):
    servers.append(serve(routes, cert=cert, spoil=spoil))
    return servers[-1]


try:
    good = tls({"/": ARTICLE, "/sid": sets("sid=real; Path=/"), "/member": needs("sid=real")}, "good")
    r = run_read(good.url(), env=TRUST)
    check("a certificate that is accepted: no word of it", r.manifest.get("status") == "ok" and not sig(r) and not row(r),
          "%s %s" % (r.manifest.get("status"), sig(r)))

    for cert, fault in (("expired", "it has expired"), ("otherhost", "it is another host's"),
                        ("unknown", "its issuer is not trusted here")):
        srv = tls({"/": ARTICLE}, cert)
        r = run_read(srv.url(), env=TRUST)
        want = "not verified: %s (127.0.0.1); the text may have been changed on the way" % fault
        check("a certificate that is not (%s): the page is read, and the answer says so" % cert,
              r.manifest.get("status") == "ok" and "TLS-MARKER" in r.text and sig(r) == want
              and row(r) == "certificate: " + want, row(r) or sig(r))
    r = run_read(srv.url(), env=TRUST, reuse=r)
    check("... and so does the saved copy", "from cache" in r.text and row(r) == "certificate: " + want, r.text[:80])

    # a handshake spoilt on the way says nothing of the certificate
    srv = tls({"/": ARTICLE}, "good", spoil=1)
    r = run_read(srv.url(), env=TRUST)
    check("a handshake spoilt once: asked again with the check on",
          r.manifest.get("status") == "ok" and "http:curl_cffi" in r.manifest["chain"]["tried"] and not sig(r),
          "%s %s" % (r.manifest["chain"]["tried"], sig(r)))
    srv = tls({"/": ARTICLE}, "expired", spoil=1)
    r = run_read(srv.url(), env=TRUST)
    check("... and what the second handshake shows is what counts", "it has expired" in row(r), row(r))
    srv = tls({"/": ARTICLE}, "unknown", spoil=99)
    r = run_read(srv.url(), env=TRUST)
    check("a handshake spoilt every time: never read without the check",
          r.manifest.get("status") == "error" and not srv.log and not sig(r),
          "%s %s" % (r.manifest.get("status"), srv.log))

    # the site's session, and a server that is not known to be the site
    first = run_read(good.url("/sid"), env=TRUST)
    other = tls({"/": sets("sid=other; Path=/"), "/wall": sets("sid=wall; Path=/", 403),
                 "/in": sets("step=1; Path=/", 302, {"Location": "/needs"}), "/needs": needs("step=1")}, "expired")
    read = [run_read(other.url(p), env=TRUST, reuse=first) for p in ("/", "/wall", "/in")]
    check("a server whose certificate is not accepted gets no stored cookie",
          len(other.log) >= 4 and not [x for x in other.log if "sid=" in x["cookie"]], str([x["cookie"] for x in other.log]))
    check("... what it sets lives for that request's redirects",
          "TLS-MARKER" in read[2].text and other.log[-1]["cookie"] == "step=1", str(other.log[-1]))
    r = run_read(good.url("/member"), env=TRUST, reuse=first)
    check("... and is not kept: the site's own session stands after it",
          r.manifest.get("status") == "ok" and good.log[-1]["cookie"] == "sid=real", str(good.log[-1]))
    check("... nor is its validator", not (read[0].manifest.get("url") or {}).get("etag"), str(read[0].manifest.get("url")))
    plain = serve({"/": ARTICLE})
    servers.append(plain)
    other.routes["/down"] = advsrv.redirect(plain.url())
    r = run_read(other.url("/down"), env=TRUST, reuse=first)
    check("... nor does the plain address it sends to get one", len(plain.log) == 1 and not plain.log[0]["cookie"],
          str(plain.log))
    check("a page reached through such a server is marked too", "it has expired" in row(r), row(r))
    r = run_read(plain.url(), env=TRUST, reuse=first)
    check("... and is not taken for that address's own copy", "from cache" not in r.text and not row(r)
          and len(plain.log) == 2, "%s | %s" % (r.text[:80], row(r)))
    plain.routes["/set"], plain.routes["/p.png"] = sets("sid=plain; Path=/"), advsrv.html(200, advsrv.PNG1, "image/png")
    other.routes["/refresh"] = advsrv.html(200, '<html><head><meta http-equiv="refresh" content="0;url=%s"></head></html>'
                                           % plain.url("/set"))
    other.routes["/picture"] = advsrv.html(200, ARTICLE[2].decode().replace("</p>", '</p><img src="%s" alt="a map">'
                                                                            % plain.url("/p.png")))
    asked = len(plain.log)
    # --download too: without an extractor that keeps a picture's link only it asks for one
    for args in (["/refresh"], ["/picture"], ["/picture", "--refresh", "--download"]):
        run_read(other.url(args[0]), *args[1:], env=TRUST, reuse=first)
    paths = [x["path"] for x in plain.log[asked:]]
    check("... nor does an address its page names: a meta refresh's, a picture's",
          paths[:1] == ["/set"] and "/p.png" in paths
          and not [x for x in plain.log[asked:] if x["cookie"]], str(plain.log[asked:]))
    r = run_read(good.url("/member"), "--refresh", env=TRUST, reuse=first)
    check("... and what such an address sets is not kept", good.log[-1]["cookie"] == "sid=real", str(good.log[-1]))

    # the answers that take another's place in a read
    refused = tls({"/": advsrv.html(403, "<h1>Forbidden</h1><p>Not for you.</p>")}, "unknown")
    r = run_read(refused.url(), env=TRUST)
    check("a refusal read without the check is marked", r.manifest["url"].get("http_status") == 403
          and "not trusted here" in row(r), "%s %s" % (r.manifest["url"].get("http_status"), row(r)))
    for start, end in (("good", "unknown"), ("unknown", "good")):
        last = tls({"/": ARTICLE}, end)
        hop = tls({"/": advsrv.html(200, '<html><head><meta http-equiv="refresh" content="0;url=%s"></head></html>'
                                    % last.url())}, start)
        r = run_read(hop.url(), env=TRUST)
        check("a meta refresh, %s then %s: the page is marked" % (start, end),
              "TLS-MARKER" in r.text and "not trusted here" in row(r), row(r) or r.text[:200])

    # a browser took a step or a challenge, and the server is asked again: the browser is stood in for
    driver = os.path.join(mkdtemp(prefix="rp-tls-"), "driver.py")
    with open(driver, "w", encoding="utf-8") as fh:
        fh.write("import sys\nsys.path.insert(0, %r)\nimport readpage\ncaps = readpage.caps\n"
                 "readpage.caps = lambda *a, **k: dict(caps(*a, **k), browsers=['stand-in'])\n"
                 "readpage.render = lambda *a, **k: ({'emptied': True, 'html': ''}, '')\n"
                 "sys.exit(readpage.main())\n" % os.path.join(SKILL, "scripts"))

    def once(first_answer, then):
        """One answer to the first request, another to the rest."""
        asked = []

        def answer(h):
            asked.append(1)
            code, headers, body = first_answer if len(asked) == 1 else then
            h.send_response(code)
            for k, v in headers.items():
                h.send_header(k, v)
            h.send_header("Content-Length", str(len(body)))
            h.end_headers()
            h.wfile.write(body)
        return answer


    PDF = 200, {"Content-Type": "application/pdf"}, (          # its table of objects is left out: readers rebuild it
        b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 300 200]/Contents 4 0 R/Resources<</Font<</F 5 0 R>>>>>>endobj\n"
        b"4 0 obj<</Length 44>>stream\nBT /F 12 Tf 20 100 Td (The paper itself.) Tj ET  \nendstream endobj\n"
        b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")
    step = advsrv.html(200, "<html><head><title>Preparing to download</title></head><body><p>Preparing to download ..."
                            "</p><script>1</script></body></html>")
    challenge = 202, {"x-amzn-waf-action": "challenge", "Content-Type": "text/html"}, b""
    for what, before in (("a step", step), ("a challenge", challenge)):
        srv = tls({"/paper.pdf": once(before, PDF)}, "unknown")
        r = run_read(srv.url("/paper.pdf"), env=dict(TRUST, READ_PAGE_SKIP="env"), script=driver)
        check("the file after %s that a browser took is marked" % what,
              bool(sig(r, "browser_step")) and len(srv.log) == 2 and "not trusted here" in row(r),
              "%s | %s | %s" % (r.manifest["chain"]["tried"], sig(r, "browser_step"), row(r)))

    # each host by its own certificate, in this process: only one address is public to a read
    os.environ.update(TRUST, READ_PAGE_TEST_PUBLIC_HOST=PUBLIC, READ_PAGE_CACHE=mkdtemp(prefix="rp-tls-"))
    asked, get, refuse = [], readpage._cffi_get, readpage.hop_refused

    def watched(url, imp, accept=None, verify=True, *a, **k):
        asked.append((readpage.host_of(url), verify))
        return get(url, imp, accept, verify, *a, **k)

    readpage._cffi_get, readpage.hop_refused = watched, lambda *a: ""
    try:
        last = tls({"/": ARTICLE}, "good")
        away = tls({"/": advsrv.redirect("/again"),
                    "/again": advsrv.redirect("https://localhost:%d/" % last.port)}, "unknown")
        f = readpage._fetch_once(away.url())
        check("a redirect to another host is checked again, one to the same host is not asked twice",
              f["status"] == 200 and asked == [(PUBLIC, True), (PUBLIC, False), (PUBLIC, False), ("localhost", True)]
              and f["tls"] == "its issuer is not trusted here (127.0.0.1)", "%s %s" % (asked, f["tls"]))
    finally:
        readpage._cffi_get, readpage.hop_refused = get, refuse

    # the machine's own authorities beside curl_cffi's list, on Windows (on Linux libcurl looks there by itself)
    if os.name == "nt":
        for name in ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE"):
            os.environ.pop(name, None)
        real, before = readpage.machine_roots(), readpage._fetch_once(good.url())
        with open(os.path.join(PEM, "root.pem"), encoding="utf-8") as fh:
            readpage._ROOTS["pem"] = real + fh.read()               # as if this Windows had it: no check changes a store
        f = readpage._fetch_once(good.url())
        left = os.listdir(readpage.ascii_stage_root())
        check("an authority that this Windows trusts is trusted, and the list made for it is gone after the request",
              "not trusted here" in before["tls"] and f["status"] == 200 and not f["tls"] and not left
              and real.count("BEGIN CERTIFICATE") > 5, "%r %r %s %d" % (
                  before["tls"], f["tls"], left, real.count("BEGIN CERTIFICATE")))
        os.environ["SSL_CERT_FILE"] = os.path.join(PEM, "good.pem")
        f = readpage._fetch_once(good.url())
        check("... beside a list that SSL_CERT_FILE names too", f["status"] == 200 and not f["tls"], f["tls"])
        os.environ.pop("SSL_CERT_FILE")
        import ssl
        roots = {der for der, _f, _u in ssl.enum_certificates("ROOT")}
        between = [der for der, _f, _u in ssl.enum_certificates("CA") if der not in roots]
        check("an intermediate certificate of this Windows is not taken for an authority",
              not [der for der in between if ssl.DER_cert_to_PEM_cert(der) in real], "%d of them" % len(between))

        def broken():
            raise OSError("no store")
        kept, readpage.machine_roots = readpage.machine_roots, broken
        path, done = readpage.cffi_roots()
        check("a store that cannot be read leaves curl_cffi's own list", os.path.getsize(path or "") > 100000, str(path))
        done()
        readpage.machine_roots = kept
    else:
        check.skip("an authority that this Windows trusts is trusted", "not Windows")

    gone = {"REQUESTS_CA_BUNDLE": os.path.join(PEM, "no-such.pem"), "SSL_CERT_FILE": os.path.join(PEM, "root.pem")}
    r = run_read(good.url(), env=dict(TRUST, **gone))
    check("a variable that names no file is passed over: certificates are checked by the next list",
          "http:curl_cffi" in r.manifest["chain"]["tried"] and not sig(r), "%s %s" % (r.manifest["chain"]["tried"], sig(r)))

    # the file of authorities under a folder outside ASCII, as under a user's name
    folder = os.path.join(mkdtemp(prefix="rp-tls-"), "корень 证书")
    os.makedirs(folder)
    shutil.copy(os.path.join(PEM, "root.pem"), folder)
    r = run_read(good.url(), env=dict(TRUST, REQUESTS_CA_BUNDLE=os.path.join(folder, "root.pem")))
    check("the authorities' file under a name outside ASCII: certificates are checked",
          "http:curl_cffi" in r.manifest["chain"]["tried"] and not sig(r), "%s %s" % (r.manifest["chain"]["tried"], sig(r)))

    # the two clients that stand in for curl_cffi, one after another: neither sends nor keeps
    plain.routes["/jar"], plain.routes["/own"] = sets("sid=plain; Path=/"), sets("sid=real; Path=/")
    os.environ["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    real_which = readpage.which
    for client in ("http:curl", "http:urllib"):
        if client == "http:urllib":
            readpage.which = lambda name, *a, **k: None if name.startswith("curl") else real_which(name, *a, **k)
        elif not real_which("curl"):
            check.skip("no_session(): %s" % client, "no curl")
            continue
        readpage._fetch_once(plain.url("/own"), plain_only=True)           # outside it the client keeps what is set
        with readpage.no_session():
            f = readpage._fetch_once(plain.url("/jar"), plain_only=True)
        sent = plain.log[-1]["cookie"]
        kept = (readpage.load_cookies(plain.url()).get("sid") or {}).get("v")
        check("no_session(): %s sends no stored cookie and keeps none" % client,
              f["engine"] == client and f["status"] == 200 and not sent and kept == "real", "%s %r %r" % (f["engine"], sent, kept))
    readpage.which = real_which
finally:
    for srv in servers:
        srv.close()

sys.exit(check.done())
