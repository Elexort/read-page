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
and what is not needed is deleted; only personal details stay out of git, and their place is `CLAUDE.local.md`.
That file says what the folder holds, what stays and what must be gathered first.

1. The register of test findings and the old plan are taken apart into `ROADMAP.md`, `DECISIONS.md`, `docs/` and
   `tests/sites.md`. Their ledgers are in the folder's `work\`: a line an entry for the register, and for the plan
   the line each item became, or why it has none. Owed: both go, their papers with them.
2. Owed: the saved pages gathered into one corpus; each old study's folder and the loose scripts and files looked
   at, what is worth keeping moved to where it belongs, the rest deleted.
3. Owed: the tools that stay (the suite runners, the acceptance bench, the stress rig, the rigs for testing a
   wording, the weak-laptop emulation, the measuring scripts) brought under git without this machine's paths.

## In work: README without test counts

The maintainer's word of 2026-12-05: the counts of the suites' checks leave `README.md`, which names the suites and
CI. Each change of a test edited README, and so `main`. `CLAUDE.md`'s rule on a change's documents loses the
counts with it.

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
  size was cut (`DECISIONS.md`, The answer an agent gets).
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
- At that round too: whether an agent that opens a file of `references/` finds what it came for, now that the
  files hold less than half of what they held.
- `CLAUDE.md` gave four subjects to `docs/` on 2026-12-05 (CI, the test rig, pinning a version, the pins of
  `--setup`). Note here whatever goes worse for it, such as an agent that missed a rule it once had before its
  eyes; the lead goes over the notes on 2026-12-12.

## Open with the maintainer

1. The private folder, two readings of the maintainer's answer to confirm. Marketing (its notes, its cases, the
   prompt of a marketer's session) moves into the public repository. The two branches that are local alone, the
   shelved hybrid PDF read and the overlapped `--setup`, are pushed as they are.
2. "No package is shipped inside the skill" (`DECISIONS.md`, Setup): the maintainer asked whether it is too
   categorical. Proposed: the rule stays for an engine that is under a copyleft licence, has binary wheels or is
   large, and the line says that a small module under a permissive licence is weighed case by case.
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
8. read-url's rules walked one by one (`ROADMAP.md`, ideas): is the walk wanted? The old plan's matrix of 36 of
   them, 35 marked as carried over, is kept in the private folder until the answer.
9. The list for 0.5.5. `ROADMAP.md` names 26 items for the next version: the blind test's proposals, what the
   register's rounds found, and two small defects met in the cleanup. Its cut and its order are to be settled
   before work starts. The register's agent would move one item up from the planned ones: the fragment line that
   sends an agent to a page's menus (the Federal Reserve's statement, the ECB's rates).
10. Text a page addresses to AI assistants. `ROADMAP.md` holds two answers: such text is marked as the page's
    words and never removed (a design of 0.5.2, not built), and what is found to be an injection is taken out
    whole (the idea of local classifiers). Which holds, or where the line between the two runs?
11. Rules that know one generator's or one site's pages: the pass for arXiv's HTML papers (LaTeXML's class
    names) and a line of advice on arXiv's abstract pages. `DECISIONS.md` asks for the maintainer's word before a
    thing made for one site.
