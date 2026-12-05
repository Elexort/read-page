"""Is the machine quiet enough to time something on it? Every process's CPU sampled over N seconds (default 10).

    python tools/weak/quiet.py [SECONDS] [--json]
    python tools/weak/quiet.py --wait LOG [N] [MAX_HOURS]   until N samples of 10 s in a row are quiet (default 3,
                                                            at most 6 hours); each sample a line of LOG

Prints the total CPU in % of all logical processors, each E-core's load, and every process above 2 % of all CPU.
Quiet: no process above 2 %, the total under 6 %, no E-core above 15 %. QUIET_ALLOW (program names, comma-separated)
lets programs run beside a measurement: their share is kept apart, and the rest must be quiet. Exit 0 when quiet, 1
when not. Windows (the E-cores come from weakjob.cpu_sets); psutil.
"""
import json
import os
import sys
import time

import psutil

sys.dont_write_bytecode = True               # no __pycache__ in tools/ for the sibling imported below
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from weakjob import cpu_sets  # noqa: E402


def sample(seconds=10.0, ignore=(), allow=None):
    """allow: names of programs that may run beside an E-core run (QUIET_ALLOW, comma-separated): their share is
    kept apart, and the rest must be quiet - no other process over 2 %, the total less theirs under 6 %, every E-core
    under 15 %."""
    if allow is None:
        allow = tuple(x for x in os.environ.get("QUIET_ALLOW", "").split(",") if x)
    me = os.getpid()
    ncpu = psutil.cpu_count()
    procs = {}
    for p in psutil.process_iter(["name", "pid"]):
        try:
            procs[p.pid] = (p, p.cpu_times())
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    psutil.cpu_percent(percpu=True)
    net0 = psutil.net_io_counters().bytes_recv
    t0 = time.perf_counter()
    time.sleep(seconds)
    dt = time.perf_counter() - t0
    per = psutil.cpu_percent(percpu=True)
    net_mbps = (psutil.net_io_counters().bytes_recv - net0) / dt / 1e6
    busy = []
    allowed = 0.0
    allowed_mem = 0
    for pid, (p, before) in procs.items():
        if (p.info.get("name") or "") in allow:
            try:
                allowed_mem += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        if pid == me or pid == 0:
            continue
        try:
            after = p.cpu_times()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        used = (after.user - before.user) + (after.system - before.system)
        share = 100.0 * used / dt / ncpu
        name = p.info.get("name") or "?"
        if name in allow:
            allowed += share
            if share > 2.0:
                busy.append((round(share, 1), pid, name))
        elif share > 2.0 and name not in ignore:
            busy.append((round(share, 1), pid, name))
    busy.sort(reverse=True)
    ecores = sorted(s["lp"] for s in cpu_sets() if s["eff"] == 0)
    total = sum(per) / len(per)
    others = [b for b in busy if b[2] not in allow]
    return {"total": round(total, 1), "ecores": {lp: per[lp] for lp in ecores},
            "busy": busy, "seconds": round(dt, 1), "allowed": round(allowed, 1), "allow": list(allow),
            "allowed_mem_mb": allowed_mem >> 20, "net_mbps": round(net_mbps, 2),
            "free_mem_mb": psutil.virtual_memory().available >> 20,
            # beside an allowed program (an E-core run): what serves it on the P-cores (the desktop, the GPU's driver,
            # audio) is let through up to 10 % in all; the E-cores and every other program are held as before
            "quiet": not others and total - allowed < (10.0 if allow else 6.0) and all(per[lp] < 15.0 for lp in ecores)}


def wait(log, need=3, hours=6.0):
    """Sample until `need` samples in a row are quiet, at most `hours`; a line of LOG a sample. True when quiet."""
    t0 = time.time()
    run = 0
    while time.time() - t0 < hours * 3600:
        q = sample(10)
        run = run + 1 if q["quiet"] else 0
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": time.strftime("%H:%M:%S"), "total": q["total"], "ecores": q["ecores"],
                                 "busy": q["busy"][:4], "quiet": q["quiet"], "run": run}) + "\n")
        if run >= need:
            print("quiet at %s after %.0f min" % (time.strftime("%H:%M:%S"), (time.time() - t0) / 60))
            return True
    print("still not quiet after %.1f h" % ((time.time() - t0) / 3600))
    return False


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if len(sys.argv) > 2 and sys.argv[1] == "--wait":
        sys.exit(0 if wait(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3,
                           float(sys.argv[4]) if len(sys.argv) > 4 else 6.0) else 1)
    secs = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else 10.0
    r = sample(secs)
    if "--json" in sys.argv:
        print(json.dumps(r))
    else:
        print("total %.1f %%, E-cores %s, quiet %s" % (r["total"], r["ecores"], r["quiet"]))
        for share, pid, name in r["busy"]:
            print("  %5.1f %%  %6d  %s" % (share, pid, name))
    sys.exit(0 if r["quiet"] else 1)
