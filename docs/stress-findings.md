# The old register of test findings: what each entry was

Until 2026-12-05 the problems that agents met in tests of the skill were kept in a register outside the repository,
`STRESS-FINDINGS.md`: an entry a problem, numbered as they were found. The register is gone. What it held went into
`ROADMAP.md`, `DECISIONS.md` and `tests/sites.md`, but comments in `scripts/` and `tests/` still name an entry by its
number, as `STRESS-FINDINGS 40`. This file is the key to those numbers and no more than that: nothing is added to
it, and a new comment names no entry. A problem found today goes to `ROADMAP.md`, and the page that showed it to
`tests/sites.md`.

Reading a row:

- The last column is what the register said when it was closed, not today's plan. "Put off to 0.6", "next version"
  and "later" were true then: what is planned now is in `ROADMAP.md`, and what was decided in `DECISIONS.md`.
- `KNOWN-ISSUES 420` and `row 420` name a row of the old `KNOWN-ISSUES.md` table, which
  `git show e4e3192:KNOWN-ISSUES.md` has whole. "See 43" and "with 87" name other entries of this table.
- "Not ours": the fault lay outside the skill. "By design": the skill does this on purpose.
- "Proposal only" marks the entries of the last round, 94 to 125: when each would be mended was proposed by that
  round's analysis and decided by no one.
- Where the entries came from: 1 to 17 the stress round for 0.5.0 (2026-11-28) and 18 to 21 the fixing of what it
  found; 22 to 39 the round for 0.5.1 (2026-11-29); 40 to 49 the round for 0.5.2 (2026-11-30); 50 to 59 the round for
  0.5.3 and 60 to 82 the two rounds for 0.5.4 (2026-12-01); 83 to 93 a second reading of those rounds' answers
  (2026-12-01), which saw what no entry had; 94 to 125 the blind test of 2026-12-03, an agent in another harness
  that did not know the skill was under test. `docs/agent-tests.md` says what a stress round is.

| # | The page | What went wrong | What the register recorded |
|---|---|---|---|
| 1 | SKILL.md | the SKILL_DIR placeholder was used but never defined, so readers guessed it | fixed in 0.5.0 |
| 2 | nvidia.com/en-us/geforce-now/memberships/ | ok with no prices (script-drawn, none in a real browser either) and a noscript "requires Javascript" line | prices not ours; noscript line fixed 0.5.3; region notice put off to 0.6 |
| 3 | shockbyte.com/minecraft-hosting | plan cards' prices missing from content.md, headings left empty | fixed in 0.5.2; cards dropped whole on other sites (Apex Hosting, Hetzner) put off to 0.6 |
| 4 | developer.aliyun.com/article/1199105 | no article body in any file (a Lake document inside a script string) | fixed in 0.5.1 |
| 5 | statistik.at Verbraucherpreisindizes_ab_1990.ods | the outline listed data rows as headings | fixed in 0.5.0 (outline titled "(line, first words)") |
| 6 | IRENA's capacity statistics PDF (2026) | the advice named PDF pages but the text had no page marks | fixed in 0.5.2 (a page's start is marked in the text) |
| 7a | IRENA's capacity statistics PDF (2026), the onshore wind table | the table came out one cell a line (space-grouped numbers were not counted) | fixed in 0.5.0 |
| 7b | jreast.co.jp/press/2026/20260409_ho02.pdf and IRENA's wind table | row spans lost: a car class spanning six rows, two countries in one row | put off to 0.6 |
| 7c | IRENA's highlights PDF (2026) | headline figures without their labels (an infographic) | by design; --screenshots for a model that looks |
| 8 | news.bloomberglaw.com/in-house-counsel/eu-rules-for-most-powerful-ai-models-go-into-effect-explained | paywalled page read ok with teasers of other articles put back | fixed in 0.5.1 |
| 9 | the answer's header | "+ N blocks of page.md" and "reader:" were not explained | fixed in 0.5.0 (SKILL.md, references/answer.md) |
| 10 | any page with pictures | the picture count changed between calls | by design (each answer downloads the pictures of the lines it prints), said in references/answer.md |
| 11 | youtube.com/watch?v=l8KftVPS0C4 | automatic captions with misheard figures, the description in no file | first-line warning fixed in 0.5.0; description in page.md fixed in 0.5.2 (the first cell said 0.6) |
| 12 | pmc.ncbi.nlm.nih.gov/articles/PMC3743901 | about 180 lines of NIH banner first, from a paid reader's markdown kept as given | not ours; HTTPS banner trimmed in 0.5.2; NIH's notice stays by design |
| 13 | --alternate on the Aliyun and NVIDIA pages | the header named the extractor alone, so one could not tell whether the browser ran | fixed in 0.5.0 ("(browser)" or "(server; browser's text no better)") |
| 14 | SKILL.md | advice: read as coming only on statuses other than ok; --from N not said | wording, fixed in 0.5.0 |
| 15 | statistik.at ODS time series | the newest months are the last rows and a sheet is read from the top | fixed in 0.5.2 (the outline names a long sheet's last 10 rows) |
| 16 | japanrailpass.net/purchase/price/ (and /en/) | each price table twice, once as raw HTML (colspan) | fixed in 0.5.1 |
| 17 | statistik.at VPI/HVPI page | "Historische Daten" empty: a list of links in a collapsed section was dropped | fixed in 0.5.1 |
| 18 | ilfattoquotidiano.it, two articles of 2026-11-21 | the extractor picked the site's long news feed over the short article | put off to 0.6 (measured first, a rule recommended) |
| 19 | es.wikipedia.org, an athlete's article (and Wikipedia's medal tables) | medal column empty after row 338's fix, the extractor's table has empty cells there | by design for now |
| 20 | pypi.org/project/requests | a first, broader rule for collapsed sections brought the sidebar in twice | not taken; the narrower rule stands |
| 21 | a Parool article behind myprivacy.dpgmedia.nl/consent | a redirect to a consent page read as ok with subscription text | fixed in 0.5.3 (blocked, the gate named; KNOWN-ISSUES 420) |
| 22 | steamcommunity.com/app/1091500 discussion threads | ok with Steam's content-filter gate as the text | by design (the gate's words are the text) |
| 23 | techpowerup.com/forums/threads/severe-micro-stutters-cyberpunk-2077-please-help.333291 | a bot-check page (37 words) read as ok | fixed in 0.5.2 (blocked: a challenge page) |
| 24 | nexusmods.com/cyberpunk2077/mods/14286?tab=posts | a removed mod read ok via Jina as 1 433 words of menus | fixed in 0.5.2 (not_found) |
| 25 | bloomberg.com, an ECB rate article of 2026-11-19 | paywall not seen when the server was blocked and a reader's copy was used | fixed in 0.5.2 (a reader's text showing a paywall prompt keeps the signal) |
| 26 | who.int/publications/i/item/9789240122482; data.gouv.fr's Paris 2024 dataset | file links (PDF, CSV, XLSX) only in page.md | put off: a files: row recommended, never built |
| 27 | any page whose improve: line names a paid reader | no word of its cost, read as against the rules | wording, marked 0.5.1 (small); the register records no outcome |
| 28 | cbr.ru decision pages (two) | a whole short page flagged "maybe a fragment: 26%" | fixed in 0.5.2 (crumbs rule); menus under 80 words also crumbs in 0.5.3 (with 42) |
| 29 | neon.com/docs/introduction/free-tier | a redirect to /plans shown by url: alone; the final address said "no saved copy" | fixed in 0.5.2 ("redirected from"; copy found) |
| 30 | neon.com/docs/introduction/plans | text addressed to AI assistants passed unflagged | put off: a marker was designed for 0.5.2 and never built |
| 31 | ecb.europa.eu euro reference rates; github.com Paris 2024 data repository; gog.com forum | site chrome first in the text | ECB clean (as 28); GitHub's hidden notice and GOG's banner stay, by design (KNOWN-ISSUES 423) |
| 32 | iris.who.int World Health Statistics PDF; arxiv.org/pdf/0907.3432 | header without converter, running header filling the outline, hard-wrapped lines, column joins | header and outline fixed 0.5.2; lines, columns 0.6 |
| 33 | youtube.com/watch?v=PZu6LyiZVbM | "subtitles en-US" read as of unknown origin | wording, marked 0.5.1 (small); the register records no outcome |
| 34 | SKILL.md | wording: 2 minutes vs 55 s, next: vs outline numbers, --chars least, server:markdown, outline title | marked 0.5.1 (small); the register records no outcome |
| 35 | the WHO's publication page; a Bloomberg article | a language select kept as a marker; a junk empty-image marker from a tracking beacon | fixed in 0.5.2 |
| 36 | the CLI | a repeated --from silently took the last | fixed in 0.5.2 (an ignored: line) |
| 37 | youtube.com/watch?v=PZu6LyiZVbM | channel and date not in the header, description not in page.md | fixed in 0.5.2 (video: line with channel and date; description in page.md) |
| 38 | Jina's texts (Nexus Mods, Bloomberg) | Jina's envelope (Title:, URL Source:) at the top of content.md | fixed in 0.5.2 |
| 39 | cbr.ru decision pages | the site's search box and a "was this page useful" line in the text | search box fixed in 0.5.2; the feedback line at the end stays |
| 40 | mcdonalds.com Big Mac pages (US, DE) | empty "Nutritional Information"; header said the browser's text was "no better" when the browser was refused (403) | fixed in 0.5.3 (names the refusal and --force-external) |
| 41 | ec.europa.eu Eurostat API (une_rt_m, SDMX-CSV) | CSV read as HTML, rows run into one line | fixed in 0.5.2 |
| 42 | opec.org/pr-detail/628-... and /623-... | whole releases flagged "maybe a fragment: 32%" | fixed in 0.5.3 (KNOWN-ISSUES 419, a menu under 80 words is a crumb) |
| 43 | pmc.ncbi.nlm.nih.gov/articles/instance/8387230/bin/...MOESM1_ESM.pdf | download-step stub ("Preparing to download") read empty | fixed in 0.5.3 (KNOWN-ISSUES 424); a 0.5.4 regression fixed; a second server ask left for later |
| 44 | cms.law, EUR-Lex GDPR, TripAdvisor, wanderlog.com, nature.com, PMC8371605, dataprotection.ie | menus, banners, a lone # heading first | cms.law, Wanderlog fixed 0.5.3-0.5.4; banners by design; EUR-Lex, TripAdvisor, .ie left |
| 45 | any read whose HTTP tier was blocked | improve: named the paid reader on whole ok reads too | fixed in 0.5.3 (KNOWN-ISSUES 415) |
| 46 | SKILL.md | wordings misread (--from "words", --alternate vs a 403, --force-external, --screenshots, "7 900 fits every tool", --file) | marked 0.5.3 (small); the register records no outcome |
| 47 | lib.ru | ok via Jina with the page's title in no file | fixed in 0.5.2 |
| 48 | the project's own code-fence check | failed because trafilatura glued the next paragraph to a closing fence | fixed in 0.5.2 (the test); blank line after a closing fence fixed in 0.5.3 |
| 49 | a web search restricted to reddit.com | the search provider refused the domain | not ours (the search service's) |
| 50 | eur-lex.europa.eu/eli/reg/2022/1925/2022-10-12/eng/pdf | a WAF challenge (HTTP 202, empty) sent the read to Jina's copy, words split | fixed in 0.5.4 (KNOWN-ISSUES 460); Articles in the outline only with --alternate |
| 51 | formula1.com/en/results/2026/drivers and two race results | driver and team cells only picture files, a table twice (hidden-class rule) | 0.5.4 (KNOWN-ISSUES 462); the register's cell records no outcome |
| 52 | baike.baidu.com, an article on a Song-dynasty reform | tables lost link text in cells, one table twice, site furniture | tables planned for 0.5.4, no outcome recorded; furniture by design |
| 53 | pmc.ncbi.nlm.nih.gov/articles/PMC5626001/ | picture count and size changed between reads; NIH banner first | by design (pictures fetched per answer); a "+N pictures" header put off; banner by design |
| 54 | who.int Q&A on RTS,S malaria vaccine; zh.wikipedia.org reform article | title and date missing at the top, no redirected-from line | title rule (row 425) too loose, to narrow; date later (KNOWN-ISSUES 429); redirect by design |
| 55 | espn.com/f1/standings | every flag marker says Italy, the standings twice | put off (small): each flag keeps its own alt; the copy is by design |
| 56 | fd.nl/financiele-markten/1617429/ecb-handhaaft-beleidsrente-op-2-5; Tagesspiegel | ok with no paywall signal, SVG text and an embed placeholder in the text | paywall, placeholder by design; SVG text put off; browser check |
| 57 | SKILL.md, references/video.md | wording: which engine is local, "(browser)", "outside the text:", the rows marker | fixed in 0.5.4 (rows 447, 448) |
| 58 | maangchi.com/recipe/tongbaechu-kimchi | the recipe's embedded video is in no line of content.md | put off: a [video - YouTube - id - title] marker planned |
| 59 | a domain-filtered web search, and the language of replies | the search refused domains; replies came in an unexpected language from outside the skill | not ours |
| 60 | bis.org/publications/202509-commentary-otc-derivatives | the body repeated as bogus footnote definitions after the real ones (defuddle) | put off to the next version (after 0.5.4) |
| 61 | bis.org triennial survey rpfx25-fx-tables-2.xlsx; ONS reference tables | a hidden sheet's 1.8 MB of add-in XML, long float digits, no converter in header | next version (after 0.5.4); rows marker later |
| 62 | ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceinflation/current | file links styled as buttons dropped, "Superseded files" empty | next version (after 0.5.4; row 462 as precedent) |
| 63 | premierleague.com/tables to /en/tables/premier-league | first read ok with menus only, the table drawn by script, no fragment line | next version (after 0.5.4) |
| 64 | premierleague.com/en/tables/premier-league with --alternate | each row on two lines, the form column empty (aria-label) | later; the site's screen-reader key text by design |
| 65 | emol.com/noticias/Economia/2026/10/28/1215455/fed-tasas-interes-estados-unidos.html | paragraphs twice, accentless and accented (entities lost by html2text) | fixed in 0.5.4 (row 434, as 89 says) |
| 66 | federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm | a whole release flagged "maybe a fragment: 20%", the answer began with menus | later (limit of row 419's rule) |
| 67 | x.com/federalreserve | a profile gives only its newest four posts, an older post not reached | by design (the post's address or a search is needed); check in a real browser |
| 68 | legislation.gov.uk/ukpga/2025/26/part/1 and /section/2 | headings run together without spaces, outline 18 of 193 headings, pop-ups in the text | later (spaces); outline and pop-ups by design |
| 69 | bis.org/press/p250930.htm; gov.uk Renters' Rights Act guide; kotobank.jp/word/寛政の改革 | h1 not put on top when its words are scattered in the body | later (row 425's loose test) |
| 70 | SKILL.md, references/video.md | wording: server:markdown, main, defuddle, "search page.md first", ignored: | next version (after 0.5.4; row 447); the rest by design |
| 71 | ja.wikipedia.org/wiki/寛政の改革; kotobank.jp/word/寛政の改革 | next: for an escaped address printed an IRI with --dir, which was refused | the refusal not ours; cache key as URI form later (row 294) |
| 72 | bis.org/statistics/rpfx25_fx_annex.pdf | header showed the archive stamp twice glued to the engine, no converter | later (small); status ok with archive advice by design |
| 73 | britannica.com/event/Kansei-reforms, kotobank, emol.com, federalreserve.gov, docs.rs, users.rust-lang.org | site furniture in the text | by design (rows 54, 423); raw iframes later with 58 |
| 74 | espn.com/nba/standings (and its conference view, africa.espn.com) | no standings, only tab markers: the panel was lost under a "shown" marker | fixed in 0.5.4 (KNOWN-ISSUES 466) |
| 75 | youtube.com/watch?v=AeQkLAXuUXA and ?v=VGZ7PUivHXg | an Arabic dub's captions chosen for an English video, header said "the video's own" | fixed in 0.5.4 (KNOWN-ISSUES 467); asking every dub's track still planned |
| 76 | digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai | the first answer ended on a heading with its paragraph in the next | fixed in 0.5.4 (KNOWN-ISSUES 468) |
| 77 | postgresql.org/docs/18/sql-insert.html; africa.espn.com/nba/table/_/group/conference | answers cut after a term line or a table's title, the rest in the next answer | later (small, measured) |
| 78 | lifeder.com/reformas-borbonicas; census.gov/retail/sales.html and its xlsx | ok via Jina with no line saying why (timeout, 403) | next version (after 0.5.4), small, with 87 |
| 79 | britannica.com/place/Latin-America/The-Bourbon-reforms | the main text led by 275 lines of the whole topic's contents | later (row 3's gate) |
| 80 | iea.org/reports/global-ev-outlook-2026/trends-in-electric-cars; academia-lab.com/enciclopedia/reformas-borbonicas | icon titles ("Chevron down 16", ligature names) in headings | later (row 337) |
| 81 | observador.pt/especiais/... | a site's own Markdown: front matter and menus first, the article's JSON-LD after it | later, with 86 |
| 82 | nba.com/standings?GroupBy=conf; youtube.com/watch?v=v4AQSL3dHOs | advice overpromised a public reader, and mixed a private video's cause with a cookie step | next version (after 0.5.4; row 447), with 70 |
| 83 | opec.org/pr-detail/628-29-november-2026.html and /623-... | a script string taken for the headline at line 1 (a 0.5.4 regression) | fixed in 0.5.4 (KNOWN-ISSUES 464) |
| 84 | pmc.ncbi.nlm.nih.gov/articles/instance/8387230/bin/41586_2021_3819_MOESM1_ESM.pdf (see 43) | the stub read ok once the headline went on top (a 0.5.4 regression) | fixed in 0.5.4 (KNOWN-ISSUES 465) |
| 85 | news.bloomberglaw.com/in-house-counsel/eu-rules-for-most-powerful-ai-models-go-into-effect-explained (see 8) | one sentence in seven paragraphs, each link on its own line | next version (after 0.5.4); cause not found |
| 86 | cms.law/en/deu/publication/gdpr-enforcement-tracker-report/numbers-and-figures (see 44) | the site's front matter kept as lines of the text | later, with 81 |
| 87 | a Parool article behind DPG's consent redirect (see 21) | the advice words a reader's copy as the server's text | next version (after 0.5.4), with 78 and 82 |
| 88 | pmc.ncbi.nlm.nih.gov/articles/PMC3743901 through Jina (see 12) | every heading carries an empty link | later |
| 89 | emol.com/.../fed-tasas-interes-estados-unidos.html (see 65), page.md | a space inside an accented surname in bold | fixed in 0.5.4 (KNOWN-ISSUES 469) |
| 90 | pypi.org/project/requests/ (see 20) | 162 identical picture markers, a hidden section three times | later |
| 91 | pypi.org/project/requests (no trailing slash) | blocked by a "Client Challenge" while the address with the slash read whole | later; cause not found |
| 92 | formula1.com/en/results/2026/drivers and the race results (see 51) | a name glued to its three-letter code | later (rows 451, 462) |
| 93 | ecb.europa.eu/stats/.../euro_reference_exchange_rates (see 31) | "maybe a fragment: 21%" and menus shown for a page that is one whole table | later, with 66 |
| 94 | long pages read through an agent host | the host hid the middle of long answers, so one claim rested on hidden text; first reads asked 20 000 characters | next version (host's limits in references/answer.md); calls open |
| 95 | arxiv.org/abs/ pages (2602.11988, 2512.08296, 2503.13657, 2307.03172) | the answer names no full text, so papers stayed at the abstract | later (small): advice naming arxiv.org/html/ID; proposal only |
| 96 | platform.claude.com optimizing-for-cost-and-intelligence; code.claude.com/docs/en/hooks; docs.cline.bot memory-bank | picture alt cut at about 60 characters, chart figures lost | next version; proposal only |
| 97 | docs.cline.bot memory-bank; code.claude.com/docs/en/hooks | picture addresses with backslash-escaped ")" or "&" cut or fetched wrong (404, 400) | next version (small); proposal only |
| 98 | platform.claude.com (three pages) | MDX tags (Frame, Note, Accordion) left in the site's own Markdown | by design for now; maybe later with 81 and 86; proposal only |
| 99 | code.claude.com, docs.cline.bot, cursor.com rules, docs.devin.ai | fence info strings, &#x20;, a hosting footer and dead anchors in the site's Markdown | by design; proposal only |
| 100 | learn.chatgpt.com/codex/guides/agents-md | an opening fence glued to prose, and trafilatura chosen over a better defuddle text | next version (after 0.5.4); proposal only |
| 101 | learn.chatgpt.com/codex/guides/agents-md | a folder tree written as "- ## services/" with empty bullets | later (small); proposal only |
| 102 | learn.chatgpt.com (any trafilatura text) | link addresses missing from the text (links off) | by design for now; a line in references/engines.md later; proposal only |
| 103 | trychroma.com/research/context-rot; gemini-cli GEMINI.md; aiganak.com; a GitHub README | defuddle turns every h1 into h2, so sections and their parts share a level | next version (after 0.5.4); proposal only |
| 104 | gemini-cli GEMINI.md; claude.com fold-subagents; anthropic.com building-effective-agents | sibling sub-items indented deeper and deeper (defuddle's list rule) | next version (after 0.5.4); proposal only |
| 105 | trychroma.com context-rot; arize.com; dev.to | code-toolbar words ("plaintext", "Copy Code") around fences | later, measured; proposal only |
| 106 | aiganak.com; tokensave.app | a read-only textarea's embed code written as one unfenced line | later (small); proposal only |
| 107 | tianpan.co (an ADR article); agents.md | a References list after the article only in page.md; a list of links lost | later, measured; proposal only |
| 108 | thoughtsre.com (ADR lifecycle) | a folder tree as one line, its newlines coming from CSS only | later, measured; proposal only |
| 109 | agents.md | code lines in divs inside a pre run together into one line | next version (small); proposal only |
| 110 | dev.to (an ADR article) | two comments put back after the article's footer as if they were its text | next version (after 0.5.4); proposal only |
| 111 | a GitHub README (token-tax-index) | author paragraph under the wrong heading, License section missing (defuddle) | later; proposal only |
| 112 | arXiv HTML 2410.15553, 2512.08296, 2507.11538, 2307.03172, 2502.04688, 2507.11882, 2503.07539 | paragraphs twice, raw math in cells | next version (after 0.5.4): a math pre-pass (rows 469, 54); proposal only |
| 113 | arXiv HTML 2507.11882, 2503.13657, 2602.11988 | code listings with a stray arrow line, no fence, flat indent | next version (after 0.5.4); proposal only |
| 114 | arXiv HTML pages, arxiv.org/abs/2512.08296, 2503.13657, 2307.03172 | an announcement banner with a decorative icon, and a skip link, first | later, measured (row 423 untouched); proposal only |
| 115 | arXiv HTML (nine papers) | "## References" empty while its entries stand as [^n] definitions elsewhere | later (small); proposal only |
| 116 | arXiv HTML 2611.09802, 2410.15553 and a third (address uncertain) | author notes inside the title heading, note content lost | later, with the pre-pass; proposal only |
| 117 | arXiv HTML (three papers) | figure text boxes written as glued runs | later, with the pre-pass; proposal only |
| 118 | arXiv HTML 2503.13657, 2307.03172 | a 75-line contents list before authors and abstract | later (row 337's trim); proposal only |
| 119 | arXiv HTML, the M-IFEval paper | the heading "Appendix C Failure Examples" and its sentence dropped | later, measured; proposal only |
| 120 | arXiv HTML 2512.08296, 2602.11988 | a table inside a figure flattened to prose | later; proposal only |
| 121 | arXiv HTML 2307.03172 | figures drawn as object SVGs get no picture marker | later, measured; proposal only |
| 122 | anthropic.com context-engineering and multi-agent-research; claude.com building-multi-agent | words glued where the source has an empty emphasis holding a space | next version (small); proposal only |
| 123 | anthropic.com/engineering/effective-harnesses-for-long-running-agents | a div-based table lost its header cells, 12 bare paragraphs | later, measured; proposal only |
| 124 | anthropic.com/engineering/effective-harnesses-for-long-running-agents | a footnote reference mark dropped, the note's number glued to its text | later (low); proposal only |
| 125 | an anthropic.com research article with quoted model output (the register gives no address) | emphasis ending in a line break left unclosed | later (low), measured; proposal only |
