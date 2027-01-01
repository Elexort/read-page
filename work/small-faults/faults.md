# Small faults and dead code

Met by a survey of the code at 74c2bb9; "ran" was shown by a small script, "read" is from the code alone. Cost S (a
few places and a test) unless said. A fault gets its failing test first. Those of the fetch's clients are in
`one-page-fetch`, of `--download` in `download-limits`, of the tests in `tests-architecture`; MCP's differences from
the command line and the wait for a page that is being read are `mcp-one-answer`.

## Faults

- **Programs started by a read may outlive it** (POSIX; Windows without the skill's environment): `main()` ends the
  workers, the models and the browsers, but nobody goes over `_CHILDREN`, the children of `run()` in a thread that was
  left (ran on `run()`). A child of a read is to end with it. The mend: end what is left in `_CHILDREN` there, and in
  `run()` on any exception.
- **A timeout of `--setup` ends one process, not its tree**: a hung installer holds it (`Work.sh()`, `_bg_run()`; ran
  on `subprocess.run`). Best with the shared helpers of `skill-folder`.
- **On Windows a memory limit set by a sandbox is never seen inside the environment**, for every read there has a job
  of its own (`hostmem.py`; its comment tells it as a rare case): too many table processes
  start (ran). The mend: take the figure before the hop into the environment. M.
- **`manifest.json`** is written in place (`write_manifest()`), and one read while it is written counts as "no saved
  copy" (read); MCP rewrites it without the lock (`remember_view()`). The mend: written whole or not at all
  (`replace_file()`), by one function, under the lock `store_final()` takes.
- **MCP's `read` on a page's folder that is gone** (a page is kept for a day) answers only "dir is not a directory" (ran),
  and a weak model may stop there. It is to say that the page was cleaned away and is read again by its address,
  with `read_url`.
- **A Playwright that is installed but cannot be imported** (a broken install) ends the browser's step with "cannot import
  playwright.sync_api" (ran): `_render()` does not go on to Chrome's `--dump-dom`, which it takes where no library is
  installed. The same in 0.5.4. The mend: on a failed import the next library, then `--dump-dom`.
- **A page that leaves for a server that keeps silent before its DOM is taken** loses the text it had drawn, and the read is `empty` (ran, 2027-01-01): Chrome
  answers no call about a page on its way to another, so the settle rule's probe in `grab()` hangs. None of 604 renders of real pages did it. A way: note the
  main frame's navigation that has no answer yet, do not probe while there is one, and at the bound end it (`Page.stopLoading` by CDP answers even then) and
  take the DOM. Not at once: the page may be on its way to the file that was asked for. With `--screenshots` the text is kept since that day.
- **One odd tag name** (`<ſcript>`) loses a whole EPUB: `docreaders._RAW_START` ignores case outside ASCII (`(?i)`
  where `readpage.py` has `(?ai)`; ran).
- **A subtitle line of digits alone** drops the rest of its cue in `vtt_to_text()` (ran). `subtitles.py`'s reader does
  not.
- **Three settings do not do what they say** (ran): `READ_PAGE_OCR_LANGS=eng,rus` is one language "eng,rus" (`--setup`
  too) while the flag takes commas, and an empty one turns the machine's own languages off: three places ask whether it
  is in the environment, and `OCR_LANGS` is read when the module loads; one function for all of them;
  `READ_PAGE_TRACE=0` switches the trace on; `READ_PAGE_SKIP="browser, glue"` leaves glue on (`screens.py` does not
  strip). An unknown name in `READ_PAGE_SKIP` is passed over without a word.
- **The proxy**: curl and curl_cffi see variables only, urllib and yt-dlp the system's settings too, the browser both,
  and `--setup` copies the settings into variables (`net_env()`). So on a machine whose proxy is only in Windows'
  settings `--setup` works and a page does not load (read). The mend: set the proxy for curl and curl_cffi from the
  system's settings, but not by that copy as it is: Python reads Windows' list of addresses to leave out only while no
  variable is set, so internal pages would go to the company's proxy. The list has to be carried over (`NO_PROXY`), or
  internal hosts left without a proxy. A test with an internal page and a proxy in the registry. M. The look for a PAC
  script is written twice (`system_proxy()`, `windows_auto_proxy()`): one, in `ownenv.py`.
- **Steps the clock's log misses**, though `scripts/budget.py`'s docstring says that every step is recorded:
  `text_browser()`, `ocr_picture()`, `tesseract_langs()`.
- **A page over 3 MB with its scripts and under it without them** (a news site's front page) goes through the
  extractors, but no tab, section or select is marked and the site's chrome stays: `tabs.MAX_HTML` counts scripts and
  styles, `is_huge()` does not (read).
- **Exceptions passed over in silence**: 53 of 128 `except Exception` in `readpage.py` leave no line in the debug log,
  nor do any in `screens.py`, `siteapi.py`, `tabs.py`; README promises every one. As they are touched. The stderr of
  defuddle's worker and of the table model is thrown away.
- **Scratch files in the page's folder**: `_text_browser.html`, `_zipNN.*` stay there; loose files in the cache's
  `tmp/` and Chrome's profiles in the system's temp folder are never cleared after a kill (`prune_stages()` takes
  folders alone).
- **A Chinese Mac whose app gets no `LANG`** has the right guess for a page's encoding and none for the names in a
  ZIP: `docreaders.machine_cjk()` reads the variables itself, past `ownenv.system_languages()` (read).
- **A tag's attribute** is cut at an apostrophe (`Don't`), and `data-src` is taken for `src`: `_attr()` (6 users) and
  the patterns of `page_meta()` and `page_meta_image()`; 196 picture texts on 54 of the saved pages, 11 descriptions.
  Picture addresses change on a few pages: `tools/measure.py`.
- **The small mends of `work/engine-architecture/survey.md`, 6**, each with its answer there and no other item named:
  a child Python that hangs on an inherited stdin under an MCP server, an EPUB's pictures out of their order, JSON-LD
  read by three rules, constants and lists written twice. They wait for no plan.
- **Two defaults that hide an omission** (read): the table `quality` in `read()` counts an engine it does not name as
  `high`, and `render_pdf_pages()` has a 3 of its own where a scanned PDF relies on `OCR_MAX_PAGES`.
- **An extractor's process that did not start** is recorded in the clock's log as one that ran out of time
  (`in_child()`; read).
- **After an update that adds a name to `_caps_now()`** the kept `caps.json` hides it for up to an hour, for its key
  does not change with the code (`caps()`; read).
- **Cuts that the answer does not tell**, all rare (read, 2026-12-30): an EPUB's table over 20 000 rows, `--ocr` on a
  picture of several frames, subtitles over 16 MB, a body over 250 MB without a Content-Length, the markers of `tabs.py`
  past 3 MB of HTML. The contract in `README.md` says that a partial text is always told.
- **A browser that runs without its sandbox** (root on Linux, Docker) is told in the debug log alone: the setup report
  could say it (an idea of 2026-12-30).
- **`lynx` cuts the text into lines of 80 characters** where a machine has it and no extractor (ran, 2026-12-31): a paragraph
  is several lines, a long line of code or data is broken. `text_browser()` gives it no `-width=`, nor `w3m` a `-cols`; with
  1000 a paragraph of 620 characters came whole. `browser_live`, run so, has 8 checks red for it: they look for one line.
- **A space is lost before a link inside bold** (2026-12-31): "victim of[branch prediction]" in an answer of Stack Overflow
  (`stackoverflow.com/questions/11227809`), which `html2text` writes so. To be looked at again on the code of `page-text`.

Two doubts of an old review, neither measured: a sentence in brackets that starts with `next` and holds a colon may
blank the code line under it; defuddle may drop hidden prose that is no tab (`hidden-text`).

## Comments and docstrings that say something else than the code

| Place | Says | The code |
|---|---|---|
| `envsetup.py`, its last lines | prints "ownenv.py is run by readpage.py --setup" | the file is `envsetup.py` |
| `pdftables.split_rows()` | "Never the first row" | the first row too, `SPLIT_FIRST_ROW` |

## Left over from the mends of 2026-12-27

- A program that is a `.cmd` (defuddle, markitdown) is refused by `run_tool()` where an argument holds a `%`: such a
  page or file goes on without it. yt-dlp has its way round (`run_ytdlp()`).
- An older curl_cffi may give a host-only cookie its host as `Domain`; it then goes to subdomains too.
- After a long error of yt-dlp the advice for a video address that may carry a secret is cut before the flag it names.
- `chain.tried` does not say so when the browser's second look, without old cookies, ends on its error page.
- The links of an archive's copy that is read by its own address (`web.archive.org/web/20220605204008id_/https://www.apple.com/...`)
  lead to the archive's root: a relative one is joined to `web.archive.org`, not to the page the copy is of.
- `--file` with a full path is "ignored", though the row `files:` of the answer above prints that very path (one run of Haiku).
- Raised notes of two capital letters in a PDF (`4.8±0.03CD`, the groups of a Tukey test) stay flat; rare.
- No check for `file::` addresses over MCP, nor for a machine whose only curl is a `curl.cmd`.
- An installed Chrome asks Google for things of its own, some 14 requests at each start of ours; `--disable-background-networking` and flags like it leave 5 (measured
  on 2027-01-01). No gain of time was seen: it is a question of what a read sends out, not of speed.
- `tools/agents/sandbox.py` still forbids `--dir`, which is gone.

## Dead, or left over from 0.4

- **No caller** in `scripts/`, `tests/`, `tools/`: `image_ref_name()`, `defuddle_text()`, `_ocr_langs()`,
  `tabs._inner()`, a branch of `intl.browser_locale()`. Delete. `reset_dir()` with `ARTEFACTS` is dead too: ask the
  lead before it goes.
- **What 0.4 left**: `outline.tsv`, `parts/`, `cookies.jar`, `hosts/*/cookies.txt`, `drop_old_picture_stores()`.
  `BUILD` already keeps such folders out of the cache. Ask the lead before they go.
