# Fetching a page: where the three clients differ

The code at 74c2bb9. "Ran" was shown by a small script on the module's own functions or a loopback server, "read" is
from the code alone. `docs/fetching.md` describes the tiers as they are meant.

One door, `fetch_http()` (7 call sites, none beside it). Behind it three clients, each with its own loop of redirects,
cookies and limits: curl_cffi (`_cffi_follow()`, its body in `_spool_curl_cffi()`), the plain `curl` program (in
`_fetch_once()`), urllib (`_fetch_urllib()`). They are not a chain: `curl` is asked after a refusal, for internal
hosts and where curl_cffi is missing, urllib only where there is no `curl`. The check of each redirect's address and
their number are the same in all three. These are not:

| | curl_cffi | curl | urllib |
|---|---|---|---|
| over 250 MB, length not told | cut in silence (ran) | noticed | cut in silence (ran) |
| over 250 MB, length told | refused at once | refused | cut in silence (read) |
| the transfer breaks early | said (`partial`) | said | taken as whole (ran) |
| time with `--download` | no limit | 120 s, the part lost (read) | 10 s of silence end it |
| certificate not trusted | one try unverified | error | error |
| a 406 asked again as HTML | yes | no | no |
| a dropped connection | goes on to curl | one more try (exit codes 52, 56) | none |
| compressed body | yes | yes | asks for none |

Other differences are in the maintainer's private notes.

- **Meant**: that the clients are unlike (fingerprints, machines without packages), and the one unverified try
  (`docs/fetching.md`). For the other rows no comment, test or document gives a reason; each mend so far went into one
  of the three.
- **What it costs today**: a page is cut or lost depending on which client answered, with no word to the agent, and a
  new rule has to be written three times.
- **Beside it**: pictures and a reader's text taken through urllib are whole by the same mistake when the transfer
  breaks (`_fetch_image()`, without `--download`). `envsetup.fetch()` holds the length already: "urllib does not raise
  on a body that stops short".
- **The lead's proposal**: one loop (redirects, the address check, cookies, limits, the result) over three small
  senders that give the status, the headers and an iterator of the body. The `curl` program is a finished process with
  files today, so its sender needs a streaming runner of its own or stays a file.
- **A first step that is worth it alone**: one reader of a body for the two copies (`_spool_curl_cffi()`,
  `_fetch_urllib()`) that says when the limit was passed: both stop before the chunk that would pass it, and the
  callers then test for the exact limit (1 600 000 bytes against a cap of 1 000 000 gave 992 000 bytes and no word).
  It may compare with `Content-Length` for urllib alone: curl_cffi hands out unpacked bytes.
- **Cost**: about 450 lines rewritten, L, middle risk; the first step alone S. `tests/channel.py`, `statuses.py`,
  `timeouts.py`, `security.py` and `fixes.py` cover the paths, urllib's the least: no suite was found that names its
  limit or a broken transfer. If the plan is turned down: mend the rows one by one and leave three loops.
- **After the fetch**: where a better answer replaces the first (`read()`), its signals are copied by hand and
  unevenly (`engine-architecture`, 1).
- **Asking a fixed service** (readers, archive, sites' APIs) is a second job of the same kind, with eight calls and no
  shared client: `work/skill-folder/shared-helpers.md`.
