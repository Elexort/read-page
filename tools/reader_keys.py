"""The paid readers' key names, from the one place the skill keeps them: READER_KEY_NAMES in scripts/readpage.py. The
tools drop them from the environment of the reads, servers and agents they start, so that a run spends none of the
user's credits; the suite runner asks this script for them.

    python tools/reader_keys.py [READPAGE_PY ...]     the names, one a line

The first of the files given that assigns READER_KEY_NAMES gives the names (an old tree's readpage.py may not), else
this checkout's. The file is read, not imported: an import of readpage.py costs its start.
"""
import ast
import os
import re
import sys

OWN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "readpage.py")
ASSIGN = re.compile(r"(?m)^READER_KEY_NAMES\s*=\s*(\([^)]*\)|\[[^\]]*\])")


def names_in(path):
    """READER_KEY_NAMES as the file assigns it, or None."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            m = ASSIGN.search(fh.read())
        v = ast.literal_eval(m.group(1)) if m else None
    except (OSError, SyntaxError, ValueError):
        return None
    if isinstance(v, (tuple, list)) and v and all(isinstance(x, str) and x for x in v):
        return tuple(v)
    return None


def reader_keys(*paths):
    for p in list(paths) + [OWN]:
        got = names_in(p)
        if got:
            return got
    raise SystemExit("reader_keys: no READER_KEY_NAMES in %s" % ", ".join(list(paths) + [OWN]))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    print("\n".join(reader_keys(*sys.argv[1:])))
