"""The memory free now, for the tables step's model processes (KNOWN-ISSUES 242): the standard library alone.

free_memory() -> {"phys": bytes of physical memory free (Windows' available physical, Linux MemAvailable, macOS's
free and inactive pages), "commit": bytes of commit left or None (Windows: the commit limit - RAM and the pagefile as
it is now - less the commit charge; Linux under vm.overcommit_memory = 2: CommitLimit less Committed_AS), "room":
bytes left under a limit of the read's own or None (a Windows job's memory limit less its use, a Linux cgroup's),
"per": a Windows job's limit on each process's commit or None, and "why" where a figure did not answer}.
READ_PAGE_TEST_MEMORY (a JSON object of those keys, in bytes) stands in for them, with "fake": true - figures that
do not fall as processes take memory, so the caller subtracts its processes itself: the suites and the measurements
never squeeze a machine's memory to see the rule work. alive(pid, since) tells whether a process still runs - the
same one, when started(pid) was kept as `since`.

cgroup_room() and cgroup_cpus(): a Linux cgroup's memory room and CPU quota, each the smallest from the read's cgroup
up to the root (KNOWN-ISSUES 284, 285). READ_PAGE_TEST_CGROUP names a folder that stands for / (proc/self/cgroup and
sys/fs/cgroup in it): the suites point both at a faked cgroup on any OS, and free_memory() takes its room there too.

cpu_classes() and where(): a hybrid CPU's kinds of cores and the core a thread runs on now (Windows), from which the
read tells that Windows keeps its processes on the slower cores (KNOWN-ISSUES 283); core_speed(): how many times a
fastest core's time the same work takes there. READ_PAGE_TEST_CPU_CLASSES ("0-15:1,16-19:0"), READ_PAGE_TEST_WHERE
("16,17", taken in turn) and READ_PAGE_TEST_CORE_SPEED ("2.4") stand in for them on any OS.
"""
import json
import os
import sys
import threading
import time


def _test_figures():
    raw = os.environ.get("READ_PAGE_TEST_MEMORY")
    if not raw:
        return None
    try:
        got = json.loads(raw)
        out = {k: (int(got[k]) if got.get(k) is not None else None) for k in ("phys", "commit", "room", "per")}
        out["fake"] = True           # figures that do not fall as processes take memory: the caller counts them
        return out
    except (ValueError, TypeError, AttributeError):
        return None


def free_memory():
    fake = _test_figures()
    if fake is not None:
        return fake
    try:
        if os.name == "nt":
            got = _windows()
        elif sys.platform == "darwin":
            got = _macos()
        else:
            return _linux()
        if os.environ.get("READ_PAGE_TEST_CGROUP"):            # (a faked cgroup counts on any OS: the suites)
            room = cgroup_room()
            if room is not None:
                got["room"] = room if got.get("room") is None else min(got["room"], room)
        return got
    except Exception:                                          # noqa: BLE001 - no figure is no rule: one process
        return {"phys": None, "commit": None, "room": None}


def _windows():
    import ctypes
    from ctypes import wintypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    st = MEMORYSTATUSEX()
    st.dwLength = ctypes.sizeof(st)
    if not k32.GlobalMemoryStatusEx(ctypes.byref(st)):
        return {"phys": None, "commit": None, "room": None}
    # ullAvailPageFile: the commit limit less the commit charge - what every program on the machine may still
    # reserve before allocations fail; the pagefile counts as it is now, never as it might grow
    out = {"phys": int(st.ullAvailPhys), "commit": int(st.ullAvailPageFile), "room": None, "per": None}
    out.update(_windows_job(k32))
    return out


def _windows_job(k32):
    """What a job the read runs in holds it to: {"room": what is left under the job's memory limit, "per": its limit
    on each process's commit (JOB_OBJECT_LIMIT_PROCESS_MEMORY: a model process under it dies at its load), "why": a
    query that did not answer}; {} outside a job. Windows answers for the read's own job, the innermost: a limit of a
    job around it (a sandbox's, a CI runner's) is not seen (KNOWN-ISSUES 317)."""
    import ctypes
    from ctypes import wintypes

    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.IsProcessInJob.argtypes = (wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL))
    inside = wintypes.BOOL(False)
    if not k32.IsProcessInJob(k32.GetCurrentProcess(), None, ctypes.byref(inside)) or not inside.value:
        return {}

    class IO(ctypes.Structure):
        _fields_ = [(n, ctypes.c_ulonglong) for n in ("r", "w", "o", "rb", "wb", "ob")]

    class BASIC(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class EXTENDED(ctypes.Structure):
        _fields_ = [("Basic", BASIC), ("Io", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    class USAGE(ctypes.Structure):
        _fields_ = [("JobMemory", ctypes.c_ulonglong), ("PeakJobMemoryUsed", ctypes.c_ulonglong)]
    k32.QueryInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD,
                                              ctypes.POINTER(wintypes.DWORD))
    lim = EXTENDED()
    if not k32.QueryInformationJobObject(None, 9, ctypes.byref(lim), ctypes.sizeof(lim), None):
        return {"why": "the job's limits did not answer (error %d)" % ctypes.get_last_error()}
    out = {}
    if lim.Basic.LimitFlags & 0x100 and lim.ProcessMemoryLimit:          # JOB_OBJECT_LIMIT_PROCESS_MEMORY
        out["per"] = int(lim.ProcessMemoryLimit)
    if not lim.Basic.LimitFlags & 0x200 or not lim.JobMemoryLimit:       # JOB_OBJECT_LIMIT_JOB_MEMORY
        return out
    use = USAGE()
    if not k32.QueryInformationJobObject(None, 28, ctypes.byref(use), ctypes.sizeof(use), None):   # memory usage
        out["why"] = "the job's memory use did not answer (error %d): its limit is not counted" % ctypes.get_last_error()
        return out
    out["room"] = max(0, int(lim.JobMemoryLimit) - int(use.JobMemory))
    return out


def _meminfo():
    out = {}
    with open("/proc/meminfo", encoding="ascii", errors="replace") as fh:
        for line in fh:
            name, _, rest = line.partition(":")
            parts = rest.split()
            if parts and parts[0].isdigit():
                out[name.strip()] = int(parts[0]) * 1024
    return out


def _linux():
    mi = _meminfo()
    phys = mi.get("MemAvailable", mi.get("MemFree"))
    commit = None
    try:
        with open("/proc/sys/vm/overcommit_memory", encoding="ascii") as fh:
            if fh.read().strip() == "2" and "CommitLimit" in mi and "Committed_AS" in mi:
                commit = max(0, mi["CommitLimit"] - mi["Committed_AS"])
    except OSError:
        pass
    return {"phys": phys, "commit": commit, "room": cgroup_room()}


def _read_int(path):
    try:
        with open(path, encoding="ascii") as fh:
            v = fh.read().strip()
        return None if v in ("", "max") else int(v)
    except (OSError, ValueError):
        return None


def cgroup_root():
    """The folder that stands for / in a cgroup's files: READ_PAGE_TEST_CGROUP (the suites, any OS), else / on
    Linux, None elsewhere."""
    fake = os.environ.get("READ_PAGE_TEST_CGROUP")
    if fake:
        return fake
    return "/" if sys.platform.startswith("linux") else None


def _cgroup_dirs(root, controller):
    """The folders of the read's cgroup and of every cgroup above it, its own first, where `controller`'s files
    may be: v2's hierarchy (a line 0::PATH) and v1's mount of the controller (N:CONTROLLERS:PATH). A container
    without a cgroup namespace of its own names its cgroup by the host's path (/docker/<id>), which is not under
    the container's mount - that mount is its cgroup -: the folders that are not there are passed over, and the
    mount's root is the last. A limit set on a parent (a pod's) is in a folder above."""
    try:
        with open(os.path.join(root, "proc", "self", "cgroup"), encoding="utf-8", errors="replace") as fh:
            lines = [ln.strip().split(":", 2) for ln in fh if ln.strip()]
    except OSError:
        return []
    base = os.path.join(root, "sys", "fs", "cgroup")
    dirs = []
    for parts in lines:
        if len(parts) != 3:
            continue
        names = [n for n in parts[1].split(",") if n]
        if parts[0] == "0" and not names:                                            # v2
            mount = base
        elif controller in names:                                                    # v1
            mount = next((m for m in (os.path.join(base, parts[1]), os.path.join(base, controller))
                          if os.path.isdir(m)), None)
            if mount is None:
                continue
        else:
            continue
        steps = [s for s in parts[2].split("/") if s and s not in (".", "..")]
        for k in range(len(steps), -1, -1):
            d = os.path.join(mount, *steps[:k])
            if os.path.isdir(d) and d not in dirs:
                dirs.append(d)
    return dirs


def cgroup_room(root=None):
    """The room under the memory limits of the read's cgroup and every cgroup above it - v2 memory.max less
    memory.current, v1 memory.limit_in_bytes less memory.usage_in_bytes -, the smallest; None without a limit:
    a container's /proc/meminfo shows the host's memory. It read the read's own cgroup's file alone, at the path
    /proc/self/cgroup names: a v1 container without its own cgroup namespace, or a pod's limit, was not seen
    (KNOWN-ISSUES 285)."""
    root = root or cgroup_root()
    if not root:
        return None
    best = None
    for d in _cgroup_dirs(root, "memory"):
        for limit_name, used_name in (("memory.max", "memory.current"),
                                      ("memory.limit_in_bytes", "memory.usage_in_bytes")):
            limit, used = _read_int(os.path.join(d, limit_name)), _read_int(os.path.join(d, used_name))
            if limit is not None and used is not None and limit < (1 << 60):     # v1 has no "max": a huge number
                room = max(0, limit - used)
                best = room if best is None else min(best, room)
    return best


def cgroup_cpus(root=None):
    """The CPUs the CPU quotas of the read's cgroup and every cgroup above it give - v2 cpu.max "QUOTA PERIOD",
    v1 cpu.cfs_quota_us over cpu.cfs_period_us -, rounded up, the smallest; None without a quota: the affinity
    of a container given two CPUs of 32 shows 32 (KNOWN-ISSUES 284)."""
    root = root or cgroup_root()
    if not root:
        return None
    best = None
    for d in _cgroup_dirs(root, "cpu"):
        quota = period = None
        try:
            with open(os.path.join(d, "cpu.max"), encoding="ascii") as fh:
                f = fh.read().split()
            if f and f[0] != "max":
                quota, period = int(f[0]), int(f[1]) if len(f) > 1 else 100000
        except (OSError, ValueError):
            pass
        if quota is None:
            quota = _read_int(os.path.join(d, "cpu.cfs_quota_us"))
            period = _read_int(os.path.join(d, "cpu.cfs_period_us"))
        if quota and period and quota > 0 and period > 0:
            n = max(1, -(-quota // period))                     # rounded up
            best = n if best is None else min(best, n)
    return best


def _macos():
    import subprocess
    out = subprocess.run(["vm_stat"], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         timeout=5).stdout
    size, pages = 4096, {}
    for line in out.splitlines():
        if "page size of" in line:
            digits = [w for w in line.split() if w.isdigit()]
            if digits:
                size = int(digits[0])
        name, _, rest = line.partition(":")
        v = rest.strip().rstrip(".")
        if v.isdigit():
            pages[name.strip()] = int(v)
    free = pages.get("Pages free", 0) + pages.get("Pages inactive", 0) + pages.get("Pages speculative", 0)
    return {"phys": free * size, "commit": None, "room": None}


def started(pid):
    """When process `pid` started, as the OS keeps it - Windows: its creation time (100 ns since 1601), Linux: its start
    in clock ticks after boot (/proc/PID/stat) -, or None where the OS will not say (macOS here, a process gone): what
    tells a process from a later one that got its pid (KNOWN-ISSUES 316)."""
    if not pid or pid <= 0:
        return None
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            k32.OpenProcess.restype = wintypes.HANDLE
            k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
            k32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
            k32.CloseHandle.argtypes = (wintypes.HANDLE,)
            h = k32.OpenProcess(0x1000, False, pid)              # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return None
            try:
                t = [wintypes.FILETIME() for _ in range(4)]
                if not k32.GetProcessTimes(h, *(ctypes.byref(x) for x in t)):
                    return None
                return (t[0].dwHighDateTime << 32) | t[0].dwLowDateTime
            finally:
                k32.CloseHandle(h)
        if sys.platform.startswith("linux"):
            with open("/proc/%d/stat" % pid, encoding="ascii", errors="replace") as fh:
                data = fh.read()
            return int(data[data.rindex(")") + 2:].split()[19])   # field 22, its name (in parentheses) set aside
    except (OSError, ValueError, IndexError, AttributeError):
        return None
    return None


def alive(pid, since=None):
    """Does process `pid` still run - and, `since` given (started() of it when it was noted), is it the same process,
    not a later one that got its pid?"""
    if not pid or pid <= 0:
        return False
    if since is not None:
        now_started = started(pid)
        if now_started is not None and now_started != since:
            return False
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k32.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        k32.CloseHandle.argtypes = (wintypes.HANDLE,)
        h = k32.OpenProcess(0x1000, False, pid)                  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ctypes.get_last_error() == 5                 # access denied: it is there
        try:
            code = wintypes.DWORD()
            return bool(k32.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259     # STILL_ACTIVE
        finally:
            k32.CloseHandle(h)
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except OSError:
        return False


_CLASSES = []                  # cpu_classes() once a process: [{index: class}]
_CORES = {}                    # ... and each of those CPUs' physical core (CoreIndex): HT siblings share one


def _test_classes(raw):
    """READ_PAGE_TEST_CPU_CLASSES: "0-15:1,16-19:0" - logical CPUs (one or a range) and their class."""
    out = {}
    try:
        for part in raw.split(","):
            cpus, _, cls = part.strip().partition(":")
            lo, _, hi = cpus.partition("-")
            for n in range(int(lo), int(hi or lo) + 1):
                out[n] = int(cls)
    except ValueError:
        return {}
    return out


def cpu_classes():
    """The efficiency class of each logical CPU this process may use, {index: class} (index: its group times 64 and
    its number, as where() gives it), Windows' own (GetSystemCpuSetInformation's EfficiencyClass): a hybrid CPU's
    P-cores are a class above its E-cores - an i7-12700K's sixteen P-core threads 1, its four E-cores 0 -, every CPU
    of another the same class. {} where the OS does not say (POSIX, Windows before 10, a machine of more than one
    processor group), and what READ_PAGE_TEST_CPU_CLASSES says where it is set."""
    raw = os.environ.get("READ_PAGE_TEST_CPU_CLASSES")
    if raw:
        return _test_classes(raw)
    if _CLASSES:
        return _CLASSES[0]
    out = {}
    if os.name == "nt":
        try:
            import ctypes
            import struct
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            k32.GetCurrentProcess.restype = wintypes.HANDLE
            k32.GetSystemCpuSetInformation.argtypes = (ctypes.c_void_p, wintypes.ULONG, ctypes.POINTER(wintypes.ULONG),
                                                       wintypes.HANDLE, wintypes.ULONG)
            k32.GetProcessAffinityMask.argtypes = (wintypes.HANDLE, ctypes.POINTER(ctypes.c_size_t),
                                                   ctypes.POINTER(ctypes.c_size_t))
            size = wintypes.ULONG(0)
            k32.GetSystemCpuSetInformation(None, 0, ctypes.byref(size), None, 0)
            buf = ctypes.create_string_buffer(size.value)
            mine, system = ctypes.c_size_t(), ctypes.c_size_t()
            if (size.value and k32.GetSystemCpuSetInformation(buf, size, ctypes.byref(size), None, 0)
                    and k32.GetProcessAffinityMask(k32.GetCurrentProcess(), ctypes.byref(mine), ctypes.byref(system))):
                raw_sets, off, sets = buf.raw[:size.value], 0, []
                # SYSTEM_CPU_SET_INFORMATION: Size, Type, then Id, Group (a WORD at 12), LogicalProcessorIndex,
                # CoreIndex, LastLevelCacheIndex, NumaNodeIndex, EfficiencyClass (bytes 14-18)
                while off + 19 <= len(raw_sets):
                    each, kind = struct.unpack_from("<II", raw_sets, off)
                    if each < 19:
                        break
                    if kind == 0:                                        # CpuSetInformation
                        group = struct.unpack_from("<H", raw_sets, off + 12)[0]
                        sets.append((group, raw_sets[off + 14], raw_sets[off + 18], raw_sets[off + 15]))
                    off += each
                # the affinity mask is the process's group's alone: on a machine of several groups nothing is said
                if sets and all(s[0] == 0 for s in sets):
                    out = {n: c for _g, n, c, _core in sets if mine.value >> n & 1}
                    _CORES.update({n: core for _g, n, _c, core in sets if mine.value >> n & 1})
        except Exception:                                       # noqa: BLE001 - no classes said: none used
            out = {}
    _CLASSES.append(out)
    return out


def cpu_cores():
    """The physical core of each logical CPU cpu_classes() names, {index: core} (CoreIndex: a P-core's two HT threads
    share one), {} where it does not say or READ_PAGE_TEST_CPU_CLASSES stands in."""
    if os.environ.get("READ_PAGE_TEST_CPU_CLASSES"):
        return {}
    cpu_classes()
    return dict(_CORES)


_WHERE = {"f": None, "k": 0}


def where():
    """The logical CPU the calling thread runs on now - its group times 64 and its number (GetCurrentProcessorNumberEx)
    -, None where the OS does not say (every OS but Windows here). READ_PAGE_TEST_WHERE ("16,17,18,19") gives its
    numbers in turn, on any OS."""
    raw = os.environ.get("READ_PAGE_TEST_WHERE")
    if raw:
        try:
            seq = [int(x) for x in raw.split(",") if x.strip()]
        except ValueError:
            return None
        _WHERE["k"] += 1
        return seq[_WHERE["k"] % len(seq)] if seq else None
    if os.name != "nt":
        return None
    try:
        f = _WHERE["f"]
        if f is None:
            import ctypes

            class PN(ctypes.Structure):
                _fields_ = [("Group", ctypes.c_ushort), ("Number", ctypes.c_ubyte), ("Reserved", ctypes.c_ubyte)]
            get = ctypes.WinDLL("kernel32").GetCurrentProcessorNumberEx
            get.argtypes, get.restype = (ctypes.POINTER(PN),), None

            def f():
                pn = PN()                                       # (one a call: threads may ask together)
                get(ctypes.byref(pn))
                return pn.Group * 64 + pn.Number
            _WHERE["f"] = f
        return f()
    except Exception:                                           # noqa: BLE001
        _WHERE["f"] = lambda: None
        return None


CORE_SPEED_LOOP = 100000       # a short loop of Python: 3-7 ms on a P-core here
CORE_SPEED_MOST = 4.0          # the most it says: a read's time bounds the rest
CORE_SPEED_CORES = 8           # the fastest class's physical cores it is measured on, at most (an i7-12700K has 8)


def core_speed(fast, slow, loops=5):
    """How many times a fastest core's time the same work takes on the logical CPU `slow` as Windows runs this process
    there now - a hybrid CPU's E-core, where it keeps a read that is not in the foreground (EcoQoS) - against its
    P-cores `fast` (a logical CPU or a list of them, KNOWN-ISSUES 283): a loop of Python in a thread of its own, put on
    each CPU in turn - its runs one after another, an uncounted quarter run first; on the fast ones three runs each,
    the thread's power throttling off; on the slow one `loops` runs, as the system has it -, each run timed by the
    thread's own cycles (QueryThreadCycleTime: another thread's turns on that CPU do not count; the clock where they
    cannot be read), the fastest of the fast ones' runs against the fastest of the slow one's (speed_of). A run that
    shared its core with other work is longer, and the read's pace counts that waiting already: the medians of three
    runs read 3.4-3.5 twice in eight reads whose E-cores other background work kept 50-78 % busy, against 2.2-2.4. A
    busy HT sibling slows the run itself, cycles and all: four P-cores measured alone read 1.03-1.14 while other work
    held them, both threads of each - a user's work in another app, when Windows keeps the read on the E-cores -, and
    the fastest class's every core 1.95-2.23 then (the wave C review's M1); with every P-core thread busy no core is
    free, and it reads about 1.1. An i7-12700K's E-core took 2.1-2.4 times a P-core's time, with EcoQoS or without. 1.0
    where it is not measured: any OS but Windows, a CPU the thread could not be put on, a run that did not end in a
    second; READ_PAGE_TEST_CORE_SPEED says it on any OS."""
    raw = os.environ.get("READ_PAGE_TEST_CORE_SPEED")
    if raw:
        try:
            return min(CORE_SPEED_MOST, max(1.0, float(raw)))
        except ValueError:
            return 1.0
    fasts = [fast] if isinstance(fast, int) else list(fast)
    if os.name != "nt" or not fasts or slow in fasts or not all(0 <= c < 64 for c in fasts + [slow]):
        return 1.0
    got = {}

    def run():
        try:
            import ctypes
            from ctypes import wintypes

            class State(ctypes.Structure):              # THREAD_POWER_THROTTLING_STATE
                _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG), ("StateMask", wintypes.ULONG)]
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            k32.GetCurrentThread.restype = wintypes.HANDLE
            k32.SetThreadAffinityMask.restype = ctypes.c_size_t
            k32.SetThreadAffinityMask.argtypes = (wintypes.HANDLE, ctypes.c_size_t)
            k32.SetThreadInformation.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
            k32.QueryThreadCycleTime.argtypes = (wintypes.HANDLE, ctypes.POINTER(ctypes.c_ulonglong))
            me = k32.GetCurrentThread()
            cycles = ctypes.c_ulonglong()
            by_cycles = bool(k32.QueryThreadCycleTime(me, ctypes.byref(cycles)))

            def now():
                """This thread's cycles (the clock's seconds where they cannot be read): one measure for every run."""
                if by_cycles:
                    k32.QueryThreadCycleTime(me, ctypes.byref(cycles))
                    return float(cycles.value)
                return time.perf_counter()
            took = {True: [], False: []}
            for cpu, quick, runs in [(c, True, 3) for c in fasts] + [(slow, False, loops)]:
                # ThreadPowerThrottling (3): execution speed not throttled on a fast one (its full pace), on the slow
                # one the thread follows the process, as the model's processes run there
                st = State(1, 1 if quick else 0, 0)
                k32.SetThreadInformation(me, 3, ctypes.byref(st), ctypes.sizeof(st))
                if not k32.SetThreadAffinityMask(me, 1 << cpu):
                    return
                # a quarter run first, not counted: a core woken from idle takes milliseconds to reach its clock (runs
                # taken in turn on two CPUs read 1.2-1.5 now and then, against 2.1-2.4)
                for k in range(runs + 1):
                    w, t, x = time.perf_counter(), now(), 0
                    for i in range(CORE_SPEED_LOOP if k else CORE_SPEED_LOOP // 4):
                        x += i
                    dt, dw = now() - t, time.perf_counter() - w
                    if k and where() == cpu and dw < 1.0:
                        took[quick].append(dt)
            got["r"] = speed_of(took[True], took[False])
        except Exception:                                       # noqa: BLE001 - not measured: 1.0
            pass
    th = threading.Thread(target=run, daemon=True)               # (the caller's thread keeps its CPUs and state)
    th.start()
    th.join(3.0)
    return got.get("r", 1.0)


def speed_of(fast_runs, slow_runs):
    """core_speed's figure from each CPU's runs (cycles or seconds, one measure for all): the fastest slow run over the
    fastest fast one, 1 to CORE_SPEED_MOST - a run that shared the slow core with other work, or the first on a fast
    core woken from idle, does not move it. A run that counted nothing (a counter that stood still) is no run: a fast
    one read CORE_SPEED_MOST through the floor under the divisor. 1.0 where either has no run."""
    fast_runs = [r for r in fast_runs if r > 0]
    slow_runs = [r for r in slow_runs if r > 0]
    if not fast_runs or not slow_runs:
        return 1.0
    return min(CORE_SPEED_MOST, max(1.0, min(slow_runs) / max(1e-6, min(fast_runs))))
