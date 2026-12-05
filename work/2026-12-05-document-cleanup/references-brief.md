# Brief: `references/` keeps what a user of the skill needs; how the skill is built moves to `docs/`

Given by the lead on 2026-12-05 to three agents, a part each. Read it whole, then your part at the end.

## The goal, and what it is for

`references/` ships with the skill. An agent that uses the skill opens one of its files when `SKILL.md` or an
answer sends it there, and some harnesses list every file of the skill's folder to the agent. So each file should
hold what that reader needs and nothing else. Today it does not: an agent that opens `references/engines.md` for one
answer is given 101 KB, of which about 15 % is for it. The rest is the project's knowledge of how the skill is built
and why, with the measurements behind it, written down as things happened. That knowledge is for whoever changes the
skill. It belongs on the development branch, in `docs/`, a subject a file, written as the present.

Three inventories made today are the starting point. For every stretch of every file they give its kind, a gist, the
repeats, the claims that did not hold against the code, and the places that send a reader to the file:
`references-engines.md`, `references-answer-mcp-endpoints.md` and `references-documents-video-schema.md` beside this
brief. An inventory is a reader's work: check a claim at the code before you act on it. Read all three, since many
facts stand in two files.

## What becomes of each kind of text

- **For a user of the skill** (what a field, a marker, a status or a flag means, a limit, a command, what to do when
  something happens): stays in `references/`. Present tense; no date, no story, no issue number. A reason stays
  where it helps the reader act right, in a clause. Do not shorten what a user needs: weak models read these files.
- **How the skill is built**: moves to `docs/`. How it works today and why, with the names of functions and
  constants kept, since that is how a developer finds the code.
- **A measurement**: its conclusion stays as a fact beside the rule it supports, with its numbers where a later
  change would be compared with them (an error rate by language, a timing by machine, a count on a corpus). It goes
  to `docs/`, or stays in `references/` when it tells a user something to act on (what a tool costs, where it
  fails). The story of the run goes: its date, the order things were tried in, what was fixed on the way.
- **A decision, or something turned down**: `DECISIONS.md` is its place. Where it already has the line, the
  reference loses the passage, and `docs/` may name the reason in a clause beside the mechanism. Where it has none,
  propose the line, in that file's manner and by its measure (its first paragraph says what earns a line).
- **A plan**: `ROADMAP.md` is its place. Propose the line if it lacks one; the reference loses the passage.
- **History** (what the skill used to do, what a version changed, the story of a fix): goes; git has it. Every
  `KNOWN-ISSUES N` and `row N` goes from the documents, `docs/` included: the table they name no longer exists, so
  a sentence has to stand without it. In code comments and in tests they stay, and are none of this task.
- **A claim that no longer holds**: mend it by the code.
- **Said twice**: one place keeps it, by the table of subjects below, and the other points there.

A fact is never made weaker or stronger in the move, and a number stays exact. A sentence you cannot place is not
dropped: it goes into your ledger as unplaced, with your question.

## Whose subject is whose

So that no two agents write one file:

| Part | Its source files | In `references/` it owns | In `docs/` it writes |
|---|---|---|---|
| 1 | `engines.md` | `engines.md`: what each engine is for and where it fails, the readers and their keys, the browser's privacy, screenshots, the optional dependencies, `--setup` for a user (folders, sizes, platform floors, mirrors), a user's languages and encodings | `fetching.md` (HTTP tiers, TLS, redirects, the browser's guard, browsers, rescue tiers, readers, site adapters), `extraction.md` (the rules that shape the text), `languages.md` (encodings, addresses, narrow arguments, locales), `deadline.md` (every timeout, retry and fallback), `setup.md` (how `--setup` works inside) |
| 2 | `answer.md`, `mcp.md`, `endpoints.md` | those three: the answer and its files, statuses, flags, privacy, the manifest, limits (the 55 s deadline among them) and cookies, pictures, tabs; the MCP tools for a client; a page's machine-readable versions | `answer.md` (how the answer is built: the frame and what is blanked, the window), `mcp.md` (the protocol notes, how clients count a result), and new sections of `tests.md` (the test hooks and probes; its present text stays) |
| 3 | `documents.md`, `video.md`, `manifest-schema.json` | `documents.md` (what is read of each kind of document, OCR for a user, scanned pages, exact quotes), `video.md` (what is read of a video, which track, what a video with no transcript answers), the schema's `description` texts | `documents.md` (converters, a PDF's tables, archives), `ocr.md` (how a pack is chosen, and the baselines), `video.md` (yt-dlp's machinery, how tracks behave) |

- Part 3 also takes, from `references/engines.md` as git has it (`git show HEAD:references/engines.md`), its OCR text
  (lines 433-454 and 477-622) and its text on which subtitle track is taken (423-432), and from
  `references/answer.md` the same subject (505-516): OCR and the tracks are said once, in Part 3's files. Parts 1
  and 2 leave a line there that points to them.
- Part 2 takes the 55 s deadline as a user meets it (`references/engines.md` 636-642): it is said once, in
  `answer.md`'s limits. Part 1 keeps the table of every timeout for `docs/deadline.md`.
- `docs/pins.md` exists (where each pin of `--setup` lives and how it moves; the frame fold's data file):
  `docs/setup.md` and `docs/answer.md` point to it and do not say it again.
- The file names in `docs/` may be changed to fit the material, a subject a file: say so in your report. A file that
  would be a few lines joins its nearest neighbour.
- Where another part's file must say or point to something for your text to hold, do not edit it: write it down for
  that part in your proposed-lines file.

Not yours to edit: `SKILL.md`, `README.md`, `DECISIONS.md`, `ROADMAP.md`, `STATE.md`, `CLAUDE.md`, any code, any test.
Part 3 edits the schema's `description` texts alone: no key, type or enum changes, and a script shows it (the two
versions with every `description` taken out are equal).

## How the new files should read

- A reference file: an agent opens it to find one answer. Headings that say what is under them; short paragraphs;
  tables with short cells. The cells of 4 KB and 13 KB that stand there today are the hardest places to read: break
  them up.
- A `docs/` file: for a reader who was not there. It opens with what it holds and when to read it, says how the
  thing works today, and names the code. One word for one thing. It is public, on the development branch: nothing
  about one machine or its user.
- Both in English, lines wrapped as the repository's other documents are (about 115 columns).

## The work

1. Read the three inventories, your source files whole (a few lines are thousands of characters long: the Read tool
   gives them whole), `SKILL.md`, `DECISIONS.md`, `ROADMAP.md`, and `docs/` as it stands.
2. Write your reference files and your `docs/` files.
3. Keep a ledger, `ledger-<part>.md` beside this brief: for every row of your inventory's table, by the old file's
   line range, where the text went: kept (file, heading), moved (file, heading), proposed (which line), or cut
   (history; said also in X; did not hold: what the code says). Mend it as each section is done: it is how the work
   is taken up after a crash, and how the lead and a reviewer check that nothing was lost.
4. Write `proposed-lines-<part>.md` beside this brief: the lines you propose for `DECISIONS.md` and `ROADMAP.md`;
   every pointer outside your files that has to change (a link in `SKILL.md` or `README.md`, a comment in the code
   or a test that names a section you moved, another part's file); your questions.
5. Check that every relative link and anchor in your new files resolves, and for Part 3 that the schema is still
   valid JSON with its keys untouched. Run no test suite: the lead runs them once, alone, since two suites at once
   disturb each other's timing checks.
6. Commit your files by name on `dev` (`git add <paths>`, `git commit -- <paths>`); do not push. Other agents are at
   work in the same checkout, on other files: leave every change that is not yours alone.

## How the result will be judged

- The ledger covers every row of the inventory.
- A reviewer samples rows against the old files: every fact a user needs is still in `references/`, with the same
  meaning; nothing in `references/` is history, the story of a measurement or an issue number; `docs/` says how the
  thing is built today.
- A reference file is the size of what its reader needs. Expect `engines.md` to fall to a fraction of what it is,
  and `answer.md` to lose little.

## Asking, and the report

How to word and where to put a passage is yours. What a user of the skill needs is a judgement: where you are
unsure, keep the passage in `references/` and say so in the ledger. A question that cannot wait: end your turn with
it, and the lead answers. Your final message is the report, in English, for the lead: what was done and where it
lies, the sizes before and after, what you chose beyond this brief, your questions, and what is doubtful.

## The parts

- **Part 1**: `references/engines.md`. Its inventory found, among other things: the cookie jar said to live 7 hours
  (the code says 6), "at most 4 attempts" for the fingerprints against the code's two and a third, the readers'
  order against `READERS`, a test block list whose A/B the text leaves open, and five things turned down that
  `DECISIONS.md` lacks.
- **Part 2**: `references/answer.md`, `references/mcp.md`, `references/endpoints.md`. Its inventory found: both tool
  signatures without `ocr`; "browser 20 s" where the step is 25 s; a pointer to a section of `SKILL.md` that does
  not exist; `--setup` "asks nothing - running it is the consent" beside `SKILL.md`'s "on the user's yes"; and two
  sections that the code and the tests cite as their specification (the frame's blanking rules, the test hooks):
  list every such pointer for the lead.
- **Part 3**: `references/documents.md`, `references/video.md`, `references/manifest-schema.json`. Its inventory
  found: two A/B sections that are almost all measurement; lines 88-90 of `documents.md` that the same file
  contradicts; `video.md` recommending what its own last section decides against, under a status of 2026-11-01; and
  schema descriptions that carry issue numbers and internal names.
