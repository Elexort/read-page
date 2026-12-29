"""The way `light` over O/files.json: read-page's simple path with Firecrawl's anydoc as its document reader.
python -X utf8 light.py O KIT   KIT: the folder with skill/ and libs/. O/out/light/ID/: answer.txt, content.md, run.json."""
import json, os, re, shutil, subprocess, sys, time
O, KIT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
env = {k: v for k, v in os.environ.items() if k not in ("FIRECRAWL_API_KEY", "EXA_API_KEY", "TAVILY_API_KEY", "JINA_API_KEY")}
env.update(READ_PAGE_CACHE=O + "/cache-light", PYTHONPATH=KIT + "/libs", READ_PAGE_HEART="simple")
for f in json.load(open(O + "/files.json", encoding="utf8")):
    out = "%s/out/light/%s" % (O, f["id"])
    if os.path.exists(out + "/run.json"):
        continue
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out); t = time.time()
    r = subprocess.run([sys.executable, "-X", "utf8", KIT + "/skill/scripts/readpage.py", O + "/" + f["path"]], env=env, capture_output=True, timeout=150, stdin=subprocess.DEVNULL)
    said = r.stdout.decode("utf8", "replace").replace("\r\n", "\n"); open(out + "/answer.txt", "w", encoding="utf8", newline="\n").write(said)
    m = re.search(r"(?m)^files: *(.+)$", said); d = re.sub(r" \([^()]*\)$", "", m.group(1).strip()) if m else ""
    for n in ("content.md", "manifest.json"):
        if d and os.path.exists(os.path.join(d, n)):
            shutil.copy(os.path.join(d, n), out)
    json.dump({"rc": r.returncode, "sec": round(time.time() - t, 2)}, open(out + "/run.json", "w"))
    print(f["id"], r.returncode, os.path.getsize(out + "/content.md") if os.path.exists(out + "/content.md") else said[:200], flush=True)
