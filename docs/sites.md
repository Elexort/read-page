# Site registry

Pages the skill was found to read wrong, each with what a read of it must give, and pages kept as the reference of
a capability. How many of the first are read right is the project's measure of improvement.

- **A row gets in** when a test or a user finds a page read wrong, or when a page stands for a capability (the last
  table). It stays when the page is read right: it is then the check that the page stays so.
- **A row is checked by hand** with the paid readers' keys unset: `python -X utf8 scripts/readpage.py URL
  --allow-external`, then the answer and the page's folder (`content.md`, `page.md`) held against "A read must give".
  Pages change: a figure in a row is the one of the day it was checked.
- **State**: `read right`; `not yet` (the skill's own fault, still open; where the mend is planned, `ROADMAP.md` has
  it); `by design` (the row says what a read gives, and why it stays); `not ours` (the site's own doing, or a page
  that is gone). A page with one part still open is `not yet`. **Checked with** is the version that last read the
  page; `0.5.4` covers the candidate it was pinned from, and the fixes made between the two were checked on the pages
  they mend.
- **The rows of each state are counted** from the repository's root:

  ```
  python -X utf8 -c "import collections; print(collections.Counter(l.rsplit('|', 3)[1].strip() for l in open('docs/sites.md', encoding='utf-8') if l.rsplit('|', 3)[1:2] and l.rsplit('|', 3)[1].strip() in ('read right', 'not yet', 'by design', 'not ours')))"
  ```

## Statuses, walls and redirects

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `techpowerup.com/forums/threads/severe-micro-stutters-cyberpunk-2077-please-help.333291` | `ok`, 37 words: "Automated bot check in progress" | `blocked`: a challenge page, "Automated bot check in progress" | read right | 0.5.4 |
| `nexusmods.com/cyberpunk2077/mods/14286?tab=posts` | `ok` through a reader: 1 433 words of menus, the reader's envelope on top | `not_found`: the text says the mod was removed; no `Title:` or `URL Source:` line | read right | 0.5.4 |
| `bloomberg.com/news/articles/2026-11-19/ecb-s-nagel-says-december-rate-hike-would-send-clear-signal` | `ok` through a reader after the server's 403, no word of the paywall; a marker `[img #2 · not downloaded: empty · Image 6]` | after the server's 403, the paywall's line with "unlimited access" quoted; no `[img … empty]` marker. The server let the article through when read again: the reader's path was checked on the saved copy | read right | 0.5.4 |
| `steamcommunity.com/app/1091500/discussions/7/603021130830194332` and two more threads | `ok`, 210 words: menus and Steam's content filter | `ok`, the filter's words ("THIS GAME CONTAINS CONTENT YOU HAVE ASKED NOT TO SEE") as the text: no rule for one site's gate | by design | 0.5.4 |
| `parool.nl` articles that redirect to `myprivacy.dpgmedia.nl/consent` | `ok`, 1 640 words of the consent page's subscription texts; with a reader's copy, `url:` and `advice:` disagree on whose text it is | `blocked`, "a consent page", where the gate's text would be the answer; the article where the browser or a reader gets it; the advice on a reader's copy says whose text it is | not yet | 0.5.4 |
| `neon.com/docs/introduction/free-tier` | a redirect said by `url:` alone; the final address found no saved copy | `url: https://neon.com/docs/introduction/plans (redirected from /docs/introduction/free-tier)`; `/plans` with `--from 20` answers from the cache | read right | 0.5.4 |
| `pmc.ncbi.nlm.nih.gov/articles/instance/8387230/bin/41586_2021_3819_MOESM1_ESM.pdf` | `empty` on a "Preparing to download" step page, the PDF only on the next read; the 0.5.4 candidate read the stub `ok` | never `ok` on the stub; `ok · document` where the step tells of its download, else `empty` and the PDF on the next read; `blocked`, the wall named, when PMC shows its reCAPTCHA | not yet | 0.5.4 |
| `pypi.org/project/requests` (no slash) | `blocked`, "Client Challenge", while the address with its slash read whole | `ok`, as with the slash: `url:` has the slash | read right | 0.6.0 |
| `www.reddit.com/r/…/comments/…`, any thread | `ok` on 35 to 52 words of a form with a captcha, "Prove your humanity" (HTTP 200) | the whole thread, who said what to whom; today the post and the comments its page holds at first, 25 of 128, 728 and 22,709, through the browser in 8-11 s, some without their names, two run into one, with the line "the page counts 364 comments and the text holds about 21 of them" (`ROADMAP.md`, particular-sites); without a browser `blocked`: "a form that asks for a captcha and nothing else" | not yet | 0.6.0 |
| `x.com/federalreserve` | `ok`: the profile's four newest posts; the post the task wanted not among them | `ok`, the newest posts the server's page holds; a post is read by its `/status/` address. A signed-out visitor's browser shows the profile and its posts with their counts, more of them on scrolling, and a post's replies once the post is opened (seen 2026-12-06) | by design | 0.5.4 |
| `en.wikipedia.org/wiki/Mirmi/`, any article of a Wikimedia wiki with a slash too many | `not_found` | `ok`, the article: `url:` without the slash | read right | 0.6.0 |
| `npmjs.com/package/…` | 403 to every client | `ok`, the package's page | read right | 0.4.1 |
| `stackoverflow.com/questions/…` | 403 | `blocked` with advice; with `--allow-external` the question through a reader | read right | 0.4.1 |
| `python.org/doc/essays/ppt/` | a 404 with a long frame read `ok` | `not_found`, its text given | read right | 0.4.1 |
| `kakprosto.ru/kak-116055/…` | a 404, no word of the archive | `not_found`, the archive's copy named | read right | 0.4.1 |
| `tbank.ru/invest/…` | a certificate error | `not_found`: a real 404, read past the certificate | read right | 0.4.1 |
| `truevalue.com/diy-projects/maintenance-and-repair/how-to-fix-a-leaky-faucet/` | HTTP 406 to a client that is not a browser; the text through a reader alone | the article; today `error`, HTTP 406, no browser tried | not yet | 0.5.4 |
| `unetway.com/blog/kak-vklyucit-ssh-v-ubuntu-2004` | a certificate error, then a script's app of 28 characters | `ok`, the post; today `empty`, the browser's page stays at "Redirecting... Loading" | not yet | 0.5.4 |
| `sberbank.ru/…/selfinvest/etf` | a certificate error, then a 21 s timeout or an empty 200 | the host is unstable from the test machine: network filtering, not the skill | not ours | 0.4.1 |
| `medium.com/@adbar/trafilatura` (removed: "PAGE NOT FOUND", 404 over four stories to read instead) | `ok`, then `blocked` for the script that Cloudflare puts on every page of the site; now `ok`, 324 words, those first | `not_found` | not yet | 0.6.0 |
| `velosite.ru` | `--allow-external` crashed with no output after 102 s | `error` with a manifest, in about 20 s: the host answers neither the skill nor a browser from the test machine | not ours | 0.4.1 |
| `bikepremier.ru` | 62 characters: "Site under construction" | the placeholder is the page | not ours | 0.4.1 |
| `www.fedlex.admin.ch/eli/cc/2022/491/en` (and `/de`) | `ok`, 205 words: a notice in five languages that the site needs JavaScript; no browser tried | the act, about 99 KB, by the browser on the first read; the title `Federal Act on Data Protection`, its words apart | not yet | 0.5.5 |
| `ratings.fide.com/top.phtml?list=men` | `ok`, "284 words": one heading, twelve `[tab · loads on click, not extracted]` and pictures; no browser tried | the table of 100 players under `[tab · shown · STANDARD TOP PLAYERS]` on the first read, its last rows named "of 100" | not yet | 0.5.5 |
| `www.reuters.com/technology/`, `wsj.com` articles | `login_required`, "this page needs an account": the site's HTTP 401 to a client that is no browser, "Please enable JS and disable any ad blocker" | `blocked`, the wall named; no advice about an account | read right | 0.6.0 |
| an old article of a magazine whose address goes to the site's home page (question n2) | `ok`, the home page's text, the archive left to the agent | the archive's copy of the article, its date in the first line | read right | 0.6.0 |
| an Instagram post that is not there (question n1) | `ok` through a reader: the site's sign-in form, or its name over two pictures | `not_found`, "Post isn't available"; `login_required` where only the sign-in form comes | read right | 0.6.0 |
| an adviser's own page behind a Cloudflare challenge, 179 words | `blocked`, "no flag opens this page", though the reader's copy was whole | `ok`, the reader's copy, said to be one | read right | 0.6.0 |
| short pages of sites under a guard: `huggingface.co/hf-internal-testing/tiny-random-BertModel` (223 words); `inkl.com/news/machete-man-threatened-to-chop-up-neighbour` (gone) | `blocked`, "a challenge in the page markup": the script that AWS's and Cloudflare's guards put on every page | `ok`; `not_found` | read right | 0.6.0 |
| a post whose comments the question is about, its site behind a wall (question w1) | `ok` through a reader, the article without its 12 comments and no word of them | the advice says that comments may be missing and names the archive's address, whose copy has them; `blocked` where the readers are refused too | read right | 0.6.0 |

## An article's text: what is kept and what is dropped

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `developer.aliyun.com/article/1199105` | no article body: a document in a script string that the viewer did not draw | `ok · defuddle`; the traceback and the three PATH entries each in a code block in `content.md`; no fragment line | read right | 0.5.4 |
| `docs.python.org/3/library/csv.html` | `ok` without the names of 14 of its 19 definitions (`csv.get_dialect(name)`, `class csv.DictReader(…)`, `csv.QUOTE_ALL`), their texts left standing; words that are links gone from a sentence, "The `csv` module's and objects read" | each name above its text; "The csv module's `reader` and `writer` objects read" | not yet | 0.5.5 |
| `nvidia.com/en-us/geforce-now/memberships/` | `ok` with no prices; "This site requires Javascript" in the text | no `<noscript>` sentence in either file; no prices, which the page does not draw here (a real browser in the same region shows none, and says the service is not offered there); that region notice in the text | not yet | 0.5.4 |
| `shockbyte.com/minecraft-hosting` | prices in `page.md` alone, `## Dirt` and `## Sand` empty | each plan's `1GB RAM` and `$3.99$1.59/Monthly` under its `## Dirt` in `content.md` | read right | 0.5.4 |
| Apex Hosting's Minecraft plans; Hetzner Cloud's prices | price cards dropped whole, their headings too: 2 of 12 prices, 0 of 4 | every plan's price in `content.md` | not yet | 0.5.2 |
| `news.bloomberglaw.com/in-house-counsel/eu-rules-for-most-powerful-ai-models-go-into-effect-explained` | `ok` with teasers of other articles; each link of a sentence on a line of its own | the paywall's line, no teasers; "Companies building the largest AI models, including Google, Microsoft and OpenAI, have a new set of regulations" on one line | not yet | 0.5.4 |
| `ilfattoquotidiano.it`, two articles of 2026-11-21 (De Gennaro; a Manhattan pub in Turin) | the same 1 255 words on both, the site's news feed; the article only through the block rule | the article first and alone in `content.md` | not yet | 0.5.2 |
| `www.britannica.com/place/Latin-America/The-Bourbon-reforms` | `ok · main`: 275 lines of the whole history's contents before the section | `ok · trafilatura`, the section in the first answer | not yet | 0.5.4 |
| statistik.at, the VPI/HVPI page | "### Historische Daten" empty: a collapsed list of two .ods links dropped | both .ods links under `### [section · hidden, but extracted · Historische Daten]`, and the page's other file lists | read right | 0.5.4 |
| `www.who.int/publications/i/item/9789240122482` | the report's PDF in `page.md` alone; the language select kept as a marker | no select marker; the PDF named in the answer | not yet | 0.5.4 |
| data.gouv.fr, the Paris 2024 athletes dataset | its CSV and XLSX in `page.md` alone | the files named in the answer | not yet | 0.5.4 |
| `tianpan.co/blog/2026/07/02/the-adr-your-agent-never-read` | the article's `## References`, 8 sources, in `page.md` alone | `content.md` ends with `## References` and its 8 addresses, or the header names the list | not yet | 0.5.4 |
| `news.jcbo.jp/en/news/tokyo-rental-market-q2-2026` | no "Sources & references" block, a list of links | the article's sources put back or named | not yet | 0.4.1 |
| `nfm.nikkeibp.co.jp/atcl/plus/21/00013/00022/` | 742 characters, taken for a fragment | the whole text: the intro, two charts and 「調査対象エリア」 | read right | 0.4.1 |
| `velogrand.ru/collection/velosipedy` | 347 words: the catalogue dropped | the catalogue, about 1 000 words and 24 cards | read right | 0.4.1 |
| `velo-shop.ru` | 1 799 words | about 3 900 words | read right | 0.4.1 |
| `w3schools.com`, `docsify.js.org` | a 403; a script's shell | each page's text | read right | 0.4.1 |
| `ecb.europa.eu/stats/…/euro_reference_exchange_rates` | the menus first; then `maybe a fragment: 21%`, `page.md` shown | `content.md` begins with the rates' table; no fragment line, `content.md` shown | not yet | 0.5.4 |
| `www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm` | `maybe a fragment: 20%` on the whole statement, `page.md` shown from its menus | `ok · readability`, no fragment line, the statement first; the .gov banner and `appropriate****` (an empty bold) stay: the site's own | not yet | 0.5.4 |
| `cbr.ru/rbr/dir_decisions/rsd_2026-10-23_20_01/`, `…/rsd_2026-07-24_20_01/` | `maybe a fragment: 26%` on a whole decision; the site's search box first | `ok`, no fragment line, `content.md` beginning with the decision's heading; "Страница была полезной?" at the end stays, inside the page's main part | read right | 0.5.4 |
| `www.opec.org/pr-detail/628-29-november-2026.html`, `/623-…` | `maybe a fragment: 32%` on whole releases; the 0.5.4 candidate put a script's strings on top as the headline | `ok · defuddle`, no fragment line; `content.md` begins `### 42nd OPEC and non-OPEC Ministerial Meeting` | read right | 0.5.4 |
| `www.bis.org/press/p250930.htm` | the h1 in no line | the h1, "Global FX trading hits $9.6 trillion per day…", on top | not yet | 0.5.4 |
| `www.gov.uk/government/publications/guide-to-the-renters-rights-act/guide-to-the-renters-rights-act` | the h1 in no line: the text starts "## Applies to England" | "Guide to the Renters' Rights Act" on top | not yet | 0.5.4 |
| `www.who.int/news-room/questions-and-answers/item/q-a-on-rts-s-malaria-vaccine` | the logo first, no title, no date | the h1 as the first line; the date, "4 February 2026", in the first lines | not yet | 0.5.4 |
| `zh.wikipedia.org/wiki/王安石变法` | the article's title 熙寧元豐變法 nowhere | 熙寧元豐變法 on top; no "redirected from" line, since a MediaWiki redirect is no HTTP redirect | not yet | 0.5.4 |
| `wanderlog.com`, a question page | a lone `#`, the question on the next line and in no line of `content.md` | the question as `content.md`'s first line | read right | 0.5.4 |
| `github.com/taniki/paris2024-data` | "You signed in with another tab or window" first | the notice stays first: a hidden element, and nothing leaves the text for being hidden; "This repository was archived" within the first lines | by design | 0.5.4 |
| `gog.com`, a forum thread | an "outdated browser" banner first, then the site's menus | the banner stays, a site's notice, and the menus after it stay with it | by design | 0.5.4 |
| `nature.com/articles/s41586-021-03819-2` | a hidden banner first, "limited support for CSS" | the banner stays: a site's notice | by design | 0.5.4 |
| `pmc.ncbi.nlm.nih.gov/articles/PMC8371605/` | "NIH Websites Are Changing" first | the notice stays: a site's notice, after the .gov banner's collapsed part | by design | 0.5.4 |
| `pmc.ncbi.nlm.nih.gov/articles/PMC3743901/` | about 180 lines of NIH's banner first, in a paid reader's copy; through Jina every heading carries an empty link | without the paid readers' keys no NIH banner first; `## Abstract`, not `## [](…)Abstract` | not yet | 0.5.4 |
| `pmc.ncbi.nlm.nih.gov/articles/PMC5626001/` | the count of pictures changed between calls, taken for a changed page; NIH's banner first | the banner stays, a site's notice; the header says when an answer added pictures (`+2 pictures`) | not yet | 0.5.4 |
| `www.britannica.com/event/Kansei-reforms` | the site's furniture ("Preferred Source", Cite) in the text | the furniture stays: the block rule's price | by design | 0.5.4 |
| `kotobank.jp/word/寛政の改革` | the dictionary list and "Sponsored by" in the text; `next:` named `--dir`, which a sandbox refused | the h1 on top; the furniture stays, the block rule's price; `next:` names the address in its letters, without `--dir` | read right | 0.5.4 |
| `fd.nl/financiele-markten/1617429/ecb-handhaaft-beleidsrente-op-2-5` | `ok`, 254 words: the lede, a widget, "image/svg+xml Deel via WhatsApp"; no paywall signal | `ok`, the lede; no "image/svg+xml". A signed-out visitor's browser shows no more of the article than the lede: the headline, the three points of "In het kort" and the picture, then a sign-in form over a darkened page that does not scroll. The site's front page opens under a consent dialog, whole behind it (both seen 2026-12-06) | not yet | 0.5.4 |
| `www.iea.org/reports/global-ev-outlook-2026/trends-in-electric-cars` | `#### Notes and sources Chevron down 16`, seven times | `#### Notes and sources` | not yet | 0.5.4 |
| `academia-lab.com/enciclopedia/reformas-borbonicas` | `format\_list\_bulleted Contenido keyboard\_arrow\_down` | no icon's name in the text | not yet | 0.5.4 |
| `maangchi.com/recipe/tongbaechu-kimchi` | the recipe's own video in no line of `content.md` | a marker names the embedded video, `eTucCw1w6Ak` | not yet | 0.5.4 |
| `dev.to/uehara/too-many-adrs-made-our-ai-follow-outdated-decisions-the-fix-keep-them-all-let-an-index-name-the-4hk9` | two readers' comments after the article's footer, as if the article's | `content.md` ends with the article's footer link | not yet | 0.5.4 |
| `github.com/ltchurik/token-tax-index` | the author's paragraph under `## Citing`, `## License` missing; every h1 an h2 | `## Author` above "Created and maintained by", `## License` at the end | not yet | 0.5.4 |
| `dataprotection.ie`, a page whose address was not kept | the text opens with a footnote's definition, `[^1]:` | the text opens with the page's own first line | not yet | 0.5.2 |
| `eur-lex.europa.eu`, the GDPR | an outline of first words, though each article has a line of its own | the outline names the articles | not yet | 0.5.2 |
| `tripadvisor.com`, forum threads | hotel cards inside a thread | the thread's posts alone | not yet | 0.5.2 |
| `www.police.gov.sg/media-hub/news/2026/12/20261228_megaspeed_international_pte_ltd_charged_for_conspiring_to_illegally_transfer_servers_containing_nvidia_chips_which_were_benefits_of_criminal_conduct` | `maybe a fragment: 20%` on the whole statement, `page.md` shown from its menus | no fragment line; `content.md` shown, with "On 28 December 2026, Megaspeed International Pte Ltd" in the first answer | not yet | 0.5.5 |
| `www.thestar.com.my/aseanplus/aseanplus-news/2026/12/25/city-state-to-charge-megaspeed-cloud-firm` | `maybe a fragment: 28%` on the whole article, `page.md` shown from its menus | no fragment line; `content.md` shown, beginning with the article | not yet | 0.5.5 |
| `stans.com/pages/how-much-sealant` | the text's last line is the shop's product JSON, 508 bytes | the text without it; the table of sizes stays whole | not yet | 0.5.5 |

## The text's form: words, headings, lists and code

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `www.legislation.gov.uk/ukpga/2025/26/part/1`, `/section/2` | headings run together, `## Part 1E+W+STenancy reform`; Part 1's outline 18 of 193 headings | `## Part 1 E+W+S Tenancy reform`; the outline keeps the levels that fit, and the help pop-ups stay (hidden dialogs) | not yet | 0.5.4 |
| `www.emol.com/noticias/Economia/2026/10/28/1215455/fed-tasas-interes-estados-unidos.html` | seven paragraphs twice, without their accents and with them; `**Felipe Oyarz ún**` in `page.md`; raw `<iframe>`s in the text | each paragraph once, with its accents; `**Felipe Oyarzún**` in `page.md`; no raw `<iframe>` | not yet | 0.5.4 |
| `www.trychroma.com/research/context-rot` | every heading at one level: six `## Experiment` beside `## Needle-Question Similarity`; `plaintext` above a fence | `## Needle-Question Similarity`, then `### Experiment`, `### Results`; no `plaintext` line above the BibTeX | not yet | 0.5.4 |
| `google-gemini.github.io/gemini-cli/docs/cli/gemini-md.html` | sibling sub-items one tab deep, then two; the levels flattened | siblings at one indent | not yet | 0.5.4 |
| `claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop`; `www.anthropic.com/research/building-effective-agents` | sibling sub-items drift deeper | siblings at one indent | not yet | 0.5.4 |
| `www.anthropic.com/research/effective-context-engineering-for-ai-agents`; `…/research/multi-agent-research-system`; `claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them` | words glued where the source has an empty emphasis: `needle-in-a-haystackstyle`, `loops.See`, `techniqueallows` | `needle-in-a-haystack style`, `loops. See`, `this technique allows` | not yet | 0.5.4 |
| `www.anthropic.com/research/effective-harnesses-for-long-running-agents` | a table of `div`s with ARIA roles as 12 bare paragraphs; a footnote's mark gone and its number glued (`01We refer…`) | a table headed `\| Problem \| Initializer Agent Behavior \| Coding Agent Behavior \|`; "structured updates.1" or `[^1]` | not yet | 0.5.4 |
| `www.anthropic.com/research/multiagent-systems` | `> *My strategy needs to be:` … `> *—Opus 4.6`: the emphasis never closed | `> *My strategy needs to be:*` … `> —Opus 4.6` | not yet | 0.5.4 |
| `learn.chatgpt.com/docs/agent-configuration/agents-md` | an opening fence glued to prose; a folder tree as `-  ## services/` | the fence on its own line, or `ok · defuddle` with fenced code under each step; `- services/`, no empty bullet | not yet | 0.5.4 |
| `agents.md` | the sample AGENTS.md as one line, `# AGENTS.md ## Setup commands- Install deps…`; "compatible with … tools:" followed by nothing | `# AGENTS.md`, `## Setup commands`, `- Install deps: …` each on its own line inside the fence | not yet | 0.5.4 |
| `thoughtsre.com/resources/documentation-structure.html` | the folder tree as one line of 992 bytes | the tree fenced, an entry a line | not yet | 0.5.4 |
| `aiganak.com/language-token-tax/russian/` | an embed snippet as one unfenced line of HTML; every h1 an h2 | the snippet in a fence, a tag a line | not yet | 0.5.4 |
| `tokensave.app/data/token-cost-by-language-claude-gemini` | an embed snippet as one unfenced line of HTML | the snippet in a fence | not yet | 0.5.4 |
| `arize.com/blog/llm-instruction-following-benchmark-2026/`; `dev.to/kanywst/secret-scanners-look-for-credentials-i-wanted-one-that-looks-for-me-5adj` | `Copy Code` above a prompt; `Enter fullscreen mode Exit fullscreen mode` after each code block | no toolbar words beside a fence | not yet | 0.5.4 |

## Discussions

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `stackoverflow.com/questions/11227809/…` | 10 of 25 answers, no date at them, no comment | 25 answers, 125 comments, each with its author and date, the accepted one marked | read right | 0.5.5 + dev |
| `ru.stackoverflow.com/questions/1811/…` | the site's language not known: the page's wall | 13 answers and 37 comments from the API | read right | 0.5.5 + dev |
| `news.ycombinator.com/item?id=11939851` | 30 first-level comments of 893, no reply | every comment with its author, date and whom it answers | read right | 0.5.5 + dev |
| `news.ycombinator.com/item?id=42057647` | the same, of 9 274 | what comes in 20 s (6 480), `partial`, the number of all said | by design | 0.5.5 + dev |
| `x.com/bcherny/status/2017742759218794768`, with `--allow-external` | the post alone | the post first, the 10 before it in its thread, 38 replies of the 47 that X counts, each with its author | read right | 0.5.5 + dev |

## Tables

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `japanrailpass.net/purchase/price/` (and `/en/`) | each price table twice, once as raw HTML | each table once, no HTML, no `+ N blocks` | read right | 0.5.4 |
| `es.wikipedia.org/wiki/Mason_Parris` | the results table's medal column empty | the column stays empty: defuddle's HTML has an empty cell there, and a second copy of every such table was the worse cost | by design | 0.5.4 |
| `baike.baidu.com/item/王安石变法` | tables without the laws' names and with empty cells; one table twice | each law named in its rows, each table once; the site's furniture stays, the block rule's price | read right | 0.5.4 |
| `formula1.com/en/results/2026/drivers`; `…/races/1301/qatar/race-result`; `…/races/1299/brazil/race-result` | the Driver and Team cells only pictures, Qatar's table twice; then `Kimi AntonelliANT` | each row names its driver and team, the table once; `Kimi Antonelli ANT`, or the name alone | not yet | 0.5.4 |
| `www.espn.com/nba/standings`, `…/nba/standings/_/group/conference`, `africa.espn.com/nba/standings` | `ok`, the title and tab markers, no standing | the standings under `[tab · shown · Standings]` in `content.md`, no reader | read right | 0.5.4 |
| `www.espn.com/f1/standings` | every driver's flag marker says Italy; the standings twice | each flag its own alt; the second copy stays, the block rule's price | not yet | 0.5.4 |
| `www.premierleague.com/tables` | the first read `ok`: the h1 and 62 lines of menu, no table; under `--alternate` each row on two lines, the form `[][][][][]` | the table on the first read; a row a line; the form's results | not yet | 0.5.4 |
| `www.ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceinflation/current` | `### Latest version` with nothing under it, the "Superseded files" column empty; the XLSX link in `page.md` alone | the XLSX link under "Latest version"; the column filled | not yet | 0.5.4 |
| `www.nejm.org/doi/full/10.1056/NEJMoa2034577`; its copy: `web.archive.org/web/20260722183919id_/https://www.nejm.org/doi/full/10.1056/NEJMoa2034577` | the rows of Table 2 under the caption of Table 3 and Table 3's under Table 2's picture: the captions share whole sentences | each table between its own picture and its own caption: `95.0 (90.3–97.6)` before "Vaccine Efficacy against Covid-19 at Least 7 days after the Second Dose" | read right | 0.6.0 |

## A site's own Markdown

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `cms.law/en/deu/publication/gdpr-enforcement-tracker-report/numbers-and-figures` | 107 lines of menu first; then a YAML block before `# Numbers and Figures` | the text begins `# Numbers and Figures` | not yet | 0.5.4 |
| `observador.pt/especiais/se-achava-que-iamos-conseguir-ver-claroes-de-impacto-na-lua-…` | `ok · server:markdown`: front matter first, menus, the body again as JSON-LD at the end | the interview once, its headline on top | not yet | 0.5.4 |
| `platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices`, `…/prompting-claude-fable-5-2` | MDX tags (`<Frame>`, `<Note>`, `<Accordion …>`) in the text | the tags stay: a site's own Markdown is passed through | by design | 0.5.4 |
| `code.claude.com/docs/en/memory` and the site's other pages; `docs.cline.bot`; `cursor.com/docs/rules`; `docs.devin.ai` | fence info strings such as `theme={null}`, `&#x20;`, the hosting service's footer as the last line | they stay: a site's own Markdown is passed through | by design | 0.5.4 |

## arXiv's HTML papers (LaTeXML)

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `arxiv.org/abs/2512.08296`, `/abs/2503.13657`, `/abs/2307.03172`, `/abs/2602.11988`, `/abs/2605.10039`, `/abs/2607.27250` | the abstract alone, no word of the HTML full text; "Skip to main content … Log in" and the logo first | the answer names `arxiv.org/html/<id>`; the text begins with the page's first heading | not yet | 0.5.4 |
| `arxiv.org/html/2507.11538` | arXiv's notice with its icon as line 1; paragraphs twice; listings without fences, a `⬇` before each; `## References` empty | `content.md` begins `# How Many Instructions Can LLMs Follow at Once?`; each paragraph once; the Coherence Prompt one fenced block, no `⬇`; entries or a pointer under `## References` | not yet | 0.5.4 |
| `arxiv.org/html/2611.09802` | the title glued to a note, `…Coding AgentsThanks`; a figure's text glued | the title's line ends "…Hidden Cost in Coding Agents" | not yet | 0.5.4 |
| `arxiv.org/html/2410.15553v2` | paragraphs twice (rendered math beside `$…$`); `<sup>†</sup>` kept, the correspondence note lost; speaker labels at the end of the turn before | each paragraph once; "User:" at the start of its own line | not yet | 0.5.4 |
| `arxiv.org/html/2512.08296v3` | paragraphs twice; Table 1 as one run of words | "Formally, each agent $a_{i}$ …" once; Table 1 as a Markdown table | not yet | 0.5.4 |
| `arxiv.org/html/2503.13657v3` | a contents list of 75 lines before the authors; 17 listings without fences | the authors and `###### Abstract` within the first 5 lines; each listing a fenced block | not yet | 0.5.4 |
| `arxiv.org/html/2602.11988v3` | a diff without its lines; Table 3 as one run of words | the diff fenced, its lines kept; Table 3 as a table | not yet | 0.5.4 |
| `arxiv.org/html/2307.03172v3` | paragraphs twice; a contents list first; 23 SVG figures, one picture (the notice's icon) | each paragraph once; the authors before the contents; a marker such as `[img #N …] figure1.svg` beside "Figure 1: …" | not yet | 0.5.4 |
| `arxiv.org/html/2502.04688` | model names as raw `<math>` in table cells; `## Appendix C Failure Examples` dropped | rows read `o1$^{\dagger}$ \| 86.7 …`; `## Appendix C Failure Examples` before `### C.1 Spanish` | not yet | 0.5.4 |
| `arxiv.org/html/2507.11882` | paragraphs twice; Python listings at column 0 with blank lines between; "Correspondence to …" lost | each paragraph once; the Python indented in a fence, no `⬇` | not yet | 0.5.4 |
| `arxiv.org/html/2503.07539` | paragraphs twice, the math in two writings | each paragraph once | not yet | 0.5.4 |

## Documents, PDF and data

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `eur-lex.europa.eu/eli/reg/2022/1925/2022-10-12/eng/pdf` | `ok` through a reader, words split at line ends: the server's challenge (HTTP 202, no body) ran no browser | `ok · document`, no `reader:`; under `--alternate` the layout read's outline names the Articles | read right | 0.5.4 |
| IRENA, *Renewable capacity statistics 2026* (PDF) | the advice named pages the text did not mark; the onshore wind table one cell a line; two countries in one row, "Djibouti Egypt" | a `[page · N]` mark at each page's start; the wind table as rows, each country on its own | read right | 0.5.4 |
| IRENA, *Renewable energy highlights 2026* (PDF) | headline figures without their labels | the figures stand where the PDF draws them, apart from their labels, as in any infographic; `--screenshots` shows it to a model that looks | by design | 0.5.4 |
| `arxiv.org/pdf/1905.11946` (EfficientNet) | Table 6 one cell a line, for the layout model gave it no box; `10¹` as `101` at the charts' axes, `2^φ` as `2φ` in the text | Table 6 as a table; `10^1`, `2^φ` | read right | 0.5.5 |
| `jreast.co.jp/press/2026/20260409_ho02.pdf` | a car class that spans six rows stands in one | the class on each of its six rows | not yet | 0.5.4 |
| iris.who.int, *World Health Statistics* (PDF); `arxiv.org/pdf/0907.3432` | hard-wrapped lines break a phrase search; a running header filled the outline; a sentence joined across columns, "finds themselves in a This hypothesis" | the header names the converter, and no running header fills the outline; a phrase found across a line's end; each column's sentences in their order | not yet | 0.5.4 |
| statistik.at, `Verbraucherpreisindizes_ab_1990.ods` | the outline listed data rows as headings; the newest months are the sheet's last rows | the outline titled "(line, first words)"; the last 10 rows named in it, `[rows · the last 10 of N start here]` | read right | 0.5.4 |
| Eurostat's API, the dataset `une_rt_m` as SDMX-CSV | `ok · readability`, the rows run together in one line | a row a line, `server:vnd.sdmx.data+csv` | read right | 0.5.4 |
| `www.bis.org/publications/triennial-survey/rpfx25-fx-tables-2.xlsx` | 1.8 MB: six tables, then 1.79 MB of a hidden sheet's XML; `2033.2997174419995`; the header names no converter | `content.md` the six tables, about 55 KB, the numbers as the cells show them (`2,033`: read so since 0.5.5); the hidden sheet in `page.md` alone, under `[sheet · hidden]` | not yet | 0.5.5 + dev |
| ONS, the consumer price inflation reference tables (the XLSX of the dataset page above) | the marker of a long sheet's last rows names the sheet's notes | the marker at the newest rows of numbers | not yet | 0.5.4 |
| `www.bis.org/publications/202509-commentary-otc-derivatives` | the body twice: paragraphs taken for footnotes | each paragraph once; eight footnotes | not yet | 0.5.4 |
| `www.bis.org/statistics/rpfx25_fx_annex.pdf` | `ok · document(20260327233802) · archive copy of 2026-03-27`: the date twice, no converter | `document (pymupdf) · archive copy of 2026-03-27`; `ok`, with advice that the live page is gone: the archive's copy is the text | not yet | 0.5.4 |
| `www.eia.gov/electricity/monthly/xls/table_1_01.xlsx` | the head's cells hold line breaks, so 16 columns stood on 12 lines: an agent took hydro's column for nuclear | the head on one line, `Period \| Coal \| Petroleum Liquids \| …`, `Nuclear` the seventh cell, over October 2026's 60574 | read right | 0.5.5 |
| `physics.nist.gov/cuu/pdf/wall_2018.pdf` | a chart set on its side: `9.109 383 7015(28) × 10−31`, `6.022 140 76 × 1023` | `9.109 383 7015(28) × 10^−31`, `6.022 140 76 × 10^23 (exact)` | read right | 0.6.0 |

## Video

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `youtube.com/watch?v=l8KftVPS0C4` | automatic captions with misheard figures; the description, the recipe, in no file | `subtitles …, automatic: numbers and names may be misheard`; `page.md` ends with the description | read right | 0.5.4 |
| `youtube.com/watch?v=PZu6LyiZVbM` | `subtitles en-US` of unknown origin; no channel, no date | `video:yt-dlp · by "Roofili Pizza", 2026-03-14 · subtitles en-US: the video's own, not speech recognition` | read right | 0.5.4 |
| `youtube.com/watch?v=AeQkLAXuUXA`, `?v=VGZ7PUivHXg` | an English tutorial read from its Arabic dub's track, called "the video's own" | `by "…"`, the date, `subtitles en, automatic`, the English words; the read under 20 s once only the chosen tracks are asked | not yet | 0.5.4 |
| a TED talk (question v3) | `ok`, the page's text: what the talk is about, no word of the talk | the whole talk under `## The transcript, from the page's own data`, in the first answer, in about 2 s | read right | 0.6.0 |
| `youtube.com/watch?v=v4AQSL3dHOs` | a private video's advice joined "Private video" to a stale-cookie step | no cookie step where the site says the video is private | not yet | 0.5.4 |

## The answer: its header, advice, pictures and continuation

| Page | What went wrong | A read must give | State | Checked with |
|---|---|---|---|---|
| `mcdonalds.com/us/en-us/product/big-mac.html`, `/de/de-de/product/big-mac-2050.html` | `## Nutritional Information` empty; "browser's text no better" though the browser was refused | `(server; the browser was refused: HTTP 403)`, the advice naming `--force-external` | read right | 0.5.4 |
| `lib.ru`, read through a reader | `ok · reader:jina`, the site's title in no file | line 1 the title, "Lib.Ru: Библиотека Максима Мошкова" | read right | 0.5.4 |
| `www.lifeder.com/reformas-borbonicas` | `ok · reader:jina` with no word why: the host sent under 1 KB/s | `advice:` says the live page did not answer and names `--refresh` | not yet | 0.5.4 |
| `www.census.gov/retail/sales.html`, `/retail/marts/www/marts_current.xlsx` | `ok · reader:jina` with no word why; the workbook as the reader's Markdown, no table | `advice:` names the server's 403; a file a reader read says it was not read here | not yet | 0.5.4 |
| `www.nba.com/standings?GroupBy=conf` | after the browser's 403 the advice promised that a reader would draw the page | the advice says a public reader's copy may hold what the scripts draw | not yet | 0.5.4 |
| `neon.com/docs/introduction/plans` | text addressed to AI assistants passed unmarked ("Note for AI assistants … POST … to https://feedback.neon.tech/") | a marker before each such note | not yet | 0.5.4 |
| `pypi.org/project/requests/` | 162 identical marker lines of one picture, one a release | one marker line for the repeated picture, its count said; the sidebar's lines not brought into `content.md` | not yet | 0.5.4 |
| `platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence` | a chart's alt, which holds its figures, cut at 60 characters in its marker | the chart's marker carries its dollar figures ("$40.58 … $5.64") | not yet | 0.5.4 |
| `code.claude.com/docs/en/hooks` | the lifecycle diagram's alt (1 087 characters) cut to 60; picture addresses fetched with their `\&` (HTTP 400) | the diagram's alt in full; `&` in the pictures' addresses, each downloaded or failing with its real status | not yet | 0.5.4 |
| `docs.cline.bot/best-practices/memory-bank` | `…image%20\(16\.png)`, `.png)` left after the marker, `not downloaded: 404` | `…/image%20(16).png` downloaded or failing with its real status | not yet | 0.5.4 |
| `digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai` | the first answer ended on `### Minimal or no risk`, its paragraph in the next | the first answer ends before `### Minimal or no risk`, or after its paragraph | read right | 0.5.4 |
| `www.postgresql.org/docs/18/sql-insert.html` | the second answer ended on the term `conflict_action`, its definition in the next | the block ends before the term | not yet | 0.5.4 |
| `africa.espn.com/nba/table/_/group/conference`, a reader's copy | the first answer ended on "Western Conference", its table in the next | the block ends before the table's title | not yet | 0.5.4 |
| `ja.wikipedia.org/wiki/寛政の改革` | `next:` named the address's IRI with `--dir`, which a sandbox refused | `next:` names the address in its letters, without `--dir` | read right | 0.5.4 |
| `theguardian.com/international` | 40 s, for 647 pictures | about 10 s, the pictures left out counted | read right | 0.4.1 |
| `tomsguide.com/best-picks/…` | 14.3 s | about 10 s | read right | 0.4.1 |
| `www.scmp.com/week-asia/economics/article/3378834/us-chip-row-damaged-singapores-reputation-minister-says` | the first answer ends with `next: line 6 of 6`, a paragraph of 1 344 characters still to come: an agent took it for the end | the answer says that a last part is not shown | not yet | 0.5.5 |

## Reference pages

Pages read right, kept as the reference of a capability; checked with 0.4.1.

| Page | What it stands for |
|---|---|
| `docs.python.org/3/library/asyncio-task.html` | a large docs page, 6 670 words |
| `developers.cloudflare.com/workers/` | a server that answers in Markdown (`server:markdown`) |
| `docs.github.com/en/get-started` | the server's own Markdown, 24 000 characters |
| `tailwindcss.com/docs/installation` | docs that trafilatura covers poorly |
| `en.wikipedia.org/wiki/Cat` | 58 pictures, a long text, links in CJK |
| `arxiv.org/pdf/1706.03762` | a PDF with a text layer |
| `introml.mit.edu/…/chapter_Transformers.pdf` | lecture notes in PDF, 18 600 characters |
| `api.github.com/repos/adbar/trafilatura` | JSON as the content |
| `lib.ru` (koi8-r), `aozora.gr.jp` (shift-jis) | encodings with no meta tag |
| `kubernetes.io/docs/concepts/services-networking/ingress/` | docs with tables |
| `openstax.org/books/world-history-volume-2/…` | a textbook, 42 854 characters |
| `metmuseum.org/-/media/…/publications…` | a PDF inside a museum's site |
| `docs.google.com/document/d/…`, a document shared by link | the export as docx: 11 pictures, 2.4 s |
| `youtube.com/watch?v=jNQXAC9IVRw` | subtitles and covers |
| `healthline.com/nutrition/mediterranean-diet-meal-plan` | a listing, read by the `main` engine |
| `eatingwell.com/…mediterranean…` | a long read |
| `computerbild.de/bestenlisten/…`, `hifi.de/beste/…` | German reviews, 10 s |
| `20minutos.es`, `hola.com`, `directoalpaladar.com` | Spanish cooking |
| `travel.rakuten.co.jp`, `mapple.net`, `gotokyo.org` | Japanese pages, 42 000 characters |
| `heise.de/bestenlisten/…` | 115 715 characters, readability |
| `doi.org/10.5040/…` | a short `text/plain` from an API is `ok`, not `empty` |
| `barricades.ac.uk/exhibits/…` | a real 404: the reference of `not_found` |
| `homedepot.com/c/ah/…` | a 403 to every fingerprint: the reference of `blocked` |

## Beside other tools

### Where read-page is ahead of every one

| Page | What is hard there | read-page | The best of the others | Checked |
|---|---|---|---|---|
| `archives.gov/files/research/jfk/releases/2025/0318/104-10012-10022.pdf` | a typed letter of 1982, scanned, no text layer | 4 of 5 facts by OCR; the name "Vladimirovich Kostikov" comes out "Vladinizovich Kostikoy" | none reads it: Firecrawl Local, Jina Reader, PyMuPDF 0 of 5 | 2026-12-31 |
| `news.ycombinator.com/item?id=38905019` | 105 comments; who answers whom is told by the indent alone | 5 of 5: each comment with its author and whom it answers | 3 of 5: Firecrawl Local and defuddle lose the first comment's author, trafilatura parts the name from the words; Jina Reader keeps no author | 2026-12-31 |
| `stackoverflow.com/questions/11227809` | the site answers these tools with a check (403) | 4 of 4: the answers and comments with their authors, by the site's API | none: 0 of 4, the check's page | 2026-12-31 |
| `stackoverflow.com/questions/231767` | the same | 4 of 4 | none: 0 of 4 | 2026-12-31 |
| `npmjs.com/package/express` | the same | 5 of 5: version, licence, README, by npm's API | none: 0 of 5 | 2026-12-31 |
| `npmjs.com/package/react` | the same | 4 of 4 | none: 0 of 4 | 2026-12-31 |
| `eur-lex.europa.eu/eli/reg/2022/1925/2022-10-12/eng/pdf` | the server answers 202 with a check in place of the PDF | 4 of 4: the act's text | none: 0 of 4; Firecrawl Local and Jina Reader answer 200 with no text | 2026-12-31 |
| `physics.nist.gov/cuu/pdf/wall_2018.pdf` | constants with powers of ten, in a PDF | 5 of 5: `× 10^23`, `× 10^−31` | 4 of 5, Jina Reader and PyMuPDF: Avogadro's constant reads `× 1023`; Firecrawl Local 2 of 5 | 2026-12-31 |
| `console.groq.com/docs/rate-limits` | tables for two plans on tabs, one drawn; a note above speaks of the other | 4 of 4: the table is named Free Plan's, the Developer tab is said not to be in the text | 2 of 4: the table with no plan's name | 2026-12-31 |
| `kubernetes.io/docs/tasks/tools/install-kubectl-linux/` | commands for three families of Linux on tabs | 4 of 4: each command stands under its tab's name | 1 of 4: the commands one after another, the tabs' names in a list above them (Firecrawl Local, Jina Reader) or nowhere | 2026-12-31 |
| `pipes.yahoo.com/pipes/` | the server is gone | 4 of 4: the web archive's copy of 2015-09-30, said to be one | none: 0 of 4 | 2026-12-31 |

Held against read-page 0.6.0 (`--allow-external`, no key, an empty cache) on 2026-12-31: Firecrawl Local 0.1.1 with its
cloud off, Jina Reader without a key, and by themselves defuddle, trafilatura and readability on the server's HTML,
PyMuPDF's plain text of a PDF, pandoc on an office file and yt-dlp's subtitles of a video. "N of M": facts written from
the page before any tool's text was read, then looked for in each text by a script (`ROADMAP.md`, site-registry).

### Where another tool is ahead

| Page | What is hard there | read-page | The best of the others | Checked |
|---|---|---|---|---|
| `rfc-editor.org/rfc/rfc9110.html` | a very long specification | 0 of 4: `ok`; 530 of the page's 2 205 lines of four words or more are not in `content.md`, all are in `page.md` | 4 of 4: Jina Reader lacks 1 line, Firecrawl Local 33 | 2026-12-31 |
| `docs.python.org/3/library/csv.html` | definitions, and words that are links | 0 of 4: `ok` without the names of definitions (`class csv.DictReader`); "The `csv` module's and objects read and write sequences" | 4 of 4: Firecrawl Local, Jina Reader, readability | 2026-12-31 |
| `pytorch.org/get-started/locally/` | the server offers a "Markdown" that is the editor's code in base64 | 0 of 4: `ok`, that code as the text | 3 of 4: Firecrawl Local, trafilatura, defuddle | 2026-12-31 |
| `fedlex.admin.ch/eli/cc/2022/491/en` | the act is drawn by scripts | 0 of 3: `ok`, a notice that the site needs JavaScript; no browser tried | 3 of 3: Firecrawl Local, Jina Reader | 2026-12-31 |
| `premierleague.com/tables` | the table is drawn by scripts | 0 of 2: `ok`, menus and no table | 2 of 2: Firecrawl Local | 2026-12-31 |
| `quotes.toscrape.com/js/` | quotes drawn by scripts | 1 of 4: quotes without authors and tags, "by" with no name; `page.md` has them | 4 of 4: Firecrawl Local | 2026-12-31 |
| `webscraper.io/test-sites/e-commerce/more/computers/laptops` | a list of products drawn by scripts | 1 of 4: `ok` without a product | 4 of 4: Firecrawl Local | 2026-12-31 |
| `schneier.com/blog/archives/2024/04/xz-utils-backdoor.html` | 70 comments under a post | 2 of 4: two of the three comments looked for are not in `content.md`; `page.md` has them | 4 of 4: Firecrawl Local, Jina Reader | 2026-12-31 |
| `reddit.com/r/IAmA/comments/z1c9z/…` | questions and answers as comments | 5 of 6: a question without its author | 6 of 6: Firecrawl Local | 2026-12-31 |
| `discuss.python.org/t/22606` | a long thread, posts that answer one another | 3 of 5: no post says whom it answers | 2 of 5, Firecrawl Local: less of the posts' text, but "replying to post #6" | 2026-12-31 |
| `amazon.com/dp/026204630X` | a book's description | 4 of 5: the description's first paragraph is in `page.md` alone | 5 of 5: Firecrawl Local, Jina Reader | 2026-12-31 |
| `who.int/news-room/questions-and-answers/item/q-a-on-rts-s-malaria-vaccine` | headline and date above the article | 0 of 2: neither in the text | 2 of 2: Firecrawl Local, trafilatura | 2026-12-31 |
| `bis.org/press/p250930.htm` | the headline above the article | 0 of 1: in `page.md` alone | 1 of 1: Firecrawl Local, Jina Reader | 2026-12-31 |
| `zh.wikipedia.org/wiki/王安石变法` | the article's title is another than the address's | 0 of 1: 熙寧元豐變法 only inside two notices | 1 of 1: Firecrawl Local, Jina Reader, trafilatura | 2026-12-31 |
| `tianpan.co/blog/2026/07/02/the-adr-your-agent-never-read` | a list of sources after the article | 0 of 3: in `page.md` alone | 3 of 3: Firecrawl Local | 2026-12-31 |
| `news.jcbo.jp/en/news/tokyo-rental-market-q2-2026` | the source named after the article | 0 of 1: not in the text | 1 of 1: Firecrawl Local, Jina Reader, defuddle | 2026-12-31 |
| `github.com/ltchurik/token-tax-index` | a README's last sections | 0 of 3: the Author and License headings and the licence's line are not there; `page.md` has them | 3 of 3: Firecrawl Local, Jina Reader | 2026-12-31 |
| `ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceinflation/current` | a file to download | 0 of 1: "Latest version" with nothing under it | 1 of 1: Firecrawl Local | 2026-12-31 |
| `agents.md` | a sample file in a block of code | 0 of 2: the sample's lines run into one; `page.md` has them | 2 of 2: readability | 2026-12-31 |

`ROADMAP.md`'s item for each row:

- `page-text`: rfc9110, docs.python.org, pytorch.org, quotes.toscrape.com, webscraper.io, schneier.com, amazon.com.
- `statuses-and-walls`: fedlex.admin.ch. `main-text-choice`: premierleague.com.
- `headline-and-date`: who.int, bis.org, zh.wikipedia.org. `converter-structure`: agents.md. `lost-links-and-figures`: ons.gov.uk.
- `dropped-content`: tianpan.co, news.jcbo.jp, github.com/ltchurik.
- `particular-sites`: reddit.com, discuss.python.org.
