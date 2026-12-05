# State of the work

What is in work, what is owed and what is open with the maintainer. Whoever leads the work reads this first and
alone writes it. An item that is done leaves the file. The maintainer's private folder is named here without its
path: `CLAUDE.local.md` has the paths.

## Where things stand

- 0.5.4 is pinned, published and tagged. Since the pin only documents have changed.
- Nothing is pushed or published until the maintainer answers open point 1: `dev` is ahead of `origin/dev` by the
  commits made since 2026-12-05.
- `CLAUDE.md` is the guide and the map; how the project is built is in `docs/`.
- The order the maintainer set: the documents first, then the questions of design, the blind test among them.

## In work: the documents

The working papers are in `work/2026-12-05-document-cleanup/`; those that draw on private material are in the
private folder's `work\`.

1. **`references/` keeps what a user of the skill needs; how the skill is built moves to `docs/`.** Three agents
   (Opus), a part each, work by `references-brief.md` in the working folder; each leaves there a ledger (where
   every stretch of the old file went) and a file of proposed lines. Three inventories of the old files lie beside
   them. Owed after the agents: the lead adds the proposed lines to `DECISIONS.md` and `ROADMAP.md` and mends the
   pointers (SKILL.md's "More", README's Docs, comments that name a section that moved); a reviewer samples each
   ledger against the old files; the suites that read these files run (contract, props, formats, mcp_smoke);
   `docs/pins.md` and `CLAUDE.md`'s map are brought in line with the new files.
2. **The register of test findings** (private, 125 entries from seven rounds of agent tests) is taken apart: its
   entries are lines of `ROADMAP.md` and `DECISIONS.md` and rows of the rebuilt `tests/sites.md`. The lead read the
   diff and held a sample of the entries against the register and the old issues table. The agent's ledger, a line
   an entry, is in the private folder (`work\2026-12-05-register\progress.md`). Owed: the register goes once the
   maintainer has answered open point 2.
3. **The old plan** (private) was read whole by three readers. Their lists of what it holds that the documents
   lack (decisions with their reasons, measured facts, the maintainer's words) are in the private folder
   (`work\2026-12-05-document-cleanup\old-plan-lines-*.md`). The lead's sorting of them, with each line as drafted,
   is `old-plan-sorting.md` beside the lists. Its lines for `DECISIONS.md` and `ROADMAP.md` are in those files.
   What is how the skill is built went to the three agents of item 1, by message, for their `docs/` files. Owed:
   the lead sees at each part's review that its ledger accounts for the plan's items; then the plan goes, once the
   maintainer has answered open point 2.
4. **The maintainer's private folder** of tools, corpora and old studies is half sorted. `CLAUDE.local.md` says
   what stays, what is still to be looked at, and what must be gathered first. It waits for open point 2.

## Next: the blind test

An agent in another harness, Antigravity, did a research task with the skill and did not know that the skill was
under test. The evidence, the report and the register's entries for it are in the private folder.

- **What was measured.** That harness passes a tool's result whole up to about 10 KB, its own header of about 123
  bytes included. Past that it shows the first and the last 4 947 bytes and saves the whole to a file. An answer at
  the default `--chars` is at most 9 980 bytes: with the header, 34 bytes under what was seen to pass whole.
- **What the agent did.** It asked `--chars 20000` on 57 of 58 reads: it took SKILL.md's "to your tool's output
  limit if you know it, else to about 20 000" for the size of every first read. 40 answers lost their middle, 39 %
  of the printed bytes. It never ran the command under `next:`; it read `content.md` with its own file tool. Of 8
  claims of its report that were checked 7 hold, and the one that fails rests on lines it did not see.
- **Owed.**
  1. Read the items the conclusions rest on (the harness's cut, a picture's alt cut at 60 characters, arXiv's
     LaTeXML pages) and the steps of the session they cite.
  2. Confirm or change the analysis' proposals for that round: they stand in `ROADMAP.md` as proposals of
     priority.
  3. Then `ROADMAP.md`'s item on a harness that cuts a result's middle: a form of that cut for `READ_PAGE_TEST_CUT`
     (the first and the last 4 947 bytes, a header of 123 bytes counted, the whole kept in a file), its limits in
     the reference and in the contract suite, the 34-byte margin measured, and SKILL.md's lines on `--chars` and a
     cut reworded. Method: a small model under that cut and under Cline's, the same task before and after; count
     what reaches the model and the calls it takes. SKILL.md must not grow for it.
- **To weigh there.** The old plan holds two measurements that bear on "else to about 20 000": the calls a question
  took at a block of 9.5 KB and of 24 KB, and what agents did once a raised size was cut. They are among item 3's
  lists.
- **Not confirmed.** An earlier lead recorded the maintainer's reading of the test so: no new rule is wanted; by the
  rule as it stands the agent could raise the size once and, on seeing the cut, had to go back to the default, so
  SKILL.md explains this badly and its wording is to be mended, measured on agents; an agent that reads
  `content.md` with its own tool makes its own choice, and that is no defect. Confirm this with the maintainer
  before acting on it.
- **Proposed by the analysis, not decided:** "else to about 20 000" leaves SKILL.md; whether its text names the
  saved file as a way on.
- Around 2026-12-10 that harness may give its own report of the task. Hold it against ours.

## Owed

- The acceptance bench and the suites drop the public readers' keys by themselves, also for a check that runs a
  read inside the suite's own process, with a switch that keeps them for a test of the readers. Today that rests
  on whoever starts the run.
- The registry's pages as cases of the acceptance bench, so that one run gives the count of pages read right.
  Today the bench is private and has a list of pages of its own; to be designed with the registry's new form. The
  two counts stay apart: half of the bench's pages are held out, with no heuristic tuned on them, and the
  registry's pages are the ones the skill was mended on.
- A dozen rows of the registry name a page without its whole address, because the register had none (Apex
  Hosting, Hetzner, gog.com, wanderlog.com, dataprotection.ie, EUR-Lex's GDPR, TripAdvisor, statistik.at, IRENA,
  WHO's statistics PDF, data.gouv.fr, Eurostat). Each address is to be found before its row is next checked.
- `tests/props.py`'s check "deadline is reported, not hidden" needs an outside address that stays silent
  (`10.255.255.1`). On a network that refuses it at once the check fails: seen once in WSL. To be given a local
  listener that never answers.
- 0.5.5 pinned by the order in `docs/release.md`, once `ROADMAP.md`'s list for it is done.

## Watch

- At the next round of agent tests, the changes of 0.5.4 whose cost has not yet been seen in agents' hands:
  - The room kept for the pointer under a text: 77 of 568 long texts got a shorter first answer. If agents start
    to read more blocks, look here first.
  - yt-dlp is asked to print a video's info to a file, with a second call for a yt-dlp that does not know the
    option.
  - The tab rule finds what it changed by stretches of 4 KB.
- At that round too: whether an agent that opens a file of `references/` after its cleanup finds what it came for.
- `CLAUDE.md` gave four subjects to `docs/` on 2026-12-05 (CI, the test rig, pinning a version, the pins of
  `--setup`). Note here whatever goes worse for it, such as an agent that missed a rule it once had before its
  eyes; the lead goes over the notes on 2026-12-12.

## Open with the maintainer

1. Pushing and publishing. The old plan records that after the 0.5.4 pin nothing was to be pushed or published
   while the maintainer tested the pinned version in other harnesses; documents were pushed all the same on
   2026-12-04 and 12-05. Does the hold stand, for `dev`, for `main` and the installed copy, or for neither? And
   does "main is published after every change, without asking" (`CLAUDE.md`, Workflow) still hold once it is
   lifted?
2. The private folder: is everything that `CLAUDE.local.md` lists as "to look at, then delete" free to go once
   its conclusions are in the documents? Nothing there is under git, so the lead deletes nothing before the answer.
3. The reading of the blind test, above: is it as recorded?
4. Two wordings the blind test raised. Should the answer call a middle gap with `EOF` under it a cut? Should the
   line above the text give a range that survives a middle cut? Proposed: whoever leads decides both by the
   measurement and reports.
5. A walled page and the web archive (`ROADMAP.md`, ideas). The count that has to come first could not be run by
   the lead's session: its safety check refused to fetch archive copies of walled pages. The maintainer can run the
   counting tool, or say that the route is not wanted.
6. Two pages that a test agent could not settle, to open in a browser of the maintainer's own: fd.nl (does a
   visitor see more than the lede?) and x.com/federalreserve, signed out.
7. Two choices of an earlier lead that were reported and never answered. A dubbed video is read in its speaker's
   own track, not in the dub's. SKILL.md does not name the `[page · N]` marker of a PDF's pages.
8. read-url's rules walked one by one (`ROADMAP.md`, ideas): is the walk wanted? The old plan has a matrix of 36
   of them, 35 marked as carried over.
9. The test counts in `README.md`: every change of a test edits README, and so `main`. Proposed: README names the
   suites and CI, and the counts go.
10. The history before the public repository. The old plan says the 72 commits made before 2026-11-21 are kept in
    a private repository, renamed, and in a bundle file, and that deleting them waits for the maintainer's word.
    The lead finds neither: is that history gone on purpose?
11. The list for 0.5.5. With the register taken apart, `ROADMAP.md` names 24 items for the next version, the
    blind test's proposals among them. Its cut and its order are to be settled before work starts. The register's
    agent would move one item up from the planned ones: the fragment line that sends an agent to a page's menus
    (the Federal Reserve's statement, the ECB's rates).
12. Text a page addresses to AI assistants. `ROADMAP.md` holds two answers: such text is marked as the page's
    words and never removed (a design of 0.5.2, not built), and what is found to be an injection is taken out
    whole (the idea of local classifiers). Which holds, or where the line between the two runs?
13. Rules that know one generator's or one site's pages: the pass for arXiv's HTML papers (LaTeXML's class
    names) and a line of advice on arXiv's abstract pages. `DECISIONS.md` asks for the maintainer's word before a
    thing made for one site.
14. The registry names the pages that the blind test's research task read. Before `dev` is pushed: is any of them
    not to be public?
