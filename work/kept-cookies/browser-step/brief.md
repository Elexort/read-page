# The browser's step: which page goes to it, and how it is started

One piece, for all of it changes the same few places of `scripts/readpage.py`: `need_browser` and what stands beside it in
`read()`, `browser_step()`, `_render()`. You are in charge of it: you decide how it is built within the bounds below, start your
own reviewer, and report once.

## What it is for

A page that only a browser gets is read as well the second time as the first, more of the walled pages are read at all, and no
page that the browser has printed is lost.

## The parts

**A. The item `kept-cookies`**: `work/kept-cookies/next-page/brief.md`, the whole of it, decided by the developer. What it says of
asking first and of how it is judged stands.

**B. Faults, mended with it:**
1. A wall whose own text is over 400 characters never goes to the browser (`weak_http` in `read()`), though the comment above it
   says that every wall does. Reddit's gate is 548 bytes. A browser may pass it only where `challenge_step()` or the like would
   try one now; a 404, a 410 or a 5xx that is no wall stays as it is.
2. The branch without Playwright (`--dump-dom`): a page that Chrome has already printed is thrown away when Chrome does not
   exit in its time. What was printed whole (its `</html>` is there) is the page; what was cut is told as a part.
3. The advice that says `pip install patchright` names Playwright (`setup_rows()`, twice, and `gaps()`): `ROADMAP.md`,
   browser-driver, the first point. Its other points are not yours.
4. One more, described in the developer's private notes: `local/browser-step.md` of the base checkout. Read it first: it is the
   weightiest of the four. Until it is mended in a commit, nothing in the branch, `work/` or a test's name tells what it is.

**C. Waits for the developer's word; you will be told by a message.** Build so that each is a small change, do not make it:
1. The browser under the usual name of its own version of Chrome in place of "HeadlessChrome" (nothing else masked). Measured:
   of 42 walled pages the browser alone opened 2, under the usual name 10; the whole skill at home 10, then 14.
2. At a wall the browser is tried before a public reader's or the archive's copy is asked for; today, where the call allows them,
   they start at once.
If no word has come when A and B are done, report; it goes on from there later.

## Ask before doing it

What `next-page/brief.md` names, and besides: anything that makes an ordinary read (no wall) slower by more than 0.1 s; a second
start of the browser in one read where today there is one, beyond the one that `local/browser-step.md` allows.

## Where it is easy to go wrong

- The deadline: 55 s for a read, the browser's bound is sized for a weak laptop (`docs/deadline.md`). Each step more at a wall takes
  time from the readers and the archive after it: say in the report what a walled read takes at worst, before and after.
- Two ways of starting it (`docs/fetching.md`, The browser), three systems, a harness's own sandbox around us, root in a container,
  a machine with a browser of its own only, WebKit on a Mac: a rule holds for each or says for which not.
- Four reads run side by side over MCP; `_render()` runs in a thread of its own and its module state is shared.
- `tests/browser_live.py` is the only suite that starts a real browser against live pages; most others imitate it.

## How it is judged

- A: as its brief says.
- Walled pages: the 42 addresses of `local/firecrawl-research/walls/` (`final.py`, `walls.py` there run them; results stay in
  `local/`), the whole skill, old code and new, on one day: none opened before is lost. They are other people's sites: one run of
  each, no more.
- Ordinary pages: 40 saved or live ones with a browser's step, old and new: the same words, the same time within 0.1 s at the
  median.
- Checks on a local server for each rule and each case where it is easy to go wrong, in the suites where such reads are tried now;
  Windows and WSL. There is no Mac here: write what CI's `browser (macos)` job will show and what it will not.
- A review by a separate agent on your model (`general-purpose`, Opus, high), given this file, the private note and the change.

## The frame

- As in `next-page/brief.md`, The frame. A worktree and a branch of your own, both named `browser-step`; `dev` is merged into it
  before the report, and the suites that the change touches are run after that.
- Another worker may soon rework how a page's text is made (`extract()`, `choose()`, `finish()`'s shaping of the text) on a branch of
  its own. Leave those alone, and keep what you add to `read()` to calls.
- `docs/fetching.md`, `references/`, `CHANGELOG.md`, `docs/sites.md` go with the code that they describe. `ROADMAP.md`, `STATE.md`,
  `ARCHITECTURE.md` and `CLAUDE.md` are the lead's: propose lines.
- State: `state.md` in this folder. The report: `report.md` here, the last message short.
