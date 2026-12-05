"""A pin's version strings: the step of docs/release.md that writes them.

    python -X utf8 tools/pin.py VERSION [--date YYYY-MM-DD] [--dry]

Moves every version string CLAUDE.md (Workflow) names from the version readpage.VERSION holds to VERSION: SKILL.md's
`version:` and its `updated:` date, readpage.VERSION, mcp_server.SERVER_VERSION and README's `· vX.Y.Z ·`. In
CHANGELOG.md the lines under "## Unreleased" become the version's own, under "## VERSION - DATE", and a new, empty
"## Unreleased" stands above them. Each string must be found exactly once, and CHANGELOG's Unreleased section must
hold a line, or nothing is written. The date is today's unless --date says otherwise. --dry prints what would change.
Run it in the checkout at the candidate; then read `git diff`, write CHANGELOG's lines for a user, and commit the pin
alone.
"""
import argparse
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as fh:
        return fh.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version", help="the new version, X.Y.Z")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--dry", action="store_true", help="print what would change, write nothing")
    a = ap.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", a.version):
        sys.exit("pin: a version is X.Y.Z, not %r" % a.version)
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
            raise ValueError
        datetime.date.fromisoformat(a.date)
    except ValueError:
        sys.exit("pin: a date is a day YYYY-MM-DD, not %r" % a.date)
    m = re.search(r'(?m)^VERSION = "([^"]+)"$', read("scripts/readpage.py"))
    if not m:
        sys.exit("pin: no VERSION in scripts/readpage.py")
    old, new, day = m.group(1), a.version, a.date
    if old == new:
        sys.exit("pin: the version is %s already" % old)
    edits = [  # (file, pattern, replacement): each pattern must match once
        ("SKILL.md", r'(?m)^  version: "%s"$' % re.escape(old), '  version: "%s"' % new),
        ("SKILL.md", r'(?m)^  updated: "\d{4}-\d{2}-\d{2}"$', '  updated: "%s"' % day),
        ("scripts/readpage.py", r'(?m)^VERSION = "%s"$' % re.escape(old), 'VERSION = "%s"' % new),
        ("scripts/mcp_server.py", r'(?m)^SERVER_VERSION = "%s"$' % re.escape(old), 'SERVER_VERSION = "%s"' % new),
        ("README.md", r" · v%s · " % re.escape(old), " · v%s · " % new),
    ]
    texts, problems = {}, []
    for rel, pattern, repl in edits:
        t = texts.get(rel) or read(rel)
        found = len(re.findall(pattern, t))
        if found != 1:
            problems.append("%s: %r found %d times" % (rel, pattern, found))
            continue
        texts[rel] = re.sub(pattern, lambda _m, r=repl: r, t)
        print("%s: %s" % (rel, repl.strip()))
    log = read("CHANGELOG.md")
    head = re.search(r"(?m)^## Unreleased\r?\n", log)
    after = re.search(r"(?m)^## ", log[head.end():]) if head else None
    section = log[head.end():head.end() + after.start()] if head and after else log[head.end():] if head else ""
    if not head:
        problems.append("CHANGELOG.md: no \"## Unreleased\" heading")
    elif not section.strip():
        problems.append("CHANGELOG.md: the Unreleased section is empty: what does %s bring a user?" % new)
    else:
        texts["CHANGELOG.md"] = (log[:head.end()] + "\n## %s - %s\n" % (new, day) + log[head.end():])
        print("CHANGELOG.md: ## %s - %s, over %d lines of Unreleased" % (new, day, len(section.strip().split("\n"))))
    if problems:
        sys.exit("pin: nothing written:\n  " + "\n  ".join(problems))
    if a.dry:
        print("(dry: nothing written)")
        return
    for rel, t in texts.items():
        with open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="") as fh:
            fh.write(t)
    print("%s -> %s written in %d files; read git diff before the commit" % (old, new, len(texts)))


if __name__ == "__main__":
    main()
