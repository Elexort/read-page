# Why CI is red since 2026-12-10, and what mends it

The push of 2026-12-10 (73ce0a5) failed in all three workflows, where the push of 2026-12-05 (d3760bb) was green. No
file of `scripts/` changed between them. The push of 2026-12-26 (b360eaf) failed at the same places and at one more
(section 3). CI installs the libraries' newest releases, and each of the three certain causes came with such a release.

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
  `cut_reason()` then says `step` where it said `slow`. The `ok` is from the number of words, not from the reason: a cut
  text under 40 words is an `error`, and 42 s of the trickle bring more.
- A probe on Windows, the same options, a chunk a second, 30 s in all: 0.17.0 ended at 10.0 s ("Operation too slow"),
  0.17.1 at 30.0 s ("Operation timed out"), the betas 0.17.2b1 and 0.18.0b1 at 30.0 s too. A coming release is
  unlikely to bring the floor back by itself.
- A server that goes silent is still cut. Python 3.9 gets curl_cffi 0.13.0, and `--setup` 0.17.0: both are unhurt.
- **The mend**: a floor measured in the reading loop (a trickle yields chunks, so the loop gets control; silence stays
  libcurl's to cut), reported as `slow`, off for `--download`. With it a line of `CHANGELOG.md`, and a test that holds
  on 0.17.0 and on 0.17.1. Only then can the pin of `--setup` move past 0.17.0.

## 2. A test patches a name that is gone: a fault of the test, certain

`tests/fixes.py` reads `curl_cffi.requests.session.ThreadPoolExecutor` to force a race of the transfer's thread.
0.17.1 has no thread pool, so the suite ends with an `AttributeError` in the same four jobs, and three checks after it
did not run there: the two on that race and the one that follows them. They ran green elsewhere on older versions,
never on 0.17.1. The mend is in `tests/fixes.py` alone: force the race only where the name exists (without the pool it
cannot happen), and keep the other checks.

## 3. PyMuPDF 2.3 refuses an SVG with a broken picture in it: a change of the library, certain

- The checks: `tests/formats.py`, "the MCP server makes an SVG with a broken picture a PNG ..." and "the MCP server
  empties MuPDF's warnings store after each render ...". Red since 2026-12-26 in every offline job on Python 3.12
  (Linux, Windows, macOS, the GBK Linux); Python 3.9 gets an older PyMuPDF and is green.
- PyMuPDF 2.3 came out on PyPI on 2026-12-18, for Python 3.11 and later. Up to 2.2 an SVG that holds a JPEG or a PNG cut
  short was opened, the broken picture left out and MuPDF's words kept in its store. 2.3 raises `FileDataError: cannot
  open broken document` for the whole SVG and keeps no word. A sound SVG renders in both, and so does one with a picture
  that MuPDF leaves out unread: a WebP, an outer address, an SVG inside.
- Tried on the code before the documents' move (74c2bb9) and after it: both give a picture on 2.2, and "the SVG did not
  render (FileDataError)" on 2.3.
- Whom it touches: `mcp_server.inline_image()` alone, so a call over MCP with `inline_images`, for whoever has PyMuPDF
  from pip on Python 3.11 or later. The answer says that the SVG did not render. `--setup` brings 1.28.2.
- **The mend**: the test takes a picture that both versions leave out with a word (a WebP, an outer address), and gets a
  case for the refusal: the reason is said, stdout stays empty. To decide then: whether the server tries such an SVG
  again without its pictures. Look at it before the pin of `--setup` moves to 2.3.

## 4. One red of `browser_live` on the zh-TW Windows: cause unknown

- The check: "a page that leaves (--screenshots) while its DOM is taken: the answer names the address asked,
  /moved-away finds no copy". Its detail has the right final address, no copy, and no `content.source`: the first read
  seems to have given no browser text at all. The check prints neither status nor chain, so the logs cannot say why.
- It ran under curl_cffi 0.17.0, so it is neither of the two above. It passed in the same run on Linux, Windows, macOS
  and zh-CN, and on zh-TW in the runs of 2026-12-05 and 2026-12-26, on the same code. Most likely the runner's load; a
  race in how the skill handles a page that navigates during screenshots is not ruled out.
- What would settle it: print the first read's status, `chain.tried` and `signals` in the check's detail, then run the
  job more than once.

## 5. Jobs that got no runner

On 2026-12-10 `setup (macos-15-arm64)` and `user install (macos, main)`: both green on 2026-12-26. On 2026-12-26
`offline (macos)` and `setup (macos-26-arm64)`: started again, the first is red from the causes 1 to 3 alone, the second
green.

On 2026-12-27, the run of 9354d72 (no code of the skill changed): all eight macOS jobs, the Intel one among them.

## 6. The OCR languages did not all download

- 2026-12-27, `setup (linux-arm64)` alone: `--setup` left out seven of the language packs, its second try three
  (`language data not downloaded: eng, jpn, chi_sim_vert`), the other Linux jobs got them all. So it is the network of
  that machine, or a limit of the server the packs come from, not our change. The red checks of `images` and `fixes`
  there followed from it: started again the same evening, the whole job is green.
- Ours in it: the line under `not done:` names no fix, and the job calls that a failure of its own ("named without a
  fix"). To run `--setup` again gets the rest: the line should say so.
