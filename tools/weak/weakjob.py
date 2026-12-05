"""A weak laptop, emulated on a Windows machine with efficiency cores: its CPU (E-cores), its memory (a job's commit
cap) and its disk (the job's I/O rate control), for one command and every process it starts.

    python tools/weak/weakjob.py PROFILE [--mem GB] [--iops N] [--mbps M] [--base BYTES] [--vol C:] [--json OUT]
                                 -- COMMAND ...
    python tools/weak/weakjob.py --cpus        the machine's CPU sets, and one thread's speed on each kind of core

CPU profiles (what each stands for, and what the emulation cannot show: docs/deadline.md, A weak laptop):
  e4   4 E-cores, nothing else: about an Intel N100 laptop
  e2c  2 E-cores under a job CPU cap of 1.03 logical processors: a Celeron N4020's total, no busy loops
  e2h  2 E-cores, each shared with one busy-loop process outside the job: about a Celeron N4020
  e2   2 E-cores, nothing else
  p    no CPU limit (this machine), for the same harness overhead
Memory: --mem GB sets JOB_OBJECT_LIMIT_JOB_MEMORY, the commit of all the job's processes together (Chromium, node and
every child inherit the job; nested jobs - a venv launcher's - count in it).
Disk: --iops N --mbps M set the job's I/O rate control on the volume of --vol (default C:); --base BYTES is the I/O
size an operation counts as (BaseIoSize, default 1 MB). An option it does not know, or one without its value, is
refused (exit 2).

The command is started suspended, put in the job, then resumed: nothing of it runs outside. The job has no breakaway:
a child asking to leave stays (or its start fails and it is started in). What the command leaves running in the job
is waited for too. A line `WEAKJOB {json}` on stderr (and in --json OUT) gives its exit code, wall and CPU seconds,
the job's I/O and its peaks of commit and working set (psutil). Measure on a quiet machine: tools/weak/quiet.py.
As a module: run(profile, cmd, mem_gb=None, iops=None, mbps=None, ...) -> dict.
"""
import ctypes
import json
import os
import struct
import subprocess
import sys
import threading
import time
from ctypes import wintypes

if os.name != "nt":
    sys.exit("weakjob: Windows only (a job object holds the command)")
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
ntdll = ctypes.WinDLL("ntdll")

k32.CreateJobObjectW.restype = wintypes.HANDLE
k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
k32.AssignProcessToJobObject.restype = wintypes.BOOL
k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
k32.SetInformationJobObject.restype = wintypes.BOOL
k32.QueryInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
                                          ctypes.POINTER(wintypes.DWORD)]
k32.QueryInformationJobObject.restype = wintypes.BOOL
k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
k32.CloseHandle.argtypes = [wintypes.HANDLE]
k32.GetCurrentProcess.restype = wintypes.HANDLE
k32.SetProcessAffinityMask.argtypes = [wintypes.HANDLE, ctypes.c_size_t]
k32.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
ntdll.NtResumeProcess.argtypes = [wintypes.HANDLE]
ntdll.NtResumeProcess.restype = ctypes.c_long

CREATE_SUSPENDED = 0x4
JOB_OBJECT_LIMIT_AFFINITY = 0x10
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x200
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
JobObjectBasicProcessIdList = 3
JobObjectBasicAndIoAccountingInformation = 8
JobObjectExtendedLimitInformation = 9
JobObjectLimitViolationInformation = 13
JOB_OBJECT_IO_RATE_CONTROL_ENABLE = 0x1


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [("ReadOperationCount", ctypes.c_ulonglong), ("WriteOperationCount", ctypes.c_ulonglong),
                ("OtherOperationCount", ctypes.c_ulonglong), ("ReadTransferCount", ctypes.c_ulonglong),
                ("WriteTransferCount", ctypes.c_ulonglong), ("OtherTransferCount", ctypes.c_ulonglong)]


class BASIC_LIMIT(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD)]


class EXTENDED_LIMIT(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", BASIC_LIMIT), ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


class BASIC_ACCOUNTING(ctypes.Structure):
    _fields_ = [("TotalUserTime", ctypes.c_longlong), ("TotalKernelTime", ctypes.c_longlong),
                ("ThisPeriodTotalUserTime", ctypes.c_longlong), ("ThisPeriodTotalKernelTime", ctypes.c_longlong),
                ("TotalPageFaultCount", wintypes.DWORD), ("TotalProcesses", wintypes.DWORD),
                ("ActiveProcesses", wintypes.DWORD), ("TotalTerminatedProcesses", wintypes.DWORD)]


class BASIC_AND_IO(ctypes.Structure):
    _fields_ = [("BasicInfo", BASIC_ACCOUNTING), ("IoInfo", IO_COUNTERS)]


class IO_RATE(ctypes.Structure):
    _fields_ = [("MaxIops", ctypes.c_longlong), ("MaxBandwidth", ctypes.c_longlong),
                ("ReservationIops", ctypes.c_longlong), ("VolumeName", wintypes.LPCWSTR),
                ("BaseIoSize", wintypes.ULONG), ("ControlFlags", wintypes.ULONG)]


class LIMIT_VIOLATION(ctypes.Structure):
    _fields_ = [("LimitFlags", wintypes.DWORD), ("ViolationLimitFlags", wintypes.DWORD),
                ("IoReadBytes", ctypes.c_ulonglong), ("IoReadBytesLimit", ctypes.c_ulonglong),
                ("IoWriteBytes", ctypes.c_ulonglong), ("IoWriteBytesLimit", ctypes.c_ulonglong),
                ("PerJobUserTime", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("JobMemory", ctypes.c_ulonglong), ("JobMemoryLimit", ctypes.c_ulonglong),
                ("RateControlTolerance", ctypes.c_int), ("RateControlToleranceLimit", ctypes.c_int)]


def cpu_sets():
    """Every logical processor: its number, its core, and its efficiency class (0: an E-core on a hybrid CPU)."""
    n = wintypes.ULONG(0)
    k32.GetSystemCpuSetInformation(None, 0, ctypes.byref(n), None, 0)
    buf = ctypes.create_string_buffer(n.value)
    if not k32.GetSystemCpuSetInformation(buf, n, ctypes.byref(n), None, 0):
        raise OSError(ctypes.get_last_error())
    out, off = [], 0
    raw = buf.raw
    while off < n.value:
        size = struct.unpack_from("<I", raw, off)[0]
        lp, core, llc, numa, eff = struct.unpack_from("<BBBBB", raw, off + 14)
        out.append({"lp": lp, "core": core, "eff": eff})
        off += size
    return out


def show_cpus():
    sets = cpu_sets()
    if len({s['eff'] for s in sets}) < 2:
        print('one kind of core here: the profiles take the first cores, not E-cores')
    for s in sets:
        print(s)
    bench = "import time\nt=time.perf_counter()\nx=0\nfor i in range(20000000): x+=i\nprint(round(time.perf_counter()-t,3))"
    for lp in sorted({s["lp"] for s in sets if s["eff"] == 0})[:1] + sorted({s["lp"] for s in sets if s["eff"] > 0})[:1]:
        p = subprocess.Popen([sys.executable, "-c", bench], stdout=subprocess.PIPE)
        k32.SetProcessAffinityMask(wintypes.HANDLE(int(p._handle)), ctypes.c_size_t(1 << lp))
        print("lp", lp, "seconds", p.communicate()[0].decode().strip())


def _err(what):
    e = ctypes.get_last_error()
    return OSError(e, "%s: %s" % (what, ctypes.FormatError(e).strip()))


def nt_volume(drive="C:"):
    """The NT device name of a drive (\\Device\\HarddiskVolume3)."""
    buf = ctypes.create_unicode_buffer(1024)
    if not k32.QueryDosDeviceW(drive, buf, 1024):
        raise _err("QueryDosDevice")
    return buf.value


def cores(profile):
    """(the logical processors the job may use, the number of busy loops on each)."""
    sets = cpu_sets()
    ecores = sorted(s["lp"] for s in sets if s["eff"] == 0)
    return {"e4": (ecores[:4], 0), "e2h": (ecores[:2], 1), "e2": (ecores[:2], 0), "e2c": (ecores[:2], 0),
            "p": ([], 0)}[profile]


class Job:
    def __init__(self, profile="p", mem_gb=None, iops=None, mbps=None, vol="C:", kill_on_close=True, base_io=1 << 20):
        self.profile, self.mem_gb, self.iops, self.mbps, self.base_io = profile, mem_gb, iops, mbps, base_io
        self.h = k32.CreateJobObjectW(None, None)
        if not self.h:
            raise _err("CreateJobObject")
        use, hogs = cores(profile)
        lim = EXTENDED_LIMIT()
        flags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE if kill_on_close else 0
        if use:
            flags |= JOB_OBJECT_LIMIT_AFFINITY
            lim.BasicLimitInformation.Affinity = sum(1 << i for i in use)
        if mem_gb:
            flags |= JOB_OBJECT_LIMIT_JOB_MEMORY
            lim.JobMemoryLimit = int(mem_gb * 1024 ** 3)
        lim.BasicLimitInformation.LimitFlags = flags
        if not k32.SetInformationJobObject(self.h, JobObjectExtendedLimitInformation, ctypes.byref(lim),
                                           ctypes.sizeof(lim)):
            raise _err("SetInformationJobObject(limits)")
        if profile == "e2c":
            # 2 E-cores sharing one E-core's worth of cycles (once called e2cap): a Celeron N4020's total without busy
            # loops, whose time slices hold a thread woken by another for a quantum (npm ci took 134 s under e2h)
            class _Rate(ctypes.Structure):
                _fields_ = [("ControlFlags", wintypes.DWORD), ("CpuRate", wintypes.DWORD)]
            rate = _Rate(0x1 | 0x4, int(10000 * 1.03 / len(cpu_sets())))
            if not k32.SetInformationJobObject(self.h, 15, ctypes.byref(rate), ctypes.sizeof(rate)):
                raise _err("SetInformationJobObject(cpu rate)")
        self.io_set = None
        if iops or mbps:
            self.io_set = self.set_io(iops, mbps, vol)
        # busy loops outside the job, each pinned to one of its cores (e2h)
        self.hogs = []
        for cpu in use:
            for _ in range(hogs):
                p = subprocess.Popen([sys.executable, "-c", "while True: pass"])
                k32.SetProcessAffinityMask(wintypes.HANDLE(int(p._handle)), 1 << cpu)
                self.hogs.append(p)

    def set_io(self, iops, mbps, vol):
        names = []
        if vol:
            names.append(nt_volume(vol))
        names.append(None)
        tried = []
        for name in names:
            info = IO_RATE()
            info.MaxIops = int(iops or 0)
            info.MaxBandwidth = int((mbps or 0) * 1024 * 1024)
            info.ReservationIops = 0
            info.VolumeName = name
            info.BaseIoSize = int(self.base_io or 0)
            info.ControlFlags = JOB_OBJECT_IO_RATE_CONTROL_ENABLE
            f = k32.SetIoRateControlInformationJobObject
            f.argtypes = [wintypes.HANDLE, ctypes.POINTER(IO_RATE)]
            f.restype = wintypes.DWORD
            r = f(self.h, ctypes.byref(info))
            le = ctypes.get_last_error()
            tried.append({"volume": name, "ret": r, "last_error": le, "msg": ctypes.FormatError(le).strip()})
            if r:
                return {"volume": name, "iops": iops, "mbps": mbps, "base_io": self.base_io, "tried": tried}
        raise OSError("SetIoRateControlInformationJobObject refused: %s" % tried)

    def query_io(self):
        """What the job's I/O rate control holds (QueryIoRateControlInformationJobObject)."""
        f = k32.QueryIoRateControlInformationJobObject
        f.argtypes = [wintypes.HANDLE, wintypes.LPCWSTR, ctypes.POINTER(ctypes.POINTER(IO_RATE)),
                      ctypes.POINTER(wintypes.ULONG)]
        f.restype = wintypes.DWORD
        out = []
        for name in (None,):
            blocks = ctypes.POINTER(IO_RATE)()
            n = wintypes.ULONG(0)
            r = f(self.h, name, ctypes.byref(blocks), ctypes.byref(n))
            row = {"ret": r, "last_error": ctypes.get_last_error(), "n": n.value, "blocks": []}
            for i in range(n.value):
                b = blocks[i]
                row["blocks"].append({"iops": b.MaxIops, "bw": b.MaxBandwidth, "vol": b.VolumeName,
                                      "flags": b.ControlFlags})
            out.append(row)
            if n.value:
                k32.FreeMemoryJobObject(blocks)
        return out

    def add(self, handle):
        if not k32.AssignProcessToJobObject(self.h, wintypes.HANDLE(handle)):
            raise _err("AssignProcessToJobObject")

    def contains(self, handle):
        b = wintypes.BOOL(0)
        k32.IsProcessInJob(wintypes.HANDLE(handle), self.h, ctypes.byref(b))
        return bool(b.value)

    def pids(self):
        class PID_LIST(ctypes.Structure):
            _fields_ = [("assigned", wintypes.DWORD), ("listed", wintypes.DWORD),
                        ("ids", ctypes.c_size_t * 1024)]
        buf = PID_LIST()
        if not k32.QueryInformationJobObject(self.h, JobObjectBasicProcessIdList, ctypes.byref(buf),
                                             ctypes.sizeof(buf), None):
            return []
        return [int(buf.ids[i]) for i in range(min(buf.listed, 1024))]

    def accounting(self):
        a = BASIC_AND_IO()
        k32.QueryInformationJobObject(self.h, JobObjectBasicAndIoAccountingInformation, ctypes.byref(a),
                                      ctypes.sizeof(a), None)
        lim = EXTENDED_LIMIT()
        k32.QueryInformationJobObject(self.h, JobObjectExtendedLimitInformation, ctypes.byref(lim),
                                      ctypes.sizeof(lim), None)
        io = a.IoInfo
        return {"cpu_s": round((a.BasicInfo.TotalUserTime + a.BasicInfo.TotalKernelTime) / 1e7, 2),
                "user_s": round(a.BasicInfo.TotalUserTime / 1e7, 2),
                "processes": a.BasicInfo.TotalProcesses, "active": a.BasicInfo.ActiveProcesses,
                "page_faults": a.BasicInfo.TotalPageFaultCount,
                "read_ops": io.ReadOperationCount, "read_bytes": io.ReadTransferCount,
                "write_ops": io.WriteOperationCount, "write_bytes": io.WriteTransferCount,
                "other_ops": io.OtherOperationCount,
                "peak_job_commit": lim.PeakJobMemoryUsed, "peak_process_commit": lim.PeakProcessMemoryUsed}

    def close(self):
        for p in self.hogs:
            try:
                p.kill()
            except OSError:
                pass
        if self.h:
            k32.TerminateJobObject(self.h, 1)
            k32.CloseHandle(self.h)
            self.h = None


def _ws_sampler(job, stop, out, period=0.25, tick=None):
    """The sum of the job's processes' working sets (and private bytes), sampled: its peak; the names of
    the programs seen in the job; tick(job, out) on every round."""
    import psutil
    peak_ws = peak_priv = 0
    procs = {}
    names = out.setdefault("names", {})
    while not stop.is_set():
        ws = priv = 0
        for pid in job.pids():
            p = procs.get(pid)
            if p is None:
                try:
                    p = procs[pid] = psutil.Process(pid)
                    n = p.name()
                    names[n] = names.get(n, 0) + 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            try:
                mi = p.memory_info()
                ws += mi.rss
                priv += getattr(mi, "private", 0)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                procs.pop(pid, None)
        peak_ws, peak_priv = max(peak_ws, ws), max(peak_priv, priv)
        out["peak_ws_sum"], out["peak_private_sum"] = peak_ws, peak_priv
        if tick:
            try:
                tick(job, out)
            except Exception as e:                      # noqa: BLE001
                out["tick_error"] = repr(e)
        stop.wait(period)


def run(profile, cmd, mem_gb=None, iops=None, mbps=None, vol="C:", env=None, cwd=None, timeout=None,
        stdout=None, stderr=None, sample=True, base_io=1 << 20, tick=None, period=0.25):
    """Run cmd under the emulation; its exit code, wall time, the job's accounting and peaks."""
    job = Job(profile, mem_gb, iops, mbps, vol, base_io=base_io)
    res = {"profile": profile, "mem_gb": mem_gb, "iops": iops, "mbps": mbps, "io_set": job.io_set}
    stop = threading.Event()
    th = None
    try:
        t0 = time.perf_counter()
        res["t0"] = t0
        p = subprocess.Popen(cmd, env=env, cwd=cwd, stdout=stdout, stderr=stderr,
                             creationflags=CREATE_SUSPENDED)
        job.add(int(p._handle))
        if ntdll.NtResumeProcess(wintypes.HANDLE(int(p._handle))) != 0:
            raise OSError("NtResumeProcess failed")
        if sample:
            th = threading.Thread(target=_ws_sampler, args=(job, stop, res, period, tick), daemon=True)
            th.start()
        try:
            rc = p.wait(timeout)
        except subprocess.TimeoutExpired:
            rc = "timeout"
        res["cmd_s"] = round(time.perf_counter() - t0, 2)
        # what the command left running in the job (a detached worker) is waited for too
        while job.pids():
            if timeout and time.perf_counter() - t0 > timeout:
                res["left_running"] = job.pids()
                break
            time.sleep(0.2)
        res["wall_s"] = round(time.perf_counter() - t0, 2)
        res["rc"] = rc
        res.update(job.accounting())
    finally:
        stop.set()
        if th:
            th.join(2)
        job.close()
    return res


def main(argv):
    if not argv or argv[0] in ("-h", "--help") or (argv[0] != "--cpus" and "--" not in argv):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    if argv[0] == "--cpus":
        show_cpus()
        return 0
    prof = argv[0]
    if prof not in ("e4", "e2c", "e2h", "e2", "p"):
        print("weakjob: no profile %r (e4, e2c, e2h, e2, p)" % prof, file=sys.stderr)
        return 2
    cmd = argv[argv.index("--") + 1:]
    opts = argv[1:argv.index("--")]
    if not cmd:
        print("weakjob: no command after --", file=sys.stderr)
        return 2
    known = {"--mem": ("mem_gb", float), "--iops": ("iops", int), "--mbps": ("mbps", float), "--base": ("base_io", int),
             "--vol": ("vol", str), "--json": ("json", str)}
    kw = {}
    i = 0
    while i < len(opts):
        k = opts[i]
        if k not in known:
            print("weakjob: no option %r before -- (%s)" % (k, ", ".join(known)), file=sys.stderr)
            return 2
        if i + 1 >= len(opts):
            print("weakjob: %s needs a value" % k, file=sys.stderr)
            return 2
        name, kind = known[k]
        try:
            kw[name] = kind(opts[i + 1])
        except ValueError:
            print("weakjob: %s takes a number, not %r" % (k, opts[i + 1]), file=sys.stderr)
            return 2
        i += 2
    out = kw.pop("json", None)
    res = run(prof, cmd, **kw)
    s = json.dumps(res)
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(s + "\n")
    print("WEAKJOB " + s, file=sys.stderr)
    return res["rc"] if isinstance(res["rc"], int) else 124


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
