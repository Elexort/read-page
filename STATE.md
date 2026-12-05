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

1. Done: the saved pages and the document corpora are gathered into one corpus folder (`CLAUDE.local.md` says
   where). Their old copies go with the studies' folders.
2. The notes of the old studies were read by five readers against the documents: what a note holds that the
   documents lack. Their results lie beside the progress file, a file a pack (`<pack>-missing-from-documents.md`:
   `ocr-pdf`, `extraction`, `agents`, `video`, `tabs-odf`). An agent judged each item by the documents' measure
   and wrote the lines worth keeping (seven commits of 2026-12-05), with ten leftovers of an older folder of
   probes; its verdicts, item by item, are in the folder's `work\2026-12-05-notes-into-documents\`. The lead read
   what it wrote into `DECISIONS.md` and `ROADMAP.md`; two readers are checking every new line against its note
   and against the code, and their results go beside the verdicts (`lines-checked-a.md`, `lines-checked-b.md`).
   Owed: the lead mends what they find. Then the studies' folders, the loose scripts and that older folder go.
3. The instruments that will be used again (the suite runners, the leak scan, the acceptance bench, the stress
   round, the rigs for testing a wording, the weak-laptop emulation, old code against new over saved pages) come
   into `tools/` with their documents. An agent does it: its brief and its progress are in the folder's
   `work\2026-12-05-test-instruments\`. It stopped on 2026-12-05 for the plan's usage limit, having read half of
   the instruments and designed their new form, and was messaged to go on after the limit's reset, with the
   lead's answers to its three questions (they are in the lead's progress file). The two agents write different
   files of the one checkout; that agent alone runs suites while it works. Owed after it: a review by a second
   agent, a full pass of the suites, the push.
4. Owed: marketing (its notes, its cases, the prompt of a marketer's session) moves into the repository, on the
   maintainer's word of 2026-12-05: it is part of the work as any other. That word replaces the earlier one, which
   kept marketing out of the public roadmap. Done: the notes are in `marketing/`, six files, each case's source
   one the repository can show; eight cases whose evidence was a private report that was not kept now say "to
   verify". Owed, once the other writers have finished: the map's line, a clause in `CLAUDE.md`'s rule on what
   a change carries (a case that plainly sells), the decision in `DECISIONS.md`; then the private originals go.
5. Done on 2026-12-05: the two branches that were local alone are on the remote, each as a branch of its own
   (`keep/window-hybrid-base`, the shelved hybrid PDF read; `weak-laptop-overlap`, the overlapped `--setup`). Owed:
   the `tests.yml` run of each is read; a red run of a shelved branch calls for no mend.
6. Owed: the register of test findings and the old plan go, their papers with them, once the open point on
   read-url's rules is answered.
7. Last: the lines of `CLAUDE.md`'s map on `work/` and on the private folder, and `CLAUDE.local.md`, are brought
   to that standard: a task's working papers lie in `work/`, with nothing personal in them.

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

- A pass of the suites under another Python, on a machine where `--setup` has run, does not test the reads under
  that Python: a read a suite starts goes on under the environment's own. The instruments' agent saw it in WSL,
  where the pass named for Python 3.9 read under 3.13. `READ_PAGE_SKIP=env` set for the whole run does not mend
  it: a test that sets a `READ_PAGE_SKIP` of its own replaces the run's (`tests/harness.py`, `run_read`). So step 4
  of `docs/release.md` checked less than it says; CI's jobs have no environment and are not touched. That agent
  mends it in the suite runner (no environment for the whole run, by `READ_PAGE_HOME`), with `docs/release.md`
  and the line of `CLAUDE.md` on `READ_PAGE_SKIP=env`.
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
   counting tool, or say that the route is not wanted.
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
