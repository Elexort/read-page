# Why CI is red since 2026-12-10, and what mends it

The push of 2026-12-10 (73ce0a5) failed in all three workflows, where the push of 2026-12-05 (d3760bb) was green. No
file of `scripts/` changed between them. The four commits after it (c3fa1a9, 45357aa, bf7b595, 74c2bb9) touch neither
the HTTP step nor these suites, so the next push fails the same way while PyPI's latest curl_cffi behaves so.

## 1. The speed floor no longer cuts a trickle: a fault of the skill, certain

- The check: `tests/timeouts.py`, "a trickle (22 bytes a second for 150 s) ends within 25 s". It printed 41.8 to
  42.5 s, `partial=True, ok`, in four jobs (Linux and Windows on Python 3.12, macOS, the GBK Linux); green runs
  printed 11.0 to 11.4 s, `partial=True, error`.
- CI installs curl_cffi unpinned (`tests.yml`, `macos.yml`, `install.yml`). 0.17.1 came out on PyPI on 2026-12-09.
- `_cffi_get()` relies on libcurl's `LOW_SPEED_LIMIT` and `LOW_SPEED_TIME` (1 KB/s for 10 s), and the loop that reads
  the body, `_spool_curl_cffi()`, has no floor of its own. In 0.17.1 a streamed response is pulled: the transfer is
  paused while the caller holds a chunk and resumed by the next read, and resuming, in the library's own words, "also
  restarts libcurl's stall detection, the low speed timeout used for streams" (`requests/streams.py`, `_StreamBody`).
  So a server that sends a little every second never trips the floor, and only the step's whole time ends it.
  `cut_reason()` then says `step` where it said `slow`: hence `ok` with a partial text.
- A probe on Windows, the same options, a chunk a second, 30 s in all: 0.17.0 ended at 10.0 s ("Operation too slow"),
  0.17.1 at 30.0 s ("Operation timed out"), the betas 0.17.2b1 and 0.18.0b1 at 30.0 s too. A coming release is
  unlikely to bring the floor back by itself.
- A server that goes silent is still cut. Python 3.9 gets curl_cffi 0.13.0, and `--setup` 0.17.0: both are unhurt.
- **The mend**: a floor measured in the reading loop (a trickle yields chunks, so the loop gets control; silence stays
  libcurl's to cut), reported as `slow`, off for `--download`. With it `docs/deadline.md` (the step's bounds), a line
  of `CHANGELOG.md`, and a test that holds on 0.17.0 and on 0.17.1. Only then can the pin of `--setup` move past
  0.17.0.

## 2. A test patches a name that is gone: a fault of the test, certain

`tests/fixes.py` reads `curl_cffi.requests.session.ThreadPoolExecutor` to force a race of the transfer's thread.
0.17.1 has no thread pool, so the suite ends with an `AttributeError` in the same four jobs, and three checks after it
did not run there: the two on that race and the one that follows them. They ran green elsewhere on older versions,
never on 0.17.1. The mend is in `tests/fixes.py` alone: force the race only where the name exists (without the pool it
cannot happen), and keep the other checks.

## 3. One red of `browser_live` on the zh-TW Windows: cause unknown

- The check: "a page that leaves (--screenshots) while its DOM is taken: the answer names the address asked,
  /moved-away finds no copy". Its detail has the right final address, no copy, and no `content.source`: the first read
  seems to have given no browser text at all. The check prints neither status nor chain, so the logs cannot say why.
- It ran under curl_cffi 0.17.0, so it is neither of the two above. It passed in the same run on Linux, Windows, macOS
  and zh-CN, and on zh-TW in the green run. Probably the runner's load; a race in how the skill handles a page that
  navigates during screenshots is not ruled out.
- What would settle it: print the first read's status, `chain.tried` and `signals` in the check's detail, then run the
  job more than once.

## 4. Two jobs never ran

`setup (macos-15-arm64)` and `user install (macos, main)` of `install.yml` were cancelled: GitHub gave no runner. Run
them again (`docs/ci.md`); what they cover is not verified for this code.
