# State of the work

What is in work, what is owed and what is open with the maintainer. Whoever leads the work reads this first and
alone writes it. An item that is done leaves the file. The maintainer's private folder is named here without its
path: `CLAUDE.local.md` has the paths.

## Where things stand

- 0.5.4 is pinned, published and tagged. Since the pin only documents have changed.
- The documents were rebuilt on 2026-12-04: `DECISIONS.md` and `ROADMAP.md` replaced the issues table, and the
  changelog was cut to a few lines a version.
- The order the maintainer set: the documents first, then the questions of design, the blind test among them.
- Nobody else is at work: no session and no agent is running.

## In work: the rest of the documents

1. **The register of test findings** (private; 125 entries from seven rounds of agent tests) is to be taken apart
   and removed. Each entry goes one way: fixed now; a line of `ROADMAP.md`; a line of `DECISIONS.md` when it is
   turned down; nowhere, when it is done. Its pages, each with what a new read must give, become rows of
   `tests/sites.md` and cases of the acceptance bench.
   - Every entry has a decision cell. Those of the last round (#94-125, the blind test) are an analyst agent's
     proposals: none is confirmed. The analysis left #79 to the lead, and both of its checkers want #69 in the next
     version.
   - Marked there for the next version: #60-63; #70 with #78, #82 and #87 (one package of wordings: the engine's
     line, `server:`, `ignored:`, the advice on a reader's copy); #77, #79-81, #85, #86, #88, #90-93; #54 and #69
     (the headline's loose test); of the last round #96, #97, #100, #103, #104, #109, #110, #112, #113, #122.
2. **The site registry** `tests/sites.md` dates from 2026-10-31. Bring it up to date from the register and the
   bench: the pages that agent tests found broken, what each must give when read again, and a count of how many are
   read right. That count is the project's measure of improvement.
3. **The maintainer's private folder** of tools, corpora and old studies is half sorted. `CLAUDE.local.md` says
   what stays, what is still to be looked at, and what must be gathered first. The rule for a study: its
   conclusions stay; its data and scripts go, unless the method will be used again.
4. **An old plan** (private, 242 KB) was read only in part. Before it goes, have it read whole for anything open or
   decided that these documents lack.
5. `references/` (seven files, 280 KB) was not looked at when the documents were rebuilt.

## Next: the blind test

An agent in another harness, Antigravity, did a research task with the skill and did not know that the skill was
under test. The evidence, the report and the register's entries #94-125 are in the private folder.

- **What was measured.** That harness passes a tool's result whole up to about 10 KB, its own header of about 123
  bytes included. Past that it shows the first and the last 4 947 bytes and saves the whole to a file. An answer at
  the default `--chars` is at most 9 980 bytes: with the header, 34 bytes under what was seen to pass whole.
- **What the agent did.** It asked `--chars 20000` on 57 of 58 reads: it took SKILL.md's "to your tool's output
  limit if you know it, else to about 20 000" for the size of every first read. 40 answers lost their middle, 39 %
  of the printed bytes. It never ran the command under `next:`; it read `content.md` with its own file tool. Of 8
  claims of its report that were checked 7 hold, and the one that fails rests on lines it did not see.
- **Owed.**
  1. Read the items the conclusions rest on: #94, #96, #112 and the steps of the session they cite.
  2. Confirm or change each decision cell of #94-125.
  3. Then `ROADMAP.md`'s item on a harness that cuts a result's middle: a form of that cut for `READ_PAGE_TEST_CUT`
     (the first and the last 4 947 bytes, a header of 123 bytes counted, the whole kept in a file), its limits in
     `references/answer.md` and in the contract suite, the 34-byte margin measured, and SKILL.md's lines on
     `--chars` and a cut reworded. Method: a small model under that cut and under Cline's, the same task before and
     after; count what reaches the model and the calls it takes. SKILL.md must not grow for it.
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
- 0.5.5 pinned by the order in `CLAUDE.md`, once `ROADMAP.md`'s list for it is done.

## Watch at the next round of agent tests

Changes of 0.5.4 whose cost has not yet been seen in agents' hands:
- The room kept for the pointer under a text: 77 of 568 long texts got a shorter first answer. If agents start to
  read more blocks, look here first.
- yt-dlp is asked to print a video's info to a file, with a second call for a yt-dlp that does not know the option.
- The tab rule finds what it changed by stretches of 4 KB.

## Open with the maintainer

1. The reading of the blind test, above: is it as recorded?
2. Two wordings the blind test raised. Should the answer call a middle gap with `EOF` under it a cut? Should the
   line above the text give a range that survives a middle cut? Proposed: whoever leads decides both by the
   measurement and reports.
3. A walled page and the web archive (`ROADMAP.md`, ideas). The count that has to come first could not be run by
   the lead's session: its safety check refused to fetch archive copies of walled pages. The maintainer can run the
   counting tool, or say that the route is not wanted.
4. Two pages that a test agent could not settle, to open in a browser of the maintainer's own: fd.nl (does a
   visitor see more than the lede? register #56) and x.com/federalreserve, signed out (#67).
5. Two choices of an earlier lead that were reported and never answered. A dubbed video is read in its speaker's
   own track, not in the dub's. SKILL.md does not name the `[page · N]` marker of a PDF's pages.
6. read-url's rules walked one by one (`ROADMAP.md`, ideas): is the walk wanted?
