# Debts of the test rig

None changes what a user sees. The registry's pages as bench cases are `site-registry`, the suites' own structure
`tests-architecture`, what goose can refuse an agent `goose-limits`.

## Checks that went red with the cause unknown

- **`tests/formats.py`, "the slower cores' four times a fast core's time"** (every table is laid out) went red once
  in CI's macos-15-x64 job of `install`, on 2026-12-05, and was green in the runs before and after it on the same
  code, most likely for that runner's load: in 5.1 s no page had been asked, and the step's note did not say that its
  seconds were stretched. The check before it lost its seconds to that runner's load once, on 2026-11-26. To find out:
  whether the seconds are stretched only once the model has loaded; if so, the fault is the engine's on a slow
  machine, and not the test's. Until then a red `install` on macos-15-x64 at this check is held against that runner's
  load first.
- **`tests/formats.py`, "two processes and the read on 2 CPUs crowd each other"**, failed on 2026-12-10 in a full pass
  while heavy programs ran on the machine, and passed alone straight after. If it fails on an idle machine or on CI,
  it is a timing debt to be mended here.
- **`tests/browser_live.py`, "a page that leaves (--screenshots) while its DOM is taken"**, went red once on the zh-TW
  Windows of `install`, on 2026-12-10, and was green there before and after on the same code: the first read seems to
  have given no browser text at all. The runner's load is the likeliest cause; a race with a page that navigates during
  its screenshots is not ruled out. The check now prints that read's status, `chain.tried` and `signals`: the next red
  is read from them.
- **`tests/props.py`** failed once on 2026-12-10, and its output was not kept. A failed run now keeps its folders and
  says where: a second failure is read there.
- **`tests/blocks.py`'s tab check** is now a timing check that compares n with 4n: a red on CI's slow macOS runner
  says that marking a tab is not linear, and is no longer put down to the runner's load.

## Not tried, not covered

- **`tools/run_suites.sh --setup`** ran for real once, in WSL, before the runner was mended, and since then on fakes
  alone; a stop by Ctrl-C in the middle of its setup has not been tried. Read its first real run with care.
- **The bench's case `v_slow` tests no slow server** (`tools/bench/cases.py`): httpbin.org/delay/30 answers HTTP 400 at
  once (2026-12-28), and `error` is among the case's right verdicts, so it passes. To do: another slow address, or a
  slow server of the bench's own. No live read has shown the speed floor (`above_floor()`) cut a page either: in 71 cases
  of the bench and a stress round nothing was cut as `slow`; its suites alone show it.
- **Google Sheets and Slides** are read by the export that reads Docs (`docs/documents.md`), and only the rewriting of
  their addresses is tested (`tests/props.py`): neither has been read live in a test. To add: a public spreadsheet and
  a public presentation among the live cases.
- **`tests/environment.py` on a Mac with no environment of the skill**: `macos.yml` does not run it, and `install.yml`
  runs it under the environment alone. Either the step was forgotten or its reason was not written down.
- **No script scores the corpus of the PDF tables or the scans of the OCR**, though a change of either is judged by them
  (`docs/documents.md`, Judging a change of the tables; `docs/ocr.md`, Measured): whoever changes one writes it anew.

## Upkeep

- **A rhythm for moving `--setup`'s pins to newer versions**, and a CI run on a schedule: neither is set, and CI runs
  on a push alone. curl_cffi 0.17.1 and PyMuPDF 2.3 showed the price: CI takes a library's newest release, and a red
  came with no change of ours, seen only at the next push.
- **CI's logs do not say which versions it installed** (`pip install --quiet`): a red that a new release brought is
  recognised only by the dates on PyPI. A `pip list` after the install would say it.
- **The frame fold's data is made anew after an edit of a comment** in `answer._fold_rule` or `_frame_fold`:
  `rules_digest()` of `tools/frame_fold.py` hashes their source, docstrings included.

## Idea: test profiles by group of tools

The standard library alone, pip alone, pip with the browser, pip with Node, a system Chrome without Playwright,
everything. The offline suites for each in CI, and a part of the bench for each, to show what each group buys.
