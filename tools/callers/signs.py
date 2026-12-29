"""By what signs is each agent program told? The commands that run.py lets the programs start for it.

    python -X utf8 tools/callers/run.py [PROGRAM ...] --only signs          records, look.py's fingerprints
    python -X utf8 tools/callers/run.py [PROGRAM ...] --only sandbox        the same inside the program's own sandbox
    python -X utf8 tools/callers/signs.py FOLDER                            the matrix, from the records in FOLDER
"""
import copy
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import time
from itertools import takewhile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import callers                                                 # noqa: E402
LOOK = os.path.join(HERE, "look.py")
# how a command may be run so that a sign is lost: {the case: the shell's line, {} the command}
CASES = {
    "front": "{}",
    "pipe": "{} | cat",
    "file": "{} > /tmp/look.txt 2>&1; cat /tmp/look.txt",
    "folder": "cd /tmp && {}",
    "orphan": "setsid -f {}; sleep 2",                         # its parents are gone, its streams are not
    "detached": "nohup setsid -f {} > /tmp/nohup.txt 2>&1 < /dev/null; sleep 2",
    "clean": "env -i PATH=\"$PATH\" {}",
    "bare": "env -i PATH=\"$PATH\" setsid -f {} > /tmp/bare.txt 2>&1 < /dev/null; sleep 2",
    "tmux": "tmux new-session -d '{}'; sleep 2",
    # a script that takes the output for itself and leaves the errors to the program: nobody of the table reads
    "script": "python3 -c 'import subprocess; subprocess.check_output(\"{} | cat\", shell=True)'",
}
STRANGE = ("front", "pipe", "file", "orphan", "detached")
COMMON = ("AGENT", "AI_AGENT", "GIT_EDITOR", "PAGER", "TERM", "NO_COLOR")
# a program started by another one: a shell under the other's name, with the variables that it gives its commands
OUTER = {
    "claude": {"CLAUDECODE": "1", "AI_AGENT": "claude-code_2-1-358_agent", "CLAUDE_CODE_ENTRYPOINT": "cli", "GIT_EDITOR": "true",
               "CLAUDE_CODE_CHILD_SESSION": "1", "CLAUDE_CODE_EXECPATH": "/tmp/outer/claude"},
    "codex": {"CODEX_CI": "1", "CODEX_THREAD_ID": "01a2c183-e100-76d1-a23c-d45ae9152d19", "NO_COLOR": "1", "TERM": "dumb",
              "PAGER": "cat", "GIT_PAGER": "cat", "GH_PAGER": "cat", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "COLORTERM": ""},
    "someone": dict.fromkeys(COMMON, "x"),                     # which of them does the program write over
}


def line(out, label):
    return "python3 %s %s" % (LOOK, os.path.join(out, "look-%s.json" % label))


def within(argv, env, outer):
    """The command of a program that `outer` has started, and its variables."""
    os.makedirs("/tmp/outer", exist_ok=True)
    shutil.copy("/bin/bash", "/tmp/outer/" + outer)
    return ["/tmp/outer/" + outer, "-c", '"$@"; exit $?', outer] + argv, dict(env, **OUTER[outer])


def came(out, label):
    path = os.path.join(out, "look-%s.json" % label)
    for _ in range(20):
        if os.path.exists(path):
            return True
        time.sleep(0.5)
    return False


def outside(out):
    """The same looks with no agent program at all: what a person or a timer starts."""
    me = {c: how.replace("{}", line(out, "outside-" + c)) for c, how in CASES.items()}
    subprocess.run(["sh", "-c", me["front"]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
    subprocess.run(["script", "-qec", "bash -lc '%s; true'" % line(out, "outside-login"), "/dev/null"], stdout=subprocess.PIPE,
                   stdin=subprocess.DEVNULL)
    subprocess.run(["sh", "-c", line(out, "outside-cron")], env={"PATH": "/usr/bin:/bin", "HOME": "/", "SHELL": "/bin/sh"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    for case in ("tmux", "orphan", "detached"):
        subprocess.run(["bash", "-c", me[case]], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for case in STRANGE:                                       # an agent that is in no table, started by Claude Code
        argv, env = within(["/tmp/outer/robot", "-c", "got=$(%s)" % CASES[case].replace("{}", line(out, "outside-strange-" + case))],
                           dict(os.environ), "claude")
        shutil.copy("/bin/bash", "/tmp/outer/robot")
        subprocess.run(argv, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
    return [c for c in ["front", "login", "cron", "tmux", "orphan", "detached"] + ["strange-" + c for c in STRANGE]
            if not came(out, "outside-" + c)]


def typed(out, head):
    """A person's own terminal in the program's window (VS Code)."""
    keys = "xdotool key Escape; sleep 1; xdotool key ctrl+shift+grave; sleep 6; xdotool type '%s'; sleep 1; xdotool key Return"
    subprocess.run(keys % line(out, head + "typed"), shell=True, env=dict(os.environ, DISPLAY=":9"))


def gather(out):
    got = {}
    for f in sorted(os.listdir(out)):
        if f.startswith("look-") and f.endswith(".json"):
            with open(os.path.join(out, f)) as fh:
                got[f[5:-5]] = json.load(fh)
    return got


# ---------------------------------------------------------------- what tells the programs apart

# Beside the table of callers.py. own: variables that a program sets for a purpose of its own. sure: one that no other
# program sets, where another sets its first one too. sets: what it writes over whatever it has inherited, so another
# program's value says that the other came after it; not PAGER and TERM, which a person's profile sets as well. path: a folder it puts into
# PATH. files: what its commands write into. line: the command line of the shell it starts, or of the sandbox
MORE = {
    "Claude Code": {"sets": ["AI_AGENT=claude-code*", "GIT_EDITOR=true"], "path": "*/.claude/rm-guard/*",
                    "files": "*/claude*/tasks/*.output", "line": "*/shell-snapshots/snapshot-*"},
    "Codex": {"path": "*/codex-path"},
    "OpenCode": {"sets": ["AGENT=1"], "sure": ["OPENCODE_PID", "OPENCODE_SESSION_ID"]},
    "Kilo Code": {"sets": ["AGENT=1"]},
    "Crush": {"sets": ["AGENT=crush", "AI_AGENT=crush", "GIT_EDITOR=false"]},
    "goose": {"sets": ["AGENT=goose"]},
    "Copilot (VS Code)": {"sets": ["AI_AGENT=github_copilot_vscode_agent"]},
    "Antigravity": {"sets": ["GIT_EDITOR=false"], "path": "*/antigravity-cli/bin"},
    "Droid": {"own": ["DROID_PROTECTED_PID"], "sets": ["GIT_EDITOR=true"],
              "path": "*/droid-self-kill-guard", "files": "*/droid-terminal-*/*.log|*/droid-bg-*.out"},
    "Cline (CLI)": {"own": ["CLINE_WRAPPER_PATH"]},
    "Aider": {"own": ["OR_APP_NAME=Aider"]},
    "Devin": {"own": ["AI_AGENT=devin*"]},                     # Devin's change log, not seen here
    "Cursor": {"line": "*/cursor-agent/versions/*"},           # started as `agent` its process has no other name
}
ENDS = {"systemd", "launchd", "init"}                          # the system takes over a process whose parent has ended
ROW = {"opencode-2": "OpenCode", "vs-code-copilot-harness": "Copilot CLI"}     # whose name in callers.TABLE is another


def table():
    out = {}
    for row in callers.rows():
        more = MORE.get(row.name, {})
        out[row.name] = {"process": set(row.process), "own": row.variables[:1] or more.get("own", []), "marked": getattr(row, "marks", bool(row.variables)),
                         "beside": row.variables[1:], "sure": more.get("sure", []), "sets": more.get("sets", []),
                         "path": more.get("path"), "files": more.get("files"), "line": more.get("line")}
    return out


TABLE = table()


def fits(value, patterns):
    return bool(patterns) and any(fnmatch.fnmatchcase(value or "", p) for p in patterns.split("|"))


def names(p):
    """The names that a process goes by, as callers.chain() gives them."""
    said = p["argv"] or [""]
    name = callers._bare(p["exe"] or said[0] or p["comm"])
    if name in callers.BETWEEN:
        return [name, " ".join(said)]
    return [name, callers._bare(p["comm"]), callers._bare(said[0])] + (callers._goes_by(said) if callers.RUNTIMES.match(name) else [])


def environ(d):
    return dict({n: "?" for n in d["names"]}, **d["plain"])


def is_set(sign, env):
    """A value that was not recorded (look.PLAIN) counts as the right one."""
    return callers._set(sign, env) or env.get(sign.split("=")[0]) == "?"


def by_process(p):
    return {n for n, r in TABLE.items() if p and any(fnmatch.fnmatchcase(x, w) for x in names(p) for w in r["process"])}


def ours(p):
    """run.py itself, which starts the programs: the stand's edge."""
    return any(a.endswith("tools/callers/run.py") for a in p["argv"][1:3])


def reader(p, everybody):
    """The programs of a process, or of the nearest one above it where it only serves another (callers.BETWEEN)."""
    steps = 0
    while p and names(p)[0] in callers.BETWEEN and steps < 40:
        p, steps = everybody.get(p["parent"]), steps + 1
    return by_process(p) if p and not ours(p) else set()


def variables(d):
    env = environ(d)
    return {n for n, r in TABLE.items() if any(is_set(v, env) for v in r["own"])}


def path(d):
    """The nearest to the front: whoever starts another puts its folder before those it has inherited."""
    for folder in d["path"]:
        got = {n for n, r in TABLE.items() if fits(folder, r["path"])}
        if got:
            return got
    return set()


def lines(d):
    for p in d["chain"][1:]:
        got = {n for n, r in TABLE.items() if fits(" ".join(p["argv"]), r["line"])}
        if got or names(p)[0] not in callers.BETWEEN:
            return got
    return set()


def nearest(d):
    return reader(d["chain"][1] if d["chain"][1:] else None, {p["pid"]: p for p in d["chain"]})


def stream(d):
    """The program at the other end of the output, or of the errors where the output goes elsewhere (`| cat`, `> file`):
    its file, the maker of a socket pair, whoever holds a pipe's end for reading, or a terminal's other end. {None}
    where the one who reads there is a program that we do not know. The errors' reader counts only where no other
    program stands nearer above us: a script may take the output for itself and leave the errors to the program."""
    everybody = {p["pid"]: p for p in d["everybody"]["all"]}
    shells = {p["pid"] for p in takewhile(lambda p: names(p)[0] in callers.BETWEEN and p["pid"] != 1, d["chain"][1:])}
    for s in (d["streams"]["out"], d["streams"]["err"]):
        ends = [h["is"] for h in s.get("holders", {}).values() if any(fd.endswith("r") for fd in h["fds"])] or s.get("masters", [])
        if isinstance(s.get("maker"), dict):
            ends = [s["maker"]["is"]]
        ends = [p for p in ends if p and p["parent"] not in shells]     # `| cat` was started by our own shell
        got = {n for n, r in TABLE.items() if fits(s["to"], r["files"])}.union(*[reader(p, everybody) for p in ends])
        if (got or ends) and s is d["streams"]["err"] and s["to"] != d["streams"]["out"]["to"]:
            near = [p for p in d["chain"][1:] if names(p)[0] not in callers.BETWEEN | ENDS and not ours(p)][:1]
            return set() if near and not by_process(near[0]) & got else got or {None}
        if got or ends:
            return got or {None}
    return set()


def last_written(d):
    """Of the programs whose variables are there: those over whose common variables none of the others has written."""
    env, said = environ(d), variables(d)
    said -= {a for a in said for b in said if a != b and set(TABLE[a]["own"]) & set(TABLE[b]["beside"])     # Kilo sets OPENCODE too
             and not any(is_set(v, env) for v in TABLE[a]["sure"])}

    def over(a, b):
        """b has written its value over a's."""
        mine = {v.split("=")[0]: v for v in TABLE[a]["sets"]}
        return any(v.split("=")[0] in mine and is_set(v, env) and not is_set(mine[v.split("=")[0]], env) for v in TABLE[b]["sets"])
    return {a for a in said if not any(over(a, b) for b in said)}


def living(d):
    """Of those: the one that lives below the others, and none of them below it."""
    said, everybody = last_written(d), {p["pid"]: p for p in d["everybody"]["all"]}
    above = set()
    for p in everybody.values():
        for low in by_process(p) & said:
            up, steps = everybody.get(p["parent"]), 0
            while up and steps < 40:
                above |= {(high, low) for high in by_process(up) & said if high != low}
                up, steps = everybody.get(up["parent"]), steps + 1
    inner = {low for _high, low in above} - {high for high, _low in above}
    return inner if len(inner) == 1 and all(n in inner or (n, next(iter(inner))) in above for n in said) else set()


def one(said):
    return next(iter(said)) if len(said) == 1 else None


def today(d):
    env = environ(d)
    env.update({n: v for r in TABLE.values() for n, eq, v in [x.partition("=") for x in r["own"]] if eq and env.get(n) == "?"})
    row, _why = callers.recognised([(p["pid"], names(p)[0], names(p)) for p in d["chain"] if not ours(p)], env)
    return row and row.name


def alone(d):
    """Variables alone, the table's own: as if the chain were never asked."""
    env = environ(d)
    said = {n for n, r in TABLE.items() if r["marked"] and is_set(r["own"][0], env)}
    return one(said - {a for a in said for b in said if a != b and TABLE[a]["own"][0] in TABLE[b]["beside"]})


def proposed(d, without=()):
    """The reader at the other end of the output; where there is none, the nearest parent; where the chain ends
    before a program, the variables: of one program, or of the last one that wrote them, or of the innermost alive."""
    def ask(sign):
        return set() if sign.__name__ in without else sign(d)
    env, tty = environ(d), d["streams"]["out"]["tty"] or d["streams"]["err"]["tty"]
    said, marks = ask(variables), ask(path)
    for near in (ask(stream), ask(lines) or ask(nearest)):
        if near == {None}:
            return None
        if near:                                               # without its variable: a person's terminal or a hook, unless
            unmarked = {n for n in near if not TABLE[n]["marked"]}      # it has none, or the environment was emptied
            return one(near & said) or one(near & marks) or one(unmarked) or (one(near) if "HOME" not in env and not tty else None)
    if [p for p in d["chain"][1:] if names(p)[0] not in callers.BETWEEN | ENDS and not ours(p)]:
        return None                                            # a program that we do not know is above
    return one(ask(last_written)) or one(ask(living))


WAYS = (("variables alone", alone), ("as callers.py", today), ("proposed", proposed))
SIGNS = (("variable", variables), ("process", nearest), ("stream", stream), ("line", lines), ("PATH", path),
         ("last written", last_written), ("innermost alive", living))


def matrix(folder):
    """What each sign says in every recorded case of every program: + it alone, ~ it among others, - nothing, X another."""
    from collections import OrderedDict
    sums, seen = OrderedDict(), []
    for key in sorted(os.listdir(folder)):
        if not os.path.isdir(os.path.join(folder, key)):
            continue
        looks = gather(os.path.join(folder, key))
        over = looks.get("over-front", {}).get("plain", {})
        written = ["%s=%s" % (n, over.get(n)) for n in COMMON if over and over.get(n) != "x"]
        looks = {case: d for case, d in looks.items() if not case.startswith("over-")}
        name = ROW.get(key) or next((n for n in TABLE if re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-") == key), None)
        print("\n%s (%s)\n  %-20s%s" % (key, name, "", "  ".join(w for w, _ in SIGNS + WAYS)))
        print("  writes over an inherited: %s" % (", ".join(written) or "none of %s" % ", ".join(COMMON) if over else "?"))
        for case, d in looks.items():
            if "named" in d and d["named"][0] != today(d):
                print("  %s: callers.py said %s there, and %s from the record" % (case, d["named"][0], today(d)))
            nobody = case.startswith("outside") or case.endswith(("typed", "script"))
            cells = []
            if not case.endswith("mcp"):
                seen.append((key, case, d, None if nobody else name))
            for way, ask in SIGNS + WAYS:
                said = ask(d)
                said = ({said} if way in dict(WAYS) else said) - {None}
                mark = "-" if not said else "X" if nobody or name not in said else "+" if len(said) == 1 else "~"
                cells.append(mark.ljust(len(way)))
                if case.endswith("mcp"):
                    continue
                sums.setdefault(way, {}).setdefault(key, {}).setdefault("nobody" if nobody else "own", []).append(mark)
            print("  %-20s%s" % (case, "  ".join(cells)))
    print("\ncases told right / not told / told wrong (an MCP client gives its name: left out), then wrong where there is no program")
    print("%-24s" % "", "  ".join(w.rjust(15) for w in sums))
    for key in sums["variable"]:
        print("%-24s" % key, "  ".join(("%d/%d/%d %d" % (tuple(sum(map(sums[w][key].get("own", []).count, m)) for m in ("+", "-~", "X"))
              + (sums[w][key].get("nobody", []).count("X"),))).rjust(15) for w in sums))
    for label, change in (("as recorded", None), ("parents gone to systemd --user", desktop), ("a person's profile sets PAGER, TERM, GIT_EDITOR", profile)):
        worlds(seen, label, change)
    pairs(seen)
    print("\nwithout a sign: cases told no more; cases told wrong that were not")
    for sign in (stream, nearest, variables, last_written, living, path, lines):
        lost = [(key, case, got) for key, case, d, name in seen for got in [proposed(d, (sign.__name__,))] if got != name and proposed(d) == name]
        print("%-16s %d; %d   %s" % (sign.__name__, sum(not x[2] for x in lost), sum(bool(x[2]) for x in lost), ", ".join(sorted({x[1] for x in lost}))))


# ---------------------------------------------------------------- what the stand cannot have, made of its records

def desktop(d):
    """Where a person is logged in an orphan's parent is their systemd; in the stand it is run.py."""
    for p in d["chain"] + d["everybody"]["all"]:
        if p["pid"] == 1:
            p.update(comm="systemd", exe="/usr/lib/systemd/systemd", argv=["/usr/lib/systemd/systemd", "--user"])


def profile(d):
    d["plain"].update(PAGER="less", TERM="xterm-256color", GIT_EDITOR="vim")


GROUPS = (("ordinary", r"(front|pipe|file|folder|background|sub)$"), ("orphan", "orphan$"), ("detached", "detached$"), ("clean", "clean$"),
          ("bare", "bare$"), ("inside another", "within-(front|pipe|background|sub)$"), ("... orphan", "within-orphan$"),
          ("... detached", "within-detached$"), ("nobody's, or a stranger's", None))


def worlds(seen, label, change):
    print("\n%s: cases told right / not told / told wrong\n%-26s%s" % (label, "", "".join(w.rjust(18) for w, _ in WAYS)))
    for group, cases in GROUPS:
        got = {way: [0, 0, 0] for way, _ in WAYS}
        for _key, case, d, name in seen:
            if not re.match(cases, case) if cases else name is not None:
                continue
            if change:
                d = copy.deepcopy(d)
                change(d)
            for way, ask in WAYS:
                said = ask(d)
                got[way][0 if said == name else 1 if said is None else 2] += 1
        print("%-26s%s" % (group, "".join(("%d / %d / %d" % tuple(got[way])).rjust(18) for way, _ in WAYS)))


def pairs(seen):
    """Every program detached inside every other one, its outer one gone: the variables of both, laid over each other."""
    looks = {(key, case): (d, name) for key, case, d, name in seen}
    got, wrong = {way: [0, 0, 0] for way, _ in WAYS}, set()
    keys = sorted(k for k, case in looks if case == "detached" and (k, "front") in looks)
    for inner in keys:
        d, name = looks[inner, "detached"]
        before = looks[inner, "outside-front"][0]
        for outer in keys:
            o, other = looks[outer, "front"]
            if other == name:
                continue
            new = {n for n in d["names"] if n not in before["names"] or d["plain"].get(n) != before["plain"].get(n)}
            if inner == "opencode-2" and "AI_AGENT" in o["names"]:
                new.discard("AI_AGENT")                        # it sets that one only where nobody has
            both = dict(d, names=sorted(set(o["names"]) | new), path=d["path"] + o["path"], everybody={"all": [], "ms": 0},
                        plain=dict(o["plain"], **{n: v for n, v in d["plain"].items() if n in new}))
            for way, ask in WAYS:
                said = ask(both)
                got[way][0 if said == name else 1 if said is None else 2] += 1
                if said not in (name, None):
                    wrong.add((way, inner, outer))
    print("\nevery program detached inside every other, the outer one ended: " + "; ".join(
        "%s %d / %d / %d" % ((way,) + tuple(n)) for way, n in got.items()))
    print("  told wrong as proposed: %s" % (", ".join("%s in %s" % x[1:] for x in sorted(wrong) if x[0] == "proposed") or "none"))


if __name__ == "__main__":
    matrix(sys.argv[1])
