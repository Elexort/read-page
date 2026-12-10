"""What .github/workflows/install.yml measures and asserts: real installs on every runner.

    python -X utf8 tools/ci_install.py <command> [options]

    machine   print the machine (OS, CPU, libc, free disk) and keep it for the summary
    home      a fresh READ_PAGE_HOME whose path has a space and letters outside ASCII (-> GITHUB_ENV)
    setup     run `readpage.py --setup`, timing it and counting the bytes that came in and what it took
    check     read what the setup built (setup.json): steps and engines that did not work must be what
              the matrix expects, and each must be named with a reason and a fix
    read      a local HTML file, a public page and (--ocr) a scanned PDF, through the installed skill;
              (--cjk) files named and written in Chinese
    nodecheck defuddle's Markdown under the Node of Playwright's wheel (what --setup uses) and under nodejs.org's, on
              the same pages, and what each costs to download and to keep: the saving, per system
    suites    the offline suites, under the environment's own Python
    bare      a Python with nothing installed and no --setup: the CLI, the report, a local read
    collect   the setup's logs and state into the folder that is uploaded
    summary   a Markdown table of everything above (the job summary)
    mkscan    (inside the environment) a scanned PDF: a picture of words, no text layer

Stdlib only and Python 3.8+: it runs under macOS's /usr/bin/python3 (3.9), Alpine's python3 and
the runner's own Pythons. What it expects to be missing on a platform comes from the matrix
(CI_EXPECT_MISSING, a comma-separated list of the names `check` prints): a platform whose wheels do
not exist is a documented floor, and a gap that is not on that list turns the job red.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# letters outside ASCII are built from code points, so that no editor, shell or encoding can change them
DOT = chr(0xB7)                                           # the middle dot of the answer's status line
IVAN = "".join(chr(c) for c in (0x418, 0x432, 0x430, 0x43D))                 # "Ivan", Cyrillic: a user's folder
PRIVET = "".join(chr(c) for c in (0x41F, 0x440, 0x438, 0x432, 0x435, 0x442))  # "Hello", Cyrillic
STATUS_LINE = re.compile("^read-page %s (\\w+) %s (.*)$" % (DOT, DOT))
RESULT_LINE = re.compile(r"(\d+) ok, (\d+) failed")
OFFLINE = ["reading", "sources", "blocks", "images", "speed", "mcp_parallel", "timeouts", "deadline", "formats",
           "statuses", "security", "contract", "props", "fixes", "channel", "office_fixtures", "docreaders", "mcp_smoke",
           "setup_audit", "environment"]
# the one suite that needs the installed browser, not a third party: the setup's own Chromium, on every system
BROWSER_SUITE = "browser_live"
NO_COUNT = ()      # suites that print no "N ok, M failed" and end by their exit code: none now (office_fixtures was one)
# the status line's `ok` is what the contract promises; the page the CI reads is the IANA example
PUBLIC_URL = "https://example.com"
PUBLIC_WORDS = "documentation examples"          # in the page's text, whichever extractor kept its title or not
SCAN_WORDS = "Invoice 4711 paid in full"
# Chinese, from code points (no editor, shell or code page can change them): a file's name, and the text in it
CN_NAME = "".join(chr(c) for c in (0x4E2D, 0x6587, 0x9875, 0x9762))                                        # 中文页面
CN_SENTENCE = "".join(chr(c) for c in (0x9875, 0x9762, 0x8BFB, 0x53D6, 0x6D4B, 0x8BD5, 0xFF0C, 0x4E2D, 0x6587,
                                       0x5185, 0x5BB9, 0x5E94, 0x5F53, 0x5B8C, 0x6574, 0x4FDD, 0x7559, 0x3002))   # 页面读取测试，中文内容应当完整保留。
CN_PHRASE = CN_SENTENCE[:6]                      # what an answer must hold whole


# ---------------------------------------------------------------- small things
def logs():
    d = os.environ.get("CI_LOGS") or os.path.join(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir(), "ci-logs")
    os.makedirs(d, exist_ok=True)
    return d


def skill_dir(a):
    return os.path.abspath(getattr(a, "skill", None) or ROOT)


def script(a):
    return os.path.join(skill_dir(a), "scripts", "readpage.py")


def home_of(a):
    """The folder --setup uses: READ_PAGE_HOME, else the skill's own default for this OS."""
    v = (os.environ.get("READ_PAGE_HOME") or "").strip()
    if v:
        return os.path.abspath(os.path.expanduser(v))
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(skill_dir(a), "scripts"))
    import ownenv
    return ownenv.home()


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def results_path():
    return os.path.join(logs(), "results.json")


def save(key, value):
    r = load_json(results_path())
    r[key] = value
    with open(results_path(), "w", encoding="utf-8") as fh:
        json.dump(r, fh, indent=1, ensure_ascii=False)


def export_env(name, value):
    path = os.environ.get("GITHUB_ENV")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("%s=%s\n" % (name, value))


def human(n):
    n = float(n or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%.0f %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0


def tree_size(path, skip=()):
    """Bytes under a folder, a hard-linked file once (uv's cache is linked into the environment)."""
    seen, total = set(), 0
    skip = [os.path.normcase(os.path.abspath(s)) for s in skip]
    for root, dirs, files in os.walk(path):
        if os.path.normcase(os.path.abspath(root)) in skip:
            dirs[:] = []
            continue
        for n in files:
            p = os.path.join(root, n)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if st.st_nlink > 1 and st.st_ino:
                key = (st.st_dev, st.st_ino)
                if key in seen:
                    continue
                seen.add(key)
            total += st.st_size
    return total


def free_disk(path):
    while path and not os.path.exists(path):
        parent = os.path.dirname(path)
        if parent == path:
            break
        path = parent
    return shutil.disk_usage(path or ".").free


def nic_rx():
    """Bytes received on every real network interface since boot (None where it cannot be read): the
    difference around a command is its download (plus a little of the runner's own traffic)."""
    try:
        if sys.platform.startswith("linux"):
            # the interface the default route leaves by: a runner's accelerated network has a second one
            # (a virtual function) whose packets the first already counts, so adding them all doubled it
            via = ""
            with open("/proc/net/route", encoding="utf-8") as fh:
                for ln in fh.read().splitlines()[1:]:
                    f = ln.split()
                    if len(f) > 2 and f[1] == "00000000":
                        via = f[0]
                        break
            total = 0
            with open("/proc/net/dev", encoding="utf-8") as fh:
                for ln in fh.read().splitlines()[2:]:
                    name, _, rest = ln.partition(":")
                    if rest.split() and ((name.strip() == via) if via else (name.strip() != "lo")):
                        total += int(rest.split()[0])
            return total
        if sys.platform == "darwin":
            out = subprocess.run(["netstat", "-ib"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 timeout=30).stdout.decode("utf-8", "replace")
            total = 0
            for ln in out.splitlines():
                t = ln.split()
                if len(t) >= 10 and t[0] != "lo0" and any(x.startswith("<Link#") for x in t[:4]):
                    total += int(t[-5])                 # ... Ipkts Ierrs Ibytes Opkts Oerrs Obytes Coll
            return total
        if os.name == "nt":
            # the adapters' 64-bit counters (netstat -e has 32-bit ones, which wrap after 4 GB and read
            # negative across a 500 MB download on a machine that has been up a while). The busiest adapter
            # alone: adding all of them counted every byte twice on a Windows runner (862 MB for a 430 MB set)
            for shell in ("powershell", "pwsh"):
                p = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command",
                                    "(Get-NetAdapterStatistics | Measure-Object -Property ReceivedBytes -Maximum).Maximum"],
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60)
                got = p.stdout.decode("utf-8", "replace").strip()
                if p.returncode == 0 and got.isdigit():
                    return int(got)
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return None


def run_capture(cmd, env=None, timeout=300, cwd=None):
    """(returncode, output as text) - a program that does not start or does not end is a result too."""
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           env=env, timeout=timeout, cwd=cwd)
        return p.returncode, p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        return -1, (e.output or b"").decode("utf-8", "replace") + "\n(timed out after %d s)" % timeout
    except OSError as e:
        return -2, str(e)


def fail(msg):
    print("FAIL: %s" % msg)
    return 1


def expected(a):
    raw = getattr(a, "expect", None)
    if raw is None:
        raw = os.environ.get("CI_EXPECT_MISSING", "")
    return sorted(x.strip() for x in raw.split(",") if x.strip())


def env_python(a):
    """The environment's Python (setup.json says where), or ''."""
    info = load_json(os.path.join(home_of(a), "setup.json"))
    rel = info.get("python")
    py = os.path.join(home_of(a), *rel.split("/")) if rel else ""
    return py if py and os.path.isfile(py) else ""


# ---------------------------------------------------------------- machine, home
def cmd_machine(a):
    info = {"platform": platform.platform(), "machine": platform.machine(), "system": platform.system(),
            "python": sys.version.split()[0], "executable": sys.executable, "cpus": os.cpu_count(),
            "free_disk": free_disk(tempfile.gettempdir())}
    if sys.platform.startswith("linux"):
        try:
            with open("/etc/os-release", encoding="utf-8") as fh:
                m = re.search(r'^PRETTY_NAME="?([^"\n]*)', fh.read(), re.M)
            info["os"] = m.group(1) if m else ""
        except OSError:
            pass
        rc, out = run_capture(["ldd", "--version"], timeout=20)
        first = (out.strip().splitlines() or [""])[0]
        info["libc"] = "musl" if "musl" in out.lower() else first
    elif sys.platform == "darwin":
        rc, out = run_capture(["sw_vers", "-productVersion"], timeout=20)
        info["os"] = "macOS " + out.strip()
    else:
        info["os"] = platform.platform()
    info["runner"] = os.environ.get("RUNNER_OS", "") + " " + os.environ.get("RUNNER_ARCH", "")
    for k, v in sorted(info.items()):
        print("%-10s %s" % (k, human(v) if k == "free_disk" else v))
    save("machine", info)
    return 0


def cmd_home(a):
    base = os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()
    # a space and "Ivan" in Cyrillic: OCR once died silently on such a path on Windows
    home = os.path.join(base, "rp home " + IVAN)
    shutil.rmtree(home, ignore_errors=True)
    export_env("READ_PAGE_HOME", home)
    print(home)
    return 0


# ---------------------------------------------------------------- setup
def setup_once(py, a, env):
    """One `readpage.py --setup`, its output shown as it comes: (exit code, the output)."""
    print("$ %s -X utf8 %s --setup" % (py, script(a)))
    sys.stdout.flush()
    p = subprocess.Popen([py, "-X", "utf8", script(a), "--setup"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, env=env)
    out = []
    for raw in p.stdout:
        line = raw.decode("utf-8", "replace")
        out.append(line)
        sys.stdout.write(line)
        sys.stdout.flush()
    return p.wait(), "".join(out)


def cmd_setup(a):
    d = home_of(a)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    py = a.python or sys.executable
    # --follow: what an agent's harness does. Without a terminal the command follows the work for 100 s,
    # says it goes on in the background, and returns; the agent runs it again, which follows the same work
    # (that is the skill's own instruction). Otherwise it is followed to the end (READ_PAGE_SETUP_WAIT).
    if not a.follow:
        env["READ_PAGE_SETUP_WAIT"] = str(a.wait)
    free0, rx0, t0 = free_disk(d), nic_rx(), time.time()
    print("into %s" % d)
    runs, texts = 0, []
    while True:
        rc, text = setup_once(py, a, env)
        runs += 1
        texts.append(text)
        if not (a.follow and rc == 0 and "goes on in the background" in text and time.time() - t0 < a.wait):
            break
        print("(--setup returned with the work still going: asking again, as the skill tells an agent to)")
    secs, rx1, free1 = time.time() - t0, nic_rx(), free_disk(d)
    text = "\n".join(texts)
    with open(os.path.join(logs(), "setup-%s.log" % a.label), "w", encoding="utf-8") as fh:
        fh.write(text)
    m = {"rc": rc, "runs": runs, "seconds": round(secs, 1),
         "download": (rx1 - rx0) if (rx0 is not None and rx1 is not None) else None,
         "home_bytes": tree_size(d) if os.path.isdir(d) else 0,
         "home_bytes_no_cache": tree_size(d, skip=[os.path.join(d, "cache")]) if os.path.isdir(d) else 0,
         "disk_delta": free0 - free1}
    save("setup_" + a.label, m)
    print("\n== setup %s: exit %s, %.0f s, download %s, folder %s (%s without cache), disk used %s"
          % (a.label, rc, secs, human(m["download"]) if m["download"] is not None else "?", human(m["home_bytes"]),
             human(m["home_bytes_no_cache"]), human(m["disk_delta"])))
    bad = []
    if rc not in (0, 1):
        bad.append("--setup exited %s (0: all done, 1: something named is missing)" % rc)
    if "Traceback (most recent call last)" in text:
        bad.append("a Python traceback in --setup's output")
    if "could not start the work" in text or "the work did not start" in text:
        bad.append("the work did not start")
    if "goes on in the background" in texts[-1]:
        bad.append("it did not end in %s s" % a.wait)
    if a.max_seconds and secs > a.max_seconds:
        bad.append("took %.0f s, more than the %d s allowed" % (secs, a.max_seconds))
    if a.max_mb is not None and m["download"] is not None and m["download"] > a.max_mb * 1024 * 1024:
        bad.append("downloaded %s, more than the %d MB allowed (nothing was to be fetched)"
                   % (human(m["download"]), a.max_mb))
    for b in bad:
        fail(b)
    return 1 if bad else 0


# ---------------------------------------------------------------- check
# the part of the report a package belongs to (envsetup.PARTS), and which problem names a step or a check that did not work
PARTS = {"tesserocr": "tesseract", "playwright": "browser", "readability-lxml": "readability"}
ALIASES = {"ocr data": ("ocr-langs", "tesseract"), "tesseract": ("tesseract", "ocr-langs"), "network": ("disk",),
           "node": ("defuddle",), "check": ()}


def named(gap, problems):
    return [p for p in problems if p.get("part") in (PARTS.get(gap, gap),) + ALIASES.get(gap, ())]


def broken_engines(why):
    """The packages a check found broken ("dist (reason); dist (reason)")."""
    return [x.split(" (")[0].strip() for x in str(why or "").split("; ") if x.strip()]


def cmd_check(a):
    d = home_of(a)
    info = load_json(os.path.join(d, "setup.json"))
    if not info.get("env"):
        return fail("no environment was built: %s has no setup.json" % d)
    parts, checked, problems = info.get("parts") or {}, info.get("checked") or {}, info.get("problems") or []
    print("environment %s  (python %s, %s s, built %s)" % (info.get("env"), info.get("python"), info.get("seconds"),
                                                          info.get("built")))
    print("\nsteps")
    for name, v in parts.items():
        print("  %-9s %-5s %5.0f s  %s" % (name, "ok" if v.get("ok") else "FAIL", v.get("seconds") or 0,
                                           (v.get("note") or "")[:150]))
    print("engines checked on a sample")
    for name, v in sorted(checked.items()):
        if isinstance(v, dict):
            print("  %-9s %-5s %s" % (name, "ok" if v.get("ok") else "FAIL",
                                      (v.get("version") or v.get("why") or "")[:150]))
    # a gap is a step that did not work, an engine the check found dead, or - for the imports - each package
    gaps = sorted(set([k for k, v in parts.items() if not v.get("ok") and k != "check"]
                      + [k for k, v in checked.items() if isinstance(v, dict) and not v.get("ok") and k != "engines"]
                      + broken_engines((checked.get("engines") or {}).get("why"))))
    want = expected(a)
    print("\nnot working: %s" % (", ".join(gaps) or "nothing"))
    print("expected    : %s" % (", ".join(want) or "nothing"))
    bad = []
    if parts.get("check") and not checked:
        bad.append("the check did not finish (setup.json holds no result of it): %s" % (parts["check"].get("note") or "")[:150])
    unexpected = [g for g in gaps if g not in want]
    if unexpected:
        bad.append("not working and not expected: %s" % ", ".join(unexpected))
    gone = [g for g in want if g not in gaps]
    if gone:
        print("note: expected to be missing, and works now: %s (a floor that moved: update the matrix and the docs)"
              % ", ".join(gone))
    # every gap is named, with a reason and a fix
    for g in gaps:
        found = named(g, problems)
        if not found:
            bad.append("%s is missing and --setup named no problem for it" % g)
        for p in found:
            if not (p.get("why") or "").strip():
                bad.append("%s: its problem has no reason" % p.get("part"))
            if not (p.get("fix") or "").strip():
                bad.append("%s: named without a fix (%s)" % (p.get("part"), (p.get("why") or "")[:100]))
    first = os.path.join(logs(), "setup-first.log")
    text = ""
    try:
        with open(first, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        pass
    if text and problems and "not done:" not in text:
        bad.append("problems were recorded, and the last --setup says nothing of them (no 'not done:' line)")
    save("check", {"steps": {k: bool(v.get("ok")) for k, v in parts.items()},
                   "engines": {k: bool(v.get("ok")) for k, v in checked.items() if isinstance(v, dict)},
                   "gaps": gaps, "expected": want, "problems": problems,
                   "versions": {k: (v.get("version") or "") for k, v in checked.items() if isinstance(v, dict)}})
    for b in bad:
        fail(b)
    return 1 if bad else 0


# ---------------------------------------------------------------- read
def status_of(text):
    for ln in text.splitlines()[:5]:
        m = STATUS_LINE.match(ln)
        if m:
            return m.group(1), m.group(2)
    return "", ""


def read(a, args, py=None, env=None, timeout=240):
    return run_capture([py or a.python or sys.executable, "-X", "utf8", script(a)] + args,
                       env=env or dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=timeout)


def write_html(path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("<html><head><title>CI page</title></head><body><article><h1>Hello from CI</h1>"
                 "<p>read-page reads this local file in the install job, a plain paragraph long enough to count "
                 "as the body of an article for any extractor.</p><p>" + PRIVET + ", "
                 "world: a second paragraph, with letters outside ASCII, to see UTF-8 whole.</p>"
                 "</article></body></html>")


def cmd_mkscan(a):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("L", (1240, 300), 255)
    try:
        font = ImageFont.load_default(size=72)
    except TypeError:
        font = ImageFont.load_default()
    ImageDraw.Draw(img).text((40, 90), SCAN_WORDS, fill=0, font=font)
    img.save(a.path, "PDF", resolution=150.0)
    return 0


def cmd_read(a):
    work = os.path.join(logs(), "reads")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    d = home_of(a)
    bad, res = [], {}
    # the environment is the one in use: the report says so
    rc, out = read(a, [])
    envline = next((ln for ln in out.splitlines() if ln.startswith("environment:")), "")
    print(envline)
    if "not used" in envline or "none yet" in envline or d not in envline:
        bad.append("the read does not go into the environment in %s: %s" % (d, envline or out[:200]))
    res["environment_used"] = not bad
    html = os.path.join(work, "page.html")
    write_html(html)
    rc, out = read(a, [html, "--dir", os.path.join(work, "local")])
    st, why = status_of(out)
    print("\n== local HTML: %s | %s" % (st, why[:100]))
    print("\n".join(out.splitlines()[:12]))
    res["local"] = st
    if st != "ok" or "Hello from CI" not in out or PRIVET not in out:
        bad.append("the local HTML did not read ok with its text whole (status %r)" % st)
    for attempt in (1, 2):                                      # a third party's page: one more try
        rc, out = read(a, [PUBLIC_URL, "--refresh", "--dir", os.path.join(work, "public%d" % attempt)])
        st, why = status_of(out)
        print("\n== %s (try %d): %s | %s" % (PUBLIC_URL, attempt, st, why[:100]))
        print("\n".join(out.splitlines()[:10]))
        if st == "ok" and PUBLIC_WORDS in out:
            break
    res["public"] = st
    if st != "ok" or PUBLIC_WORDS not in out:
        bad.append("%s did not read ok (status %r)" % (PUBLIC_URL, st))
    if a.ocr:
        py = env_python(a)
        pdf = os.path.join(work, "scan.pdf")
        rc, out = run_capture([py, "-X", "utf8", os.path.abspath(__file__), "mkscan", pdf]) if py else (1, "no env python")
        if rc != 0 or not os.path.isfile(pdf):
            bad.append("could not make the scanned PDF: %s" % out[-200:])
        else:
            rc, out = read(a, [pdf, "--dir", os.path.join(work, "scan")], timeout=300)
            st, why = status_of(out)
            print("\n== scanned PDF: %s | %s" % (st, why[:100]))
            print("\n".join(out.splitlines()[:12]))
            res["ocr"] = st
            if st != "ok" or "4711" not in out:
                msg = "the scanned PDF was not read through OCR (status %r)" % st
                if "tesseract" in expected(a):
                    print("note: " + msg + " - expected, OCR is a documented gap here")
                else:
                    bad.append(msg)
    if a.cjk:
        bad += cjk_reads(a, work, res)
    save("reads", res)
    for b in bad:
        fail(b)
    return 1 if bad else 0


def cjk_reads(a, work, res):
    """Files whose names are Chinese, written as UTF-8 and as GBK (declared), through the skill the way an agent
    runs it (-X utf8); then one of them through cmd.exe after `chcp 936`, which is as near to a Chinese console as a
    runner's pipes get. Returns what went wrong."""
    bad = []
    body = (CN_SENTENCE * 6) + "\n"
    page = ("<html><head>%s<title>" + CN_NAME + "</title></head><body><article><h1>" + CN_NAME + "</h1><p>" + body
            + "</p><p>" + body + "</p></article></body></html>")
    folder = os.path.join(work, "cjk " + CN_NAME)
    os.makedirs(folder)
    files = [("utf8", os.path.join(folder, CN_NAME + "-utf8.html"), (page % '<meta charset="utf-8">').encode("utf-8")),
             ("gbk", os.path.join(folder, CN_NAME + "-gbk.html"),
              (page % '<meta http-equiv="Content-Type" content="text/html; charset=gbk">').encode("gbk")),
             ("txt", os.path.join(folder, CN_NAME + ".txt"), (CN_SENTENCE * 40 + "\n").encode("utf-8"))]
    for label, path, data in files:
        with open(path, "wb") as fh:
            fh.write(data)
        rc, out = read(a, [path, "--dir", os.path.join(folder, "out-" + label)])
        st, why = status_of(out)
        print("\n== Chinese %s: %s | %s" % (label, st, why[:100]))
        print("\n".join(out.splitlines()[:6]))
        res["cjk_" + label] = st
        if st != "ok" or CN_PHRASE not in out:
            bad.append("the Chinese file (%s) did not read ok with its text whole (status %r)" % (label, st))
    if os.name == "nt":
        # every path goes through the environment (cmd reads it as wide characters; the command line itself stays ASCII)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", CI_PY=a.python or sys.executable, CI_SCRIPT=script(a),
                   CI_FILE=files[0][1], CI_OUT=os.path.join(folder, "out-chcp"))
        line = 'chcp 936>nul & "%CI_PY%" -X utf8 "%CI_SCRIPT%" "%CI_FILE%" --dir "%CI_OUT%"'
        try:
            p = subprocess.run(line, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               env=env, timeout=240)
            rc, out = p.returncode, p.stdout.decode("utf-8", "replace")
        except (OSError, subprocess.SubprocessError) as e:
            rc, out = -2, str(e)
        st, why = status_of(out)
        print("\n== through cmd.exe after chcp 936: %s | %s" % (st, why[:100]))
        res["cjk_chcp"] = st
        if st != "ok" or CN_PHRASE not in out:
            bad.append("the Chinese file read through cmd.exe after chcp 936 was not ok (status %r, exit %s: %s)"
                       % (st, rc, out[-200:]))
    return bad


# ---------------------------------------------------------------- suites
def suite_words(counted, ok, failed, rc, no_count=False):
    """What the suites' list says of one suite's end: its count, and the exit code when that is not 0 - a suite that
    printed `137 ok, 2 failed` and exited 1 was `no result line, exit 1`, as if it had printed nothing. "No result
    line" only when there is none; a suite that prints no count (NO_COUNT) is `0 ok, 0 failed` when it ends green and
    its exit code when it fails."""
    if counted:
        return "%d ok, %d failed%s" % (ok, failed, "" if rc == 0 else ", exit %s" % rc)
    if no_count:
        return "%d ok, %d failed" % (ok, failed) if rc == 0 else "exit %s" % rc
    return "no result line, exit %s" % rc


def cmd_suites(a):
    cjk = ["cjk"] if os.path.isfile(os.path.join(ROOT, "tests", "cjk.py")) else []
    names = [x for x in a.only.split(",") if x] or (OFFLINE + cjk + ([] if a.no_browser else [BROWSER_SUITE]))
    names = [x for x in names if x not in a.skip.split(",")]
    flags = [] if a.no_xutf8 else ["-X", "utf8"]       # a Chinese Windows or locale gives a driver no UTF-8 mode
    runs = [(n, flags) for n in names]
    if a.no_xutf8 and os.name != "nt" and "cjk" in names:
        # under a POSIX locale that is not UTF-8, tests/cjk.py once more in UTF-8 mode, as an agent or an MCP client
        # config runs it: what it writes is then UTF-8 bytes in a GBK world, which the run without it never makes
        # (KNOWN-ISSUES 278: two MCP checks failed only so)
        runs.append(("cjk -X utf8", ["-X", "utf8"]))
    py = a.python or env_python(a) or sys.executable
    print("suites run under %s" % py)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("READ_PAGE_SETUP_WAIT", None)
    if a.no_xutf8:
        # the locale's encoding stays, but a test's own FAIL line must not end the suite when its detail holds a letter
        # the code page lacks (Cyrillic under Big5, cp950: UnicodeEncodeError in print) - that is not what is tested
        env.setdefault("PYTHONIOENCODING", ":replace")
    # what a read going into the environment would have: its programs first on PATH, its browsers and OCR data.
    # The suites also import the skill in-process, under the environment's Python but with no hop to set that up
    # (browser_live found no browser and skipped: it passed, testing nothing)
    d = home_of(a)
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(skill_dir(a), "scripts"))
    import ownenv
    keep = dict(os.environ)
    ownenv._tools(d, load_json(os.path.join(d, "setup.json")))
    env.update({k: v for k, v in os.environ.items() if keep.get(k) != v})
    os.environ.clear()
    os.environ.update(keep)
    res, bad = {}, []
    for n, run_flags in runs:
        path = os.path.join(ROOT, "tests", n.split(" ")[0] + ".py")
        t0 = time.time()
        rc, out = run_capture([py] + run_flags + [path], env=env, timeout=a.timeout, cwd=ROOT)
        with open(os.path.join(logs(), "suite-%s.log" % n.replace(" ", "")), "w", encoding="utf-8") as fh:
            fh.write(out)
        m = None
        for ln in out.splitlines()[::-1]:
            m = RESULT_LINE.search(ln)
            if m:
                break
        if m is None and rc == 0 and n in NO_COUNT:
            m_ok, m_failed = 0, 0                     # prints a line a file, no count: its exit code is its verdict
        else:
            m_ok, m_failed = (int(m.group(1)), int(m.group(2))) if m else (0, -1)
        good = (m is not None or n in NO_COUNT) and m_failed == 0 and rc == 0
        skips = [ln for ln in out.splitlines() if ln.startswith("SKIP")]
        res[n] = {"ok": m_ok, "failed": m_failed, "rc": rc, "seconds": round(time.time() - t0), "skipped": len(skips)}
        print("%-5s %-16s %s  (%d s)%s" % ("ok" if good else "FAIL", n,
                                           suite_words(m is not None, m_ok, m_failed, rc, n in NO_COUNT),
                                           time.time() - t0, ("  %d skipped" % len(skips)) if skips else ""))
        for ln in skips[:6]:
            print("      " + ln[:200])
        if m_ok == 0 and good and n not in NO_COUNT:
            print("      (nothing was checked: %s)" % out.strip().splitlines()[-2:])
        if not good:
            bad.append(n)
            print("".join(ln + "\n" for ln in out.splitlines() if ln.startswith("FAIL"))[-3000:] or out[-1500:])
        sys.stdout.flush()
    save("suites", res)
    if bad:
        fail("suites that did not end green: %s (every suite ran; logs in the artifact)" % ", ".join(bad))
    return 1 if bad else 0


# ---------------------------------------------------------------- bare
def cmd_bare(a):
    """A Python with nothing installed beside the standard library, and no --setup: the skill still answers,
    names --setup, and reads a local file by the standard library alone."""
    bad, res = [], {}
    home = os.path.join(tempfile.mkdtemp(prefix="rp-bare-"), "home")          # nothing set up in it
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", READ_PAGE_HOME=home)
    env.pop("READ_PAGE_SKIP", None)
    rc, out = read(a, ["--version"], env=env)
    print("--version: %s %s" % (rc, out.strip()))
    if rc != 0 or "read-page" not in out:
        bad.append("--version: exit %s: %s" % (rc, out[-200:]))
    rc, out = read(a, ["--caps"], env=env)
    try:
        caps = json.loads(out)
        libs = caps.get("libs") or {}
        print("--caps: %d libs, %s present, python %s" % (len(libs), ", ".join(k for k, v in libs.items() if v) or "none",
                                                           caps.get("python")))
        res["caps_libs"] = sorted(k for k, v in libs.items() if v)
        if any(libs.get(k) for k in ("trafilatura", "html2text", "pymupdf", "curl_cffi", "readability")):
            bad.append("this Python is not bare: %s" % ", ".join(k for k, v in libs.items() if v))
    except ValueError:
        bad.append("--caps did not answer JSON: %s" % out[-300:])
    rc, out = read(a, [], env=env)
    print("\nthe setup report:\n%s" % "\n".join(out.splitlines()[:14]))
    if "readpage.py --setup" not in out or "no URL given" not in out or "environment: none yet" not in out:
        bad.append("the setup report (no URL) does not name `readpage.py --setup` for a bare machine")
    work = tempfile.mkdtemp(prefix="rp-bare-read-")
    html = os.path.join(work, "page.html")
    write_html(html)
    rc, out = read(a, [html, "--dir", os.path.join(work, "out")], env=env)
    st, why = status_of(out)
    print("\n== local HTML, nothing installed: %s | %s" % (st, why[:100]))
    print("\n".join(out.splitlines()[:10]))
    res["local"], res["engine"] = st, why.split(",")[0]
    if st != "ok" or "Hello from CI" not in out:
        bad.append("a local HTML did not read ok with the standard library alone (status %r)" % st)
    rc, out = read(a, [PUBLIC_URL, "--dir", os.path.join(work, "public")], env=env)
    st, why = status_of(out)
    print("\n== %s, nothing installed: %s | %s" % (PUBLIC_URL, st, why[:100]))
    res["public"] = st
    if st != "ok":
        print("note: a public page did not read ok with the standard library alone (status %r)" % st)
    save("bare", res)
    for b in bad:
        fail(b)
    return 1 if bad else 0


# ---------------------------------------------------------------- nodecheck
FIXTURES = {
    "article": "<html><head><title>Article</title></head><body><nav><a href='/'>Home</a> <a href='/about'>About</a></nav>"
               "<article><h1>A long article</h1><p>First paragraph with <a href='https://example.org/x'>a link</a>, "
               "<em>emphasis</em> and <strong>strong</strong> text, long enough to count as the body of an article for "
               "any extractor, and then some more words to be sure about it.</p><h2>A list</h2><ul><li>one</li>"
               "<li>two <code>code</code></li><li>three</li></ul><h2>A table</h2><table><tr><th>a</th><th>b</th></tr>"
               "<tr><td>1</td><td>2</td></tr></table><pre><code>def f():\n    return 1\n</code></pre>"
               "<blockquote>A quotation that goes on for a little while.</blockquote><p>Last paragraph, with enough "
               "words in it to be an ordinary one: the quick brown fox jumps over the lazy dog, twice.</p></article>"
               "<footer>Copyright</footer></body></html>",
    "unicode": "<html><head><title>" + CN_NAME + "</title></head><body><article><h1>" + CN_NAME + "</h1><p>"
               + CN_SENTENCE * 5 + "</p><p>" + PRIVET + ", world: letters outside ASCII, and é ü ñ "
               "— “quotes”.</p></article></body></html>",
    "images": "<html><head><title>Pictures</title></head><body><article><h1>Pictures</h1><p>Text before the figure, long "
              "enough to be the body of an article for any extractor that looks at it.</p><figure><img src='/a.png' "
              "alt='A chart'><figcaption>Figure one</figcaption></figure><p>Text after the figure, again long enough "
              "to count, with several words more than strictly needed.</p></article></body></html>",
}


def head_size(url):
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "read-page-ci"})
        with urllib.request.urlopen(req, timeout=60) as r:          # a GET, whose body is not read: HEAD gets no length from every host
            return int(r.headers.get("Content-Length") or 0)
    except Exception:                                          # noqa: BLE001
        return 0


def cmd_nodecheck(a):
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(skill_dir(a), "scripts"))
    import ddworker
    import envsetup
    import ownenv
    d = home_of(a)
    info = load_json(os.path.join(d, "setup.json"))
    wheel = ownenv.at(d, info.get("node_bin"))
    if not wheel or "playwright" not in wheel:
        print("note: this setup's Node is not Playwright's (%s): no wheel here, nothing to compare" % (info.get("node_bin") or "none"))
        return 0
    cli = os.path.join(ownenv.at(d, info.get("npm") or "npm"), "defuddle.cmd" if os.name == "nt" else os.path.join("bin", "defuddle"))
    if info.get("npm_bin"):                                    # `npm ci` of the skill's lock: node_modules/.bin
        cli = os.path.join(ownenv.at(d, info["npm_bin"]), "defuddle.cmd" if os.name == "nt" else "defuddle")
    work = tempfile.mkdtemp(prefix="rp-nodecheck-")
    w = envsetup.Work(work, "nodecheck", "ci")
    try:
        official = w._node_official()                          # nodejs.org's archive, as the fallback fetches it
    except Exception as e:                                     # noqa: BLE001
        print("note: nodejs.org's Node cannot be had here (%s): no comparison" % str(e)[:100])
        return 0
    outs, bad = {}, []
    for label, node in (("wheel", wheel), ("nodejs.org", official)):
        dist, node_exe = ddworker.locate(cli, node)
        if not dist:
            return fail("defuddle's files are not where npm puts them (%s)" % cli)
        for name, html in FIXTURES.items():
            path = os.path.join(work, name + ".html")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(html)
            rc, out = run_capture([node_exe, os.path.join(dist, "cli.js"), "parse", path, "--markdown"], timeout=120)
            outs[(label, name)] = out
            if rc != 0:
                bad.append("defuddle under %s's Node exited %s on %s: %s" % (label, rc, name, out[-120:]))
    same = [n for n in FIXTURES if outs.get(("wheel", n)) == outs.get(("nodejs.org", n)) and outs.get(("wheel", n))]
    for n in FIXTURES:
        print("%-8s %5d B under the wheel's Node, %5d B under nodejs.org's: %s" % (
            n, len(outs.get(("wheel", n), "")), len(outs.get(("nodejs.org", n), "")),
            "identical" if n in same else "DIFFERENT"))
        if n not in same:
            bad.append("defuddle's Markdown of %s differs between the two Nodes" % n)
    ver = lambda exe: run_capture([exe, "--version"], timeout=60)[1].strip()          # noqa: E731
    npm_dir = os.path.join(d, "node")
    m = envsetup.machine()
    osn = "win" if os.name == "nt" else "darwin" if sys.platform == "darwin" else "linux"
    arch = {"x64": "x64", "arm64": "arm64"}.get(m, m)
    ext = ".zip" if os.name == "nt" else ".tar.gz"
    archive = head_size("https://nodejs.org/dist/v%s/node-v%s-%s-%s%s" % (envsetup.NODE_VERSION, envsetup.NODE_VERSION, osn, arch, ext))
    tgz = head_size("https://registry.npmjs.org/npm/-/npm-%s.tgz" % envsetup.NPM_VERSION)
    kept_official = tree_size(os.path.join(work, "node"))
    kept_npm = tree_size(npm_dir) if os.path.isdir(npm_dir) else 0
    print("\nNode %s (wheel) against %s (nodejs.org)" % (ver(wheel), ver(official)))
    print("download : nodejs.org's archive %s, npm's tarball %s: %s saved" % (human(archive), human(tgz), human(archive - tgz)))
    print("on disk  : nodejs.org's Node and npm %s, npm alone %s: %s saved" % (human(kept_official), human(kept_npm),
                                                                           human(kept_official - kept_npm)))
    save("nodecheck", {"identical": len(same), "of": len(FIXTURES), "archive": archive, "tarball": tgz,
                       "disk_official": kept_official, "disk_npm": kept_npm})
    shutil.rmtree(work, ignore_errors=True)
    for b in bad:
        fail(b)
    return 1 if bad else 0


# ---------------------------------------------------------------- collect, summary
def cmd_collect(a):
    d, out = home_of(a), logs()
    for n in ("setup.log", "setup-detail.log", "setup.json", "setup.state", "setup-check.json", "ytdlp.stamp",
              "ytdlp.failed"):
        if os.path.isfile(os.path.join(d, n)):
            shutil.copyfile(os.path.join(d, n), os.path.join(out, n))
    rows = []
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            p = os.path.join(d, n)
            rows.append("%10s  %s" % (human(tree_size(p) if os.path.isdir(p) else os.path.getsize(p)), n))
    with open(os.path.join(out, "home-listing.txt"), "w", encoding="utf-8") as fh:
        fh.write("%s\n%s\n" % (d, "\n".join(rows)))
    print("\n".join(rows))
    return 0


def cmd_summary(a):
    r = load_json(results_path())
    m, chk, first, second = r.get("machine") or {}, r.get("check") or {}, r.get("setup_first") or {}, r.get("setup_second") or {}
    lines = ["### %s" % (a.title or "install"), ""]
    lines.append("| | |\n|---|---|")
    lines.append("| machine | %s, %s, python %s %s |" % (m.get("os") or m.get("platform"), m.get("machine"),
                                                         m.get("python"), m.get("libc") or ""))
    if first:
        lines.append("| first `--setup` | exit %s, %s s, download %s, folder %s (%s without cache), disk used %s |"
                     % (first.get("rc"), first.get("seconds"),
                        human(first["download"]) if first.get("download") is not None else "?",
                        human(first.get("home_bytes")), human(first.get("home_bytes_no_cache")),
                        human(first.get("disk_delta"))))
    if second:
        lines.append("| second `--setup` | exit %s, %s s, download %s |"
                     % (second.get("rc"), second.get("seconds"),
                        human(second["download"]) if second.get("download") is not None else "?"))
    if chk:
        steps, eng = chk.get("steps") or {}, chk.get("engines") or {}
        lines.append("| steps / engines | %d of %d steps, %d of %d engines answer |"
                     % (sum(steps.values()), len(steps), sum(eng.values()), len(eng)))
        lines.append("| not working | %s (expected: %s) |" % (", ".join(chk.get("gaps") or []) or "nothing",
                                                              ", ".join(chk.get("expected") or []) or "nothing"))
    if r.get("reads"):
        lines.append("| reads | %s |" % ", ".join("%s %s" % kv for kv in sorted(r["reads"].items())))
    if r.get("nodecheck"):
        nc = r["nodecheck"]
        lines.append("| node | defuddle identical under both Nodes on %d of %d pages; nodejs.org's archive %s and %s on disk, "
                     "npm's tarball %s and %s |" % (nc["identical"], nc["of"], human(nc["archive"]), human(nc["disk_official"]),
                                                    human(nc["tarball"]), human(nc["disk_npm"])))
    if r.get("bare"):
        lines.append("| bare | %s |" % ", ".join("%s %s" % kv for kv in sorted(r["bare"].items())))
    s = r.get("suites") or {}
    if s:
        lines.append("| suites | %d ok, %d red: %s |" % (sum(1 for v in s.values() if v["failed"] == 0 and v["rc"] == 0),
                                                         sum(1 for v in s.values() if v["failed"] != 0 or v["rc"] != 0),
                                                         ", ".join(k for k, v in s.items() if v["failed"] != 0 or v["rc"] != 0)
                                                         or "none"))
    text = "\n".join(lines) + "\n"
    print(text)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text)
    return 0


# ---------------------------------------------------------------- main
def main(argv):
    try:
        sys.stdout.reconfigure(errors="replace")      # under a code page that lacks a character of a name printed
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *opts):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument("--skill", help="the skill's folder (default: this repository)")
        p.add_argument("--python", help="the Python that runs the skill (default: this one)")
        for o in opts:
            o(p)
        return p

    add("machine", cmd_machine)
    add("home", cmd_home)
    add("setup", cmd_setup,
        lambda p: p.add_argument("--label", default="first"),
        lambda p: p.add_argument("--follow", action="store_true",
                                 help="ask again while the work goes on in the background, as an agent does"),
        lambda p: p.add_argument("--wait", type=int, default=3000, help="seconds --setup is followed (READ_PAGE_SETUP_WAIT)"),
        lambda p: p.add_argument("--max-seconds", type=int, default=0),
        lambda p: p.add_argument("--max-mb", type=int, default=None))
    add("check", cmd_check, lambda p: p.add_argument("--expect"))
    add("read", cmd_read, lambda p: p.add_argument("--ocr", action="store_true"),
        lambda p: p.add_argument("--cjk", action="store_true", help="also read files named and written in Chinese"),
        lambda p: p.add_argument("--expect"))
    add("suites", cmd_suites, lambda p: p.add_argument("--only", default=""),
        lambda p: p.add_argument("--no-browser", action="store_true"),
        lambda p: p.add_argument("--skip", default="", help="suites left out, comma separated (and why, in the workflow)"),
        lambda p: p.add_argument("--no-xutf8", action="store_true",
                                 help="run each suite without -X utf8, as a Python on a Chinese Windows or a GBK locale is"),
        lambda p: p.add_argument("--timeout", type=int, default=1800))
    add("bare", cmd_bare)
    add("nodecheck", cmd_nodecheck)
    add("collect", cmd_collect)
    add("summary", cmd_summary, lambda p: p.add_argument("--title"))
    p = sub.add_parser("mkscan")
    p.set_defaults(fn=cmd_mkscan)
    p.add_argument("path")
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
