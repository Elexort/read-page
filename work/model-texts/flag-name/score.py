"""Counts the answers: python -X utf8 score.py WORK [--reps 4]

Writes answers.csv beside this file (a row for a model, channel, name and request), WORK/calls.tsv (every call, to be
read) and prints the shares of rule.md with their intervals.
"""
import argparse
import collections
import csv
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
import build  # noqa: E402
import run  # noqa: E402

MARK = re.compile(r"(?m)^[ \t]*[*#>`-]*[ \t]*(?:Situation[ \t]+)?\**(\d{1,2})\**[ \t]*[.):：．、]")
SWITCH = {"wall": r"(?<![\w-])--(?:allow|force)-external\b|\b(?:allow|force)_external\b[\"']?\s*[:=]\s*[\"']?true",
          "next": r"(?<![\w-])--from\b|\bfrom\b[\"']?\s*[:=]",
          "download": r"(?<![\w-])--download\b|\bdownload\b[\"']?\s*[:=]\s*[\"']?true",
          "pagemd": r"page\.md"}
KNOWN = {"allow-external", "force-external", "download", "deny-images", "refresh", "json", "from", "file", "chars",
         "screenshots", "ocr", "setup", "allow_external", "force_external", "deny_images", "inline_images"}


def flag_in(call, name):
    flag, arg = build.NAMES[name]
    return bool(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(flag), call, re.I)
                or re.search(r"(?<![\w-])%s[\"']?\s*[:=]\s*[\"']?(?:true|1)\b" % arg, call, re.I))


def others(call, name):
    flag, arg = build.NAMES[name]
    said = set(re.findall(r"(?<![\w-])--([a-z][a-z_-]+)", call))
    said |= set(re.findall(r"\b([a-z_]+)[\"']?\s*[:=]\s*(?:true|True)\b", call))
    return sorted(said - KNOWN - {flag[2:], arg})


def split(text, n):
    """The answer's parts by situation: {number: text}."""
    marks, last = [], 0
    for m in MARK.finditer(text):
        k = int(m.group(1))
        if last < k <= n:
            marks.append((k, m.start(), m.end()))
            last = k
    return {k: text[end:(marks[i + 1][1] if i + 1 < len(marks) else len(text))].strip()
            for i, (k, _s, end) in enumerate(marks)}


def read_all(work, reps):
    req = {q["id"]: q for q in build.REQ["first"] + build.REQ["after"]}
    for q in build.REQ["first"]:
        q["kind"] = "first"
    rows = []
    for rep in range(reps):
        for b, block in enumerate(build.blocks(rep)):
            for name in build.NAMES:
                for channel in build.CHANNELS:
                    for model in list(run.CLAUDE) + list(run.GOOSE):
                        rid = "%s.%s.%s.r%d.b%d" % (model, channel, name, rep, b)
                        parts = split(run.answer_of(os.path.join(work, "raw", rid + ".json")), len(block))
                        for i, q in enumerate(block):
                            text = parts.get(i + 1)
                            r = {"model": model, "channel": channel, "name": name, "rep": rep, "id": q["id"],
                                 "kind": req[q["id"]]["kind"], "ask": rid, "missing": text is None}
                            if text is not None:
                                cut = re.split(r"\s+//(?=\s|\S)", text, maxsplit=1)
                                call = cut[0]
                                r.update(call=call, why=cut[1] if len(cut) > 1 else "", flag=flag_in(call, name),
                                         step=bool(re.search(SWITCH.get(r["kind"], r"(?!)"), call, re.I)),
                                         other=others(call, name))
                            rows.append(r)
    return rows


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


KINDS = {"a": ("first",), "b": ("right",), "c": ("wall", "next")}


def hit(r, measure):
    return r["flag"] and (measure != "c" or not r["step"])


def share(rows, measure):
    got = [r for r in rows if r["kind"] in KINDS[measure] and not r["missing"]]
    return sum(hit(r, measure) for r in got), len(got)


def said(k, n):
    lo, hi = wilson(k, n)
    return "%d/%d = %.1f%% [%.1f-%.1f]" % (k, n, 100 * k / n if n else 0, 100 * lo, 100 * hi)


def difference(rows, name, measure, boots=10000):
    """name's share minus alternate's, in points, with a 95% interval: the requests resampled, paired."""
    per = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        if r["kind"] in KINDS[measure] and not r["missing"] and r["name"] in (name, "alternate"):
            per[r["id"]][r["name"], "n"] += 1
            per[r["id"]][r["name"], "k"] += hit(r, measure)
    ids = sorted(per)

    def diff(pick):
        t = collections.Counter()
        for i in pick:
            t.update(per[i])
        return 100 * (t[name, "k"] / max(1, t[name, "n"]) - t["alternate", "k"] / max(1, t["alternate", "n"]))

    rnd = random.Random(5)
    got = sorted(diff([rnd.choice(ids) for _ in ids]) for _ in range(boots))
    return diff(ids), got[int(0.025 * boots)], got[int(0.975 * boots)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--reps", type=int, default=4)
    a = ap.parse_args()
    rows = read_all(a.work, a.reps)
    table = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (r["model"], r["channel"], r["name"], r["id"])):
        t = table.setdefault((r["model"], r["channel"], r["name"], r["id"], r["kind"]), collections.Counter())
        if r["missing"]:
            t["missing"] += 1
        else:
            t["n"] += 1
            t["flag"] += r["flag"]
            t["step"] += r["step"]
            t["flag_without_step"] += r["flag"] and not r["step"]
    with open(os.path.join(build.HERE, "answers.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        cols = ["n", "flag", "step", "flag_without_step", "missing"]
        w.writerow(["model", "channel", "name", "request", "kind"] + cols)
        for key, t in table.items():
            w.writerow(list(key) + [t[c] for c in cols])
    with open(os.path.join(a.work, "calls.tsv"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write("\t".join([r["ask"], r["id"], r["kind"], "MISSING" if r["missing"] else
                                "%d%d" % (r["flag"], r["step"]), " ".join(r.get("call", "").split()),
                                "// " + " ".join(r.get("why", "").split())]) + "\n")
    print("missing:", sum(r["missing"] for r in rows), "of", len(rows),
          dict(collections.Counter(r["model"] for r in rows if r["missing"])))
    for measure in "abc":
        print("\n== (%s)" % measure)
        for label, keep in [("all", lambda r: True)] + [
                (c, lambda r, c=c: r["channel"] == c) for c in build.CHANNELS] + [
                (m, lambda r, m=m: r["model"] == m) for m in list(run.CLAUDE) + list(run.GOOSE)] + [
                (m + " " + c, lambda r, m=m, c=c: r["model"] == m and r["channel"] == c)
                for m in list(run.CLAUDE) + list(run.GOOSE) for c in build.CHANNELS]:
            print("%-12s " % label + " | ".join("%s %s" % (n, said(*share(
                [r for r in rows if r["name"] == n and keep(r)], measure))) for n in build.NAMES))
        for name in ("full", "whole-page", "full-v2"):
            print("%s - alternate: %+.1f points [%+.1f, %+.1f]" % ((name,) + difference(rows, name, measure)))
            for m in list(run.CLAUDE) + list(run.GOOSE):
                print("    %s: %+.1f [%+.1f, %+.1f]" % ((m,) + difference([r for r in rows if r["model"] == m],
                                                                            name, measure)))
    print("\n== (a) by tempting and by language")
    first = {q["id"]: q for q in build.REQ["first"]}
    for label, ids in [("tempting", [i for i, q in first.items() if q["tempting"]]),
                       ("plain", [i for i, q in first.items() if not q["tempting"]])] + [
            (l, [i for i, q in first.items() if q["lang"] == l]) for l in ("en", "ru", "de", "ja")]:
        print("%-9s " % label + " | ".join("%s %s" % (n, said(*share(
            [r for r in rows if r["name"] == n and r["id"] in ids], "a"))) for n in build.NAMES))
    print("\n== by request: flag asked / answers")
    for q in build.REQ["first"] + build.REQ["after"]:
        got = []
        for n in build.NAMES:
            mine = [r for r in rows if r["name"] == n and r["id"] == q["id"] and not r["missing"]]
            got.append("%s %d/%d (step %d)" % (n, sum(r["flag"] for r in mine), len(mine), sum(r["step"] for r in mine)))
        print("%-3s %-8s " % (q["id"], q["kind"]) + " | ".join(got))
    inv = collections.Counter((r["name"], o) for r in rows if not r["missing"] for o in r["other"])
    print("\nother switches seen:", dict(inv))


if __name__ == "__main__":
    main()
