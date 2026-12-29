"""The stand that measures the calling programs (tools/callers): its reckoning, on made-up programs. No network.

    python -X utf8 tests/callers_stand.py

Its search for the largest answer that comes whole, the unit and the lines it makes of the numbers, and its comparison
with the table of scripts/callers.py: a wrong one here would pass a wrong limit into the table. The programs
themselves run in containers and not here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools", "callers"))

import answer                                      # noqa: E402
import run                                         # noqa: E402
from harness import Checks                         # noqa: E402
from model import Answer                           # noqa: E402

check = Checks()
run.time.sleep = lambda seconds: None
run.over_mcp = lambda p, args: args                # the arguments themselves, in place of a call


class Program(object):
    shell, other, find = "shell", None, None


def series(program, kind="ascii"):
    """What series() finds in a program that passes on `program(text, number of the call)`."""
    out, got, calls = {}, None, 0
    asked = run.series(Program, "mcp", kind, out)
    try:
        while True:
            args = asked.send(got)
            calls += 1
            n = args.get("probe", 0)
            text = answer.probe_units(args["probe_units"]) if "probe_units" in args else \
                run.short_lines(n - run.LINES_AT) if n > run.LINES_AT else answer.probe(n)
            got = Answer(program(text, calls))
    except StopIteration:
        return out


def cut(size, words="\n\n[truncated, saved to /tmp/a.txt]"):
    return lambda text, _n: text if len(text) <= size else text[:size] + words


# the search
check("a cut at 8 000 is found to the character", series(cut(8000)).get("whole") == 8000, series(cut(8000)))
got = series(lambda t, n: cut(8000)(t.rstrip("\n"), n))
check("... and where the last newline is dropped first", got.get("whole") in (8000, 8001) and got.get("way") == "stripped", got)
got = series(lambda text, _n: text if len(text) <= 8000 else text[-5000:])
check("... and where only the tail is left, with no word of it", got.get("whole") == 8000, got)
got = series(lambda text, n: "The server is busy" if 5 < n < 8 else cut(8000)(text, n))
check("an answer that is neither whole nor cut is asked for again", got.get("whole") == 8000 and not got.get("error"), got)
got = series(lambda text, n: "The server is busy" if n > 5 else cut(8000)(text, n))
check("... and is no limit when it goes on so", "whole" not in got and "neither whole nor cut" in got.get("error", ""), got)
got = series(lambda text, _n: text)
check("a program that cuts nothing: uncut", got.get("uncut") is True and got.get("whole") == run.CAP["text"], got)
got = series(lambda t, n: t if t.count("\n") <= 1999 else t[:9000] + "\ntruncated", "lines")
check("a limit of lines", got.get("whole") in (1998, 1999), got)


# what it makes of the numbers
def results(**runs):
    return {"runs": [dict(dict(series=name.replace("_", "-"), model="m", window=0), **r) for name, r in runs.items()]}


def limit(via="mcp", **runs):
    return run.limit_of(results(**runs), via)


def units_whole(size, unit):
    """How many characters of the probe of four alphabets are `size` in a unit."""
    return max(n for n in range(size // 3, size + 1) if run.counts(answer.probe_units(n))[unit] <= size)


got = limit(mcp_ascii={"whole": 9000}, mcp_units={"whole": units_whole(9000, "bytes")})
check("the unit: bytes", got["unit"] == "bytes" and got["whole"] == 9000, got)
got = limit(mcp_ascii={"whole": 9000}, mcp_units={"whole": units_whole(9000, "utf16")})
check("the unit: characters", got["unit"] == "chars", got)
got = limit(mcp_ascii={"whole": 9000}, mcp_units={"whole": units_whole(run.counts(answer.probe(9000))["json"], "json")})
check("the unit: a line's end counted as two cannot be told from characters, and is called so", got["unit"] == "chars", got)
wide = {"whole": units_whole(9000, "cells")}
check("the unit: a terminal's cells", limit(mcp_ascii={"whole": 9000}, mcp_units=wide)["unit"] == "cells")
got = limit(mcp_ascii={"whole": 9000})
check("a unit that was not measured is not guessed", got["unit"] == "?", got)
check("nothing measured: no limit", limit() == {} and limit(mcp_ascii={"error": "x", "whole": 5}) == {})
two = {"runs": [dict(series="mcp-ascii", model=m, window=0, whole=n) for m, n in (("small", 9000), ("large", 20000))]}
got = run.limit_of(two, "mcp")
check("two models with two limits: the least, and that it varies", got["whole"] == 9000 and len(got["varies"] or {}) == 2, got)

# the comparison with the table
HEAD = "program | process | variables | over MCP | output | result | checked"


def disagree(output, result="?", via="shell", **runs):
    table = "%s\nMade up | made-up | - | - | %s | %s | -" % (HEAD, output, result)
    limits = {"shell": {}, "mcp": {}}
    limits[via] = run.limit_of(results(**runs), via)
    return run.disagree(run.callers.rows(table)[0], results(**runs), limits, table)


ascii_, bytes_ = {"whole": 9000}, {"whole": units_whole(9000, "bytes")}
check("the table's own number: agreed", disagree("9000 bytes", shell_ascii=ascii_, shell_units=bytes_) == [])
check("a table 2 % too low: agreed", disagree("8820 bytes", shell_ascii=ascii_, shell_units=bytes_) == [])
check("a table 10 % too low: told", len(disagree("8100 bytes", shell_ascii=ascii_, shell_units=bytes_)) == 1)
check("a table one byte too high: told", len(disagree("9001 bytes", shell_ascii=ascii_, shell_units=bytes_)) == 1)
check("another unit: told", len(disagree("9000 chars", shell_ascii=ascii_, shell_units=bytes_)) == 1)
check("a ? in the table where there is a number: told", len(disagree("?", shell_ascii=ascii_)) == 1)
check("all in the table where a cut was found: told", len(disagree("all", shell_ascii=ascii_)) == 1)
check("all in the table and nothing cut: agreed", disagree("all", shell_ascii={"whole": 400000, "uncut": True}) == [])
check("a number in the table and nothing cut: told", len(disagree("9000 bytes", shell_ascii={"whole": 400000, "uncut": True})) == 1)
lines = {"whole": 1200, "counts": {"chars": 6000}}
check("a limit of lines that the table has not: told", len(disagree("9000 bytes", shell_ascii=ascii_, shell_lines=lines)) == 1)
check("... that it has: agreed", disagree("9000 bytes, 1190 lines", shell_ascii=ascii_, shell_lines=lines) == [])
check("... that has too many: told", len(disagree("9000 bytes, 1201 lines", shell_ascii=ascii_, shell_lines=lines)) == 1)
check("... that has 10 % too few: told", len(disagree("9000 bytes, 1080 lines", shell_ascii=ascii_, shell_lines=lines)) == 1)
check("... and a size too low by its lines: told", len(disagree("8000 bytes, 1190 lines", shell_ascii=ascii_, shell_lines=lines)) == 1)
got = disagree("8600 bytes, 400 lines", shell_ascii=ascii_, shell_lines={"whole": 1400, "counts": {"chars": 9000}})
check("bytes and lines that a program counts together: agreed", got == [], got)
got = disagree("?", "9110 json", "mcp", mcp_ascii=ascii_, mcp_units={"whole": units_whole(9000, "utf16")})
check("the json unit: the size of the text as JSON is compared", got == [], got)
got = disagree("?", "9900 json", "mcp", mcp_ascii=ascii_, mcp_units={"whole": units_whole(9000, "utf16")})
check("... and one too high is told", len(got) == 1, got)


def by_model(output, *sizes):
    """Two models or more, each with its own limit, against a table."""
    table = "%s\nMade up | made-up | - | - | %s | ? | -" % (HEAD, output)
    res = {"runs": [dict(series="shell-ascii", model=str(i), window=0, whole=n) for i, n in enumerate(sizes)]}
    return run.disagree(run.callers.rows(table)[0], res, {"shell": run.limit_of(res, "shell"), "mcp": {}}, table)


check("a limit that varies by model and has no + in the table: told", len(by_model("9000 bytes", 9000, 20000)) == 1)
check("... that has it: agreed", by_model("9000+ bytes", 9000, 20000) == [], by_model("9000+ bytes", 9000, 20000))
check("a + where every model has the same: told", len(by_model("9000+ bytes", 9000, 9000)) == 1)

# our own answers, read in a program
own = run.own


def reading(passes, *answers):
    """own.judge of one page of 20 000 characters: each answer a dict over a good one's."""
    good = {"lang": "en", "size": 20000, "named": "Made up", "way": "kept", "next": None, "has": [],
            "counts": {"chars": 7000, "bytes": 7100, "lines": 20, "json": 7200}, "left": None}
    return own.judge([dict(good, k=k, **a) for k, a in enumerate(answers)], passes, "Made up", [("en", 20000)])


sized = {"next": "readpage.py x --from 9 --chars 7900", "has": list(range(9))}
over_mcp = {"next": 'read(dir="x", file="content.md", from=9, chars=7900)', "has": list(range(9))}
every = list(range(len(own.paragraphs("en", 20000))))
plain_, last, all_ = {"next": "readpage.py x --from 9", "has": every[:9]}, {"has": every[9:]}, {"has": every}
pages, most, bad = reading({"bytes": 30000}, plain_, dict(last, counts={"chars": 12900, "bytes": 13000}))
check("own answers: two whole ones, the page counted, the largest kept", not bad and pages == {("en", 20000): (2, False)}
      and most["bytes"] == 13000 and most["chars"] == 12900, (pages, most, bad))
got = reading({"bytes": 30000}, dict(plain_, counts={"chars": 9000, "bytes": 9000}), last)
check("... the largest is not the last", got[1]["bytes"] == 9000, got)
check("... whole in one", reading({"bytes": 30000}, all_)[0] == {("en", 20000): (1, True)})
check("... an answer that was cut: told", len(reading({"bytes": 30000}, dict(all_, way=None, left={"head": 5}))[2]) == 1)
check("... a size named to a known program: told", len(reading({"bytes": 30000}, sized, last)[2]) == 1)
check("... over MCP too, and to one that passes all", len(reading({}, over_mcp, last)[2]) == 1 and reading({}, plain_, last)[2] == [])
check("... none named to one that is not known: told", len(reading(None, plain_, last)[2]) == 1)
check("... named to it: agreed", reading(None, sized, last)[2] == [], reading(None, sized, last)[2])
check("... more than 7 900 characters to it: told", len(reading(None, dict(all_, counts={"chars": 7901}))[2]) == 1
      and reading(None, dict(all_, counts={"chars": 7900}))[2] == [])
check("... another program named: told", len(reading({"bytes": 30000}, dict(all_, named=None))[2]) == 1)
check("... a page whose end did not come: told", len(reading({"bytes": 30000}, plain_)[2]) == 1)
check("... a gap between two answers: told", len(reading({"bytes": 30000}, plain_, {"has": every[10:]})[2]) == 1)
check("... a page that was never asked for: told", len(reading({})[2]) == 1)
got = own.judge([{"lang": "en", "size": 5000, "k": 0}], {}, "Made up", [("en", 5000)])[2]
check("... an answer that never came: told, and its page", len(got) == 2, got)
first, second = {"lang": "en", "size": 5000}, {"lang": "en", "size": 5000}
halves = ["\n\n".join(own.paragraphs("en", 5000)[:3]), "\n\n".join(own.paragraphs("en", 5000)[3:])]
for a, half in ((first, halves[0]), (second, halves[1])):
    run.came_back(a, [half], "\n".join(halves))
check("two answers in one text: each has its own paragraphs alone", first["has"] == [0, 1, 2] and second["has"][0] == 3
      and first["way"] == second["way"] == "kept", (first["has"], second["has"]))
got = own.sizes(["a\"\u0436\U0001f600\n"])
check("an answer's sizes: UTF-16 units, bytes, lines, the result as JSON", got == {
    "chars": 6, "bytes": 9, "lines": 1, "json": len('{"content":[{"type":"text","text":""}],"isError":false}') + 8}, got)
said = ["text\n── next: line 9 of 20 ──\nread(dir=\"/tmp/a b\", file=\"content.md\", from=9, chars=7900)"]
check("the call under next: is read", own.arguments(own.following(said)) == {
    "dir": "/tmp/a b", "file": "content.md", "from": 9, "chars": 7900}, own.following(said))
check("the pages are as long as they say", all(abs(len("\n\n".join(own.paragraphs(*x))) - x[1]) < 20 and all(
    len(t) < 601 for t in own.paragraphs(*x)) for x in own.PAGES))

# what is missing is said
program = next(p for p in run.PROGRAMS if p.shell and not p.sub)
check("a program that did not start: unmeasured", run.unmeasured(program, {"runs": [], "error": "no result"}) != [])
check("a series with no number: unmeasured", any("shell-ascii" in x for x in run.unmeasured(
    program, results(shell_ascii={"error": "the program ended"}))))
sys.exit(check.done())
