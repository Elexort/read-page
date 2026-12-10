"""Old code against new over saved pages: what a change does to every page, before it is adopted.

    python -X utf8 tools/measure.py MODULE OLD CALL [DIR ...] [--file NAME] [--samples N] [--max-mb M]

MODULE  a module of scripts/ (answer, engines, tabs, readpage, ...): the new one is this checkout's
OLD     a git revision whose scripts/MODULE.py is the old one, or the path of an old MODULE.py. Only that module is
        swapped: what it imports from scripts/ is this checkout's. What it finds beside its own file (framefold.txt,
        the helpers readpage.py starts as processes) is OLD's scripts/ for a revision, this checkout's for a file.
CALL    a Python expression of `mod` (the module, old or new), `text` (the page's file), `path` (that file's path)
        and `manifest` (the page folder's manifest.json, {} when there is none), e.g. "mod.mark(text)[0]"; its value
        is what is compared
DIR     folders walked for page folders (default: READ_PAGE_CORPUS, the folder of saved pages); more than one may be
        given, such as the corpus and tests/fixtures
--file  the page folder's file that is read: raw.html (default), content.md or page.md

A page is read once whatever folders hold it (by the SHA-1 of its file), and a file over --max-mb (3) is skipped. A
page is measured when neither side raised on it. It prints how many pages were measured of how many and each side's
errors; of the measured, on how many the value differs, and on how many of those only spaces at a line's end or blank
lines differ; the time of each side; the first error of each side, and the first difference of some pages. It exits
1 when no page was measured, and when the new code raised on a page where the old did not (the line "the new code
raised where the old did not" says on how many). It reads only. For a measurement CALL cannot say, a script of one's
own imports this module: pages(dirs, name) gives (path, text, manifest) a page, load_old(module, old) the old module, corpus(dirs,
tool) the folders given or READ_PAGE_CORPUS.
"""
import argparse
import atexit
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

sys.dont_write_bytecode = True               # no __pycache__ beside the skill's scripts: it is listed to agents
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
SKIP_DIRS = ("img", "__pycache__", ".git", "node_modules")


def pages(dirs, name="raw.html", max_bytes=3 << 20):
    """Every page folder under dirs that holds `name`, once a content: (path, text, manifest)."""
    seen = set()
    for top in dirs:
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            if name not in filenames:
                continue
            path = os.path.join(dirpath, name)
            try:
                with open(path, "rb") as fh:
                    raw = fh.read()
            except OSError:
                continue
            key = hashlib.sha1(raw).hexdigest()
            if key in seen or len(raw) > max_bytes:
                continue
            seen.add(key)
            manifest = {}
            try:
                with open(os.path.join(dirpath, "manifest.json"), encoding="utf-8") as fh:
                    manifest = json.load(fh)
            except (OSError, ValueError):
                pass
            yield path, raw.decode("utf-8", "replace"), manifest


def load_new(module):
    if SCRIPTS not in sys.path:
        sys.path.insert(0, SCRIPTS)
    return importlib.import_module(module)


def corpus(dirs, tool="measure"):
    """The folders of saved pages: those given, else READ_PAGE_CORPUS; each must be a folder."""
    dirs = list(dirs) or ([os.environ["READ_PAGE_CORPUS"]] if os.environ.get("READ_PAGE_CORPUS") else [])
    if not dirs:
        sys.exit("%s: name the folders of saved pages, or set READ_PAGE_CORPUS" % tool)
    for d in dirs:
        if not os.path.isdir(d):
            sys.exit("%s: no folder %s" % (tool, d))
    return dirs


def load_old(module, old):
    """The old module under the name MODULE_old, loaded from a scripts/ folder of its own in the temp folder, so that
    what it finds beside its file is there too: OLD's scripts/ (`git archive OLD scripts`) for a revision, a copy of
    this checkout's with the file in MODULE.py's place for a file. Its imports come from this checkout. The folder
    stays until the process ends: a module may read its data files late."""
    load_new(module)                          # its siblings come from this checkout
    tmp = tempfile.mkdtemp(prefix="measure-old-")
    atexit.register(shutil.rmtree, tmp, True)
    where = os.path.join(tmp, "scripts")
    if os.path.isfile(old):
        shutil.copytree(SCRIPTS, where, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(old, os.path.join(where, module + ".py"))
    else:
        p = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", old, "scripts"], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        if p.returncode:
            sys.exit("measure: git archive %s scripts: %s" % (old, p.stderr.decode("utf-8", "replace").strip()))
        kw = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tar:
            tar.extractall(tmp, **kw)
    path = os.path.join(where, module + ".py")
    if not os.path.isfile(path):
        sys.exit("measure: %s has no scripts/%s.py" % (old, module))
    spec = importlib.util.spec_from_file_location(module + "_old", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def layout(s):
    """A text less what only lays it out: spaces at a line's end and blank lines. A space lost inside a line (two
    words glued) is a difference."""
    return "\n".join(line.rstrip() for line in s.split("\n") if line.strip())


def first_difference(a, b, width=60):
    """Where two values part: the first line that differs, cut around its first differing character."""
    if not (isinstance(a, str) and isinstance(b, str)):
        return repr(a)[:2 * width], repr(b)[:2 * width]
    la, lb = a.split("\n"), b.split("\n")
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else "<no line>"
        y = lb[i] if i < len(lb) else "<no line>"
        if x != y:
            k = next((j for j, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
            lo = max(0, k - width // 2)
            return "line %d: %r" % (i + 1, x[lo:lo + width]), "line %d: %r" % (i + 1, y[lo:lo + width])
    return "", ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("module")
    ap.add_argument("old")
    ap.add_argument("call")
    ap.add_argument("dirs", nargs="*")
    ap.add_argument("--file", default="raw.html")
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=3.0)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    dirs = corpus(a.dirs)
    new, old = load_new(a.module), load_old(a.module, a.old)
    code = compile(a.call, "<CALL>", "eval")
    n, measured, differ, spaces, samples = 0, 0, [], 0, []
    took = {"old": 0.0, "new": 0.0}
    errors = {"old": [], "new": []}
    regressions = []                                                  # pages the new code raised on and the old did not
    for path, text, manifest in pages(dirs, a.file, int(a.max_mb * (1 << 20))):
        n += 1
        got, raised, failed = {}, False, set()
        for side, mod in (("old", old), ("new", new)):
            t0 = time.perf_counter()
            try:
                got[side] = eval(code, {"mod": mod, "text": text, "path": path, "manifest": manifest})
            except Exception as e:                                    # noqa: BLE001 - a page's error is counted
                errors[side].append((path, "<%s: %s>" % (type(e).__name__, str(e)[:200])))
                raised = True
                failed.add(side)
            took[side] += time.perf_counter() - t0
        if failed == {"new"}:
            regressions.append(path)
        if raised:
            continue                          # an error on either side is no value to compare, nor a sameness
        measured += 1
        if got["old"] == got["new"]:
            continue
        differ.append(path)
        if isinstance(got["old"], str) and isinstance(got["new"], str) and layout(got["old"]) == layout(got["new"]):
            spaces += 1
        if len(samples) < a.samples:
            samples.append((path, first_difference(got["old"], got["new"])))
    print("%d pages of their own %s in %s" % (n, a.file, ", ".join(dirs)))
    print("%s, %s: old %s, new this checkout; measured %d of %d, errors old %d new %d" % (
        a.module, a.call, a.old, measured, n, len(errors["old"]), len(errors["new"])))
    print("of the measured, the value differs on %d (on %d only by spaces at a line's end or blank lines); old %.1f s, "
          "new %.1f s" % (len(differ), spaces, took["old"], took["new"]))
    for side in ("old", "new"):
        if errors[side]:
            print("errors of the %s side: %d, the first %s: %s" % (side, len(errors[side]), errors[side][0][0],
                                                                  errors[side][0][1]))
    if regressions:
        print("the new code raised where the old did not: %d pages, the first %s" % (len(regressions), regressions[0]))
    for path, (x, y) in samples:
        print("  %s\n      old %s\n      new %s" % (path[-100:], x, y))
    if not measured:
        print("nothing was measured")
        return 1
    return 1 if regressions else 0


if __name__ == "__main__":
    sys.exit(main())
