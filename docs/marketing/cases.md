# Selling cases

Each case: what a reader would see, the evidence with its date, the source, verified or to verify. Only verified cases
go public, and each claim needs its evidence first. In the files of this folder "the user" is a user of the skill, and
"the maintainer" the project's.

Harvested through: not yet. The lead seeded this file on 2026-11-28 from the rows of `KNOWN-ISSUES.md` and README's
numbers, and adds cases as the work goes: one line and its source when a change clearly sells. The marketer's first
task is a full harvest of the history, after which this line names the commit it reached.

A source such as "KNOWN-ISSUES 256" names a row of the old `KNOWN-ISSUES.md` table; every row is whole at
`git show e4e3192:KNOWN-ISSUES.md`.

## How to add an entry

One bullet in the category that fits, newest last:

- **The case in a few words.** What a reader would see: the page or document, what the usual tool does, what
  this skill does. Evidence: numbers, the date measured. Source: a file of `docs/`, a test, a commit. Status:
  verified, or to verify.

## 1. Reads what other tools get wrong

- **Which tab a text came from.** On Groq's rate-limits page the default tab's table stood under the site's note
  that the limits below are the Developer plan's, and a model answered from the wrong plan. The skill marks each
  tab where the page has it: `[tab · shown · Free Plan Limits]`, `[tab · hidden, but extracted · Developer Plan
  Limits]` with its text after it, and `[tab · loads on click, not extracted · Batch Limits]` when the page does
  not hold the panel. Closed sections and selects are marked the same way. Evidence: of 143 saved pages read before
  and after, the 101 with nothing to mark came back the same, file for file. Source: KNOWN-ISSUES 256-258, 262;
  `docs/tabs.md`; CHANGELOG 0.5.0, "Tabs, collapsed sections and selects are shown honestly"
  (`git show e4e3192:CHANGELOG.md`). Status: verified.
- **A page that only says "Loading..." is not reported as read.** Groq's console limits page (signed in) read as
  its intro and "Loading organization limits...". The skill sends such a page to the browser, and if the message
  is still there it answers `empty` with the reason, often a sign-in. Evidence: 5 of 294 pages' texts had such a
  line. Source: KNOWN-ISSUES 259. Status: verified.
- **A deep link that lands on the home page says so.** groq.com/pricing is a 308 redirect to groq.com/, and a model
  took the home page for the pricing page. Now the answer's advice says the page asked for may be gone or moved.
  Source: KNOWN-ISSUES 260. Status: verified.
- **A missing page is not passed off as a page (soft 404).** A shell that the browser fills with "Страница не
  найдена" (Kinopoisk), Tencent's script redirect to its 404 page, 36Kr's "the data does not exist", and Almasry
  Alyoum's "the requested page is unavailable" under a 173-word menu all used to read `ok`. Source: KNOWN-ISSUES 192.
  Status: verified.
- **A paywalled fragment says the rest of the article is not in the page.** Source: KNOWN-ISSUES 261. Status:
  verified.
- **A PubMed record is read through NCBI's own API.** Its cookie wall had read as `ok`. Source: KNOWN-ISSUES 111,
  115, 121; `docs/fetching.md`, "Site adapters" (`siteapi.pubmed`). Status: verified.

## 2. Honest answers: a status and a reason, never a silent wrong page

- **The 226-page check, with pages picked to be hard.** 202 ok, 6 blocked, 4 login_required, 5 not_found, 7 error
  and 2 empty, each with its reason. p50 2.1 s and max 22.9 s on a fast machine; p50 4.8 s and max 30.9 s on an
  emulated weak laptop. Source: README "Proof" (2026-11-06). Status: verified.
- **Walls and paywalls get an honest status or a reader that gets through, not invented text.** Source: README
  "Proof", the 34-page and 37-page sets. Status: verified.
- **A paywalled news article says how much of it is open.** Bloomberg's article of 2026-11-16 on the euro read as
  `paywalled`, the advice saying the text is 22 % of the page's words and the rest of the article is not in the page
  - the model answered from the open part and said so. Source: a private report of the Haiku stress round for 0.5.1
  (task 7, 2026-11-29), not kept; what the rule does is in KNOWN-ISSUES 261, 336 and 368, and `docs/sites.md` has
  Bloomberg's article of 2026-11-19. Status: to verify on the day. The round's other Bloomberg article, read through
  a reader, said nothing of its paywall; KNOWN-ISSUES 368 mended that.
- **The register of what random tests found.** Every problem a weak model's random research finds goes into a register
  with its cause found by hand and a decision (the fixed ones become KNOWN-ISSUES rows, which are public); 39 so far
  over two rounds, the walls a weak model met (Steam's content gate, a bot check, a removed page) among them. A sign
  of honesty, once the walls read right. Source: a register of agent tests that is gone: a line for each of its
  entries is in `git show 9834f31:docs/stress-findings.md`. Status: to verify (publish a summary, not the register).

## 3. Works in every agent, harness, OS and shell

- **The text survives every harness's cut.** Each harness cuts long tool output its own way: Cline keeps the
  middle out past 8 000 characters, Zed keeps the head, OpenCode the tail, and Claude Code saves it to a file. The
  skill's answer is sized and worded so that an agent reads on correctly under each cut. Evidence: Haiku read a
  474-line essay whole under every cut shape (rows 279-280). Told to read on at 20 000 characters and to try 28 000
  once, under a cut at 24 000, 6 runs of 6 read a 1 786-line page whole, going on at 20 000 after the cut
  (2026-11-27). Source: KNOWN-ISSUES 279, 280, which hold the runs. Status: verified.
- **Over MCP, Cline and Codex get the text.** Cline turned the result's `structuredContent` into JSON and cut its
  middle: 764 characters were lost on `probe:7900`. Codex gave the model the structured part alone, and none of the
  text. The skill's results carry the text alone. Source: KNOWN-ISSUES 275. Status: verified.
- **One literal command to read on.** The answer ends with `next:` and the exact command that reads on, which runs
  as printed in bash, PowerShell 5.1 and 7, and cmd. A weak model copies it whole. Source: KNOWN-ISSUES 276, 277;
  `tests/contract.py` runs it in each shell. Status: verified.
- **UTF-8 whole in cmd, PowerShell 5.1 and 7, Git Bash and WSL under five code pages.** Source: README "Proof".
  Status: verified.
- **Real installs in CI.** Linux, Windows and macOS on x64 and arm64; containers of Alpine, Ubuntu 20.04 and 24.04,
  Debian 11, Rocky 8, Fedora, Arch and openSUSE; a proxy that inspects TLS; a Windows whose Python has the code
  page 936 or 950 in a profile named in Chinese; the suites under a GBK locale. Source: README "Proof" (the CI
  row), `docs/ci.md`. Status: verified.
- **Few calls.** 1.10 calls a question on the 34-page set, read the way SKILL.md says. From the cache, p50 0.22 s.
  Source: README "Proof" (2026-11-07). Status: verified.
- **Small models of seven families use it right.** In 44 sessions in the goose harness every session that loaded
  the skill answered right, in two to five calls: DeepSeek V4.1 Flash, ERNIE 5.5 Flash, Inkling 2 Small, MiniMax
  M3.1 Flash, Step 5 Preview, Mistral Large 4, GLM 5.3 Flash. Say beside it what did not work: two Nemotron models
  never loaded the skill (they call a skill's name as a tool). Evidence: 2026-11-12 to 18. Source: a private report
  of 2026-11-12 to 18, not kept. Status: to verify (a new round would give it again).

## 4. Documents and media

- **PDF tables come as tables.** Before the change, not one row of 889 in 94 tables of 9 papers, nor of 250 in 17
  printed tables, came out as a row. Now 74 % of the papers' rows and 100 % of the printed tables' rows do. A weak
  model asked for one cell of a printed table: 5 right of 32 before, 16 of 32 after. Source: KNOWN-ISSUES 106. Status:
  verified. (Still to win: the weak model's other 16.)
- **Long PDFs' tables fast on big machines, more of them on weak ones.** Several layout model processes, sized by the
  free cores and memory. GPT-3's read here went from 10.8-11.0 s to 7.0-7.3 s with all 44 tables. On an emulated N100 it
  lays out 43 tables in the read's time instead of 17. The commit limit is never overrun. Evidence: one process against
  several on GPT-3's 33 table pages, two runs each, 20 CPUs here (recorded 2026-11-26). Four reads at once under a 4 GB
  cap (a browser page, a paper with four table pages, a scan, a video) laid out all their tables and held 1.0-1.6 GB of
  commit. Source: KNOWN-ISSUES 242. Status: verified.
- **Scans read through OCR in fourteen languages and their scripts.** Vertical Chinese, Japanese and Korean,
  Fraktur, and pages scanned on their side are included. Turned pages went from 67.0 % to 21.6 % CER; pages whose
  script the detector was unsure of went from 90.2 % to 46.4 %. Source: KNOWN-ISSUES 225, 232, 234. Status: verified.
- **Its own readers for EPUB, ODT, ODS, ODP and RTF.** The old ODS reader lost 60.6 % of real workbooks' words
  (2026-11-26); fixed. Evidence: on 34 real workbooks and 16 decks, held against each file's own XML (recorded
  2026-11-26), every deck's words, slides and notes and every workbook's cells are kept; a workbook of 2.7 MB with 142
  MB of XML reads whole in 7.1 s and 57 MB of memory. Source: `docs/documents.md`, "The skill's own readers: EPUB, ODT,
  ODS, ODP, RTF"; KNOWN-ISSUES 180, 250; the 60.6 % figure: a private report of 2026-11-26, not kept. Status: to verify
  (the 60.6 % figure).
- **Video captions in the user's language.** The video's own human track comes before speech recognition, and a machine
  translation or a dub's track comes last, if at all. Evidence (recorded 2026-11-22): of 41 videos read for real by an
  English reader, 28 came out better than before these rules, 6 the same, 5 the same text with the dub named, one was
  answered as the premiere it was and one ran out of time at its first run; over 796 answers made from 199 videos' track
  lists none got worse. Source: `scripts/readpage.py` (the caption choice), references/video.md. Status: to verify, with
  numbers and the exact rule.

- **A cut ODT is read up to its cut.** An ODT with no central directory, cut halfway through its content.xml,
  reads its 13 025 words up to the cut and names what is missing; Python's zipfile will not open such a file at
  all. Source: a private report of 2026-11-28, not kept (how a cut archive is read: `docs/documents.md`, "An archive
  cut, damaged, or no ZIP"). Status: to verify.
- **The tables step at speed.** GPT-3: 44 tables on 31 pages in 5.2 s with 8 processes; 200 grid pages in 8.4 s with
  17. Source: a private report of 2026-11-28, not kept (the tables step as measured today: `docs/documents.md`, "How
  many processes"). Status: to verify.

## 5. Languages and locales

- **Chinese, Japanese, Korean and Russian pages, file names, folders and consoles.** A Chinese Windows's code page
  936 and a GBK Linux are tested in CI. Source: `tests/cjk.py`, CI's install workflow. Status: verified.

## 6. Speed and weak machines

- **Measured on emulated weak laptops** (an N100's four cores; a Celeron's budget with 4 GB), not just on a fast
  desktop. Evidence: under a 4 GB cap, five reads one at a time, two and four at once, nothing failed; four at once held
  2.1 GB of commit and 1.8 GB of RAM (recorded 2026-11-23). Source: KNOWN-ISSUES 73, 237, 242. Status: verified.
- **Pictures are downloaded only for the lines an answer prints.** A long page's first answer took 4.5 s instead of
  8.6 s (146 pictures). Source: KNOWN-ISSUES 66. Status: verified.

## 7. Safety, privacy, supply chain

- **Installs nothing without the user's consent; keys are the user's own; no paid API by default.** Source: README.md,
  What it promises; SKILL.md. Status: verified.
- **Every download of `--setup` is held to a hash the skill carries, but two, and none is fetched in plain http.** The
  two: yt-dlp with what it brings (pypi.org's hashes), for it has to follow the sites it reads, and Playwright's browser
  (TLS and its size). Source: `docs/pins.md`, `docs/setup.md`. Status: verified.
- **A picture on a public page that points at 127.0.0.1 or a cloud metadata endpoint is never requested.** The
  browser connects only to the addresses netguard checked, which closes DNS rebinding there. Source:
  `scripts/readpage.py` (`signals.images_private_skipped`), `scripts/netguard.py`, KNOWN-ISSUES 51. Status: to verify,
  after the item `browser-guard`.

## 8. Numbers and benchmarks

- **The acceptance bench: 70 of 71 pages**, read without the paid readers' keys; the miss is Gutenberg's 503 to
  automated clients. Source: private reports of 2026-11-20, 2026-11-22 and 2026-11-29, not kept (a comment in
  `tests/sources.py` has the bench of 2026-11-30 at 69 of 71, before KNOWN-ISSUES 372). Status: to verify; re-run
  for 0.5.0 (70 of 71) and the 0.5.1 candidate (70 of 71, 2026-11-29).
- **A suite for every subject, every suite but the one that asks live services run on every push in CI.** Source: README
  "Proof", which names the suites; `docs/ci.md`. Status: to verify (the suites and their checks are counted on the day).
- **Against the skill it replaced, fewer calls, less time and less cost.** On five tasks, subagents with read-page
  took 29 % fewer calls, 35 % less time and 33 % less cost than with read-url on Haiku, and 37 %, 27 % and 17 % on
  Opus. On the acceptance pages read-url's ladder of tools took 2.30 calls a fact where read-page took 1.47.
  Evidence: 2026-11-07 and 2026-11-12. Source: private reports of 2026-11-07 and 2026-11-12, not kept. Status: to
  verify (the runs' logs are gone, and a claim for readers needs a tool they know beside it).
- **A weak model researching with the skill alone: 4.0 and 3.9 of 5.** Two rounds of eight Haiku agents, each on a
  research question made up for the round (a WHO PDF, the Bank of Russia in Russian, forums, a dataset, a talk's
  captions, paywalled news, pricing pages), found their sources by web search and read them only with the skill;
  each graded how the skill served it. Source: private reports of 2026-11-28 and 2026-11-29, not kept.
  Status: to verify (the numbers; say what the agents missed beside them).

## 9. Reactions and quotes

- 2026-11-28: a third-party model's review of the skill: "the marketing is weak". It advised leading with the cases
  that sell, adding a comparison table, and a README for people who skim. (Its advice, not a quote to publish.)

## 10. Free category

- (anything that may serve later and fits no category above)
