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
import functools
import re
import time

import answer

NAME_CHARS = 80
IMITATES = "a name that imitates this skill's lines"
# a line of a message that would pass for another message's first line, or opens a fence and takes every message after it
# for code (html2text writes a page's code as an indent, so a fence here is a person's own characters)
_LINE_LIKE = re.compile(r"(?m)^(?=[ \t]{0,3}(?:(?:#{1,6}[ \t]+|\*\*|__)#\d|```|~~~))")
# what opens a block of Markdown: under a line of words it would be read as those words' next line
_BLOCK = re.compile(r"(?:[ \t]{4}|\t| {0,3}(?:[-*+>|#=]|\d+[.)][ \t]))")
_BREAKS = re.compile("\r\n?|[\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")     # a line's end to a model


def when(ts):
    """A moment as the thread's lines write it, UTC; "" for none."""
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.gmtime(int(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


@functools.lru_cache(4096)
def name(s):
    """A person's name on one line, with no Markdown of its own and no mark that parts a line's fields: it may be any
    text at all. One in the shape of the answer's own lines would have the message's line blanked, date and all."""
    s = re.sub(r"[\s\x00-\x1f\x7f\u2028\u2029]+", " ", str(s or "")).strip()
    if answer.frame_lines(s):
        return IMITATES
    s = s if len(s) <= NAME_CHARS else s[:NAME_CHARS - 1].rstrip() + "…"
    return re.sub(r"([\\*`\[\]])", r"\\\1", s.replace("·", "-")) or "?"


def own(text):
    """A message's words as Markdown that stays within the message; its headings under the thread's own, or an outline
    would list an answer's `# Summary` and leave the answers out."""
    text = _LINE_LIKE.sub(r"\\", _BREAKS.sub("\n", text or "").strip("\n").rstrip())
    return re.sub(r"(?m)^(#{1,6})(?=[ \t])", lambda h: "#" * min(6, len(h.group(1)) + 2), text)


def plain(text):
    """Words that are no Markdown (a post on X, a comment on Hacker News) with what would be read as a heading or a
    picture kept as the words it is. An indented line is code."""
    return "\n".join(x if x.startswith("    ") else re.sub(r"^( {0,3})(?=#{1,6}\s)", r"\1\\", x).replace("![", "!\\[")
                     for x in _BREAKS.sub("\n", text or "").split("\n"))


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
    """A message: its line, and its words close under it, so that an answer does not end between the two; a blank line
    only where Markdown needs one (a heading, a list, code)."""
    text = own(text) or "(no text)"
    return head + ("\n\n" if head.startswith("#") or _BLOCK.match(text) else "\n") + text


def write(messages, root, first=None):
    """(top, said). `said` is every message as text, in the order given; `root` is what they call the thread's own post
    ("the question"). `top` is the message with the id `first`, the one the page's address names, for the caller to put
    before the rest: its place in `said` then has its line and says where its words are. "" when none here has it."""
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
