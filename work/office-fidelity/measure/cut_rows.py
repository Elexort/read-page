"""Rows of tables that content.md cuts into several lines, and how many of the cuts fall inside a cell, counted on the readers'
own text (core.md). python -X utf8 cut_rows.py O WAY SCRIPTS"""
import collections
import glob
import os
import re
import sys
sys.dont_write_bytecode = True
O, WAY = sys.argv[1:3]
sys.path.insert(0, sys.argv[3])
import answer  # noqa: E402

SEP = re.compile(r"(?<!\\)\|")
tot = {}
for p in sorted(glob.glob("%s/out/%s/*/core.md" % (O, WAY))):
    i = os.path.basename(os.path.dirname(p))
    t = collections.Counter()
    for ln in open(p, encoding="utf8").read().split("\n"):
        if not (ln.lstrip().startswith("|") or " | " in ln):
            continue
        t["rows"] += 1
        if not answer._too_long(ln):
            continue
        t["cut rows"] += 1
        pieces = answer.split_long_lines(ln).split("\n")
        t["cuts"] += len(pieces) - 1
        for a, b in zip(pieces, pieces[1:]):
            t["inside a cell"] += not (a.rstrip().endswith("|") or b.lstrip().startswith("|"))
    if t["rows"]:
        k = tot.setdefault(i.split("-")[0], collections.Counter())
        k.update(t)
        k["files"] += 1
        k["files with cut rows"] += bool(t["cut rows"])
    if t["cut rows"]:
        print("%-42s %s" % (i, dict(t)))
for k, t in tot.items():
    print(k, dict(t))
