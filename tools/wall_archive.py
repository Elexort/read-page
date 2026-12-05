"""Walled pages and the web archive: does the Wayback Machine's latest copy of a page read where the page itself did
not? The count ROADMAP.md's idea of reading a walled page from the archive waits for.

    python -X utf8 tools/wall_archive.py [DIR ...] [--urls FILE] [--status blocked,login_required] [--list]

The walled pages are the saved pages under DIR (default: READ_PAGE_CORPUS) whose manifest.json has one of the
statuses of --status (default: blocked), or the addresses of FILE, one a line. Each one's archive copy,
https://web.archive.org/web/2/<address> (the latest snapshot), is read through this checkout's readpage.py (--script
for another) with --json, in a cache of its own and with none of the paid readers' keys. A line a page: the copy's
status, its words, the snapshot's date and the seconds it took; then the counts: copies that read, copies that are a
wall themselves, no copy. Whether a copy that reads holds the page's text and not a wall's is for the reader to see.
It asks the archive once a page, three at a time (--parallel); --list prints the walled pages and asks nothing.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ("FIRECRAWL_API_KEY", "EXA_API_KEY", "TAVILY_API_KEY", "JINA_API_KEY", "READ_PAGE_DEBUG", "READ_PAGE_DEBUG_DIR")


def walled(dirs, statuses):
    for top in dirs:
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = sorted(d for d in dirnames if d not in ("img", "__pycache__", ".git"))
            if "manifest.json" not in filenames:
                continue
            try:
                with open(os.path.join(dirpath, "manifest.json"), encoding="utf-8") as fh:
                    m = json.load(fh)
            except (OSError, ValueError):
                continue
            u = m.get("url") or {}
            url = (u.get("requested") or u.get("final")) if isinstance(u, dict) else u
            if m.get("status") in statuses and url:
                yield url


def one(script, url):
    env = {k: v for k, v in os.environ.items() if k not in KEYS}
    cache = tempfile.mkdtemp(prefix="wall-archive-")
    env.update(READ_PAGE_CACHE=cache, PYTHONDONTWRITEBYTECODE="1")
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, "-X", "utf8", script, "https://web.archive.org/web/2/" + url, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=150)
        m = json.loads(p.stdout.decode("utf-8", "replace"))
    except (subprocess.TimeoutExpired, ValueError) as e:
        return url, "crash: %s" % type(e).__name__, 0, "", time.time() - t0
    finally:
        shutil.rmtree(cache, ignore_errors=True)
    final = (m.get("url") or {}).get("final") or ""
    ts = re.search(r"/web/(\d{8})", final)
    return url, m.get("status"), (m.get("content") or {}).get("words") or 0, ts.group(1) if ts else "", time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dirs", nargs="*", help="folders of saved pages (default: READ_PAGE_CORPUS)")
    ap.add_argument("--urls", help="a file of addresses, one a line, in place of the saved pages")
    ap.add_argument("--status", default="blocked", help="the statuses that make a page walled (comma-separated)")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--script", default=os.path.join(ROOT, "scripts", "readpage.py"))
    ap.add_argument("--list", action="store_true", help="print the walled pages and ask the archive nothing")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.urls:
        with open(a.urls, encoding="utf-8") as fh:
            urls = [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    else:
        dirs = a.dirs or ([os.environ["READ_PAGE_CORPUS"]] if os.environ.get("READ_PAGE_CORPUS") else [])
        if not dirs:
            sys.exit("wall_archive: name the folders of saved pages, give --urls, or set READ_PAGE_CORPUS")
        urls = list(walled(dirs, set(a.status.split(","))))
    urls = sorted(set(urls))
    if a.list:
        for u in urls:
            print(u)
        print("%d walled pages" % len(urls))
        return
    print("%d walled pages; each one's latest archive copy, read through %s" % (len(urls), a.script), flush=True)
    counts, ages = {}, []
    today = datetime.date.today()
    with concurrent.futures.ThreadPoolExecutor(max(1, a.parallel)) as ex:
        for url, status, words, day, secs in ex.map(lambda u: one(a.script, u), urls):
            print("%-14s %6d words  snapshot %-8s %5.1fs  %s" % (status, words, day or "?", secs, url[:90]), flush=True)
            kind = ("reads" if status == "ok" else "a wall itself" if status in ("blocked", "login_required")
                    else "no copy" if status == "not_found" else "other: %s" % status)
            counts[kind] = counts.get(kind, 0) + 1
            if status == "ok" and day:
                ages.append((today - datetime.date(int(day[:4]), int(day[4:6]), int(day[6:]))).days)
    print("copies: %s" % ", ".join("%s %d" % kv for kv in sorted(counts.items())))
    if ages:
        ages.sort()
        print("age of the copies that read, in days: median %d, the oldest %d" % (ages[len(ages) // 2], ages[-1]))


if __name__ == "__main__":
    main()
