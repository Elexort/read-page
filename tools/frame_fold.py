"""Write scripts/framefold.txt: the fold answer.frame_shadow reads a text through (KNOWN-ISSUES 362, 397) - every code
point that folds, as the Python that runs this has Unicode.

    python tools/frame_fold.py            write scripts/framefold.txt
    python tools/frame_fold.py --check    say whether the file is what this Python makes of answer.py's rules

Run it on the newest Python at hand after changing the rules (answer._frame_fold, answer._fold_rule, the confusables of
answer._LOOKALIKES), or when a newer Python carries a newer Unicode, and commit the file with the change: the rules
read categories, case and NFKD from unicodedata, and made at a code point's first use the fold was each Python's own -
on 3.8 to 3.12 the marks, format characters and modifier letters of Unicode 14 to 15.1 stayed in a fake frame line, the
command under it too (the round-2 review of 0.5.2, I1). Shipped, it is the same on every Python. The file holds the
code points that fold, about 14 000, and the ranges its Unicode leaves unassigned: on a Python whose Unicode is newer,
answer.py folds those that Python knows by the rules, once.

The file is plain text, a word and its value a line: `unicode`, `python` (the one that made it), `rules` (the first 16
hex digits of the rules' SHA-256: tests/contract.py says when the rules changed and the file did not), `gaps` (the
unassigned ranges); then one line a fold - what the code points become, its code points in hex joined by `+` (`-` for
nothing), and the code points in hex, `a-b` a range; and last `count`, the number of code points that fold, which
answer.read_frame_fold checks: a file cut short, or one that lost a line, is no fold (it loaded with no error: the
round-3 review of 0.5.2, D3).
"""
import hashlib
import inspect
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True               # no __pycache__ beside the skill's scripts: it is listed to agents
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import answer  # noqa: E402

OUT = os.path.join(ROOT, "scripts", "framefold.txt")


def rules_digest():
    """The rules the fold is made by, as answer.py has them: a change to any of them wants the file made again."""
    src = "\n".join((inspect.getsource(answer._frame_fold), inspect.getsource(answer._fold_rule),
                     answer._LOOKALIKES, answer._KEPT_CONTROLS))
    return hashlib.sha256(src.encode("utf-8")).hexdigest()[:16]


def _ranges(cps):
    """`61 63-66 2010`: sorted code points in hex, a run of them as a range."""
    out, cps, i = [], sorted(cps), 0
    while i < len(cps):
        j = i
        while j + 1 < len(cps) and cps[j + 1] == cps[j] + 1:
            j += 1
        out.append("%x" % cps[i] if i == j else "%x-%x" % (cps[i], cps[j]))
        i = j + 1
    return " ".join(out)


def make():
    """(the file's text as this Python makes it, the number of code points that fold)."""
    fold = answer.build_frame_fold()
    by_value = {}
    for cp, v in fold.items():
        by_value.setdefault(v or "", []).append(cp)
    gaps = [cp for cp in range(0x110000) if unicodedata.category(chr(cp)) == "Cn"]
    lines = ["# answer.frame_shadow's fold (KNOWN-ISSUES 362, 397), made by tools/frame_fold.py: change the rules in "
             "answer.py and run it, not this file",
             "unicode %s" % unicodedata.unidata_version,
             "python %s" % sys.version.split()[0],
             "rules %s" % rules_digest(),
             "gaps %s" % _ranges(gaps)]
    for value, cps in sorted(by_value.items(), key=lambda kv: min(kv[1])):
        lines.append("%s %s" % ("+".join("%x" % ord(c) for c in value) if value else "-", _ranges(cps)))
    lines.append("count %d" % len(fold))
    return "\n".join(lines) + "\n", len(fold)


def main(argv):
    text, n = make()
    if "--check" in argv:
        try:
            with open(OUT, encoding="ascii") as fh:
                have = fh.read()
        except (OSError, ValueError) as e:
            print("cannot read %s: %s" % (OUT, e))
            return 1

        def fold_of(t):                                  # the python line names the build, not the fold
            return [x for x in t.split("\n") if not x.startswith("python ")]

        same = fold_of(have) == fold_of(text)
        print("%s %s what Python %s (Unicode %s) makes" % (OUT, "is" if same else "is NOT", sys.version.split()[0],
                                                           unicodedata.unidata_version))
        return 0 if same else 1
    with open(OUT, "w", encoding="ascii", newline="\n") as fh:
        fh.write(text)
    print("wrote %s: %d code points that fold, Unicode %s (Python %s), %d bytes" % (
        OUT, n, unicodedata.unidata_version, sys.version.split()[0], len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
