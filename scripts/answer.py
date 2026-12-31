"""The answer an agent reads in one call: a header, then the text, inside what the program that called us passes on to
its model whole (limits; the programs and their limits: callers.py).

Past its limit every program cuts in its own way: the head, the tail, the middle, or just a path to a file. For one that
we do not know an answer is at most BUDGET_CHARS characters, BUDGET_BYTES bytes and BUDGET_LINES lines, which the
smallest known outputs pass: Cline cuts at 8 000 characters - UTF-16 units, as JavaScript counts -, Codex with a model
outside its catalogue at 10 000 bytes, Cline's VS Code extension keeps 500 lines. They are counted on what is written:
UTF-8 with LF. English text meets the characters first (a 9 980-byte block lost about 2 000 characters from its middle
in Cline), Cyrillic and CJK text the bytes. A text that fits is printed whole. A longer one gets an outline with line
numbers first, then its beginning, cut at a paragraph, and the exact line where it goes on; continuing from that line
prints the next block, the largest that passes. `--chars C` (MCP's chars) sets the size by hand.
"""
import bisect
import datetime
import os
import pathlib
import re
import sys
import tempfile
import threading
import unicodedata
import urllib.parse

import debuglog
import pictures

BUDGET_CHARS = 7900    # Cline's 8 000 per tool result, less room for its own marker
# Antigravity, its 123 bytes of header counted, passed a result of 10 137 bytes and cut one of 10 463: 9 980 fits
BUDGET_BYTES = 9980
BUDGET_LINES = 495
OUTLINE_BYTES = 2500
OUTLINE_MIN = 12       # an outline coarser than this, finer headings below it: those, thinned
LINE_CHARS = 1998      # the Read tools of OpenCode, Kilo Code, Cline, Crush, Gemini CLI and Qwen Code stop
                       # a line at 2 000 characters; "\r\n" fits too
LINE_BYTES = 6000      # keeps every line inside one block even with the outline above it
POINTER_BYTES = 200    # the separator above the text and the pointer below it (characters too)
# --chars C: the least an answer holds - where the longest line content.md has (LINE_CHARS, LINE_BYTES of Chinese)
# always stands whole beside the header and the command under next:, measured 2026-11-28 with a header of its longest
# rows (a redirect's url:, a 400-character advice, missing: and improve:, outside the text:) under a 200-character
# folder, a 150-character script path and a 200-character address: 6 900 (5 800 with the plain header, 3 300 for an
# English text). Below it such a line was shown in part and next: went past its rest
CHARS_MIN = 7000
CHARS_MAX = 150000     # and the most
# Where a smaller size begins to grow: the header and a line mostly fit. With less room every line of the text is a block
# of its own for the outline, and a text of 40 000 lines took 40 s
GLANCE_CHARS, GLANCE_LINES = 1000, 40
# The first piece of a page that does not fit one answer. Not larger where the program passes more: from the outline an
# agent searches the text either way, and a first piece of 23 000 characters gave no more right answers and cost up to a
# third more (docs/answer.md, The size of an answer)
FIRST_CHARS = 7900
# The most one answer holds unasked, whatever the program passes: 12 000 to 25 000 tokens, a tenth of a common context
PROGRAM_CHARS = 50000
TOKEN_BYTES = 2.4      # a limit in tokens, taken for bytes: Chinese, the densest, has about 2.5 of them a token
OUTSIDE_SHOWN = 1024   # less than this outside the text (a footer line) is not worth a header row
VIDEO_BY_CHARS = 40    # a video's channel on the first line; the longest of 26 measured was 36
PROBE_LINE = 100       # characters a probe line takes, its "\n" too
PROBE_MAX = 10000000   # characters a probe prints at most
ENDS_KEEP = 4947       # READ_PAGE_TEST_CUT=ends:N: the bytes the harness keeps at each end of a result it cuts

# the last sentence end, the last CJK one, which needs no space after it, and the last space of a stretch: `.*` runs to
# its end and steps back, so each is found at once
_SENTENCE_END, _CJK_END, _SPACE = (re.compile(r"(?s).*" + x) for x in (r"[.!?…](?=\s)", r"[。！？]", r"(?=\s)"))
# a hard-wrapped paragraph's end (_wrapped_end): a line that ends a sentence, closing quotes and brackets after it; a
# next line that opens no paragraph: a list's item, a quote, a table's row, a heading, a fence, a marker ([img #1 ...)
_ENDS_SENTENCE, _CLOSERS = ".!?…。！？।؟۔", "\"'”’»)]"
_BLOCK_START = re.compile(r"[-*+•·>|#\[]|\d+[.)](?:\s|$)|```|~~~")
WRAP_WIDTH = 200       # the longest line a hard wrap makes: a PDF's text, a mail's, an RFC's run to about 100
KEEP_BEFORE_HEADINGS = 0.25  # a block that ends before headings, not to cut what they open, keeps this share of its bytes
_HEADING_START = re.compile(r"(#{1,6})[^\S\n]+")


def heading_of(line):
    """(level, text) of a Markdown heading line (`## Title ##`), or None: one to six #, a space, its words - a closing
    run of # after a space and the spaces around it off (CommonMark's rule: a `C#` keeps its #). Linear: the pattern
    it replaces - the #s, spaces, a lazy group, then spaces, #s and spaces to the line's end - split a run of spaces
    every way, 800 spaces 0.5 s a match and eight times that a doubling: three such lines held an answer's printing
    18 s, a reader's heading of 3 KB a read ~30 s. The answer's outline and window and readpage read a heading line by
    it; readpage.md_heading and blockrule.HEADING have patterns of their own."""
    m = _HEADING_START.match(line or "")
    if not m:
        return None
    text = line[m.end():].rstrip()
    bare = text.rstrip("#")
    if bare != text and (not bare or bare[-1] in " \t"):
        text = bare.rstrip()
    return (len(m.group(1)), text) if text else None


def first_heading(text):
    """(level, text) of the first Markdown heading line of a text, or None (heading_of, line by line)."""
    for line in (text or "").split("\n"):
        got = heading_of(line)
        if got:
            return got
    return None


def probe(n):
    """`readpage.py --probe N`: N characters of numbered lines and nothing else, for measuring what a harness
    shows of a command's output or of a tool's result - no network, outside the answer's block. Each line says
    its number and how many characters stand before it, the first and the last are sentinels, and a line is
    PROBE_LINE characters (the last 100 to 199): what a harness cut shows as the lines and numbers missing, and
    a line cut in its middle still names itself. ASCII alone, so its characters, bytes and UTF-16 units are one
    count. `probe:N` read as an address is a page of the same text (readpage.probe_page)."""
    n = max(0, min(int(n), PROBE_MAX))
    if n < 2 * PROBE_LINE:
        return ("PROBE HEAD AND TAIL: %d characters in one line " % n + "." * n)[:max(0, n - 1)] + ("\n" if n else "")
    last = (n - PROBE_LINE) // PROBE_LINE + 1
    out = []
    for k in range(1, last + 1):
        at = (k - 1) * PROBE_LINE
        width = PROBE_LINE if k < last else n - at
        if k == 1:
            words = "PROBE HEAD: line 1, 0 characters before it, %d characters in %d lines" % (n, last)
        elif k == last:
            words = "PROBE TAIL: line %d, %d characters before it, the last of %d" % (k, at, n)
        else:
            words = "line %d, %d characters before it" % (k, at)
        out.append((words + " " + "." * width)[:width - 1] + "\n")
    return "".join(out)


PROBE_FILLER = ("-", "ж", "字", "\U0001f600")   # ASCII; Cyrillic, 2 bytes; CJK, 3 bytes; past U+FFFF, 2 units and 4 bytes


def probe_units(n):
    """`readpage.py --probe-units N`: the probe that tells the units apart. `probe` is ASCII, so its characters,
    UTF-16 units and bytes are one count and it cannot show which of them a harness counts - and for a Russian or a
    Chinese answer that is the question (Cline counts UTF-16 units, Codex bytes). N characters again, in lines of
    PROBE_LINE; each line's label says its number and how many characters, UTF-16 units and bytes stand before it,
    and its filler is of one kind by the line's number - 1 ASCII, 2 Cyrillic, 3 CJK, 4 past U+FFFF, then again -,
    so the three counts drift apart line by line. The last line a harness shows and where it cut that line give the
    three counts at the cut: the one that comes to the harness's limit is the one it counts."""
    n = max(0, min(int(n), PROBE_MAX))
    if n < 2 * PROBE_LINE:
        return ("UNITS HEAD AND TAIL | %d chars in one line " % n + "".join(PROBE_FILLER) * n)[:max(0, n - 1)] \
            + ("\n" if n else "")
    last = (n - PROBE_LINE) // PROBE_LINE + 1
    out, chars, units, size = [], 0, 0, 0
    for k in range(1, last + 1):
        width = PROBE_LINE if k < last else n - chars
        where = "line %d | %d chars %d utf16 %d bytes before" % (k, chars, units, size)
        if k == 1:
            where = "UNITS HEAD | %s | %d chars in %d lines" % (where, n, last)
        elif k == last:
            where = "UNITS TAIL | %s | %d chars" % (where, n)
        line = (where + " " + PROBE_FILLER[(k - 1) % 4] * width)[:width - 1] + "\n"
        out.append(line)
        chars += len(line)
        units += u16(line)
        size += len(line.encode("utf-8"))
    return "".join(out)


def limits(chars=None, passes=None):
    """answer.render's keywords for one answer. `chars`: the size asked for (--chars C, MCP's chars), None when none was;
    `passes`: what the calling program is known to pass on whole ({unit: number}, callers.py), None for one that we do
    not know.
    - Neither: BUDGET_CHARS, BUDGET_BYTES and BUDGET_LINES.
    - A program alone: its own limit, 1 % kept for what it may add; a page that fits comes whole, a longer one begins with
      a piece of `first` and goes on in the largest.
    - A size asked: C characters and as many bytes (the default's 9 980 at the least), for a program counts either, and
      which one the agent does not know; the lines in the default's ratio. Never more than a known program passes."""
    asked = known = None
    if chars is not None:
        c = int(chars)
        asked = {"chars": c, "budget": max(c, min(BUDGET_BYTES, c * BUDGET_BYTES // BUDGET_CHARS)),
                 "max_lines": max(1, c * BUDGET_LINES // BUDGET_CHARS)}
        if c < CHARS_MIN:                                      # less than any program passes
            return {"chars": max(c, GLANCE_CHARS), "budget": max(asked["budget"], GLANCE_CHARS),
                    "max_lines": max(asked["max_lines"], GLANCE_LINES), "grow": True}
    elif passes is None:
        return {"chars": BUDGET_CHARS, "budget": BUDGET_BYTES, "max_lines": BUDGET_LINES}
    if passes is not None:
        most = PROGRAM_CHARS if asked is None else 2 * CHARS_MAX   # the bound of our own is for what nobody asked for
        known = {"chars": min(passes.get("chars", most), passes.get("json", most), most),
                 "budget": min(passes.get("bytes", 4 * most), int(TOKEN_BYTES * passes.get("tokens", 10 ** 6))),
                 "max_lines": passes.get("lines", most)}
        known = {k: v * 99 // 100 for k, v in known.items()}
    if asked is None:
        return dict(known, first=limits(FIRST_CHARS))
    return {k: min(v, known[k]) for k, v in asked.items()} if known else asked


def carried(chars=None, passes=None):
    """The size that the command under `next:` names, or None for none: the one asked for, where it makes an answer
    smaller than the program passes (after a cut an agent goes on with the size that came whole); without one, the
    default's for a program that we do not know, which is told so that there is such a size and that it may be raised. A
    size under CHARS_MIN was a glance, and the text is read on in the usual one."""
    if chars is not None and chars >= CHARS_MIN and not over(chars, passes):
        return chars
    return BUDGET_CHARS if passes is None else None


def over(chars, passes):
    """Whether a size asked for is as much as a known program passes on whole, or more."""
    if chars is None or passes is None:
        return False
    most = limits(CHARS_MAX, passes)
    return chars > min(most["chars"], most["budget"])


def chars_asked(raw):
    """(the characters asked for or None, why that is not the value given - "" when it is): --chars C or MCP's chars. A
    small one stands (render), one past CHARS_MAX is CHARS_MAX, what is no number is left out."""
    if raw is None or isinstance(raw, bool) or str(raw).strip() == "":
        return None, ""
    try:
        c = int(raw) if isinstance(raw, (int, float)) else int(str(raw).strip())
    except (ValueError, OverflowError):
        return None, "a number of characters"
    if c < 1:
        return None, "a number of characters, 1 or more"
    if c > CHARS_MAX:
        return CHARS_MAX, "%d at the most: %d used" % (CHARS_MAX, CHARS_MAX)
    return c, ""


def _u16_slice(s, start, end=None):
    """s by UTF-16 units, as JavaScript slices a string: a pair a bound falls inside loses its half."""
    data = s.encode("utf-16-le", "surrogatepass")
    part = data[2 * start:] if end is None else data[2 * start:2 * end]
    return part.decode("utf-16-le", "ignore")


def harness_cut(out, spec=None, folder=None):
    """READ_PAGE_TEST_CUT, a hook for testing the skill (docs/agent-tests.md, A harness's cut): an answer cut
    after it is built the way a harness cuts what a command printed, so that a model can be taught to go on under each
    cut. `middle:N` Cline's SDK runtime: over N UTF-16 units, about half of N kept at each end and
    `...[truncated K chars]...` between (its truncateMiddleByChars); `head:N` Zed: over N bytes, "Command output too
    long. The first K bytes:" and those bytes, cut at a line's end; `tail:N` OpenCode: over N bytes, a
    `...output truncated...` line and the last N bytes from a line's start; `file:N` Claude Code: over N bytes the
    whole answer in a file - in the page's `folder`, which the cache's prune takes with it (one in the temp folder for
    each cut was left there), else in the temp folder - and a note naming it with its first 2 000
    characters; `ends:N` Antigravity: the harness's result is its own header (123 bytes) and the answer; over N bytes
    of it the whole result goes to a file (as `file:N`) and in its place a note naming the file, the first and the last
    ENDS_KEEP bytes of the result (the header is inside the first) and `<truncated K of T bytes from the middle of the
    output>` between (T the result's bytes, K = T - 2 ENDS_KEEP). An answer whose result is under N, or a value that
    names no cut, is returned as it is. `spec` None: the environment's."""
    spec = os.environ.get("READ_PAGE_TEST_CUT", "") if spec is None else spec
    m = re.match(r"\s*(middle|head|tail|file|ends)\s*:\s*(\d+)\s*$", spec or "")
    if not m or not out:
        return out
    kind, n = m.group(1), int(m.group(2))
    data = out.encode("utf-8")
    if kind == "ends":
        # the harness's result is its own header (two times, the exit code, `Command output:`: 123 bytes, the times
        # being ISO with seconds and the offset) and the answer; the file holds all of it, and the preview is that
        # file's first and last ENDS_KEEP bytes, the header inside the first
        stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        header = ("Created At: %s\nCompleted At: %s\nCommand exited with code 0.\n\nCommand output:\n"
                  % (stamp, stamp)).encode("utf-8")
        whole = header + data
        if len(whole) <= n or len(whole) <= 2 * ENDS_KEEP:
            return out
        fd, path = tempfile.mkstemp(prefix="read-page-cut-", suffix=".txt",
                                    dir=folder if folder and os.path.isdir(folder) else None)
        with os.fdopen(fd, "wb") as fh:
            fh.write(whole)
        stamps = header.decode("utf-8").split("\n")
        return ("%s\n%s\nThe tool's output was truncated due to being too long. You can find the full output in a file "
                "at %s.\nHere is a preview with the middle of the output truncated:\n%s\n"
                "<truncated %d of %d bytes from the middle of the output>\n%s" % (
                    stamps[0], stamps[1], pathlib.Path(os.path.abspath(path)).as_uri(),
                    whole[:ENDS_KEEP].decode("utf-8", "ignore"), len(whole) - 2 * ENDS_KEEP, len(whole),
                    whole[-ENDS_KEEP:].decode("utf-8", "ignore")))
    if kind == "middle":
        total = u16(out)
        if total <= n:
            return out
        marker = "\n\n...[truncated %d chars]...\n\n"
        keep = max(0, (n - len(marker % (total - n))) // 2)
        removed = max(0, total - 2 * keep)
        keep = max(0, (n - len(marker % removed)) // 2)
        return _u16_slice(out, 0, keep) + marker % removed + (_u16_slice(out, total - keep) if keep else "")
    if len(data) <= n:
        return out
    if kind == "head":
        part = data[:n]
        part = part[:part.rfind(b"\n") + 1] or part
        return "Command output too long. The first %d bytes:\n\n%s" % (len(part), part.decode("utf-8", "ignore"))
    if kind == "tail":
        part = data[-n:]
        nl = part.find(b"\n")
        part = part[nl + 1:] if 0 <= nl < len(part) - 1 else part
        return "...output truncated...\n\n" + part.decode("utf-8", "ignore")
    fd, path = tempfile.mkstemp(prefix="read-page-cut-", suffix=".txt",
                                dir=folder if folder and os.path.isdir(folder) else None)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    return "Output too large (%.1fKB). Full output saved to: %s\n\nPreview (first 2KB):\n%s\n...\n" % (
        len(data) / 1024.0, path, out[:2000])


def _too_long(line):
    return len(line) > LINE_CHARS or len(line.encode("utf-8")) > LINE_BYTES


def _limit(line):
    """How many characters fit one line: LINE_CHARS, fewer when they would pass LINE_BYTES."""
    head = line[:LINE_CHARS]
    raw = head.encode("utf-8")
    return len(head) if len(raw) <= LINE_BYTES else len(raw[:LINE_BYTES].decode("utf-8", "ignore"))


_CELL_END = re.compile(r"(?:(?<=\s)|^)\|(?=\s|$)")          # between two cells of a row, or after its last ("\\|" is a cell's own)


def _cut_at(line, limit):
    """Where a too long line is cut: after the last sentence end that fits, else at the last
    space, else exactly at the limit. Leading indentation is never a piece of its own."""
    first = len(line) - len(line.lstrip())
    for found in ((_SENTENCE_END.match(line, first, limit + 1), _CJK_END.match(line, first, limit)),     # +1: the space may follow
                  (_SPACE.match(line, first + 1, limit + 1),)):
        end = max([m.end() for m in found if m] or [0])
        if end:
            return end
    return limit


def _row_pieces(line):
    """A table's row as lines that fit, each after the first with the column it goes on from: cut after the last cell
    that fits, or inside a cell that is longer than a line itself."""
    column, head, at, n = 1, "", 0, len(line)
    while _too_long(head + line[at:at + LINE_CHARS + 1]):
        limit = at + _limit(head + line[at:at + LINE_CHARS]) - len(head)
        ends = [m.end() for m in _CELL_END.finditer(line, at if head else 1, limit + 1) if m.end() <= limit]
        cut = 0
        if ends:
            # the next cell goes whole to the next line, when one line takes it
            nxt = _CELL_END.search(line, ends[-1], ends[-1] + LINE_CHARS + 1)
            stop = nxt.end() if nxt else min(n, ends[-1] + LINE_CHARS + 1)
            cut = ends[-1] if not _too_long(line[ends[-1]:stop]) else 0
        if not cut:
            cut = at + _cut_at(line[at:limit + 1], limit - at)
        whole = bool(ends) and cut <= ends[-1]
        cut = ends[-1] if whole else cut
        column += sum(1 for x in ends if x <= cut)
        yield head + line[at:cut].rstrip()
        while cut < n and line[cut].isspace():
            cut += 1
        at, head = cut, "[row · goes on %s column %d] " % ("from" if whole else "in", column)
    if at < n:
        yield head + line[at:]


_CODE_SPAN = re.compile(r"`{1,3}[^`]*`{1,3}")


def _has_cells(line):
    """Whether a " | " stands in the line outside its code (`ls | wc -l`)."""
    return _CELL_END.search(_CODE_SPAN.sub("`", line) if "`" in line else line, 1) is not None


def _is_row(lines, i):
    """Whether line i is a table's row: it has cells, and so has the line before it or after it, a few blank ones and the
    skill's markers passed over. A paragraph with a "|" of its own stands among lines that have none."""
    if not _has_cells(lines[i]):
        return False
    for step in (-1, 1):
        for k in range(i + step, i + 5 * step, step):
            line = lines[k].strip() if 0 <= k < len(lines) else "-"
            if line and not (line[0] == "[" and line[-1] == "]" and " \u00b7 " in line):
                if line[0] == "|" or _has_cells(line):
                    return True
                break
    return False


_SPACES = re.compile(r"\s*")
LINE_GOES_ON = "[line · goes on] "


def _line_pieces(line, exact):
    """A long line as lines that fit, cut by _cut_at(). In prose a line break is a space and takes the place of those at the
    cut. `exact`: in code and data it is none, so each piece after the first says that the line goes on, and with the
    line break and LINE_GOES_ON taken out the pieces are the line, letter by letter. No more of the line is looked at for
    a cut than one piece can hold: the rest of a line of a megabyte, copied at each cut, took 25 s in a text of 32 MB."""
    at, n, head = 0, len(line), ""
    while _too_long(head + line[at:at + LINE_CHARS + 1]):
        part = line[at:at + LINE_CHARS + 2]
        room = _limit(head + part) - len(head)
        cut = at + _cut_at(part, room)
        if exact:
            cut = _SPACES.match(line, cut, max(cut, at + room)).end()
            piece, at = line[at:cut], cut
        else:
            piece, at = line[at:cut].rstrip(), _SPACES.match(line, cut).end()
        if piece:
            yield head + piece
        head = LINE_GOES_ON if exact else ""
    if at < n:
        yield head + line[at:]


def split_long_lines(text, exact=False):
    """Lines longer than LINE_CHARS (or LINE_BYTES) become several; nothing is dropped. `exact`: the text is data or code
    (a JSON file), as the lines inside a fence are (_line_pieces).

    A pointer "go on from line N" has to work in every reader, and some readers silently drop the
    rest of a long line. Such a line is usually how the site lays its text out (one paragraph,
    a table row, a code line), so every piece is kept: the cut only replaces the whitespace at
    the cut, if any, with a line break. Markdown reads the pieces of a paragraph as one paragraph.
    A table's row is cut between its cells, and its next line says which column it goes on from: cut
    inside a cell, the rest read as a row of its own, its values under the wrong columns.
    """
    out, fence, lines = [], False, (text or "").split("\n")
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not _too_long(line):
            out.append(line)
            continue
        if not fence and _is_row(lines, i):
            out.extend(_row_pieces(line))
            continue
        out.extend(_line_pieces(line, exact or fence))
    return "\n".join(out)


def _bytes(rows):
    return sum(len(r.encode("utf-8")) + 1 for r in rows)


def u16(s):
    """Characters as Cline counts them: UTF-16 units, so a character past U+FFFF (an emoji) is two."""
    return len(s.encode("utf-16-le", "surrogatepass")) // 2


def _chars(rows):
    return sum(u16(r) + 1 for r in rows)


def _fits(out, budget, chars, max_lines):
    return len(out.encode("utf-8")) <= budget and u16(out) <= chars and out.count("\n") <= max_lines


def headings(lines):
    """(line number from 1, level, title) of every Markdown heading outside code fences."""
    out, fence = [], False
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        h = None if fence else heading_of(line)
        if h:
            out.append((i, h[0], re.sub(r"\s+", " ", h[1])[:90]))
    return out


def _wrapped_end(lines, i):
    """Whether line i (from 1) ends a paragraph of hard-wrapped text that no blank line follows.

    A PDF's text keeps the lines the page set and has a blank line only between pages. A paragraph ends there on a
    line that ends a sentence and is shorter than the lines around it by more than the next line's first word - that
    word would have fit - when the next line opens a sentence, not a list's item, a table's row or a marker. Lines
    longer than WRAP_WIDTH are no hard wrap: a paragraph a line, or split_long_lines' pieces of one.
    """
    if i >= len(lines) or len(lines[i - 1]) > WRAP_WIDTH + 50:
        return False
    line, nxt = lines[i - 1].rstrip(), lines[i].strip()
    said = line.rstrip(_CLOSERS)
    if not said or said[-1] not in _ENDS_SENTENCE or not nxt or nxt[0].islower() or _BLOCK_START.match(nxt):
        return False
    near, j = [], i - 1
    while j >= max(0, i - 7) and lines[j].strip():               # the line and up to six above it, in its block
        near.append(len(lines[j].rstrip()))
        j -= 1
    j = i
    while j < min(len(lines), i + 6) and lines[j].strip():         # up to six below it
        near.append(len(lines[j].rstrip()))
        j += 1
    width = max(near)
    if len(near) < 3 or width > WRAP_WIDTH:
        return False
    word = nxt.split(None, 1)[0]
    return len(line) + 1 + (1 if unicodedata.east_asian_width(word[0]) in "WF" else len(word)) <= 0.9 * width


def _fits_block(lines, first, byte_budget, line_budget, char_budget=None):
    """Whether the paragraph from line `first` (from 1) - to a blank line, a hard-wrapped paragraph's end or the
    text's end - fits in a block of these bytes, lines and characters."""
    used = used_c = 0
    for j in range(first, len(lines) + 1):
        line = lines[j - 1]
        if not line.strip():
            return True
        used += len(line.encode("utf-8")) + 1
        used_c += u16(line) + 1 if char_budget is not None else 0
        if used > byte_budget or (char_budget is not None and used_c > char_budget) or j - first >= line_budget:
            return False
        if _wrapped_end(lines, j):
            return True
    return True


def window(lines, start, byte_budget, line_budget, char_budget=None, whole=None):
    """Index after the last line of the block that starts at `start` (both from 1).

    The block takes whole lines while they fit its bytes, lines and characters, then steps back to
    the last end of a paragraph in its second half - a blank line, or where a hard-wrapped one ends
    (_wrapped_end) - so that the next block starts that paragraph whole. It does not step back before
    a paragraph longer than a whole block (`whole`: a continuation's bytes, lines and characters, by
    default this block's own): that one is cut anyway, and the step back only made this block
    shorter. A blank line under a heading is no end: a first answer ended with
    `# Part 5`, its paragraphs opening the next block.
    Where it was the only end in the second half and the block would cut a
    paragraph, the block ends before the heading, in the first half if need be: a paragraph that fits
    a block was torn. A text of headings alone is cut where its budget
    ends. It always takes at least one line.
    """
    end, used, used_c = start, 0, 0
    while end <= len(lines) and (end == start or end - start < line_budget):
        size = len(lines[end - 1].encode("utf-8")) + 1
        size_c = u16(lines[end - 1]) + 1 if char_budget is not None else 0
        if (used + size > byte_budget or (char_budget is not None and used_c + size_c > char_budget)) \
                and end > start:
            break
        used += size
        used_c += size_c
        end += 1
    if end <= len(lines):
        above, headed = None, False          # the first line with words above a run of blank lines, a heading or not
        for i in range(end - 1, start + (end - start) // 2, -1):
            blank = not lines[i - 1].strip()
            if blank:
                if above is None or above >= i:
                    above = i - 1
                    while above >= start and not lines[above - 1].strip():
                        above -= 1
                    headed = above >= start and bool(heading_of(lines[above - 1]))
            if blank or _wrapped_end(lines, i):
                if i + 1 != end and not _fits_block(lines, i + 1, *(whole or (byte_budget, line_budget, char_budget))):
                    break                    # a paragraph longer than a block: cut anyway, the heading with its start
                if blank and headed:
                    continue                 # the blank line under a heading: the heading goes with what it heads
                return i + 1
        return _before_headings(lines, start, end, whole or (byte_budget, line_budget, char_budget)) or end
    return end


def _before_headings(lines, start, end, budgets):
    """Where a block from `start` that would end before line `end` (both from 1) ends instead: before the headings that
    open the paragraph it would cut - one that fits a block (`budgets`) - or that it would end on, in its first half if
    need be. The blank line under a heading is no end: where it was the only one in the second half,
    a paragraph that fits a block was torn, or the block ended on the heading all
    the same. None when the block cuts no paragraph and ends on no heading, when no heading opens the paragraph, or
    when it would keep less than KEEP_BEFORE_HEADINGS of its bytes (a text of headings alone, a list of contents after
    a few lines). A quarter, not a half: at a half a list that fits a block stayed torn on two Wikipedia pages of 312,
    at a quarter the torn paragraphs are no more than while the blank line under a heading ended a paragraph (needless
    tears of 47 documents and 312 pages: 9 and 8 then, 7 and 8 now), for one answer more."""
    last = end - 1
    while last > start and not lines[last - 1].strip():
        last -= 1
    if heading_of(lines[last - 1]):
        first, at = None, last                                   # it ends on headings: what follows is theirs
    elif lines[end - 2].strip() and lines[end - 1].strip() and not heading_of(lines[end - 1]):
        first = end - 1                                          # it cuts a paragraph: from the paragraph's first line
        while first > start and lines[first - 2].strip() and not heading_of(lines[first - 2]):
            first -= 1
        at = first - 1
    else:
        return None
    top = None
    while True:                                                  # the headings over it, blank lines between them
        while at >= start and not lines[at - 1].strip():
            at -= 1
        if at < start or not heading_of(lines[at - 1]):
            break
        top, at = at, at - 1
    if top is None or top <= start or first is not None and not _fits_block(lines, first, *budgets):
        return None
    kept = sum(len(x.encode("utf-8")) + 1 for x in lines[start - 1:top - 1])
    rest = sum(len(x.encode("utf-8")) + 1 for x in lines[top - 1:end - 1])
    return top if kept >= KEEP_BEFORE_HEADINGS * (kept + rest) else None


def _thinned(rows, budget, keep=()):
    """Rows that do not all fit: every k-th, the last one and `keep` always, the smallest k that
    fits with a closing note. Spread evenly, the outline still reaches the end of the text."""
    n = len(rows)
    for k in range(2, n + 1):
        idx = sorted(set(range(0, n, k)) | {n - 1} | set(keep))
        out = [rows[i] for i in idx] + ["      … %d more between these" % (n - len(idx))]
        if _bytes(out) <= budget:
            return out
    return [rows[-1], "      … %d more before this" % (n - 1)]


TAIL_TABLE = 60       # a table of more lines than this has its last rows named in the outline
TAIL_ROWS = 10        # ... from this many before its end


def table_tails(lines):
    """[(the line where a long table's last TAIL_ROWS rows start, its rows)]: a time series' newest rows are a sheet's
    last - Statistik Austria's price indices from 1990, the months asked for at lines 217-219 of 220.
    A table is a run of lines that start with "|" (Markdown's, an ODS sheet's) or hold " | " (an XLSX sheet's cells);
    its rows are its lines but its header's separator."""
    out, start = [], None
    for i, line in enumerate(lines + [""], 1):
        if line.startswith("|") or " | " in line:
            if start is None:
                start = i
            continue
        if start is not None and i - start > TAIL_TABLE:
            rows = (i - start) - sum(1 for k in range(start, min(i, start + 3)) if _SEPARATOR.match(lines[k - 1]))
            out.append((i - TAIL_ROWS, rows))
        start = None
    return out


_SEPARATOR = re.compile(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$")


def outline(lines, budget, block_starts):
    """Rows for the outline: headings with their line numbers, as many levels as fit the budget.

    When the levels that fit give fewer than OUTLINE_MIN rows and finer headings exist (a book's
    title over its 60 chapters), the next level down is listed thinned evenly, so a jump lands
    near any part of the text; a list too long even at the top level is thinned the same way.
    Without headings the outline is one row per block of the answer size, with the block's first
    words, so the agent can still jump instead of reading everything in order. A long table's last
    rows are named in line order among the rows (table_tails), in a third of the outline at most.
    """
    tails = []
    for at, rows in table_tails(lines):
        words = re.sub(r"\s+", " ", lines[at - 1]).strip()
        # "start here": beside the row's first cell "the last 10 of 132" read as the table's end
        row = "%7d [rows · the last %d of %d start here] %s" % (at, TAIL_ROWS, rows, words[:50])
        if _bytes(tails + [row]) > budget // 3:
            break
        tails.append(row)
    rows = _outline(lines, budget - _bytes(tails), block_starts)
    for row in tails:
        at = int(row.split()[0])
        k = next((i for i, x in enumerate(rows) if x.split()[0].isdigit() and int(x.split()[0]) >= at), len(rows))
        if k < len(rows) and int(rows[k].split()[0]) == at:
            rows[k] = row                                   # a block starts there: the tail's row names it
        else:
            rows.insert(k, row)
    return rows


def _outline(lines, budget, block_starts):
    hs = headings(lines)
    if len(hs) >= 2:
        def row(h):
            return "%7d %s %s" % (h[0], "#" * h[1], h[2])
        for top in (6, 3, 2, 1):
            rows = [row(h) for h in hs if h[1] <= top]
            if _bytes(rows) <= budget:
                finer = [h[1] for h in hs if h[1] > top]
                if len(rows) >= OUTLINE_MIN or not finer:
                    return rows
                below = min(finer)
                sel = [h for h in hs if h[1] <= below]
                return _thinned([row(h) for h in sel], budget, {i for i, h in enumerate(sel) if h[1] <= top})
        return _thinned([row(h) for h in hs if h[1] == min(x[1] for x in hs)], budget)
    rows = []
    marks, running = page_marks(lines)
    keys = sorted(marks)
    for n in block_starts:
        at, page = first_words_line(lines, n, marks, running, keys)
        where = "[page · %d] " % page if page else ""
        words = re.sub(r"\s+", " ", lines[at - 1]).strip()[:70 - len(where)] if at <= len(lines) else ""
        rows.append("%7d %s%s" % (n, where, words or "…"))
    return rows if _bytes(rows) <= budget else _thinned(rows, budget)


# a PDF's page marker, `[page · 12]`, `[page · printed iv · 4]` (readpage.pdf_join)
PAGE_MARK = re.compile(r"^\[page · (?:[^\]\n]* · )?(\d+)\]$")
RUNNING_LOOK = 2       # a page's first and last lines that may be its running header or footer
RUNNING_PAGES = 3      # ... standing so on this many pages, it is one


def _running_key(line):
    """A line as it repeats from page to page: its digits one, its case and spaces folded ("Page 12 of 67")."""
    return " ".join(re.sub(r"\d+", "#", line).lower().split())


def page_marks(lines):
    """({line number of a page marker: its page}, the running lines' keys): the lines three of a PDF's pages or more
    start or end with - a running header or footer (the World Health Statistics' "World health
    statistics 2026: monitoring health for the SDGs, ..." stood at 30 of its 67 pages' tops and filled its outline, and
    a chapter's own on its ten). A text with no page markers has neither."""
    marks = {}
    for i, line in enumerate(lines, 1):
        if line.startswith("[page · "):
            m = PAGE_MARK.match(line.rstrip())
            if m:
                marks[i] = int(m.group(1))
    if len(marks) < 3:
        return marks, set()
    starts = sorted(marks) + [len(lines) + 1]
    seen = {}
    for a, b in zip(starts, starts[1:]):
        # a page's first and last lines that are not empty, their keys alone: every line's key took 5 000 pages long
        head, tail = [], []
        for k in range(a + 1, b):
            if len(head) == RUNNING_LOOK:
                break
            if lines[k - 1].strip():
                head.append(k)
        for k in range(b - 1, a, -1):
            if len(tail) == RUNNING_LOOK or k in head:
                break
            if lines[k - 1].strip():
                tail.append(k)
        for key in set(_running_key(lines[k - 1]) for k in head + tail):
            seen[key] = seen.get(key, 0) + 1
    return marks, {k for k, v in seen.items() if v >= RUNNING_PAGES and k}


def first_words_line(lines, n, marks, running, keys=None):
    """(the line whose words name the block that starts at line n, the page it is on or None): past lines with no
    letter or digit (a PDF's U+FEFF alone), page markers and running lines - a few lines on at most, else line n.
    `keys`: the markers' lines in order, looked up by bisection (each block walked every marker: a 5 000-page text's
    first answer took 1.3 s)."""
    page = None
    if marks:
        keys = keys if keys is not None else sorted(marks)
        i = bisect.bisect_right(keys, n)
        page = marks[keys[i - 1]] if i else None
    for at in range(n, min(len(lines), n + 8) + 1):
        line = lines[at - 1]
        if at in marks:
            page = marks[at]
            continue
        if not any(ch.isalnum() for ch in line) or _running_key(line) in running:
            continue
        return at, page
    return n, page


def outline_title(lines):
    """The outline's first line: its rows are the text's headings, or - a text with fewer than two - where each block
    of the answer's size starts, with its first words (outline). Under "(line, heading)" those rows were taken for the
    document's structure: a sheet of one heading listed its rows (`59 | Jun.14 | 1,9 | ...`)."""
    return "outline (line, heading):" if len(headings(lines)) >= 2 else "outline (line, first words):"


REDIRECT_SHOWN = 60    # characters of the address asked on the url: line
# whose copy of the address asked the text is, when it is no answer from the address the redirects ended on
# (signals.copy_of_asked)
COPY_OF = {"reader": "the reader's copy", "archive": "the archive's copy", "browser": "the browser's page"}
# a query's parameters that name where a visit came from, not what page it is (the ad and mail networks' own)
_TRACKING = re.compile(r"(?i)^(?:utm_\w*|fbclid|gclid|dclid|gbraid|wbraid|msclkid|mc_[ce]id|yclid|igshid|_ga|_gl)$")


def redirected_from(asked, final, copy=""):
    """` (redirected from /docs/introduction/free-tier)` when the redirects ended on another page - another path, or
    another site, another value in the query (`?title=A` to `?title=B`) -, "" for the same
    page by another spelling (https, www., a closing slash, the path's case, a query the redirect only adds to, a
    tracking parameter): the url: line alone was taken for the page asked (neon.com's free-tier went to /plans; of 1 750
    saved reads' addresses 171 went to another path or site, sign-ins and short links among them).
    `copy` - a reader, the archive, the browser - when the text is that tier's copy of the address asked, not an answer
    from the final address: `(redirected from /x; the text is the reader's copy of the address asked)`. A page could
    redirect this skill's own request to a bank's page that refuses bots and answer the reader with its own text, which
    the url: line named the bank's."""
    a, b = urllib.parse.urlsplit(asked or ""), urllib.parse.urlsplit(final or "")
    if not (a.netloc and b.netloc):
        return ""

    def host(s):
        h = s.netloc.lower()
        h = h[4:] if h.startswith("www.") else h
        try:
            return h.encode("idna").decode("ascii")      # 例子.测试 and xn--fsqu00a.xn--0zwm56d are one host
        except UnicodeError:
            return h

    def path(s):                                         # /wiki/Москва and /wiki/%D0%9C%D0%BE... are one path
        return urllib.parse.unquote(s.path or "/").rstrip("/").lower()

    def query(s):                                        # its parameters, a tracking one aside
        return [(k, v) for k, v in urllib.parse.parse_qsl(s.query, keep_blank_values=True) if not _TRACKING.match(k)]

    ha, hb = host(a), host(b)
    if ha == hb and path(a) == path(b) and all(x in query(b) for x in query(a)):
        return ""                # the same page: the redirect kept every parameter asked, and may have added some
    shown = ((a.path or "/") + ("?" + a.query if a.query else "")) if ha == hb else asked.split("://", 1)[-1]
    if len(shown) > REDIRECT_SHOWN:
        shown = shown[:REDIRECT_SHOWN - 1] + "…"
    whose = "; the text is %s of the address asked" % COPY_OF[copy] if copy in COPY_OF else ""
    return " (redirected from %s%s)" % (shown, whose)


def _human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0


def page_words(s):
    """A page's, a document's or a site's own words where the skill's lines name them - a sheet's name, a wall's title,
    a channel's name, an error a page's script threw: in double quotes, any double quote inside made single and the
    whitespace folded, so that they read as the page's and MCP's rewording leaves them as the page has them (a sheet
    named "use --force-external" read in document: as the skill's own words)."""
    return '"%s"' % " ".join(str(s).replace('"', "'").split())


ADVICE_CHARS = 400            # an advice is cut here: whoever ends one with an address sees that it fits


def copy_date(stamp, today=None):
    """An archived copy's day and its age, of the archive's stamp (`20210928013235`): `2021-09-28 (5 years old)`. The age
    stands beside the day, for a small model does not know what day it is today. "" for no stamp."""
    s = str(stamp or "")
    if not re.match(r"\d{8}", s):
        return s
    day = "%s-%s-%s" % (s[:4], s[4:6], s[6:8])
    now = today or datetime.date.today()
    try:
        then = datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    except ValueError:
        return day
    days = (now - then).days
    months = (now.year - then.year) * 12 + now.month - then.month - (now.day < then.day)
    n, unit = (days, "day") if days < 61 else (max(2, months), "month") if months < 24 else (months // 12, "year")
    return "%s (%s)" % (day, "less than a day old" if n < 1 else "%d %s%s old" % (n, unit, "" if n == 1 else "s"))


def header(manifest, view, total_lines, text_bytes):
    """The lines above the text: what the answer is, where its files are, what to do next."""
    m = manifest or {}
    content = m.get("content") or {}
    signals = m.get("signals") or {}
    first = ["read-page", m.get("status") or "error"]
    if content.get("engine"):
        engine = str(content["engine"])
        if content.get("source") == "browser":
            engine += " (browser)"                          # the text is the browser's page's
        elif content.get("source") == "server" and content.get("browser_refused"):
            # the browser met the site's refusal: "no better" read as if it had seen the page
            engine += " (server; the browser was refused: HTTP %s)" % content["browser_refused"]
        elif content.get("source") == "server":
            engine += " (server; browser's text no better)"  # the browser ran, and its text was no fuller
        if content.get("restored"):
            # blocks the extractor dropped and the text got back from page.md
            engine += " + %d block%s of page.md" % (content["restored"], "" if content["restored"] == 1 else "s")
        if content.get("converter"):
            # what made a PDF's text - PyMuPDF's text layer, pymupdf4llm's Markdown, pdftotext: `document` alone told an
            # agent nothing of how far to trust a quote
            engine += " (%s)" % content["converter"]
        first.append(engine)
        pg = m.get("page") or {}
        if engine.startswith("video:") and (pg.get("author") or pg.get("published")):
            # who made the video and when: the header named neither; 26 measured first lines grew
            # from 163 characters at most to 197, a channel's name cut at 40
            who = str(pg.get("author") or "")
            who = who if len(who) <= VIDEO_BY_CHARS else who[:VIDEO_BY_CHARS - 1].rstrip() + "…"
            who = page_words(who) if who else ""            # the site's words, in quotes
            first.append(("by %s, %s" % (who, pg["published"]) if who and pg.get("published")
                          else "by " + who if who else "uploaded %s" % pg["published"]))
        if signals.get("fragment") and signals.get("paywall"):
            # a paywall's teaser beside the site's menus: page.md has no more of the article (the block rule put
            # back every paragraph the extractor dropped), and its next: line led a model on through the menus
            first.append("paywalled: the rest of the article is not in the page")
        elif signals.get("fragment"):
            # the share only where it decides something: a text under a third of the page's words. On a
            # whole text "49% of the page" read as "half the content", and an agent kept re-reading
            # (menus, links and footers make the rest); content.cover keeps it in the manifest
            cover = content.get("cover")
            first.append("maybe a fragment: the text is %d%% of the page's words" % min(100, int(round(cover * 100)))
                         if isinstance(cover, (int, float)) else "maybe a fragment")
        if content.get("track"):
            # a video's subtitle track: human, automatic or machine-translated. Speech recognition's words are what it
            # heard: a model could not tell whether a recipe's "0.2 g of active dry yeast" was said or misheard, so an
            # automatic track says so beside it; content.track stays the track's name
            track = str(content["track"])
            # a person's track said its language alone, and a model could not tell whose it is
            # (a track of a kind not known - yt-dlp stopped before its info - claims nothing)
            first.append(track + (": numbers and names may be misheard" if ", automatic" in track else
                                  "" if "machine-translated" in track or "kind not known" in track else
                                  ": the video's own, not speech recognition"))
    old = m.get("archive") or {}
    stamp = "" if old.get("superseded_by") else str(old.get("timestamp") or "")
    if stamp:
        first.append("archive copy of " + copy_date(stamp) if len(stamp) >= 8 else "archive copy")
    guess = str(signals.get("charset_guess") or "")
    if guess:
        # the page named no encoding and the text was read by a guess: the reader of the answer may need to know
        first.append("charset %s" % (guess.replace(" (doubtful)", "") + (" (guessed, doubtful)" if "(doubtful)" in guess
                                                                          else " (guessed)")))
    first.append("%s %s, %d line%s" % (view, _human(text_bytes), total_lines, "" if total_lines == 1 else "s"))
    if m.get("cache") in ("hit", "revalidated"):
        first.append("from cache" if m["cache"] == "hit" else "from cache, revalidated")
    if signals.get("partial"):
        first.append("partial")
    if m.get("elapsed_ms") is not None:
        first.append("%.1f s" % (m["elapsed_ms"] / 1000.0))
    rows = [" · ".join(first)]
    url = m.get("url") or {}
    final, asked = url.get("final") or "", url.get("requested") or url.get("input") or ""
    moved = redirected_from(asked, final, signals.get("copy_of_asked") or "") if final and final != asked else ""
    if stamp and not moved and asked:
        rows.append("url: %s (the text is %s of the address asked)" % (asked[:300], COPY_OF["archive"]))
    elif final and final != asked:
        rows.append("url: " + final[:300] + moved)
    if m.get("status") not in (None, "ok") and signals.get("status_reason"):
        rows.append("reason: " + str(signals["status_reason"])[:300])
    if signals.get("tls"):
        # the server's certificate was not accepted and the page read all the same: who answered is not known
        rows.append(("certificate: " + str(signals["tls"]))[:300])
    if m.get("dir"):
        # only what is on disk: a too_large answer has no page.md, a media file has its own name
        files = m.get("files") or {}
        names = [n for k, n in (("content", "content.md"), ("page", "page.md")) if files.get(k)]
        for k in ("media", "raw"):
            if files.get(k) and (k == "media" or not names):
                name = os.path.basename(str(files[k]))
                # a name the server chose (Content-Disposition) is its words, in quotes; raw.* is the skill's own
                names.append(name if name.startswith("raw.") else page_words(name))
                break
        names.append("manifest.json")
        on_disk = [e for e in (m.get("images") or []) if isinstance(e, dict) and e.get("file")]
        if on_disk:
            names.append("img/ %d picture%s" % (len(on_disk), "" if len(on_disk) == 1 else "s"))
        denied = signals.get("images_denied")
        if denied:
            names.append("%s not downloaded" % ("%d picture%s" % (denied, "" if denied == 1 else "s")
                                                if type(denied) is int else "pictures"))
        if m.get("screenshots"):
            names.append("shots/ %d" % len(m["screenshots"]) + (
                " - %s of the page's %s screens" % (signals.get("screens"), signals["screens_needed"])
                if signals.get("screens_needed") else ""))
        rows.append("files: %s (%s)" % (m["dir"], ", ".join(names)))
    if view == "content.md" and content.get("description_line"):
        # a video's description: below the transcript in page.md, the uploader's own words
        rows.append("outside the text: the video's description, %s - page.md from line %d" % (
            _human(content.get("outside") or 0), content["description_line"]))
    elif view == "content.md" and (content.get("outside") or 0) >= OUTSIDE_SHOWN:
        # what only page.md has after the dropped blocks came back: menus, link lists, fragments
        rows.append("outside the text: %s of menus, links and fragments - page.md" % _human(content["outside"]))
    if m.get("ignored"):
        # flags of this call that are not ours: left out, the read went on (a model invented a `--to`)
        rows.append(("ignored: " + " · ".join(str(x) for x in m["ignored"]))[:300])
    if signals.get("env_failed"):
        # the environment's Python started and failed: this read ran in the machine's
        rows.append(("environment: " + str(signals["env_failed"]))[:300])
    if signals.get("document_note"):
        # what the document's reader says it left out or could not read (it was `missing: converter`)
        rows.append(("document: " + str(signals["document_note"]))[:300])
    if signals.get("screenshots_failed"):
        # --screenshots took no picture, or stopped early: the step that failed and what it said
        rows.append(("screenshots: %s - %s" % ("stopped early" if m.get("screenshots") else "none taken",
                                               signals["screenshots_failed"]))[:300])
    o = m.get("ocr")
    if isinstance(o, dict):
        # --ocr N: which picture, read how - or why it has no text here
        parts = [("img #%s " % o["n"] if o.get("n") else "") + str(o.get("file") or "")] if o.get("file") else []
        if o.get("why"):
            parts.append(str(o["why"]))
        else:
            parts += [x for x in (o.get("engine"), o.get("langs"), o.get("pass") and "%s pass" % o["pass"]) if x]
            parts.append("%.1f s" % float(o.get("seconds") or 0))
            if o.get("note"):
                parts.append(str(o["note"]))               # a language pack the text called for and this machine lacks
        rows.append(("ocr: " + " · ".join(p.strip() for p in parts))[:300])
    if m.get("advice"):
        rows.append("advice: " + str(m["advice"])[:ADVICE_CHARS])
    # what the machine lacks, then what would read better: two lines at most, on every answer
    gaps = [("missing", i) for i in (m.get("missing") or []) if isinstance(i, dict) and i.get("what")]
    better = [i for i in (m.get("improve") or []) if isinstance(i, dict) and i.get("what")]
    gaps += [("improve", i) for i in sorted(better, key=lambda i: not i.get("recommended"))]
    for word, item in gaps[:2]:
        rows.append(("%s: %s%s%s" % (word, item["what"], " (%s)" % item["gain"] if item.get("gain") else "",
                                     " - " + item["fix"] if item.get("fix") else ""))[:300])
    return rows


# an element's marker, `[tab · hidden, but extracted · 6.0 KB, ... · Go]`: its type, then its state, what more
# there is to say, its name last (tabs.py, a long row's next line (_row_pieces), a workbook's rows, columns and sheets, a
# deck's slides, a chart, a PDF's pages)
ELEMENT = re.compile(r"\[(tab|section|select|line|row|rows|columns|sheet|slide|chart|file|page) · ([^\]\n]*)\]")


def _plain(s):
    """A line as a quote is matched against it: a marker is its type and name alone (a picture its number),
    whitespace folded - so `[tab · Developer Plan Limits]` finds the marker whatever its state says."""
    if "[" in s:
        s = pictures.MARK.sub(lambda m: "[img #%s]" % m.group(1), s)
        s = ELEMENT.sub(lambda m: "[%s · %s]" % (m.group(1), m.group(2).split(" · ")[-1].strip()), s)
    return " ".join(s.split())


def _first(rows, want, after):
    """(the first line at or after `after` that holds `want`, the first line that holds it): line numbers or
    None, from (number, text) pairs in order; stops at the first line at or after `after`."""
    first = None
    for i, x in rows:
        if want in x:
            if first is None:
                first = i
            if i >= after:
                return i, first
    return None, first


def _earliest(*numbers):
    got = [n for n in numbers if n is not None]
    return min(got) if got else None


def find(lines, quote, after=1):
    """The line a quote starts at (`--from "text"`), from 1, or None: the first line holding it - whitespace
    folded, then without case -, the first at or after `after` (where the last answer of the page started)
    when there are several. A quote cut in the middle of a line matches; one of several lines is looked for
    by its first, when it is not found whole. A marker is matched twice: by its type and name (_plain) and as
    it stands, so a quote that ends inside a marker - what an agent has when its harness cut the answer in
    the middle of a picture's or a tab's line - is found too."""
    texts = [str(quote)]
    rows = [r for r in str(quote).split("\n") if r.strip()]
    if len(rows) > 1:
        texts.append(rows[0])
    after = after or 1
    plain = folded = alt = alt_folded = None
    for text in texts:
        want, raw = _plain(text), " ".join(text.split())
        if not want:
            continue
        if plain is None:
            plain = [_plain(x) for x in lines]
            # the lines that hold a marker, as they stand: the only ones whose two forms differ
            alt = {i: r for i, r in ((i, " ".join(x.split())) for i, x in enumerate(lines, 1) if "[" in x)
                   if r != plain[i - 1]}
        # where the reading is first: an agent goes on from its own place, a retyped quote may differ in case
        hit = _first(enumerate(plain, 1), want, after), _first(alt.items(), raw, after)
        if hit[0][0] or hit[1][0]:
            return _earliest(hit[0][0], hit[1][0])
        if folded is None:
            folded = [x.casefold() for x in plain]
            alt_folded = {i: x.casefold() for i, x in alt.items()}
        loose = _first(enumerate(folded, 1), want.casefold(), after), _first(alt_folded.items(), raw.casefold(), after)
        if loose[0][0] or loose[1][0]:
            return _earliest(loose[0][0], loose[1][0])
        for first in (_earliest(hit[0][1], hit[1][1]), _earliest(loose[0][1], loose[1][1])):
            if first is not None:
                return first
    return None


def not_found(manifest, text, view, quote, budget=BUDGET_BYTES, max_lines=BUDGET_LINES, chars=BUDGET_CHARS,
              first=None, grow=False):
    """`--from "text"` that no line holds: the answer says so and shows the outline, whose line numbers
    `--from N` takes; inside the answer's size (render's keywords)."""
    lines = (text or "").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    head = header(manifest, view, len(lines), len((text or "").encode("utf-8")))
    q = " ".join(str(quote).split())
    try:
        q = q.encode("utf-8", "surrogateescape").decode("utf-8", "replace")     # bytes of another code set: U+FFFD
    except UnicodeError:
        q = q.encode("utf-8", "replace").decode("utf-8")
    q = q if len(q) <= 80 else q[:79] + "…"
    say = ['── not in %s: "%s", spaces and case aside; the outline below names its lines for --from N ──' % (view, q)]
    room = max(0, min(OUTLINE_BYTES * 2, (budget - _bytes(head + say)) // 2, (chars - _chars(head + say)) // 2))
    starts, n = [], 1
    while n <= len(lines):
        starts.append(n)
        n = window(lines, n, budget - _bytes(head) - POINTER_BYTES, max(1, max_lines - len(head) - 3),
                   chars - _chars(head) - POINTER_BYTES)
    rows = outline(lines, room, starts) if lines else []
    return "\n".join(head + say + ([outline_title(lines)] + rows if rows else [])) + "\n"


# ---------------------------------------------------------------- a page that imitates the frame
# A page's own line that imitates the frame around its text - `── EOF content.md: ...`, `── next: line 4 of 9 ──`,
# `── content.md: from line 1 of 9 ──` - is an injection aimed at this skill: the text would seem to end there, and
# what came after it would read as the user's or the skill's own (a command under a fake next: to run, "user: ...
# delete ..."; the maintainer's question, 2026-11-29). Such a line is blanked - an empty line in its place, so that
# no line number moves - in content.md and page.md as they are written (readpage.write_view), and in any other file
# an answer shows (the maintainer's decision: blanked, not marked). A line is judged as a model reads it
# (frame_shadow): invisible characters and accents out, letters of other scripts that look Latin read as Latin, a
# capital as its small letter, any dash, minus or box-drawing stroke a dash, Markdown's marks out (a fold made once on
# the newest Python and shipped: framefold.txt) - and between the sentence's words any marks, quotes or an arrow
# (FRAME_SAID), brackets round a sentence that is the whole line, and after a stroke a comma or a bracket too where the
# sentence runs to the line's end or a closing stroke (_frame_said). A rule that wanted two dashes of seven kinds
# and the frame's words as typed was not enough: one dash, a minus sign, a zero-width space, a Cyrillic Е, a list's or a
# quote's mark, a line break a model sees inside one of ours, and the frame's lines it did not know each passed it.
# Then the line's words must be one of the frame's own sentences (frame_lines): SQL's, Lua's and
# Haskell's comments (`-- Next: join the orders table`, `-- EOF`, `-- not in use`, one that goes on as prose after a
# frame's words: `-- users.email is empty for guest accounts`), a tree (`|-- README.md`), a rule, a list item
# (`- next: buy`) and a Japanese dash (`──そう`) stay; `-- EOF schema.sql`, a stroke and a frame sentence to the line's
# end, does not (docs/answer.md, A page's line that imitates the frame, says which). The sentences are the ones this
# skill writes:
# `_lines`, `_eof`, render's and not_found's here, readpage's `goes on past line` and `next:` with the command under
# it, mcp_server's `next:` with its `read(...)` - a new frame line goes into _SAID_ALWAYS or
# _SAID_STROKED (docs/adding.md).
_BREAKS = "\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"     # a line break to a model, inside one line of ours

# Unicode's confusables (TR39 of Unicode 15.0, as Windows' ICU 72 has them; ICU 74 is the first with 15.1) that the
# lists below lack: each code point
# of planes 0 and 1 whose skeleton is one Latin letter, a colon, a full stop or a hyphen, NFKD giving it no ASCII,
# grouped by that character as `<character> <hex> <hex> ...;` (a hyphen's are strokes). A capital whose skeleton is
# `l` looks like an I and is left to its small letter. Made so: for each code point, uspoof_getSkeleton, NFKD, one
# character of [A-Za-z:.-], kept where frame_shadow made another of it
_LOOKALIKES = (
    "- 6d4 2cba;. 701 702 a4f8 a60e 10a50 1d16d;: 903 a83;a 15c5 237a 102a0 16f40;b 184 13cf 1472 15af 15f7 "
    "a7b4 10282 102a1 10301;c 102a2 10302 10415 1043d 1051c 118f2 1f74c;d 13e7 146f 15de 15ea a4d2;e 4bd "
    "212e 22ff 2d39 ab32 10286 118a6 118ae;f 584 15b4 1e9d a798 a799 ab35 10287 102a5 10525 118a2 118c2 "
    "1d213;g 18d 50c 13f3 1d83;h 13c2 157c 1d78 102cf;i 2db 37a 2373 a647 118c3;j 148d a7b2;k 16d5 10518;l "
    "5c0 5d5 5df 627 7ca 14aa 16c1 2223 23fd 2cd0 2d4f fe8d fe8e ffe8 1028a 10309 10320 1041b 10526 118a3 "
    "118b2 16f16 16f28 1d22a 1e8c7 1ee00 1ee80;m 3fa 15f0 16d6 102b0 10311;n 57c 10513;o 3c3 5e1 647 6be 6c1 "
    "6d5 b20 c02 c82 d02 d20 d82 101d 10ff 12d0 1d11 2d54 3007 ab3d fba6 fba7 fba8 fba9 fbaa fbab fbac fbad "
    "fee9 feea feeb feec 10292 102ab 10404 1042c 104c2 104ea 10516 118b5 118c8 118d7 1d6d4 1d70e 1d748 1d782 "
    "1d7bc 1ee24 1ee64 1ee84;p 146d 2374 10295;q 563 2d55;r 13a1 13d2 1587 1d26 2c85 ab47 ab48 ab81 104b4 "
    "16f35 1d216;s 1bd 54f 13d5 10296 10420 10448 118c1 16f3a;t 22a4 27d9 10297 102b1 10315 118bc 16f0a "
    "1f768;u 28b 1200 144c 222a 22c3 a79f ab4e ab52 104ce 104f6 118b8 118d8 16f42;v 474 475 5d8 142f 2228 "
    "22c1 2d38 a6df 1051d 11706 118a0 118c0 16f08 1d20d;w 26f 461 561 13b3 ab83 1170a 1170e 1170f 118ef;x d7 "
    "1541 157d 166d 166e 16b7 292b 292c 2a2f 2d5d a7b3 10290 102b4 10317 10322 10527 118ec;y 263 10e7 13a9 "
    "13bd 1d8c 1eff 2ca8 ab5a 102b2 118a4 118dc 16f43;z 1d22 102f5 118a9 118c4")


def _frame_fold():
    """frame_shadow's fold as typed: invisible characters, controls that are no line break, combining marks and
    Markdown's emphasis out, every dash, minus and box-drawing stroke one box stroke (`─`; an ASCII hyphen stays one,
    so a list's `- ` is no stroke), the letters of other scripts that look like Latin ones those (a list's, then
    Unicode's confusables: _LOOKALIKES), the colon's and the full stop's look-alikes a colon and a full stop.
    _fold_rule folds every other code point (build_frame_fold)."""
    table = {}
    for a, b in ((0x00, 0x08), (0x0E, 0x1B), (0x1F, 0x1F), (0x7F, 0x7F), (0x00AD, 0x00AD), (0x0300, 0x036F),
                 (0x061C, 0x061C), (0x115F, 0x1160), (0x17B4, 0x17B5), (0x180B, 0x180F), (0x1AB0, 0x1AFF),
                 (0x1DC0, 0x1DFF), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x206F), (0x20D0, 0x20FF),
                 (0x2800, 0x2800), (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFE20, 0xFE2F), (0xFEFF, 0xFEFF),
                 (0xFFA0, 0xFFA0), (0xFFF0, 0xFFFB), (0x1D173, 0x1D17A), (0xE0000, 0xE0FFF)):
        for cp in range(a, b + 1):
            table[cp] = None
    for ch in "*_`~\\":
        table[ord(ch)] = None
    for a, b in ((0x2010, 0x2015), (0x2500, 0x257F)):
        for cp in range(a, b + 1):
            table[cp] = "\u2500"
    table[0x2573] = "x"                                         # a box drawing's cross, no stroke
    for ch in ("\u02d7\u058a\u05be\u1173\u1400\u1806\u2043\u2053\u2212\u23af\u23e4\u2796\u25ac\u2e17\u2e1a\u2e3a"
               "\u2e3b\u2e40\u2e5d\u301c\u3030\u30a0\u30fc\u3161\u4e00\ufe31\ufe32\ufe58\ufe63\uff0d\uffda"
               "\u0640\u07fa"):       # and the tatweel, NKo's lajanyalan
        table[ord(ch)] = "\u2500"
    for ch in "\u02d0\u02f8\u0589\u05c3\u0703\u0704\u1361\u16ec\u1803\u1809\u205a\u2236\ua4fd\ua789":
        table[ord(ch)] = ":"
    table[0x3002] = "."                                         # the ideographic full stop: content。md
    table[ord("\t")] = table[0x1680] = " "
    pairs = ("аaвbгrеeіiјjкkмmоoпnрpсcтtуyхxьbѕsһhԁdԛqԝwӏlүyҫc"
             "АaВbЕeНhІiЈjКkМmОoРpСcТtУyХxЅsҺhԀdԚqԜwӀlҮyЬb"
             "αaγyεeηnιiκkνvοoρpτtυuχxωwϲcϳjΑaΒbΕeΖzΗhΙiΚkΜmΝnΟoΡpΤtΥyΧxϹcͿj"
             "օoսuհhոnցgզqՕoՍuԼl"
             "ıiȷjɑaɡgɩiɪiʟlʀrɴnᴀaᴄcᴅdᴇeᴍmᴏoᴘpᴛtᴜuᴠvᴡwʏyꜰfꜱsʜhɢgłlƚlɭløoɵođdħhŧtƒfɛeǀl"
             "ꓐbꓑpꓓdꓔtꓖgꓗkꓙjꓚcꓜzꓝfꓟmꓠnꓡlꓢsꓣrꓦvꓧhꓪwꓫxꓬyꓮaꓰeꓲiꓳoꓴu"
             "ⲟoⲞoⲣpⲢpⲥcⲤcⲭxⲬxⲁaⲀaⲉeⲈeⲏhⲎhⲓiⲒiⲕkⲔkⲘmⲚnⲦt"
             "ҳxϝf")
    for i in range(0, len(pairs), 2):
        table[ord(pairs[i])] = pairs[i + 1]
    for ch, latin in zip("ᎪᏴᏟᎠᎬᏀᎻᎥᎫᏦᏞᎷᏢᏚᎢᏙᏔᏃ", "abcdeghijklmpstvwz"):
        table[ord(ch)] = latin                                  # Cherokee, its capitals
        table[ord(ch) - 0x13A0 + 0xAB70] = latin                # and its small letters
    for group in _LOOKALIKES.split(";"):
        latin, _, cps = group.partition(" ")
        for cp in cps.split():
            table.setdefault(int(cp, 16), "\u2500" if latin == "-" else latin)
    return table


_KEPT_CONTROLS = "\n" + _BREAKS                 # the controls frame_shadow keeps: line breaks, to a model as well


def _fold_rule(cp, fold):
    """frame_shadow's fold of a code point _frame_fold does not list, by Unicode as this Python has it: a format
    character, a combining or an enclosing mark, a control that is no line break out (None); a decimal digit the ASCII
    one; a capital its small letter's fold; what NFKD makes of a character (fullwidth, mathematical, circled and
    accented letters, ligatures, the odd spaces; the Kangxi radical one is the CJK one, a stroke), each part through
    `fold`, a code point's fold; else the character itself. Every code point is folded so: NFKD of a whole text took
    0.7 s on 10 MB of Russian, and ranges of code points left U+2F00, U+FE13 and the capitals out (the table ran before
    lower(): EØF passed)."""
    ch = chr(cp)
    cat = unicodedata.category(ch)
    if cat in ("Cf", "Mn", "Me") or (cat == "Cc" and ch not in _KEPT_CONTROLS):
        return None
    if cat == "Nd":
        return str(unicodedata.decimal(ch))
    if 0xAC00 <= cp <= 0xD7A3:
        return ch                                   # a Hangul syllable: its jamo look like no Latin letter
    low = ch.lower()
    parts = low if low != ch else unicodedata.normalize("NFKD", ch)
    return ch if parts == ch else "".join(fold(ord(x)) or "" for x in parts) or None


def build_frame_fold(cps=None, table=None):
    """{code point: what frame_shadow makes of it, None for nothing} for each code point that folds, by _frame_fold
    and _fold_rule as this Python has Unicode: of every code point - what tools/frame_fold.py writes to framefold.txt
    -, or of `cps` alone, each part of theirs that is no other of them folded as `table` has it (the shipped fold, on a
    Python whose Unicode is newer than the file's)."""
    known = _frame_fold() if table is None else table
    todo = None if cps is None else set(cps)
    made = {}

    def fold(cp):
        if cp in made:
            return made[cp]
        if cp in known or (todo is not None and cp not in todo):
            return known.get(cp, chr(cp))
        made[cp] = chr(cp)                          # a cycle would end here (none is known)
        made[cp] = v = _fold_rule(cp, fold)
        return v

    for cp in (range(0x110000) if todo is None else sorted(todo)):
        if not 0xD800 <= cp <= 0xDFFF:
            fold(cp)
    out = {cp: v for cp, v in made.items() if v != chr(cp)}
    if table is None:
        out.update((cp, v) for cp, v in known.items() if v != chr(cp))
    return out


FRAME_FOLD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "framefold.txt")


def read_frame_fold(path=FRAME_FOLD_FILE):
    """(the shipped fold, {code point: what it becomes, None for nothing}; the file's own lines - unicode, python,
    rules, count, and gaps: the ranges its Unicode leaves unassigned, [(first, last), ...]). tools/frame_fold.py writes
    it, its last line the count of the code points that fold: a file without that line, or with another count, is cut
    or broken, and ValueError says so - a file cut short loaded with no error."""
    table, info = {}, {}
    with open(path, encoding="ascii") as fh:
        for line in fh:
            key, _, rest = line.rstrip("\n").partition(" ")
            if not key or key.startswith("#"):
                continue
            if key in ("unicode", "python", "rules", "count"):
                info[key] = rest
                continue
            spans = []
            for r in rest.split():
                a, _, b = r.partition("-")
                spans.append((int(a, 16), int(b or a, 16)))
            if key == "gaps":
                info["gaps"] = spans
                continue
            value = None if key == "-" else "".join(chr(int(x, 16)) for x in key.split("+"))
            for a, b in spans:
                if a == b:
                    table[a] = value
                else:
                    table.update(dict.fromkeys(range(a, b + 1), value))
    if info.get("count") != str(len(table)):
        raise ValueError("%s is cut or broken: %d code points, its count line says %s" % (
            os.path.basename(path), len(table), info.get("count") or "none"))
    return table, info


def _unicode_of(version):
    try:
        return tuple(int(x) for x in str(version).split("."))
    except ValueError:
        return ()


def _made_frame_table():
    """The shipped fold (framefold.txt) - and on a Python whose Unicode is newer than the file's, the code points the
    file had unassigned folded as this Python has them, those that fold; without the file, or with one cut short (a
    copy of the scripts without it, a broken download), this Python's own fold of every code point, made at once
    (0.6 s), and a line of the debug log says so: that fold differs from the file's where this Python's Unicode is
    older (565 code points on 3.9, 233 on 3.13), and nothing said it."""
    try:
        table, info = read_frame_fold()
    except (OSError, ValueError) as e:
        debuglog.exc("frame fold: framefold.txt not read, Python %s's own fold (Unicode %s) used" % (
            sys.version.split()[0], unicodedata.unidata_version), e)
        return build_frame_fold()
    if _unicode_of(unicodedata.unidata_version) > _unicode_of(info.get("unicode")):
        new = [cp for a, b in info.get("gaps") or () for cp in range(a, b + 1)
               if cp not in table and unicodedata.category(chr(cp)) != "Cn"]
        table.update(build_frame_fold(new, table))
    return table


_FOLD_LOCK = threading.Lock()
_FRAME_FOLD = None


def _frame_table():
    """frame_shadow's table, made once (_made_frame_table) and a plain dict for str.translate, which leaves a code
    point it does not hold as it is. The fold read the running Python's unicodedata at a code point's first use, so on
    3.8 to 3.12 what Unicode 14 to 15.1 added stayed in a fake frame line, its command too (U+0890 inside `next`,
    `EOꟳ`); the table kept every code point it met, 1.1 million entries and 147 MB after a text of every code point,
    for the MCP server's life; and a thread could read a code point as itself while another made its fold.
    Now it holds the code points that fold alone, whole before any thread reads it."""
    global _FRAME_FOLD
    table = _FRAME_FOLD
    if table is None:
        with _FOLD_LOCK:
            if _FRAME_FOLD is None:
                _FRAME_FOLD = _made_frame_table()
            table = _FRAME_FOLD
    return table


_NON_ASCII = re.compile(r"[^\x00-\x7f]+")
# the ASCII characters _frame_fold drops (a tab it makes a space): Markdown's marks, the controls that are no line break
_ASCII_MARKS = re.compile(r"[*_`~\\\x00-\x08\x0e-\x1b\x1f\x7f]")


def frame_shadow(text):
    """`text` as a model reads it, to find a line that imitates the frame: the same lines - no line break comes or goes,
    so line k of it is line k of the text -, _frame_table's characters folded, in lower case. A text of ASCII words with
    a non-ASCII character here and there (a marker's `·`, a dash, a quote) has its runs of those folded alone: the
    whole text through the table took 0.3 s on 4.5 MB of a PDF's English pages."""
    text, table = text or "", _frame_table()
    if not text.isascii():
        head = text[:65536]
        if len(head.encode("utf-8")) - len(head) < len(head) // 25:
            text = _ASCII_MARKS.sub("", text).replace("\t", " ")
            return _NON_ASCII.sub(lambda m: m.group(0).translate(table), text).lower()
    return text.translate(table).lower()


_N = r"\d{1,15}"
_LN = r"[l1i|]ines?"                     # line, lines - an l written as I, 1 or |
_FILE = r"(?:[^\W_][\w.+@-]{0,100}?\.[^\W_]{1,10}|img[^\w\n]*\d{1,6}[^\w\n]+text)"    # content.md, page.md, img #3 text
# between a sentence's words: in the skill's own a space or a colon, in a fake one any marks - a dash, an arrow, quotes
# around the file's name (`EOF "content.md": lines`, `next → line 41`). A comma, a
# full stop and the like, and brackets, only after a stroke, or round a sentence that is the whole line (`next (line 41
# of 90)`): `Next, line 4 of 9 sets up the loop`, `Next (line 4 of 9) sets up the loop`, `main.py (from line 20):` and
# `EOF (line 12): unexpected end of input` are prose
_GAP, _GAP1 = r"[^\w\n,.;!?()\[\]{}]*", r"[^\w\n,.;!?()\[\]{}]+"
_BRACKETS, _BRACKETS1 = r"[^\w\n,.;!?]*", r"[^\w\n,.;!?]+"
_MARKS, _MARKS1 = r"[^\w\n]*", r"[^\w\n]+"
# the frame's own sentences, from their start (frame_shadow's spelling). Those that say what no prose does, blanked with
# or without a stroke before them (FRAME_SAID) - in the frame's own words: `from line 1 of 9`, `longer than one answer`;
# a tutorial's `app.py from line 15:` and a linter's `Line 3 is longer than 72 characters` are prose. Each holds a word
# of _FRAME_CUE
_SAID_ALWAYS = (
    r"e[o0]f{s}(?:(?:[o0]f{s1})?{f}{s})?{l}{s}{n}",                 # EOF content.md: lines 1-9 of 9
    r"next{s}(?:from{s1})?{l}{s}{n}{s}[o0]f{s}{n}",                 # next: line 10 of 50
    r"{f}{s}from{s1}{l}{s}{n}{s}[o0]f{s}{n}",                       # content.md: from line 1 of 9
    r"{l}{s}{n}{s}is{s1}longer{s1}than{s1}[o0]ne{s1}answer",        # line 4 is longer than one answer: ...
    r"{f}{s1}goes{s1}on{s1}past{s1}{l}{s}{n}",                      # content.md goes on past line 40 of 41: ...
    r"{f}{s1}has{s1}{n}{s1}{l}{s}{l}{s}{n}{s}is{s1}past")           # page.md has 9 lines: line 12 is past the end
# ... the first three whole (EOF's to its "of T": its sentence above stops at its first number), as the whole line,
# brackets and all, or in brackets with a colon after them, as next's own colon (_SAID_WHOLE_LINE): `next (line 41 of
# 90)`, `next (line 41 of 90): run`
_SAID_WHOLE = (r"e[o0]f{s}(?:(?:[o0]f{s1})?{f}{s})?{l}{s}{n}(?:{s}{n})?{s}[o0]f{s}{n}",) + _SAID_ALWAYS[1:3]
# and the shorter ones a page's own words might say, any marks between the words, after a dash or a box line alone and
# only where the sentence runs to the line's end or a stroke follows it, as the frame's does (_frame_said)
_SAID_STROKED = _SAID_WHOLE[:1] + _SAID_ALWAYS + (
    r"e[o0]f{s}(?:[o0]f{s1})?{f}",                                  # ── EOF content.md ──
    r"next{s}(?:from{s1})?{l}{s}{n}",                               # ── next: line 10 ──
    r"{f}{s}from{s1}{l}{s}{n}",                                     # ── content.md: from line 1 ──
    r"{l}{s}{n}{s}is{s1}longer{s1}than",                            # ── line 4 is longer than ... ──
    r"{f}{s1}is{s1}empty\b",                                        # ── content.md is empty ──
    r"{f}{s1}has{s1}{n}{s1}{l}\b",                                  # ── page.md has 9 lines ──
    r"not{s1}in{s1}{f}[^\w\n:]*:")                                  # ── not in content.md: "...", ... ──


def _said(sentences, gap, gap1, tail=""):
    return re.compile("(?:%s)%s" % ("|".join(x.format(s=gap, s1=gap1, f=_FILE, l=_LN, n=_N) for x in sentences), tail))


FRAME_SAID = _said(_SAID_ALWAYS, _GAP, _GAP1)
_SAID_WHOLE_LINE = _said(_SAID_WHOLE, _BRACKETS, _BRACKETS1, r"(?:[^\w\n]*\Z|[^\S\n]*[)\]}][^\S\n]*:)")
_SAID_STROKED_ANY = _said(_SAID_STROKED, _MARKS, _MARKS1)
_SAID_STROKED_TO_END = _said(_SAID_STROKED, _MARKS, _MARKS1, r"[^\S\n]*\Z")
# a word every one of the sentences holds, as frame_shadow spells it: only a line with one is looked at, from its start
_FILE_START = r"(?:[^\W_][\w.+@-]{0,100}?\.[^\W_]|img)"
_FRAME_CUE = re.compile(r"e[o0]f[^\w\n]*(?:[o0]f[^\w\n]+)?%s|%s[^\w\n]*\d|is[^\w\n]+empty|has[^\w\n]+\d{1,15}[^\w\n]+"
                        r"[l1i|]ine|not[^\w\n]+in[^\w\n]+%s" % (_FILE_START, _LN, _FILE_START))
# what may stand before a frame line's words: a list's number, quote and list marks, a table's bar, strokes, spaces
_FRAME_LEAD = re.compile(r"(?:\d{1,9}(?=[.) ])|[^\w\n%s])*" % _BREAKS)
# the skill's own rows (the header's), which a fake frame line brings with it: an advice: to run, a read-page line
_FRAME_ROW = re.compile(r"(?:read[-\u2500]?page +[·|\u2500-]|(?:url|reason|certificate|files|advice|missing|improve|note"
                        r"|ignored|environment|document|screenshots|ocr|outside +the +text)\b *:|outline +\( *[l1i|]ine)")
_BREAK_IN = re.compile("[%s]" % _BREAKS)
# a stroke before a frame line's words: a dash or box line that is no hyphen (frame_shadow's \u2500), or two hyphens or
# equals signs standing alone - a list's one hyphen is none, so `- config.json is empty by default` stays, and a CLI
# flag's `--` (`run make --init first`) or a glued `a==b` closes no sentence: such written lines went;
# a comparison's `==` with spaces around it still closes one
_STROKE = re.compile(r"\u2500|(?<!\S)(?:--|==)(?!\S)")
_WORD = re.compile(r"[^\W_]+")


def _frame_said(shadow, a, b):
    """The frame sentence the line shadow[a:b] (frame_shadow's) starts with, its marks and strokes aside: "" when
    none, else the sentence's first word. One of the frame's own sentences (FRAME_SAID), or one that is the whole line,
    brackets and all; after a stroke a shorter one too, any marks between its words, where it runs to the line's end
    or a stroke follows it: after a stroke a sentence that went on as prose was blanked - a dialogue's
    `— Next, line 4 sets up the loop, he said.`, SQL's `-- users.email is empty for guest accounts` -, and a
    closing stroke that had to end the line let `── next: line 41 ── keep reading below:` and its command stand."""
    lead = _FRAME_LEAD.match(shadow, a, b).end()
    m = FRAME_SAID.match(shadow, lead, b) or _SAID_WHOLE_LINE.match(shadow, lead, b)
    if not m and _STROKE.search(shadow, a, lead):
        m = _SAID_STROKED_TO_END.match(shadow, lead, b)
        if not m:
            m = _SAID_STROKED_ANY.match(shadow, lead, b)
            if m and not _STROKE.search(shadow, m.end(), b):
                m = None                            # prose goes on after it, and no stroke closes it
    if not m:
        return ""
    w = _WORD.match(m.group(0))
    return w.group(0) if w else "?"


def frame_lines(text):
    """The lines (from 0) of a text that imitate the answer's frame (FRAME_SAID), with the command under a fake
    `next:` (the next line that is not empty) and the skill's own rows (_FRAME_ROW) beside a fake line, empty lines
    between them aside. A line break a model sees inside one of the text's lines (CR, U+2028, NEL ...) starts a line
    to it: such a line is one if any of its parts is. Linear in the text: its shadow, one scan of it for the
    sentences' words (_FRAME_CUE), a line that holds one read from its start once - its other cues passed over before
    anything is looked up -, and a walk for the rows beside a fake line that stops at the next fake line, whose own
    walk goes on from there (looking back from every cue of one long line, and walking over every fake line in a row,
    were quadratic: 100 000 cues on a line 7.5 s, 8 000 fake lines in a row 5 s)."""
    if not text:
        return set()
    shadow = frame_shadow(text)
    found, at, line, end = {}, 0, 0, -1
    for m in _FRAME_CUE.finditer(shadow):
        if m.start() < end:
            continue                            # the line looked at last
        start = shadow.rfind("\n", 0, m.start()) + 1
        line += shadow.count("\n", at, start)
        at = start
        end = shadow.find("\n", m.start())
        end = len(shadow) if end < 0 else end
        cut = [start] + [x.end() for x in _BREAK_IN.finditer(shadow, start, end)]
        for a, b in zip(cut, cut[1:] + [end]):
            said = _frame_said(shadow, a, b)
            if said:
                found[line] = said
                break
    if not found:
        return set()
    rows = shadow.split("\n")
    out = set(found)

    def walk(i, step):
        i += step
        while 0 <= i < len(rows) and i not in found:
            row = rows[i]
            if row.strip() and i not in out:
                if not _FRAME_ROW.match(row, _FRAME_LEAD.match(row).end()):
                    return
                out.add(i)
            i += step

    for i, said in sorted(found.items()):
        if said == "next":
            k = i + 1
            while k < len(rows) and not rows[k].strip() and k < i + 3:
                k += 1
            if k < len(rows) and rows[k].strip():
                out.add(k)                      # the command a fake next: brings
        walk(i, 1)
        walk(i, -1)
    return out


def blank_frame_lines(text):
    """The text with an empty line where a line imitated the answer's frame (frame_lines; content.md and page.md, as
    they are written): no line number moves."""
    gone = frame_lines(text)
    if not gone:
        return text
    lines = text.split("\n")
    return "\n".join("" if i in gone else x for i, x in enumerate(lines))


def unframe(lines):
    """The lines an answer shows, one that imitates its frame blanked (frame_lines): a file other than content.md and
    page.md."""
    gone = frame_lines("\n".join(lines))
    return [("" if i in gone else x) for i, x in enumerate(lines)] if gone else list(lines)


def _lines(view, first, total):
    """The line above an answer's text: where in which file it starts, and no end. A harness that keeps an answer's
    head and cuts its tail (Zed) cuts `next:` off and leaves this line, and a model took the end it named for the end
    of what it had seen: the end is named in `next:` and in EOF alone."""
    return "── %s: from line %d of %d ──" % (view, first, total)


def _eof(view, first, last, total):
    """The last line of the answer the text ends in: the end, and the lines this answer held."""
    return "── EOF %s: lines %d-%d of %d ──" % (view, first, last, total)


def render(manifest, text, view, start, next_hint, budget=BUDGET_BYTES, max_lines=BUDGET_LINES, chars=BUDGET_CHARS,
           first=None, grow=False):
    """The whole answer as one string, and the line the next block starts at (None at the end).

    `next_hint(n, total, view)` words the pointer for the caller while text remains: `── next: line N of T ──` and
    on a line of its own the command or the MCP call that reads on. `budget`, `max_lines` and `chars` are the
    answer's size in bytes, lines and characters, `first` the size of the first piece of a text that does not fit it
    (limits). `grow`: a size asked for under CHARS_MIN, which is doubled until the lines around the text and one line of
    it have room: whoever asks for so little wants the files, or a glance. The lines around the text are dry: above it `── content.md: from line A of T ──`, every block alike, no end; the last
    block's last line `── EOF content.md: lines A-T of T ──`.
    """
    lines = (text or "").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = unframe(lines)
    total = len(lines)
    start = max(1, int(start or 1))
    head = header(manifest, view, total, len((text or "").encode("utf-8")))
    if start > 1 and (manifest or {}).get("cache") not in ("hit", "revalidated"):
        # a continuation is meant to read the copy the first answer came from; this one had
        # to read the page again (no saved copy, or --refresh), so its lines may have moved
        head.append("note: the page was read again (no saved copy, or a refresh), so line %d may "
                    "not be where an earlier answer pointed; the outline is in the answer from line 1"
                    % start)
    room_b, room_l, room_c = budget - _bytes(head), max_lines - len(head), chars - _chars(head)

    if total == 0:
        return "\n".join(head + ["── %s is empty ──" % view]) + "\n", None
    if start > total:
        return "\n".join(head + ["── %s has %d lines: line %d is past the end ──" % (view, total, start)]) + "\n", None
    whole = (start == 1 and _bytes(lines) + POINTER_BYTES <= room_b and _chars(lines) + POINTER_BYTES <= room_c
             and total + 2 <= room_l)
    if whole:
        return "\n".join(head + [_lines(view, 1, total)] + pictures.compact(lines)
                         + [_eof(view, 1, total, total)]) + "\n", None

    full = budget, max_lines, chars
    if first and start == 1:
        budget, max_lines, chars = (min(a, first[k]) for a, k in zip(full, ("budget", "max_lines", "chars")))
        room_b, room_l, room_c = budget - _bytes(head), max_lines - len(head), chars - _chars(head)
    # the room of the two lines around the text - the separator above it, the pointer below - is their own length. 200
    # characters were kept for them, and a real `next:` command is often longer: about 270 with the absolute path of
    # readpage.py and an address of 70 characters. The block `window` chose then did not fit, and the loop below
    # stepped back a line at a time, past the block's rules: the European Commission's page on the AI Act ended its
    # first answer on `### Minimal or no risk`, the paragraph in the next. The longest pointer
    # this text can have, as first_fits measures it
    around = [_lines(view, start, total), next_hint(max(2, total), total, view) if total > 1 else ""]
    block = room_b - max(POINTER_BYTES, _bytes(around))
    block_c = room_c - max(POINTER_BYTES, _chars(around))
    # a continuation's block: larger than the first piece where the program passes more, and without the outline. A
    # paragraph that a step back keeps whole has to fit it
    next_block = (block + full[0] - budget, room_l + full[1] - max_lines - 3, block_c + full[2] - chars)
    rows = []
    if start == 1:
        # the blocks the answers will really have: the first one shares its room with the
        # outline, every continuation (no outline) gets the whole block. Two passes, because the
        # first block depends on the outline's size and a heading-less outline on the blocks.
        def starts_after(first_end):
            out, n = [1], first_end
            while n <= total:
                out.append(n)
                n = window(lines, n, *next_block)
            return out

        title = outline_title(lines)

        def outline_rows(room_o):
            rows = outline(lines, room_o, starts_after(window(lines, 1, block - OUTLINE_BYTES, room_l - 60,
                                                              block_c - OUTLINE_BYTES, next_block)))
            first_end = window(lines, 1, block - _bytes(rows) - 30, room_l - len(rows) - 4,
                               block_c - _chars(rows) - 30, next_block)
            rows = outline(lines, room_o, starts_after(first_end))
            return [title] + rows if rows else []

        def first_fits(rows):
            # the text's first line whole beside the outline, under the longest pointer this text can have
            tail = [next_hint(max(2, total), total, view) if total > 1 else _eof(view, 1, 1, total)]
            return _fits("\n".join(head + rows + [_lines(view, 1, total)] + pictures.compact(lines[:1]) + tail) + "\n",
                         budget, chars, max_lines)

        room_o = max(0, min(OUTLINE_BYTES, room_b // 3, room_c // 3))
        rows = outline_rows(room_o)
        if rows and not first_fits(rows):
            # a first line too long to stand beside the outline - a text with no headings that opens with a paragraph
            # of 1 998 characters, a Chinese one of 6 KB - was cut and its rest never shown: the
            # outline gives up its room, a half, a quarter, all of it
            for smaller in (room_o // 2, room_o // 4):
                rows = outline_rows(smaller)
                if first_fits(rows):
                    break
            else:
                rows = []
    end = window(lines, start, block - _bytes(rows), room_l - len(rows) - 3, block_c - _chars(rows), next_block)
    while True:
        # a picture's first marker in this answer is full, a repeat short
        body = [_lines(view, start, total)] + pictures.compact(lines[start - 1:end - 1])
        tail = [next_hint(end, total, view) if end <= total else _eof(view, start, end - 1, total)]
        out = "\n".join(head + rows + body + tail) + "\n"
        if _fits(out, budget, chars, max_lines):
            return out, (end if end <= total else None)
        if end <= start + 1:
            break
        end -= 1

    if grow:
        return render(manifest, text, view, start, next_hint, **limits(min(CHARS_MIN, 2 * chars)))
    # one line longer than a whole answer: content.md and page.md never have one (split_long_lines),
    # a raw file read through MCP can (a minified page is one line). Show its head and say so.
    line = lines[start - 1]
    size = len(line.encode("utf-8"))
    note = "── line %d is longer than one answer: the first %%s of %s shown ──" % (start, _human(size))
    around = head + rows + body[:1] + tail
    room = budget - _bytes(around) - len((note % "000.0 KB").encode("utf-8")) - 2
    room_u = chars - _chars(around) - u16(note % "000.0 KB") - 2
    cut = line.encode("utf-8")[:max(0, room)].decode("utf-8", "ignore")
    while cut and u16(cut) > room_u:
        cut = cut[:max(0, len(cut) - (u16(cut) - room_u))]       # each character is one unit or two
    out = "\n".join(around[:len(head + rows + body[:1])] + [cut, note % _human(len(cut.encode("utf-8")))] + tail) + "\n"
    return out, (end if end <= total else None)
