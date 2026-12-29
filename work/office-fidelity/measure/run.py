"""One way of reading over the files of O/files.json (its paths are relative to O).
python -X utf8 run.py O WAY SCRIPTS [KIND...]    SCRIPTS: the scripts/ folder of the read-page to measure
O/out/WAY/ID/: answer.txt, content.md, manifest.json, run.json (a whole read), core.md (the reader's own text, before its
long lines are cut). A file that has its run.json is passed over: delete the folder to read it again. At most 3 at once."""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

O, WAY, CODE = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
KINDS = sys.argv[4:]
KEYS = ("FIRECRAWL_API_KEY", "EXA_API_KEY", "TAVILY_API_KEY", "JINA_API_KEY", "PYTHONPATH")
ENV = dict((k, v) for k, v in os.environ.items() if k not in KEYS)
CORE = ("import sys,tempfile;sys.path.insert(0,sys.argv[1]);import readpage as r;p,k=sys.argv[2:4];"
        "t=r.doc_text(p,'rtf' if k=='rtf' else 'zip',r.caps(),tempfile.mkdtemp());"
        "sys.stdout.buffer.write(t[0].encode('utf-8','replace'))")


def one(f):
    out = "%s/out/%s/%s" % (O, WAY, f["id"])
    if os.path.exists(out + "/run.json"):
        return
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    path = "%s/%s" % (O, f["path"])
    env = dict(ENV, READ_PAGE_CACHE=O + "/cache-" + WAY)
    t = time.time()
    r = subprocess.run([sys.executable, "-X", "utf8", CODE + "/readpage.py", path, "--refresh"], env=env, capture_output=True,
                       timeout=150, stdin=subprocess.DEVNULL)
    sec = time.time() - t
    said = r.stdout.decode("utf8", "replace").replace("\r\n", "\n")
    open(out + "/answer.txt", "w", encoding="utf8", newline="\n").write(said)
    got = subprocess.run([sys.executable, "-X", "utf8", CODE + "/readpage.py", path, "--json"], env=env, capture_output=True,
                         timeout=150, stdin=subprocess.DEVNULL).stdout
    try:
        m = json.loads(got.decode("utf8", "replace"))
        folder = os.path.dirname(os.path.expanduser(m["files"]["content"])) if (m.get("files") or {}).get("content") else ""
    except ValueError:
        m, folder = {}, ""
    json.dump(m, open(out + "/manifest.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if folder and os.path.exists(folder + "/content.md"):
        shutil.copy(folder + "/content.md", out + "/content.md")
    if f["kind"] not in ("doc", "xls", "ppt", "epub"):
        c = subprocess.run([sys.executable, "-X", "utf8", "-c", CORE, CODE, path, f["kind"]], env=dict(env, READ_PAGE_SKIP="env"),
                           capture_output=True, timeout=150, stdin=subprocess.DEVNULL)
        open(out + "/core.md", "wb").write(c.stdout)
        if c.returncode:
            print(f["id"], "core:", c.stderr.decode("utf8", "replace")[-300:])
    json.dump({"rc": r.returncode, "sec": round(sec, 2)}, open(out + "/run.json", "w"))
    print(f["id"], round(sec, 2), r.returncode, said[:60].split("\n")[0], flush=True)


files = [f for f in json.load(open(O + "/files.json", encoding="utf8")) if not KINDS or f["kind"] in KINDS]
with ThreadPoolExecutor(3) as pool:
    list(pool.map(one, files))
