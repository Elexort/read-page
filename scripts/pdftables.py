"""A PDF's tables by pymupdf4llm's layout model, in a process of its own: the read's deadline holds.

The model's call cannot be interrupted, and one page of 20 010 vector paths (a scatter plot drawn
point by point, as plotting tools export one) held it 20-27 s - the read past its 55 s and past
the MCP server's kill at 58 s. Here the model runs in the read's child: the read sends it pages one
by one, takes each page's answer as it comes, and kills a child still at work when the time for
tables is up. The child costs 0.15-0.22 s a read on a 20-core Windows machine (a process and PyMuPDF's import) beside the
model's own load of 0.7-0.8 s, which a read paid before too (2026-11-20). It ends with the read:
a thread watches the read's process, so one killed from outside does not leave it at its page
(18-24 s more, 2026-11-21).

The model gives a table's box and its grid of cells; the page gives the words. The model's own
cell text - a character goes to a cell when more than half of its box is inside - cut a word at a
grid line ("1 Intr | oduction"), scattered a header's letters over two rows ("Cbid CN dl") and
dropped the points and commas that straddled a line ("5121" for "5.1.2.1", "$32200" for
"$32,200"). So each cell gets the page's whole words (PyMuPDF's words) of the text blocks the
table stands for: a block is the table's when half its words' centres are inside the box, and a
caption's lines (Table 3: ...) never are - they stay text where they stood; each word goes to
the cell that holds its centre or else the nearest. A line of prose or a note that the grid's
column lines cut at a mere space, where a cell holds two lines or more, stays text too, before
or after the table (a form's instructions, a table's footnotes). Cells that one header spans are
joined by the gap between their words alone; rows and columns of the page that the grid holds as
one are split again (split_rows, split_cols). A table the model gives no box, and two that
it takes for one, are told by their captions (captioned). A table stands in place of its blocks only when its
cells hold exactly their words: that check guards against a word lost or put in twice, not
against a word in the wrong cell. On 29 PDFs (398 pages, 9 papers with known cells): no word lost
or added (187 and 277 before), 142 caption lines of 142 (137), the papers' rows whole on a line
89 % (78 %) and as table rows 74 % (70 %), with no time limit.

    python -E -B -X utf8 pdftables.py --parent PID [--threads N]     requests on stdin, answers on stdout

A read runs several of these at once, a page each from one queue (readpage.pdf_tables);
--threads is each one's share of the CPUs for onnxruntime. A page's answer has "mem", what the process takes
(own_memory: its peak working set and private commit on Windows, its peak resident size elsewhere), from
which the read counts how many more fit; one that ran out of memory says "nomem" and ends, and its page goes
back to the queue.

A request: {"path": PDF, "pages": [i, ...]} for those pages' tables (pages from 0), with
"markdown": true for pymupdf4llm's Markdown of the pages instead (--alternate). The answers, a
JSON object a line: {"ready": seconds} once pymupdf4llm is loaded, or {"fatal": why} and the end
(pymupdf4llm 1.28 does not import without onnxruntime); then one a page - {"page": i, "text": ...,
"n": tables, "s": seconds} ("text" is null when no table was put in) or {"page": i, "error": why}.
Pages of a Markdown request are answered together, when its one call ends. Every answer, and a
{"tick": 1} every TICK seconds from the start, says the process's pace: "busy", its seconds since
it started less those it waited for a request, and "work", its CPU seconds, at most one for each
of those seconds however many threads ran - the read gives the model as much more time as it
waits for the CPU. An answer has "lp" too where the OS says it (Windows): the logical CPUs its
working thread ran on since the last answer (after its imports, around each page, after each onnxruntime run), from
which the read tells that Windows keeps it on a hybrid CPU's slower cores. EOF on stdin, or the end
of the process PID, ends the process. -E keeps a caller's PYTHONPATH out (a folder of another
Python's PyMuPDF cost every PDF its tables); READ_PAGE_TEST_MODEL_PATH, read here only, is the
test suites' way in.
"""
import bisect
import json
import os
import re
import sys
import threading
import time
import unicodedata
from collections import defaultdict

import docreaders

# a table's caption: Table 3, Tab. 2, Таблица 1 - and 表 3, 表3, 表３, 表一 (Chinese and Japanese), 표 2 (Korean),
# but not 表3所示 in a sentence that starts a line
CAPTION = re.compile(r"(?mi)^\s*(?:(?:table|tab\.|таблица|табл\.)\s*[\dIVXLC]+\b"
                     r"|[表표]\s*[\d一二三四五六七八九十]+(?:[-.．][\d]+)*(?!\w))")
SENTENCE = re.compile(r"(?:[-.\u2013]\w{1,3})?\s+[a-z\u0430-\u044f\u0451]")      # what follows the number where a sentence begins so: Table 8 shows
CONTENTS = re.compile(r"(?:\. ?){4}\d*$|^\d+$")      # how a line of a list of tables ends: dots, a page's number
CAPTION_GAP = 40       # pt: the widest gap between a caption and its table, and between two lines of a table
RULINGS_MOST = 400     # more pieces of line than this on one height, or more rulings on a page, are a drawing's
PLAIN_WORD = re.compile(r"[^\W\d_]+\W*$")
PROSE_WIDE = 0.6       # of a table's width: lines this wide, one under the other with no gap of a column in them, are prose
SPAN_GAP = 0.35        # of a word's height: two cells of a row whose words stand this close are one
BOX_CUTS = True        # a table whose box runs through a word of the page is left as text
CUT_LINES = True       # a line the column lines cut at a mere space, in a cell of two lines, is text
SPLIT_ROWS = True      # two rows of the page in one row of the grid are two rows (split_rows)
# A cell need not have a line beside every line of the anchor - each of its lines stands beside one
# (IRENA's "Djibouti Egypt": Djibouti's figures in the last columns alone); a cell of words must hold two of its
# lines, the sign that the row is two rows of names (a mean over its deviation beside one name is not). The two rules
# on the 111 tables, no time limit (2026-11-30): none worse; GPT-3's Table H.1 three pairs of rows and the WHO
# sitrep's "Indonesia Sri Lanka" come apart (the papers' rows with each cell its own 224 -> 230), nothing else moved
SPLIT_ROWS_ALIGNED = True
# ... and the first row too, where the anchor's lines are numbers alone (IRENA's years glued to World's totals)
SPLIT_FIRST_ROW = True
# ... neither rule takes an anchor whose later lines are all in parentheses - a value over its share ("1 234" over
# "(12%)"), a year over its note's number ("2019" over "(1)"), a coefficient over its standard error: one row of the
# page whose name or header wraps beside it
ASIDE = re.compile(r"^\(.*\)$")
SPLIT_COLS = True      # columns of the page in one column of the grid are columns (split_cols)
COL_EDGE = 1.0         # pt: the words of one column of the page share an edge (left, right or middle) this close
NUMBER = re.compile(r"^[-+−–±$€£(]?\d[\d.,]*%?\)?[*†‡§]*$")
TICK = 0.5             # seconds between the words of the process's pace while nothing else is said
# onnxruntime's intra-op threads for one model process at most: the fewest within about 2 % of the best on GPT-3's 33
# table pages in one process - 20 logical CPUs (8 P-cores with HT, 4 E-cores): 8 threads 8.07 s, 6 8.32 (+3 %), 10
# 8.10, 20 8.21 s for 25 % more CPU than 8; 4 P-cores with HT: 8 threads 8.74 s, 4 9.02 (+3 %); 4 E-cores: 4 and 8
# alike (2026-11-27). A page's work is two thirds one thread of Python, so threads buy little.
THREADS_CAP = 8


_QUOTA = {}                    # a cgroup's CPU quota, by the root it was read under: (when, CPUs or None)
_SEEN = []                     # the logical CPUs the working thread was on since the last answer (seen)
SEEN_MOST = 24
_GRIDS = []                    # the layout model's part for grids, once looked up (model_grid)


def seen():
    """Where the calling thread - the process's working one - runs now (hostmem.where), kept for the next answer: on a
    hybrid CPU Windows keeps a read that is not in the foreground on the E-cores (EcoQoS), which no affinity shows, and
    the read plans its processes for the cores they get (readpage.tables_kept)."""
    try:
        import hostmem
        lp = hostmem.where()
    except Exception:                                           # noqa: BLE001 - not said: the read plans as it did
        return
    if lp is not None:
        _SEEN.append(lp)
        del _SEEN[:-SEEN_MOST]                                  # (the last ones: where it runs now)


def cpus():
    """The CPUs this process may use: its affinity (Linux: a container's cpuset, taskset; Windows: its
    mask, which a job's affinity sets - `os.process_cpu_count()` ignores it there, 20 under a mask of
    4, 2026-11-21), else the machine's count - within a Linux cgroup's CPU quota, rounded up, which
    the affinity does not show (hostmem.cgroup_cpus: a container given two CPUs of 32 counted 32)."""
    n = _affinity_cpus()
    try:
        import hostmem
        root = hostmem.cgroup_root()
        if root:
            when, q = _QUOTA.get(root, (0.0, None))
            if time.time() - when > 30:                           # (read again after 30 s: an MCP server lasts)
                q = hostmem.cgroup_cpus(root)
                _QUOTA[root] = (time.time(), q)
            if q:
                n = min(n, q)
    except Exception:                                           # noqa: BLE001 - no quota said: the affinity
        pass
    return max(1, n)


def _affinity_cpus():
    try:
        return len(os.sched_getaffinity(0)) or 1
    except (AttributeError, OSError):
        pass
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32")
            k32.GetCurrentProcess.restype = wintypes.HANDLE
            k32.GetProcessAffinityMask.argtypes = (wintypes.HANDLE, ctypes.POINTER(ctypes.c_size_t),
                                                   ctypes.POINTER(ctypes.c_size_t))
            mine, system = ctypes.c_size_t(), ctypes.c_size_t()
            if k32.GetProcessAffinityMask(k32.GetCurrentProcess(), ctypes.byref(mine), ctypes.byref(system)):
                n = bin(mine.value).count("1")
                if n:
                    return n
        except Exception:                                       # noqa: BLE001
            pass
    count = getattr(os, "process_cpu_count", None)               # Python 3.13
    try:
        return (count() if count else 0) or os.cpu_count() or 1
    except Exception:                                           # noqa: BLE001
        return os.cpu_count() or 1


def threads_for(threads=0):
    """The intra-op threads a model process runs: the read's share of the CPUs (`threads`), else the
    CPUs this process may use (--alternate's lone process), THREADS_CAP at most."""
    return max(1, min(THREADS_CAP, threads or cpus()))


def calm_onnx(threads=0):
    """onnxruntime as a small model needs it on a machine that does other things: the read's share of
    the CPUs (`threads`), else the CPUs, THREADS_CAP at most (threads_for), none spinning while it
    waits. As the library sets its sessions up (a thread a core, each
    spinning) a page of the layout model took 0.23 s and 2.4 s of CPU on 20 cores, but 4.5 s on
    four slow cores and 1.8 s (at most 2.5) on two; so set: 0.23, 0.51 and 0.32 s, a third of a
    CPU second (2026-11-19). The threads come from cpus(), or `threads` - the read's share of the
    CPUs for each of its model processes. pymupdf.layout makes its sessions when
    it is imported, so this comes before that import. A class, not a function: the library names
    the type in its annotations. Returns why it could not ("" when it did)."""
    try:
        import onnxruntime as ort
    except Exception as e:                                     # noqa: BLE001
        return "onnxruntime: %s" % str(e)[:120]
    real = ort.InferenceSession
    if getattr(real, "_read_page_calm", False):
        return ""

    class Calm(real):
        _read_page_calm = True

        def __init__(self, path, sess_options=None, **kw):
            # The library sets its sessions up with the CPU arena off, and it stays off: on, the model was 9 % faster
            # and took twice the memory.
            so = sess_options or ort.SessionOptions()
            try:
                so.intra_op_num_threads = threads_for(threads)
                so.inter_op_num_threads = 1
                so.add_session_config_entry("session.intra_op.allow_spinning", "0")
            except Exception:                                  # noqa: BLE001
                pass
            real.__init__(self, path, sess_options=so, **kw)

        def run(self, *args, **kw):
            try:
                return real.run(self, *args, **kw)
            finally:
                seen()                                         # (three runs a page: where the page's work went)
    ort.InferenceSession = Calm
    return ""


def own_memory():
    """What this process takes, in bytes: {"ram": its peak working set, "commit": its private commit} on Windows
    (GetProcessMemoryInfo); on Linux its peak resident size and its private writable mappings, VmData and VmStk - what
    the kernel charges against its commit limit, touched or not, its threads' stacks among them: a process that said
    401 MB took 1 238 of VmData with one set of engines, 554 against 490 with the lock's; on macOS,
    which has no commit limit, its peak resident size for both. {} when the OS will not say."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                    (n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                   "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                   "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage",
                                                   "PrivateUsage")]
            k32 = ctypes.WinDLL("kernel32")
            k32.GetCurrentProcess.restype = wintypes.HANDLE
            psapi = ctypes.WinDLL("psapi")
            psapi.GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD)
            pmc = PMC()
            pmc.cb = ctypes.sizeof(pmc)
            if psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
                return {"ram": int(pmc.PeakWorkingSetSize), "commit": int(max(pmc.PrivateUsage, pmc.PeakPagefileUsage))}
            return {}
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak = peak if sys.platform == "darwin" else peak * 1024            # bytes on macOS, KB on Linux
        commit = peak
        if sys.platform.startswith("linux"):
            try:
                with open("/proc/self/status", encoding="ascii", errors="replace") as fh:
                    got = [int(v.split()[0]) * 1024 for k, _s, v in (ln.partition(":") for ln in fh)
                           if k in ("VmData", "VmStk") and v.split() and v.split()[0].isdigit()]
                if got:
                    commit = sum(got)
            except OSError:
                pass
        return {"ram": int(peak), "commit": int(commit)}
    except Exception:                                          # noqa: BLE001
        return {}


def gfm_table(rows):
    """Rows of cells as a Markdown table, "" when there is no table in them."""
    rows = [[re.sub(r"\s+", " ", str(cell or "")).strip().replace("|", "\\|") for cell in row] for row in rows or []]
    rows = [r for r in rows if any(r)]
    width = max([len(r) for r in rows] or [0])
    if len(rows) < 2 or width < 2:
        return ""
    rows = [r + [""] * (width - len(r)) for r in rows]
    return "\n".join(["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * width]
                     + ["| " + " | ".join(r) + " |" for r in rows[1:]])


def wordbag(s):
    # NFKC: a ligature written out (Efficient) is the same word as the page's (Efﬁcient)
    bag = {}
    for w in re.findall(r"\w+", unicodedata.normalize("NFKC", s or "").lower()):
        bag[w] = bag.get(w, 0) + 1
    return bag


RAISED_SIZE = 0.9      # of the line's largest letters: what MuPDF calls raised and is no smaller is a formula's own line


def raised_spans(ln):
    """Which spans of a line are raised, by MuPDF's flag. It sets it on lines that run from left to right alone: on one that
    runs exactly up, down or right to left (a chart set on its side) its measure is taken here, a tenth of the letter's size
    off the line's first letter. Not at any other slant: a scan's text layer has letters of all sizes there."""
    spans, (x, y) = ln["spans"], ln.get("dir") or (1, 0)
    if ln.get("wmode") or x > 0.5 or min(abs(x), abs(y)) > 1e-6:
        return [bool(s["flags"] & 1) for s in spans]
    x, y, (x0, y0) = round(x), round(y), spans[0]["origin"] if spans else (0, 0)
    return [(s["origin"][0] - x0) * y - (s["origin"][1] - y0) * x > 0.1 * s["size"] for s in spans]


def raised_lines(blocks):
    """The lines of a page (the blocks of PyMuPDF's "dict"), each as PyMuPDF has it and as docreaders.raised() has it, by
    the look of its letters: [((block, line), the one, the other)]."""
    out = []
    for b in blocks:
        for n, ln in enumerate(b.get("lines") or []):
            spans, high = ln["spans"], raised_spans(ln)
            flat = line = "".join(s["text"] for s in spans)
            if any(high):
                size = max([s["size"] for s, up in zip(spans, high) if not up and s["text"].strip()] or [0])
                line = docreaders.raised_figures("".join(
                    docreaders.up(s["text"]) if up and s["size"] < RAISED_SIZE * size else s["text"] for s, up in zip(spans, high)))
            out.append(((b.get("number"), n), flat, line))
    return out


def write_raised(text, lines):
    """A text of the page with its lines written as raised_lines() has them. Each line is looked for where the one before it
    ends, for a figure alone ("6", "106") stands in many; `slack`: how far that may be out, for a line that PyMuPDF writes
    otherwise in the text (a combining sign, an empty line)."""
    if all(flat == line for _key, flat, line in lines):
        return text
    out, at, slack = [], 0, 4
    for _key, flat, line in lines:
        k = text.find(flat, at, at + slack + len(flat)) if flat else -1
        if k < 0:
            slack += len(flat) + 4
            continue
        out += [text[at:k], line]
        at, slack = k + len(flat), 4
    return "".join(out) + text[at:]


def page_text(page):
    """The page's text as PyMuPDF gives it, a raised figure told from the number it stands at (10^6)."""
    import pymupdf
    tp = page.get_textpage(flags=pymupdf.TEXTFLAGS_TEXT)
    text = page.get_text("text", textpage=tp)
    try:
        return write_raised(text, raised_lines(page.get_text("dict", textpage=tp).get("blocks") or []))
    except (KeyError, TypeError, ValueError):     # (a PyMuPDF whose lines are made otherwise)
        return text


def said(w):
    """A word of the page as it is written out: with its raised figure marked, where it has one (page_tables())."""
    return w[8] if len(w) > 8 else w[4]


def vertical(w, dirs=None):
    """A word set on its side (a rotated column header): its line runs more up than across (the
    line's direction from PyMuPDF). Without it, three letters or more in a box taller than wide -
    which also took 821 short words of horizontal lines for rotated ones ("the", "6.8", "28,")."""
    d = dirs.get((w[5], w[6])) if dirs and len(w) > 6 else None
    if d:
        return abs(d[1]) > abs(d[0])
    return len(w[4]) >= 3 and (w[3] - w[1]) > (w[2] - w[0])


def box_cuts(words, box, dirs=None):
    """Does the model's box of a table run through a word of the page - a point and a half of it
    on each side of the box's left or right edge? Then the model saw the text in another place
    than the page has it (an invoice's "Melbourne" came as "lbourne", "ANZ Bank" as "Z Bank"), and
    the table is left as the plain text. Not a word on its side: the box of a rotated
    "Cryptographic" reached 1.5 pt past a table's edge (NIST 800-63B)."""
    for w in words:
        if len(w[4]) > 2 and not vertical(w, dirs) and box[1] <= (w[1] + w[3]) / 2.0 <= box[3]:
            for edge in (box[0], box[2]):
                if w[0] + 1.5 < edge < w[2] - 1.5:
                    return True
    return False


def grid_of(cells):
    """The model's cells as the grid's lines, (columns, rows): pymupdf4llm 1.28 builds every cell
    from them. None when a cell is not where the lines say (then the table is not used)."""
    try:
        xs = [float(c[0]) for c in cells[0]] + [float(cells[0][-1][2])]
        ys = [float(r[0][1]) for r in cells] + [float(cells[-1][0][3])]
        for r, row in enumerate(cells):
            if len(row) != len(xs) - 1:
                return None
            for c, box in enumerate(row):
                if (abs(box[0] - xs[c]) > 0.5 or abs(box[2] - xs[c + 1]) > 0.5
                        or abs(box[1] - ys[r]) > 0.5 or abs(box[3] - ys[r + 1]) > 0.5):
                    return None
    except (TypeError, IndexError, ValueError):
        return None
    if len(xs) < 3 or len(ys) < 3 or xs != sorted(xs) or ys != sorted(ys):
        return None
    return xs, ys


def fill(words, xs, ys):
    """Each word to the cell that holds its centre, else the nearest: the grid is regular, so the
    nearest column by x and the nearest row by y (found by bisection, not a look at every cell
    for every word - a page of 8 000 numbers would be 8 000 x its cells). {(row, column): words}."""
    put = defaultdict(list)
    last_c, last_r = len(xs) - 2, len(ys) - 2
    for w in words:
        c = min(max(bisect.bisect_right(xs, (w[0] + w[2]) / 2.0) - 1, 0), last_c)
        r = min(max(bisect.bisect_right(ys, (w[1] + w[3]) / 2.0) - 1, 0), last_r)
        put[(r, c)].append(w)
    return put


def cell_text(words):
    """A cell's words in reading order: a line of the page is a line of the cell."""
    lines, last = [], None
    for w in sorted(words, key=lambda w: (w[5], w[6], w[0])):          # block, line, x
        if last is not None and (w[5], w[6]) == last:
            lines[-1].append(said(w))
        else:
            lines.append([said(w)])
        last = (w[5], w[6])
    return "\n".join(" ".join(ln) for ln in lines)


def _phrase_gap(lw, rw, dirs):
    """Do two words stand as near as words of one phrase, on one baseline (neither on its side)?"""
    return (not vertical(lw, dirs) and not vertical(rw, dirs) and abs((rw[1] + rw[3]) - (lw[1] + lw[3])) <= 3
            and -1 <= rw[0] - lw[2] <= SPAN_GAP * (lw[3] - lw[1]))


def mend(put, rows, dirs=None, keep=()):
    """A cell that spans columns stands in the model's grid as several ("BLEU" over two columns,
    one value under both as "3.3 ·" and "1018" - which reads as two values). Two neighbouring cells
    of one line are one when the last word of the left one and the first of the right one stand
    as near as words of a phrase do (SPAN_GAP of the word's height, on one baseline), wherever the
    grid line runs: the text goes into the first and the second is left empty. Not cells of two
    lines (a spanning line above cells of their own: joining them would mix the two), not a word
    on its side ("Caltech101" and "CIFAR-100" are two headers), and not across a line of `keep`
    (its index in the grid's xs): split_cols drew it between two columns of the page, whose names
    may stand a word's space apart (GPT-3's "Med Large", 2 pt at a 6 pt font)."""
    out = [list(r) for r in rows or []]
    for r, row in enumerate(out):
        anchor = None
        for k in range(len(row) - 1):
            left = anchor if anchor is not None else k
            one, two = str(row[left] or "").strip(), str(row[k + 1] or "").strip()
            lws, rws = put.get((r, k)), put.get((r, k + 1))
            if not one or not two or "\n" in one or "\n" in two or not lws or not rws or k + 1 in keep:
                anchor = None
                continue
            lw, rw = max(lws, key=lambda w: w[2]), min(rws, key=lambda w: w[0])
            if SPAN_GAP and _phrase_gap(lw, rw, dirs):
                row[left] = (str(row[left]) + " " + str(row[k + 1])).strip()
                row[k + 1] = ""
                anchor = left
            else:
                anchor = None
    return out


def cut_lines(put, dirs=None):
    """The page's lines that the grid's column lines cut at a mere space - the gap of words of one
    phrase - where a cell they fall in holds two lines or more, which mend cannot join: prose or a
    table's notes inside the model's box, read cell by cell as word salad (a W-4's TIP paragraph,
    EfficientNet's three footnotes over 13 cells, GPT-3's "7 Related | Work | 39"; 52 such lines in
    6 tables of the corpus, 2026-11-21). Their (block, line) keys."""
    lines_in = {cell: len({(w[5], w[6]) for w in ws}) for cell, ws in put.items()}
    byline = defaultdict(dict)
    for cell, ws in put.items():
        for w in ws:
            byline[(w[5], w[6])].setdefault(cell, []).append(w)
    out = set()
    for key, cells in byline.items():
        order = sorted(cells)
        for a, b in zip(order, order[1:]):
            if a[0] != b[0] or max(lines_in[a], lines_in[b]) < 2:
                continue
            if _phrase_gap(max(cells[a], key=lambda w: w[2]), min(cells[b], key=lambda w: w[0]), dirs):
                out.add(key)
                break
    return out


def _cell_lines(ws):
    """A cell's lines of the page, in order: [(top, bottom, text)]."""
    by = defaultdict(list)
    for w in ws:
        by[(w[5], w[6])].append(w)
    return sorted((min(w[1] for w in ln), max(w[3] for w in ln),
                   " ".join(x[4] for x in sorted(ln, key=lambda w: w[0]))) for ln in by.values())


def _numeric(t, grouped=False):
    """A cell's line that is one number - with `grouped`, its thousands grouped by spaces too ("467 316", IRENA's)."""
    return bool(NUMBER.match(t)) or grouped and bool(t.split()) and all(NUMBER.match(w) for w in t.split())


def _parallel(lines, grouped=False):
    """Are a cell's lines items of one kind - all numbers, or all with one last word ("Correct Answer
    ->" over "Incorrect Answer ->"), or one first word of phrases - rather than one text wrapped ("WiC"
    over "Accuracy", "Average number of" over "co-occurrences")? `grouped`: a number's thousands may be
    grouped by spaces."""
    if all(_numeric(t, grouped) for t in lines):
        return True
    words = [t.split() for t in lines]
    if any(not w for w in words):
        return False
    return len({w[-1] for w in words}) == 1 or (len({w[0] for w in words}) == 1 and all(len(w) > 1 for w in words))


def split_rows(put, ys):
    """The grid's row lines with one more where a row of the grid holds rows of the page
    (GPT-3's "LAMBADA LAMBADA | acc ppl | 68.0 8.63", its examples' "Correct Answer -> Incorrect
    Answer ->" beside both answers). A row is split when one of its cells holds two lines or more that
    are items of one kind (_parallel) and every other cell has a line starting beside each of them -
    a cell's own text may wrap below its line; the new line runs under the last line that ends before
    the next row starts. Never the first row, whose header may wrap. Measured 2026-11-21 on the corpus
    with no time limit: truth rows whose first three cells start a table row 876 -> 892 of 1 051 (16 of
    GPT-3's Table H.1), rows whole 788 and as table rows 654 of 889 as before, no other document
    changed; a rule that split any row whose every cell had as many lines on shared heights lost 2
    whole rows (headers) and made 12 rows of none, one that took short lines as items broke a form's
    prose into rows."""
    extra = []
    for r in range(0 if SPLIT_FIRST_ROW else 1, len(ys) - 1):
        cells = [_cell_lines(ws) for (rr, _c), ws in put.items() if rr == r and ws]
        if len(cells) < 2:
            continue
        loose = SPLIT_ROWS_ALIGNED or r == 0
        anchors = [v for v in cells if len(v) >= 2 and _parallel([t[2] for t in v], grouped=loose)]
        if r == 0:
            # the first row may be a header that wraps: split only where the anchor is numbers alone (years over totals)
            anchors = [v for v in anchors if all(_numeric(t[2], True) for t in v)]
        if not anchors:
            continue
        a = max(anchors, key=len)
        tops = [top for top, _b, _t in a]
        # every cell with a line beside each line of the anchor (a cell's own text may wrap below its line)
        beside_each = r > 0 and all(all(any(abs(t[0] - top) <= 2.0 for t in v) for top in tops) for v in cells)
        if not beside_each:
            # or, by the looser rules (loose), with an anchor whose later lines are not all in parentheses (ASIDE):
            # each line of every cell beside a line of the anchor - an empty cell no bar - and a cell of words, the
            # row's names, holding two of them: two rows of names; a mean over its deviation beside one name is one row
            paired = [v for v in anchors if not all(ASIDE.match(t[2]) for t in v[1:])]
            if not (loose and paired):
                continue
            a = max(paired, key=len)
            tops = [top for top, _b, _t in a]
            if not (all(any(abs(t[0] - top) <= 2.0 for top in tops) for v in cells for t in v) and any(
                    not all(_numeric(t[2], True) for t in v)
                    and sum(1 for top in tops if any(abs(t[0] - top) <= 2.0 for t in v)) >= 2 for v in cells)):
                continue
        for i in range(1, len(a)):
            top = a[i][0]
            if top <= a[i - 1][1]:
                continue
            above = max([a[i - 1][1]] + [t[1] for v in cells for t in v if t[1] <= top + 0.5])
            extra.append((above + top) / 2.0)
    return sorted(set(ys) | set(extra)) if extra else ys


def _one_column(ws):
    """Do these words stand in one column of the page: their left edges, their right edges or their
    middles within COL_EDGE of each other?"""
    for edge in (lambda w: w[0], lambda w: w[2], lambda w: (w[0] + w[2]) / 2.0):
        at = [edge(w) for w in ws]
        if max(at) - min(at) <= COL_EDGE:
            return True
    return False


def split_cols(put, xs):
    """The grid's column lines with more where a column of the grid holds columns of the page
    (GPT-3's Table H.1, its 30 columns in the model's 14 - "54.7 62.8 67.4 70.9
    78.9" under "XL 2.7B 6.7B 13B 175B" in one cell). A column is cut at the gaps no word of its rows
    crosses, from its first row or from its second (a header over several columns - "Zero-Shot" -
    may cross them above the names), when that row has a word that is no number in every part,
    every row under it is numbers alone, three at least with numbers in two parts, and each part's
    words stand in one column of the page (_one_column). The page's columns there are 1.9-2.5 pt
    apart at a 6 pt font - a word's space: the gap alone tells nothing, the shared edges and the
    names do; a cell of two numbers under one name ("27.3 (0.4)" under "BLEU") stays one. Measured
    2026-11-26 on the corpus with no time limit: the papers' rows with each cell its own 654 -> 726
    of 889 (H.1 1 -> 59 of 65, Faster R-CNN's Table VI 1 -> 7, ResNet's Table 10 0 -> 8), no other
    page's tables changed. Returns (xs, the indices in it of the lines drawn)."""
    extra = []
    for c in range(len(xs) - 1):
        rows = defaultdict(list)
        for (r, cc), ws in put.items():
            if cc == c and ws:
                rows[r].extend(ws)
        for s in sorted(rows)[:2]:
            under = [r for r in rows if r > s]
            if len(under) < 3 or not all(NUMBER.match(w[4]) for r in under for w in rows[r]):
                continue
            ws = sorted((w for r in rows if r >= s for w in rows[r]), key=lambda w: w[0])
            cuts, right = [], ws[0][2]
            for w in ws[1:]:
                if w[0] > right and xs[c] < (right + w[0]) / 2.0 < xs[c + 1]:
                    cuts.append((right + w[0]) / 2.0)
                right = max(right, w[2])
            if not cuts:
                continue
            bounds = [-1e9] + cuts + [1e9]

            def part(w):
                return bisect.bisect_right(bounds, (w[0] + w[2]) / 2.0) - 1
            parts = defaultdict(list)
            for w in ws:
                parts[part(w)].append(w)
            if ({part(w) for w in rows[s] if not NUMBER.match(w[4])} != set(range(len(cuts) + 1))
                    or sum(1 for r in under if len({part(w) for w in rows[r]}) >= 2) < 3
                    or not all(_one_column(p) for p in parts.values())):
                continue
            extra += cuts
            break
    if not extra:
        return xs, set()
    new = sorted(set(xs) | set(extra))
    drawn = set(extra)
    return new, {i for i, x in enumerate(new) if x in drawn}


def alone(lines, n):
    """Is line n of a block the only one at its height - no other line's middle inside its band?"""
    y0, y1 = min(w[1] for w in lines[n]), max(w[3] for w in lines[n])
    for m, ln in enumerate(lines):
        if m != n and y0 < (min(w[1] for w in ln) + max(w[3] for w in ln)) / 2.0 < y1:
            return False
    return True


def _around(ws):
    return (min(w[0] for w in ws), min(w[1] for w in ws), max(w[2] for w in ws), max(w[3] for w in ws))


def caption_row(bl, n):
    """The lines of a block that make the first line of a caption, line n with the number the first: that line, and the one
    beside it where the number and the words are two ("TABLE III." and "EFFORTS REQUIRED"). [] where it is a row of cells."""
    if not CAPTION.match(" ".join(w[4] for w in bl[n])):
        return []
    one = _around(bl[n])
    row = [m for m, b in enumerate(map(_around, bl)) if one[1] < (b[1] + b[3]) / 2.0 < one[3] or m == n]
    return row if row in ([n], [n, n + 1]) and _around(bl[row[-1]])[0] >= one[0] else []


def caption_rest(bl, n):
    """The lines of a block that go on with the caption before line n: each alone on its height, up to another caption."""
    out = []
    while n < len(bl) and alone(bl, n) and not caption_row(bl, n):
        out.append(n)
        n += 1
    return out


def says_more(ln):
    """Is a line that begins as a caption does a sentence of the text ("Table 8 summarizes the results")?"""
    text = " ".join(w[4] for w in ln)
    return bool(SENTENCE.match(text, CAPTION.match(text).end()))


def rulings(page):
    """The page's horizontal rulings, top down: [y, left, right], the pieces of one line joined. A thin box and a thin
    picture are rulings too (TeX's own drivers draw them so)."""
    pieces = [((b[1] + b[3]) / 2.0, b[0], b[2]) for b in (i["bbox"] for i in page.get_image_info()) if b[3] - b[1] <= 2.5]
    for d in page.get_cdrawings():
        for it in d.get("items") or ():
            if it[0] == "l" and abs(it[1][1] - it[2][1]) <= 1:
                pieces.append(((it[1][1] + it[2][1]) / 2.0, min(it[1][0], it[2][0]), max(it[1][0], it[2][0])))
            elif it[0] == "re":
                x0, y0, x1, y1 = it[1][:4]
                if y1 - y0 <= 2.5:
                    pieces.append(((y0 + y1) / 2.0, x0, x1))
                elif x1 - x0 >= 10:               # (a smaller box is a mark of a plot: hundreds of them stand under a table)
                    pieces += [(y0, x0, x1), (y1, x0, x1)]
    out, level = [], []                           # (`level`: those within a point of the last height)
    for y, x0, x1 in sorted((round(y, 1), x0, x1) for y, x0, x1 in pieces if x1 > x0):
        level = [r for r in level if y - r[0] <= 1]
        one = next((r for r in level if x0 <= r[2] + 3 and x1 >= r[1] - 3), None)
        if one is None:
            one = [y, x0, x1]
            out.append(one)
            level.append(one)
        one[1], one[2] = min(one[1], x0), max(one[2], x1)
        if len(level) > RULINGS_MOST:
            return []
    out = [r for r in out if r[2] - r[1] >= 40]
    return out if len(out) <= RULINGS_MOST else []


def bare_captions(caps, boxes):
    """The captions with no table of the model's: a box right under a caption or right over it is its table, the nearest
    pair first, one box a caption."""
    pairs = []
    for c, cap in enumerate(caps):
        for k, box in enumerate(boxes):
            if min(cap[2], box[2]) > max(cap[0], box[0]):
                pairs += [(gap, c, k) for gap in (box[1] - cap[3], cap[1] - box[3]) if -5 <= gap <= CAPTION_GAP]
    has, of = set(), set()
    for _gap, c, k in sorted(pairs):
        if c not in has and k not in of:
            has.add(c)
            of.add(k)
    return [cap for c, cap in enumerate(caps) if c not in has]


def ruled_box(cap, caps, lines, rules, prose=()):
    """The box of the table that a caption names, by its rulings: two or more that end at the same places on both sides,
    from the first under the caption to the last before a gap, another caption or prose (two lines or more of `prose`,
    the page's lines of plain words with nothing to their right, that begin where the table does: a cell's wrapped lines
    stand in a later column) - or over the caption, the same way up. None where no such rulings
    stand by it."""
    best = None
    for way in (1, -1):
        def ahead(a, b):
            """How far b lies past a, going away from the caption."""
            return (b - a) * way
        start = cap[3] if way > 0 else cap[1]
        near = sorted((r for r in rules if ahead(start, r[0]) >= -3 and min(cap[2], r[2]) > max(cap[0], r[1])),
                      key=lambda r: ahead(start, r[0]))
        for first in near[:3]:
            _y, x0, x1 = first
            same = [r for r in near if abs(r[1] - x0) <= 3 and abs(r[2] - x1) <= 3 and ahead(first[0], r[0]) >= 0]
            text = sorted(((ln[1], ln[3]) if way > 0 else (ln[3], ln[1]) for ln in lines
                           if x0 - 2 <= (ln[0] + ln[2]) / 2.0 <= x1 + 2), key=lambda t: ahead(start, t[0]))
            others = [c[1] if way > 0 else c[3] for c in caps if c is not cap and min(c[2], x1) > max(c[0], x0)]
            stop = min([ahead(start, y) for y in others if ahead(start, y) > 0] or [1e9])

            def reached(a, b):
                """Is there no gap in the text between two heights?"""
                at = a
                for t0, t1 in text:
                    if ahead(t0, b) <= 0:
                        break
                    if ahead(at, t1) > 0:
                        if ahead(at, t0) > CAPTION_GAP:
                            return False
                        at = t1
                return ahead(at, b) <= CAPTION_GAP
            between = [t for t in text if ahead(start, (t[0] + t[1]) / 2.0) > 0 and ahead((t[0] + t[1]) / 2.0, first[0]) > 0]
            if ahead(start, first[0]) > stop or not reached(start, first[0]) or between and (
                    way < 0 or any(ahead(a[1], b[0]) < -3 for a, b in zip(between, between[1:]))):
                continue                          # (a caption's own lines may stand between, one under the other: no rows)
            wide = [ahead(start, (ln[1] + ln[3]) / 2.0) for ln in prose
                    if abs(ln[0] - x0) < 20 and min(ln[2], x1) - ln[0] >= PROSE_WIDE * (x1 - x0)]
            last = first
            for r in same[1:]:
                if ahead(start, r[0]) > stop or not reached(last[0], r[0]) or sum(
                        1 for d in wide if ahead(start, last[0]) < d < ahead(start, r[0])) > 1:
                    break
                last = r
            top, end = sorted((first[0], last[0]))
            rows = {round((t[0] + t[1]) / 6.0) for t in text if top < (t[0] + t[1]) / 2.0 < end}
            if len(rows) >= 3 and (best is None or ahead(start, first[0]) < best[0]):
                best = (ahead(start, first[0]), (x0, top, x1, end))
    return best and best[1]


def cut_box(box, caps, lines):
    """The model's box of a table cut at the captions inside it: two tables, one under the other, that it took for one.
    [box] where none stands between rows of it; one with cells beside it is of a table that stands beside another."""
    at = sorted((c for c in caps if box[0] < (c[0] + c[2]) / 2.0 < box[2] and box[1] < c[1] and c[3] < box[3]
                 and not any(box[0] < (ln[0] + ln[2]) / 2.0 < box[2] and not c[0] - 1 <= ln[0] <= c[2]
                             and c[1] < (ln[1] + ln[3]) / 2.0 < c[3] for ln in lines)),
                key=lambda c: c[1])
    tops, ends = [box[1]] + [c[3] for c in at], [c[1] for c in at] + [box[3]]
    parts = [(box[0], a, box[2], b) for a, b in zip(tops, ends) if b - a > 20]
    return parts if len(parts) > 1 else [box]


def one_text(ln):
    """Is a line prose: words more than numbers, and no gap of a column - wider than the letters are high - between them?"""
    row = sorted(ln, key=lambda w: w[0])
    return 2 * sum(1 for w in row if PLAIN_WORD.match(w[4])) > len(row) > 3 and all(
        b[0] - a[2] <= a[3] - a[1] for a, b in zip(row, row[1:]))


def model_grid(page, box, words, drawn):
    """The grid that the layout model's own part for grids sees in a box of the page: (columns, rows), None when it sees none.
    That part is reached inside pymupdf.layout 1.28; where it is not there (an error), the caller goes on without. `drawn`: a
    list that keeps the page's picture from one box to the next."""
    import numpy
    import pymupdf
    if not _GRIDS:
        _GRIDS.append(next(m.table_grid_extractor for m in (getattr(c.cell_contents, "_model", None)
                                                             for c in pymupdf._get_layout.__closure__) if m is not None))
    if not drawn:
        pix = page.get_pixmap()
        drawn.append(numpy.frombuffer(pix.samples, dtype=numpy.uint8).reshape(pix.height, pix.width, pix.n))
    picture = drawn[0]
    x0, y0, x1, y1 = max(0, box[0]), max(0, box[1]), min(picture.shape[1], box[2]), min(picture.shape[0], box[3])
    inside = [(w[0] - x0, w[1] - y0, w[2] - x0, w[3] - y0) for w in words
              if x0 <= (w[0] + w[2]) / 2.0 <= x1 and y0 <= (w[1] + w[3]) / 2.0 <= y1]
    if not inside or x1 - x0 < 10 or y1 - y0 < 10:
        return None
    grid, _cells = _GRIDS[0].predict(picture[int(y0):int(y1), int(x0):int(x1)], numpy.array(inside, dtype=numpy.float32))
    xs = sorted({float(x0), float(x1)} | {x0 + float(v) for v in grid.v_lines})
    ys = sorted({float(y0), float(y1)} | {y0 + float(h) for h in grid.h_lines})
    return (xs, ys) if len(xs) > 2 and len(ys) > 2 else None


def captioned(page, found, words, dirs, of_block, notes):
    """The model's tables [(box, grid)] with what the captions of the page say more: a table that the model took for a part of
    a picture (a table right over a chart) or did not see, found by its rulings (ruled_box), and two that it took for one,
    apart (cut_box). Of 590 tables of 80 PDFs seven had no box and three boxes held two (2026-12-29)."""
    if page.rotation:                             # (the picture is turned, the words' places are not)
        return found
    caps = [_around([w for m in row + caption_rest(bl, row[-1] + 1) for w in bl[m]])
            for bl in of_block.values() for n, ln in enumerate(bl)
            for row in [caption_row(bl, n)] if row and not CONTENTS.search(ln[-1][4]) and not says_more(ln)]
    if not caps:
        return found
    lines = [_around(ln) for bl in of_block.values() for ln in bl]
    out, drawn = [], []
    for box, grid in found:
        parts = cut_box(box, caps, lines)
        grids = [model_grid(page, part, words, drawn) for part in parts] if len(parts) > 1 else [None]
        if all(grids):
            out += zip(parts, grids)
            notes.append("a box cut at a caption")
        else:
            out.append((box, grid))
    bare = bare_captions(caps, [box for box, _grid in out])
    rules = rulings(page) if bare else []
    prose = [b for b in (_around(ln) for bl in of_block.values() for ln in bl if one_text(ln)) if not any(
        b[1] < (o[1] + o[3]) / 2.0 < b[3] and b[2] < o[0] for o in lines)] if rules and bare else []
    for cap in bare if rules else ():
        box = ruled_box(cap, caps, lines, rules, prose)
        if box is None or box_cuts(words, box, dirs) or any(
                min(box[2], b[2]) > max(box[0], b[0]) and min(box[3], b[3]) > max(box[1], b[1]) for b, _grid in out):
            continue
        grid = model_grid(page, box, words, drawn)
        if grid:
            out.append((box, grid))
            notes.append("a table found by its caption and rulings")
    return out


def page_tables(doc, i):
    """Page i (from 0) with the model's tables in its text: (text, tables put in, notes). The text
    is None when no table was put in; else the page's text blocks in their order, a table where
    the first of its blocks stood."""
    import pymupdf
    import pymupdf4llm
    d = pymupdf4llm.to_json(doc, pages=[i], use_ocr=False, show_progress=False)
    d = json.loads(d) if isinstance(d, str) else d
    notes, found = [], []
    for b in ((d.get("pages") or [{}])[0].get("boxes") or []):
        t = b.get("table") if b.get("boxclass") == "table" else None
        if not (isinstance(t, dict) and t.get("bbox") and (t.get("row_count") or 0) >= 2
                and (t.get("col_count") or 0) >= 2):
            continue
        grid = grid_of(t.get("cells"))
        if grid is None:
            notes.append("a grid whose cells are not on its lines")
            continue
        found.append((t["bbox"], grid))
    page = doc[i]
    if not found and not CAPTION.search(page.get_text()):
        return None, 0, notes
    # one text page for the words, the blocks and the lines' directions: their numbers agree
    tp = page.get_textpage(flags=pymupdf.TEXTFLAGS_WORDS)
    words = page.get_text("words", textpage=tp)
    dirs, looks = {}, page.get_text("dict", textpage=tp).get("blocks") or []
    for b in looks:
        for n, ln in enumerate(b.get("lines") or []):
            dirs[(b.get("number"), n)] = ln.get("dir")
    if BOX_CUTS:
        kept = [f for f in found if not box_cuts(words, f[0], dirs)]
        if len(kept) < len(found):
            notes.append("a table's box cuts a word")
        found = kept
    blocks = [b for b in page.get_text("blocks", textpage=tp) if b[6] == 0]
    lines = defaultdict(list)                     # a block's lines: (block, line) -> its words
    for w in words:
        lines[(w[5], w[6])].append(w)
    raised, in_block = raised_lines(looks), defaultdict(list)
    for r in raised:
        in_block[r[0][0]].append(r)
    for key, flat, line in raised:
        as_said = line.split() if line != flat else ()
        if as_said and len(as_said) == len(lines.get(key) or ()):
            lines[key] = [w + (t,) for w, t in zip(lines[key], as_said)]
    of_block = defaultdict(list)
    for key in sorted(lines):
        of_block[key[0]].append(lines[key])
    try:
        found = captioned(page, found, words, dirs, of_block, notes)
    except Exception as e:                        # noqa: BLE001 - the model's own tables stand
        notes.append("captions: %s: %s" % (type(e).__name__, str(e)[:80]))
    if not found:
        return None, 0, notes
    owner, mine, before, after = {}, {}, {}, {}
    for b in blocks:
        bl = of_block.get(b[5])
        if not bl:
            continue
        # a caption stays where it stood, as text: its line and the lines that go on with it, each
        # alone on its height (PyMuPDF can hold a caption and the rows under it in one block, a cell
        # a line - a row is several lines side by side: VGG's Tables 3, 4 and 9)
        cut = next((n for n, ws in enumerate(bl) if CAPTION.match(" ".join(w[4] for w in ws))), len(bl))
        end = cut + max(1, len(caption_row(bl, cut))) if cut < len(bl) else cut
        while end < len(bl) and alone(bl, end):
            end += 1
        ws = [w for ln in bl[:cut] + bl[end:] for w in ln]
        if not ws:
            continue
        for k, (box, _grid) in enumerate(found):
            inside = sum(1 for w in ws if box[0] - 2 <= (w[0] + w[2]) / 2.0 <= box[2] + 2
                         and box[1] - 2 <= (w[1] + w[3]) / 2.0 <= box[3] + 2)
            if inside * 2 >= len(ws):             # half its words' centres: blank lines widen a box
                owner[b[5]], mine[b[5]] = k, ws
                if cut < end:
                    text = "\n".join(" ".join(said(w) for w in ln) for ln in bl[cut:end]) + "\n"
                    (before if cut == 0 else after)[b[5]] = text
                break
    tables, around = {}, {}
    for k, (box, (xs, ys)) in enumerate(found):
        ws = [w for b in blocks if owner.get(b[5]) == k for w in mine[b[5]]]
        if not ws:
            continue
        put = fill(ws, xs, ys)
        if SPLIT_ROWS:
            rows_at = split_rows(put, ys)
            if rows_at is not ys:
                ys = rows_at
                put = fill(ws, xs, ys)
        gone = cut_lines(put, dirs) if CUT_LINES else set()
        if gone:
            # prose the column lines cut stays text, above the table or below it as it stands
            ws = [w for w in ws if (w[5], w[6]) not in gone]
            put = fill(ws, xs, ys)
            mid = (box[1] + box[3]) / 2.0
            text = {key: " ".join(said(w) for w in sorted(lines[key], key=lambda w: w[0])) for key in sorted(gone)}
            up = [key for key in sorted(gone) if (lines[key][0][1] + lines[key][0][3]) / 2.0 < mid]
            around[k] = ("".join(text[key] + "\n" for key in up),
                         "".join(text[key] + "\n" for key in sorted(gone) if key not in up))
            notes.append("%d lines of prose kept out of a table" % len(gone))
        keep = set()
        if SPLIT_COLS:
            cols_at, keep = split_cols(put, xs)
            if keep:
                xs = cols_at
                put = fill(ws, xs, ys)
        rows = [[cell_text(put.get((r, c), ())) for c in range(len(xs) - 1)] for r in range(len(ys) - 1)]
        md = gfm_table(mend(put, rows, dirs, keep))
        if md and wordbag(md) == wordbag(" ".join(said(w) for w in ws)):
            tables[k] = md
        elif md:
            notes.append("a table's cells are not its blocks' words")
    if not tables:
        return None, 0, notes
    out, done = [], set()
    for b in blocks:
        k = owner.get(b[5])
        if k not in tables:
            out.append(write_raised(b[4], in_block.get(b[5]) or []))
            continue
        out.append(before.get(b[5], ""))
        if k not in done:
            done.add(k)
            pre, post = around.get(k, ("", ""))
            out.append(pre + "\n" + tables[k] + "\n\n" + post)
        out.append(after.get(b[5], ""))
    return "".join(out), len(done), notes


def markdown_pages(pymupdf4llm, doc, pages, heads):
    """pymupdf4llm's Markdown of some pages (page_chunks: a dict a page), its headings levelled by
    the heading sizes of every call so far (`heads`, kept by the caller for the document): a call
    levels them by its own pages alone, and a call without the title made Attention's "3.1 Encoder
    and Decoder Stacks" a level higher than one call over the whole paper did (40 lines). The
    first call holds the title, so the levels come out as one call's. pymupdf4llm 1.28's parts:
    when they are not there, its own call."""
    try:
        from pymupdf4llm.helpers import document_layout as dl
        parsed = dl.parse_document(doc, pages=pages, show_progress=False, embed_images=False, write_images=False,
                                   force_text=True, use_ocr=False, force_ocr=False)
        for page in parsed.pages:
            for box in page.boxes:
                if box.boxclass in ("title", "section-header") and getattr(box, "max_fontsize", 0):
                    heads.add(box.max_fontsize)
        if heads:
            dl.update_header_tags(parsed.pages, heads)
        return parsed.to_markdown(header=True, footer=True, write_images=False, embed_images=False, ignore_code=False,
                                  show_progress=False, page_separators=False, page_chunks=True)
    except (AttributeError, TypeError, ImportError, ValueError):
        return pymupdf4llm.to_markdown(doc, pages=pages, page_chunks=True, show_progress=False, use_ocr=False)


def watch_parent(pid):
    """End when the read's process PID ends. A read killed from outside - TerminateProcess by a
    harness that kills by PID, SIGKILL to its group as the MCP server's hard kill does - left this
    process at its page 18-24 s more, with its 200-300 MB (2026-11-21): stdin's end comes only
    after the page. Windows: a wait on the process itself (through the environment's venv
    launcher the parent is the launcher, so the read's own PID is given). A process that does not
    exist ends it at once (error 87); one the OS will not open for waiting (a sandbox that refuses
    SYNCHRONIZE: error 5) is not watched, and stdin's end stops this process with the read - it
    used to end here, and every PDF lost its tables with no word said. POSIX: the parent changes."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        k32.WaitForSingleObject.restype = wintypes.DWORD
        ctypes.set_last_error(0)
        handle = k32.OpenProcess(0x00100000, False, pid)              # SYNCHRONIZE
        if handle:
            if k32.WaitForSingleObject(handle, 0xFFFFFFFF) == 0:        # INFINITE; WAIT_OBJECT_0
                os._exit(0)
            return
        if ctypes.get_last_error() == 87:                               # ERROR_INVALID_PARAMETER: no such process
            os._exit(0)
        # access denied (a sandbox may refuse SYNCHRONIZE, as it does for PID 4) or any other error:
        # the process cannot watch, so it is not told to end - stdin's end ends it with the read
        return
    if os.getppid() != pid:
        os._exit(0)
    while os.getppid() == pid:
        time.sleep(0.25)
    os._exit(0)


def main():
    t0, cpu0 = time.time(), time.process_time()
    # numpy's OpenBLAS (onnxruntime and pymupdf.layout import numpy) commits a buffer of about 32 MB for
    # each thread it starts, a thread a CPU: 612 MB of a process's 731 MB of commit on 20 CPUs right after
    # its load, never touched; on one thread 119 MB, and the pages take as long (2026-11-27)
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    args = sys.argv[1:]
    try:
        threads = max(0, int(args[args.index("--threads") + 1])) if "--threads" in args else 0
    except (IndexError, ValueError):
        threads = 0
    if "--parent" in args:
        try:
            pid = int(args[args.index("--parent") + 1])
        except (IndexError, ValueError):
            pid = 0
        if pid > 0:
            threading.Thread(target=watch_parent, args=(pid,), daemon=True).start()
    seam = os.environ.get("READ_PAGE_TEST_MODEL_PATH")
    if seam:
        sys.path.insert(0, seam)
    # the answers have stdout to themselves: what a library prints (PyMuPDF's messages go to
    # stdout) goes to stderr, at the level of the file descriptors too
    answers = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)
    sys.stdout = sys.stderr
    lock = threading.Lock()
    waited = [(0.0, None)]          # the seconds spent waiting for a request, and since when it waits now
    said = {"busy": 0.0, "cpu": 0.0, "work": 0.0}      # at the last word said

    def pace():
        # how much of a CPU the process gets, from its own clock: the read lengthens the model's time
        # by it (a load or a page that waits for the CPU is no work done). A CPU second counts once
        # however many threads spent it: on 20 cores onnxruntime's import alone spent 1.5 CPU seconds
        # in 0.12 s (Linux), which hid the wait of a load behind it
        idle, since = waited[0]
        t = time.time()
        busy = t - t0 - idle - (t - since if since else 0.0)
        cpu = time.process_time() - cpu0
        said["work"] += max(0.0, min(cpu - said["cpu"], busy - said["busy"]))
        said["busy"], said["cpu"] = busy, cpu
        return {"busy": round(busy, 3), "work": round(said["work"], 3)}

    def say(obj):
        with lock:
            if _SEEN and not obj.get("tick"):                  # (a tick is the ticks' thread's: it carries none)
                obj = dict(obj, lp=list(_SEEN))
                del _SEEN[:]
            answers.write(json.dumps(dict(obj, **pace()), ensure_ascii=False) + "\n")
            answers.flush()

    def ticks():
        # the pace while the model loads or is at a page, when nothing else is said: four reads at
        # once on a Celeron's budget held its load alone 11-14 s
        while True:
            time.sleep(TICK)
            try:
                say({"tick": 1})
            except Exception:                                  # noqa: BLE001 - the answers' end: it is ending
                return
    threading.Thread(target=ticks, daemon=True).start()

    def why(e):
        return ("%s: %s" % (type(e).__name__, e))[:200]
    try:
        seen()
        calm = calm_onnx(threads)
        seen()
        import pymupdf
        seen()
        import pymupdf4llm
        seen()
    except Exception as e:                                     # noqa: BLE001
        # pymupdf4llm 1.28 imports onnxruntime itself: without it neither tables nor Markdown
        say({"fatal": why(e)})
        return 0
    layout = bool(getattr(pymupdf4llm, "_use_layout", True))
    say({"ready": round(time.time() - t0, 2), "layout": layout})
    doc, path, heads = None, None, set()
    while True:
        waited[0] = (waited[0][0], time.time())
        line = sys.stdin.readline()
        idle, since = waited[0]
        waited[0] = (idle + time.time() - since, None)
        if not line:
            break
        try:
            req = json.loads(line)
            pages = [int(p) for p in req.get("pages") or []]
        except (ValueError, TypeError, AttributeError):
            continue
        try:
            if req.get("path") != path:
                if doc is not None:
                    doc.close()
                doc, path, heads = pymupdf.open(req.get("path")), req.get("path"), set()
        except Exception as e:                                 # noqa: BLE001
            doc, path = None, None
            for p in pages:
                say({"page": p, "error": why(e)})
            continue
        if req.get("markdown"):
            t = time.time()
            try:
                chunks = markdown_pages(pymupdf4llm, doc, pages, heads)
                each = round((time.time() - t) / max(1, len(pages)), 3)
                got = {}
                for ch in chunks or []:
                    n = ((ch.get("metadata") or {}).get("page_number") or (ch.get("metadata") or {}).get("page"))
                    if isinstance(n, int):
                        got[n - 1] = ch.get("text") or ""
                for p in pages:
                    if p in got:
                        say({"page": p, "text": got[p], "n": 0, "s": each})
                    else:
                        say({"page": p, "error": "no Markdown for this page"})
            except (ImportError, NotImplementedError) as e:
                say({"fatal": why(e)})
                return 0
            except Exception as e:                             # noqa: BLE001
                for p in pages:
                    say({"page": p, "error": why(e)})
            continue
        if not layout:
            say({"fatal": "pymupdf4llm has no layout model here (%s)" % (calm or "pymupdf.layout did not load")})
            continue
        for p in pages:
            t = time.time()
            seen()
            try:
                text, n, notes = page_tables(doc, p)
                seen()
                say({"page": p, "text": text, "n": n, "s": round(time.time() - t, 3), "notes": notes,
                     "mem": own_memory()})
            except (ImportError, NotImplementedError) as e:      # the model does not work here
                say({"fatal": why(e)})
                return 0
            except MemoryError as e:                           # its pages go back to the read's queue
                say({"page": p, "nomem": why(e), "s": round(time.time() - t, 3)})
                return 0
            except Exception as e:                             # noqa: BLE001 - this page only
                say({"page": p, "error": why(e), "s": round(time.time() - t, 3), "mem": own_memory()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
