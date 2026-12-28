# slow-server-cut: the brief

One worker is in charge of the whole piece: it makes the change, has it reviewed and reports once.

## What it is for

CI has been red since 2026-12-10 from new releases of two libraries, and whoever has them from pip gets a worse read: a
server that sends a little every second holds it for 42 s and not 11, and its partial text is called `ok`. The next
version, 0.5.5, waits for this work alone.

## What to do

The causes and the probes are in `causes.md`, beside this file; the sections below are its. Each point is a commit of
its own, and a fault of the skill gets a check that fails without the mend.

1. **The speed floor** (section 1). A floor of the skill's own where a body is read: a server below 1 KB/s for 10 s in a
   row is cut as `slow`, whatever the client's library does.
2. **The race in `tests/fixes.py`** (section 2). It is forced only where the name exists; the three checks run on both
   releases.
3. **PyMuPDF 2.3** (section 3). The test first. Then count: each SVG of the saved pages, the files and those inside the
   pages, through `mcp_server.inline_image()` on 2.2 and on 2.3. If 2.3 loses none that 2.2 drew, nothing more is done.
   If it loses any, the server tries once more without the pictures that stop it, and the answer says they are left out.
4. **The red of `browser_live` with no known cause** (section 4). The check prints the first read's status,
   `chain.tried` and `signals`. The cause is not looked for here.
5. **OCR languages that did not all come** (section 6). The line under `not done:` says that `--setup` run again gets
   the rest, so that `tools/ci_install.py` does not count it as a failure without a fix.

## What is decided

- The numbers stay (`HTTP_LOW_SPEED`), and so does what a cut answers with curl_cffi 0.17.0: `slow`, the status `error`,
  what came is kept. `--download` has no floor.
- libcurl's own options stay beside the new floor: they end a silent server, where the loop gets no turn.
- The floor is written once, for every loop that reads a body. The loop of `_fetch_urllib()` has the same gap, for a
  trickle never meets its 10 s of silence, so it takes the floor too. The `curl` program has its own. Nothing else of
  the roadmap's `one-page-fetch` is touched.
- No pin of `--setup` moves, and CI goes on installing the newest releases.

**Ask first** if a server that curl_cffi 0.17.0 does not cut would be answered otherwise (the trickle through urllib is
decided above); if the mend needs a new setting, or changes what `--download` lifts; if a cause turns out to be another
than `causes.md` says.

## Where it is easy to go wrong

- libcurl counts bytes on the wire, the loop sees them decoded: choose, and write the reason beside the code.
- The time the loop itself holds a chunk (a slow disk) is not the server's.
- A floor that is too eager cuts a good page. Compare the old code on curl_cffi 0.17.0 with the new on both releases,
  and put the table into the report (when each ended, how, with which status): a trickle; silence after a first part;
  bursts with pauses shorter than 10 s; a steady 2 KB/s; a slow start and then a fast rest; a small whole body that
  takes longer than 10 s. The same shapes through urllib.
- Times on this machine swing four to five times, and another project's suites run on it now and then. A timing check
  that fails is run again when `tools/weak/quiet.py` calls the machine quiet, before it is taken for a fault.

## How it is checked

- `timeouts`, `fixes` and `formats` on the old and the new release of each library (curl_cffi 0.17.0 and 0.17.1, PyMuPDF
  2.2 and 2.3), on Windows and under WSL, and under Python 3.9 on what pip gives it there.
- The other suites that the change touches, and the lint.
- One full pass under WSL in the shape of CI's offline job (`--ci`), on Python 3.12 or 3.13, with the newest release of
  everything that `tests.yml` installs. Nothing may be pushed before the release, so this pass stands for CI, which has
  to be green at the first push. A red that `causes.md` does not explain is traced to its cause; a small one is mended,
  any other is reported.
- The full passes on Windows and under Python 3.9 are made later, on the version's pinned tree: not here.
- The review: one agent on Opus, `high`, given this brief, `causes.md` and the diff. It reads the change and tries to
  break it with small probes of its own; it does not run again the suites that you have run.

## Constraints

- Nothing is pushed: no branch, no tag.
- The libraries go into venvs of your own, outside the repository, removed at the end. Neither the Python that has CI's
  engines nor the skill's environment is changed.
- A read by hand runs without the public readers' keys in its environment.

## Documents and the result

- In the commits of the change: `references/answer.md` (the bound of the HTTP step), the files of `docs/` that describe
  the clients and their bounds, and a line of `CHANGELOG.md` under Unreleased for what a user will notice.
- What of `causes.md` stays true and will be needed later, propose as lines for `docs/`: the item's folder goes when it
  is closed.
- The result is the commits on this worktree's branch. The report is your last message.
