"""Which program called the skill, and how much of an answer it passes on to its model.

THE TABLE is for people: read and correct it by itself, the code below only reads it. A row is a program.

  process     what the program is started as: the name of its process, or of its package when it runs under node, bun or
              Python; with * in it, the command line of the shell that it starts. The nearest program above the command
              is the one that reads its output
  variables   what it sets for the commands it runs, NAME or NAME=value. The first is its own sign, the others it sets
              beside it. A ? after the first: it is there for another purpose, and its lack says nothing
  over MCP    the name it gives itself to an MCP server; * stands for any end of it
  output, result
              how much of a command's output, and of an MCP tool's result, reaches the model whole, in the unit the
              program counts: chars (UTF-16 units), bytes, lines, tokens, json (chars of a result's JSON, where the end
              of a line and a quote are two); several with commas, the first one reached cuts.
              A + after the number: no less than this, more under a model or a setting that cannot be seen from here.
              A variable after the unit: the user may lower the limit by it.
              all: nothing is cut. ?: not known. -: it has none
  checked     the day, the program's version, and how: run (tools/callers measured it), code (its own source or bundle),
              docs, users (what others report)

A program with a + or a ? gets the size of one that is not in the table, and is told that the size can be raised; one with a
number gets that number and is told nothing. How a row is added and checked: docs/adding.md, docs/callers.md.
"""
import fnmatch
import os
import re
import sys

TABLE = """
program           | process                                           | variables                    | over MCP                       | output                   | result                                          | checked
Claude Code       | claude, claude-code, */shell-snapshots/snapshot-* | CLAUDECODE                   | claude-code                    | 30000 bytes              | 50000 chars, 25000 tokens MAX_MCP_OUTPUT_TOKENS | 2026-12-29 2.1.358 run; tokens: docs
Codex             | codex                                             | CODEX_THREAD_ID, CODEX_CI    | codex-mcp-client               | 10000+ bytes             | 11900+ bytes                                    | 2026-12-29 0.180.0 run
Gemini CLI        | gemini, gemini-cli                                | GEMINI_CLI                   | gemini-cli-mcp-client          | 39900 chars, 65400 bytes | 39900 chars, 65400 bytes                        | 2026-12-29 0.74.1 run
Qwen Code         | qwen, qwen-code                                   | QWEN_CODE                    | qwen-cli-mcp-client-*          | 29500 chars              | 28000 chars                                     | 2026-12-29 0.34.0 run
OpenCode          | opencode, opencode-ai                             | OPENCODE, AGENT, AI_AGENT    | opencode                       | 51200 bytes, 1999 lines  | 51200 bytes, 1999 lines                         | 2026-12-29 1.19.6 and 2.7.0 run
Kilo Code         | kilo, kilocode, .kilo                             | KILO, OPENCODE, AGENT        | kilo                           | 51200 bytes, 1999 lines  | 51200 bytes, 1999 lines                         | 2026-12-29 7.11.3 run
Crush             | crush                                             | CRUSH, AGENT, AI_AGENT       | crush                          | 12770+ bytes             | 12800+ bytes, 1999 lines                        | 2026-12-29 1.2.1 run
goose             | goose, goosed                                     | GOOSE_TERMINAL, AGENT        | goose-*                        | 50000 bytes, 2000 lines  | 200000 chars                                    | 2026-12-29 1.64.0 run
Cline (CLI)       | cline, .cline                                     | CLINE_WRAPPER_PATH?          | @cline/core                    | 7900 chars               | 8000 json                                       | 2026-12-29 3.0.77 run
Cline (VS Code)   | code, code-insiders                               | CLINE_ACTIVE                 | Cline                          | 8000 chars, 500 lines    | 8000 json                                       | 2026-12-29 4.1.30 code
Copilot (VS Code) | code, code-insiders                               | COPILOT_AGENT, AI_AGENT      | Visual Studio Code*            | 8070 chars, 1000 lines   | 8192 chars                                      | 2026-12-29 1.151.1 run
Copilot CLI       | copilot, copilot-runtime                          | COPILOT_CLI, AI_AGENT        | copilot-cli, vscode-agent-host | 20400 bytes              | 20480 bytes                                     | 2026-12-29 1.0.129 run
Roo Code          | -                                                 | ROO_ACTIVE                   | Roo Code                       | 10240 bytes              | ?                                               | 2026-12-29 3.54.0 code
Zed               | zed, zed-editor                                   | ZED_TERM                     | Zed                            | 16384 bytes              | ?                                               | 2026-12-29 1.33.0 code
Cursor            | cursor, cursor-agent                              | CURSOR_AGENT                 | cursor*                        | 20000+ chars             | 40000 bytes                                     | 2026-12-29 CLI 2026.12.23 users; result: code
Kiro              | kiro, kiro-cli                                    | KIRO_SESSION_ID              | kiro                           | 30000 chars              | 30000 chars                                     | 2026-12-29 CLI 3.14.0 code
Droid             | droid                                             | DROID_PROTECTED_PID?         | factory-cli                    | 32700 bytes              | 32768 bytes                                     | 2026-12-29 1.42.0 run
Antigravity       | antigravity, agy                                  | ANTIGRAVITY_AGENT            | antigravity-client             | 9790 bytes, 400 lines    | 10240 bytes                                     | 2026-12-29 CLI 1.6.5 run: bytes + lines, 10190; output: 2026-12-31 app 2.43.1 too
Devin             | devin                                             | -                            | windsurf*                      | ?                        | ?                                               | 2026-12-29 CLI 3000.18 docs
Amp               | amp                                               | AMP_CURRENT_THREAD_ID, AGENT | amp-mcp-client                 | ?                        | ?                                               | 2026-12-29 code
Aider             | aider                                             | OR_APP_NAME=Aider?           | -                              | all                      | -                                               | 2026-12-29 0.86.2 run
LM Studio         | -                                                 | -                            | lmstudio-mcp-bridge            | -                        | ?                                               | 2026-12-29 users: 50000 chars
Claude (the chat) | -                                                 | -                            | claude-ai                      | -                        | 150000 chars                                    | 2026-12-29 docs
"""

UNITS = ("chars", "bytes", "lines", "tokens", "json")
# What may stand between the command and the program that runs it: a shell, a program that only starts another, a
# sandbox, a container's first process. Anything else is a program that we do not know, and it reads our output
BETWEEN = set("sh bash dash ash zsh fish ksh mksh tcsh csh nu xonsh busybox cmd pwsh powershell powershell_ise conhost "
              "env timeout gtimeout time nice ionice nohup setsid stdbuf script unbuffer sudo doas uv uvx py pyw "
              "bwrap sandbox-exec firejail opencode-pty tini dumb-init catatonit init docker-init "
              # these take over a process whose parent has ended
              "systemd launchd".split())
ENDED = "(ended)"      # a process that has ended reads nothing: the one above it does
BETWEEN.add(ENDED)
UNREAD = "(not told)"   # a look that failed: a program that we do not know
RUNTIMES = re.compile(r"(node|nodejs|bun|deno|python[\d.]*w?|pypy[\d.]*)$")
OURS = ("readpage.py", "mcp_server.py", "callers.py")
MOST_STEPS = 40


class Row(object):
    """A program of TABLE. `output` and `result` are what it passes on whole, {unit: number}: {} where nothing is cut,
    None where the table has no number or one with a +, for then it is treated as one that is not in the table.
    `marks`: whether a command without the program's own variable was not started for its model."""

    def __init__(self, cells):
        self.name = cells[0]
        self.process, self.variables, self.clients = (_list(c) for c in cells[1:4])
        self.marks = bool(self.variables) and not self.variables[0].endswith("?")
        self.variables = [v.rstrip("?") for v in self.variables]
        self.output, self.result = _limit(cells[4]), _limit(cells[5])
        self.checked = cells[6]


def _list(cell):
    return [x.strip() for x in cell.split(",") if x.strip() not in ("", "-")]


def _limit(cell):
    if cell in ("?", "-", ""):
        return None
    if cell == "all":
        return {}
    out, sure = {}, True
    for part in cell.split(","):
        m = re.match(r"(\d+)(\+?) (%s)(?: (\w+))?$" % "|".join(UNITS), part.strip())
        lowered = os.environ.get(m.group(4) or "", "")
        out[m.group(3)] = min(int(m.group(1)), int(lowered) if re.match(r"[1-9]\d{0,9}$", lowered) else 10 ** 10)
        sure = sure and not m.group(2)
    return out if sure else None


def rows(table=None):
    """The rows of TABLE. A row that was mended by hand and no longer reads is left out, and the read goes on
    (tests/callers.py finds it)."""
    out = []
    for line in (TABLE if table is None else table).strip().split("\n")[1:]:
        try:
            cells = [c.strip() for c in line.split("|")]
            if len(cells) == 7:
                out.append(Row(cells))
        except (AttributeError, ValueError, IndexError):
            pass
    return out


# ---------------------------------------------------------------- the parent processes

def chain():
    """This process and those above it, the nearest first: [(pid, name, the names it may go by)]. The name is the
    program file's, in small letters, without .exe; a program that runs under node or Python goes by its script's and
    its package's too, and a shell by its command line. It ends where the system tells no more: a parent that has ended, a
    container's or a sandbox's edge. It never raises: a look that failed is a program that we do not know."""
    out, seen, pid, born = [], set(), os.getpid(), None
    look = _windows if os.name == "nt" else _macos if sys.platform == "darwin" else _linux
    try:
        while pid and pid not in seen and len(out) < MOST_STEPS:
            seen.add(pid)
            got = look(pid, born)
            if not got:                                        # of ourselves there is always something to tell
                out += [] if out else [(0, UNREAD, [UNREAD])]
                break
            parent, called, argv, born = got
            names, said = [_bare(n) for n in called if n] or [""], argv()
            if names[0] in BETWEEN:
                names = names[:1] + [" ".join(said)[:4000]]
            elif said:
                names += [_bare(said[0])] + (_goes_by(said) if RUNTIMES.match(names[0]) else [])
            out.append((pid, names[0], names))
            pid = parent
    except Exception:                                          # noqa: BLE001 - who called is never worth a read
        out.append((0, UNREAD, [UNREAD]))
    return out


def _bare(path):
    name = re.split(r"[\\/]", path or "")[-1].lower()
    return re.sub(r"\.exe$| helper( \(.*\))?$", "", name)          # macOS: `Code Helper (Plugin)`


def _goes_by(argv):
    """The names of what an interpreter runs, by its command line: the script, with its ending and without, the module
    after -m, and the package the script lies in (node_modules/@scope/NAME, site-packages/NAME)."""
    script, args = "", list(argv[1:])
    while args:
        a = args.pop(0)
        if a == "-m" and args:
            return [args[0].split(".")[0].lower()]
        if a in ("-X", "-W", "-r", "--require", "--import", "--loader") and args:
            args.pop(0)
        elif a in ("-c", "-e", "--eval", "-p"):
            return []
        elif not a.startswith("-"):
            script = a
            break
    parts = [p.lower() for p in re.split(r"[\\/]", script) if p]
    if not parts:
        return []
    out = [parts[-1], re.sub(r"\.(py|[cm]?js|ts)$", "", parts[-1])]
    for home in ("node_modules", "site-packages"):
        if home in parts[:-1]:
            at = len(parts) - 1 - parts[::-1].index(home)
            out += [p for p in parts[at + 1:at + 3] if not p.startswith("@")][:1]
    return out


# Each gives (the parent, the names the system has for the process: its file's first, its arguments, its start), or None

def _linux(pid, born):
    """The file's name alone does not do: Claude Code's own installer names the file by its version, `claude` is a link to
    it. Nor does the system's: it is cut at 15 letters, and node sets its own (`MainThread`)."""
    try:
        with open("/proc/%d/stat" % pid, "rb") as fh:
            stat = fh.read().decode("utf-8", "replace")
    except OSError:
        return None
    comm, rest = stat[stat.index("(") + 1:stat.rindex(")")], stat[stat.rindex(")") + 2:].split()

    def argv():
        try:
            with open("/proc/%d/cmdline" % pid, "rb") as fh:
                return fh.read().decode("utf-8", "replace").rstrip("\0").split("\0")
        except OSError:
            return []
    try:
        named = [os.readlink("/proc/%d/exe" % pid).replace(" (deleted)", ""), comm]
    except OSError:                                            # another user's, or one that hides itself
        named = [argv()[:1] and argv()[0], comm]
    return int(rest[1]), named, argv, None


def _macos(pid, born):
    import ctypes
    libc = ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
    info = ctypes.create_string_buffer(136)                    # struct proc_bsdinfo of <sys/proc_info.h>
    if libc.proc_pidinfo(pid, 3, ctypes.c_uint64(0), info, 136) != 136:
        return None
    parent = int.from_bytes(info.raw[16:20], sys.byteorder)
    path = ctypes.create_string_buffer(4096)
    n = libc.proc_pidpath(pid, path, 4096)
    named = [b.split(b"\0")[0].decode("utf-8", "replace") for b in (
        path.raw[:max(0, n)], info.raw[64:96], info.raw[48:64])]

    def argv():
        mib, size = (ctypes.c_int * 3)(1, 49, pid), ctypes.c_size_t(1 << 20)      # CTL_KERN, KERN_PROCARGS2
        buf = ctypes.create_string_buffer(size.value)
        if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, ctypes.c_size_t(0)):
            return []
        raw = buf.raw[:size.value]
        count, rest = int.from_bytes(raw[:4], sys.byteorder), raw[4:]
        rest = rest[rest.index(b"\0"):].lstrip(b"\0")          # the program's path stands before its arguments
        return [a.decode("utf-8", "replace") for a in rest.split(b"\0")[:count]]
    return parent, named, argv, None


def _windows(pid, born):
    """Asked of each process of the chain itself: a snapshot of every process takes 10 ms, this some microseconds. A
    parent that has ended may have left its number to another program: one that started after its child is no parent."""
    import ctypes
    from ctypes import wintypes
    k32, nt = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
    k32.OpenProcess.restype = wintypes.HANDLE
    k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                               ctypes.POINTER(wintypes.DWORD)]
    k32.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(ctypes.c_uint64)] * 4
    nt.NtQueryInformationProcess.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.ULONG,
                                             ctypes.POINTER(wintypes.ULONG)]
    h = k32.OpenProcess(0x1000, False, pid)                    # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        times = [ctypes.c_uint64() for _ in range(4)]
        k32.GetProcessTimes(h, *[ctypes.byref(t) for t in times])
        if born is not None and times[0].value > born:
            return None
        basic, got = (ctypes.c_size_t * 6)(), wintypes.ULONG()  # PROCESS_BASIC_INFORMATION: the last is the parent
        if nt.NtQueryInformationProcess(h, 0, basic, ctypes.sizeof(basic), ctypes.byref(got)) < 0:
            return None
        path, n = ctypes.create_unicode_buffer(32768), wintypes.DWORD(32768)
        if not k32.QueryFullProcessImageNameW(h, 0, path, ctypes.byref(n)):
            path.value = ENDED                                 # Git Bash leaves such between its shells; it has a parent still
        said = []
        if RUNTIMES.match(_bare(path.value)):                  # while the handle is open
            said = _windows_argv(nt, h)
        return int(basic[5]), [path.value], lambda: said, times[0].value
    finally:
        k32.CloseHandle(h)


def _windows_argv(nt, h):
    import ctypes
    from ctypes import wintypes
    buf, got = ctypes.create_string_buffer(70000), wintypes.ULONG()
    if nt.NtQueryInformationProcess(h, 60, buf, 70000, ctypes.byref(got)) < 0:      # ProcessCommandLineInformation
        return []
    size = int.from_bytes(buf.raw[:2], "little")               # a UNICODE_STRING, its letters after it
    at = 2 * ctypes.sizeof(ctypes.c_void_p)
    line, n = buf.raw[at:at + size].decode("utf-16-le", "replace"), ctypes.c_int()
    shell32, k32 = ctypes.WinDLL("shell32"), ctypes.WinDLL("kernel32")
    shell32.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
    shell32.CommandLineToArgvW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
    k32.LocalFree.argtypes = [ctypes.c_void_p]
    argv = shell32.CommandLineToArgvW(line, ctypes.byref(n))
    try:
        return [argv[i] for i in range(n.value)]
    finally:
        k32.LocalFree(argv)


# ---------------------------------------------------------------- who it is

def _set(sign, env):
    """Whether a variable of the table is set: NAME, or NAME=value with * for any part of it."""
    name, eq, value = sign.partition("=")
    return bool(env.get(name)) and (not eq or fnmatch.fnmatchcase(env[name], value))


def _is(row, names):
    return any(fnmatch.fnmatchcase(n, p) for p in row.process for n in names)


def recognised(parents, env, table=None):
    """(the row of the program that reads a command's output, or None; why, for the debug log).

    The nearest program above us that only starts others (BETWEEN) is passed over; the next one is the reader, for each
    program between it and the model sees our output first. Its own variable has to be set, where it sets one: else it
    is the program's terminal, or a hook, and a person reads - unless the whole environment was emptied (`env -i`), a home
    folder too. Where the chain ends before any program - in a sandbox, in
    Git Bash on Windows, whose processes lose their parents - the variables alone speak. They are inherited, so they name
    a program only when they name one alone. A sign of another program that no parent explains, or a program that we do
    not know: None.

    Left out, for they tell cases that are hardly met (16 programs in 18 ways, 2026-12-29): who holds the other end of our
    output, which common variable was written last, whose folder is in PATH, who of several lives innermost. With them a
    program detached inside another one is told, which is None here. An unknown program that detaches its command inside
    a known one is taken for that one: should it be met, the reader of the output is the sign to add first."""
    table = rows() if table is None else table
    signs = [r for r in table if r.variables and _set(r.variables[0], env)]
    near, above = None, []
    for i, (_pid, name, names) in enumerate(parents):
        if i == 0 and name != UNREAD or any(n in OURS for n in names) or name in BETWEEN and not any(_is(r, names) for r in table):
            continue
        near, above = names, [n for _p, _n, more in parents[i + 1:] for n in more]
        break
    if near is not None:
        ours = [r for r in table if _is(r, near)]
        if not ours:
            return None, "started by %s, which is in no row" % " or ".join(sorted(set(near)))[:200]
        emptied = not env.get("HOME") and not env.get("USERPROFILE")
        ours = [r for r in ours if r in signs or not r.marks or emptied]
        ours = [r for r in ours if r in signs] or ours         # one process of two rows: the one whose variable is set
        if len(ours) != 1:
            return None, "started by %s, without its variable" % near[0]
    else:
        ours = [r for r in signs if not [s for s in signs if s is not r and r.variables[0] in s.variables]]
        if len(ours) != 1:
            return None, "no program above, the variables of %s" % (", ".join(r.name for r in ours) or "none")
    row = ours[0]
    foreign = [r.name for r in signs if r is not row and r.variables[0] not in row.variables
               and not _is(r, above)]
    if foreign:
        return None, "%s, but the variables of %s" % (row.name, ", ".join(foreign))
    return row, "%s, by %s" % (row.name, "its process" if near is not None else "its variables alone")


def _by_test():
    """READ_PAGE_TEST_CALLER, for the suites: `none`, no program known, whoever started them; or a row's name."""
    said = os.environ.get("READ_PAGE_TEST_CALLER", "").strip()
    return (True, named(said)) if said else (False, None)


def shell():
    """(the row of the program that ran this command or None, why)."""
    fixed, row = _by_test()
    if fixed:
        return row, "READ_PAGE_TEST_CALLER"
    try:
        return recognised(chain(), os.environ)
    except Exception as e:                                     # noqa: BLE001 - who called is never worth a read
        return None, "not told: %s" % type(e).__name__


def client(name):
    """The row of an MCP client by the name it gave at `initialize`, or None."""
    fixed, row = _by_test()
    if fixed or not isinstance(name, str):
        return row
    return next((r for r in rows() if any(fnmatch.fnmatchcase(name.lower(), c.lower()) for c in r.clients)), None)


def named(name):
    """The row of a program by its name in the table, or None."""
    return next((r for r in rows() if r.name == name), None)
