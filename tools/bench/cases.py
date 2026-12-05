"""The acceptance bench's cases (tools/bench/accept.py): a public page each, with a fact that a reader of the page can
check, or the honest status of a page that walls, charges or is gone.

    dict(id=..., url=..., any=[the fact's words, any of them], verdict=[statuses that are right])
    dict(id=..., url=..., min_chars=N)

`any` holds words as a browser shows them (a link's text, no Markdown). `verdict` marks a case whose right answer is
a status; reaching the fact through some tier is right too. `min_chars` marks a case whose page is not known to the
bench, only its kind: it is right when the status is ok and the text holds that many characters at least.

BENCH: the pages the skill was built and tuned on. HOLDOUT: pages no heuristic was tuned on, picked on 2026-11-07
(news and forum threads the third item of their feed; each fact taken from what a real Chrome showed, from the second
half of the text where there is one; the documents' facts checked with pymupdf, zipfile and openpyxl).
"""
import os

# A Google Doc shared by link: its address stays out of the repository (a document id in a public file is a public
# document). Unset, the case is left out. Its text is whatever the document holds: the case checks that it was read
# as a document, not a sign-in page or a stub, by its status and a floor of characters (the maintainer's holds about
# 11 900).
GDOC = os.environ.get("READ_PAGE_TEST_GDOC", "")
GDOC_MIN_CHARS = 2000

BENCH = [
    dict(id="docsify_hash", url="https://docsify.js.org/#/quickstart", any=["docsify init ./docs"]),
    dict(id="firecrawl_docs", url="https://docs.firecrawl.dev/features/fast-scraping", any=["172800000"]),
    dict(id="libru", url="http://lib.ru/", any=["Библиотека Максима Мошкова"]),
    dict(id="arxiv_pdf", url="https://arxiv.org/pdf/1706.03762", any=["Attention Is All You Need"]),
    dict(id="arxiv_abs", url="https://arxiv.org/abs/1706.03762", any=["dominant sequence transduction models"]),
    dict(id="youtube", url="https://www.youtube.com/watch?v=jNQXAC9IVRw", any=["trunks"]),
    dict(id="python_ppt_gone", url="https://www.python.org/doc/essays/ppt/", any=["In this directory I place slides"]),
    dict(id="npm", url="https://www.npmjs.com/package/trafilatura", any=["Fast and accurate web content extraction"]),
    dict(id="npm_digit_slug", url="https://www.npmjs.com/package/oauth2-server", any=["OAuth2", "oauth2"]),
    dict(id="hn", url="https://news.ycombinator.com/item?id=8863", any=["My YC app: Dropbox"]),
    dict(id="pypi", url="https://pypi.org/project/trafilatura/", any=["requires_python", ">=3."]),
    dict(id="cf_workers", url="https://developers.cloudflare.com/workers/", any=["Cloudflare Workers"]),
    dict(id="wikipedia", url="https://en.wikipedia.org/wiki/Web_scraping", any=["web harvesting"]),
    dict(id="wiki_digit_slug", url="https://en.wikipedia.org/wiki/Windows_11_version_history", any=["version history", "Windows 11"]),
    dict(id="ru_cyrillic_url", url="https://ru.wikipedia.org/wiki/Веб-скрейпинг", any=["скрейпинг"]),
    dict(id="so", url="https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster-than-processing-an-unsorted-array", any=["branch prediction", "Branch prediction"]),
    dict(id="so_digit_slug", url="https://stackoverflow.com/questions/2018026/what-are-the-differences-between-the-urllib-urllib2-urllib3-and-requests-module", any=["urllib3"]),
    dict(id="medium_hex_slug", url="https://medium.com/@karpathy/software-2-0-a64152b37c35", any=["neural networks", "Software 2.0"]),
    dict(id="github_repo", url="https://github.com/microsoft/markitdown", any=["MarkItDown"]),
    dict(id="github_issue", url="https://github.com/python/cpython/issues/100000", any=["cpython", "CPython", "Python"]),
    dict(id="x_post", url="https://x.com/jack/status/20", any=["just setting up my twttr"]),
    dict(id="opennet_koi8", url="http://www.opennet.ru/", any=["OpenNet"]),
    dict(id="samlib_mixed", url="http://samlib.ru/", any=["Самиздат", "Журнал"]),
    dict(id="aozora_sjis", url="https://www.aozora.gr.jp/cards/000148/files/773_14560.html", any=["こころ", "夏目漱石"]),
    dict(id="vimeo_not_video", url="https://vimeo.com/about", any=["Vimeo"]),
    dict(id="docx", url="https://calibre-ebook.com/downloads/demos/demo.docx", any=["Demonstration of DOCX support"]),
    dict(id="rfc_txt", url="https://www.rfc-editor.org/rfc/rfc2616.txt", any=["Hypertext Transfer Protocol"]),
    dict(id="html_spec_big", url="https://html.spec.whatwg.org/multipage/parsing.html", any=["tree construction", "Tree construction"]),
    dict(id="dead_host_archived", url="http://www.dmoz.org/", any=["DMOZ", "dmoz", "Directory"]),
    # verdict cases: the fact is the honest status
    dict(id="v_login", url="https://github.com/settings/profile", verdict=["login_required"], any=["Sign in"]),
    dict(id="v_404", url="https://en.wikipedia.org/wiki/Nonexistent_page_zzqx_123", verdict=["not_found"], any=[]),
    dict(id="v_503", url="https://httpbin.org/status/503", verdict=["error", "empty"], any=[]),
    dict(id="v_slow", url="https://httpbin.org/delay/30", verdict=["error", "empty"], any=[]),
]
if GDOC:
    BENCH.append(dict(id="google_doc", url=GDOC, min_chars=GDOC_MIN_CHARS))

HOLDOUT = [
    dict(id="h_sqlite_with", url="https://www.sqlite.org/lang_with.html", any=["iter<28"]),
    dict(id="h_django_queries", url="https://docs.djangoproject.com/en/5.1/topics/db/queries/",
         any=["no built-in method for copying model instances"]),
    dict(id="h_ts_narrowing", url="https://www.typescriptlang.org/docs/handbook/2/narrowing.html",
         any=["prototype chain of x contains Foo.prototype"]),
    dict(id="h_man_epoll", url="https://man7.org/linux/man-pages/man7/epoll.7.html",
         any=["continuously read/write a file descriptor until"]),
    dict(id="h_bash_expansion", url="https://www.gnu.org/software/bash/manual/html_node/Shell-Parameter-Expansion.html",
         any=["Substring indexing is zero-based"]),
    dict(id="h_weng_agents", url="https://lilianweng.github.io/posts/2023-06-23-agent/", any=["constructive self-criticism"]),
    dict(id="h_patio11", url="https://www.kalzumeus.com/2012/01/23/salary-negotiation/",
         any=["the position has been open for six months"]),
    dict(id="h_mtlynch_go", url="https://mtlynch.io/notes/go-must-create-pattern/", any=["I write an additional helper called"]),
    dict(id="h_github_blog", url="https://github.blog/engineering/architecture-optimization/inside-githubs-new-git-storage-architecture/",
         any=["Every update is a conditional write against that blob"]),
    dict(id="h_guardian", url="https://www.theguardian.com/world/2026/nov/04/british-healthcare-worker-ebola-evacuated-drc-to-uk-document-shows",
         any=["geographic extension of this outbreak is unprecedented"]),
    dict(id="h_npr", url="https://www.npr.org/2026/11/06/nx-s1-6028828/global-health-usaid-trump-democrats-congress",
         any=["Zimbabwe lost U.S. global health aid"]),
    dict(id="h_lenta", url="https://lenta.ru/news/2026/11/06/v-rossii-zayavili-o-krahe-es-i-nato/",
         any=["система безопасности в Европе без участия России"]),
    dict(id="h_spiegel_paid", url="https://www.spiegel.de/politik/deutschland/ilse-aigner-csu-politikerin-soll-erste-praesidentin-der-bundesrepublik-werden-a-9b1044f7-38e6-4d2b-98b3-ff3684d399f9#ref=rss",
         any=["Nach zwölf Männern und 78 Jahren"], verdict=["blocked", "login_required"]),
    dict(id="h_lemonde_paid", url="https://www.lemonde.fr/international/article/2026/11/06/en-afghanistan-les-avocats-face-a-la-justice-talibane-depuis-quand-les-femmes-exercent-elles-comme-avocat_6807833_3210.html",
         any=["deux témoins capables de se porter garants"]),
    dict(id="h_elpais", url="https://elpais.com/us/2026-11-06/trump-nombra-al-arquitecto-de-su-politica-migratoria-stephen-miller-como-nuevo-jefe-de-gabinete-de-la-casa-blanca.html",
         any=["mi último día como jefa de Gabinete"]),
    dict(id="h_heise", url="https://www.heise.de/news/Neue-Datenschutzklausel-bei-M365-sorgt-fuer-Verwirrung-11516122.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag",
         any=["nichts an der grundsätzlichen Rollenverteilung"]),
    dict(id="h_pydiscuss", url="https://discuss.python.org/t/generalised-method-based-augmented-assisgnment/109908",
         any=["helper functions are not difficult to write"]),
    dict(id="h_lobsters", url="https://lobste.rs/s/jmdchp/what_are_you_doing_this_weekend", any=["re-playing an NES game I love"]),
    dict(id="h_unix_se", url="https://unix.stackexchange.com/questions/4126/what-is-the-exact-difference-between-a-terminal-a-shell-a-tty-and-a-con",
         any=["Linux kernel engineers consistently use the word"]),
    dict(id="h_govuk_tax", url="https://www.gov.uk/income-tax-rates", any=["dividend income, if you own shares in a company"]),
    dict(id="h_sep", url="https://plato.stanford.edu/entries/consciousness/",
         any=["enhanced understanding of the mental states of other minded creatures"]),
    dict(id="h_pubmed_wall", url="https://pubmed.ncbi.nlm.nih.gov/22745249/", any=["dual-RNA"], verdict=["blocked"]),
    dict(id="h_steam", url="https://store.steampowered.com/app/620/Portal_2/", any=["over 70 industry accolades"]),
    dict(id="h_runoob_zh", url="https://www.runoob.com/python3/python3-basic-syntax.html", any=["数字有四种类型"]),
    dict(id="h_qiita_ja", url="https://qiita.com/yuji-arakawa/items/1c6d0ae4400ca2b4bae3", any=["生成SQLが参照できる表・ビューを制限します"]),
    dict(id="h_namu_ko", url="https://namu.wiki/w/Python", any=["Colab도 Jupyter 기반이다"], verdict=["blocked"]),
    dict(id="h_vue_guide", url="https://vuejs.org/guide/essentials/reactivity-fundamentals.html",
         any=["discussed in more details in the Reactivity in Depth section"]),
    dict(id="h_bsky", url="https://bsky.app/profile/jay.bsky.team", any=["Chief Innovation Officer"]),
    dict(id="h_crunchbase", url="https://www.crunchbase.com/organization/anthropic", any=["Daniela Amodei"], verdict=["blocked"]),
    dict(id="h_irs_w4", url="https://www.irs.gov/pub/irs-pdf/fw4.pdf", any=["Multiple Jobs Worksheet"]),
    dict(id="h_bert_pdf", url="https://arxiv.org/pdf/1810.04805", any=["Masked LM and the Masking Procedure"]),
    dict(id="h_epub", url="https://www.gutenberg.org/ebooks/1342.epub.noimages", any=["the means of uniting them"]),
    dict(id="h_xlsx", url="https://go.microsoft.com/fwlink/?LinkID=521962", any=["Carretera"]),
    dict(id="h_youtube", url="https://www.youtube.com/watch?v=dQw4w9WgXcQ", any=["gonna give you up", "Gonna give you up"]),
    dict(id="hv_gitlab_login", url="https://gitlab.com/-/user_settings/profile", verdict=["login_required", "blocked"], any=[]),
    dict(id="hv_github_404", url="https://github.com/python/cpython/blob/main/no-such-file-zzqx.txt", verdict=["not_found"], any=[]),
    dict(id="hv_410", url="https://httpbin.org/status/410", verdict=["not_found"], any=[]),
]
