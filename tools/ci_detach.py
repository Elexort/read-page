"""Does a helper that a command starts detached outlive the command, and the step that ran it, on GitHub's runners - and
does the command return at once, not waiting for the helper? A measurement for a "hybrid" read (the maintainer's
question, 2026-12-01: a read prints its first answer and exits while a detached helper goes on with the rest), as
review/hybrid-feasibility-2026-12-01/detach_probe.py measured it in the shells of one machine. Nothing of the skill
runs; detach.yml runs this, by hand.

    python tools/ci_detach.py start TAG [SECONDS]
        A step's "read": starts the helper detached - stdin, stdout and stderr the null device, no handle inherited, a
        session of its own (POSIX) or a process group of its own and no console, out of the step's job where the job
        allows it (Windows) -, notes when it was called, prints one line and exits at once. The helper sleeps SECONDS
        (20), then writes TAG.json: it lived that long, and where.
    python tools/ci_detach.py check TAG [TAG...] [--wait SECONDS]
        A later step: for each TAG, whether its command returned at once (the next call of this tool came sooner than
        half the helper's sleep) and whether its helper wrote its file after its step had ended (the next step had
        begun); waits for the files up to SECONDS (60). Prints each, adds a table to the job's summary where GitHub
        gives one, exits 1 where a helper died with its step or a step waited for its helper.

It writes in one folder alone, rp-ci-detach in the runner's temp folder (RUNNER_TEMP; elsewhere the system's), and in
GitHub's step summary file.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

OUT = os.path.join(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir(), "rp-ci-detach")
CALLS = os.path.join(OUT, "calls.jsonl")


def note_call(cmd, tags, at, **more):
    """One line a call of this tool, in the order they came: the steps' ends are read from it."""
    os.makedirs(OUT, exist_ok=True)
    with open(CALLS, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(cmd=cmd, tags=list(tags), at=at, **more)) + "\n")


def calls():
    try:
        with open(CALLS, encoding="utf-8") as fh:
            return sorted((json.loads(ln) for ln in fh if ln.strip()), key=lambda c: c["at"])
    except (OSError, ValueError):
        return []


def in_job():
    """Windows: whether this process is in a job object (1, 0; -1 where it cannot be told); None elsewhere."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.IsProcessInJob.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        got = ctypes.c_int(-1)
        k32.IsProcessInJob(k32.GetCurrentProcess(), None, ctypes.byref(got))
        return got.value
    except Exception:                                          # noqa: BLE001
        return -1


def helper(tag, seconds, started, how):
    time.sleep(seconds)
    rec = {"tag": tag, "helper_pid": os.getpid(), "started": started, "wrote": time.time(),
           "lived_s": round(time.time() - started, 1), "how": how, "platform": sys.platform, "ppid_now": os.getppid(),
           "in_job": in_job()}
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, tag + ".json.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh)
    os.replace(tmp, os.path.join(OUT, tag + ".json"))


def start(tag, seconds):
    t0 = time.time()
    note_call("start", [tag], t0, seconds=seconds, in_job=in_job())
    argv = [sys.executable, os.path.abspath(__file__), "--helper", tag, str(seconds), repr(t0)]
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    if os.name == "nt":
        detached, new_group, breakaway = 0x00000008, 0x00000200, 0x01000000
        try:
            argv[-1:] = [repr(t0), "detached, a group of its own, out of the job"]
            p = subprocess.Popen(argv, creationflags=detached | new_group | breakaway, **kw)
        except OSError as e:                                    # a job that lets nothing leave it
            argv[-1] = "detached, a group of its own, in the job (it refused: %s)" % e
            p = subprocess.Popen(argv, creationflags=detached | new_group, **kw)
    else:
        argv.append("a session of its own")
        p = subprocess.Popen(argv, start_new_session=True, **kw)
    print("start %s: helper pid %d (%s); this command took %.2f s, and ends now"
          % (tag, p.pid, argv[-1], time.time() - t0), flush=True)
    return 0


def check(tags, wait):
    t_check = time.time()
    note_call("check", tags, t_check)
    seen = calls()
    rows, bad = [], 0
    for tag in tags:
        mine = [c for c in seen if c["cmd"] == "start" and tag in c["tags"]]
        if not mine:
            rows.append((tag, "no start", "-", "-", "-"))
            bad += 1
            continue
        c = mine[-1]
        later = [x for x in seen if x["at"] > c["at"]]
        gap = later[0]["at"] - c["at"] if later else None
        path = os.path.join(OUT, tag + ".json")
        while not os.path.exists(path) and time.time() - t_check < wait:
            time.sleep(0.5)
        rec = None
        try:
            with open(path, encoding="utf-8") as fh:
                rec = json.load(fh)
        except (OSError, ValueError):
            pass
        at_once = gap is not None and gap < c["seconds"] / 2.0
        outlived = bool(rec) and bool(later) and rec["wrote"] > later[0]["at"]
        bad += not (at_once and outlived)
        rows.append((tag, "%.1f s" % gap if gap is not None else "-",
                     "yes (%.1f s, wrote %.1f s after its step ended)" % (rec["lived_s"], rec["wrote"] - later[0]["at"])
                     if outlived else ("died with its step" if not rec else "wrote before its step ended"),
                     rec["how"] if rec else "-",
                     "in_job %s, ppid %s" % (rec.get("in_job"), rec.get("ppid_now")) if rec else "-"))
        print("%s %s" % ("OK  " if at_once and outlived else "FAIL", json.dumps({
            "tag": tag, "until_the_next_step_s": None if gap is None else round(gap, 2), "returned_at_once": at_once,
            "outlived_its_step": outlived, "helper": rec, "start_in_job": c.get("in_job")})), flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("### A detached helper on %s\n\n| shell | until the next step | the helper lived past its step | "
                     "how it was started | where it ended |\n|---|---|---|---|---|\n" % sys.platform)
            for row in rows:
                fh.write("| %s |\n" % " | ".join(row))
            fh.write("\n")
    print("%d of %d: the command returned at once and its helper outlived its step" % (len(tags) - bad, len(tags)))
    return 1 if bad else 0


def main(argv):
    if argv[:1] == ["--helper"]:
        helper(argv[1], float(argv[2]), float(argv[3]), argv[4])
        return 0
    if argv[:1] == ["start"] and len(argv) in (2, 3):
        return start(argv[1], float(argv[2]) if len(argv) == 3 else 20.0)
    if argv[:1] == ["check"] and len(argv) > 1:
        rest, wait = argv[1:], 60.0
        if "--wait" in rest:
            i = rest.index("--wait")
            wait = float(rest[i + 1])
            rest = rest[:i] + rest[i + 2:]
        return check(rest, wait)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
