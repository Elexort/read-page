# The last mends of 0.6.0 before its pin

0.6.0 was pinned and its checks began; the stress round's reviewer found faults that a release should not go out with, and the
developer decided one thing otherwise. The version waits for this work alone: it is to be small, measured and reviewed,
and to touch nothing else. You are in charge of it: you write it, have it reviewed, and report once.

**Where**: the worktree `.claude/worktrees/last-mends`, branch `last-mends`, begun at 3c01f4f (all of 0.6.0 without the
commit that sets its number). Commit here, a mend a commit; no push, no merge. `S` below is the scratch folder of the lead's session,
`~/AppData/Local/Temp/claude/s/772622451931/scratchpad`; the round's saved pages are in `$S/rc/stress/cache/pages/`, the
reviewer's report is `$S/rc/stress-report.md` (A1, A2, B1, B7).

## What to mend

1. **At a wall the web archive is asked under `--force-external` for any address that may go out, one that may carry a secret
   too.** The developer's word of 2026-12-31: an agent that forces the outside services has decided, so whatever it is
   goes out. Today `may_archive` in `read()` holds such an address back at a wall, while a page that is gone sends it. Take
   `secret_why` out of `may_archive`, and out of the advice that names the archive at a wall ("then the web archive"). What
   stays: without `--force-external` such an address goes nowhere; an address of the user's own network goes nowhere with any flag
   (`host_is_private()`: a promise of `README.md`, and no outside service could open it); no archive for a page that says it
   is paid for or asks for a sign-in. The checks in `tests/reading.py` that hold the old way are turned round. The words:
   `references/answer.md`, `docs/fetching.md` (A walled page), `README.md`, `CHANGELOG.md`; look for others.
2. **A dropped block comes back to the wrong place** (A1). In NEJM's article (question 3 of the round;
   `www.nejm.org-9903447e8badccbe`; its copy: `web.archive.org/web/20260722183919id_/https://www.nejm.org/doi/full/10.1056/NEJMoa2034577`)
   the rows of Table 2 stand after the caption of Table 3, and nothing in the text shows it. The cause, in `blockrule.restore()`:
   the extractor makes one block of each caption and its notes, and three captions share whole sentences ("Surveillance time is the total
   time ..."). The third caption's block shares most with the first caption's block of page.md (two of its sentences), so it takes
   that block's place in `last_of`, and all that follows the first caption in page.md goes after the third. Two things to
   mend: a block of the text does not take over an earlier block of page.md that another block of the text holds with more shared runs
   (it looks for its best among those at or after the last match, or stays without an anchor); and a kept picture is an anchor
   too, for a block that follows a picture in page.md is put before it today. Pictures that stand more than once say nothing about a
   place. If you see a plainly better way of the same size, take it; do not rewrite the rule: 0.7.0 replaces it.
   **Measure**: the saved pages (`docs/tests.md`, Old code against new; `~/read-page-dev/corpus/pages`), old against new.
   Name a figure beforehand for "a block out of its place" (say, the blocks put back whose neighbour before or after in the text
   is not the one they have in page.md), its value now and after. No block may be lost or doubled. Look at every page
   that changes, or at 40 of them taken at random if there are more, and say how many got better, worse, and neither.
3. **Raised figures of a page set on its side** (A2). NIST's chart of 2018 (`physics.nist.gov-989d748f5a5f334b/raw.pdf`) reads
   "9.109 383 7015(28) × 10−31", "× 1023". PyMuPDF sets its sign for a raised letter (flag 1) on lines that run from left to right
   alone; the chart's lines run upwards (`dir` (0, -1)), the raised ones have a smaller size (5 for 7) and stand off the line along
   its normal. In `pdftables.raised_lines()`, and wherever else that flag is asked: for a line that runs exactly up, down or right
   to left, tell a raised span by its origin along the line's normal, by PyMuPDF's own measure (a tenth of the size). Not for a
   line of any other slant: a scan's text layer has letters of all sizes. Tables of such a page too, if they are made
   from the same words. Look also at the two other places the report names (the Bank of Japan's "measures.2 [Note]" beside
   "percent.^1"; the FDA's "Na=21669"): mend what is a plain slip of the same rule, report the rest. **Measure** on
   `~/read-page-dev/corpus/pdf`, `doc` and the round's PDFs: every line that changes, looked at.
4. **A note on the file that the archive's copy replaced** (B1). `archive_answer()` puts the copy's own note into
   `signals.document_note` only if there is one, and leaves the note on the live answer (a 502's error page: "not a whole PDF:
   cut after 708B") beside a whole copy. When a copy is taken, the old note goes. See whether `files.raw` can name the copy's file in the
   same breath; if that is not a line or two, report it.
5. **The archive's own address** (B7). For an address of web.archive.org the advice names
   `web.archive.org/web/https://web.archive.org/web/...` (`reader_copy_said()`, and the line on "an older copy of it" near the end of
   `read()`), and the chain asks the archive for a copy of the archive. Neither for an address of the archive's.

## How

- For each: a check that fails first, then the mend. Do not mend what else you see: name it in the report.
- The rules of the project bind (`CLAUDE.md`, `ARCHITECTURE.md`): what is missing is worse than what is extra; no pattern with
  `.*?` or `[^>]*` over a whole page; everything on Python 3.8 with the standard library.
- **The machine is taken until the lead writes "go on"** (about 17:05 local): Windows' full pass runs, and timing checks fail
  under load. Until then write code and checks and run single short commands (one small script, one check); no suite, no
  measurement over the corpus. After it start heavy work on the fast cores: `MSYS_NO_PATHCONV=1 cmd.exe /c start /b /wait /affinity FFFF
  'C:\Python313\python.exe' -X utf8 ...`, side by side where the parts do not depend on each other. Nothing in WSL.
- Reads by hand: `env -u FIRECRAWL_API_KEY -u EXA_API_KEY -u TAVILY_API_KEY -u JINA_API_KEY /c/Python313/python.exe -X utf8
  scripts/readpage.py ...` with a `READ_PAGE_CACHE` of your own. The keys are the developer's money.
- Suites on the final code: reading, blocks, formats, office, docreaders, sources, statuses, contract, props, mcp_smoke; the lint
  (`CLAUDE.md`, Commands). The lead runs the full passes afterwards.
- `CHANGELOG.md`, Unreleased: a line for what a user notices. The rows of `docs/sites.md` for NEJM's article and NIST's chart.
- **Review**, before you report: a separate agent (`general-purpose`, Opus, `high`) is given this brief and `git diff 3c01f4f..`,
  not your conclusions. A fix that changes behaviour is reviewed once more by the same one.
- The repository is public: no user name in a path, nothing of what the version's vulnerabilities are.
- Your state: `state.md` beside this file. The report is your last message, short: what each mend gives in figures, what the
  checks showed, the reviewer's findings that were not taken and why, what is left.
