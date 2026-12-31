# Reads the pages of checks.json with every tool and looks for each page's facts in each tool's text.
#   check.py ref OUT [ids]     what a browser (Chrome) shows of each page, to write facts from: OUT/ID/ref.txt
#   check.py read OUT [ids]    every tool's text of each page: OUT/ID/TOOL.txt (a text that is there is not read again)
#   check.py count OUT         looks for the facts in each text and writes "held" into checks.json
#   check.py lines OUT ids     how many of the browser's lines of 4 words or more each text lacks (needs `ref`)
# Run with a Python that has playwright; the repository's root is found from this file. The tools:
#   ours         scripts/readpage.py --allow-external, no reader's key, its cache under OUT/_cache: the answer and content.md
#   fcl          Firecrawl Local (FCL, or the corpus's tools/firecrawl-local.exe), its cloud off, a home of its own
#   jina         https://r.jina.ai/ADDRESS, no key
#   trafilatura, readability, defuddle    each alone on the HTML the server gives (curl_cffi as Chrome)
#   pymupdf      PyMuPDF's plain text of a PDF     pandoc   pandoc's Markdown of an office file
#   ytdlp        yt-dlp's English subtitles of a video
# A page's "kind" is html (default), pdf, office, video or file (a PDF on this machine).
import glob, html as htmllib, json, os, re, subprocess, sys, threading, time, urllib.parse
import concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHECKS = os.path.join(HERE, "checks.json")
HOME = os.path.expanduser("~")
SKILL = os.path.join(HOME, ".read-page")
FCL = os.environ.get("FCL") or os.path.join(HOME, "read-page-dev", "corpus", "page-text", "tools", "firecrawl-local.exe")
ENVPY = (glob.glob(os.path.join(SKILL, "envs", "*", "Scripts", "python.exe")) or
         glob.glob(os.path.join(SKILL, "envs", "*", "bin", "python")))[0]
NODE = (glob.glob(os.path.join(SKILL, "envs", "*", "Lib", "site-packages", "playwright", "driver", "node*")) or ["node"])[0]
DEFUDDLE = os.path.join(SKILL, "npm", "node_modules", "defuddle", "dist", "cli.js")
CLEAN = {k: v for k, v in os.environ.items()
         if not k.endswith("_API_KEY") and not k.startswith(("READ_PAGE_", "FIRECRAWL_"))}
EXT = {"pdf": ".pdf", "file": ".pdf"}
HOSTS, HOSTS_LOCK = {}, threading.Lock()
JINA_LOCK, JINA_LAST = threading.Lock(), [0.0]


def load():
    with open(CHECKS, encoding="utf-8") as f:
        return json.load(f)


def put(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def get(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def host_lock(url):
    with HOSTS_LOCK:
        return HOSTS.setdefault(urllib.parse.urlsplit(url).netloc, threading.Lock())


def sh(cmd, env=None, timeout=200, data=None, cwd=None):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env or CLEAN, timeout=timeout,
                           input=data, cwd=cwd, **({} if data is not None else {"stdin": subprocess.DEVNULL}))
        return p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return "", "timeout"


def server_file(page, d):
    """The page or file as the server gives it: d/server.bin."""
    f = os.path.join(d, "server.bin")
    if not os.path.exists(f):
        code = ("import sys\nfrom curl_cffi import requests\n"
                "r=requests.get(sys.argv[1],impersonate='chrome',timeout=60,allow_redirects=True)\n"
                "open(sys.argv[2],'wb').write(r.content)\nprint(r.status_code, r.headers.get('content-type'))\n")
        out, err = sh([ENVPY, "-X", "utf8", "-c", code, page["url"], f], timeout=90)
        put(os.path.join(d, "server.txt"), out + err[-300:])
    return f


def ours(page, d, cache):
    url = page["url"]
    if page.get("kind") == "file":
        url = os.path.join(d, "local.pdf")
        with open(server_file(page, d), "rb") as a, open(url, "wb") as b:
            b.write(a.read())
    env = dict(CLEAN, READ_PAGE_CACHE=cache, READ_PAGE_SKIP="update", PYTHONDONTWRITEBYTECODE="1")
    t = time.time()
    out, err = sh([sys.executable, "-X", "utf8", os.path.join(ROOT, "scripts", "readpage.py"), url,
                   "--allow-external"], env)
    m = re.search(r"^files: (.+?) \(", out, re.M)
    folder = m.group(1) if m else ""
    content = get(os.path.join(folder, "content.md")) if folder else ""
    put(os.path.join(d, "ours_answer.txt"), out + ("\n[stderr] " + err[-500:] if err.strip() else "") +
        "\n[%.0f s]\n" % (time.time() - t))
    put(os.path.join(d, "ours_page.txt"), get(os.path.join(folder, "page.md")) if folder else "")
    put(os.path.join(d, "ours.txt"), out + "\n" + content)


def fcl(page, d, cache):
    env = dict(CLEAN, FIRECRAWL_LOCAL_HOME=os.path.join(os.path.dirname(cache), "_fchome"), FIRECRAWL_CLOUD="off",
               FIRECRAWL_CLI_CREDENTIALS=os.path.join(os.path.dirname(cache), "no-such-login.json"),
               FIRECRAWL_NO_TELEMETRY="1")
    out, err = sh([FCL, "scrape", page["url"]], env, 120)
    try:
        o = json.loads(out)
    except ValueError:
        o = {}
    o = o if isinstance(o, dict) else (o or [{}])[0]
    x = o.get("data", o)
    x = x.get("data", x)
    m = x.get("metadata") or {}
    put(os.path.join(d, "fcl_note.txt"), json.dumps(dict(http=m.get("statusCode"), warning=x.get("warning") or
        o.get("warning"), error=o.get("error") or m.get("error"), blocked=o.get("blocked") or x.get("blocked"),
        stderr=err[-300:]), ensure_ascii=False))
    put(os.path.join(d, "fcl.txt"), x.get("markdown") or "")


def jina(page, d, cache):
    with JINA_LOCK:
        time.sleep(max(0, JINA_LAST[0] + 6 - time.time()))
        JINA_LAST[0] = time.time()
    # by the curl program: the service answers Python's own client with a check page
    out, err = sh(["curl", "-s", "-m", "90", "-w", "\n[jina HTTP %{http_code}]", "https://r.jina.ai/" + page["url"]],
                  timeout=100)
    put(os.path.join(d, "jina.txt"), out if out.strip() else "[jina failed] " + err[-200:])


ENGINE = """
import sys, json
sys.path.insert(0, sys.argv[1])
import engines, intl
raw = open(sys.argv[3], 'rb').read()
m = __import__('re').search(rb'charset=["\\']?([\\w-]+)', raw[:4000])
try: html = raw.decode(m.group(1).decode() if m else 'utf-8', 'replace')
except LookupError: html = raw.decode('utf-8', 'replace')
sys.stdout.buffer.write(engines.RUN[sys.argv[2]](html, sys.argv[4]).encode('utf-8'))
"""


def engine(name):
    def run(page, d, cache):
        f = server_file(page, d)
        if name == "defuddle":
            src = os.path.join(d, "server.html")
            with open(f, "rb") as a, open(src, "wb") as b:
                b.write(a.read())
            out, err = sh([NODE, DEFUDDLE, "parse", src, "--markdown"], timeout=60)
        else:
            out, err = sh([ENVPY, "-X", "utf8", "-c", ENGINE, os.path.join(ROOT, "scripts"), name, f, page["url"]],
                          timeout=90)
        put(os.path.join(d, name + ".txt"), out)
    return run


def pymupdf(page, d, cache):
    code = ("import sys,pymupdf\nd=pymupdf.open(stream=open(sys.argv[1],'rb').read(),filetype='pdf')\n"
            "sys.stdout.buffer.write('\\n'.join(p.get_text() for p in d).encode('utf-8'))\n")
    out, err = sh([ENVPY, "-X", "utf8", "-c", code, server_file(page, d)], timeout=90)
    put(os.path.join(d, "pymupdf.txt"), out)


def pandoc(page, d, cache):
    ext = page["ext"]
    src = os.path.join(d, "server." + ext)
    with open(server_file(page, d), "rb") as a, open(src, "wb") as b:
        b.write(a.read())
    out, err = sh(["pandoc", src, "-f", ext, "-t", "gfm"], timeout=90)
    put(os.path.join(d, "pandoc.txt"), out or "[pandoc failed] " + err[-300:])


def ytdlp(page, d, cache):
    py = [ENVPY, "-X", "utf8", "-m", "yt_dlp"]
    out, err = sh(py + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "en,en-orig",
                        "--sub-format", "vtt", "-o", os.path.join(d, "yt"), page["url"]], timeout=90)
    lines = []
    for f in sorted(glob.glob(os.path.join(d, "yt*.vtt")))[:1]:
        for ln in get(f).splitlines():
            ln = htmllib.unescape(re.sub(r"<[^>]*>", "", ln)).strip()
            if ln and "-->" not in ln and not re.match(r"(WEBVTT|Kind:|Language:)", ln) and (not lines or ln != lines[-1]):
                lines.append(ln)
    put(os.path.join(d, "ytdlp.txt"), " ".join(lines) if lines else "[no subtitles] " + err[-300:])


def tools_for(page):
    kind = page.get("kind", "html")
    web = {"ours": ours, "fcl": fcl, "jina": jina}
    if kind == "file":
        return {"ours": ours, "pymupdf": pymupdf}
    if kind == "pdf":
        return dict(web, pymupdf=pymupdf)
    if kind == "office":
        return dict(web, pandoc=pandoc)
    web.update({n: engine(n) for n in ("trafilatura", "readability", "defuddle")})
    if kind == "video":
        web["ytdlp"] = ytdlp
    return web


def read(page, out, cache):
    d = os.path.join(out, page["id"])
    os.makedirs(d, exist_ok=True)
    for name, fn in tools_for(page).items():
        if os.path.exists(os.path.join(d, name + ".txt")):
            continue
        with host_lock(page["url"]):
            try:
                fn(page, d, cache)
            except Exception as e:
                print("fault", page["id"], name, repr(e)[:200], flush=True)
            if name in ("ours", "fcl") or name in ("trafilatura", "pymupdf", "pandoc"):
                time.sleep(3)
    print("read", page["id"], flush=True)


def ref(pages, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for p in pages:
            d = os.path.join(out, p["id"])
            os.makedirs(d, exist_ok=True)
            if os.path.exists(os.path.join(d, "ref.txt")) or p.get("kind", "html") not in ("html", "video"):
                continue
            t = ""
            try:
                c = b.new_context(viewport=dict(width=1280, height=900), user_agent="Mozilla/5.0 (Windows NT 10.0; "
                                  "Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36")
                g = c.new_page()
                g.goto(p["url"], timeout=25000, wait_until="load")
                g.wait_for_timeout(2500)
                g.evaluate("async()=>{for(let i=0;i<10;i++){scrollBy(0,900);await new Promise(r=>setTimeout(r,200))}}")
                g.wait_for_timeout(1000)
                t = g.inner_text("body", timeout=8000)
                c.close()
            except Exception as e:
                t = "[ref failed] %s" % str(e)[:200]
            put(os.path.join(d, "ref.txt"), t)
            print(p["id"], len(t.split()), flush=True)
        b.close()


def clean_text(t):
    """A fact is looked for in a text without Markdown's marks of emphasis, links and escapes, so that no tool loses
    a fact for its way of writing. Lines are kept."""
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:[^()\s]|\([^()]*\))*(?:\s+\"[^\"]*\")?\)", r"\1", t)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~])", r"\1", t)
    t = t.replace("`", "")
    t = re.sub(r"(?<![\w*\\])\*(?=[\w\[(])|(?<=[\w\])])\*(?![\w*])", "", t)
    t = re.sub(r"(?<![\w\\])_(?=[\w\[])|(?<=[\w\])])_(?![\w{])", "", t)
    t = t.replace("**", "").replace("\u00a0", " ").replace("\u202f", " ").replace("\u2009", " ")
    return re.sub(r"[ \t\r]+", " ", t)


def holds(raw, rx):
    """One fact in one text. By default the words may run over lines; "L:" keeps the lines (a row of a table, a line
    of its own), "R:" looks in the text as the tool gave it (an address), "!" asks that nothing matches."""
    mode = rx[:2] if rx[:2] in ("L:", "R:") else ""
    rx = rx[len(mode):]
    if rx.startswith("!"):
        return len(raw.split()) > 50 and not re.search(rx[1:], raw, re.I)
    if mode == "R:":
        return bool(re.search(rx, raw, re.I | re.M))
    text = clean_text(raw)
    if mode == "L:":
        return bool(re.search(rx, text, re.I | re.M))
    return bool(re.search(rx, re.sub(r"\s+", " ", text), re.I) or re.search(rx, raw, re.I))


def lines(pages, out):
    def norm(t):
        return re.sub(r"[\W_]+", "", t.lower())
    for p in pages:
        d = os.path.join(out, p["id"])
        ref = [ln for ln in get(os.path.join(d, "ref.txt")).splitlines() if len(ln.split()) >= 4]
        for name in list(tools_for(p)) + ["ours_page"]:
            t = norm(clean_text(get(os.path.join(d, name + ".txt"))))
            print(p["id"], name, "lacks", sum(norm(ln) not in t for ln in ref), "of", len(ref))


def count(data, out):
    for p in data["pages"]:
        d = os.path.join(out, p["id"])
        held = {}
        for name in list(tools_for(p)) + ["ours_page"]:
            f = os.path.join(d, name + ".txt")
            if os.path.exists(f):
                raw = get(f)
                # an answer that shows the whole page in place of the text: that is what the agent gets
                if name == "ours" and "the answer shows page.md" in get(os.path.join(d, "ours_answer.txt")):
                    raw += get(os.path.join(d, "ours_page.txt"))
                held[name] = [int(holds(raw, rx)) for _say, rx in p.get("facts", [])]
        if held and p.get("facts"):
            p["held"] = held
    # a fact a line, and each tool's marks on one line
    out_pages = []
    for p in data["pages"]:
        head = {k: v for k, v in p.items() if k not in ("facts", "held")}
        body = json.dumps(head, ensure_ascii=False)[1:-1]
        body += ',\n  "facts": [' + ",".join("\n   " + json.dumps(f, ensure_ascii=False) for f in p.get("facts", [])) + "]"
        if p.get("held"):
            body += ',\n  "held": {' + ", ".join('"%s": %s' % (k, json.dumps(v)) for k, v in p["held"].items()) + "}"
        out_pages.append(" {" + body + "}")
    put(CHECKS, '{"date": %s, "pages": [\n%s\n]}\n' % (json.dumps(data["date"]), ",\n".join(out_pages)))
    for p in data["pages"]:
        if p.get("held"):
            print("%-13s %s" % (p["id"], " ".join("%s %d/%d" % (k.replace("trafilatura", "traf").replace(
                "readability", "rdb").replace("defuddle", "dfd"), sum(v), len(v)) for k, v in p["held"].items())))


if __name__ == "__main__":
    what, out = sys.argv[1], os.path.abspath(sys.argv[2])
    try:
        import psutil
        psutil.Process().cpu_affinity(list(range(16)))
    except Exception:
        pass
    data = load()
    ids = sys.argv[3:]
    pages = [p for p in data["pages"] if not ids or p["id"] in ids]
    if what == "ref":
        ref(pages, out)
    elif what == "read":
        cache = os.path.join(out, "_cache")
        os.makedirs(cache, exist_ok=True)
        with cf.ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda p: read(p, out, cache), pages))
        print("DONE", flush=True)
    elif what == "lines":
        lines(pages, out)
    elif what == "count":
        count(data, out)
