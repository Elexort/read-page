# Progress: the harness's cut as a test hook

Brief: `brief.md` beside this file. HEAD held b11f054 at the start.

## Chosen
- Kind `ends:N`, N = the limit in bytes on the harness's result R = its header (123 bytes: two ISO times with seconds
  and offset, the exit code, `Command output:`) + the answer; `ENDS_KEEP` 4 947 bytes kept at each end of R; the value
  `ends:10137` (the largest result seen whole; the default answer's 9 980 + 123 is 34 under it).
- Over the limit the file holds R whole (as `file:N` makes its file: `read-page-cut-*.txt` in the page's folder, named by
  a `file:///` URI); T = len(R), K = T - 9 894; the printed text is the two time lines, the note, R's first and last
  4 947 bytes (the header inside the first) and the marker. Under the limit the answer is printed as it is, no header.
  (The lead's correction from the blind test's saved outputs settled T.)

## Done
- `scripts/answer.py`, `tests/contract.py` (CLI and MCP checks), `docs/agent-tests.md`, `docs/answer.md`, README's
  line (and its link to `docs/agent-tests.md`).
- `tests/contract.py`: 297 ok, 0 failed (Python 3.13). Lint (ruff F, vermin) clean.

## Next
- Committed by name; the report to the lead.
