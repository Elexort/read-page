# State: discussions

- Decided: HN by the page's own HTML (whole tree in one request, `indent`; 2 540 comments in 9.6 s, no paging), the
  Firebase API as the fallback; Algolia is not asked (one more host). SE by one request with the filter, `site=` the host's
  own name. X by `/2/conversation/ID` page by page with its cursor, `/2/status/ID` if that fails.
- One form of a thread: `scripts/threads.py` (`write()`): each message numbered, `**#12 name** · date · score · reply to #11 name`.
- Raw answers of the services: the base checkout, `local/discussions/raw/`.
- Left: the code, the checks in `tests/sources.py`, the measurement on 30 threads, documents, review, merge of `dev`, report.
