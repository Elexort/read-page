"""The whole fingerprint of a process that an agent program started: everything by which its caller might be told.

    python3 tools/callers/look.py FILE

Linux alone. run.py lets each program start it (the series `signs`), signs.py looks for what tells the programs apart.
Of the environment it writes the names, and the values of those in PLAIN alone; of other processes the command line,
the program's file and who holds the other end of our streams. It opens no other program's files.
"""
import array
import fcntl
import json
import os
import re
import socket
import struct
import sys
import termios
import time

# variables that hold no private thing: how a program wants its commands to behave
PLAIN = re.compile(r"^((\w*_)?PAGER|TERM|TERM_PROGRAM|NO_COLOR|FORCE_COLOR|COLORTERM|COLUMNS|LINES|CI|LANG|LC_\w+|SHELL|SHLVL|DEBIAN_FRONTEND"
                   r"|PYTHONUNBUFFERED|(GIT_|JJ_)?(SEQUENCE_)?EDITOR|VISUAL|GIT_TERMINAL_PROMPT|GCM_INTERACTIVE|GIT_ASKPASS|SSH_ASKPASS|_"
                   r"|HISTCONTROL|AGENT|AI_AGENT|SANDBOX\w*|\w+_SANDBOX\w*|BASH_ENV|ENV|ZDOTDIR|TMPDIR|\w+_CLI|\w+_EXECPATH|OLDPWD|PWD)$")
KEPT = ("Name", "Umask", "PPid", "NSpid", "NSsid", "SigBlk", "SigIgn", "SigCgt", "CapEff", "CapBnd", "NoNewPrivs", "Seccomp", "Seccomp_filters")


def text(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", "replace")
    except OSError:
        return None


def link(path):
    try:
        return os.readlink(path)
    except OSError:
        return None


def process(pid):
    """One process: its parent, group, session, terminal, file, command line, namespaces and what it hands down."""
    stat = text("/proc/%s/stat" % pid)
    if not stat:
        return None
    rest = stat[stat.rindex(")") + 2:].split()
    status = dict(re.findall(r"^(\w+):\s*(.*)$", text("/proc/%s/status" % pid) or "", re.M))
    return {"pid": int(pid), "parent": int(rest[1]), "group": int(rest[2]), "session": int(rest[3]), "tty": int(rest[4]),
            "nice": int(rest[16]), "started": int(rest[19]), "comm": stat[stat.index("(") + 1:stat.rindex(")")],
            "exe": link("/proc/%s/exe" % pid), "cwd": link("/proc/%s/cwd" % pid),
            "argv": [a[:3000] for a in (text("/proc/%s/cmdline" % pid) or "").split("\0")[:-1]][:40],
            "status": {k: status[k] for k in KEPT if k in status},
            "coredump": (text("/proc/%s/coredump_filter" % pid) or "").strip(),
            "oom": (text("/proc/%s/oom_score_adj" % pid) or "").strip(),
            "namespaces": {n: link("/proc/%s/ns/%s" % (pid, n)) for n in ("pid", "mnt", "user", "net", "ipc", "uts")}}


def name(pid):
    p = process(pid) if pid else None
    return p and {k: p[k] for k in ("pid", "parent", "comm", "exe", "argv")}


def chain(pid):
    out = []
    while pid and len(out) < 40:
        p = process(pid)
        if not p:
            break
        out.append(p)
        pid = p["parent"]
    return out


def holders(what):
    """The processes that have a stream open, by a walk over all of /proc: {pid: [descriptors, r to read from it]}."""
    out = {}
    for pid in os.listdir("/proc"):
        if pid.isdigit() and int(pid) != os.getpid():
            try:
                for fd in os.listdir("/proc/%s/fd" % pid):
                    if link("/proc/%s/fd/%s" % (pid, fd)) == what:
                        reads = os.lstat("/proc/%s/fd/%s" % (pid, fd)).st_mode & 0o400
                        out.setdefault(int(pid), []).append(fd + ("r" if reads else "w"))
            except OSError:
                pass
    return out


def masters(number):
    """The processes that hold the other end of a terminal: /dev/pts/NUMBER."""
    out = []
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                for fd in os.listdir("/proc/%s/fd" % pid):
                    if (link("/proc/%s/fd/%s" % (pid, fd)) or "").endswith("/ptmx") and re.search(
                            r"tty-index:\s*%s\b" % number, text("/proc/%s/fdinfo/%s" % (pid, fd)) or ""):
                        out.append(int(pid))
            except OSError:
                pass
    return sorted(set(out))


def stream(fd):
    """What a stream is and who made or holds its other end, with what each way of asking took in ms."""
    to = link("/proc/self/fd/%d" % fd)
    out = {"to": to, "tty": os.isatty(fd)}
    try:
        out["mode"], out["flags"] = oct(os.fstat(fd).st_mode), fcntl.fcntl(fd, fcntl.F_GETFL)
    except OSError:
        return out
    began = time.perf_counter()
    if (to or "").startswith("socket:"):
        with socket.socket(fileno=os.dup(fd)) as s:            # a socketpair's credentials are its maker's
            try:
                pid, uid, _ = struct.unpack("3i", s.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
                out["maker"] = {"pid": pid, "uid": uid, "is": name(pid)}
            except OSError as e:
                out["maker"] = str(e)
        out["ms"] = round((time.perf_counter() - began) * 1000, 3)
    elif (to or "").startswith("pipe:"):
        out["holders"] = {pid: {"fds": fds, "is": name(pid)} for pid, fds in holders(to).items()}
        out["size"] = fcntl.fcntl(fd, 1032)                    # F_GETPIPE_SZ
        out["ms"] = round((time.perf_counter() - began) * 1000, 3)
    elif out["tty"]:
        size = array.array("H", [0] * 4)
        fcntl.ioctl(fd, termios.TIOCGWINSZ, size)
        out.update(rows=size[0], columns=size[1], masters=[name(p) for p in masters((to or "").rsplit("/", 1)[-1])])
        out["ms"] = round((time.perf_counter() - began) * 1000, 3)
    return out


def everybody():
    """Every process there is, in short, and what the walk took in ms: which of the programs lives below which."""
    began = time.perf_counter()
    out = [name(pid) for pid in os.listdir("/proc") if pid.isdigit()]
    return {"all": [dict(p, argv=[a[:200] for a in p["argv"][:4]]) for p in out if p],
            "ms": round((time.perf_counter() - began) * 1000, 3)}


def look():
    me, up = os.getpid(), chain(os.getpid())
    given = re.sub(r"\0$", "", text("/proc/self/environ") or "").split("\0")
    leader = process(os.getsid(0))
    return {"argv": sys.argv, "chain": up, "session leader": leader and name(leader["pid"]),
            "group leader": name(os.getpgid(0)), "streams": {n: stream(i) for i, n in enumerate(("in", "out", "err"))},
            "more fds": {n: link("/proc/self/fd/" + n) for n in os.listdir("/proc/self/fd") if int(n) > 2},
            "names": sorted(os.environ), "order": [x.split("=")[0] for x in given],
            "plain": {k: v for k, v in os.environ.items() if PLAIN.match(k)}, "path": os.environ.get("PATH", "").split(":"),
            "cgroup": text("/proc/self/cgroup"), "uid": os.getuid(), "first": name(1), "me": me,
            "limits": text("/proc/self/limits"), "everybody": everybody()}


def named():
    """Whom scripts/callers.py names here: the skill's own answer, beside the record it is reckoned from."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
    import callers
    row, why = callers.shell()
    return [row and row.name, why]


if __name__ == "__main__":
    got = json.dumps(dict(look(), named=named()), indent=1)
    with open(sys.argv[1] + ".part", "w") as f:
        f.write(got)
    os.replace(sys.argv[1] + ".part", sys.argv[1])
    print("LOOKED")
