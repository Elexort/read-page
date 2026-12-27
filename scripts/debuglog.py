"""READ_PAGE_DEBUG=1: the whole story of one read, as JSON lines, for whoever debugs the reader.

Nothing of it reaches the answer or the manifest (MCP hands the manifest to the model): the log is
a file. With READ_PAGE_DEBUG=1 it is the read's own folder, debug/<started>-<pid>.jsonl; with
READ_PAGE_DEBUG_DIR=<folder> every read of a test session writes <started>-<host>-<pid>.jsonl
there instead, so a session's logs are in one place. A line is {"t": seconds since the read
began, "k": kind, "th": the thread when it is not the main one, ...}. Kinds:

  run       version, flags, the machine (OS, CPUs, Python), READ_PAGE_* settings, which keys exist
  caps      the tools, libraries and browsers this read can use
  step      a step as it ended (budget.record): start, seconds, own cap, the cap it got, how it ended
  event     what trace() names: HTTP attempts, cache, extraction, the browser, pictures
  decide    a rule and everything it looked at: early browser, extraction, walls, the browser's
            text taken or not, the status
  browser   the browser's own story: which one, launch, load, every change the settle rule saw
  net       a request the browser made, finished, failed or was refused
  picture   one picture: its result, bytes, time
  error     an exception the reader caught and went on from
  summary   what the read answered: status, engine, words, signals, chain, files, time

Secrets stay out: an API key is named, never printed; cookie values are never logged; a URL's
query values whose names look like credentials are masked (mask_url).
"""
import json
import os
import platform
import re
import sys
import threading
import time
import traceback

_S = {"on": None, "t0": time.time(), "buf": [], "fh": None, "path": ""}
_LOCK = threading.Lock()
# parts of a name, wider than the readers' own list of whole names (readpage.SECRET_KEYS, which says why)
_CRED = r"(?:key|token|secret|passw|pwd|auth|sig|session|sid|code|credential|ticket|jwt)"
_PAIR = re.compile(r"(?i)([?&#;][^=&#?;\s\"\\]{0,80}?%s[^=&#?;\s\"\\]{0,80}=)[^&#\s\"\\]+" % _CRED)
_USER = re.compile(r"(?i)\b([a-z][a-z0-9+.-]{0,20}://)[^/?#\s\"\\]{1,300}@")
_OFF = ("", "0", "false", "no", "off")


def enabled():
    """READ_PAGE_DEBUG set (to anything but 0/false/no/off), or READ_PAGE_DEBUG_DIR set."""
    if _S["on"] is None:
        v = (os.environ.get("READ_PAGE_DEBUG") or "").strip().lower()
        _S["on"] = bool((os.environ.get("READ_PAGE_DEBUG_DIR") or "").strip()) or v not in _OFF
    return _S["on"]


def begin():
    """A new read: the clock restarts, the previous read's file is closed."""
    close()
    with _LOCK:
        _S.update(on=None, t0=time.time(), buf=[], fh=None, path="")


def bind(folder, host=""):
    """Where this read's log goes, once its folder is known; what was logged before is written now."""
    if not enabled() or _S["fh"] is not None:
        return _S["path"]
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(_S["t0"])) + ".%03d" % int((_S["t0"] % 1) * 1000)
    central = (os.environ.get("READ_PAGE_DEBUG_DIR") or "").strip()
    if central:
        safe = re.sub(r"[^A-Za-z0-9.-]+", "_", host or "page")[:60]
        path = os.path.join(central, "%s-%s-%d.jsonl" % (stamp, safe, os.getpid()))
    else:
        path = os.path.join(folder, "debug", "%s-%d.jsonl" % (stamp, os.getpid()))
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # a path of bytes that are no UTF-8 (a folder named in GBK under that locale: lone surrogates) is
        # written escaped - the log never raises, and it stopped the read at its first buffered line
        fh = open(path, "a", encoding="utf-8", errors="backslashreplace", newline="\n")
    except OSError:
        return ""
    with _LOCK:
        for line in _S["buf"]:
            fh.write(line + "\n")
        fh.flush()
        _S.update(buf=[], fh=fh, path=path)
    return path


def path():
    return _S["path"]


def log(_k, **fields):
    """One line of the log, kind `_k`. Cheap when debugging is off; never raises. The kind is
    positional-only in spirit: a field may be called anything, `kind` included."""
    if not enabled():
        return
    try:
        row = {"t": round(time.time() - _S["t0"], 3), "k": _k}
        th = threading.current_thread().name
        if th != "MainThread":
            row["th"] = th
        row.update(fields)
        # masked here once more: an exception's text and a command's arguments hold addresses too
        line = mask(json.dumps(row, ensure_ascii=False, default=_plain))
    except Exception:                                             # noqa: BLE001
        return
    with _LOCK:
        fh = _S["fh"]
        if fh is None:
            _S["buf"].append(line)
            return
        try:
            fh.write(line + "\n")
            fh.flush()                       # a read killed at its backstop keeps what it logged
        except (OSError, ValueError):
            pass


def exc(_where, _e=None, **fields):
    """An exception the reader caught and went on from: where, its type and text, the last frames."""
    if not enabled():
        return
    e = _e if _e is not None else sys.exc_info()[1]
    tb = ""
    if e is not None and getattr(e, "__traceback__", None) is not None:
        tb = " | ".join(line.strip().replace("\n", " ") for line in
                        traceback.format_tb(e.__traceback__)[-3:])[:900]
    log("error", where=_where, type=type(e).__name__ if e is not None else "", msg=str(e)[:500], tb=tb, **fields)


def close():
    with _LOCK:
        fh, _S["fh"] = _S["fh"], None
    if fh is not None:
        try:
            fh.close()
        except OSError:
            pass


def _plain(v):
    if isinstance(v, (set, frozenset, tuple)):
        return list(v)
    if isinstance(v, bytes):
        return "<%d bytes>" % len(v)
    return str(v)


def mask(text):
    """`text` with what an address in it may carry of a secret as ***: `user:password@`, and the value of each
    `name=value` of a query or a #fragment whose name looks like a credential's."""
    return _PAIR.sub(r"\1***", _USER.sub(r"\1***@", str(text)))


def mask_url(url):
    """A URL fit for the log (mask), cut at 600 characters."""
    return mask(url or "")[:600]


# the releases platform names Windows by (Python 3.12's tables): the first whose version the system's reaches
_WIN_CLIENT = ((10, 1, 0, "post11"), (10, 0, 22000, "11"), (6, 4, 0, "10"), (6, 3, 0, "8.1"), (6, 2, 0, "8"),
               (6, 1, 0, "7"))
_WIN_SERVER = ((10, 1, 0, "post2025Server"), (10, 0, 26100, "2025Server"), (10, 0, 20348, "2022Server"),
               (10, 0, 17763, "2019Server"), (6, 4, 0, "2016Server"), (6, 3, 0, "2012ServerR2"),
               (6, 2, 0, "2012Server"), (6, 1, 0, "2008ServerR2"))


def system_names():
    """(platform.platform(), platform.machine()), on Windows without platform's own way there: four WMI queries under
    Python 3.12 and newer - about 47 ms a read, and a COM thread that stays to the exit - or a `cmd /c ver` before.
    The version is the one Windows reports to Python (sys.getwindowsversion: 10.0.26200 on 25H2,
    as WMI says; its platform_version is kernel32.dll's, 26100 there), the machine Windows's name for this process's
    architecture."""
    if os.name != "nt":
        return platform.platform(), platform.machine()
    v = sys.getwindowsversion()
    ver = tuple(v[:3])
    names = _WIN_CLIENT if getattr(v, "product_type", 1) == 1 else _WIN_SERVER
    release = next((r for a, b, c, r in names if (a, b, c) <= ver), "")
    name = "-".join(x for x in ("Windows", release, "%d.%d.%d" % ver, "SP%d" % v.service_pack_major) if x)
    return name, os.environ.get("PROCESSOR_ARCHITEW6432") or os.environ.get("PROCESSOR_ARCHITECTURE") or ""


def environment():
    """The machine and this reader's settings, for the run line: what makes two logs comparable."""
    env = {}
    for k in sorted(os.environ):
        up = k.upper()
        if up.startswith("READ_PAGE_"):
            env[k] = "set" if re.search("(?i)" + _CRED, up[len("READ_PAGE_"):]) else os.environ[k][:200]
        elif up.endswith(("_API_KEY", "_TOKEN", "_SECRET")):
            env[k] = "set"                   # named, never printed
    proxies = {k: "set" for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "http_proxy",
                                  "https_proxy", "all_proxy", "no_proxy") if os.environ.get(k)}
    system, machine = system_names()
    return {"os": system, "machine": machine, "cpus": os.cpu_count(),
            "python": sys.version.split()[0], "executable": sys.executable,
            "encoding": sys.getfilesystemencoding(), "env": env, "proxy_env": proxies}
