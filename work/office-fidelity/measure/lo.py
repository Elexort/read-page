"""LibreOffice in WSL Debian makes the truth it can: run there as  python3 lo.py IN_LIST OUT_DIR. A line of the list: id<TAB>kind<TAB>path.
Each file gets OUT/id/: txt (the text), for sheets a csv a sheet with the values as shown, for rtf doc xls ppt also odt, xlsx, odp. One soffice at a time."""
import os, shutil, subprocess, sys, tempfile
CSV = 'csv:Text - txt - csv (StarCalc):124,34,76,1,,0,false,true,true,false,false,-1'     # | and " , UTF-8, as shown, every sheet
WANT = {"docx": ["txt:Text (encoded):UTF8", "pdf"], "odt": ["txt:Text (encoded):UTF8"], "rtf": ["txt:Text (encoded):UTF8", "odt"], "doc": ["txt:Text (encoded):UTF8", "odt"], "pptx": ["odp", "pdf"], "ppt": ["odp", "pdf"], "odp": ["pdf"], "xlsx": [CSV], "ods": [CSV],
        "xls": [CSV, "xlsx:Calc MS Excel 2007 XML"]}
prof = tempfile.mkdtemp(prefix="lo-prof-")
for line in open(sys.argv[1], encoding="utf8"):
    i, kind, path = line.rstrip("\n").split("\t"); out = os.path.join(sys.argv[2], i)
    os.makedirs(out, exist_ok=True)
    for w in WANT.get(kind, []):
        mark = os.path.join(out, "done-" + w.split(":")[0])
        if os.path.exists(mark):
            continue
        tmp = tempfile.mkdtemp(prefix="lo-in-"); src = os.path.join(tmp, i + "." + kind); shutil.copy(path, src)
        try:
            r = subprocess.run(["soffice", "-env:UserInstallation=file://" + prof, "--headless", "--norestore", "--convert-to", w, "--outdir", tmp + "/out", src], capture_output=True, timeout=240)
            said = r.stderr.decode("utf8", "replace")[-300:]
        except subprocess.TimeoutExpired:
            said = "TIMEOUT"
        n = 0
        for f in os.listdir(tmp + "/out") if os.path.isdir(tmp + "/out") else []:
            shutil.copy(os.path.join(tmp, "out", f), os.path.join(out, f)); n += 1
        open(mark, "w").write("%d %s" % (n, said)); shutil.rmtree(tmp, ignore_errors=True)
        print(i, w.split(":")[0], n, said.strip()[-120:] if not n else "", flush=True)
