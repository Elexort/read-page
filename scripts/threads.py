"""A discussion as text: who said what, when, and to whom. One form for every site, made here alone.

    import threads
    top, said = threads.write([threads.message(id, by, at, text, to=...), ...], "the post")
    text = "\n\n".join(said)

Every message has its number in the page's order, and one line over its words:

    **#12 yreg** · 2026-01-10 20:49 · reply to #11 netruk44
    If you are willing to wing it, ...

A number and a name, not nesting: an answer shows a long thread a piece at a time, and a message has to say whom it
answers when that one is on another piece, or is one of three by the same person. A message with an outline's weight (an
answer on Stack Exchange) has a heading for its line. Times are UTC. Standard library only.
"""
import re
import time

import answer

NAME_CHARS = 80
IMITATES = "a name that imitates this skill's lines"
# a line of a message that would pass for another message's first line
_LINE_LIKE = re.compile(r"(?m)^(?=[ \t]{0,3}(?:#{1,6}[ \t]+|\*\*)#\d)")
# what opens a block of Markdown: under a line of words it would be read as those words' next line
_BLOCK = re.compile(r"(?:[ \t]{4}|\t| {0,3}(?:[-*+>|#]|\d+[.)][ \t]|```|~~~))")


def when(ts):
    """A moment as the thread's lines write it, UTC; "" for none."""
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.gmtime(int(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def name(s):
    """A person's name on one line, with no Markdown of its own: it may be any text at all."""
    s = re.sub(r"[\s\x00-\x1f\x7f\u2028\u2029]+", " ", str(s or "")).strip()
    s = s if len(s) <= NAME_CHARS else s[:NAME_CHARS - 1].rstrip() + "…"
    return re.sub(r"([\\*`\[\]])", r"\\\1", s) or "?"


def plain(text):
    """Words that are no Markdown (a post on X, a comment on Hacker News) with what would be read as a heading or a
    picture kept as the words it is. An indented line is code."""
    return "\n".join(x if x.startswith("    ") else re.sub(r"^( {0,3})(?=#{1,6}\s)", r"\1\\", x).replace("![", "!\\[")
                     for x in (text or "").split("\n"))


def message(id, by, at, text, to=None, marks=(), short="", title=""):
    """One message. `at` is when() of its moment; `to` the id of the message it answers, None for the thread's own post,
    "" for nobody, or, where only a name is known, that name with "@" before it; `marks` its votes and the like; `short` the name others
    call it by; `title` ("Answer by") makes its line a heading."""
    return {"id": id, "by": name(by), "at": at, "text": text, "to": to, "marks": [x for x in marks if x],
            "short": name(short or by), "title": title}


def count(n, total, one, many):
    """"5 comments", or "120 of 340 comments" where the site counts more than came."""
    return "%d of %d %s" % (n, total, many) if total > n else "%d %s" % (n, one if n == 1 else many)


def line(m, number=None, to=""):
    """The line over a message's words."""
    who = " ".join(x for x in ("#%d" % number if number else "", "" if m["title"] else m["by"]) if x)
    rest = [m["at"]] + m["marks"] + ["reply to " + to if to else ""]
    lead = "## " + " · ".join(x for x in (who, m["title"] + " " + m["by"]) if x) if m["title"] else "**%s**" % who
    return " · ".join(x for x in [lead] + rest if x)


def said(head, text):
    """A message: its line, its words close under it, so that no answer ends between the two."""
    text = _LINE_LIKE.sub(r"\\", (text or "").strip("\n").rstrip()) or "(no text)"
    return head + ("\n\n" if head.startswith("#") or _BLOCK.match(text) else "\n") + text


def write(messages, root, first=None):
    """(top, said). `said` is every message as text, in the order given; `root` is what they call the thread's own post
    ("the question"). `top` is the message with the id `first`, the one the page's address names, for the caller to put
    before the rest: its place in `said` then has its line and says where its words are. "" when none here has it."""
    messages = list(messages)
    # a name in the shape of the answer's own lines would have its message's line blanked, its number and date with it
    apart = "\n" * 4
    bad = answer.frame_lines(apart.join(m[k] for m in messages for k in ("by", "short")))
    for at in {n // len(apart) // 2 for n in bad}:
        messages[at] = dict(messages[at], by=IMITATES, short=IMITATES)
    number = {m["id"]: n for n, m in enumerate(messages, 1)}
    short = {m["id"]: m["short"] for m in messages}

    def to(m):
        if m["to"] in number:
            return "#%d %s" % (number[m["to"]], short[m["to"]])
        if m["to"] is None:
            return "" if m["title"] else root
        if not m["to"]:
            return ""
        return name(m["to"]) if str(m["to"]).startswith("@") else "a message that is not here"

    top, out = "", []
    for n, m in enumerate(messages, 1):
        head = line(m, n, to(m))
        if first is not None and m["id"] == first:
            top = said(head, m["text"])
            out.append(said(head, "(the address names this message: its words stand first, above)"))
        else:
            out.append(said(head, m["text"]))
    return top, out
