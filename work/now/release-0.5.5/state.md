# State of the checks before 0.5.5

Raw output: `local/release-0.5.5/` (git-ignored): `copy/read-page` (the candidate, 7d4467b), `bench/` and `bench.log`,
`rp.sh` (a read by hand: `sh rp.sh new|old NAME URL FLAGS`, keys unset), `hand/` (those reads), `selftest/`, `round/`.

- [x] 1 the copy. [x] 2 the bench: 71 of 71 (`accept.py bench --sum` with the Doc's variable set). [x] the self-test: CLI
  half OK; MCP half failed once (m1: loopback reset, AdGuard), OK on the second run (`selftest2.log`). [x] 5 defuddle.md:
  HTTP 200, a whole text, on the bench (h_bash_expansion, gnu.org was not answering) and by `dmd.py`, same as 0.5.4.
- [x] 3 the round: 8 of 8 answered. [x] its pages reread with 0.5.4 (`oldround.py`, `diffpages.py`): the same texts.
- [x] the bench with 0.5.4 (71 of 71) and every text compared: no regression. [x] 4, 5, 6: `report.md`.
- All is done; what is left is the lead's: to sort the findings. The certificate matter is in `private-notes.md`, told
  to the lead alone.
