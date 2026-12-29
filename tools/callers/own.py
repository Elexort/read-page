"""The skill's own answers, read in an agent program: the pages of run.py's series `own`, the record of what the skill
sent, and whether what the program passed on is that (judge)."""
import json
import os
import random
import re
import sys
import time

SIZES = (5000, 20000, 28000, 100000)
PAGES = [(lang, n) for n in SIZES for lang in ("en", "ru")]
MOST = 30                                                      # answers of one page; Russian needs 22 of the smallest for 100 000
FEW = [x for x in PAGES if x[1] >= 28000]                      # what a sub-agent reads
UNKNOWN = 7900                    # what a program that we do not know may get: a number of its own, for answer.py is what is checked
WORDS = {
    "en": "river morning train garden window quiet people walked behind yellow bridge winter market carried small letter "
          "under evening street found another summer kitchen before water stone began simple road children across field",
    "ru": "река утро поезд сад окно тихий люди шли мост зима рынок несли письмо вечер улица нашли другой лето кухня вода "
          "камень начали простой дорога дети через поле рядом старый дом после дождя долго стояли возле берега"}


def paragraphs(lang, size):
    """Plain words in paragraphs of 300-600 characters, `size` characters in all, the same at every call."""
    luck, words, out, left = random.Random("%s%d" % (lang, size)), WORDS[lang].split(), [], size
    while left > 0:
        want, said = min(luck.randint(300, 598), left), ""
        while len(said) < want:
            said += " ".join(luck.choice(words) for _ in range(luck.randint(6, 14))).capitalize() + ". "
        out.append(said[:want - 1].rstrip(" .") + ".")
        left -= len(out[-1]) + 2
    return out


def write_pages(folder):
    for lang, n in PAGES:
        with open(os.path.join(folder, "%s-%d.html" % (lang, n)), "w", encoding="utf-8") as fh:
            fh.write('<!doctype html><html lang="%s"><head><meta charset="utf-8"><title>%s %d</title></head><body><main>'
                     '<article><h1>%s %d</h1>\n%s\n</article></main></body></html>\n' % (
                         lang, lang, n, lang, n, "\n".join("<p>%s</p>" % p for p in paragraphs(lang, n))))


def keep(path, row, blocks):
    with open(path + ".part", "w", encoding="utf-8") as fh:
        json.dump({"named": row and row.name, "sent": blocks}, fh)
    os.replace(path + ".part", path)


def command(path, argv):
    """--own FILE ARGS: scripts/readpage.py ARGS as a command runs it, with the answer and the program it named noted in
    FILE. `ARGS` may be `after FILE`: the command under next: in the answer that is noted there (Aider's commands are
    given before the first of them runs)."""
    import answer
    import callers
    import readpage
    if argv[:1] == ["after"]:
        import shlex
        goes_on = None
        if os.path.exists(argv[1]):
            with open(argv[1], encoding="utf-8") as fh:
                goes_on = following(json.load(fh)["sent"])
        if not goes_on:
            print("nothing more")
            return 0
        argv = shlex.split(goes_on)
        argv = argv[[a.endswith("readpage.py") for a in argv].index(True) + 1:]
    named, shell, cut = [], callers.shell, answer.harness_cut

    def asked():
        got = shell()
        named.append(got[0])
        return got

    def said(out, *a, **k):
        keep(path, named[-1] if named else None, [out])
        return cut(out, *a, **k)
    callers.shell, answer.harness_cut = asked, said
    sys.argv = [readpage.__file__] + argv
    return readpage.main()


def served(folder, row, result):
    """A result of the MCP server's, noted in the folder."""
    keep(os.path.join(folder, "ownmcp-%d-%d.json" % (time.time_ns(), os.getpid())), row,
         [b.get("text", "") for b in result.get("content") or [] if b.get("type") == "text"])


def following(blocks):
    """The command or the call under next:, or None."""
    got = re.search(r"(?m)^── next: .*──\n(.+)$", "\n".join(blocks))
    return got and got.group(1)


def arguments(call):
    """The arguments of `read(dir="...", file="...", from=N)`."""
    found = re.findall(r'(\w+)=("(?:[^"\\]|\\.)*"|\d+)', call)
    return {k: json.loads(v) for k, v in found}


def sizes(blocks):
    """An answer in each unit of callers.TABLE but tokens; `json`: the whole result as Cline writes it."""
    said = "\n".join(blocks)
    form = json.dumps({"content": [{"type": "text", "text": b} for b in blocks], "isError": False}, ensure_ascii=False,
                      separators=(",", ":"))
    return {"chars": len(said.encode("utf-16-le")) // 2, "bytes": len(said.encode("utf-8")), "lines": said.count("\n"),
            "json": len(form.encode("utf-16-le")) // 2}


def judge(answers, passes, expected, wanted):
    """({(lang, size): (answers, whole in one)}, the largest answer by unit, what is wrong) of one way of one program.
    `answers`: what run.py noted; `passes`: what the table says the program passes on, None for one treated as not
    known; `expected`: the row's name; `wanted`: the pages that were to be read. A page counts when every paragraph of
    it came."""
    pages, most, bad, came = {}, {}, [], {}
    for a in answers:
        page = (a["lang"], a["size"])
        what = "%s %d, answer %d" % (page + (a["k"] + 1,))
        if "counts" not in a:
            bad.append("%s: %s" % (what, a.get("error") or "the run ended before it came"))
            continue
        came.setdefault(page, set()).update(a["has"])
        if len(came[page]) == len(paragraphs(*page)):
            pages.setdefault(page, (a["k"] + 1, a["k"] == 0))
        most = {u: max(n, most.get(u, 0)) for u, n in a["counts"].items()}
        if not a["way"]:
            bad.append("%s: %d characters sent, not whole: %s" % (what, a["counts"]["chars"], json.dumps(a["left"])[:400]))
        if a["named"] != expected:
            bad.append("%s: named %s" % (what, a["named"]))
        sized = "chars" in (a["next"] or "")
        if a["next"] and sized == (passes is not None):
            bad.append("%s: next: %s a size" % (what, "names" if sized else "does not name"))
        if passes is None and a["counts"]["chars"] > UNKNOWN:
            bad.append("%s: %d characters for a program treated as not known" % (what, a["counts"]["chars"]))
    for page in wanted:
        if page not in pages:
            bad.append("%s %d: %d of its %d paragraphs came" % (page + (len(came.get(page, ())), len(paragraphs(*page)))))
    return pages, most, bad
