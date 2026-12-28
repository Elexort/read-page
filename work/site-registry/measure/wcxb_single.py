# the single extractors on the same HTML. argv: SPLIT OUT
import gzip, json, os, sys, time, concurrent.futures as cf
SPLIT, OUT = sys.argv[1:3]; REPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "repo")
def one(i):
    b = gzip.open(os.path.join(REPO, SPLIT, "html", i + ".html.gz")).read(); r = {}
    import trafilatura
    try: r["trafilatura"] = trafilatura.extract(b, output_format="markdown", include_tables=True, include_links=False) or ""
    except Exception as e: r["trafilatura"] = ""                                   # noqa: BLE001
    try:
        from readability import Document
        import html2text
        s = b.decode("utf-8", "replace"); h = html2text.HTML2Text(); h.body_width = 0; h.ignore_links = True; h.ignore_images = True
        r["everything"] = h.handle(s)
        r["readability"] = h.handle(Document(s).summary())
    except Exception as e: r.setdefault("everything", ""); r.setdefault("readability", ""); r["err"] = repr(e)[:150]   # noqa: BLE001
    return i, r
if __name__ == "__main__":
    ids = sorted(f[:-8] for f in os.listdir(os.path.join(REPO, SPLIT, "html"))); t = time.time(); P = {}
    with cf.ProcessPoolExecutor(8) as ex:
        for i, r in ex.map(one, ids, chunksize=8):
            for k, v in r.items(): P.setdefault(k, {})[i] = v
    for k, v in P.items():
        if k != "err": json.dump(v, open(os.path.join(OUT, k + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print({k: len(v) for k, v in P.items()}, list(P.get("err", {}).values())[:2], "%.0f s" % (time.time() - t))
