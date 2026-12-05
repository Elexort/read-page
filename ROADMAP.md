# Roadmap

What read-page has put off: planned work, things that wait for a measurement, ideas, and what waits for the
maintainer's word. An item may stand here with no date and no version. One that is taken into work leaves this file;
done, it is in `CHANGELOG.md`; turned down, it becomes a line of `DECISIONS.md`.

## Next: 0.5.5

A narrow version, by the maintainer's cut of 2026-12-06: what the blind test showed of a cut middle, the answer's
words that are wrong or misread, one measured rule of the extractor's pick, and two small things. The other
defects of extraction wait for 0.5.6, below.

- A harness that cuts a result's middle near 10 000 bytes and keeps the whole in a file: its form in
  `READ_PAGE_TEST_CUT` and in the contract suite, its limits in `docs/answer.md`, and what SKILL.md says of
  `--chars` and a cut, measured on agents under a cut of that shape. Antigravity shows the first and the last 4 947
  bytes and counts its own header of about 123 bytes; an answer of the default size passed whole, 34 bytes under.
- A person's track that is the recognition. On 24 of 92 YouTube videos the track listed as a person's kept the
  automatic track's cue times: the recognition uploaded as it was, or mended in YouTube's editor (`docs/video.md`).
  The answer calls each `the video's own, not speech recognition`. Compare the two tracks' times where both exist
  and say what was found, in the answer and in `references/video.md` and `references/answer.md`, which word it too.
- The answer's words that agents misread, measured on agents as the engine's line in SKILL.md was. The engine's
  line says that `server:` is the site's own Markdown or data, fetched by this machine, and that `main`, `document`
  and `video:` run here; SKILL.md says that `--from "words"` searches `page.md`; `ignored:` names what was used. A
  reader's text gets advice on what the live page did (no answer, HTTP 403), naming `--refresh` where it may pass,
  and a file a reader read says it was not read here; a paywall's advice on a reader's copy says whose text it is;
  after the browser's 403 a public reader's copy "may" hold what scripts draw; no cookie step where the site says
  the page is private.
- The extractor's pick, the one rule that was measured: a pick holding under half of defuddle's article does not
  win while under 60 % of defuddle's words are links - better on 20 of 220 saved pages, worse on none. What it
  leaves of the pages it was drawn from is 0.5.6's.
- The skill's own User-Agent says `read-page/0.4` in `readpage.py` and `read-page/0.5` in `siteapi.py`: one string
  for both.
- On macOS `browsers()` lists Playwright's WebKit before Playwright's bundled Chromium, because a download folder's
  names are read in reverse order: Chromium first, as on every other system.
- To discuss with the maintainer, who put the talk off to this version: a dubbed video is read in its speaker's own
  track, not in the dub's; SKILL.md does not name the `[page · N]` marker of a PDF's pages. Both stand as an earlier
  lead chose them. The lead would leave both: the speaker's track is the original, and the marker reads without
  a gloss.
- Beside the version's own items: what goose can refuse a test agent (The test rig, below). The maintainer put it
  into this stretch of work on 2026-12-06, with whatever else is about the project and not about its documents.

## Then: 0.5.6

The defects of extraction and of reading that the register's rounds and the blind test found. Each is measured on
the saved pages before it is adopted. The agent that sorted the register would add one of the planned items here:
the fragment line that sends an agent to a page's menus (the Federal Reserve's statement, the ECB's rates).

- A video with many dubs still takes its whole 20 s: ask for the chosen tracks alone once the video's info is in.
- A page's date on top or in the header. First count the pages whose first lines lack a date they carry.
- The other scanners that may go quadratic on tags never closed: time each at n and at 4n. `page_meta`'s and
  `login_state`'s JSON-LD, `main_block`'s `MAIN_BLOCK`, `browser_error_page`'s scripts, `_clean_prose`, `<[^>]+>`
  on short strings (titles, `<noscript>` notes, subtitles), the browser DOM's check of closed elements.
- The extractor's pick lets a text full of other things outweigh the article: `main` with the site's menus over
  defuddle's article (Cumhuriyet's "Bir bardak suyun hatırına Bartın"), `main` with 275 lines of contents over
  trafilatura's section (Britannica's Bourbon reforms), trafilatura's feed of other stories over a short article
  (Il Fatto Quotidiano). Find why, and whether a rule costs another page: what 0.5.5's measured rule leaves of
  these three.
- A desktop's copy of a responsive pair given back inside an article alone. Taking `hidden` out wherever a
  desktop width shows the element was measured and not adopted: 98 of 2 158 pages changed, two texts for the worse.
- The status rules read the first `<h1` as a pattern finds it, one inside another tag's attribute too: make them
  read the page's real heading. html2text writes `**word** , text`, with a space before the comma.
- The headline put on top of a text that lacks it: its test for "the text says it already" is loose (four fifths of
  the title's words anywhere in the first thirty lines), so some pages get no headline. WHO's questions on the RTS,S
  vaccine and BIS's press release scatter the words over their body, gov.uk's guide to the Renters' Rights Act holds
  them in a link, zh.wikipedia's 王安石变法 quotes the title in a notice. A headline is said by a line of its own or
  by its words in a row.
- After a step page's browser run that stored new cookies, ask the server once more: PMC's supplementary PDFs read
  `empty` at first and give the PDF only on the next read.
- defuddle takes a paragraph that holds a footnote's reference for the footnote, and the body comes twice (BIS's
  commentary on OTC derivatives): a definition whose words stand in the body is no footnote.
- A workbook: a sheet no user can show (`veryHidden`) goes to `page.md` under a `[sheet · hidden]` marker, not into
  the text (BIS's FX tables: 1.79 MB of an add-in's XML after 55 KB of tables); a number keeps at most 15
  significant digits, as Excel shows it (`2033.2997174419995`); the header names the converter.
- A link to a file classed as a button is dropped by defuddle (`btn-`): ONS's consumer price inflation dataset has
  no XLSX link under "Latest version". Give it to defuddle without the class, or let the block rule put back a file
  link the text lacks.
- A text whose blocks are all menu, on a page its scripts draw, reads `ok`: premierleague.com's table gave its h1 and
  62 lines of menu. Such a text is weak, the browser's turn, or `maybe a fragment` with `--alternate` advised.
- The text of Bloomberg Law's article on the AI Act has each link of a sentence on a line of its own
  (`defuddle (browser)`): the cause by hand first.
- A picture's alt is cut at 60 characters in its marker and is whole in `manifest.json` alone, so a chart whose alt
  holds its figures loses them (platform.claude.com's page on cost and intelligence). Count the long alts and the
  bytes they add, then print a long alt whole.
- A picture's address with Markdown's escapes (`\(`, `\&`) ends at the first `)` and is fetched with its
  backslashes: undo the escapes in `IMG_LINK` and `LINKED` (docs.cline.bot's Memory Bank, code.claude.com's hooks).
- trafilatura glues an opening fence to the line before it, and `text_score` counts a `#` line inside code as a
  heading, so trafilatura's broken text beat defuddle's right one (learn.chatgpt.com's AGENTS.md guide). Then see
  whether the same page's file tree, `## folder/` inside list items, comes right; else unwrap such headings.
- defuddle turns every h1 into h2, so a page of h1 sections and h2 parts loses a level (Chroma's Context Rot: six
  `## Experiment` beside the sections they belong to). Shift the levels before defuddle or set them back after;
  count the outlines that change.
- defuddle's nested lists drift: the first sub-item gets one tab, its siblings two (gemini-cli's GEMINI.md page).
  Override the list rule in `scripts/ddworker.js` or re-indent after it, and report it upstream.
- A `<pre>` whose lines are `<div>`s comes out as one line (agents.md's sample file): a block element inside a
  `<pre>` ends a line before the extractors, and `pre_texts` reads it so.
- The block rule puts back readers' comments after an article's end, as if they were the article's (dev.to). Blocks
  past the text's last block under a comments heading or region stay out, as a paywalled page's do.
- arXiv's HTML papers (LaTeXML), one pass before the extractors: each `<math>` becomes `$alttext$`, so a paragraph
  no longer comes twice in two writings; a listing, line `<div>`s with no `<pre>`, becomes a code block from its own
  `data:` link; the block rule's test of a kept paragraph sets citation marks aside. With it, later: a note taken out
  of the title, and `span.ltx_p` read as a paragraph. The rules for a listing, a note and `span.ltx_p` know one
  generator's class names: the maintainer's word first.
- defuddle drops an inline element that holds a space alone, space and all (`needle-in-a-haystackstyle`,
  anthropic.com): before the extractors such an element becomes a plain space.

## Planned, each measured first

- Tabs made of radio inputs and CSS alone, button groups outside a table's header, the short panels of a tab box an
  extractor drops. Radio tabs were on 3 of the 34 pages of `docs/tabs.md`: pip's and Stripe's docs, which answered
  in Markdown, where no rule on HTML reaches, and PyCharm's prices.
- A scan's pack chosen by its language, not by its script alone: Ukrainian, Belarusian, Serbian, Bulgarian, Persian,
  Urdu. Turkish and Vietnamese in the choice of a Latin pack.
- A Han scan is read with `chi_sim` first even for a user who named `chi_tra`, and with `chi_tra` only while that
  reading's confidence is under 90: whether the named pack first is as right, and sooner.
- A table's caption known in more than five languages.
- A label that spans rows repeated down the rows it spans, in a PDF's table. In JR East's fare table the model's
  grid holds the class labels and the durations in one column, which has to be split first.
- A page whose content only its scripts draw: its own notice brought forward.
- Price cards an extractor drops whole. First count the false finds: menus with prices, offers, ads.
- A title as a sign of a sign-in page, and a sign-in address in other languages: both were left out when the rules
  were made, which read 92 of 187 saved sign-in pages `login_required`.
- A page that names no charset, in a single-byte code page other than Cyrillic, with charset_normalizer present.
  On made pages of a sentence, a paragraph and five paragraphs: Czech and Polish in ISO-8859-2 are taken for
  windows-1250 or another Latin code page, Turkish for a Baltic or a Nordic one, and the longest of them with no
  doubt said; a sentence of Czech, Hungarian or Polish may come out as Shift_JIS or Big5 (said doubtful), and two
  words of Hebrew as Cyrillic. Greek, Thai, Arabic and longer Hebrew read right.
- A PDF's own outline as its headings.
- Fraktur read at 300 dpi: 27.8 % of the characters wrong falls to 16.2 %, and no other script gains.
- A scan longer than three pages: the first three are read by OCR and the others are named. Reading on was built
  window by window and shelved, because it moved lines: it wants a way that moves none (`docs/ocr.md`, The engine).
- A bar chart read by `--ocr N` lost its rows when the second pass turned its coloured bars black at its cut of 120.
  At 100 a made chart read all four rows, and on 33 pictures of text the cut at 100 gained 4 words and lost 1 in the
  same time. Check first that it still does.
- Two doubts of a review, neither measured: a sentence in brackets that starts with `next` and holds a colon may
  blank the code line under it; defuddle may drop hidden prose that is no tab.
- Four readers of code fences open and close one on any line that starts with three backticks or tildes:
  `answer.headings` (the outline), `loading_stub`, `reader_says_gone` and `mdtable.tables`. A four-backtick block
  that shows a three-backtick fence then puts its code's `#` lines into the outline, or hides the headings after
  it. `blockrule.fence_after` follows CommonMark: each of them would use it.
- A video whose first yt-dlp call takes most of its 20 s leaves the second call for the speaker's own tracks no time
  (it runs only with more than 3 s left, and takes 4 to 13 s), and the automatic track is read where a person's
  exists: PZu6LyiZVbM on 2026-11-29, 17 s and `subtitles en, automatic`, where it has a person's `en-US`.
- A rhythm for moving `--setup`'s pins to newer versions, and a CI run on a schedule: neither is set, and CI runs on
  a push alone.
- A line in SKILL.md on handing the reading of many pages to a subagent: an A/B on a small model first, and no
  growth of the file.
- What agents do with an answer, counted from the transcripts of agent rounds: calls with `--file page.md` and
  with `--download`, pictures opened by where they stand, calls of `--alternate`. It decides whether printing
  `page.md` goes on downloading its pictures, whether the header's "outside the text" line earns its place, and
  whether `--alternate` stays in SKILL.md: on 72 pages read `ok` it gained on 4 beyond what is automatic and lost
  on 3, and it leaves SKILL.md if no agent in 30 sessions calls it where it helps.
- `--download` has no time limit, and nothing tells the agent to give its command more time: a harness that ends
  a command at 2 minutes ends a large download in its middle. A wording for SKILL.md or the advice, measured on
  agents.
- Lists of links the text leaves out. The files a page's main content links, named in a `files:` row by address or
  link text, never from menus (WHO's publication page: its PDF; data.gouv.fr's Paris 2024 dataset: its CSV and
  XLSX); 72 of 1 250 saved `ok` reads link a file their text lacks, 16 of them the site's legal PDFs. A list right
  after the article under its own heading put back, or named by `outside the text:` (tianpan.co's References).
- Text a page addresses to AI assistants (neon.com's "Note for AI assistants": POST feedback to an address) marked
  as the page's words: a marker line before it, a row of the header, `signals.to_assistants`, never removed. Five
  rules flagged 10 blocks on 5 of 15 docs pages read live, all true, and nothing on 9 pages about AI; a weaker rule,
  mentions of agent skills, `llms.txt` or `AGENTS.md`, was false on 11 of 20 and left out. With no marker, 10 of 10
  Haiku agents did neither of neon.com's two requests (`docs/answer.md`). The design waits for the maintainer's
  word, and an agent test of the marker comes before it is built.
- A PDF's text for a search: hard-wrapped lines joined, and two columns read in their order (arXiv's 0907.3432
  joins a sentence across its columns).
- Three texts whose causes were not traced: a dataprotection.ie page opens with a footnote's definition (defuddle's
  `[^1]:`), EUR-Lex's GDPR gets an outline of first words though each article has a line of its own, TripAdvisor's
  forum threads hold hotel cards.
- Pictures: one marker for a picture a list repeats, its count said (PyPI's requests page has 162 identical lines),
  and a header that says when an answer added pictures (`+2 pictures`).
- Lazy pictures that share one `data:` placeholder all take the first one's alt (ESPN's F1 standings: every flag
  "Italy"): each keeps its own alt, or its `data-src`, and a `data:` picture is worded as inline.
- The words of a page's icons and drawings in the text: an `aria-hidden` icon's SVG `<title>` (IEA's "Chevron down
  16", seven times in the outline), an icon font's ligature (Academia Lab's `keyboard_arrow_down`), inline SVG's
  metadata (fd.nl's "image/svg+xml").
- A video a page embeds named by a marker, `[video · YouTube · <id> · <title>]`: maangchi.com's recipe video is in no
  line of its text. A raw `<iframe>` left in a text (emol.com) goes with it.
- A long sheet's last-rows marker counts any line that holds a cell, the sheet's notes too (ONS's reference
  tables): it belongs at the sheet's last rows of numbers.
- A table cell's block elements on the cell's one line, as a heading's are, and a link with no words read by its
  `aria-label` (premierleague.com's table under `--alternate`: each row on two lines, the form `[][][][][]`).
- The fragment line weighs a page's menus against a whole text: the Federal Reserve's statement (one menu of more
  than 80 words) and the ECB's reference rates (a page that is one table) read `maybe a fragment` and show
  `page.md`. A links block of any size is a crumb when the extractors agree, or a fragment's answer starts at the
  text's first line.
- The words of two inline elements run together where the stylesheet sets them apart: legislation.gov.uk's
  `## Part 1E+W+STenancy reform`, formula1.com's `Kimi AntonelliANT`, a footnote's number glued to its note
  (anthropic.com). A space between such elements.
- A page read under an escaped address is another cache entry than its IRI, so `next:` names `--dir`, which a
  harness that allows the reading flags alone refuses (ja.wikipedia's 寛政の改革): key the cache by the address's
  URI form.
- A document read from the archive names its engine `document(20260327233802)`: the converter and the copy's date
  once, `document (pymupdf) · archive copy of 2026-03-27` (BIS's FX annex).
- A block that ends on a term or a table's title, its definition or its table in the next answer (PostgreSQL's
  INSERT, ESPN's standings in a reader's copy): a line of emphasis or code alone, or a short line over a table, goes
  with what follows it, as a heading does.
- A site's own Markdown (`server:markdown`) taken as it comes: its front matter stands in the text and its title is
  no `#` line (cms.law, observador.pt), a schema.org JSON block repeats the body, MDX tags stand in the text
  (platform.claude.com). The title as the `#` line, the JSON to `page.md`; well-known MDX containers unwrapped if
  that measures worth it.
- A heading in a reader's copy that carries an empty link (Jina's PMC: `## [](…)Abstract`): the link goes.
- pypi.org/project/requests without its slash reads `blocked`, "Client Challenge", while the address with it reads
  whole: the cause by hand.
- An arXiv abstract page's answer names the paper's HTML full text (`arxiv.org/html/<id>`): agents read the abstract,
  then the paper again. A rule for one site: the maintainer's word first.
- A code block's toolbar words right before or after its fence (`plaintext`, `Copy Code`, `Enter fullscreen mode
  Exit fullscreen mode`: trychroma.com, arize.com, dev.to).
- A read-only text area's snippet (an embed code) as a code block with its lines (aiganak.com, tokensave.app).
- Text a class's `white-space: pre` keeps preformatted read as a `<pre>`: thoughtsre.com's folder tree is one line.
- defuddle drops a README's `## Author` heading and its License section (github.com/ltchurik/token-tax-index):
  trace its removals, then report upstream or rewrite before it.
- A picture with an empty alt and `aria-hidden` makes a block a figure, which the block rule puts back first
  (arXiv's notice with its icon); a skip link before `<header>` is not taken for chrome (arXiv's abstract pages).
- arXiv's HTML papers' structure, each traced first: `## References` empty, its entries footnotes at the text's end;
  a contents list of 34 to 75 lines before the authors (2503.13657, 2307.03172); a table inside a figure flattened
  into a run of words (2512.08296's Table 1), if more pages show it.
- A heading the extractor dropped with its short paragraph stays out while its subheadings come back (arXiv
  2502.04688's Appendix C): such a heading comes back with its paragraph.
- A picture drawn by `<object>`, an SVG figure, gets no marker: arXiv 2307.03172's 23 figures give one picture.
- ARIA roles the extractors do not read: a `role=table` of `role=row` children becomes a table (anthropic.com's
  failure modes: 12 bare paragraphs), and a `role=doc-noteref` link keeps its number.
- Emphasis that ends in a line break leaves its closing `*` on the next line (anthropic.com's quotes of agents):
  move the `<br>` out of the emphasis before the extractors.
- Two pages the sweeps of 2026-10-31 left open still fail on 0.5.4: unetway.com's posts stay at a script's
  "Redirecting... Loading" in the browser (`empty`), and truevalue.com answers HTTP 406, no browser tried.
- Two reads of one address at once write one page folder, and the MCP server runs four reads side by side. No test
  runs two reads of one address together, and what the folder holds afterwards has not been looked at. If the
  files of two reads can mix there, a lock on the folder is the mend.
- Google Sheets and Slides are read by the export that reads Docs (`docs/documents.md`), and only the rewriting of
  their addresses is tested (`tests/props.py`): neither has been read live in a test. To add: a public spreadsheet
  and a public presentation among the live cases.

## The test rig

Debts of the suites and of the instruments in `tools/`. None changes what a user of the skill sees.

- The registry's pages as cases of the acceptance bench, so that one run gives the count of pages read right, and
  a pin reads them again, as an earlier rule had the register's pages read at every pin. Today the bench has a
  list of pages of its own (`tools/bench/cases.py`); to be designed with the registry's form. The two counts stay
  apart: half of the bench's pages are held out, with no heuristic tuned on them, and the registry's pages are the
  ones the skill was mended on. To look at there: the bench counts a fact case right when the fact is in the first
  block, whatever the answer's status.
- A suite started by hand and the acceptance bench see the paid readers' keys the environment has.
  `tools/run_suites.sh` drops them for a pass, and `tests/harness.py`, by a list of its own, for the reads it
  starts; a check that runs a read inside the suite's own process still sees them. The suites and the bench are to
  drop them by themselves, by the skill's `READER_KEY_NAMES`, with a switch that keeps them for a test of the
  readers.
- `tests/office_fixtures.py` counts nothing and never exits with an error: a read that gives no manifest, or a
  probe that fails, is printed and passes, in CI too. It is to print `N ok, M failed`, exit 1 on a failed probe and
  leave `ci_install.NO_COUNT`.
- `tests/harness.py` never removes the folders its reads make (`rp-test-*`): a development machine's temp folder
  held 103 600 of them on 2026-12-05. The harness is to remove what it made; the old ones are swept by their age,
  when no suite runs.
- `tests/props.py`'s check "deadline is reported, not hidden" needs an outside address that stays silent
  (`10.255.255.1`). On a network that refuses it at once the check fails: seen once in WSL. To be given a local
  listener that never answers.
- Two small ones in `tools/`: `frame_fold.py` and `setup_lock.py` import the skill's modules and, run without
  `PYTHONDONTWRITEBYTECODE`, write a `__pycache__` beside them; `measure.py` exits 0 when the new code raised on
  pages where the old did not (its first line counts them).
- CI's macos-15-x64 job of `install` went red on a timing check in two runs in a row on 2026-12-05, a different
  check each time, and was green in the runs before and after them, `scripts/` and `tests/` being the same in
  all: that runner's load, most likely. What each of the two checks owes:
  - `tests/formats.py`'s check 283 (a PDF's tables on cores four times slower are laid out every one): in 5.1 s no
    page had been asked, and the step's note did not say that its seconds were stretched. The check before it lost
    its seconds to that runner's load once, on 2026-11-26. To find out: whether the seconds are stretched only once
    the model has loaded; if so, the fault is the engine's on a slow machine, and not the test's.
  - `tests/blocks.py`'s check that a hidden tab of 80 000 items is marked in time that grows as its size does:
    0.7 s for 20 000 items and 5.93 s for 80 000, 8.5 times where the check allows 8 (a closed `<details>` took
    3.9 times in the same run). The check measures each size once, by the clock, and compares nothing when the
    larger took under 2 s, so a fast machine never tests the growth. It is to be what `CLAUDE.md` asks of a timing
    check, best of three with no bound in seconds; then the slow runner shows whether marking a tab is linear.
- What goose can refuse a test agent. The sandbox holds Claude Code's agents alone: a goose agent has a shell with
  its user's rights, and only its task keeps it to the pages it was given (`docs/agent-tests.md`, Free models,
  through goose). To look at, in the work on 0.5.5 and before any goose test that needs more than the rig's own
  pages: goose's permission modes, a run with the skill's MCP server as its only extension, a run inside WSL. The
  outcome goes to `docs/agent-tests.md`.

## Needs a machine or an account that is not at hand

- The rights of a home folder under the user's profile, and of every folder above a home: another Windows
  account. Open: refuse such a home, or warn.
- A home's ACL on macOS: a Mac.
- A real weak laptop and a real Chinese Windows (its console and locale, tesseract.exe and lynx under it), once
  before a release.
- macOS's own OCR, for macOS 14 and older.

## Ideas, not promised

- **Text in pictures, the middle way.** The pictures of a printed window that look like text are read by OCR within
  a time budget, and the text stands beside the marker, labelled. It was built with the window-by-window PDF read
  and never merged (the branch `keep/window-hybrid-base`; what it gained and cost: `docs/ocr.md`); `--ocr N` reads a
  picture on demand meanwhile.
- **A hybrid PDF read**: lay out what the first answer prints, the rest behind it. Found feasible and shelved: only
  the time to the first answer gains, and whoever opens a big PDF mostly means to read it whole. What would settle
  it: how often a long PDF's read goes past its first answer, counted from agents' logs. Its measurements, its form
  and what is owed before it are in `docs/documents.md`; in a terminal its helper would outlive the read, which
  `DECISIONS.md` forbids today.
- **Local classifiers** for statuses, walls and text addressed to agents, in place of phrase lists: small models
  trained by others, a second at most on a laptop, 50 to 100 languages, an optional part of `--setup`. Settled so
  far: what is found to be an injection is taken out whole, no generative model is the judge, nothing goes to a
  third party. To be adopted it has to find more than the phrase lists do, at 99 % precision or better for any
  change of a status. Open: whether `--setup` then gets a light form without its heavy parts.
- **A mark of its own on each answer's frame.** Postponed while injections do not get through: none got through to
  the 142 Haiku agents that met one (`docs/answer.md`).
- **The skill opening a page's tab itself.** Measured: most of what a click shows is in the HTML already, and 37 of
  90 hidden tabs have no panel there; its cost, its traps and what it would take are in `docs/tabs.md`.
- **A walled page read from the web archive**, or the archive named in its advice. For it: two of three models
  found the right answer in the archive by themselves. Against it: a copy is old, reads like the live page, and
  adds about 20 s. A first count (2026-12-06: `tools/wall_archive.py` over the 51 saved pages whose read was
  `blocked`, each one's latest copy read through the skill) settles little. Only 15 of the 51 are articles, the
  pages a copy could stand in for: 16 are addresses made up to see a site's 404 page, 17 are sign-in and account
  pages, 2 are local files and one is a front page. Of the 15 the copy read as a text on 4 (the Telegraph's three
  live pages, 5 300 to 7 400 words each, and one of Libération's three); on 6 it was a wall itself or under 50
  words; one had no copy; and 4 reads ended in `error`, which the tool does not explain. Before the next count the
  tool takes articles alone (the registry's walled rows among them), skips an address that is not `http(s)`, says
  why a read ended in `error`, and tells a copy's text from the archive's own page: six copies of six sites read
  `ok` with the same 203 words.
- **A status of its own for a paywalled page.** Its signal today, a page's own `isAccessibleForFree: false`, fires
  on 87 of 285 publishers' pages, 4 of 165 free news pages (premium articles) and none of 520 Wikipedia pages.
- **Tables**: how a small model reads each form a table can take; other table engines on the 111 tables with known
  cells; a round of agent tasks on documents nobody knows by heart.
- **OCR**: preprocessing, a neural engine.
- **A browser for a bare Linux**: Lightpanda, or the system's Chrome.
- **Test profiles by group of tools**: the standard library alone, pip alone, pip with the browser, pip with Node,
  a system Chrome without Playwright, everything. The offline suites for each in CI, and a part of the bench for
  each, to show what each group buys.
- **A round of research tasks by other families of models**, on free models: the stress rounds and the injection
  rounds so far ran on one, and what SKILL.md and the MCP server's words keep for weaker models is untested.
- **What the rules of read-url, the skill this one replaced, held that read-page does not say.** Of the 36 rules of
  its SKILL.md that a matrix matched, 35 are carried over, and the six the matrix lacked were walked on 2026-12-06
  (its README and its three reference files were not). Two of the six need nothing (`DECISIONS.md`, One read).
  The rest, and three more that the walk met, are wordings of SKILL.md, of `references/` or of the answer's
  advice, each to be measured on agents before it is adopted:
  - A question about a page's own order ("the first item", "the top story"): the main text may leave blocks out
    or reorder them, and nothing tells the agent to take `page.md` for such a question.
  - A figure beside the prose: read-url had the agent look at the picture when the answer is a number, a table or
    a diagram, for the text goes stale. read-page shows a picture as a marker and has `--ocr`; nothing says when
    to open one.
  - A run with no user to ask: read-url said to report what was tried and what would help. read-page's steps
    that ask the user have no such way out.
  - A private page goes to no third-party reader, and a reader that the harness has as an MCP tool is one too:
    read-page's rule speaks of its own readers alone.
  - `not_found`: read-url said to find the right address, and to look for an archived copy of a page that is
    gone; read-page says "report it".
  - The brief to a user whose own browser is driven lost details: the window open and not minimized, their tabs
    left alone, acting only on what they approve, and a word at the end that the browser is free.
  - A reader's text of a page that is not UTF-8 may come garbled (read-url named Tavily and Exa), and nothing
    checks a reader's text for it. First read such pages through each reader and see.
- **Video.** How to read a video better is looked at much later, when everything more important is done.
  `DECISIONS.md` has what was measured and turned down, `docs/video.md` what a speech recognition would stand on.
  Not measured: a lecture's slides as pictures, the key frames without repeats saved with markers for a model that
  looks, where OCR of the frames was turned down. Not looked at: a video's speakers named, for interviews
  and hearings (pyannote or WhisperX: a heavy dependency, a Hugging Face token, licence questions), and a
  transcript translated (a paid call: a decision about the product before any code).
- **`--setup` with its steps overlapped** (the branch `weak-laptop-overlap`). Measured at 7 to 19 % sooner on weak
  machines, under the 15 % set beforehand, and not adopted. To be measured again after 1.0. Its downloads side by
  side gained nothing where they were measured (62 and 68 s against 68 and 65): the link is the limit.
- **MCP over HTTP** (`streamable-http`), for one server that several agents or a container share. A stdio server
  is started by its one client on the machine, which is today's case; cancelling a call is done already
  (`docs/mcp.md`).
- **Screenshots of an office file** (DOCX, XLSX, PPTX, EPUB), which need a layout engine: LibreOffice headless to a
  PDF, about 2 s and one more dependency. Today `signals.screenshot_unsupported` says none will come. To be taken
  up when a model misreads a sheet's table from its text.

## Toward a release

- A README for a reader who skims.
- A GitHub Release and an announcement near 1.0, on the maintainer's word.
