# Setup: how `--setup` works inside, and how a read enters the environment

Read this before changing `--setup` (`scripts/envsetup.py`), the environment a read runs in (`scripts/ownenv.py`), or
what a read does at its start. Where each pin lives and how a pin moves is in `docs/pins.md`; what a user and an
agent are told of `--setup` (the folders, the sizes, the platform floors, the mirrors) is in `references/engines.md`
and `README.md`; what CI's real install runs is in `docs/ci.md`.

## The folder

`ownenv.home()` is `READ_PAGE_HOME`, else `default_home()`: `.read-page` in the home folder on Windows,
`~/Library/Application Support/read-page` on macOS, `$XDG_DATA_HOME` or `~/.local/share/read-page` on Linux.

- **Which folder `--setup` takes as its own** (`foreign_home`): one that is not there yet, is empty, or holds one of its
  marks (`SETUP_MARKS`: `setup.json`, `setup.state`, `setup.lock`, `setup-detail.log`), and never a drive's root or the
  home folder itself. Any other is refused, named, with an empty folder or the default proposed, before anything in it
  is touched. The end of a `--setup` deletes in its folder what it no longer uses (the environments, Pythons and
  Nodes of before), and a home folder's `envs/`, `node/` and `python/` were once taken for its own and deleted.
- **At most 120 characters on Windows** (`WIN_HOME_MAX`). Windows refuses a DLL that carries a manifest - every `.pyd`,
  curl_cffi's and tesserocr's libraries - by a path over 250 (`WIN_DLL_PATH_MAX`; WinError 206, measured). The
  environment's deepest, curl_cffi's libcurl-impersonate, lies 116 inside the folder (`ENV_DLL_DEPTH`), and 14 are
  left for pins that move it (`DLL_DEPTH_MARGIN`). `--setup` refuses a longer folder before it makes or fetches
  anything, and says how long it is. No 8.3 short name stands in for it: a volume may make none, and every launcher
  would have to name the home the same short way.
- **Not AppData on Windows.** A packaged app (MSIX; Claude's desktop app is one) gets a private copy of whatever its
  processes write there, so an environment an agent built inside such an app did not exist for a terminal or for the
  next agent ("not set up" in that agent's shell, every read in the machine's Python), and its files were slow to
  reach (a stat 372 us against 49 in the home folder).

## What stands in the skill's folder, and what is installed

- **What a user installs is the skill alone** (`main`), and a read writes nothing into its folder: some harnesses list
  every file of a skill's folder to the agent at each load. A development copy had 483 files, `main` about 30.
  Compiled Python goes to the environment or the temp folder for the same reason.
- **Few files is the aim, and no module is merged for it.** No agent in 44 sessions called anything but
  `readpage.py`, and one file in place of the engine's modules would save some 500 tokens of a listing.
- **Better that no package is shipped inside the skill**: what is needed is added to `--setup`, and a compromise may be
  weighed case by case. `--setup` fetches each package from its own source under its own licence (html2text is
  GPL-3.0+, PyMuPDF and pymupdf4llm AGPL-3.0). Shipped inside, they would make the project their distributor, need a
  wheel for every OS, CPU and Python, about 0.5 GB in all, and wait for the project's releases with their security
  fixes.

Both - one large file or modules, and what may be shipped inside - are to be thought over anew: `ROADMAP.md`,
skill-folder.

## What it installs, in order

1. **uv** (`UV_VERSION`) from PyPI, its wheel's SHA256 pinned for every platform (`UV_WHEEL_SHA256`). Where it does not
   download, the uv on `PATH` is used and named as a problem, with its version. pip, used only when pypi.org gives no
   uv, runs `--isolated` with uv's index.
2. **CPython** (`PYTHON_VERSION`) from python-build-standalone, through uv (`--no-bin --no-registry`: nothing outside
   the folder). Where it does not download, this machine's own Python, 3.11 or newer, is the base, and the report
   says so.
3. **A venv** `envs/py<version>-<lock hash>` with the packages of `scripts/setup-lock.txt`, each file pinned by SHA256
   (`tools/setup_lock.py` writes the lock with `--generate-hashes`):
   - The whole set goes in one `uv pip install -r` of the lock, under `--require-hashes`, which refuses a package the
     lock does not name. Measured with uv 0.13.9: an index that served the lock's own wheel with a PEP 658 metadata
     file naming one more package got that one installed, unhashed, without the flag.
   - The flags are on the command line, so no `verify-hashes = false` in a settings file turns any of it off. Wheels
     only: a package with no wheel for the machine is left out and named.
   - Where the whole install fails, the top packages (`TOP`) go one at a time, each as `name==<its pin>` with `-c` the
     lock, under the same flag (Platform floors, below).
   - **yt-dlp** is not pinned, for sites change under it from week to week: the newest release that has been out three
     days by pypi.org's dates
     (`docs/pins.md`). yt-dlp and what it brings in beyond the lock go in by exact versions with `--require-hashes`
     too, pypi.org's digests for those and the lock's for the rest. Where pypi.org does not answer: `--verify-hashes`,
     so the lock's packages in its tree keep their hashes and yt-dlp, which floats, is not refused for having none.
4. **Node**: the one Playwright's wheel carries in its driver (at least 22.9, as npm 11 asks: `NODE_FLOOR`), with npm
   (`NPM_VERSION`) from the registry's tarball, held to the SHA512 pinned in `NPM_INTEGRITY` (the value the registry
   publishes; an https `npm_config_registry` serves it, the hash decides). Nothing of nodejs.org is downloaded, which
   saves 33-53 MB of download and 90-180 MB on disk: nodejs.org's archive is 36.0, 55.6, 55.4 and 50.6 MB against
   npm's tarball of 2.9, and its Node and npm take 102, 192, 189 and 188 MB on disk against npm's 11.7 - nothing at
   all once defuddle is installed. Playwright's Node lags nodejs.org's own, so a Node security release comes with a
   move of the Playwright pin. nodejs.org's Node, the fallback below, is also the way back if a security fix that
   matters to what this Node runs (defuddle on fetched HTML, yt-dlp's solver) is ever months late.
   - Where there is no such Node (musl has no Playwright wheel; a wheel may lack its driver): Node (`NODE_VERSION`)
     from nodejs.org, checked against its archive's SHA256 (`NODE_SHA256`). A mirror (`NODEJS_ORG_MIRROR`) serves the
     archive, never its checksum.
   - Else `nodejs-wheel-binaries` (`NODE_WHEEL`) from PyPI, for networks that reach PyPI alone and for musl, its
     wheels pinned in `NODE_WHEEL_SHA256` and installed with `--require-hashes`.
5. **defuddle** (`DEFUDDLE_VERSION`) through that npm, by `npm ci` of `scripts/defuddle-lock.json`: npm's own lock of
   defuddle and its packages, written by `tools/setup_lock.py --npm` as npm resolves them as of one fixed instant
   (`DEFUDDLE_BEFORE`). Every tarball is held to the SHA512 the lock names, whatever registry serves it.
   - `--ignore-scripts --include=optional`. After it the tree is checked against the lock: npm leaves out an optional
     package whose tarball does not match - linkedom, which defuddle's Node entry needs, is one - and says nothing.
   - The files go where `npm install -g` put them: `node_modules` of the npm folder on Windows, `lib/node_modules`
     elsewhere, the command in its `node_modules/.bin`, which `setup.json` names as `npm_bin`.
   - Measured: 2.6-3.2 s from an empty cache, against the global install's 3.5-3.7, the same 27 versions.
6. **Playwright's `chromium-headless-shell`** (`BROWSER`), with `PLAYWRIGHT_BROWSERS_PATH` the folder's `browsers`. It
   is installed even where Chrome or Edge is on the machine, 120 MB: the same engine on every machine, and a headless
   shell renders a text sooner than a full Chrome (`docs/fetching.md`, Which browser).
7. **The OCR packs** of tessdata_fast 4.1.0 (`TESSDATA_URL`): the default packs (`ownenv.OCR_DEFAULT_PACKS`, 53.7 MB
   with `osd`; which, and why, is in `docs/ocr.md`), the packs of the user's own languages and `osd`, plus what
   `--setup --ocr-langs` names, kept in `setup.json` as `ocr_named` for the next run (`READ_PAGE_OCR_LANGS` set for the
   `--setup` is the same). Every pack of the release - 125, 339 MB - is pinned by SHA256 in
   `scripts/tessdata-lock.txt` (`tools/setup_lock.py --tessdata`) and held to it whoever serves it.
8. **A check of every engine** on a sample: the imports, defuddle on a page, the browser on a page, OCR of a rendered
   line. Only the check's engines answer side by side; the steps before it run one after another.

No pandoc and no markitdown: the skill's own readers read EPUB, ODT, ODS, ODP and RTF (`docs/documents.md`).

**Why tessdata_fast.** tessdata_fast against tessdata_best and the standard tessdata, through tesserocr, on 60 readings
of English, Russian and mixed text in three fonts and two sizes, clean and as a poor scan: clean CER 0.19 / 0.48 /
1.71 %, poor 39.6 % all three, 0.21 / 0.61 / 0.45 s a picture, eng+rus 8 / 31 / 43 MB. On the figures of an agent
post, fast found as many words at confidence 80 or more (Figure 1: 55 / 50 / 48, 14 / 14 / 15 of its 16 labels) in a
third of best's time.

## What is fetched, and how it is checked

| What | Checked by |
|---|---|
| the Python packages | the SHA256 of each file in the lock, and the set by the lock (`--require-hashes`) |
| uv's wheel | `UV_WHEEL_SHA256` |
| Node's archive, PyPI's Node wheel (the fallbacks) | `NODE_SHA256`, `NODE_WHEEL_SHA256` |
| npm's tarball | its pinned SHA512, `NPM_INTEGRITY` |
| defuddle's packages | the SHA512 of each in its lock (`npm ci`) |
| every OCR pack | its SHA256 in `tessdata-lock.txt`; `READ_PAGE_TESSDATA_URL` (an https folder or template) may serve them, the pins decide |
| the skill's Python | the SHA256 the pinned uv carries for each build |
| Playwright's browser | TLS and its Content-Length only: Playwright's design has no hash anywhere in its download |
| yt-dlp and the packages it brings in beyond the lock (`yt-dlp-ejs`, `brotli`, `mutagen`, `pycryptodomex`, `websockets` today) | not pinned: the SHA256 pypi.org publishes for each file, from an https source; where pypi.org does not answer, TLS alone, the index's dates deciding |

**Certificates.** urllib trusts the machine's certificate store, and uv and Node are told to (`UV_SYSTEM_CERTS=1`,
`NODE_USE_SYSTEM_CA=1`, as uv 0.13.9's and Node 24's own help name them; 153 system roots beside Node's 118 bundled
ones on the measuring machine) unless the user set them, so a proxy that inspects TLS with its root in the OS store
works for every download. A step that fails on a certificate says so once.

## Where the installers fetch from

Where the installers fetch from can be redirected - by variables, a `uv.toml`, a `UV_CONFIG_FILE`, an `.npmrc`, a
`pip.conf` - and the setup names each such setting at the top of its log, with its value, and keeps the lines in
`setup.json` for the report.

- **Redaction.** An address shows as its scheme, host and port alone (`envsetup.redact`): nothing of a user, a password
  (an `@` or a `/` in it too), a token in the path (Gemfury, Cloudsmith) or the query (`?apikey=`). That holds in every
  line of the log, a step's note and an installer's last words included, and in the report, which redacts an older
  `setup.json`'s lines as well. `setup-detail.log`, where the installers' whole output goes, keeps none of it either
  (`envsetup.redact_log`): every address as above, a setting's or a header's secret (npm's `_authToken=`, an
  `Authorization:`), a proxy's `user:password@` written with no scheme. Playwright prints its download host whole
  before every download, uv a token in an index's path when a fetch fails, and the setup's own lines send the agent to
  that log.
- **No source in plain `http://`** (`refuse_plain_http`): an index (uv's variables, `PIP_INDEX_URL`, pip's `index-url` -
  pip's own `trusted-host` is no licence here), an entry of a list (`UV_EXTRA_INDEX_URL`, `UV_INDEX`, `UV_FIND_LINKS`),
  the skill's Python's mirror or list (`UV_PYTHON_INSTALL_MIRROR`, `UV_PYTHON_DOWNLOADS_JSON_URL`, which holds the hashes
  uv checks the Python against), the browser's host (Playwright's variables and npm's forms of them), npm's registry
  (the environment's or an `.npmrc`'s, a scope's too: registry.npmjs.org is given in its place), Node's and the OCR
  data's mirrors. A `UV_CONFIG_FILE` that names one is not read. The parts no hash protects - yt-dlp and what floats
  with it, the browser - were exactly what such a source served, to anyone on the network path. A loopback address
  stays usable; `READ_PAGE_ALLOW_HTTP=<host>` (one setting, hosts by commas) lets a company's intranet mirror through,
  and every line that uses it says it goes in plain http.
- **uv's own settings files are not read**: uv runs with `UV_NO_CONFIG=1` unless the user set it. uv looks for a
  `uv.toml` (or a `pyproject.toml` with `[tool.uv]`) in the working folder's parents and in the user's and the system's
  configuration folders, and, measured with uv 0.13.9, a `uv.toml` in a parent of the folder sent the install to the
  index it named: what is installed would depend on where the folder is, and on files nobody told about it.
  `UV_NO_CONFIG=1` ignores all of them (user-level too) and still honours the environment's variables
  (`UV_DEFAULT_INDEX`, `UV_EXTRA_INDEX_URL`, ...) and an explicit `UV_CONFIG_FILE` (also measured), so a company's
  mirror is one variable. A `uv.toml` that names an index is listed as not read, with that advice, and a failed
  `pypi.org` check names it as the likely cause (and an http index left out, with the setting that would let it
  through). A `UV_CONFIG_FILE`'s keys are named like a `uv.toml`'s.
- **pip's own configuration is the exception.** Its `index-url` - the user's and the system's `pip.ini` or `pip.conf`,
  or `PIP_CONFIG_FILE`, in pip's own order: the system's file, the user's two unless `PIP_CONFIG_FILE` names one, then
  that one, and `[install]` over `[global]` whatever file holds it; `os.devnull` for none - becomes `UV_DEFAULT_INDEX`
  when no variable names an index, because that is where a user in mainland China or behind a company keeps the
  mirror, and uv does not look there. `PIP_INDEX_URL` does the same. The log names the file.
- **Settings that would lower the checks.** `UV_NO_VERIFY_HASHES` would switch off the lock's hash check: it is not
  passed on (`NOT_PASSED_ON`). A link mode of `symlink` (the variable, a `UV_CONFIG_FILE`'s, a `uv.toml` uv reads) is
  replaced by `hardlink`: the environment's files would be links into uv's cache, which the setup cleans - measured,
  the cleaning after a check that passed removed 7 962 of them. `NODE_TLS_REJECT_UNAUTHORIZED=0` and the like are
  named, not undone.

## The run: detached, its state, a follower

- **Detached.** The work runs detached (its parent, a launcher, is gone at once), so a harness that kills a long
  command does not kill it. Its own output goes to the end of `setup-detail.log`, on Windows by a handle that can only
  append. The command shows its progress for 100 s (`FOLLOW_SECONDS`; in a terminal, to the end), then says it goes on
  in the background.
- **A second `--setup` follows the one at work**: a run that is not done, whose process is alive and whose `setup.lock`
  is held; nothing else counts as one. The work's state keeps what it was asked (`asked`: the packs `--ocr-langs`
  named, its copy's pins), and a follower asked otherwise says what that run will not do and what to run once it
  ends, and exits 1.
- **The state file.** The command follows the work's `setup.state`, which the work replaces whole (a temp file, then a
  rename). A read that finds nothing is no news - on Windows one made while the file is replaced cannot open it - so
  what was seen last stands: only a run never seen within 20 s is one that did not start, and where the work's lock
  is let go, or a run holds it as the command starts, the state is read again till a read finds it. A reader that
  keeps the file open stops the rename (WinError 5) and not a write in place: past 2 s of tries the work writes its
  state in place.
- **A harness's job.** Where a Windows job around the command kills on close and lets nothing leave (a harness that
  runs each command in one), the work would end with the command: `--setup` then says so and follows it to its end.
  That is asked of a small child that has broken away (the job it lands in is the first that lets nothing leave), not
  read from the job the process is in: a venv's `python.exe` runs its interpreter in a job of its own, nested in the
  harness's, and hides it. The launcher's exit code `LAUNCH_ATTACHED` carries the answer back.
- **yt-dlp's own update** has a lock of its own (`ytdlp.lock`); a `--setup` waits for it, up to five minutes, and
  holds it for its run.

## The environment: built, kept, cleaned

- **One per pin set.** Each run builds the venv for the skill's pins - a new folder when they change, from uv's cache
  (7 s on the measuring machine) - copies into it the lock it was built from (`ENV_LOCK`, the yt-dlp updater's
  constraints), and switches `setup.json` to it at the end. It keeps the previous one for reads still in flight and
  deletes older ones, but one a process still runs from (an MCP server started under it: `/proc` on Linux, `ps` on
  macOS, a program that cannot be opened for writing on Windows) or one it cannot tell about. An environment whose
  files are links into uv's cache (a run with `UV_LINK_MODE=symlink` before such a link mode was refused) is built
  anew.
- **Inside the folder** besides the engines: `cache/node-compile` (npm's compiled modules, `NODE_COMPILE_CACHE`),
  `cache/pycache` (the skill's Python bytecode while a read runs in the environment; `sys.pycache_prefix`),
  `cache/yt-dlp` (the environment's yt-dlp is given `--cache-dir`) and `cache/uv`. uv's cache holds every wheel the
  environment was built from, hard-linked into it, so it costs the disk what its files have no other name for; the
  closing line and the report give both numbers. On macOS uv is run with `UV_LINK_MODE=hardlink`: its default there
  is a clone, which a runner's free space showed costing what the cache holds.
- **Cleaning uv's cache.** Plain `uv cache prune` removes nothing of what an update leaves (measured with uv 0.13.9:
  the wheels of a deleted environment stay reachable, "No unused entries found"). So an update runs `uv cache clean`
  for the packages whose pin moved - before it installs the new ones, which a clean afterwards would take out too -,
  and a yt-dlp update does it for yt-dlp and yt-dlp-ejs. Where an older environment's lock was not kept, or more than
  150 MB of the cache is in no environment (`STALE_CACHE_BYTES`; a fresh install leaves 14-21 MB),
  `uv cache prune --ci` removes every wheel (527 MB to 15 MB measured; the environment keeps its files by their links,
  and the next update fetches what it needs again). What a plain prune does remove is uv's
  temporary folders: a run cut off while uv unpacked left `.tmp*` folders of half-unpacked wheels (124 MB measured),
  and the next `--setup` prunes where it finds one older than its own start.
- **Outside the folder**: the read cache (`read-page` in the temp folder) and, for a read that does not run in the
  environment, the skill's bytecode there.

## The home's rights

- **Windows, a home outside the profile** (`C:\read-page`) takes the ACL of its parent, and `C:\` lets every signed-in
  user modify what is made in it. `--setup` makes such a home its user's, SYSTEM's and the administrators' alone
  (`icacls`, inheritance off, every other account and group that may write taken out) where the folder is the skill's
  own - new, or holding nothing but what `--setup` keeps -, else says so with that command.
- **Who counts as another**: any account or group but those three (and CREATOR OWNER, whoever makes a file inside)
  that may write - a domain group, another local group, another user -, in the home's own rights and in its entries'
  (an icacls cut off while it carried the rights down leaves some with the old ones). A home on a volume that keeps no
  permissions (FAT, exFAT) is said with no command, for none works there.
- **Owners.** A home another account owns, or one that holds an entry of another's that `--setup` keeps, is refused
  before anything is touched, and once more after the icacls (an entry made while a new home still had `C:\`'s
  rights): an owner may always change its object's rights, whatever icacls made of them. SYSTEM and the
  administrators may own them (an elevated `--setup` makes its folders theirs), and OWNER RIGHTS - which Python 3.13's
  `mkdir(path, 0o700)` gives Full control - is then the user's own write.
- **Links.** A home, or an entry it keeps, that is a link (a junction, a symbolic link) is looked at as the link and as
  the folder it leads to, owners and rights both: Windows reads and changes a junction itself, never its folder, and
  the default home moved to another drive with `mklink /J` kept the Modify that drive's root gives every signed-in
  user. The home's folder and the links are made the user's alone (`icacls`, and `icacls /L` on a link); a folder an
  entry leads to is outside the home, and is named with its command; the line `--setup` says names the folder the link
  leads to. A home that is a link to a folder that is not there or does not answer (a share that is down, a server
  that is off - its target read from the link's own text where Windows cannot open it -, a drive not plugged in) is
  said, nothing touched (`link_gone`).
- **What is not looked at.** A home under the profile is taken for the user's alone, by where it stands. The folders
  above the home are not looked at: one another account owns, or may delete what is in, would let it swap the home for
  its own (the profile and a drive's root let no one do that). Both wait in `ROADMAP.md`, other-machines.
- **POSIX.** A home that belongs to another user is refused before anything is touched, and one that group or others
  may write in is made 0700, and said (`others_home`, `secure_home_posix`); the environment's bytecode folder in it is
  refused for that very reason. On macOS an ACL entry that lets others write, which the mode leaves in place, is not
  looked at (`ROADMAP.md`, other-machines). On a POSIX mount with no Unix modes (WSL's `/mnt/c`, exFAT) every folder
  looks writable by all, so the home's mode is said there, not mended, and the environment's bytecode folder fails its
  check: the temp folder's is used then (reads had run with no bytecode, 0.25 s more each).

## Platform floors

The whole set installs with one `uv pip install -r` of the lock; where that fails (a package of it has no wheel for
the OS and CPU), the top packages go one at a time, and each that fails is named in `setup.json`'s `problems` with a
reason and a fix. uv's words tell a missing build ("has no wheels with a matching platform tag", "Wheels are required
for X because building from source is disabled") from any other failure, which is said as it was. The fix of a missing
engine that is a program (OCR, PDF text) is the machine's own package (`ownenv.system_install`: winget, brew, or apt,
apk, dnf, zypper, pacman by `/etc/os-release`, with no `sudo` for root); for the others it is the plain "none here",
and what still reads. A bare Linux's missing system libraries of Chromium are named by `playwright install-deps
--dry-run`. What each platform lacks is in `references/engines.md`; CI's real install asserts it on every runner
(`docs/ci.md`).

## A read's start

- **The hop into the environment** (`ownenv.use`). `readpage.py` and `mcp_server.py` check `setup.json` before their
  other imports. Outside the environment the run goes on under its Python: `exec` on POSIX; on Windows a child with
  the same arguments on the same console, the first process itself in a job that dies with it before the child
  starts (so everything the read starts is born inside it, nested inside a harness's job where there is one), its exit
  code passed on. Inside it the venv's `Scripts` or `bin`, Node and the npm prefix come first on `PATH`, with
  `PLAYWRIGHT_BROWSERS_PATH` and `READ_PAGE_TESSDATA` set. The environment is the skill's own Python, entered by
  running again under it. Not a venv of the caller's Python: the pinned engines need 3.11 or newer, and a venv dies
  with its base. Not its packages put on `sys.path`: the caller's packages and the modules already imported would mix
  with them.
- **Measured on Windows**, the environment in the home folder: `--version` 0.18 s in the machine's Python, 0.24 s in the
  environment's, 0.34 s through the hop; 0.29 and 0.40 s while the environment was under AppData, inside a packaged
  app's private copy, where full reads of 8 local corpus pages were p50 1.38 -> 1.49 s.
- **A broken environment.** `READ_PAGE_SKIP=env` keeps a run in the Python it was started with; an environment whose
  Python is gone is skipped, with the reason in `--caps`. A Python that is there, starts and fails (an antivirus
  quarantined a DLL it needs, a damaged standard library) is found out by a start-up handshake: the parent makes a file
  (a name of its own, made new: one by the pid alone, in a shared `/tmp`, could be another user's made in advance), the
  child removes it as its first act, and a child that ends with the file still there never reached the read. The read
  then runs in the machine's Python, the answer has an `environment:` line (`signals.env_failed`), and `--caps` says
  why. On POSIX, where `exec` leaves nothing to fall back from, the first run of each build is a child
  (`setup.started` in the folder holds the build once one has started); after it `exec` is kept, and only that first
  start is guarded.
- **What this machine has** (`caps()`) costs about 0.3 s on Windows (every tool name against every `PATH` folder and
  `PATHEXT` ending), so it is kept for an hour (`CAPS_TTL`) in `caps.json` in the cache, and asked again the moment
  `PATH`, a `PATH` folder, site-packages, the Python or the tessdata folder changes; the setup's report and `--caps`
  always ask fresh. A kept answer costs 0.3 s instead of 0.6.
- **Start-up is cheap otherwise.** A tool's path is looked up once per process (a Windows lookup walks every `PATH`
  folder with every `PATHEXT` ending; a read asked about 13 times). urllib's openers, and with them the system
  certificate store, load on first use. curl_cffi is imported without the markdownify, bs4 and readability it pulls in
  for a method the skill never calls. Nothing is kept warm between reads (`docs/fetching.md`); the MCP server keeps one
  spare `readpage.py`, its imports done, for the next call, and it serves one call and exits (`docs/mcp.md`).

## Measured: sizes and time

**What the first line announces** (`ownenv.SIZE_NOTE`) was measured by real installs on GitHub's runners with Node from
Playwright's wheel, as the bytes the network adapter received and the folder's size without uv's cache: Windows x64
359 MB and 0.9 GB, Linux x64 393 MB and 0.96 GB (arm64 370 MB, 0.92 GB), macOS arm64 348 MB and 0.82 GB, with
English's OCR pack alone; the fourteen packs and `osd` add 35 MB, the four vertical packs and `frk` 14.3 MB (53.7 MB
of OCR data in all, by the lock's sizes).

**The download by engine** (MB, Windows / Linux / macOS): the browser shell 120 / 120 / 99; the layout model's set
(pymupdf-layout 43, numpy 13, onnxruntime 11, sympy 6, networkx 2) 77 / 83; playwright 39 / 48 / 43; Python 22 / 36 /
26; pymupdf 20 / 26 / 24; tesserocr 23 / 6 / 4; uv 16; the rest under 8 each. Measured with the engines of that day, when
`--setup` also fetched pandoc (41 / 35 / 26) and nodejs.org's Node (38 / 58 / 53), which it no longer does. The layout
set's 77-83 MB is the price of keeping a PDF's tables on (`docs/documents.md`, A PDF's tables).

**One download at a time.** The steps run one after another; only the check's engines answer side by side. Branches
side by side were built and measured from nothing into fresh folders: 62 and 68 s against 68 and 65 one after another,
in WSL 83 against 79 - no gain, so not kept. The link is the limit: 9 MB/s, no faster with four downloads at once; of
the ~65 s, ~48 are downloads (430 MB) and ~18 the local work (unpacking Node and the browser, npm's small files, the
venv, the check), and the branches only shared the link - the engines took 59 s instead of 26 beside the browser's
download. Overlapping each step's local work with the next download is another design, measured on weak machines and
put off (`ROADMAP.md`, parked-ideas).
