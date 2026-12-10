# Brief: a harness that keeps both ends of a long result, as a test hook

Given by the lead of read-page on 2026-12-10. Keep `progress.md` beside this file.

## The goal, and what it is for

0.5.5's first item (`ROADMAP.md`, Next: 0.5.5) mends what `SKILL.md` says of `--chars` and of an answer that comes back
cut, and the mend is measured on small-model agents under the cut of a harness met in a blind test: Antigravity's,
which keeps the first and the last part of a long command result and saves the whole of it to a file. The skill's
test hook `READ_PAGE_TEST_CUT` already makes the answer look as four other harnesses cut it (`answer.harness_cut()`;
`docs/agent-tests.md`, A harness's cut, for agent tests). This task adds that fifth cut to the hook, with its checks
in the contract suite and its lines in the documents, so that the lead can run the agents under it.

## The cut, as the blind test measured it

From the session's transcript, 58 results of the skill's command, 40 of them cut:
- A result is cut when it passes about 10.3 KB, the harness's own header of about 123 bytes counted (`Created At:
  ...` and `Completed At: ...` lines, then `Command exited with code 0.` and `Command output:`). A result of 10 137
  bytes came through whole and one of 10 463 was cut: where between the two the limit lies is not known.
- What the model then sees, in place of the result:

      The tool's output was truncated due to being too long. You can find the full output in a file at file:///<folder>/steps/N/output.txt.
      Here is a preview with the middle of the output truncated:
      <the first 4 947 bytes>
      <truncated K of T bytes from the middle of the output>
      <the last 4 947 bytes>

  T is the result's size and K = T - 9 894: 9 894 bytes are kept, half at each end. The file holds the whole result.
- Its file tool reads at most 46 080 bytes a call. That is the harness's, and not this hook's.

## What to build

1. A kind of `READ_PAGE_TEST_CUT` for this cut in `answer.harness_cut()`: the name and the form of its value are
   yours (one number, or the limit and the bytes kept). Over the limit the answer is saved whole to a file, as `file:N`
   saves it (in the page's folder, which the cache's prune takes), and what is printed is the text above, naming that
   file, with the two ends and the marker. A cut that falls inside a character drops the broken bytes, as `head:` and
   `tail:` do. Under the limit the answer is printed as it is. Choose a limit inside the measured bracket and say
   which: the hook is to be at least as hard on an answer as the harness was.
2. Its checks in `tests/contract.py`, beside those of the other four kinds, CLI and MCP alike: over the limit, both
   ends kept to the byte count, the marker's K and T right, the file named and holding the whole answer; under it,
   the answer as it is. One more: the skill's default answer (`BUDGET_BYTES`, `docs/answer.md`) passes this cut whole
   on a long page, with the harness's header counted. The blind test saw a default answer pass 34 bytes under the
   limit; if the check shows that the default does not fit, stop and tell the lead, for that changes the item.
3. The documents: a row of the table in `docs/agent-tests.md` (A harness's cut, for agent tests) and the harness's
   limits in `docs/answer.md`, where the other harnesses' limits stand (its first lines). `references/` is not
   touched: the hook is for testing the skill, not for its users.

## Settled

- `scripts/answer.py` (the hook) and `scripts/mcp_server.py` only as far as the hook needs; nothing else of the
  skill changes. `SKILL.md` is the lead's.
- The test rig's agent may still be at work in `tests/harness.py`, `tools/ci_install.py`, `docs/tests.md` and
  `scripts/readpage.py`/`scripts/pdftables.py` when you start: leave those files alone. Run no suite until the lead
  tells you that its full pass has ended (a second suite beside a full pass makes the timing checks fail); write the
  code and the checks meanwhile.

## How it is checked

The checks you add fail on the code as it stands (the kind unknown, the answer passed through) and pass once it is
built; then `tests/contract.py` whole, lint as CI does (`CLAUDE.md`, Tests). No full pass: the lead runs one.

## Where the results go

A commit of its own on `dev`, by name, its documents in it; nothing pushed. The final message is the report, short:
the kind's name and form and the limit chosen, what ran and what it showed, what you chose beyond this brief, what
is doubtful.
