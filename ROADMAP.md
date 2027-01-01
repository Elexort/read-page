# Roadmap

Planned and postponed work, in the order in which it will be taken up. What is longer than an item is in the item's
folder, `work/<item>/`; when an item is touched, what its folder tells already leaves this file, for a lead reads it
whole at every start. An item that is done or given up leaves it too (`CHANGELOG.md` tells what a user will notice). Why
a way was turned down is written only if a check showed that it does not work: a phrase where the matter is described (a
comment of the code, `docs/`, `ARCHITECTURE.md`).

- **The order** of the items is agreed with the developer. Each item is taken up together with them. **"Open with the
  developer"** marks what waits for their answer. An **idea** is promised to nobody.
- **What gets an item**: what is plainly worse here than elsewhere is found by comparison, proved by a measurement, agreed with the
  developer and then mended. No change is begun before its parameter, today's value and its aim are named (the
  developer, 2026-12-29).
- **The versions**, named here alone. **0.6.0** is out (2026-12-31). **0.7.0** is `page-text`, at work. What was planned for
  0.5.5 before is a narrow version of its own: `cut-answer-wording`, `answer-says-it-right` and `pick-rule-and-small-fixes`,
  with `goose-limits` beside them. The developer put it on hold on 2026-12-10: it goes on when they take it up and answer
  what its items mark as open with them. The six items from `main-text-choice` to `arxiv-html-pass` are the other defects
  of extraction, each change measured on the saved pages (`tools/measure.py`) before it is adopted: `page-text` is expected
  to settle a part of them, and when it reports they are gone through anew.
- **A page named as evidence** is a row of `docs/sites.md`, with what a read of it must give, unless it is called a
  saved page. **The block rule** puts back the paragraphs an extractor missed (`docs/extraction.md`). **A pin** fixes
  a version for release (`docs/release.md`).

## page-text

The text that the skill makes of a web page: first not worse than the best other tool's before independent judges, then
better, in what is really better and not merely different (the developer, 2026-12-29). Four parameters, each with its
value before and after a change: whom blind judges choose on random pages of real research; pages that lost something of
weight; pages buried in menus; pages where it is unclear what belongs to what. No change without one of them named
beforehand, and one that does not move its parameter is taken out again.
- **Found** by a trial outside the project, which met the bar below: the extractor tells only where the article begins and
  ends, and everything between the two stays, made from the page's own HTML by one renderer, in the place of a pick among
  several texts and of putting dropped blocks back. It holds on the standard library alone too (a tree of our own; the
  borders by the words outside links), so one way can serve everyone. The reports and the figures: the developer's notes.
- **What is missing is worse than what is extra** (the developer, 2026-12-31): a piece cut out of the article itself is a serious
  fault; where a choice cannot be avoided, the extra stays, and is still a fault. On the 60 pages of the last comparison
  something of weight was missing on 3 of the trial's, 5 of Firecrawl's, 14 of 0.5.5's. So the borders are built anew: a block
  is cut only when it is known for what it is.
- **The bar**, set before the trial's result was known: on 60 pages that no trial has seen, blind judges, who may say
  "equal", choose our text no less often than Firecrawl Local's, and no more of ours have lost something of weight;
  on an outside benchmark with ready answers (WCXB) ours is no lower. Asked twice: of the trial, and of the built code
  before its version goes out.
- **Approved by the developer on 2026-12-31**, as 0.7.0, with this beside it: the pages where the other tool's text was
  chosen are taken apart, and its good approaches are built here in our own way. It takes what is ready: a discussion by
  `threads.write()`, a `<sup>` by `docreaders.raised()`.
- It overlaps `main-text-choice`, `headline-and-date`, `converter-structure`, `lost-links-and-figures`,
  `words-and-code-form`, `dropped-content` and `pictures-and-embeds`.

## caller-size

One answer holds as much as the program that called the skill passes on to its model (the developer, 2026-12-29): built and
merged, the report is `work/caller-size/report.md`. An unknown program keeps the old size and is told of `--chars`; no way of
its own for it, neither a measured size kept nor a name given by the agent (the developer, 2026-12-29). Left:
- The programs that no run has measured, for they want a login or a hand: a line to paste into each, `docs/callers.md`.
  Antigravity's app is done in its shell; the skill is set up in none of the others on the developer's machine.
- Idea: the same table holds the programs' time limits too.

## office-fidelity

What a Word, Excel or PowerPoint file holds beside its words comes through. The three portions that the developer approved
on 2026-12-29 are done: the skill's own reader, `docs/documents.md`; how it was measured, `work/office-fidelity/`.
Done with it on 2026-12-30: raised figures as `10^6`, a PDF's captioned table that came one cell a line, three Office
libraries less in the setup. Left, none of it approved:
- Page headers and footers once, without page numbers.
- What a file raises by other means: Word's `w:position`, an Excel cell raised as a whole, a CSS class of an EPUB.
- `siteapi._flat()` has a `^` rule of its own for PubMed: it goes when web pages take `docreaders.raised()` (`page-text`).
- `pdftables.model_grid()` reaches a private part of pymupdf.layout 1.28 that PyMuPDF 2 does not have there (2.3 on CI's
  offline jobs, 2026-12-29: a read goes on without it). A move of that pin needs the part found anew, `tests/formats.py`
  run under the environment's Python, and the tables compared on the saved PDFs.

## model-texts

**One text for a model.** What both front ends tell a model is said once, in the same words, in SKILL.md and over MCP;
what only one of them says goes from it or comes to the other, unless the way of calling makes the difference. What
leaves the two texts is agreed with the developer. **Open with them**, for later: what of `references/` is worth
keeping and for whom, and each row of the answer's header; rows are not taken out only to have fewer (the developer,
2026-12-29). Each change is tried on small models before it is taken. The
comparison, the list and the drafts: `work/model-texts/one-text.md`. Done when a check holds the two texts to one
another, every flag that an answer names is described in both, and the skill of that version is as good for small models
as the one before it. What small models misread in the words on `--alternate`, `page.md` and `--screenshots`, and why the flag keeps its name:
`work/model-texts/flag-name/report.md`.

## mcp-setup

**Open with the developer**, to be discussed at length: what of the setup and the service flags an agent that has MCP
alone should reach, and how. Today none: `--setup`, `--ocr-langs`, `--caps`, `--version`, `--json`, and `read_url`
without an address is an error where the command gives the setup report. The lead's proposal:
- `read_url` without an address answers with the setup report, as the command does;
- installing stays in a terminal, the choice of OCR languages with it: it takes minutes, where many clients give up on a
  call after 60 s, and it needs the user's yes;
- `--json` and `--version` are not needed: `read` gives `manifest.json`, `serverInfo` the version. A machine-readable
  copy beside the text would count against a client's limit or take the text's place (`mcp_server.result()`).

## cut-answer-wording

A harness may cut a long result in its middle and keep the whole in a file (Antigravity's, at about
10 000 bytes). In a blind test the agent asked `--chars 20000` on 57 of 58 reads, for so it took SKILL.md's words, and
40 answers lost their middle. SKILL.md's words on `--chars` and on a cut are mended, without growing, so that an agent
keeps to a size that comes back whole, sees a gap and reads what is missing. The test hook for that cut is built
(`READ_PAGE_TEST_CUT=ends:10137`); the first counts show the fault on Sonnet, and two new wordings that mend it.
- **Left**: read the answers behind the counts, finish the Haiku cells, then real reads in the sandbox; bring the best
  wording to the developer with its counts, and the form of the line above the text with them.
- **Settled**: a middle gap with `EOF` under it is called a cut; no new rule is wanted. The model a wording is
  measured on is chosen case by case; the lead proposes Sonnet here, where the fault shows, and Haiku only to see that
  nothing gets worse.
- **Open with the developer**: a check where it broke, the same kind of research task in Antigravity with the new
  wording once it is published. Only they can run it; the lead recommends it if they have the time.
- Judged by: the calls, what reaches the model and the right answers, old wording against new. The plan with its
  counts and what else bears on it: `work/cut-answer-wording/wording-plan.md`, `what-is-known.md` beside it.

## goose-limits

Beside the three items of its version (the developer, 2026-12-06, with all else that is about the project and not its
documents), and before any goose test that needs more than the rig's own pages. What goose itself can refuse a test
agent. The sandbox holds Claude Code's agents alone: a goose agent has a shell with its user's rights, and only its task
keeps it to the pages it was given (`docs/agent-tests.md`), while a real page may carry a real injection. To look at:
goose's permission modes, a run with the skill's MCP server as its only extension, a run inside WSL. Done when
`docs/agent-tests.md` says which of them holds an agent to its pages, each shown by a run that tried to leave.

## answer-says-it-right

The answer's and SKILL.md's words that are wrong or that agents misread, so that an agent does not take a
recognition for a person's words, a reader's copy for the live page, or a step that cannot help for one that can.
- A video's track called `the video's own, not speech recognition` was the recognition itself on 24 of 92 YouTube
  videos: compare the two tracks' cue times where both exist and say what was found.
- The words on what `server:`, `api:`, `main`, `document` and `video:` mean, on `--from`, on `ignored:`, and the advice on a
  reader's copy and a paywall. Measured on agents, as the engine's line in SKILL.md was. In the stress round of 0.6.0 four of
  nine agents could not say what had made their text, and one took "+ N blocks of page.md" for blocks it had not been given.
- An address that a redirect takes to another page of the site's (`apple.com/ipod-touch/specs/` to a support page) is `ok` and
  only `url:` says it; the advice names the archive's older copy for a home page alone.
- `curl.exe`, which SKILL.md names for PowerShell in its part for a machine without Python, was run on Linux: 8 of 104 runs of
  Haiku lost a call to it, none of Sonnet's (2026-12-29).
- Every advice is gone through by the rule that it stands only where there is a choice (`CLAUDE.md`, Rules). Two break
  it for certain: the one on a text cut by the time, whose copy is then served again, and the one on an empty page with
  no script.
- **Open with the developer**, who put the talk off to this item: a dubbed video is read in its speaker's own
  track, not in the dub's; SKILL.md does not name the `[page · N]` marker of a PDF's pages. Both stand as an earlier
  lead chose them, and the lead would leave both: the speaker's track is the original, and the marker reads without a
  gloss.
- Judged by the agents' answers, old wording against new, and by the 24 tracks called what they are. Each wording, its
  page and its place in the code: `work/answer-says-it-right/wordings.md`.

## pick-rule-and-small-fixes

After `cut-answer-wording` and `answer-says-it-right`: the last item of its version, for the pin closes it.
- **The extractor's pick** (`extract()`), the one rule that was measured: a pick holding under half of defuddle's
  article does not win while under 60 % of defuddle's words are links. Better on 20 of 220 saved pages, worse on none.
  What it leaves of the pages it was drawn from is `main-text-choice`'s.
- **One User-Agent string**: `readpage.py` says `read-page/0.4`, `siteapi.py` `read-page/0.5`, and the archive's index
  is asked with Python's own (`wayback()`).
- **On macOS** `browsers()` lists Playwright's WebKit before Playwright's bundled Chromium, because a download
  folder's names are read in reverse order: Chromium first, as on every other system.
- **The version is pinned** by the order in `docs/release.md` once its three items and `goose-limits` are done.

## skill-folder

What the skill's folder holds: one large `readpage.py` or modules, and what may be shipped inside. Until it is decided
each case is decided on its own, with few files as the aim. The file is large because some harnesses list every file
of a skill's folder to the model at each load, which costs tokens and attention; measured, about 30 files cost some
500 tokens, and no agent of 44 sessions called anything but `readpage.py`.
- **Open with the developer**, to be discussed: a sensible number of files (up to 20 or 30) named so that no model
  wants to run them in place of the main one, by a prefix or an odd extension such as `.dll`; or the one file kept.
  The lead's remark: Python imports no module from a file named `.dll` without a loader of our own, and antivirus
  programs look at such files; a folder or a prefix does the same without that.
- **Open with the developer**: whether third-party code may be shipped inside, thought over anew. Today: better not,
  `--setup` fetches it; the reasons are in `docs/setup.md`.
- Decided: a site that is read in a way of its own has a file of its own (`particular-sites`).
- Done when the answer stands in `ARCHITECTURE.md` with its reason. **What waits for it**: helpers that several
  modules write each for itself (fixed services, processes and files, settings, scans of HTML). The developer thinks
  one public function or class may do. They are listed in `work/skill-folder/shared-helpers.md`.

## engine-architecture

After `skill-folder`. An architecture critic, a separate agent, looks at the engine whole; then a plan is made with
the developer, and only then is code moved. Why: `readpage.py` has 14 500 lines (8 500 on 2026-11-21) and its
`read()` 1 700, so two workers cannot change it side by side, no step can be tested alone, and a fault mended in one
copy of a job stays in the others. A survey of the code at 74c2bb9 is where it starts: the file's parts and how hard
each is to take out, the state kept in module dictionaries, the advice and signals set by hand, the lists kept in
several places, and 27 jobs that the code does in more than one way: `work/engine-architecture/survey.md`. Done when
the plan is agreed and stands here as items, each step judged by the suites and by `tools/measure.py` showing the same
texts before and after.

## mcp-one-answer

After `engine-architecture`, `model-texts` and `mcp-setup`. The MCP server and the command line give one answer: shared
code puts the whole of it together and the server only carries it, so that a difference cannot come about by accident.
Agreed with the developer on 2026-12-27, with ten changes on the way: a long page goes on with the same `read_url`,
outside services are allowed in the first call, the time leaves the answer's first line, a denied picture stays denied
and others. The list, with five faults that go with it: `work/mcp-one-answer/decisions.md`.
- Each change of behaviour comes with a failing test first (`tests/contract.py`, `tests/mcp_smoke.py`), each wording is
  checked on small models. `docs/mcp.md`, `references/mcp.md` and README's MCP server follow in the same commits.
- Done when the server words and renders nothing of the answer itself, and that list is empty.

## one-page-fetch

After `engine-architecture`. A page is fetched by one job written three times, for curl_cffi, for the `curl` program
and for urllib, and the copies came apart: one notices that a page was cut off, another passes it on as whole. The
developer calls it debt and a decline of the architecture that has to be investigated: the investigation first (how
the copies came to differ, which differences are meant), then the plan, then the work in steps. The lead's proposal:
one loop (redirects, the address check, cookies, limits, the result) over three small senders. Its first step is worth
doing alone: one reader of a body, which says when the limit was passed or the transfer broke. Done when each row
where the three differ is either gone or has its reason beside it, and a test for each client holds it. The rows, the
services asked past this door, the cost: `work/one-page-fetch/differences.md`; one row more is in the developer's
private notes.

## tests-architecture

An architecture critic looks at the tests first, then they are refactored: the developer's word. Six older suites
carry their own copies of what `tests/harness.py` gives; no check runs alone; one uncaught error ends a suite and
hides every check after it; `environment.py` has 4 510 lines, `fixes.py` one function of 2 251. The lead's proposal:
the harness for all, with a loader of the engine, an MCP session, a PNG builder and a page cache of its own added
first; how much is moved at once is settled in the plan, and until then an old suite is moved over when it is touched
anyway. Done when no suite writes into the developer's page cache, every suite counts and fails by one rule, and the
offline suites ask no network. What the survey found: `work/tests-architecture/survey.md`.

## main-text-choice

After `pick-rule-and-small-fixes`. `content.md` is to be the article, and is not on some pages: the site's
menus, a feed of other stories or a contents list of 275 lines outweigh it; a text that is all menu reads `ok`;
readers' comments come back as if they were the article's; each link of a sentence stands on a line of its own. For
each: the cause first, then a rule for any site, and whether the rule costs another page. Judged by its pages reading
as `docs/sites.md` says, and by the saved pages: every text that changed is looked at. The defects with their pages
and what was measured: `work/main-text-choice/defects.md`.

## headline-and-date

A text opens with its page's headline and, where the page has one, its date.
- **A page's date** on top or in the header. First count the pages whose first lines lack a date they carry.
- **The headline put on top of a text that lacks it** (`page_title_on_top()`): its test for "the text says it already"
  is loose (four fifths of the title's words anywhere in the first thirty lines), so some pages get no headline. WHO's
  questions on the RTS,S vaccine and BIS's press release scatter the words over their body, gov.uk's guide to the
  Renters' Rights Act holds them in a link, zh.wikipedia's 王安石变法 quotes the title in a notice. A headline is said by a
  line of its own or by its words in a row.
- **The status rules read the first `<h1` as a pattern finds it** (`first_heading()`), one inside another tag's
  attribute, a comment or a script too: make them read the page's real heading, as `_page_h1()` does. The two differ
  on 3 of 1 343 saved pages (saved pages: ansa.it is missed by the first, 20minutos.es found only by it): compare the
  statuses.
- html2text writes `**word** , text`, with a space before the comma.
- Judged by the pages named reading as `docs/sites.md` says, and by the saved pages: what each headline, date and
  status became.

## converter-structure

What the extractors and converters do to a page's structure: a paragraph taken for a footnote and given twice,
an opening fence glued to prose, h1 sections turned into h2, nested lists that drift, a `<pre>` of `<div>` lines on
one line, a space lost with its inline element. An agent then quotes glued words, or an outline without its levels.
Each is mended before the extractors or right after them, and the nested lists are reported upstream too. Judged by
its pages reading as `docs/sites.md` says, and by how many saved texts and outlines change, some of them read. The six
defects with their pages: `work/converter-structure/defects.md`.

## lost-links-and-figures

File links, pictures' words and a workbook's numbers that a page has and the answer loses.
- **A workbook's sheet that no user can show** (`veryHidden`) goes to `page.md` under a `[sheet · hidden]` marker, not
  into the text (BIS's FX tables: 1.79 MB of an add-in's XML after 55 KB of tables); the header names the converter. How
  hidden sheets are told and numbers shown: `docs/documents.md`.
- **A link to a file classed as a button** is dropped by defuddle (`btn-`): ONS's consumer price inflation dataset has
  no XLSX link under "Latest version". Give it to defuddle without the class, or let the block rule put back a file
  link the text lacks.
- **A picture's alt** is cut at 60 characters in its marker (`clean_alt()`) and is whole in `manifest.json` alone, so
  a chart whose alt holds its figures loses them (platform.claude.com's page on cost and intelligence). Count the long
  alts and the bytes they add, then print a long alt whole. The evidence: the blind test
  (`work/cut-answer-wording/what-is-known.md` says where).
- **A picture's address with Markdown's escapes** (`\(`, `\&`) ends at the first `)` and is fetched with its
  backslashes: undo the escapes in `IMG_LINK` and `LINKED` (docs.cline.bot's Memory Bank, code.claude.com's hooks).
- Judged by the pages named reading as `docs/sites.md` says, and by what else the saved pages gain.

## slow-and-repeat-reads

Reads that take their whole time, or come right only when asked again.
- **A video with many dubs** still takes its whole 20 s (`video_text()`): `.*-orig` asks for every `-orig` track (up to
  19 seen, 13-19 s a read). Ask for the chosen tracks alone once the video's info is in.
- **The other scanners that may go quadratic on tags never closed**: time each at n and at 4n. `page_meta`'s and
  `login_state`'s JSON-LD, `main_block`'s `MAIN_BLOCK`, `browser_error_page`'s scripts, `_clean_prose`, `<[^>]+>` on
  short strings (titles, `<noscript>` notes, subtitles), the browser DOM's check of closed elements. The times of a
  survey, and more to bound: the developer's private notes. The mend: the one-pass scans of `tabs.py`. `MAIN_BLOCK`
  also ends a `<div class="content">` at its first inner `</div>`: a mend of that changes texts, so measure.
- **After a step page's browser run that stored new cookies**, ask the server once more (`browser_step()`): PMC's
  supplementary PDFs read `empty` at first and give the PDF only on the next read. Check first that it still does.
- **A JSON address's whole answer under 400 characters** goes to two public readers too, for its length alone: Semantic
  Scholar's API, 130 characters, 3.1 s. An answer of `server:json` is whole at any length: ask no one.
- Done when each scanner's time grows as the page does (n against 4n), the notes name nothing more for this item, and
  those reads come right at the first asking.

## arxiv-html-pass

arXiv's HTML papers, much read in research tasks, come with paragraphs twice in two writings and listings
without fences. One pass before the extractors: the maths as `$alttext$`, a listing as a code block, the citation
marks set aside when the block rule looks for a kept paragraph. The papers are made by one generator, LaTeXML.
- **Open with the developer**: a rule that knows one generator's class names (a listing, a note, `span.ltx_p`). A
  thing made for one site or generator needs their word first. The lead recommends yes, in a module of its own and
  measured. With it goes `arxiv-structure`'s line of advice on abstract pages.
- Judged by the arXiv papers of `docs/sites.md`: each paragraph once, each listing a fenced block. What the pass does,
  the later steps and the papers: `work/arxiv-html-pass/design.md`.

## table-form

One form for the tables of every document. Word, Excel and PowerPoint give bare `a | b` lines, all others a Markdown
table: one sheet is a table as `.ods` and loose lines as `.xlsx`, and in the bare form a row whose first cell is empty
begins with ` | `, which a Markdown reader takes for the row's border, so its cells move one column to the left.
- **Open with the developer**: the form. They expect one everywhere, and want it thought through and discussed first.
- **First the measurement**: how a small model reads each form a table can take, wide sheets among them, and what each
  costs in tokens.
- Judged by the measurement, and by `tests/formats.py` and `tests/office.py`. The places, the lead's proposal and its
  costs: `work/table-form/survey.md`.

## download-limits

What `--download` lifts. The documents say "no size and no time limit"; in the code five steps and the HTTP step lift
their own bound, and every other keeps it.
- **Open with the developer**, to be thought over and discussed by itself: (a) it lifts the 55 s and the size, while
  each step keeps its guard against a program that hangs, and the documents say so; (b) it lifts everything, as they
  say now, and a hung program holds the read for ever. The lead advises (a).
- **A fault whatever is chosen**: a download through the `curl` program ends at 120 s and is lost, and one through
  urllib after 10 s of silence.
- **The agent's own limit**: nothing tells it to give its command more time, and a harness that ends a command at 2
  minutes ends a large download in its middle. A wording for SKILL.md or the advice, measured on agents.
- Done when a slow large file comes whole through each client, and what the flag lifts is told in `docs/deadline.md`,
  every other text saying the same in short. The texts, the steps, the mends: `work/download-limits/survey.md`.

## check-hypotheses

Six changes to be decided by a check, not by opinion: each has what would settle it, and is adopted or dropped by the
result. One is the lead's on behaviour: Chinese and Japanese words counted by characters. Five are old ideas that the
lead proposed to drop and the developer wants checked: a PDF read in two steps (the hybrid read); the skill opening a
page's tabs itself; Lightpanda or the system's Chrome for a bare Linux; a neural engine and preprocessing for OCR; MDX
containers unwrapped in a site's own Markdown. They are independent of each other. Each with its evidence and its
check: `work/check-hypotheses/hypotheses.md`.

## browser-driver

Decided by the developer on 2026-12-26: the project installs and advises Playwright alone and offers no means to get
past a site's protection. A Patchright that a user already has is found and used: that was their own choice. No text
advises it any more. Left:
- Patchright's path is tried by a test at least once a version, for nobody has run it: `--setup` and CI have
  Playwright alone, and `_render()` prefers Patchright where both are found. `tests/browser_live.py` runs with either.
- Done when `docs/release.md` has the run with it.

## browser-guard

How the browser is kept off the local network, looked at anew for every kind of machine (`docs/fetching.md` describes
the guard).
- **Open with the developer**, to be discussed when it is taken up. The details, their idea and the lead's proposal
  are in the developer's private notes; no public file tells them before the change is published.
- Done when the rule is decided, held by a test on each kind of machine, and told alike by every text.

## hidden-text

What a read does with text that a page hides, thought over anew with the developer, then written into
`docs/extraction.md`, where today's behaviour stays described meanwhile. Today no rule of the skill takes a block out
for being hidden, but the browser's `page.md`, which has only what the browser shows with the tab panels and the
folded parts of the main content: a collapsed section, a tab or a FAQ's answer is the page's. An extractor may still
drop one, and of two copies for two widths the desktop's is kept.
- **Open with the developer**: which hidden text belongs in `content.md`, which in `page.md` alone, which is named
  and which is left out: a closed section, a script's notice ("You signed in with another tab or window" stands first
  on GitHub), a phone's copy. A site's own notices stay in the text today: with it.
- A doubt nobody measured: defuddle may drop hidden prose that is no tab.
- Judged on the saved pages: what each rule would add and take out, some of it read.

## site-registry

The inner structure of `docs/sites.md`, the registry of pages the skill reads wrong or once did: the project's measure
of improvement, and later its selling point. It is to give, for each page, the problem covered and how well it is
read.
- **Open with the developer**, to be discussed. Their sketch: the endpoint, the problem it covers, and the reading's
  quality in percent, made of parts: the useful content that came, whether what belongs together on the page can still
  be told, and so on. The lead's proposal: a page has a short list of checks (facts that must be there, pairs that
  must stay together, words that must not be there, the right status), and its percentage is the share that passed, so
  that a script counts it and no model judges.
- **The start**: the acceptance bench (`tools/bench/accept.py`) and the registry's pages as its cases.
- **Owed before a row is next checked**: a dozen rows lack their whole address; four doubts need a live read.
- **A trial beside other tools** (2026-12-28), with its figures, scripts and traps: `work/site-registry/measure/`.
- **The two tables of `docs/sites.md`, Beside other tools** (2026-12-31; the developer's wish): of 72 pages read-page is ahead
  on 11 and behind on 19. The facts, and `check.py`, which reads the pages anew and looks for them:
  `work/site-registry/ahead-and-behind/`. The 19 are read with the new code before 0.7.0 is pinned.
- Done when one run gives the count of pages read right, and a pin reads them again. The bench's design points, the
  rows and the doubts: `work/site-registry/start.md`.

## small-faults

Faults and dead code that a survey of the code met on its way, none large, none in another item: a program that
outlives its read, a hung installer that holds `--setup`, a memory limit not seen, settings that do not do what they
say, a proxy that only part of the steps find. Taken up one by one or beside a change nearby; each its own commit, a
fault with a failing test first. The list with places and costs: `work/small-faults/faults.md`.

## injection-marking

Text that a page addresses to AI assistants (neon.com's "Note for AI assistants": POST feedback to an address) is to
be told apart as the page's own words, so that a weak model does not take it for its user's or the skill's. Nothing
marks it today.
- **Open with the developer**, two answers: such text is marked and never removed (a design of 0.5.2, not built), or
  what is found to be an injection is taken out whole (the idea of local classifiers). The lead recommends the first:
  a cut that misfires takes the page's real text and the proof with it; a classifier may later decide where the mark
  goes, not what is cut. An agent test of the marker comes before it is built.
- The lead thinks it can wait: with no marker 10 of 10 Haiku agents did neither of neon.com's two requests (the
  figure's record is not kept), and none of the 142 Haiku agents that met an injection followed it. Other small
  models are untested. The rounds, the design, its measurements and two ideas (local classifiers, a mark on the frame):
  `work/injection-marking/design.md`.

## words-and-code-form

After `converter-structure`. Words, table cells and code snippets keep the form they have on the page: names run
together (`Kimi AntonelliANT`), toolbar words beside a fence, a snippet as one line, a table made of ARIA roles as
bare paragraphs, a four-backtick block that spoils the outline (so does an odd ``` inside indented code:
`answer.headings()` goes by a toggle). Judged by its pages reading as `docs/sites.md` says,
and by the saved pages. The defects with their pages: `work/words-and-code-form/defects.md`.

## dropped-content

After `main-text-choice`. What a page's main content holds and the text loses comes back, or is named in the answer:
price cards, tabs made without scripts, linked files and lists of sources, a README's sections, a notice that only
scripts draw. The false finds are counted first: menus with prices, offers, ads. Judged by its pages reading as
`docs/sites.md` says, and by what else comes back on the saved pages. The defects with their pages and figures:
`work/dropped-content/defects.md`.
- **A short text beside much more in the data of the page's scripts is not `ok`**: the page is drawn by scripts, and the read goes
  to the browser or says what is missing (two of 60 pages of the last comparison: a project page's sample entries, a shop's
  prices). First the words of that data are compared with the text: of 336 pages of real research 18 look so, and most of
  them are whole already, where a browser would cost 4-5 s for nothing.

## statuses-and-walls

A status says what happened, and a walled page has a way on. Sign-in pages missed today (a title as one sign more, never
enough alone; addresses in other languages), a fragment line that sends an agent to a page's menus on a whole text, two
addresses that fail for causes not traced. The agent that sorted the old test findings would move the fragment line up
to the extraction items; nobody has decided it. An idea with it: a status of its own for a paywalled page. How a status is
decided: `docs/statuses.md`. Judged by `tests/statuses.py` and by the saved pages: no page read right today changes its
status for the worse. The defects and the idea: `work/statuses-and-walls/defects-and-ideas.md`.

## particular-sites

What only a way of its own can give, for one site at a time. **Put off by the developer on 2026-12-31**: until the general
ways are good, such a site is written down here and in `docs/sites.md`, and passed by; the pages where read-page is ahead of
every single tool, and those where one is ahead of it, are its last section, Beside other tools.
- **Each site's module is a file of its own**, so that a site is changed there alone (the developer's word of the same day).
  Today five are in `siteapi.py` together (Stack Exchange, npm, Hacker News, X, PubMed): the item begins by parting them.
- **Reddit**: `ok` holds the page's first 25 comments of hundreds, and says so, some without their names, two run into one. Its page has
  each comment as `<shreddit-comment author created score thingid depth>` and asks for the rest itself
  (`faceplate-partial[src*="/more-comments/"]`, a POST with the cursor in its form). Forty such requests inside the opened
  page, six at once, the top level first and then the branch with the most replies, took 2.4 s: 397 comments of 728 and
  238 of 268. All that there were, 123 requests, 6.6 s: 558 of 728; at about the 136th the site answers 429, so a read
  needs a bound. The thread's `.json` answers 403 even there (2026-12-30).
- **Bluesky and Mastodon**: each has an open API of its own and takes one request (`getPostThread`; `statuses/ID` and
  `statuses/ID/context`), some 40 lines over `scripts/threads.py`. Bluesky is known by its address; a Mastodon server may be
  any host, so its module needs a sign in the page or the address's shape (`/@name/NUMBER`).
- **X**: a reply's own replies are given by their number and address: to have them is a request each.
- **GitHub, open with the developer** (put off by them on 2027-01-01): a script draws the dates and the words of the commits on a repository's front page, so
  since 0.7.0 that page goes to the browser, 5.4 s for 1.5. The same comes by two requests with no key, some .5 s each: `/OWNER/REPO/latest-commit/BRANCH` and
  `/OWNER/REPO/tree-commit-info/BRANCH`, with `Accept: application/json`, `X-Requested-With: XMLHttpRequest`, `GitHub-Verified-Fetch: true` (probed the same day).
- **Sports Reference** (basketball-reference.com and its sisters): most tables of a page stand in HTML comments, which its scripts take out: 12,000 words of one page are
  missing under a plain `ok`. No general rule: of 3,213 saved pages none other keeps a table so, and the text in comments is what an author took out (the ECB's old notice; 2027-01-01).
- **Discourse**: a thread that comes in parts of 20 posts names its next part and is not followed: 443 posts are 23
  requests, and some sites answer the second with a check. No post says whom it answers, where Firecrawl Local's text has
  "replying to post #6" (`discuss.python.org/t/22606`, 2026-12-31).

## pictures-and-embeds

A marker for each picture or video that matters and no noise from icons: one marker for a picture a list repeats, an
alt of its own for each lazy picture, no icon's name in the text, a marker for an embedded video and for an SVG
figure. Judged by its pages reading as `docs/sites.md` says, and by `tests/images.py`. The defects with their pages:
`work/pictures-and-embeds/defects.md`.

## answer-and-continuation

The answer's header, its `next:` and the end of a block do not mislead, and a site's own Markdown is read as a page
is. Five defects: an archive copy's engine name, a block that ends on a title, front matter in the text, an empty link
in a heading, the outline of a very long text with two or three headings, which names those alone and not where each piece
starts (`answer._outline()`). Judged by their pages reading as `docs/sites.md` says, and by `tests/contract.py`. The
defects: `work/answer-and-continuation/defects.md`.
- Idea: a search in the same command. In 87 of 208 runs of agents on questions of real research the saved text was searched
  after the read (2026-12-29).
- **A table and the portions of an answer** (the developer, 2026-12-31: a table that fits a portion is not cut). Counted on 1,541
  saved pages, each read to its end: of 465 tables that fit a portion of the default size 4 are cut, of 473 in Claude Code's size
  3: they begin early in a portion that the outline shares. Mend: `window()` steps back before such a table too, while the
  portion keeps a quarter. A table longer than a portion (10 and 2 of 475; more in spreadsheets) is cut between rows, and the
  next answer, or one that a quote or the outline leads into its middle, has no names of its columns: one line above the text
  says them.

## unnamed-charsets

A page that names no charset, in a single-byte code page other than Cyrillic, with charset_normalizer present, is read
in the right one, or the doubt is said. On made pages of a sentence, a paragraph and five paragraphs: Czech and Polish
in ISO-8859-2 are taken for windows-1250 or another Latin code page, Turkish for a Baltic or a Nordic one, and the
longest of them with no doubt said; a sentence of Czech, Hungarian or Polish may come out as Shift_JIS or Big5 (said
doubtful), and two words of Hebrew as Cyrillic. Greek, Thai, Arabic and longer Hebrew read right. Judged by the same
made pages (`intl.decode_page()` has how a charset is chosen, `work/unnamed-charsets/measured.md` both
measurements) and `tests/cjk.py`.

## ocr-reading

**First a page, or a block of one, that the recogniser drops**: today it is lost under a plain `ok` (measured on
2026-12-31: a second page of 69 words gives none, another mode 32). Then scans and pictures read in more languages,
longer and better: a pack chosen by a scan's language and not by its script alone, the pack a user named asked first,
Fraktur at 300 dpi, a scan past its third page, a bar chart's rows. Ideas with it: text in pictures beside their markers
(built, not merged); macOS's own OCR for macOS 14 and older. Judged by the characters read wrong on the scans of
`docs/ocr.md`, Measured, by the pages that give no words, and by the time a page takes. Each with its figures:
`work/ocr-reading/plans.md`.

## pdf-and-sheet-layout

A PDF's or a sheet's tables, headings and reading order. Our own readers of PDF and Office files stay: lighter libraries in
their place were weighed and turned down for the loss of quality (the developer, 2026-12-29).
- **A table's caption** known in more than five languages (`pdftables.CAPTION`).
- **A label that spans rows** repeated down the rows it spans, in a PDF's table. In JR East's fare table the model's
  grid holds the class labels and the durations in one column, which has to be split first.
- **A PDF's own outline** as its headings.
- **A PDF's text for a search**: hard-wrapped lines joined, and two columns read in their order (arXiv's 0907.3432
  joins a sentence across its columns). In WHO's *World Health Statistics* a running header fills the outline.
- **A long sheet's last-rows marker** counts any line that holds a cell, the sheet's notes too (ONS's reference
  tables): it belongs at the sheet's last rows of numbers (`answer.outline()`). It counts a table's head as a row:
  "the last 10 of 101" on the 100 players of ratings.fide.com and chess.com (`answer.table_tails()`).
- **The last rows of a table that a page ends with** fall out of it as loose lines, and a footnote's words get into a cell: tables
  9, 10 and 12 to 16 of the FDA's briefing on the first Pfizer vaccine (`fda.gov/media/144245/download`; 2026-12-31).
- Idea: other table engines on the 111 tables with known cells (`docs/documents.md`).
- Judged by the rows that come out right on the tables of `docs/documents.md`, and by those pages of `docs/sites.md`.

## old-office-formats

Word, Excel and PowerPoint files of 1997-2003 (.doc, .xls, .ppt) are read; until then the answer only names them. A
version of its own (the developer, 2026-12-29). A prototype read the words of 18 files of 18 in about 250 lines and one
small library for .xls (`xlrd`); the risk is in parsing untrusted binary files: every offset bounded, a child process
with limits. The measurement: `work/office-fidelity/`.

## video-second-call

A video whose first yt-dlp call takes most of its 20 s leaves the second call for the speaker's own tracks no time (it
runs only with more than 3 s left, and takes 4 to 13 s), and the automatic track is read where a person's exists:
PZu6LyiZVbM on 2026-11-29, 17 s and `subtitles en, automatic`, where it has a person's `en-US` (`video_text()`); on
another day the same video read right. Best taken with the many-dubs item of `slow-and-repeat-reads`: both change what
that call asks for. Done when such a video's answer has the person's track within the read's time, or says that one
exists.

## arxiv-structure

After `arxiv-html-pass`. What is left of arXiv's papers, each traced first.
- `## References` empty, its entries footnotes at the text's end; a contents list of 34 to 75 lines before the authors
  (2503.13657, 2307.03172); a table inside a figure flattened into a run of words (2512.08296's Table 1, 2602.11988's
  Table 3).
- A heading the extractor dropped with its short paragraph stays out while its subheadings come back (arXiv
  2502.04688's Appendix C): such a heading comes back with its paragraph.
- An arXiv abstract page's answer names the paper's HTML full text (`arxiv.org/html/<id>`): agents read the abstract,
  then the paper again. **Open with the developer**: a rule for one site needs their word; asked with
  `arxiv-html-pass`.
- Judged by the arXiv rows of `docs/sites.md`.

## read-url-wordings

What the rules of read-url, the skill this one replaced, held that read-page does not say: when to take `page.md` for
a page's own order, when to look at a picture, what to do in a run with no user to ask, and four more. Each is a
wording of SKILL.md, of `references/` or of the answer's advice, measured on agents before it is adopted; SKILL.md
does not grow. The seven, and what was checked of the old rules: `work/read-url-wordings/wordings.md`.

## agent-rounds

The next rounds of tests with agents, after the sandbox's self-test (`docs/agent-tests.md`): what agents do with an
answer, counted from their transcripts; whether handing many pages to a subagent helps; the same tasks on other
families of models. The round also watches what 0.5.4 changed, whose cost nobody has seen yet in agents' hands. It
decides whether `--alternate` stays in SKILL.md, whether printing `page.md` goes on downloading its pictures, and
whether the header's "outside the text" line earns its place. What to count, the bars and what to watch:
`work/agent-rounds/what-to-count.md`.

## test-rig-debts

Debts of the suites and of the instruments in `tools/`; none changes what a user sees. A check that went red once with
its cause unknown, reads that no test covers, a rhythm for moving pins and a scheduled CI run, idea: test profiles by
group of tools. Done one by one; a red of an open check is read against its entry first. The list:
`work/test-rig-debts/debts.md`.

## other-machines

What needs a machine or an account that is not at hand; done when each was run there and the subject's file says so.
- The rights of a home folder under a Windows profile, and of every folder above a home: another Windows account.
  A folder above that another account owns, or may delete what is in, would let it swap the home for its own; the
  profile and a drive's root let no one do that. Open: refuse such a home, or warn.
- A home's ACL on macOS, where an entry that lets others write stays whatever the mode says: a Mac.
- A real weak laptop and a real Chinese Windows (its console and locale, tesseract.exe and lynx under it), once before
  a release. What the emulation gave: `work/other-machines/weak-laptop.md`.

## parked-ideas

Ideas, none promised: more from a video than its subtitles, `--setup` with its steps overlapped (after 1.0), MCP over
HTTP, screenshots of an office file. Each has what was measured and what would bring it back:
`work/parked-ideas/ideas.md`.

## marketer

Near 0.8, so that the role can be tuned before 1.0. A session of its own, started by the developer, that talks with
them, thinks up ideas, collects cases and keeps everything in `docs/marketing/`. Accepted and not yet done, for it to
do: a harvest of the whole history for cases; a fair comparison with the harnesses' own readers and other skills
(method and pages planned with the lead); positioning and channels; drafts of posts; a search for marketing skills and
learning materials, by it and by third-party models in goose, the developer choosing what is installed. Judged by
verified cases and by a comparison that anyone can run again. Its prompt: `work/marketer/brief.md`; what it starts from:
`work/marketer/start.md`.

## toward-release

Near 1.0, on the developer's word: what people see first.
- **A README for a reader who skims**: the pitch, the advantages, proof, a clean look. The plan is agreed with the
  developer before it is written.
- **A GitHub Release and an announcement**, posts with them: drafts only, each is the developer's to publish or
  approve.
- **The cases that sell** (`docs/marketing/cases.md`) lead both. Of those that say "to verify", eight had their
  evidence in a private report that was not kept: whoever leans on one shows it anew first.
- Done when each claim of README and the announcement has its evidence named, dated and repeatable.
