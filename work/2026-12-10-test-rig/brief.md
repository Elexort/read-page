# Brief: the test rig's debts

Given by the lead of read-page on 2026-12-10. Keep `progress.md` beside this file.

## The goal, and what it is for

read-page's next version, 0.5.5, is built and checked by the suites in `tests/` and the instruments in `tools/`.
Several of them say less than they seem to: a suite that cannot fail, a timing check that measures once by the
clock, the paid readers' keys reaching a suite started by hand (a run can use up the maintainer's paid limits),
and a harness that leaves a folder in the temp folder for every read it starts (about 104 000 on this machine).
This task pays those debts before 0.5.5's changes lean on the suites. `ROADMAP.md`, section "The test rig", says
of each what is wrong and what it is to be: read it first.

## In scope

1. **The paid readers' keys.** The suites and the acceptance bench (`tools/bench/accept.py`) drop them by
   themselves, unless a switch keeps them for a test of the readers. The names come from the skill's one list,
   `READER_KEY_NAMES` in `scripts/readpage.py`, through `tools/reader_keys.py`; `tests/harness.py`'s own list goes.
   A check that runs a read inside the suite's own process must not see them either.
2. **`tests/office_fixtures.py`** prints `N ok, M failed` and exits 1 when a probe fails or a read gives no
   manifest; `tools/ci_install.py` then no longer needs it in `NO_COUNT` (`docs/ci.md` says how a run is read).
3. **The suites remove the folders they make.** `tests/harness.py` makes one for every read it starts
   (`tempfile.mkdtemp(prefix="rp-test-")`): 104 048 of them in this machine's temp folder on 2026-12-10. The
   suites' own `mkdtemp` calls (some 130 in 22 files of `tests/` and `tools/`) left some 20 000 more
   (`rp-read-out-`, `rp-src-out-`, `rp-vid-`, `rp-fmt-` and others). One helper, not a mend in each file: what is made through it is
   removed by the path it holds, never by a pattern of names. A folder of a check that failed is evidence: a run
   that fails may keep its folders and print where they are.
4. **`tests/props.py`'s check "deadline is reported, not hidden"** gets a local listener that never answers, in place
   of the outside address `10.255.255.1`.
5. **Two small ones in `tools/`**: `frame_fold.py` and `setup_lock.py` write no `__pycache__` beside the skill's
   modules (`tools/wall_archive.py` shows one way); `tools/measure.py` exits non-zero when the new code raised on
   pages where the old did not.
6. **`tests/blocks.py`'s check "a closed <details> and a hidden tab of 80 000 items are marked in time that grows as
   their size does"** becomes what `CLAUDE.md` (Tests) asks of a timing check: n against 4n, best of three, no bound
   in seconds, and the work counted where it can be. The escape "under 2 s" goes: it is why a fast machine never
   tests the growth.

## Left out

The registry's pages as bench cases (a design of its own); `tests/formats.py`'s check 283 on the slow macOS runner
(an inquiry into the engine, the lead's); what goose can refuse a test agent (0.5.5's work); the old `rp-test-*`
folders already in the temp folder (the lead sweeps them once your change is in). Remove no file or folder that
your own run did not make.

## Settled

- `scripts/` is not changed. If a debt cannot be paid without changing the skill's code, stop and ask.
- `ROADMAP.md` and `STATE.md` are the lead's: leave them; the lead takes the paid debts out of `ROADMAP.md` when it
  accepts the work. `docs/tests.md` and `docs/ci.md` come to the new state with your changes.
- The lead may edit `STATE.md` and `ROADMAP.md` in this tree meanwhile; nobody else works in `tests/` or `tools/`.

## Open, yours to decide

The switch's name and where the keys are dropped; the helper's shape, when a folder is no longer needed, and
whether a `mkdtemp` call that a check needs as it is stays as it is; what work the blocks check counts; the shape
of the listener. Say in your report what you chose.

## Ask before

Changing `scripts/` or a workflow in `.github/`; removing anything you did not make.

## How it is checked

- Each change with the suites it touches, as `CLAUDE.md` (Tests) says; `CLAUDE.local.md` has this machine's
  commands (the Python to run, the keys unset).
- Each check you change is shown to fail where it should, by a change you make by hand and undo, never committed: a
  marking made quadratic for the blocks check; a failing probe for `office_fixtures`; a dummy key set when a suite
  is started by hand, which no read then sees. Each is shown to pass on the code as it is.
- The temp folder holds no more `rp-test-*` folders after a suite's run than before it: count them by the names your
  run's harness made, not by a pattern over the folder.
- Lint as CI does (`CLAUDE.md`, Tests). At the end, a full pass of the offline suites, alone on the machine
  (`tools/run_suites.sh`; `CLAUDE.local.md` has the command): its last line says `GREEN`. Note in `progress.md`
  when it starts, so that nothing else is run beside it.

## Where the results go

Each debt a commit of its own, its documents in it, committed by name on `dev`; nothing pushed. `progress.md` is
mended as each part is done (what is done and in which commit, what is next), so that the work can be taken up
after a crash. The final message is the report: for each debt, what changed (commit), what was run and what it
showed, with counts; what you chose beyond this brief; what is doubtful.

## How it will be judged

Every changed check fails on the wrong path and passes on the right one; the full pass is green; a run leaves no
folder behind; `scripts/` is untouched; `docs/tests.md` and `docs/ci.md` agree with the code.
