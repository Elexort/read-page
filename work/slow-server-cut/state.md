# slow-server-cut: the worker's state

Venvs (old: curl_cffi 0.17.0 + PyMuPDF 2.2; new: 0.17.1 + 2.3; py39) are made on both systems; removed at the end.

- Points 1 to 5: written and committed. Decided beyond the brief: `ocr_pack_fix()` no longer takes the last setup's
  fix, for that names other packs; a name that is no pack's gets a fix of its own.
- The table of shapes is taken: under WSL, every cut of the new code is one that 0.17.0 makes.
- Green under WSL on old, new and py39: timeouts, fixes, formats; on new environment, setup_audit, browser_live.
- PyMuPDF: of 6315 different SVGs of the saved pages 5979 are drawn on 2.2 and the same on 2.3: the server stays as it
  is.
- To do: the review, its fixes, the pass under WSL (`--ci`, newest) on the last commit, removing the venvs, the report.
