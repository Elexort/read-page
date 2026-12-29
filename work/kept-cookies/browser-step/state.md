# State of browser-step

## The task as it stands
- `brief.md`, parts A, B and C. **C is approved by the developer** (passed on by the lead, 2026-12-29), both points:
  1. The browser goes under the usual name of its own version of Chrome in place of "HeadlessChrome", on every system with that
     system's own string; nothing else is masked: no hidden automation mark, no other fingerprint, no captcha solved. What a page
     sees must not contradict itself more than today (the User-Agent header, navigator.userAgent, the client hints of the same
     version): the report says what is left that tells. `docs/fetching.md`, Against a site's protection, says where the border is.
  2. At a wall the browser is tried before a public reader or the archive is asked; where the browser gets the page, no address
     leaves the machine. A page that is gone (404, 410, a dead host): nothing changes, the archive at once. The time is shared so
     that a read the browser does not open still has its readers' and the archive's turn inside the 55 s; the report says what a
     walled read takes at worst and at the median, before and after.

## Decided by me (to tell in the report)
- A: the note is a mark on the cookies themselves (a field of the jar's entry), so it goes where they go and when they go.
  HTTP is asked first, the browser starts beside the extraction. Nothing in the answer; the debug log has it.
- B1: every wall goes to the browser.
- B4 (mended in the first commit): the browser's sandbox is on; a start that fails for no plainly other cause is tried once without
  it, never once an address was given to the browser. Root on Linux goes without at once.

## Done
- A, B, C written with their checks (`tests/browser_start.py` new; `sources.py`, `browser_live.py`) and the documents.

## Next
- WSL and Windows suites on the commit; `pairs.py` old and new; the 42 walled pages (one run each); 40 ordinary pages; the walled
  read's time; a reviewer (Opus, high); the merge of `dev`; `report.md`.

## Design of C and what goes with it (decided 2026-12-29, being written into `scripts/readpage.py`)
- C1: a browser whose hints already have its brand (Chrome, Edge, Chromium) gets its own User-Agent with `Chrome/N.0.0.0` by the
  context's `user_agent`; Playwright's headless shell, whose client hints say HeadlessChrome too, gets both by one CDP call on its
  page (its own values, asked on an empty page; that brand left out, as the same build with a window has it). `--dump-dom`: `--user-agent`.
- C2: readers and archive start at a wall only when the browser has had its turn; it leaves them 14 s (`leave` of `render()`); with
  no browser or too little time they start at once, as before. `--force-external`: at once, as before.
- Found: `_render()` reports the status of the FIRST answer: a page that a challenge let in (403, then 200) reads `blocked`.
  The last document's status is to be taken. And a challenge is left after 1 s of quiet: it is waited for up to 8 s.
- Not done on purpose: hidden automation marks; anything of `extract()`, `choose()`, `finish()`.

## Runs in progress (2026-12-29 evening)
- `local/kept-cookies/{old,new}-{1,2}/pairs.jsonl` (pairs.py), then `local/browser-step/ordinary.jsonl` and `walls42.jsonl`; the
  scripts and logs are in the scratch folder (`pairs.sh`, `ord40.py`, `walls42.py`, `worst.py`, `logs/`). Run once only.
- Worst walled read with readers that never answer, local stand-ins: old 41-42 s, new 55.0 s (the deadline); a reader still has 12 s.
- Reviewed once (Opus, high): its findings mended in the commit "The browser's start after its review"; the second look is asked for,
  its answer goes to `review/review2.md` of the scratch folder (last line END OF REVIEW).
- Ordinary pages: read (43, one run a side). DPG Media's sites were lost under the usual name (a consent page) and are read again
  under the browser's own: `ordinary-dpg.jsonl`. Time was measured under other workers' load: to be measured anew when it is quiet (`ab.py`).
- Left for the report: Chrome by `--dump-dom` keeps its own name and asks the readers all the same; another site's frame in the user's
  Chrome keeps the own name; pushing `dev` tells of B4 before a release has it (the lead's to decide).
- Walled pages: `walls42.jsonl` runs on the mended code.
