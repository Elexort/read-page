"""What a repository's whole history holds that should not be seen, before it goes public or after a doubt.

    python -X utf8 tools/leak_scan.py [--words-file FILE] [--range A..B] [REPO [WORD ...]]

With --range only what those commits bring is read, in seconds: before a push, origin/dev..HEAD. It then ends with 1
where a WORD was found.

REPO is the repository to scan (default: the checkout this script lies in). Every blob of every ref is read (not
only the files of today), every commit message, every author and committer, and every annotated tag's tagger and
message. It looks for key and token shapes, private keys, credentials in URLs and in assignments, long random
strings, e-mail addresses, home-folder paths with a user name, public IP addresses, document links that carry an id,
and the WORDs: a name, a handle, a host, a machine's folder. The words are given on the command line or in FILE, one
a line (`#` starts a comment); keep such a file out of the repository, for it holds what must not be published. The
values of the variables set in this environment whose names end in API_KEY, TOKEN, SECRET or PASSWORD are searched
for too, and never printed.

A binary blob (a NUL in its first 8 000 bytes) is searched in its bytes: the shapes and the words as Latin-1, the
words and the values also as UTF-16LE, and each member of a ZIP file (DOCX, XLSX, ODT, EPUB...) as text. Streams
compressed inside a PDF or a PNG are not unpacked. The report says how many words were searched, with each one's
hits, and how many environment values were compared: a run with an empty words file says so.

A finding shows the path the blob was first seen at and a masked excerpt; the reader decides. Reads only.
"""
import argparse
import collections
import io
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

SHAPES = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("github token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("openai/anthropic/openrouter key", re.compile(r"\bsk-(?:ant-|or-|proj-)?[A-Za-z0-9_-]{24,}")),
    ("firecrawl key", re.compile(r"\bfc-[0-9a-f]{20,}")),
    ("tavily key", re.compile(r"\btvly-[A-Za-z0-9_-]{16,}")),
    ("jina key", re.compile(r"\bjina_[A-Za-z0-9]{20,}")),
    ("aws key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}")),
    ("slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("nvidia key", re.compile(r"\bnvapi-[A-Za-z0-9_-]{20,}")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{8,}")),
    ("bearer", re.compile(r"(?i)authorization['\"]?\s*[:=]\s*['\"]?bearer\s+[A-Za-z0-9._~+/-]{16,}")),
    ("credential in URL", re.compile(r"[a-z][a-z0-9+.-]*://[^/\s:@'\"]{1,40}:[^/\s:@'\"]{3,}@[A-Za-z0-9.-]+")),
    ("secret assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|passwd|password)\b['\"]?\s*[:=]\s*"
                                     r"['\"][A-Za-z0-9_\-./+]{16,}['\"]")),
    ("home path with a user", re.compile(r"(?i)(?:[a-z]:[\\/]+users[\\/]+|/home/|/Users/)([A-Za-z0-9._-]{2,})")),
    ("e-mail", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    ("ipv4", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("document link with an id", re.compile(r"https?://(?:docs|drive)\.google\.com/[^\s'\")]{20,}|https?://[^\s'\")]*"
                                            r"[?&](?:token|sig|signature|key|access_token|auth)=[^\s'\"&)]{8,}")),
]
RANDOM = re.compile(r"\b[A-Za-z0-9+/_-]{40,}\b")
# the user names a path may carry and say nothing: placeholders, CI's runners
OK_USERS = {"you", "user", "me", "name", "username", "runner", "runneradmin", "example", "alice", "bob", "x", "u",
            "someone"}
OK_MAIL = re.compile(r"(?i)@(example\.(com|org|net)|users\.noreply\.github\.com|anthropic\.com)$|^noreply@|"
                     r"^git@github\.com$")
ZIP_MEMBER_MAX = 64 << 20                  # a member bigger than this, unpacked, is not read


def private_ip(ip):
    try:
        parts = [int(x) for x in ip.split(".")]
    except ValueError:
        return True
    if any(x > 255 for x in parts):
        return True                                   # a version number, not an address
    a, b = parts[:2]
    return (a in (0, 10, 127, 255) or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168) or (a == 169 and b == 254)
            or (a == 198 and b in (18, 19, 51)) or (a == 203 and b == 0) or (a == 192 and b == 0) or a >= 224
            or (a == 100 and 64 <= b <= 127))


def mask(s):
    return s if len(s) <= 12 else s[:6] + "..." + s[-3:] + " (%d chars)" % len(s)


def entropy_like(s):
    return (len(set(s)) >= 18 and re.search(r"[0-9]", s) and re.search(r"[A-Za-z]", s)
            and not re.fullmatch(r"[0-9a-f]+", s) or (re.fullmatch(r"[0-9a-f]{40,}", s) is not None))


def shapes(text, label_of=None):
    """(label, value shown) for each shape the text holds."""
    out = []
    for label, rx in SHAPES:
        for m in rx.finditer(text):
            v = m.group(0)
            if label == "home path with a user" and m.group(1).lower() in OK_USERS:
                continue
            if label == "e-mail" and OK_MAIL.search(v):
                continue
            if label == "ipv4" and (private_ip(v) or re.search(r"(?i)(version|chrome|firefox|safari|edg|v)\W{0,3}$",
                                                               text[max(0, m.start() - 12):m.start()])):
                continue
            out.append((label, v if label in ("e-mail", "ipv4", "home path with a user") else mask(v)))
    return out


class Scan:
    def __init__(self, words, env_secrets):
        self.words, self.env = words, env_secrets
        self.found = collections.defaultdict(list)
        self.word_hits = collections.Counter()
        # a word's bytes as a binary may hold them: UTF-8 (ASCII, Latin-1 for most names) and UTF-16LE
        self.word_bytes = [(w, [re.compile(re.escape(w.encode(enc)), re.I) for enc in ("utf-8", "utf-16-le")])
                           for w in words]

    def text(self, where, text, random=True):
        for name, val in self.env.items():
            if val in text:
                self.found["THE VALUE OF %s" % name].append((where, "present"))
        for w in self.words:
            for m in re.finditer(re.escape(w), text, flags=re.I):
                start = text.rfind("\n", 0, m.start()) + 1
                end = text.find("\n", m.end())
                self.found["word: " + w].append((where, text[start:end if end > 0 else len(text)].strip()[:110]))
                self.word_hits[w] += 1
        for label, v in shapes(text):
            self.found[label].append((where, v))
        if random:
            for m in RANDOM.finditer(text):
                v = m.group(0)
                if entropy_like(v) and not re.search(r"(?i)sha|hash|integrity|digest|[0-9a-f]{64}",
                                                     text[max(0, m.start() - 60):m.start()]):
                    self.found["long random string"].append((where, mask(v)))

    def binary(self, where, data):
        """A binary's bytes: the shapes as Latin-1 (no long random strings: its bytes are full of them), the words and
        the values in UTF-8 and UTF-16LE bytes, and a ZIP file's members as text."""
        for name, val in self.env.items():
            if any(val.encode(enc) in data for enc in ("utf-8", "utf-16-le")):
                self.found["THE VALUE OF %s" % name].append((where, "present (binary)"))
        for w, rxs in self.word_bytes:
            n = sum(len(rx.findall(data)) for rx in rxs)
            if n:
                self.found["word: " + w].append((where, "%d times in its bytes (binary)" % n))
                self.word_hits[w] += n
        for label, v in shapes(data.decode("latin-1")):
            self.found[label].append((where, v + " (binary)"))
        if data[:4] == b"PK\x03\x04":
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    for info in z.infolist():
                        if info.is_dir() or info.file_size > ZIP_MEMBER_MAX:
                            continue
                        member = z.read(info)
                        if b"\0" in member[:8000]:
                            self.binary("%s:%s" % (where, info.filename), member)
                        else:
                            self.text("%s:%s" % (where, info.filename), member.decode("utf-8", "replace"))
            except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, NotImplementedError):
                self.found["a ZIP file that did not open"].append((where, "%d KB" % (len(data) // 1024)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", default=os.path.dirname(HERE), help="the repository (default: this checkout)")
    ap.add_argument("words", nargs="*", help="words to look for: a name, a handle, a host")
    ap.add_argument("--words-file", help="more words, one a line; keep the file out of the repository")
    ap.add_argument("--range", metavar="A..B", help="only what these commits bring, not the whole history")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    words = [w for w in a.words if w]
    if a.words_file:
        with open(a.words_file, encoding="utf-8") as fh:
            words += [ln.strip() for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    repo = a.repo

    def git(*args, binary=False, data=None):
        p = subprocess.run(["git", "-C", repo] + list(args), input=data, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL)
        return p.stdout if binary else p.stdout.decode("utf-8", "replace")

    if not git("rev-parse", "--git-dir").strip():
        sys.exit("leak_scan: %s is not a git repository" % repo)
    span = a.range or "--all"
    if not git("rev-list", "--count", span).strip():
        sys.exit("leak_scan: no such range of commits: %s" % span)

    # every object reachable from any ref (or new in the range), with the first path it was seen at
    objs = {}
    for ln in git("rev-list", span, "--objects").splitlines():
        sha, _, path = ln.partition(" ")
        if path and sha not in objs:
            objs[sha] = path
    sizes, types = {}, {}
    for ln in git("cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                  data="\n".join(objs).encode()).splitlines():
        sha, kind, size = ln.split()[:3]
        types[sha], sizes[sha] = kind, int(size)
    blobs = [s for s in objs if types.get(s) == "blob"]
    print("refs: %s" % ", ".join(git("for-each-ref", "--format=%(refname:short)").split()))
    print("commits: %s; blobs in history: %d; files today (HEAD): %d" % (
        git("rev-list", span, "--count").strip(), len(blobs), len(git("ls-files").splitlines())))
    env_secrets = {k: v for k, v in os.environ.items()
                   if re.search(r"(?i)(API_KEY|TOKEN|SECRET|PASSWORD)$", k) and len(v) >= 12}
    print("words searched: %d; environment values compared: %d (%s)" % (
        len(words), len(env_secrets), ", ".join(sorted(env_secrets)) or "none of the variables is set here"))

    if not a.range:
        # 1. every path that ever existed, by top folder, and the files no branch holds today
        paths = collections.Counter(p.split("/")[0] + ("/" if "/" in p else "")
                                    for p in {p for s, p in objs.items() if types.get(s) in ("blob", "tree")})
        print("\n1. top-level paths ever in history:", dict(paths))
        now = set()
        for ref in git("for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes").split():
            now |= set(git("ls-tree", "-r", "--name-only", ref).splitlines())
        blob_paths = set(objs[s] for s in blobs)
        gone = sorted(p for p in blob_paths if p not in now)
        print("   files that were once committed and are in no branch today (%d): %s" % (len(gone), gone[:60]))

        # 2. the biggest blobs
        print("\n2. biggest blobs:",
              [(objs[s], round(sizes[s] / 1024)) for s in sorted(blobs, key=lambda s: -sizes[s])[:8]], "KB")

    # 3. contents
    scan = Scan(words, env_secrets)
    binary = 0
    # one git process hands every blob over, one at a time (a process a blob took minutes on a few thousand)
    cat = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def blob(sha):
        cat.stdin.write((sha + "\n").encode())
        cat.stdin.flush()
        size = int(cat.stdout.readline().split()[2])
        data = cat.stdout.read(size)
        cat.stdout.read(1)                            # the LF after the content
        return data

    for sha in blobs:
        data = blob(sha)
        if b"\0" in data[:8000]:
            binary += 1
            scan.binary(objs[sha], data)
        else:
            scan.text(objs[sha], data.decode("utf-8", "replace"))
    cat.stdin.close()
    cat.wait()
    print("\n3. contents of %d blobs, %d of them binary (searched in their bytes):" % (len(blobs), binary))
    for label in sorted(scan.found):
        items = scan.found[label]
        uniq = collections.Counter(items)
        print("   %-28s %4d hits, %d distinct" % (label, len(items), len(uniq)))
        for (path, v), n in uniq.most_common(12):
            print("      %-34s %s%s" % (path[:34], v, " x%d" % n if n > 1 else ""))

    # 4. commit and tag metadata
    who = collections.Counter(git("log", span, "--format=%an <%ae> | %cn <%ce>").splitlines())
    print("\n4. authors | committers:", dict(who))
    trailers = collections.Counter(re.findall(r"(?im)^co-authored-by: *(.+)$", git("log", span, "--format=%B")))
    print("   co-authors in messages:", dict(trailers))
    hits = []

    def metadata(where, body):
        for label, v in shapes(body):
            hits.append((where, label, v))
        for w in words:
            n = len(re.findall(re.escape(w), body, flags=re.I))
            if n:
                hits.append((where, "word: " + w, ""))
                scan.word_hits[w] += n

    for chunk in git("log", span, "--format=%H%x00%B%x01").split("\x01"):
        if "\x00" not in chunk:
            continue
        h, body = chunk.strip().split("\x00", 1)
        metadata(h[:8], body)
    print("   in commit messages:", hits[:20] or "nothing")
    # an annotated tag is an object of its own, with a tagger and a message no commit holds
    tags, taggers = 0, collections.Counter()
    for chunk in git("for-each-ref", "refs/tags",
                     "--format=%(refname:short)%00%(objecttype)%00%(taggername) %(taggeremail)%00%(contents)%01"
                     ).split("\x01"):
        if "\x00" not in chunk:
            continue
        name, kind, tagger, body = (chunk.strip().split("\x00") + ["", "", ""])[:4]
        if kind != "tag":
            continue                                  # a lightweight tag names a commit, read above
        tags += 1
        taggers[tagger.strip()] += 1
        metadata("tag " + name, tagger + "\n" + body)
    print("   annotated tags: %d; taggers: %s" % (tags, dict(taggers)))
    print("   in tags:", [x for x in hits if x[0].startswith("tag ")][:20] or "nothing")
    print("\nwords searched: %d (hits: %s)" % (len(words), ", ".join("%s %d" % (w, scan.word_hits[w]) for w in words)
                                                or "no word was given"))
    return 1 if a.range and any(scan.word_hits.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
