# slow-server-cut: the worker's state

Venvs (old: curl_cffi 0.17.0 + PyMuPDF 2.2; new: 0.17.1 + 2.3; py39) are made on both systems; removed at the end.

- Point 1 (floor): written, the table taken (every cut of the new code is also one of 0.17.0). `above_floor()` beside `_spool_curl_cffi()`, used by it and by `_fetch_urllib()`: libcurl's
  rule (speed over 5 s, below it 10 s in a row), only the time spent waiting for the server, decoded bytes, a cut waits
  for one more chunk so that a whole body is never called partial.
- Point 2 (race): written. Points 3 to 5: to do.
- Then: the table of the servers' shapes (old code on 0.17.0, new on both, urllib), the suites on every venv, the pass
  under WSL (`--ci`, newest), the reviewer, the report.
