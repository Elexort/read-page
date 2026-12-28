# The checks before 0.5.5: the acceptance bench and the stress round (2026-12-28, on 7d4467b)

The candidate was unpacked as a user has it. Raw output: the git-ignored `local/release-0.5.5/`. "0.5.4" is the
installed copy, asked for the same pages on the same day. Nothing of the code was changed.

## In short

- The bench: **71 of 71** right (0.5.4 on the same day: 71 of 71). No text came out worse than 0.5.4 gives it.
- The round: 8 of 8 tasks answered, none failed, no call refused. Seven answers held in the facts sampled; one gave a
  wrong figure (finding 1).
- Every finding below is in 0.5.4 too: none is a regression.
- Proposed for a mend before the pin: finding 1. All else: items of `ROADMAP.md`, or turned down.

## The bench

- Contract: 96 answers, at most 9 939 bytes and 278 lines, no CR, exit code 0. 67 of 71 repeated calls came from the
  cache; the other four are walls and errors, which are not kept. Half of the cases took 2.9 s or less, the longest
  26.9 s: gnu.org did not answer for 7.5 s and Jina for 12 s, then defuddle.md gave the page. Read again an hour
  later, gnu.org answered both versions in 1 s.
- **Every text against 0.5.4's**: 67 pages of the bench and 42 of the round word for word the same. The rest differ by
  what the site changed between the reads (counters, news, a wall's id, GitLab's rate limit), by the reader that stood
  in for gnu.org, or in the folder's name alone, which now comes from the address in plain letters (three pages: two of
  the bench, one of the round; the round's compared, the same text).
- The case `v_slow` (httpbin.org/delay/30) passes for another reason than it was made for: the service answers HTTP 400
  at once. The bench has no slow server now.

## The sandbox's self-test

The CLI half: every step as it should be. The MCP half: step m1 (a page served from this machine) failed once with a
connection reset after the server had answered; the second run ended `SANDBOX OK`. Taken for the machine's filter, as
the brief warned.

## The round

Haiku, effort `high`, four at once, the CLI 2.1.332. Tasks: `tools/agents/tasks/0.5.5.md`. The commands are from the
transcripts.

| Task | Skill calls | The answer | Grade |
|---|---|---|---|
| 1 LSTM paper, a link with `sid=` | 7 | right: Table 1 row by row as in the PDF. ResearchGate walled every read | 4 |
| 2 Ibn Battuta in Arabic | 9 | right: quotes and dates stand in the pages. Al Jazeera's article read to its end, Wikipedia's in parts, and said so | 4 |
| 3 Swiss data protection act | 9 | right: articles and fines as in the official text; three calls lost first (finding 2) | 3 |
| 4 Docker Compose, a team's document | 3 | right, from docs.docker.com. No Stack Overflow thread: the search tool refuses the domain | 4 |
| 5 EIA's workbook | 2 | **wrong for nuclear**: hydro's column (finding 1); coal, gas and solar right | 3 |
| 6 Chess ratings | 7 | right for FIDE; 2700chess.com walled every read, and the answer says so | 3 |
| 7 Megaspeed | 12 | right in the facts sampled; the last paragraph of one article missed (finding 5), The Star's text not found (finding 4) | 4 |
| 8 Tubeless tyres | 5 | right: steps, amounts and the maker's table as in the captions and on the page | 4 |

- **Sources.** 1: gwern.net's PDF, mlanthology.org, Semantic Scholar's API. 2: aljazeera.net, ar. and
  en.wikipedia.org. 3: fedlex.admin.ch (English, German), three pages of edoeb.admin.ch. 4: two pages of
  docs.docker.com. 5: eia.gov's page and `table_1_01.xlsx`. 6: ratings.fide.com, chess.com. 7: the police's statement,
  CNA, SCMP (two), ABC, NBC, Al Jazeera, Bernama, Devdiscourse, Magzter. 8: three YouTube videos, stans.com.
- **Commands.** 54 calls of the skill: 9 with `--from`, 3 with `--alternate` (two brought the page, both on fedlex; one
  FIDE's table), none with `--force-external`, `--file page.md` asked by hand, `--download`, `--ocr` or
  `--screenshots`. `--chars` stood at 7 900 in every one that had it. Four agents opened the saved file with their Read
  tool in place of `next:`.
- **Not covered, though the tasks asked for it**: the Financial Times, Reuters and Stack Overflow. The agents' web
  search refuses those domains (and CNA's and The Straits Times'). By hand: an FT article reads `ok`, paywalled, and
  says so; Reuters: finding 6; Stack Overflow's two cases of the bench are right.

## What this version changed

- **`--dir` and `--clear-cookies`**: no agent asked for them or missed them.
- **An address that may carry a secret**: two were given, and neither went out, nor did an agent ask about it. The
  team's document (task 4) was read without `--allow-external`; at the 404 the agent quoted the advice's condition,
  "for everyone", and did not go on. The public paper with `sid=` (task 1) could have been sent; the agent took it for
  a colleague's link, cut the `sid=` off by itself and read the plain address with `--allow-external`. That cost
  nothing and is the better step.
- **`without-old-cookies`**: no read of the round needed it. On the bench it ran on GitHub's sign-in, a real one:
  0.5 s, no gain. By hand on a Bloomberg article read again and again it is a clear gain: 0.5.5 gets the article's open
  part from Bloomberg itself (6.4 and 6.6 s), where 0.5.4 stays shut out by its old cookies, sends the address to Jina
  and answers with 14 KB that begin with the site's menus (5.9 and 4.1 s). In another read the browser asked anew too:
  10.8 s in all, still refused.
- **A page cut as `slow`**: none, in the bench, the round or the reads by hand. So the new floor cut nothing that 0.5.4
  reads whole, and was not seen to cut a slow server either (its suites alone show that).
- **defuddle.md through the new door**: it works. On the bench it gave gnu.org's page (HTTP 200, 5.5 s), and asked
  directly by the skill's own function for Wikipedia's "Roller chain" it gave 32 750 characters, as many as in 0.5.4.
  Pages it cannot read end in its own 502.

## Findings

### Before the pin

1. **A line break inside a workbook's cell splits the row, and an agent reads the wrong column.** EIA's
   `table_1_01.xlsx`: the header's cells hold line breaks ("Petroleum⏎Liquids"), and `_xlsx_lines()` prints them as they
   are, so the header of 16 columns stands on 12 lines. The agent of task 5 gave 14 815 and 15 452 for nuclear, which is
   hydro; nuclear is 59 329 and 60 574. Asked again with the sheet alone, Haiku took a wrong column 2 times of 8; with
   each cell's lines joined by a space, 0 of 8. 0.5.4: the same. Harm: a wrong figure, given with confidence, from a kind
   of file that official statistics often come in. The mend: join a cell's lines where `_xlsx_lines()` makes the cell's
   text, and a case in `tests/formats.py`. `ROADMAP.md`, table-form, already says that this needs no choice and can go
   first; Word and PowerPoint (`office_fast()`) have the same fault by its survey, not checked here.

### Items of the roadmap

2. **`ok` on "this site needs JavaScript"** (`statuses-and-walls`). fedlex.admin.ch: the text is a notice in five
   languages, 205 words, status `ok`, no advice, no browser tried; three calls lost. The page's mount node is an empty
   `<app-root>`, which `STATIC_SHELL` does not know (it knows `div` and `main` with five ids), and the notice is longer
   than the 400 characters under which a text counts as weak. The browser reads the page whole (99 KB). In 1 628 saved
   pages an empty `<app-root>` stands on fedlex alone, so knowing it would cost no other page.
3. **`ok` on a page that is only markers** (`statuses-and-walls`). ratings.fide.com's top list: twelve
   `[tab · loads on click, not extracted]`, fourteen pictures and one heading; `ok`, "284 words", no advice, no browser.
   The markers are counted as the page's text. The browser reads the table. Weigh the text without its markers.
4. **`maybe a fragment` shows the menus over a whole text** (`statuses-and-walls`, the fragment line; known). On
   police.gov.sg and thestar.com.my `content.md` holds the statement and the article whole, and the answer shows
   `page.md` from line 1. The agent found the statement by the outline and gave the article up. Two more pages for
   that item.
5. **`next: line 6 of 6` is read as the end** (`answer-and-continuation`). An SCMP article of six long lines: the first
   answer ends before line 6, a whole paragraph of 1 344 characters. The agent did not go on, told its user that the
   text ran to the end, and in its review claimed to have run the command. What is left has to be said in another way
   than by the line's number: "the last line is still to come", or its size.
6. **Reuters' wall reads `login_required`, "this page needs an account"** (`statuses-and-walls`). reuters.com answers a
   bot with HTTP 401 and "Please enable JS and disable any ad blocker"; every 401 counts as a sign-in
   (`login_state()`). The advice then sends the agent to its user for an account that would not help.
7. **A whole answer of 130 characters from a JSON address is sent to two public readers** (`slow-and-repeat-reads`).
   Semantic Scholar's API: `server:json`, then Jina and defuddle.md because the text is short; 3.1 s in place of about
   1, and the address goes out for nothing.
8. **The rows' marker says "the last 10 of 101"** on tables of 100 rows (`pdf-and-sheet-layout`, the last-rows marker):
   FIDE's and chess.com's. The head is counted.
9. **`v_slow` tests nothing** (`test-rig-debts`): another slow address, or a server of the bench's own.
10. **Product data in a text** (`main-text-choice`): stans.com's page ends with a line of the shop's JSON.
11. Glued words in fedlex's headings, "Federal Acton Data Protection" (`words-and-code-form`; known).

### Turned down

- "The page is gone" on a document that is not shared (task 4): Google answers 404 to both, so the read cannot know.
- The address with its `sid=` stands in the cache's `manifest.json`: the cache is the user's own.
- `files:` names neither `raw.xlsx` nor `transcript.vtt`; a video's times are those of 30-second blocks: both are told
  in `references/`, and the text was enough for each task.
- A 404 that takes 15 to 18 s: the archive and the readers are asked, as they are meant to be.
- "Sizes and picture counts drift between calls": pictures are fetched as their part of the text is printed.
- "Section names for `--from`", "a date in the header": the first is the outline's job, the second is
  `headline-and-date`.

## Ideas from the questionnaires' last questions

- When a fragment's answer shows `page.md`, start it at the largest block or the first heading of the article (task 7).
- Say in the first line how far this answer goes: "lines 1-73 of 86" (task 5).
- A status of its own for a page that only asks for JavaScript (tasks 3 and 6).
- SKILL.md explains `reader:NAME` and `(browser)` but not `server:markdown` or `server:json` (tasks 1 and 4;
  `answer-says-it-right` has the words on `server:`).

## Not checked

- Another model than Haiku, and MCP with a real task (the self-test alone used it).
- Whether an agent sends out a public address that only `--force-external` can open: in task 1 the agent found a way
  round.
- Finding 1 in Word and PowerPoint files; the mends proposed here were not tried on the saved pages, but for the count
  under finding 2.

## Proposed lines

- `docs/agent-tests.md`, The stress round, 1: "The agents' web search refuses some domains (on 2026-12-28 ft.com,
  reuters.com, stackoverflow.com, channelnewsasia.com, straitstimes.com): a task that needs a page there gives its
  address."
- `docs/sites.md`: rows for fedlex.admin.ch, ratings.fide.com, the police statement, The Star, the SCMP article, EIA's
  workbook and reuters.com, each with its finding.
