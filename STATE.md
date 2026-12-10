# State of the work

What is in work, what is owed and what is open with the maintainer. Whoever leads the work reads this first and
alone writes it. An item that is done leaves the file. The maintainer's private folder is named here without its
path: `CLAUDE.local.md` has the paths.

## Where things stand

- 0.5.4 is pinned, published and tagged. Since the pin the documents have changed and the test instruments have
  come under git (`tools/`, with `docs/tests.md` and `docs/agent-tests.md`); in the skill's code only comments.
- The documents have their new form. `CLAUDE.md` is the guide and the map; `references/` holds what a user of the
  skill needs; `docs/` holds how the skill is built and the measurements behind it, a subject a file.
  `git show 5d4b131:references/<file>` has each reference as it stood before it was slimmed, and
  `git show 2a40a7b:work/2026-12-05-document-cleanup/<paper>` the papers of that work: what each old line became
  (`ledger-N.md`) and what three reviewers found (`part-N-checked.md`).
- The order the maintainer set: the documents first, then the questions of design, the blind test among them. The
  move to the documents' new form is finished (2026-12-06), and the maintainer's private folder is sorted with it.
- 0.5.5 is cut (`ROADMAP.md`, Next: a narrow version, the other defects of extraction being 0.5.6's). On
  2026-12-10, the weekly limits reset, the maintainer said to go on with the work; the lead began with the test
  rig's debts, which the version's checks lean on, and raised the open points below with its recommendations.
- **On hold.** Later on 2026-12-10 the maintainer asked the lead to hold 0.5.5's work until they have answered the
  open questions below; they are not working on this project for now. Nothing of 0.5.5 goes on until they answer.

## In work

- The test rig's debts are paid, accepted and pushed (dev at 73ce0a5): the suites and the bench drop the paid
  readers' keys, `office_fixtures` counts, the suites remove the folders they make, props has a silent listener of
  its own, two small ones of `tools/`, the blocks timing check. A full pass was green on afa2952, and the Python 3.9
  pass in WSL on the same code. The CI run of the push is still to be read. The folders earlier runs left in the
  temp folder were swept by their age on 2026-12-10.
- The blind test's item (paused): `work/2026-12-10-harness-cut/`. The hook is built, `READ_PAGE_TEST_CUT=ends:10137`
  (Antigravity's cut, its own header of 123 bytes counted as the harness counts it); `tests/contract.py` is green on
  it. It is committed with the first comprehension cells and not pushed: a full pass comes first, then the push and
  `main` published (the hook is in `scripts/`). The first counts and the plan are in `wording-plan.md` there; the
  Haiku run of the cells was stopped partway and goes on with the same cells, repeats and seed.

## Next: the blind test, 0.5.5's first item

An agent in another harness, Antigravity, did a research task with the skill and did not know that the skill was
under test. The evidence, the report and the round's entries of the old register are in the private folder. What
that harness does to a long result is in `ROADMAP.md`, the first item for 0.5.5.

- **What the agent did.** It asked `--chars 20000` on 57 of 58 reads: it took SKILL.md's "to your tool's output
  limit if you know it, else to about 20 000" for the size of every first read. 40 answers lost their middle, 39 %
  of the printed bytes. It never ran the command under `next:`; it read `content.md` with its own file tool. Of 8
  claims of its report that were checked 7 hold, and the one that fails rests on lines it did not see.
- **Owed, as the version's first work.**
  1. Read the evidence the item rests on: the harness's cut, and the steps of the session that show it. The
     evidence of the round's other proposals (a picture's alt cut at 60 characters, arXiv's LaTeXML pages) is
     read when 0.5.6 takes them: the maintainer's cut put them there.
  2. Then that first item of `ROADMAP.md`. Method: a small model under that harness's cut and under Cline's, the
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

## Owed

- The debts of the suites and the instruments that are left are in `ROADMAP.md` (The test rig): the registry's
  pages as bench cases, `tests/formats.py`'s check 283 on the slow macOS runner (the lead's), what goose can refuse
  a test agent. A red `install` on macos-15-x64 at check 283 is held against that runner's load first.
- The maintainer's private folder holds the blind test's evidence and the lead's account of the folder's sorting.
  Both go once the blind test's item is done and 0.5.6 has taken the round's other proposals, whose evidence is
  there too; `CLAUDE.local.md` then loses its lines on the folder.
- Eight cases of `marketing/cases.md` say "to verify": their evidence was a private report that was not kept.
  Whoever leans on one shows it anew first.
- A dozen rows of the registry name a page without its whole address, because the register had none (Apex
  Hosting, Hetzner, gog.com, wanderlog.com, dataprotection.ie, EUR-Lex's GDPR, TripAdvisor, statistik.at, IRENA,
  WHO's statistics PDF, data.gouv.fr, Eurostat). Each address is to be found before its row is next checked.
- Four points the old notes raise that only a live read settles: whether Groq's console limits page, a sign-in
  form, reads `login_required` and not `empty`; cms.law's row of the registry (107 lines today; older code gave
  399); whether `ROADMAP.md`'s item on PMC's supplementary PDFs and its line on the title of a site's own Markdown
  still hold; and the Japanese figure of the rolling-captions table in `docs/video.md`, which may count words by
  spaces.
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
- That round is the first under the mended sandbox (`--restricted`, the skill's command on web addresses alone).
  The sandbox's self-test comes first (`docs/agent-tests.md`), and a refusal that the earlier rounds did not meet
  is the sandbox's, not the skill's.
- `tools/run_suites.sh --setup` ran for real once, in WSL, before the runner was mended, and since then on fakes
  alone; a stop by Ctrl-C in the middle of its setup has not been tried. Read its first real run with care.
- Three checks, each seen once on 2026-12-10:
  - `tests/formats.py`'s check 242 (two processes on two CPUs) failed in a full pass while heavy programs of the
    maintainer's ran, and passed alone straight after. If it fails on an idle machine or on CI, it joins the timing
    debts of `ROADMAP.md`.
  - `tests/props.py` failed once during the work on the test rig, and its output was not kept. A failed run now
    keeps its folders and says where: a second failure is read there.
  - `tests/blocks.py`'s tab check is now a timing check as `CLAUDE.md` asks: a red on CI's slow macOS runner says
    that marking a tab is not linear, and is no longer put down to the runner's load.
- `CLAUDE.md` gave four subjects to `docs/` on 2026-12-05 (CI, the test rig, pinning a version, the pins of
  `--setup`). Note here whatever goes worse for it, such as an agent that missed a rule it once had before its
  eyes; the lead goes over the notes on 2026-12-12.

## Open with the maintainer

Raised on 2026-12-10, each with the lead's recommendation, together with the talk that `ROADMAP.md` lists for
0.5.5 (a dubbed video's track, the `[page · N]` marker: the lead would leave both). Asked again together with the
three below when the maintainer put 0.5.5 on hold; 0.5.5 waits for the answers.

- The model the wording is measured on. The blind test's fault (`--chars 20000` on every read) does not show on
  Haiku, which keeps the default under the old wording too; it shows on Sonnet (`wording-plan.md`). An earlier
  lead recorded, never confirmed, the maintainer's word of 2026-11-30 that a wording is proved on Haiku. The lead
  recommends the main measurement on Sonnet and on Haiku only that nothing gets worse.
- A check where it broke: the same kind of research task in Antigravity with the new wording, once it is published.
  Only the maintainer can run it; the lead recommends it if they have the time.
- While on hold: whether the full pass (33 minutes, the machine to itself) and the push of the hook's commits may run
  now, or wait for the maintainer's word that the machine is free.

1. Text a page addresses to AI assistants. `ROADMAP.md` holds two answers: such text is marked as the page's
   words and never removed (a design of 0.5.2, not built), and what is found to be an injection is taken out
   whole (the idea of local classifiers). The lead recommends the first: a cut that misfires takes the page's real
   text and the proof with it; a classifier may later decide where the mark goes, not what is cut.
2. Rules that know one generator's or one site's pages: the pass for arXiv's HTML papers (LaTeXML's class
   names) and a line of advice on arXiv's abstract pages. `DECISIONS.md` asks for the maintainer's word before a
   thing made for one site. The lead recommends yes for arXiv, much read in research tasks, in a module of its own
   and measured: 0.5.6's work.
3. Patchright. `DECISIONS.md` (What leaves the machine, and safety) turns down stealth frameworks, "which exist
   to defeat protections", and in the same line names "a real Chrome driven by Patchright" as part of what a read
   does; Patchright presents itself as a Playwright patched against bot detection. In the code `--setup` installs
   Playwright; Patchright takes its place where the user's own Python has it, and the advice for a machine with a
   Chrome and no driver says `pip install patchright`. The lead's recommendation (2026-12-10): Playwright alone,
   in the code and the advice, as the decision says. An earlier proposal was to measure first whether Patchright
   reads walled pages that Playwright does not; measuring that is itself work on getting past a protection.
