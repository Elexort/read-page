# Progress: the test rig's debts

Brief: `brief.md` beside this file. Branch `dev`, each debt a commit of its own, nothing pushed.

## Done
1. keys: commit "the suites and the acceptance bench drop the paid readers' keys by themselves". Switch
   `READ_PAGE_TEST_KEEP_KEYS=1`; `tools/reader_keys.drop(environ)`; tests/harness.py drops at import; suites without
   the harness import it. Shown: dummy key not seen by in-process read nor child; line disabled by hand -> seen.
2. office_fixtures: commit "count the checks and exit 1". Shown: bad probe -> 10 ok 1 failed rc 1; bad script ->
   3 FAIL rc 1; as is 11 ok. ci_install.NO_COUNT emptied (mechanism kept for older trees).

3. temp folders: commit "the suites remove the folders they make" (harness.mkdtemp/remove_at_exit/note_failure).
   Shown: statuses+security+channel, props, blocks leave no rp-* in the temp folder; a failed run keeps one `rp-run-*`
   folder and prints it (removed by hand).
4. props listener: commit "gets a listener of its own". Shown: passes on the listener ('no time (1 s)'); an address
   that answers fails it.
5. tools: commit "frame_fold.py and setup_lock.py write no __pycache__ ...; measure.py exits 1". Shown both.
6. blocks timing: commit "...is a timing check as CLAUDE.md asks". Shown: quadratic made by hand in
   scripts/tabs.py (undone, `git status scripts` clean) fails it, time ratio 11.1/10.6 and work ratio 9.9/8.7.

## Next
Full pass: `sh tools/run_suites.sh --python /c/Python313/python.exe OUT` from Git Bash. STARTED: see below.
While it runs nothing else may run beside it.

## Chosen beyond the brief
- the switch is READ_PAGE_TEST_KEEP_KEYS=1 (read by tools/reader_keys.drop); sources_live sets it itself.
- CLAUDE.md (Tests) paragraph on keys changed to the new state.
- tests/corpus.py (live, has its own --allow-external) left alone.
- tools/ (ci_install, publish, measure, wall_archive...) mkdtemp calls left: they remove their own or run on CI.

## Open
(none)
FIRST FULL PASS (GREEN, 21 suites, 8 skips) STARTED Thu Dec 10 16:07:25 CST 2026 OUT=<the agent's scratchpad>/passout

## Second full pass
After the commit "what a run holds open at its end is removed by a helper": started below; nothing else may run.
SECOND PASS STARTED Thu Dec 10 16:57:23 CST 2026
Second pass: NOT GREEN, formats check 242 alone (two processes on 2 CPUs: ratios 2.05/3.08/4.11 where 1.0/1.5/2.0 are
wanted) while Warframe and Unity ran on the machine; every other suite green; formats alone straight after: 188 ok, 0
failed (the same check 1.0/1.5/2.0). Third pass started after, see the end of this file.
Third pass: GREEN (21 suites, 8 skips) on 2aca1cf. Task complete; report sent.

## Follow-up from the coordinator (4 items)
1. find the cause of files open at a suite's end (formats PDFs), instead of the helper; 2. remove NO_COUNT mechanism;
3. rewrap docs/tests.md lines over 120; 4. suites touched, lint, last full pass alone.
Started: instrumenting pymupdf.open in tests/formats.py to see which documents stay open.
Cause found: the suites' own open documents, not the skill. formats.py kept 13 PDFs open in module-level variables
(pymupdf.open(path) never closed), docreaders.py one ZipFile (fixed earlier). A skill read leaves no file open: doc_text
on a whole, a cut and a scan PDF, with and without --alternate, leaves psutil's open_files empty (CPython closes the
unreferenced Document; the code relies on that, no close on any path, but it is not the cause). pdftables' worker is
another process. Fix: tests/formats.py open_pdf closes at exit; the helper in harness.py goes. NO_COUNT: removed from
ci_install.py; run_suites.sh keeps reading the TREE's ci_install.NO_COUNT because --commit/--archive of a tree older
than 276f2c8 (a pin before this work) still has office_fixtures print no count. Another agent works in the tree
(answer.py, contract.py, docs, README): stage by name; the last pass runs on --commit of my last commit.
FINAL PASS started Thu Dec 10 18:44:17 CST 2026, on --commit fd92cbe (after this progress commit see git log); machine otherwise idle.
Last full pass: GREEN, 21 suites, 8 skipped checks, on commit 1edff80 (the committed tree, alone on the machine, no timing failure). No rp-run-* left in the temp folder afterwards. Follow-up items 1-4 done.
