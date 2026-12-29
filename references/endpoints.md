# Machine-readable versions of a page (cheaper than the HTML)

`readpage.py` already asks for these where it can: it sends `Accept: text/markdown` first on every request, and
reads five sites through their APIs by itself ([answer.md](answer.md#privacy-and-the-network) says which, and which
flag each needs). This list is for fetching a page without Python (SKILL.md's "Without Python"), and for a caller
who wants a site's data rather than its page.

Many docs sites answer `Accept: text/markdown` with clean Markdown: `developers.cloudflare.com` 7 KB instead of
330 KB of HTML, `docs.github.com` 24 KB instead of 154 KB.

| Kind | URL |
|---|---|
| docs page, Markdown | the same URL with `Accept: text/markdown`, or `PAGE.md`, or the site's `llms.txt` |
| GitHub file | `https://raw.githubusercontent.com/OWNER/REPO/HEAD/PATH` |
| GitHub issue | `https://api.github.com/repos/OWNER/REPO/issues/N` |
| npm package | `https://registry.npmjs.org/PACKAGE/latest` (or `/VERSION`), and the README from its `dist.tarball`; the bare `/PACKAGE` is 7-15 MB for react or typescript and has no README for them |
| PyPI package | `https://pypi.org/pypi/PACKAGE/json` |
| Wikipedia | `https://en.wikipedia.org/w/index.php?title=TITLE&action=raw` |
| Stack Exchange | `https://api.stackexchange.com/2.3/questions/ID?site=stackoverflow.com&filter=!.JVKLOvYtON4yuITFA4P6jj1e9231`: the question, every answer and comment in one request; `answers/ID/questions?…` for an answer's number |
| Hacker News | the page itself, `https://news.ycombinator.com/item?id=ID`, has the whole tree, a comment's depth in `indent`; `https://hacker-news.firebaseio.com/v0/item/ID.json` is one item, without its replies' texts |
| arXiv | `https://arxiv.org/html/ID`, `https://export.arxiv.org/api/query?id_list=ID` |
| X / Twitter | `https://api.fxtwitter.com/2/conversation/ID`: the post, the thread before it, some 30 replies a page (`?cursor=`) (the account name is not needed, so it is not sent) - a public service, not X's own: the skill asks it only with `--allow-external` |
| PubMed | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=PMID&retmode=xml` (below) |
| Google Docs | `https://docs.google.com/document/d/ID/export?format=docx` - the skill's own path (docx keeps the document's pictures; `?format=txt` is plain text without them) |
| Google Sheets | `https://docs.google.com/spreadsheets/d/ID/export?format=xlsx` (`?format=csv` for one sheet) |
| Google Slides | `https://docs.google.com/presentation/d/ID/export?format=pptx` |

PubMed's record comes from NCBI's E-utilities: the citation, authors, abstract, identifiers and MeSH terms. A book's
record (StatPearls, GeneReviews) comes from the same call as `PubmedBookArticle`; `rettype=abstract&retmode=text`
gives plain text.

These endpoints answer with the page's own data: quoting them is quoting the page.

The skill rewrites a Google document's `/edit` address to its `/export?format=…` form by itself, for
`docs.google.com` and `drive.google.com`. A redirect to `accounts.google.com`, or a `Sign in` title, means the
document is private: the skill answers `login_required`, and SKILL.md's "When nothing works" says what to do.
