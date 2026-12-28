# The checks before 0.5.5: the acceptance bench and the stress round

One worker is in charge of the whole piece: it runs both, finds the cause of what they show, and reports once. It mends
nothing: the lead sorts the findings.

## What it is for

0.5.5 goes out as soon as these checks and the passes of the suites have gone through. It carries `safe-reads` (which
files, cookies, keys, addresses and programs a read may touch) and `slow-server-cut` (a server that only trickles is cut
again). What is new for a user: `CHANGELOG.md`, Unreleased. Nothing in it was meant to change how a page's text is made,
so a text that came out worse than 0.5.4 gives it is a regression.

## What to do

1. **The copy under test**: the commit that this brief came with, unpacked as a user would have it (`docs/release.md`,
   The order that has worked, 1).
2. **The acceptance bench**, `all`, on that copy (`docs/tests.md`, The acceptance bench). It stood at 70 of 71. Every
   case that fails is read again with the installed 0.5.4 (`--script`): the site changed, or we did.
3. **The sandbox's self-test, then the stress round**, by `docs/agent-tests.md`: eight new tasks in
   `tools/agents/tasks/0.5.5.md`, Haiku agents. The round's report is made as point 4 there says.
4. **What this version changed, looked at in the round's transcripts and saved reads**:
   - `--dir` and `--clear-cookies` are gone: does an agent still ask for them, and what does it do then?
   - the advice on an address that may carry a secret: did an agent send out one that was not for everyone, or ask about
     one that was?
   - `without-old-cookies` in `chain.tried`: did the second asking help, and what did it cost?
   - a page cut as `slow`: was the server slow, or would 0.5.4 have read the page whole?
5. **One live read through defuddle.md**, the public reader, on a public page of no interest: its requests go through a
   new door (`siteapi.OwnHost`) that was never shown to work with it, for the service was down on 2026-12-27.
6. **Each finding**: the page, what the agent or the bench saw, the cause found by hand in the saved text and the code,
   whether 0.5.4 does the same, how much it harms, and where you would put it (mended before the pin, an item of
   `ROADMAP.md` by name, or turned down).

## Constraints

- Nothing in `scripts/`, `tests/`, `tools/` or the documents is changed but the file of tasks. Nothing is pushed. The
  installed copy of the skill is read, never changed.
- The public readers' keys stay out of every read's environment. The bench and the round drop them by themselves; see
  that a read by hand does too.
- Nothing that measures time runs beside the round, and another project's suites run on this machine now and then: look
  at `tools/weak/quiet.py` before the bench and before the round. A slow read on a loaded machine is no finding.
- On this machine's Windows AdGuard 8.0 has rewritten pages and reset connections on the loopback since 2026-12-28: a
  failure on a page served from this machine (the self-test's) is held against that first, and tried again.
- The repository is public. The tasks and the report name nothing of the machine or its owner. The raw output goes to
  `local/release-0.5.5/`. A finding that could be used against a user of the skill is told to the lead alone, in your
  message, and written nowhere else but `local/`.

## The result

- `tools/agents/tasks/0.5.5.md`, and the round's report with the findings in `work/now/release-0.5.5/report.md`, both
  committed by name.
- Your last message: how many cases of the bench passed and why the others did not; the round in a line a task; the
  findings that you would mend before the pin, in full; the rest by their names; what was not checked.
