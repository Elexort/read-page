# Setup: `--setup`, the environment a read runs in, and the pins

Read this before changing `--setup` (`scripts/envsetup.py`) or how a read enters the environment (`scripts/ownenv.py`),
before moving a version that `--setup` installs, and after changing the rules of the frame fold. What users and agents
are told of `--setup` is in `references/engines.md` and `README.md`; what CI's real install runs is in `docs/ci.md`.

## The parts

- `envsetup.setup()` is the command: it checks the folder, starts the work detached and follows it.
- `envsetup.Work.go()` runs `Work.STEPS` one after another; the last runs every engine (`envsetup.check()`) under the
  environment's Python. Reads go by `setup.json`, written after it.
- `ownenv.py` names the folder (`home()`) and puts a run into the environment.
- A folder is refused before anything in it is touched (`home_too_long`, `foreign_home`, `others_home`, `link_gone`),
  then made the user's alone where `--setup` can (`secure_home`, `secure_home_posix`). What
  is still open there: `ROADMAP.md`, other-machines.
- A new component: `docs/adding.md`, A component of `--setup`.

## What a change to `--setup` must keep

- Whatever it logs or reports goes through `redact()` or `redact_log()`: installers print tokens (Playwright its
  download host whole, uv a token in an index's path).
- No source is used in plain `http://`, for yt-dlp and the browser have no hash to check. A new download goes through
  `usable_source()`. A new variable that sends an installer elsewhere goes into `_SOURCE_VARS`, which the log names,
  and into `_ONE_SOURCE` or `_SOURCE_LISTS`, which drop a refused one.
- `--setup` deletes in its folder what it no longer uses. A new entry that it keeps there goes into `_OURS`.

## What stands in the skill's folder, and what is installed

No package is shipped inside the skill: `--setup` fetches each from its own source under its own licence (html2text is
GPL-3.0+, PyMuPDF and pymupdf4llm are AGPL-3.0). Shipped inside, they would make the project their distributor, need a
wheel for every OS, CPU and Python, and wait for the project's releases with their security fixes.

## A read's start

`readpage.py` and `mcp_server.py` call `ownenv.use()` before their other imports. With an environment the run goes on
under its Python: by `exec` on POSIX once that Python has been seen to start, else as a child, which on Windows is
inside a job of the read's own.

## The browser's sandbox in the report

Where the system says that it keeps the sandbox from our browser (`docs/fetching.md`, The browser), `sandbox_told()` starts
the browser on an empty page to see, and the report, which `--setup` ends with, has a line on it. Where it is off, the
report tells the user's ways, those that would help on that machine: an installed Chrome, an AppArmor profile for our
browser (`ownenv.sandbox_profile()`), a `CHROME_DEVEL_SANDBOX` to unset.
- They are the user's to decide on and to do, and the text says so to the agent, once more at the report's end where other
  lines may be run on the user's yes. It names neither the switch that takes the restriction off for the whole machine nor
  the browser's own that leaves the sandbox out: an agent does what it reads.
- The profile lies in the user's `/etc` under one name for good, `read-page-browser`: under another name an older one would
  stay beside it. So a second user of the machine who lays theirs takes the first one's away. Its path leaves the version
  open. It stays when the skill is removed, and goes by the command that the report gives with it:
  `sudo apparmor_parser -R /etc/apparmor.d/read-page-browser && sudo rm /etc/apparmor.d/read-page-browser`. No text of
  the skill for an agent has that command but the report where the profile is not there yet: it takes the sandbox away.

## Pins, and how one moves

Every version `--setup` installs is pinned, yt-dlp's apart, and a pin moves only after the suites ran green with it.

- uv, Python, Node, PyPI's Node wheel, npm, defuddle and tessdata: the constants at the head of `scripts/envsetup.py`,
  where the hashes of uv, Node and npm stand too. `UV_WHEEL_SHA256`, `NODE_SHA256` and `NODE_WHEEL_SHA256` move with
  their versions, copied from PyPI's JSON and nodejs.org's `SHASUMS256.txt`; `NPM_INTEGRITY` is the npm registry's
  `dist.integrity`. `tests/environment.py` compares them with their sources when online.
- The Python packages: move `PINS` of `tools/setup_lock.py`, then run it; it writes `scripts/setup-lock.txt`.
- After `DEFUDDLE_VERSION` moves, set `DEFUDDLE_BEFORE` past its publication and run `tools/setup_lock.py --npm`, which
  writes `scripts/defuddle-lock.json`. `--tessdata` writes `scripts/tessdata-lock.txt`.
- yt-dlp is not pinned, for sites change under it (`envsetup.ytdlp_update()`); Playwright's browser follows Playwright's
  pin. These two downloads have no hash in the skill.

What a moved pin can change beside itself:

- onnxruntime, pymupdf4llm, pymupdf-layout: measure `TABLES_PROC_RAM` and `TABLES_PROC_COMMIT` (`readpage.py`) again
  and move `TABLES_PROC_MEASURED`; `tests/environment.py` fails until then.
- Any pin: the depth of the environment's deepest DLL, `ENV_DLL_DEPTH`; `tests/environment.py` walks a real one.
- The versions, sizes and platform floors that are named: `README.md`, `references/engines.md`,
  `references/documents.md` (the language packs), `ownenv._size_note()` with `SIZE_ROUND` below it, and
  `ownenv.ocr_here()`. The MCP server takes `SIZE_ROUND`, and `tests/contract.py` holds SKILL.md to it. CI's real
  install asserts the floors.
- Playwright: the folders its browsers lie in. The user's AppArmor profile names them by a pattern
  (`ownenv.sandbox_profile()`: `chromium*/*/`, a program `chrome`, `chrome-headless-shell` or `headless_shell`), and a browser that moved out
  of it loses its sandbox on Ubuntu.
- The Node that runs defuddle and yt-dlp's JavaScript is the one in Playwright's wheel, which lags nodejs.org's: a Node
  security release comes with a move of the Playwright pin. Where that is months late, the way back is nodejs.org's Node
  (`NODE_VERSION`), today the fallback in `Work.node()`.
- PyMuPDF has had no build for Intel Macs since 2.0 (2026-10-19); 1.28.2, the pinned one, is the last that has. `--setup`
  installs ready builds alone, so past it an Intel Mac would lose what PyMuPDF does.
- PyMuPDF 2.3 opens no SVG that holds a JPEG or a PNG cut short, where 2.2 left the picture out. None of the 6 315
  SVGs of the saved pages is lost by it (2026-12-28).
- curl_cffi: run `timeouts`, `channel` and `fixes` on the new version first. How it streams a body changed in 0.17.1, a
  patch release, and with it what libcurl's bounds do (`docs/fetching.md`, HTTP).

## The frame fold

`scripts/framefold.txt` is made by `tools/frame_fold.py` alone, never edited by hand. Run it on the newest Python at
hand after changing the fold's rules (`answer._frame_fold`, `_fold_rule`, `_LOOKALIKES`, `_KEPT_CONTROLS`), or when a
newer Python carries a newer Unicode, and commit the file with the change. `tests/contract.py` fails while the file is
not made of the rules as they stand.
