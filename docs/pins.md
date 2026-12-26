# What is pinned, and the data that is generated

Read this before moving a version that `--setup` installs, and after changing the rules of the frame fold.

## `--setup`'s versions

Every version `--setup` installs is pinned, yt-dlp's apart, and a pin moves only after the suites ran green with it.

- `scripts/envsetup.py` pins uv, Python, Node, defuddle and tessdata.
- `tools/setup_lock.py` pins the Python packages. It writes `scripts/setup-lock.txt` with the SHA256 of every file:
  the versions stay what the lock has until `PINS` moves them. With `--npm` it writes `scripts/defuddle-lock.json`,
  npm's lock of defuddle's tree as of `DEFUDDLE_BEFORE`, after `DEFUDDLE_VERSION` moves. With `--tessdata` it wrote
  `scripts/tessdata-lock.txt`, every pack of the fixed release.
- uv's wheel, Node's archive and PyPI's Node wheel are pinned by SHA256 too (`UV_WHEEL_SHA256`, `NODE_SHA256`,
  `NODE_WHEEL_SHA256`). They move with `UV_VERSION`, `NODE_VERSION` and `NODE_WHEEL`, copied from PyPI's JSON and
  nodejs.org's `SHASUMS256.txt`. `tests/environment.py` compares every pin with its source when online.
- What one layout model process takes (`TABLES_PROC_RAM`, `TABLES_PROC_COMMIT` in readpage.py: a read counts from
  them how many it starts) was measured with the onnxruntime, pymupdf4llm and pymupdf-layout of the lock
  (`TABLES_PROC_MEASURED`; Linux's commit by a process's VmData, in a Linux environment of the lock's). When one of
  those pins moves, measure the figures again and move their versions: `tests/environment.py` fails until then.
- yt-dlp alone has no pinned version. Playwright's browser has one, by the Playwright pin, but no hash
  (`docs/setup.md`, What is fetched, and how it is checked). For yt-dlp `--setup` takes the newest release that has
  been out three days by pypi.org's dates, never older than the one installed; it and what it brings in beyond the
  lock are installed by exact versions held to pypi.org's SHA256 (`ytdlp_plans`). Where pypi.org does not answer, the
  index's dates decide: one `--exclude-newer` for the whole tree, and the lock's packages let through.
- No source of `--setup` is used in plain http (`READ_PAGE_ALLOW_HTTP` names an intranet host that may be).

## The frame fold

The fold that finds a page's fake frame line (`answer.frame_shadow`) is shipped as data, `scripts/framefold.txt`, so it
is the same on every Python. The file is made by `tools/frame_fold.py` alone, never edited by hand. After changing its
rules (`answer._frame_fold`, `_fold_rule`, `_LOOKALIKES`), or when a newer Python carries a newer Unicode, run
`tools/frame_fold.py` on the newest Python at hand and commit the file with the change. `tests/contract.py` fails while
the file is not made of the rules as they stand, and compares it whole on a Python of the file's Unicode (17.0: Python
3.15).
