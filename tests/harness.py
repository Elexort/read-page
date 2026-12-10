"""Shared pieces for the offline suites: a route server, a CLI run into a temp folder, checks.

    from harness import serve, run_read, Checks, PUBLIC, PRIVATE

Tests read what a run left on disk (manifest.json, content.md, page.md), not stdout: the printed
answer changes format by design, the files are the contract. Only the output-budget tests read
stdout, and they read it as bytes.

READ_PAGE_TEST_PUBLIC_HOST makes exactly one address public, so the main HTTP channel
(curl_cffi) runs against a local server. Every other loopback address stays private: 127.0.0.2
is the target of the "must not reach" tests.
"""
import atexit
import gc
import http.server
import json
import os
import shutil
import signal
import socketserver
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SCRIPT = os.path.join(SKILL, "scripts", "readpage.py")
STACKS_MARGIN = 10.0     # s before run_read's timeout: a read still running then prints its threads' stacks (Windows)

# A suite sees only what it sets: the user's own debug log switches (READ_PAGE_DEBUG_DIR stays set
# for agent runs) would send every read's log elsewhere, and the debug checks found none
for _name in ("READ_PAGE_DEBUG", "READ_PAGE_DEBUG_DIR"):
    os.environ.pop(_name, None)
PUBLIC = "127.0.0.1"
PRIVATE = "127.0.0.2"


def _reader_keys():
    """tools/reader_keys.py, loaded by its path (nothing of tools/ goes on sys.path, no bytecode is written beside it)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("rp_reader_keys", os.path.join(SKILL, "tools", "reader_keys.py"))
    mod = importlib.util.module_from_spec(spec)
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = old
    return mod


reader_keys = _reader_keys()
# The paid readers' keys are not seen by a suite, nor by a read it starts, nor by a read inside its own process: a suite
# started by hand spends none of the user's credits. READ_PAGE_TEST_KEEP_KEYS=1 keeps them for a test of the readers.
reader_keys.drop()


# The folders a suite makes. Every one goes through mkdtemp() below, which keeps the path it made and removes that path
# when the suite's process ends, never a folder found by its name. A folder made with no `dir` lies in a folder of this
# run's own, so that a run which failed (a check called note_failure(), as Checks does) keeps one folder, whose path
# it prints: the folders of a failed run are evidence. A folder that a check needs made by tempfile.mkdtemp as it is
# (its place chosen by TMP or by tempfile.tempdir, say) stays a call of tempfile's own and is left to that check.
_PID = os.getpid()                 # a forked child that ends must not remove the parent's folders
_parents = {}                      # the temp folder -> the folder of this run made in it
_own = []                          # a folder made with a `dir` of its own, by path
_failed = False


def mkdtemp(suffix=None, prefix=None, dir=None):
    """tempfile.mkdtemp, with the folder removed when the process ends (kept, and its place printed, when a check
    failed)."""
    if dir is not None:
        d = tempfile.mkdtemp(suffix, prefix, dir)
        _own.append(d)
        return d
    base = tempfile.gettempdir()
    if base not in _parents:
        _parents[base] = tempfile.mkdtemp(prefix="rp-run-", dir=base)
    return tempfile.mkdtemp(suffix, prefix, _parents[base])


def remove_at_exit(path):
    """A file or a folder that a check made by other means (tempfile.mkstemp, say): removed with the folders."""
    _own.append(path)
    return path


def note_failure():
    """A check failed: the folders of this run are kept at its end."""
    global _failed
    _failed = True


def _rmtree(path):
    for pause in (0, 0.5, 1.0, 2.0):          # a program that was killed may hold a file for a moment (Windows)
        time.sleep(pause)
        if os.path.isdir(path):
            shutil.rmtree(path, ignore_errors=True)
        else:
            try:
                os.remove(path)
            except OSError:
                pass
        if not os.path.exists(path):
            return True
    return False


def _remove_folders():
    if os.getpid() != _PID:
        return
    paths = list(_parents.values()) + _own
    if not paths:
        return
    try:
        sys.stdout.flush()
        gc.collect()                          # a file a check left open and dropped is closed (Windows keeps its folder)
        if _failed:
            print("\nkept, a check failed: %s" % "; ".join(paths[:10]) + (" ..." if len(paths) > 10 else ""))
            return
        left = [p for p in paths if os.path.exists(p) and not _rmtree(p)]
        if left:
            _remove_after_exit(left)
    except (OSError, ValueError):
        pass


# What still holds a file when the process ends (a document a check opened and an engine of the skill keeps, as a
# PDF's) is released by the process's end alone, and on Windows a file in use cannot be removed before. The paths
# held are handed to a helper that outlives the suite by a few seconds: it removes each by its path, as soon as it can,
# and stops after two minutes.
_HELPER = r"""
import os, shutil, sys, time
left = sys.argv[1:]
for _ in range(120):
    for p in left:
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass
    left = [p for p in left if os.path.exists(p)]
    if not left:
        break
    time.sleep(1)
"""


def _remove_after_exit(paths):
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "close_fds": True}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000      # DETACHED_PROCESS, NEW_PROCESS_GROUP, NO_WINDOW
    else:
        kw["start_new_session"] = True
    subprocess.Popen([sys.executable, "-B", "-S", "-c", _HELPER] + list(paths), **kw)


atexit.register(_remove_folders)


def mcp_said(res):
    """The text of an MCP result's text blocks, one string: what its answer says."""
    return "".join(b.get("text") or "" for b in (res or {}).get("content") or [] if b.get("type") == "text")


def mcp_dir(res):
    """The folder an MCP answer names on its `files:` line, "" when it names none. The result carries no
    structuredContent (KNOWN-ISSUES 275): the header says what a caller needs, the manifest is the folder's file."""
    for line in mcp_said(res).split("\n"):
        if line.startswith("files: ") and " (" in line:
            return line[len("files: "):line.rindex(" (")]
    return ""


def mcp_status(res):
    """The status an MCP answer's first line says (`read-page · ok · ...`), "" when there is none."""
    head = mcp_said(res).split("\n")[0]
    parts = head.split(" · ")
    return parts[1] if len(parts) > 1 and parts[0] == "read-page" else ""


def cline_form(res):
    """An MCP result as Cline's SDK runtime hands it to the model, the characters it counts (UTF-16 units): the
    result object as JSON.stringify writes it - every block, the escapes of its text ("\\n" is two characters, a
    quote too) and whatever else the object holds -, an image block as the "[image attached]" its preview puts
    in its place (KNOWN-ISSUES 275; Cline cuts the middle past 8 000)."""
    res = dict(res or {})
    res["content"] = [b if b.get("type") == "text" else "[image attached]" for b in res.get("content") or []]
    form = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
    return len(form.encode("utf-16-le", "surrogatepass")) // 2


class Handler(http.server.BaseHTTPRequestHandler):
    """A route is (code, headers, body) or a callable that answers the request itself."""
    protocol_version = "HTTP/1.1"
    routes = {}
    log = []

    def log_message(self, *a):
        pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        type(self).log.append({"path": self.path, "method": self.command,
                               "referer": self.headers.get("Referer", ""),
                               "cookie": self.headers.get("Cookie", ""),
                               "ua": self.headers.get("User-Agent", "")})
        r = type(self).routes.get(self.path.split("?")[0])
        if callable(r):
            return r(self)
        if r is None:
            r = (404, {"Content-Type": "text/plain"}, b"missing")
        code, headers, body = r
        self.send_response(code)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)
        self.close_connection = True


class Server:
    def __init__(self, routes, host=PUBLIC):
        self.cls = type("H%d" % time.time_ns(), (Handler,), {"routes": routes, "log": []})
        self.srv = socketserver.ThreadingTCPServer((host, 0), self.cls)
        self.srv.daemon_threads = True
        self.host, self.port = host, self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def url(self, path="/"):
        return "http://%s:%d%s" % (self.host, self.port, path)

    @property
    def routes(self):
        return self.cls.routes

    @property
    def log(self):
        return self.cls.log

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def serve(routes, host=PUBLIC):
    return Server(routes, host)


def can_bind(host):
    import socket
    s = socket.socket()
    try:
        s.bind((host, 0))
        return True
    except OSError:
        return False
    finally:
        s.close()


class Run:
    def __init__(self, rc, out, err, manifest, folder, seconds, root=""):
        self.rc, self.out, self.err = rc, out, err          # stdout and stderr are bytes
        self.manifest, self.dir, self.seconds, self.root = manifest or {}, folder, seconds, root

    @property
    def text(self):
        return self.out.decode("utf-8", "replace")

    def file(self, name):
        p = os.path.join(self.dir, name)
        if not os.path.isfile(p):
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()


class ReadTimeout(subprocess.TimeoutExpired):
    """A read that did not end in run_read's time, with the stacks its threads had when it was stopped - in the
    message a suite's uncaught error prints, so CI's log says where the read sat (KNOWN-ISSUES 410)."""

    def __init__(self, cmd, timeout, output=None, stderr=None, stacks="", ended=None):
        super().__init__(cmd, timeout, output=output, stderr=stderr)
        self.stacks, self.ended = stacks, ended

    def __str__(self):
        if self.ended is not None:
            # the read had ended: a process it started still held its output open, and nothing was waited for more
            return ("%s\n-- the read itself had ended (exit code %s): a process it started kept its output open"
                    % (super().__str__(), self.ended))
        return "%s\n-- the read's threads when it was stopped:\n%s" % (
            super().__str__(), self.stacks or "(none printed: no faulthandler output in its stderr or stderr.log)")


def thread_stacks(err, log_path):
    """What faulthandler printed of a read's threads: in its stderr, or in the stderr.log of its cache, where its
    stderr goes while a page is read (readpage.quiet_stderr). The last dump of each, from its first line on."""
    try:
        with open(log_path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 262144))
            log = f.read()
    except OSError:
        log = b""
    found = []
    for name, blob in (("stderr", err or b""), ("stderr.log", log)):
        text = blob.decode("utf-8", "replace")
        at = max(text.rfind("Fatal Python error"), text.rfind("Timeout ("))
        if at >= 0:
            found.append("[%s]\n%s" % (name, text[at:at + 30000].rstrip()))
    return "\n".join(found)


def run_read(url, *flags, env=None, timeout=240, public=True, reuse=None, own_dir=True, script=None):
    """One CLI read into a fresh folder with its own cache, or into the folder and cache of an
    earlier Run (`reuse`, for continuations). public=False leaves loopback private.
    own_dir=False runs without --dir, the way an agent does: the folder is the cache entry.
    A read that does not end in `timeout` is stopped with the stacks of its threads in the ReadTimeout
    raised: on POSIX faulthandler (PYTHONFAULTHANDLER) prints them on the SIGABRT sent then; on Windows,
    where no other process can ask, the read prints them itself STACKS_MARGIN s earlier
    (READ_PAGE_TEST_STACKS_AFTER, readpage.stacks_later). `script`: another script in the read's place."""
    tmp = reuse.root if reuse is not None else mkdtemp(prefix="rp-test-")
    out = os.path.join(tmp, "out")
    e = dict(os.environ)
    e["READ_PAGE_CACHE"] = os.path.join(tmp, "cache")
    e.pop("READ_PAGE_TEST_PUBLIC_HOST", None)
    reader_keys.drop(e)                    # a test never spends the user's credits; `env` may set a fake one
    e.pop("READ_PAGE_PYTHON_NAME", None)   # the interpreter's name the next: line gives is this run's (KNOWN-ISSUES 276)
    if public:
        e["READ_PAGE_TEST_PUBLIC_HOST"] = PUBLIC
    if os.name == "posix":
        e["PYTHONFAULTHANDLER"] = "1"        # the SIGABRT of a timeout prints every thread's stack
    else:
        e["READ_PAGE_TEST_STACKS_AFTER"] = "%.1f" % max(1.0, timeout - min(STACKS_MARGIN, timeout / 4.0))
    e.update(env or {})
    t0 = time.time()
    where = ["--dir", out] if own_dir else []
    cmd = [sys.executable, "-X", "utf8", script or SCRIPT, url] + where + list(flags)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e)
    try:
        so, se = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # the read may have ended already, with a process it started still holding its output open: then there is
        # nobody to ask for stacks, and nothing here waits for that process - every wait below has its bound
        ended = proc.poll()
        if ended is None:
            if os.name == "posix":
                try:
                    os.kill(proc.pid, signal.SIGABRT)
                except OSError:
                    pass
            else:
                proc.kill()
        try:
            so, se = proc.communicate(timeout=15 if ended is None else 2)
        except subprocess.TimeoutExpired:
            proc.kill()
            so, se = b"", b""
            if os.name == "posix":
                # communicate() read them in this thread: closing them waits for nobody. On Windows its threads
                # read them (daemon threads) and a close would wait for theirs - they are left to end with the pipe
                for f in (proc.stdout, proc.stderr):
                    try:
                        f.close()
                    except OSError:
                        pass
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                pass
        raise ReadTimeout(cmd, timeout, so, se,
                          thread_stacks(se, os.path.join(e.get("READ_PAGE_CACHE") or "", "stderr.log")), ended)
    p = subprocess.CompletedProcess(cmd, proc.returncode, so, se)
    if not own_dir:
        # the folder of this read: the one whose manifest names this URL (a shared cache holds
        # the pages of earlier reads too)
        pages = os.path.join(tmp, "cache", "pages")
        entries = sorted(n for n in os.listdir(pages) if os.path.isdir(os.path.join(pages, n))) \
            if os.path.isdir(pages) else []
        for n in entries:
            try:
                with open(os.path.join(pages, n, "manifest.json"), encoding="utf-8") as f:
                    if (json.load(f).get("url") or {}).get("requested") == url:
                        out = os.path.join(pages, n)
                        break
            except (OSError, ValueError):
                continue
        else:
            out = os.path.join(pages, entries[0]) if len(entries) == 1 else out
    man = None
    mp = os.path.join(out, "manifest.json")
    if os.path.isfile(mp):
        with open(mp, encoding="utf-8") as f:
            man = json.load(f)
    return Run(p.returncode, p.stdout, p.stderr, man, out, time.time() - t0, tmp)


# "Linear, not quadratic" is a ratio of two sizes' times on the same machine, never a number of seconds: a slow runner
# makes every time longer, not the ratio (the rule of tests/fixes.py and tests/docreaders.py, whose copies are their own).
# Four times the size takes about four times as long when the work is linear, sixteen times when it is quadratic. The
# smaller size takes LINEAR_LEAST at least: at 0.03 s a quadratic part cheap per step passed beside a linear one
# (the review of 0.5.2, round 4, M1)
LINEAR_RATIO, LINEAR_LEAST = 8.0, 0.15


def linear_time(fn, make, small, factor=4, most=64, clock=time.perf_counter):
    """(whether fn(make(n)) takes linear time - n, doubled from `small` until it takes LINEAR_LEAST, up to `most` times
    `small`, and factor x n, the best of three each, their ratio within LINEAR_RATIO -,
    "n: seconds, factor x n: seconds (ratio)"). `clock`: a check of this check counts on a clock of its own."""
    def best(arg):
        out = []
        for _ in range(3):
            t0 = clock()
            fn(arg)
            out.append(clock() - t0)
        return min(out)
    n = small
    lo = best(make(n))
    while lo < LINEAR_LEAST and n < small * most:
        n *= 2
        lo = best(make(n))
    hi = best(make(n * factor))
    ratio = hi / max(lo, LINEAR_LEAST)
    return ratio <= LINEAR_RATIO, "%d: %.3f s, %d: %.3f s (ratio %.1f)" % (n, lo, n * factor, hi, ratio)


class Checks:
    def __init__(self):
        self.ok = self.failed = 0
        self.only = sys.argv[1] if len(sys.argv) > 1 else ""

    def __call__(self, name, good, detail=""):
        if self.only and self.only not in name:
            return
        if good:
            self.ok += 1
            print("OK   %-58s %s" % (name, detail))
        else:
            self.failed += 1
            note_failure()
            print("FAIL %-58s %s" % (name, detail))

    def skip(self, name, why):
        if not self.only or self.only in name:
            print("SKIP %-58s %s" % (name, why))

    def done(self):
        print("\n%d ok, %d failed" % (self.ok, self.failed))
        return 1 if self.failed else 0
