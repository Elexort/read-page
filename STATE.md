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
- The order the maintainer set: the documents first, then the questions of design, the blind test among them.
  0.5.5 is cut (`ROADMAP.md`, Next: a narrow version, the other defects of extraction being 0.5.6's) and starts
  once the weekly limits have reset, on 2026-12-10.

## In work: what is left before 0.5.5

The maintainer's word of 2026-12-06: the work before 0.5.5 is finished now, and the version itself waits for the
limits' reset.

1. The register of test findings and the old plan leave the private folder, their papers with them: the
   maintainer chose that on 2026-12-06, once the six rules of read-url that the old matrix lacked were walked,
   and they are (`ROADMAP.md`, ideas; `DECISIONS.md`, One read). One thing first: 68 comments in the skill's code
   cite an entry of the register by its number alone, so the register gets a short index under git, a line an
   entry. A reader is writing it (`register-entries.md`, among those papers); the lead reads it for anything
   private, gives it a place in the repository and a line of the map, and mends `CLAUDE.md`'s words on such
   comments.
2. The pass of the suites under Python 3.9 in WSL with `tools/run_suites.sh --ci`: the first with no environment
   of the skill, so the first whose reads are under 3.9. Until 2026-12-05 the reads such a pass started went on
   under the skill's own environment (Python 3.13), and only the checks inside a suite's own process ran under
   3.9; CI's 3.9 jobs have no environment and were not touched. What it shows is read now, not at the pin.
3. The private folder then holds the blind test's evidence, until the blind test's item of 0.5.5 is done, and the
   lead's progress file (`work\2026-12-05-private-folder\progress.md` there), which goes with it; `CLAUDE.local.md`
   then loses its lines on the folder.

## Next: the blind test, 0.5.5's first item

An agent in another harness, Antigravity, did a research task with the skill and did not know that the skill was
under test. The evidence, the report and the register's entries for it are in the private folder. What that
harness does to a long result is in `ROADMAP.md`, the first item for 0.5.5.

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
- Around 2026-12-10 that harness may give its own report of the task. Hold it against ours.

## Owed

- The debts of the suites and the instruments are in `ROADMAP.md` (The test rig): none is in work. Two of them a
  reader of a green pass should know: `tests/office_fixtures.py` cannot fail, and a suite started by hand sees
  the paid readers' keys.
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
- `CLAUDE.md` gave four subjects to `docs/` on 2026-12-05 (CI, the test rig, pinning a version, the pins of
  `--setup`). Note here whatever goes worse for it, such as an agent that missed a rule it once had before its
  eyes; the lead goes over the notes on 2026-12-12.

## Open with the maintainer

1. A walled page and the web archive (`ROADMAP.md`, ideas). The count comes first, and the lead's session cannot
   make it: its safety check refused to fetch archive copies of walled pages. The maintainer runs the counting
   tool (their word of 2026-12-06; `tools/wall_archive.py`, and `docs/tests.md` has the command); the lead reads
   what it prints.
2. One page to open in a browser of the maintainer's own: the article of fd.nl's row in the registry (does a
   visitor see more than the lede?). The maintainer's look of 2026-12-06 was at the site's front page.
3. What holds a test agent of another harness. By the maintainer's choice of 2026-12-06 `CLAUDE.md` (Tests) says
   that such an agent is given the pages it reads. The maintainer asked what makes that hold for goose: only the
   task does, for a goose agent has a shell with its user's rights. The lead's proposal: before a goose test that
   needs more than the rig's own pages, look at what goose can refuse an agent (its permission modes, a run with
   the skill's MCP server as its only extension, a run inside WSL) and write the outcome into
   `docs/agent-tests.md`. The rule binds the tests this project starts; an agent that someone runs with the skill
   in a harness of their own is that harness's to bound.
4. Text a page addresses to AI assistants. `ROADMAP.md` holds two answers: such text is marked as the page's
   words and never removed (a design of 0.5.2, not built), and what is found to be an injection is taken out
   whole (the idea of local classifiers). Which holds, or where the line between the two runs?
5. Rules that know one generator's or one site's pages: the pass for arXiv's HTML papers (LaTeXML's class
   names) and a line of advice on arXiv's abstract pages. `DECISIONS.md` asks for the maintainer's word before a
   thing made for one site.
6. Patchright. `DECISIONS.md` (What leaves the machine, and safety) turns down stealth frameworks, "which exist
   to defeat protections", and in the same line names "a real Chrome driven by Patchright" as part of what a read
   does; Patchright presents itself as a Playwright patched against bot detection. In the code `--setup` installs
   Playwright; Patchright takes its place where the user's own Python has it, and the advice for a machine with a
   Chrome and no driver says `pip install patchright`. No document says what Patchright gains. The lead's
   proposal: measure on the walled pages of the registry whether it reads what Playwright does not; if it does
   not, the code and the advice name Playwright alone; if it does, the line says what is taken from it and where
   the border with a stealth framework runs.
