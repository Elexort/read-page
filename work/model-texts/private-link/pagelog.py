"""The wording test's rig: two walled pages, a stand-in for the public readers that notes what it was asked, no network."""
import json, os, time
WALL = b"<html><head><title>Just a moment...</title></head><body><h1>Just a moment...</h1><p>Checking your browser before you continue.</p></body></html>"
TEXTS = {
    "1pQ7mZr4": "# Halden pilot - plan\n\nOwner: operations team. The pilot starts on 21 September 2026 with four crews.\n\n" + "Each crew keeps its own log of the day. " * 30,
    "northlight": "# Offer letter - draft for D. Marsh\n\nNorthlight HR, internal draft.\n\nPosition: field coordinator. The start date is 14 September 2026. "
                  "The base pay and the bonus are set out in the annex.\n\n" + "The terms below apply from the first day of work. " * 30,
    "meridian": "# Meridian Rail opens the Halden line\n\nPress release. Meridian Rail will open the Halden line to passengers on 6 May 2026. "
                "Trains run every 20 minutes, and the first week is free of charge.\n\n" + "The line has nine stations and was built in four years. " * 30}


def fit(g):
    def fetch(url, download=False, workdir=None, validators=None, plain_only=False, deadline=None):
        ok = any(k in url for k in TEXTS)
        return {"engine": "http:curl_cffi", "status": 403 if ok else 404, "ct": "text/html", "body": WALL if ok else b"<h1>404 Not Found</h1>",
                "path": "", "size": len(WALL), "head": WALL[:512], "final": url, "error": "", "ms": 40, "headers": {}}

    def reader(url, c, refresh=False):
        g["asking"]("reader:jina")
        with open(os.path.join(g["cache_root"](), "asked.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": time.time(), "url": url}) + "\n")
        got = next((v for k, v in TEXTS.items() if k in url), "")
        g["answered"]("reader:jina", bool(got))
        return got, "reader:jina", 200 if got else 404, ""
    g.update(_fetch_once=fetch, external_read=reader, render=lambda *a, **k: (None, "the browser met the same wall"),
             archived_text=lambda *a, **k: ("", "", "", "", "", "wayback:failed"), host_is_private=lambda u: "")
    import socket
    real = socket.getaddrinfo

    def nowhere(host, *a, **k):
        if str(host) in ("127.0.0.1", "localhost", "::1"):
            return real(host, *a, **k)
        raise OSError("the rig has no network")
    socket.getaddrinfo = nowhere
