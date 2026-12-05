# State of the work

What is in work, what is owed and what is open with the maintainer. Whoever leads the work reads this first and
alone writes it. An item that is done leaves the file. The maintainer's private folder is named here without its
path: `CLAUDE.local.md` has the paths.

## Where things stand

- 0.5.4 is pinned, published and tagged. Since the pin the documents have changed, and in the code only comments.
- The documents have their new form. `CLAUDE.md` is the guide and the map; `references/` holds what a user of the
  skill needs; `docs/` holds how the skill is built and the measurements behind it, a subject a file.
  `git show 5d4b131:references/<file>` has each reference as it stood before it was slimmed, and
  `git show 2a40a7b:work/2026-12-05-document-cleanup/<paper>` the papers of that work: what each old line became
  (`ledger-N.md`) and what three reviewers found (`part-N-checked.md`).
- The order the maintainer set: the documents first, then the questions of design, the blind test among them.

## In work: the private folder

The maintainer's word of 2026-12-05: what is old in the private folder is sorted into the documents' present form,
and what is not needed is deleted. The standard for all of it: the work is under git, marketing with it, as is
whatever would be a loss; what would be no loss, as the corpora and the saved pages, may lie on the machine
outside git, and that is no leave to keep rubbish there. Only personal details stay out of git for good, and
their place is `CLAUDE.local.md`. The plan and its progress are in the folder's
`work\2026-12-05-private-folder\progress.md`.

Done so far: the saved pages and the corpora lie in one corpus folder outside git; the old studies' conclusions
are in the documents and their folders are gone; marketing is in `marketing/`; the two branches that were local
alone are on the remote, green (`keep/window-hybrid-base`, the shelved hybrid PDF read; `weak-laptop-overlap`,
the overlapped `--setup`).

1. The instruments that will be used again are in `tools/` with their documents (`docs/tests.md`,
   `docs/agent-tests.md`), not yet pushed. A second agent reviewed them and found 16 faults, four of them heavy
   (the runner never said that a pass was not green; skipped checks were not shown; an MCP round gave no agent
   the server; the agents' sandbox let an agent read any file of the machine), and another agent mended them
   all. The review, the lead's brief for the mends and the mender's account are in the folder's
   `work\2026-12-05-test-instruments\`. The sandbox now starts every test agent with
   `--restricted --strict-mcp-config` and has a self-test, `tools/agents/selftest.py`. The transcripts of the
   past test agents were searched: none had read outside its folder, the skill's folders and the page cache.
   Owed: the reviewer is running its cases again on the mends (`mends-checked.md` there); then a full pass of the
   suites alone on the machine, the push of `dev`, the push's CI read. No agent test runs before the reviewer's
   answer. Still run by nobody: a real archive run of `tools/wall_archive.py`.
2. Owed, once the review is accepted and `dev` is pushed: the instruments' originals, the loose scripts at the
   folder's top and the marketing originals go.
3. Owed: the register of test findings and the old plan go, their papers with them, once the open point on
   read-url's rules is answered.
4. Last: `CLAUDE.local.md` loses the lines on what has gone, and the lead's papers of this work are cut.

Eight cases of `marketing/cases.md` say "to verify": their evidence was a private report that was not kept.

## Next: the blind test

An agent in another harness, Antigravity, did a research task with the skill and did not know that the skill was
under test. The evidence, the report and the register's entries for it are in the private folder. What that
harness does to a long result is in `ROADMAP.md`, the first item for 0.5.5.

- **What the agent did.** It asked `--chars 20000` on 57 of 58 reads: it took SKILL.md's "to your tool's output
  limit if you know it, else to about 20 000" for the size of every first read. 40 answers lost their middle, 39 %
  of the printed bytes. It never ran the command under `next:`; it read `content.md` with its own file tool. Of 8
  claims of its report that were checked 7 hold, and the one that fails rests on lines it did not see.
- **Owed.**
  1. Read the items the conclusions rest on (the harness's cut, a picture's alt cut at 60 characters, arXiv's
     LaTeXML pages) and the steps of the session they cite.
  2. Confirm or change the analysis' proposals for that round: they stand in `ROADMAP.md` as proposals of
     priority.
  3. Then that first item of `ROADMAP.md`. Method: a small model under that harness's cut and under Cline's, the
     same task before and after; count what reaches the model and the calls it takes. SKILL.md must not grow for
     it.
- **To weigh there.** Two measurements bear on "else to about 20 000": the calls a question took at a block of
  9.5 KB and of 24 KB (`docs/answer.md`, What the size and the outline rest on), and what agents did once a raised
  size was cut (`DECISIONS.md`, The answer an agent gets). A third bears on the reading of `content.md`: asked for
  a fact near a long text's end, 9 of 10 agents of a small model opened the file with their own tool at the
  outline's line, and none ran the command under `next:` (`docs/answer.md`, A page's line that imitates the frame).
- **The maintainer's reading, confirmed on 2026-12-05.** No new rule is wanted. By the rule as it stands the agent
  could raise the size once and, on seeing the cut, had to go back to the default: SKILL.md explains this badly,
  and its wording is to be mended, measured on agents. An agent that reads `content.md` with its own tool makes
  its own choice, and that is no defect.
- **Decided by the maintainer on 2026-12-05.** The answer calls a middle gap with `EOF` under it a cut. How the
  line above the text is written, so that a middle that was cut out is seen, is settled by the measurement: the
  lead brings the wording to the maintainer with its results.
- **Proposed by the analysis, not decided:** "else to about 20 000" leaves SKILL.md; whether its text names the
  saved file as a way on.
- Around 2026-12-10 that harness may give its own report of the task. Hold it against ours.

## Owed

- The pass of the suites under Python 3.9 in WSL is run anew with `tools/run_suites.sh --ci`. Until 2026-12-05 the
  reads such a pass started went on under the skill's own environment (Python 3.13), and only the checks inside a
  suite's own process ran under 3.9; CI's 3.9 jobs have no environment and were not touched. `--ci` runs with no
  environment (`docs/tests.md`, Running the suites). Its results may differ from the old pass's: read them before
  the next pin, not at it.
- The acceptance bench and the suites drop the public readers' keys by themselves, also for a check that runs a
  read inside the suite's own process, with a switch that keeps them for a test of the readers. Today that rests
  on whoever starts the run.
- The registry's pages as cases of the acceptance bench, so that one run gives the count of pages read right.
  Today the bench has a list of pages of its own (`tools/bench/cases.py`); to be designed with the registry's new
  form. The two counts stay apart: half of the bench's pages are held out, with no heuristic tuned on them, and
  the registry's pages are the ones the skill was mended on. To look at there: the bench counts a fact case right
  when the fact is in the first block, whatever the answer's status.
- `tests/harness.py` never removes the folders its reads make (`rp-test-*`): the development machine's temp folder
  held 103 600 of them on 2026-12-05. The harness is to remove what it made; the old ones are swept by their age,
  when no suite runs.
- Two small ones the mends of the instruments turned up: `tools/frame_fold.py` and `tools/setup_lock.py` import
  the skill's modules and, run without `PYTHONDONTWRITEBYTECODE`, write a `__pycache__` beside them;
  `tests/office_fixtures.py` prints no `N ok, M failed` line, so the runner takes its exit status alone.
- A dozen rows of the registry name a page without its whole address, because the register had none (Apex
  Hosting, Hetzner, gog.com, wanderlog.com, dataprotection.ie, EUR-Lex's GDPR, TripAdvisor, statistik.at, IRENA,
  WHO's statistics PDF, data.gouv.fr, Eurostat). Each address is to be found before its row is next checked.
- Four points the old notes raise that only a live read settles: whether Groq's console limits page, a sign-in
  form, reads `login_required` and not `empty`; cms.law's row of the registry (107 lines today; older code gave
  399); whether `ROADMAP.md`'s item on PMC's supplementary PDFs and its line on the title of a site's own Markdown
  still hold; and the Japanese figure of the rolling-captions table in `docs/video.md`, which may count words by
  spaces.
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
- At that round too: whether an agent that opens a file of `references/` finds what it came for, now that the
  files hold less than half of what they held.
- `CLAUDE.md` gave four subjects to `docs/` on 2026-12-05 (CI, the test rig, pinning a version, the pins of
  `--setup`). Note here whatever goes worse for it, such as an agent that missed a rule it once had before its
  eyes; the lead goes over the notes on 2026-12-12.

## Open with the maintainer

1. A walled page and the web archive (`ROADMAP.md`, ideas). The count that has to come first could not be run by
   the lead's session: its safety check refused to fetch archive copies of walled pages. The maintainer can run the
   counting tool (`tools/wall_archive.py`; `docs/tests.md` has the command), or say that the route is not wanted.
2. Two pages that a test agent could not settle, to open in a browser of the maintainer's own: fd.nl (does a
   visitor see more than the lede?) and x.com/federalreserve, signed out.
3. read-url's rules walked one by one (`ROADMAP.md`, ideas): is the walk wanted? The old plan's matrix of 36 of
   them, 35 marked as carried over, is kept in the private folder until the answer.
4. The list for 0.5.5. `ROADMAP.md`'s list for the next version holds the blind test's proposals, what the
   register's rounds found, two small defects met in the cleanup, a talk the maintainer put off to that version
   (a dubbed video's track, the `[page · N]` marker), and a claim of the answer that a measurement contradicts
   (a person's video track that is the recognition). Its cut and its order are to be settled before work
   starts. The register's agent would move one item up from the planned ones: the fragment line that sends an
   agent to a page's menus (the Federal Reserve's statement, the ECB's rates).
5. Text a page addresses to AI assistants. `ROADMAP.md` holds two answers: such text is marked as the page's
   words and never removed (a design of 0.5.2, not built), and what is found to be an injection is taken out
   whole (the idea of local classifiers). Which holds, or where the line between the two runs?
6. Rules that know one generator's or one site's pages: the pass for arXiv's HTML papers (LaTeXML's class
   names) and a line of advice on arXiv's abstract pages. `DECISIONS.md` asks for the maintainer's word before a
   thing made for one site.
7. Patchright. `DECISIONS.md` (What leaves the machine, and safety) turns down stealth frameworks, "which exist
   to defeat protections", and in the same line names "a real Chrome driven by Patchright" as part of what a read
   does; Patchright presents itself as a Playwright patched against bot detection. In the code `--setup` installs
   Playwright; Patchright takes its place where the user's own Python has it, and the advice for a machine with a
   Chrome and no driver says `pip install patchright`. No document says what Patchright gains. The lead's
   proposal: measure on the walled pages of the registry whether it reads what Playwright does not; if it does
   not, the code and the advice name Playwright alone; if it does, the line says what is taken from it and where
   the border with a stealth framework runs.
