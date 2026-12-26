# The tests: what a survey found

The suites and tools at 74c2bb9, read and not run. It is where the architecture critic of the tests starts; no critic
has looked yet. How a suite is built today: `docs/tests.md` and `tests/harness.py`.

## Copies beside the harness

- **Counting checks**: `harness.Checks` (17 suites) against an own `check()` in `browser_live`, `environment`,
  `fixes`, `mcp_smoke`, `props`, `setup_audit`. Differences: no filter but in `fixes`; `mcp_smoke` never calls
  `note_failure()`, though `docs/tests.md` says that the suites' own do, and on a silent server it ends with no count.
- **Loading the engine into a suite**: 27 `spec_from_file_location` calls in 18 suites, 8 of them named `module()`,
  and 6 different `inproc()`. Only `readpage` is fresh each time: its sibling modules are shared through
  `sys.modules`, so a patch of one stays for every later load.
- **Starting a read**: `harness.run_read()` (12 suites) against about ten own runners, one with no timeout (`props`).
  Justified where stdin, a chosen environment or stdout is the subject (`environment`, `contract`).
- **An MCP client**: eight, half of which wait for ever on a silent server (`mcp_smoke`, `browser_live`). The model to
  take: `mcp_parallel`'s reader thread and queue.
- **A PNG builder**: eight. **A page server**: `harness.serve()` and four others; `harness.Handler` has no POST, a
  real reason for two of them.
- **"Linear, not quadratic"**: `harness.linear_time()`, its copy in `fixes`, `docreaders` and `images` with a weaker
  floor (0.05 s, one run; the harness's comment says a floor of 0.03 s let a quadratic part pass), `counted_linear()`
  in `blocks`, and some 15 bounds in seconds, which `docs/tests.md` forbids (`fixes`, `contract`, `blocks`, `sources`).
  The check of the timing helper tests `fixes`' copy, not the harness's. Bounds in `timeouts`, `deadline` and
  `formats` test the deadline itself: those are the promise.

## What breaks a rule of the project

- `props`, `office_fixtures`, `mcp_smoke` and part of `browser_live` set no `READ_PAGE_CACHE`, so they write into the
  developer's real one (read, not seen in a folder).
- `mcp_smoke` reads two live pages of Wikipedia, though every list calls it offline. `environment` asks PyPI, npm,
  GitHub and nodejs.org when it can, on purpose, and says `SKIP` when it cannot; no document says so.
- `office_fixtures` has a fixed port (8765) and leaves three files in `tests/fixtures/`.
- CI passes a suite that checked nothing: `tools/run_suites.sh` wants at least one check, `ci_install.py` and the
  workflows do not. `macos.yml` has no step for `environment.py` (`install.yml` runs it on macOS).
- `tests/blocks.py` imports `sitechrome` unguarded near its top, so its later check for a missing module never runs.
- `tools/publish.py` takes any argument for "go": `--help` or a mistyped `--push` commits to the local `main`; with
  `--install` and no `--push` it reports "updated" on the old `origin/main`.

## Large scripts

`environment.py` has 4 510 lines, `fixes.py` 2 443, of which one function is 2 251. No check runs alone; one uncaught
error ends a suite with no count and hides all after it (`slow-server-cut`, 2, shows it); a patch restored by hand
leaks when a line between raises.

## Not reached by an offline suite

- The browser's tier (`_render()`, `grab()`, `guard_requests()`): only `browser_live`, which needs Playwright; CI's
  browser job runs it.
- Tools no suite imports: publish, pin, measure, leak_scan, mcpcall, wall_archive, setup_lock, ci_detach, `bench/`,
  `agents/`, `weak/`, run_suites.sh.

## The lead's proposal

- The harness for all, with four additions first: a loader of the engine, an `McpSession`, a PNG builder, and a cache
  of its own set at import. M.
- One rule for "green" and one list of suites, which the rest reads (`engine-architecture`, 5).
- Old suites are moved over as they are touched. Moving all: L but mechanical, six suites, two of them over 2 400
  lines. That the tests are refactored is decided; it brings a user nothing, so how much is moved at once is settled
  with the maintainer in the plan, after the critic.
- Until then: a new check goes into its subject's suite through the harness, and nothing is copied from the six old
  ones.
