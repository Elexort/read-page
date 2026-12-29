"""Fills the pool: public catalogues asked for files of a format. python -I -X utf8 collect.py O kind..."""
import hashlib, json, os, random, re, sys, time, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; KINDS = sys.argv[2:]; SEED = 20261229
UA = {"User-Agent": "Mozilla/5.0 (compatible; document-survey/1.0)"}
LO, HI, PER = 8000, 8000000, 6
OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def get(url, data=None, cap=HI + 1, t=40):
    u = urllib.parse.quote(url, safe="%/:?=&#+,;@!$'()*[]~")
    r = urllib.request.Request(u, data=data, headers=dict(UA, **({"Content-Type": "application/json"} if data else {})))
    end = time.time() + 75                              # a server that trickles
    with urllib.request.urlopen(r, timeout=t) as h:
        out = []
        while sum(map(len, out)) < cap:
            b = h.read(65536)
            if not b:
                break
            out.append(b)
            if time.time() > end:
                raise TimeoutError("trickles")
        return b"".join(out)[:cap]


def js(url, data=None):
    return json.loads(get(url, data, 60000000).decode("utf-8", "replace"))


def ckan(base, kind, rows=100):
    out = []
    for fmt in (kind.upper(), "." + kind, kind) if "humdata" not in base else (kind.upper(),):
        try:
            res = js("%s/api/3/action/package_search?fq=res_format:%s&rows=%d" % (base, urllib.parse.quote('"%s"' % fmt), rows))["result"]["results"]
        except Exception:
            continue
        for p in res:
            c = [r["url"] for r in p["resources"] if re.sub(r"\W", "", r.get("format") or "").lower() == kind and r.get("url")]
            if c:
                out.append((c, (p.get("organization") or {}).get("title") or base, p.get("license_title") or p.get("license_id") or "", p.get("title"), ""))
        if out:
            break
    return out


def zenodo(lang):
    def f(kind):
        out = []
        for page in (1, 2):
            z = js("https://zenodo.org/api/records?q=%s&file_type=%s&size=25&page=%d&sort=bestmatch"
                   % (urllib.parse.quote("metadata.languages.id:" + lang if lang else "metadata.resource_type.id:publication-report"), kind, page))
            for h in z["hits"]["hits"]:
                c = [x["links"]["self"] for x in h.get("files") or [] if x["key"].lower().endswith("." + kind) and LO < x["size"] < HI]
                if c:
                    out.append((c, "zenodo:%s" % (h["metadata"].get("creators") or [{}])[0].get("name", "")[:0] + str(h["id"]), (h["metadata"].get("license") or {}).get("id", ""), h["metadata"]["title"], lang))
        return out
    return f


def figshare(kind):
    out = []
    for a in js("https://api.figshare.com/v2/articles/search", json.dumps({"search_for": ":extension: " + kind, "page_size": 40, "order": "published_date"}).encode()):
        try:
            d = js(a["url_public_api"])
        except Exception:
            continue
        c = [x["download_url"] for x in d["files"] if x["name"].lower().endswith("." + kind) and LO < x["size"] < HI]
        if c:
            out.append((c, "figshare:%s" % a["id"], d["license"]["name"], d["title"], ""))
    return out


def gouv(kind):
    out = []
    for p in js("https://www.data.gouv.fr/api/1/datasets/?format=%s&page_size=40" % kind)["data"]:
        c = [r["url"] for r in p["resources"] if (r.get("format") or "").lower() == kind]
        if c:
            out.append((c, (p.get("organization") or {}).get("name") or "data.gouv.fr", p.get("license"), p["title"], "fr"))
    return out


def eu(country):
    def f(kind):
        q = urllib.parse.quote(json.dumps({"format": [kind.upper()], "country": [country]}))
        out = []
        for p in js("https://data.europa.eu/api/hub/search/search?filter=dataset&facets=%s&limit=40" % q)["result"]["results"]:
            c = []
            for d in p.get("distributions") or []:
                if ((d.get("format") or {}).get("id") or "").lower() == kind:
                    c += (d.get("download_url") or d.get("access_url") or [])[:1]
            if c:
                t = p.get("title") or {}
                out.append((c, (p.get("publisher") or {}).get("name") or country, str(next(((d.get("license") or {}).get("label") for d in p["distributions"] if d.get("license")), "")), next(iter(t.values()), ""), country))
        return out
    return f


def oapen(kind):
    if kind != "epub":
        return []
    out = []
    for q in ("history", "economics", "geschichte", "médecine", "climate", "sociología"):
        for it in js("https://library.oapen.org/rest/search?query=%s&expand=bitstreams,metadata&limit=20" % urllib.parse.quote(q)):
            c = ["https://library.oapen.org" + b["retrieveLink"] for b in it.get("bitstreams") or [] if (b.get("name") or "").lower().endswith(".epub")]
            m = {x["key"]: x["value"] for x in it.get("metadata") or []}
            if c:
                out.append((c, m.get("publisher.name") or m.get("oapen.relation.isPublishedBy") or "oapen", m.get("dc.rights.uri") or m.get("oapen.rights") or "", it.get("name"), m.get("dc.language", "")))
    return out


SOURCES = {"zen-eng": zenodo("eng"), "zen-fra": zenodo("fra"), "zen-spa": zenodo("spa"), "zen-deu": zenodo("deu"), "zen-por": zenodo("por"), "zen-rus": zenodo("rus"), "zen-rep": zenodo(""),
           "figshare": figshare, "uk": lambda k: ckan("https://ckan.publishing.service.gov.uk", k), "de": lambda k: ckan("https://www.govdata.de/ckan", k),
           "ca": lambda k: ckan("https://open.canada.ca/data", k), "hdx": lambda k: ckan("https://data.humdata.org", k), "fr": gouv,
           "eu-es": eu("es"), "eu-it": eu("it"), "eu-pl": eu("pl"), "eu-cz": eu("cz"), "eu-gr": eu("gr"), "eu-eu": eu("eu"), "oapen": oapen}
MAIN = {"docx": "word/", "xlsx": "xl/", "pptx": "ppt/"}
MIME = {"odt": "text", "ods": "spreadsheet", "odp": "presentation"}


def good(kind, path):
    b = open(path, "rb").read(8)
    if kind == "rtf":
        return b.startswith(b"{\\rtf")
    if kind in ("doc", "xls", "ppt"):
        t = open(path, "rb").read()
        return b == OLE and {"doc": "WordDocument", "xls": "Workbook", "ppt": "PowerPoint Document"}[kind].encode("utf-16le") in t
    try:
        z = zipfile.ZipFile(path); n = z.namelist()
        if kind in MAIN:
            return "[Content_Types].xml" in n and any(x.startswith(MAIN[kind]) for x in n)
        m = z.read("mimetype").decode("latin-1")
        return "epub" in m if kind == "epub" else m.strip().endswith("opendocument." + MIME[kind])
    except Exception:
        return False


def one(kind, src):
    rng = random.Random("%d-%s-%s" % (SEED, kind, src)); log = []
    try:
        cand = SOURCES[src](kind)
    except Exception as e:
        return ["%s %s: catalogue failed %r" % (kind, src, e)], []
    cand.sort(key=lambda x: str(x[0])); rng.shuffle(cand); got, tried = [], 0
    for urls, pub, lic, title, lang in cand:
        if len(got) >= PER or tried > 25:
            break
        url = rng.choice(sorted(urls)); tried += 1
        fid = "%s-%s-%s" % (kind, src, hashlib.sha1(url.encode()).hexdigest()[:6]); d = os.path.join(O, "pool", kind, fid); p = os.path.join(d, fid + "." + kind)
        try:
            b = get(url)
            if not LO < len(b) < HI:
                continue
            os.makedirs(d, exist_ok=True); open(p, "wb").write(b)
        except Exception as e:
            log.append("%s %s" % (url, str(e)[:80])); continue
        if good(kind, p):
            got.append({"id": fid, "kind": kind, "src": src, "url": url, "publisher": pub, "licence": lic, "title": title, "lang": lang, "size": len(b), "path": p})
        else:
            os.remove(p); os.rmdir(d)
    return ["%s %s: %d candidates, %d tried, %d good" % (kind, src, len(cand), tried, len(got))] + log[:3], got


for kind in KINDS:
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda s: one(kind, s), SOURCES))
    allg, seen = [], set()
    for log, got in res:
        print("\n".join(log))
        for g in got:
            h = hashlib.sha1(open(g["path"], "rb").read()).hexdigest()
            if h not in seen:
                seen.add(h); allg.append(g)
    json.dump(allg, open(os.path.join(O, "pool", kind + ".json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("==", kind, len(allg), flush=True)
