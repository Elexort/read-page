"""answer.split_long_lines(), old against new, on the saved pages: their text by trafilatura and by html2text, which keep
tables and long lines. python -X utf8 long_rows.py OLD DIR...   (OLD: a git revision). Prints the rows that go on."""
import concurrent.futures as cf
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "scripts")]
import measure  # noqa: E402

OLD = None


def one(job):
    global OLD
    import answer
    import html2text
    import trafilatura
    if OLD is None:
        OLD = measure.load_old("answer", sys.argv[1])
    path, html, _m = job
    out = []
    h = html2text.HTML2Text()
    h.body_width = 0
    for name, call in (("trafilatura", lambda: trafilatura.extract(html, output_format="markdown", include_tables=True,
                                                                   include_links=True, favor_recall=True)),
                       ("html2text", lambda: h.handle(html))):
        try:
            text = call() or ""
        except Exception:                                     # noqa: BLE001
            continue
        long_ = [ln for ln in text.split("\n") if answer._too_long(ln)]
        rest = [x for x in answer.split_long_lines(text).split("\n") if x.startswith("[row · goes on")]
        was = OLD.split_long_lines(text).split("\n")
        if rest:
            more = answer.split_long_lines(text).count("\n") + 1 - len(was)
            out.append((path, name, len(rest), 0, more, " ## ".join(x[:110] for x in rest[:4])))
        out.append((path, name, len(long_)))
    return out


if __name__ == "__main__":
    n = longs = diff = 0
    with cf.ProcessPoolExecutor(3) as ex:
        for got in ex.map(one, measure.pages(sys.argv[2:]), chunksize=8):
            n += 1
            for r in got:
                if len(r) == 3:
                    longs += r[2]
                else:
                    diff += 1
                    print(os.path.basename(os.path.dirname(r[0])), *r[1:5], ascii(r[5]), flush=True)
    print("pages", n, "long lines", longs, "cut otherwise", diff)
